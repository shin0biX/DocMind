"""Evaluate the spreadsheet formulas a business workbook actually uses.

A workbook written by a script has no cached formula results, so a cell holding
``=SUM(D4:D9)`` arrives empty and the number a reader asks about is missing from
the index. openpyxl cannot calculate; LibreOffice can, but it is optional and
heavy for a deterministic job. This module evaluates a deliberately small,
auditable subset of Excel formula syntax:

* arithmetic ``+ - * / ^ %`` and parentheses
* comparisons ``= <> < > <= >=`` with ``IF``/``AND``/``OR``/``NOT``
* ``SUM``, ``AVERAGE``, ``MIN``, ``MAX``, ``COUNT``, ``COUNTA``, ``ROUND``,
  ``ABS``, ``PRODUCT``, ``IF``
* cell references and rectangular ranges on the same sheet

Anything else — cross-sheet references, lookups, text functions, dates, arrays,
``IFERROR`` (which would need lazy arguments) — is reported as unsupported and
left uncomputed rather than guessed. A formula
that cannot be evaluated is marked in the indexed text, so a citation never
presents an invented number.

**Provenance:** the caller keeps the original formula text next to the result
(``=SUM(D4:D9) → 12844 (computed)``), so the figure is still explainable and the
reader can see it was derived rather than printed in the source.
"""

from __future__ import annotations

import math
import re
from dataclasses import dataclass, field

MAX_DEPTH = 32
MAX_RANGE_CELLS = 20000

SUPPORTED_FUNCTIONS = frozenset(
    {
        "SUM",
        "AVERAGE",
        "MIN",
        "MAX",
        "COUNT",
        "COUNTA",
        "ROUND",
        "ABS",
        "PRODUCT",
        "IF",
        "AND",
        "OR",
        "NOT",
    }
)


class FormulaError(Exception):
    """A formula that cannot be evaluated safely."""


@dataclass
class SheetEvaluation:
    values: dict[str, float | str | bool] = field(default_factory=dict)
    unsupported: dict[str, str] = field(default_factory=dict)
    computed: set[str] = field(default_factory=set)
    circular: set[str] = field(default_factory=set)


_TOKEN_RE = re.compile(
    r"""
    (?P<ws>\s+)
  | (?P<number>\d+(?:\.\d+)?(?:[eE][+-]?\d+)?)
  | (?P<string>"(?:[^"]|"")*")
  | (?P<range>\$?[A-Z]{1,3}\$?\d+:\$?[A-Z]{1,3}\$?\d+)
  | (?P<ref>\$?[A-Z]{1,3}\$?\d+)
  | (?P<func>[A-Z][A-Z0-9.]*)\s*\(
  | (?P<name>[A-Z][A-Z0-9._]*)
  | (?P<op><>|<=|>=|[-+*/^%(),<>=&:])
    """,
    re.VERBOSE,
)


def _tokenize(formula: str) -> list[tuple[str, str]]:
    text = formula.removeprefix("=")
    tokens: list[tuple[str, str]] = []
    pos = 0
    while pos < len(text):
        match = _TOKEN_RE.match(text, pos)
        if not match:
            raise FormulaError(f"unrecognised token at {text[pos:pos + 12]!r}")
        kind = match.lastgroup or ""
        value = match.group(0)
        pos = match.end()
        if kind == "ws":
            continue
        if kind == "func":
            tokens.append(("func", value.rstrip("( ").upper()))
            tokens.append(("op", "("))
            continue
        if kind == "range":
            tokens.append(("range", value.replace("$", "").upper()))
            continue
        if kind == "ref":
            tokens.append(("ref", value.replace("$", "").upper()))
            continue
        if kind == "string":
            tokens.append(("string", value[1:-1].replace('""', '"')))
            continue
        if kind == "name":
            tokens.append(("name", value.upper()))
            continue
        tokens.append((kind, value))
    return tokens


def _number(value) -> float:
    if isinstance(value, bool):
        return 1.0 if value else 0.0
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, str):
        try:
            return float(value.replace(",", "").strip())
        except ValueError as exc:
            raise FormulaError(f"not a number: {value!r}") from exc
    raise FormulaError("empty cell in arithmetic")


def _flatten(values) -> list[float]:
    out: list[float] = []
    for value in values:
        if isinstance(value, list):
            out.extend(_flatten(value))
        elif isinstance(value, bool):
            out.append(1.0 if value else 0.0)
        elif isinstance(value, (int, float)):
            out.append(float(value))
        elif isinstance(value, str) and value.strip():
            try:
                out.append(float(value.replace(",", "")))
            except ValueError:
                continue  # text in a range is ignored by SUM/AVERAGE
    return out


def _coerce_bool(value) -> bool:
    if isinstance(value, bool):
        return value
    if isinstance(value, (int, float)):
        return value != 0
    if isinstance(value, str):
        return value.strip().lower() not in {"", "0", "false", "no"}
    return bool(value)


class _Evaluator:
    def __init__(self, cells: dict[str, str], cached: dict[str, float | str]):
        self.cells = cells
        self.cached = cached
        self.values: dict[str, float | str | bool] = {}
        self.unsupported: dict[str, str] = {}
        self.computed: set[str] = set()
        self.circular: set[str] = set()
        self._stack: list[str] = []
        self._tokens: list[tuple[str, str]] = []
        self._pos = 0

    # -- cell access -----------------------------------------------------
    def value(self, ref: str, depth: int = 0):
        if ref in self.values:
            return self.values[ref]
        raw = self.cells.get(ref)
        if raw is None:
            # A literal cell: use the value the file stored, or zero when empty
            # (Excel treats an empty cell as zero in arithmetic).
            return self.cached.get(ref, 0.0)
        if not (isinstance(raw, str) and raw.startswith("=")):
            value = self.cached.get(ref, raw)
            self.values[ref] = value
            return value
        if ref in self._stack:
            self.circular.add(ref)
            raise FormulaError("circular reference")
        if depth > MAX_DEPTH:
            raise FormulaError("formula nesting too deep")
        self._stack.append(ref)
        # Evaluating a referenced cell re-enters the parser; keep the caller's
        # token stream so a nested evaluation cannot corrupt it.
        saved = (self._tokens, self._pos)
        try:
            result = self.evaluate(raw, depth + 1)
        finally:
            self._tokens, self._pos = saved
            self._stack.pop()
        if isinstance(result, float) and result.is_integer():
            result = int(result)
        self.values[ref] = result
        self.computed.add(ref)
        return result

    def range_values(self, spec: str, depth: int):
        start, end = spec.split(":")
        start_col, start_row = _split_ref(start)
        end_col, end_row = _split_ref(end)
        if start_col > end_col:
            start_col, end_col = end_col, start_col
        if start_row > end_row:
            start_row, end_row = end_row, start_row
        if (end_col - start_col + 1) * (end_row - start_row + 1) > MAX_RANGE_CELLS:
            raise FormulaError("range too large")
        out = []
        for row in range(start_row, end_row + 1):
            for col in range(start_col, end_col + 1):
                out.append(self.value(f"{_col_letters(col)}{row}", depth))
        return out

    # -- parser ----------------------------------------------------------
    def evaluate(self, formula: str, depth: int = 0):
        tokens = _tokenize(formula)
        self._tokens = tokens
        self._pos = 0
        result = self._comparison(depth)
        if self._pos != len(tokens):
            raise FormulaError("trailing tokens in formula")
        return result

    def _peek(self):
        return self._tokens[self._pos] if self._pos < len(self._tokens) else (None, None)

    def _take(self):
        token = self._peek()
        self._pos += 1
        return token

    def _expect(self, value: str):
        _, token = self._take()
        if token != value:
            raise FormulaError(f"expected {value!r}, found {token!r}")

    def _comparison(self, depth: int):
        left = self._additive(depth)
        while True:
            kind, op = self._peek()
            if kind != "op" or op not in {"=", "<>", "<", ">", "<=", ">="}:
                return left
            self._take()
            right = self._additive(depth)
            if op == "=":
                left = _number(left) == _number(right)
            elif op == "<>":
                left = _number(left) != _number(right)
            elif op == "<":
                left = _number(left) < _number(right)
            elif op == ">":
                left = _number(left) > _number(right)
            elif op == "<=":
                left = _number(left) <= _number(right)
            else:
                left = _number(left) >= _number(right)

    def _additive(self, depth: int):
        left = self._term(depth)
        while True:
            kind, op = self._peek()
            if kind != "op" or op not in {"+", "-"}:
                return left
            self._take()
            right = self._term(depth)
            left = _number(left) + _number(right) if op == "+" else _number(left) - _number(right)

    def _term(self, depth: int):
        left = self._power(depth)
        while True:
            kind, op = self._peek()
            if kind != "op" or op not in {"*", "/"}:
                return left
            self._take()
            right = self._power(depth)
            if op == "*":
                left = _number(left) * _number(right)
            else:
                divisor = _number(right)
                if divisor == 0:
                    raise FormulaError("division by zero")
                left = _number(left) / divisor

    def _power(self, depth: int):
        left = self._unary(depth)
        while True:
            kind, op = self._peek()
            if kind != "op" or op != "^":
                return left
            self._take()
            right = self._unary(depth)
            left = _number(left) ** _number(right)

    def _unary(self, depth: int):
        kind, op = self._peek()
        if kind == "op" and op in {"+", "-"}:
            self._take()
            value = self._unary(depth)
            return _number(value) if op == "+" else -_number(value)
        return self._primary(depth)

    def _primary(self, depth: int):
        kind, value = self._take()
        if kind == "number":
            return float(value)
        if kind == "string":
            return value
        if kind == "ref":
            return self.value(value, depth)
        if kind == "range":
            return self.range_values(value, depth)
        if kind == "name":
            if value == "TRUE":
                return True
            if value == "FALSE":
                return False
            raise FormulaError(f"unknown name {value}")
        if kind == "func":
            self._expect("(")
            return self._call(value, depth)
        if kind == "op" and value == "(":
            result = self._comparison(depth)
            self._expect(")")
            return result
        raise FormulaError(f"unexpected token {value!r}")

    def _arguments(self, depth: int) -> list:
        args: list = []
        if self._peek()[1] == ")":
            self._take()
            return args
        while True:
            args.append(self._comparison(depth))
            _, value = self._take()
            if value == ")":
                return args
            if value != ",":
                raise FormulaError("expected , or ) in arguments")

    def _call(self, name: str, depth: int):
        if name not in SUPPORTED_FUNCTIONS:
            raise FormulaError(f"unsupported function {name}")
        args = self._arguments(depth)
        if name == "IF":
            if len(args) != 3:
                raise FormulaError("IF needs three arguments")
            return args[1] if _coerce_bool(args[0]) else args[2]
        if name == "AND":
            return all(_coerce_bool(a) for a in args)
        if name == "OR":
            return any(_coerce_bool(a) for a in args)
        if name == "NOT":
            return not _coerce_bool(args[0])
        if name == "ROUND":
            if not args:
                raise FormulaError("ROUND needs an argument")
            digits = int(_number(args[1])) if len(args) > 1 else 0
            return round(_number(args[0]), digits)
        if name == "ABS":
            return abs(_number(args[0]))
        numbers = _flatten(args)
        if name == "SUM":
            return math.fsum(numbers)
        if name == "PRODUCT":
            return math.prod(numbers) if numbers else 0.0
        if name == "AVERAGE":
            if not numbers:
                raise FormulaError("AVERAGE of no numbers")
            return math.fsum(numbers) / len(numbers)
        if name == "MIN":
            if not numbers:
                raise FormulaError("MIN of no numbers")
            return min(numbers)
        if name == "MAX":
            if not numbers:
                raise FormulaError("MAX of no numbers")
            return max(numbers)
        if name == "COUNT":
            return float(len(numbers))
        if name == "COUNTA":
            return float(len(_flatten_any(args)))
        raise FormulaError(f"unsupported function {name}")


def _flatten_any(values) -> list:
    out: list = []
    for value in values:
        if isinstance(value, list):
            out.extend(_flatten_any(value))
        elif value not in (None, ""):
            out.append(value)
    return out


def _split_ref(ref: str) -> tuple[int, int]:
    match = re.fullmatch(r"\$?([A-Z]{1,3})\$?(\d+)", ref.replace("$", ""))
    if not match:
        raise FormulaError(f"bad cell reference {ref!r}")
    return _col_index(match.group(1)), int(match.group(2))


def _col_index(letters: str) -> int:
    value = 0
    for char in letters:
        value = value * 26 + (ord(char) - 64)
    return value


def _col_letters(index: int) -> str:
    letters = ""
    while index > 0:
        index, rem = divmod(index - 1, 26)
        letters = chr(65 + rem) + letters
    return letters


def evaluate_sheet(
    formulas: dict[str, str],
    cached: dict[str, float | str] | None = None,
) -> SheetEvaluation:
    """Evaluate every formula cell of one sheet.

    ``formulas`` maps coordinate -> raw formula (``=SUM(D4:D9)``); ``cached`` maps
    coordinate -> the value the file stored, used only for cells whose formula
    cannot be evaluated. Formula cells that fail are recorded in ``unsupported``
    with the reason and contribute no value.
    """
    evaluator = _Evaluator(formulas, cached or {})
    result = SheetEvaluation()
    for ref in formulas:
        try:
            value = evaluator.value(ref)
        except FormulaError as exc:
            result.unsupported[ref] = str(exc)
            continue
        except (ValueError, TypeError, OverflowError) as exc:
            result.unsupported[ref] = f"invalid formula ({type(exc).__name__})"
            continue
        result.values[ref] = value
    result.computed = set(evaluator.computed) - set(result.unsupported)
    result.circular = set(evaluator.circular)
    return result


def display_value(value: float) -> str:
    if isinstance(value, bool):
        return "TRUE" if value else "FALSE"
    if isinstance(value, float):
        if value.is_integer():
            return str(int(value))
        return f"{value:.2f}".rstrip("0").rstrip(".")
    return str(value)
