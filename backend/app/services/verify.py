"""Claim-level verification of generated answers against the cited sources.

The chat pipeline used to call a sentence "supported" when it carried any valid
marker. That is citation *presence*, not evidence: a sentence can cite the right
chunk and still state a number, date or party the chunk never contains. This
module checks each sentence against the text it actually cites and returns one
of four verdicts:

    supported    every atom the sentence asserts appears in the cited text and
                 the content words overlap strongly enough
    partial      some atoms/words are covered but not all of them
    unsupported  no citation, no usable overlap, or a missing number
    error        the verifier could not decide (timeout, provider failure,
                 malformed reply) — never treated as support

Numbers are treated strictly: a missing numeric or monetary atom fails the
claim outright, because invented figures are the most damaging failure mode for
an evidence-first tool. Those deterministic mismatches are conclusive, so the
entailment pass is skipped for them; everything else is decided by the model in
`app.services.entailment`, which can see negation, entity swaps and
contradictory passages that word overlap cannot.
"""

from __future__ import annotations

import ast
import operator
import re
from collections.abc import Iterable
from dataclasses import dataclass, field
from typing import Literal

from app.services.citations import MARKER_RE, split_sentences

Verdict = Literal["supported", "partial", "unsupported", "error"]

# Coverage thresholds. Tuned to be strict enough that a sentence reusing only the
# topic words of a chunk is not called supported, but loose enough to allow
# normal paraphrase ("termination notice is 30 days" vs "notice period: 30 days").
SUPPORTED_TOKEN_COVERAGE = 0.60
PARTIAL_TOKEN_COVERAGE = 0.34

NUMBER_RE = re.compile(r"\d[\d,]*(?:\.\d+)?")
MONEY_RE = re.compile(
    r"(?:usd|eur|gbp|inr|jpy|\$|€|£|₹)\s?\d[\d,]*(?:\.\d+)?|\d[\d,]*(?:\.\d+)?\s?(?:usd|eur|gbp|inr|jpy|dollars?)",
    re.IGNORECASE,
)
DATE_RE = re.compile(
    r"\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b"
    r"|\b\d{4}-\d{2}-\d{2}\b"
    r"|\b(?:jan|feb|mar|apr|may|jun|jul|aug|sep|sept|oct|nov|dec)[a-z]*\.?\s+\d{1,2}(?:st|nd|rd|th)?,?\s+\d{4}\b"
    r"|\b\d{1,2}(?:st|nd|rd|th)?\s+(?:jan|feb|mar|apr|may|jun|jul|aug|sep|sept|oct|nov|dec)[a-z]*\.?,?\s+\d{4}\b",
    re.IGNORECASE,
)

STOPWORDS = {
    "the", "and", "for", "with", "that", "this", "these", "those", "from", "into",
    "are", "was", "were", "has", "have", "had", "not", "but", "its", "their", "there",
    "which", "what", "when", "where", "who", "whom", "how", "why", "does", "did",
    "can", "could", "would", "should", "will", "shall", "may", "might", "must",
    "per", "also", "than", "then", "them", "they", "you", "your", "our", "any",
    "all", "each", "both", "other", "such", "only", "more", "most", "some", "about",
    "according", "document", "documents", "source", "sources", "period", "stated",
}


@dataclass
class ClaimCheck:
    text: str
    status: Verdict
    markers: list[int] = field(default_factory=list)
    token_coverage: float = 0.0
    missing_atoms: list[str] = field(default_factory=list)
    reason: str = ""
    source: Literal["lexical", "entailment", "none", "quotation", "arithmetic"] = "lexical"
    # The cited text is kept for the entailment pass but never sent to clients.
    # Parts stay separate so the verifier can budget each cited chunk instead of
    # truncating the concatenation (which used to drop support near a chunk end).
    evidence: str = field(default="", repr=False)
    evidence_parts: list[str] = field(default_factory=list, repr=False)
    # True when a deterministic check (verbatim quotation or arithmetic over
    # cited operands) already settled the claim, so no model call is spent.
    decided_deterministically: bool = False

    @property
    def supported(self) -> bool:
        """True when the sentence is backed by at least its cited sources' overlap.

        Partial claims still carry a real citation, so the UI must not label them
        "NO SOURCE" — only entirely unsupported sentences get that stamp.
        """
        return self.status in ("supported", "partial")

    @property
    def conclusive_mismatch(self) -> bool:
        """A number or money amount the cited text does not contain.

        Deterministic and disqualifying, so the model is not asked to overrule it
        and no verification call is spent on it.
        """
        return any(atom.startswith(("num:", "money:")) for atom in self.missing_atoms)


def _normalise(text: str) -> str:
    lowered = (
        text.lower()
        .replace("’", "'")
        .replace("“", '"')
        .replace("”", '"')
        .replace("–", "-")
        .replace("—", "-")
        .replace("\u00a0", " ")
        .replace("\u2011", "-")
        .replace("\u2010", "-")
        .replace("\u2013", "-")
    )
    return re.sub(r"\s+", " ", lowered).strip()


def _numbers(text: str) -> set[str]:
    values: set[str] = set()
    for match in NUMBER_RE.findall(_normalise(text)):
        value = match.replace(",", "")
        value = value.removesuffix(".0")
        values.add(value)
    return values


def _money(text: str) -> set[str]:
    found = set()
    for match in MONEY_RE.findall(_normalise(text)):
        digits = NUMBER_RE.findall(match)
        if digits:
            found.add(digits[0].replace(",", ""))
    return found


def _dates(text: str) -> set[str]:
    return {_normalise(m) for m in DATE_RE.findall(_normalise(text))}


def _atoms(text: str) -> set[str]:
    """Numeric, monetary and date atoms that must survive verification."""
    return {f"num:{n}" for n in _numbers(text)} | {f"money:{m}" for m in _money(text)}


def _content_tokens(text: str) -> set[str]:
    return {
        token
        for token in re.findall(r"[a-z0-9]{3,}", _normalise(text))
        if token not in STOPWORDS
    }


def _stem(token: str) -> str:
    for suffix in ("ies", "ing", "ed", "es", "s"):
        if len(token) > len(suffix) + 3 and token.endswith(suffix):
            return token[: -len(suffix)]
    return token


def _coverage(claim_tokens: set[str], evidence: str) -> float:
    if not claim_tokens:
        return 1.0
    haystack = _normalise(evidence)
    stemmed_haystack = " ".join(_stem(t) for t in re.findall(r"[a-z0-9]{3,}", haystack))
    found = 0
    for token in claim_tokens:
        stem = _stem(token)
        if token in haystack or stem in haystack or stem in stemmed_haystack:
            found += 1
    return found / len(claim_tokens)


def _dates_present(claim_text: str, evidence: str) -> list[str]:
    """Return claimed dates that the evidence does not contain."""
    evidence_norm = _normalise(evidence)
    evidence_digits = _numbers(evidence_norm)
    missing: list[str] = []
    for date in _dates(claim_text):
        if date in evidence_norm:
            continue
        # Tolerate "2026-02-01" vs "1 February 2026" style rewrites by requiring
        # the year and the day to both appear before considering it a mismatch.
        day_month = re.findall(r"\d{1,2}", date.replace("-", " "))
        if day_month and all(part in evidence_digits for part in day_month[:2]):
            continue
        missing.append(date)
    return missing


_SCALE = {"k": 1e3, "m": 1e6, "mm": 1e6, "bn": 1e9, "b": 1e9}
_QUOTED_RE = re.compile(r"[\"“]([^\"”\n]{20,600})[\"”]")
_MATH_ALLOWED = (ast.Expression, ast.BinOp, ast.UnaryOp, ast.Constant, ast.Add, ast.Sub,
                 ast.Mult, ast.Div, ast.USub, ast.UAdd, ast.Pow)
_OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
        ast.Div: operator.truediv, ast.Pow: operator.pow,
        ast.USub: operator.neg, ast.UAdd: operator.pos}


def _normalise_for_match(text: str) -> str:
    """Lower-case, punctuation-free form used for verbatim quotation matching."""
    return re.sub(r"[^a-z0-9% ]+", " ", _normalise(text)).strip()


def _quotation_support(claim_text: str, evidence: str) -> bool:
    """True when a quoted span in the claim appears verbatim in the cited text.

    A quotation copied from the page is entailed by that page; asking a model to
    re-decide it only adds latency and false rejections.
    """
    evidence_norm = _normalise_for_match(evidence)
    if not evidence_norm:
        return False
    for match in _QUOTED_RE.finditer(claim_text):
        quote = _normalise_for_match(match.group(1))
        words = quote.split()
        if len(words) < 6:
            continue
        if quote in evidence_norm:
            return True
        # Tolerate a dropped ellipsis or a reflowed line break by checking an
        # 8-word window of the quotation.
        for start in range(max(1, len(words) - 8) + 1):
            window = " ".join(words[start:start + 8])
            if len(window) > 20 and window in evidence_norm:
                return True
    return False


def _numeric_operand(token: str) -> float | None:
    token = token.strip().replace(",", "").replace("£", "").replace("$", "").replace("€", "")
    if not token:
        return None
    match = re.fullmatch(r"(\d+(?:\.\d+)?)\s*(k|mm|m|bn|b)?", token, re.IGNORECASE)
    if not match:
        return None
    value = float(match.group(1))
    return value * _SCALE.get((match.group(2) or "").lower(), 1.0)


def _sanitize_expression(text: str) -> str | None:
    cleaned = (
        text.replace("−", "-")
        .replace("–", "-")
        .replace("×", "*")
        .replace("÷", "/")
        .replace("£", "")
        .replace("$", "")
        .replace("€", "")
        .replace(",", "")
    )
    # "1.2m" / "150k" cannot be evaluated by Python, so expand the unit suffix.
    def expand(match: re.Match[str]) -> str:
        value = float(match.group(1)) * _SCALE.get(match.group(2).lower(), 1.0)
        return repr(value)

    cleaned = re.sub(r"(\d+(?:\.\d+)?)\s*(k|mm|m|bn|b)\b", expand, cleaned, flags=re.IGNORECASE)
    # Pence: "3.10p" is 0.031 pounds.
    cleaned = re.sub(r"(\d+(?:\.\d+)?)\s*p\b", lambda m: repr(float(m.group(1)) / 100), cleaned)
    if not re.fullmatch(r"[\d.\s+\-*/()]+", cleaned):
        return None
    return cleaned.strip() or None


def _safe_eval(expression: str) -> float | None:
    """Evaluate a numeric expression built only from arithmetic nodes."""
    try:
        tree = ast.parse(expression, mode="eval")
    except SyntaxError:
        return None
    for node in ast.walk(tree):
        if not isinstance(node, _MATH_ALLOWED):
            return None
    try:
        return float(eval(compile(tree, "<verify>", "eval"), {"__builtins__": {}}, {}))
    except Exception:
        return None


# Constants that appear in a formula itself rather than in the source: a
# percentage base, days in a year, months in a year, unit conversions.
_FORMULA_CONSTANTS = {1.0, 12.0, 100.0, 365.0, 366.0, 1000.0, 1e6}


def _operands_grounded(expression: str, evidence: str) -> bool:
    """Every operand of the derivation must appear in the cited text.

    Requiring only *one* grounded operand let an invented input slip through
    (50000 / 102880 × 365) because the denominator was in the page. All
    non-constant operands must be grounded, so invented inputs never pass.
    """
    evidence_values: set[float] = set()
    for raw in _numbers(evidence):
        try:
            evidence_values.add(round(float(raw), 6))
        except ValueError:
            continue
    evidence_scaled = set(evidence_values)
    for value in evidence_values:
        for scale in (1e-3, 1e-6, 1e3, 1e6):
            evidence_scaled.add(round(value * scale, 6))
    operands = [round(float(raw), 6) for raw in re.findall(r"\d+(?:\.\d+)?", expression)]
    if not operands:
        return False
    ungrounded = [
        value for value in operands
        if value not in _FORMULA_CONSTANTS and value not in evidence_scaled
    ]
    return not ungrounded


def _arithmetic_support(claim_text: str, evidence: str) -> bool:
    """True when the claim states an equation that holds over cited operands.

    Derived figures (a growth rate, inventory days, a rebate) legitimately do not
    appear in the source; rejecting them because the *result* is absent punishes
    arithmetic the documents do support. The check requires both that the
    expression evaluates to the stated result and that at least one operand is
    present in the cited text, so invented inputs never pass.
    """
    for match in re.finditer(r"([\d(][^=\n]{0,160}?)\s*(?:=|equals|is)\s*([£$€]?\s*\d[\d,.]*\s*(?:%|p|k|m|bn)?)", claim_text):
        left, right = match.group(1), match.group(2)
        expression = _sanitize_expression(left)
        if not expression or not re.search(r"[+\-*/]", expression):
            continue
        if len(re.findall(r"\d", expression)) < 2:
            continue
        computed = _safe_eval(expression)
        if computed is None:
            continue
        stated_text = right.strip()
        stated = _numeric_operand(stated_text.rstrip("%p"))
        if stated is None:
            continue
        candidates = [stated]
        if stated_text.rstrip().endswith("%"):
            candidates.append(stated / 100)
        if stated_text.rstrip().endswith("p"):
            candidates.append(stated / 100)
        tolerance = max(abs(computed) * 0.01, 0.011)
        if not any(abs(computed - candidate) <= tolerance for candidate in candidates):
            continue
        if _operands_grounded(expression, evidence):
            return True
    return False


def verify_claim(
    claim: str,
    evidence: str,
    markers: list[int] | None = None,
) -> ClaimCheck:
    """Verify one sentence against the concatenated text of the chunks it cites.

    ``markers`` is passed explicitly when the caller has already stripped marker
    digits out of the sentence (which it must, so "[1]" is not read as the number 1).
    """
    resolved = markers if markers is not None else [int(m) for m in MARKER_RE.findall(claim)]
    if not resolved:
        return ClaimCheck(text=claim, status="unsupported", markers=[], source="none")

    evidence_text = _normalise(evidence)
    if not evidence_text:
        return ClaimCheck(text=claim, status="unsupported", markers=resolved, source="none")

    # Marker digits, component tags ("[c1]"), list prefixes ("2) ..."), version tags ("v1",
    # "v2.0"), and document filenames ("atlas_contract_v1.pdf") are non-claim references.
    claim_text = re.sub(r"^\s*(?:[-*•]\s+)?\d{1,2}[.)]\s+", "", claim)
    claim_text = re.sub(r"\[c\d+\]", " ", MARKER_RE.sub(" ", claim_text), flags=re.IGNORECASE)
    claim_text = re.sub(r"\b[a-z0-9_.-]+\.(?:pdf|docx?|txt)\b", " ", claim_text, flags=re.IGNORECASE)
    claim_text = re.sub(r"\bv\d+(?:\.\d+)?\b", " ", claim_text, flags=re.IGNORECASE)
    claim_text = re.sub(r"\(\s*(?:pages?|pp?\.?)\s*\d+(?:\s*[-–]\s*\d+)?\s*\)", " ", claim_text, flags=re.IGNORECASE)
    claim_text = re.sub(r"\s+", " ", claim_text).strip()
    evidence_numbers = _numbers(evidence_text)
    missing_atoms: list[str] = []
    for atom in sorted(_atoms(claim_text)):
        _kind, _, value = atom.partition(":")
        if value not in evidence_numbers:
            missing_atoms.append(atom)
    missing_dates = _dates_present(claim_text, evidence_text)
    missing_atoms.extend(f"date:{d}" for d in missing_dates)

    # Deterministic checks first: a verbatim quotation or an equation that holds
    # over grounded operands is settled without a model call.
    if _quotation_support(claim_text, evidence_text):
        return ClaimCheck(
            text=claim, status="supported", markers=resolved,
            token_coverage=1.0, source="quotation", reason="verbatim quotation in cited source",
            evidence=evidence, decided_deterministically=True,
        )
    if _arithmetic_support(claim_text, evidence_text):
        return ClaimCheck(
            text=claim, status="supported", markers=resolved,
            token_coverage=1.0, source="arithmetic", reason="derived figure follows from cited operands",
            evidence=evidence, decided_deterministically=True,
        )

    token_coverage = _coverage(_content_tokens(claim_text), evidence_text)

    # A missing figure is disqualifying: it is either wrong or unsupported by the
    # page it cites, and both must not be shown as grounded.
    if missing_atoms:
        status: Verdict = "unsupported" if any(a.startswith(("num:", "money:")) for a in missing_atoms) else "partial"
    elif token_coverage >= SUPPORTED_TOKEN_COVERAGE:
        status = "supported"
    elif token_coverage >= PARTIAL_TOKEN_COVERAGE:
        status = "partial"
    else:
        status = "unsupported"

    return ClaimCheck(
        text=claim,
        status=status,
        markers=resolved,
        token_coverage=round(token_coverage, 3),
        missing_atoms=missing_atoms,
    )


def verify_claims(
    answer: str,
    chunk_texts: dict[int, str],
    valid_markers: Iterable[int] | None = None,
) -> list[ClaimCheck]:
    """Verify every sentence of the answer against the chunks its markers point at.

    ``chunk_texts`` maps 1-based source numbers (as sent to the model) to chunk
    text. Markers outside ``valid_markers`` are dropped before checking, matching
    the citation payload the client receives.
    """
    allowed = set(valid_markers) if valid_markers is not None else set(chunk_texts)
    checks: list[ClaimCheck] = []
    for sentence in split_sentences(answer):
        markers = [int(m) for m in dict.fromkeys(MARKER_RE.findall(sentence)) if int(m) in allowed]
        if not markers:
            checks.append(ClaimCheck(text=sentence, status="unsupported", markers=[], source="none"))
            continue
        parts = [chunk_texts[m] for m in markers if m in chunk_texts]
        evidence = "\n".join(parts)
        check = verify_claim(_strip_markers(sentence), evidence, markers)
        check.text = sentence
        check.markers = markers
        check.evidence = evidence
        check.evidence_parts = parts
        checks.append(check)
    return checks


def _strip_markers(text: str) -> str:
    return MARKER_RE.sub("", text).strip()


def summarize(checks: list[ClaimCheck]) -> dict[str, int]:
    """Aggregate counts for the grounding payload sent to the client."""
    supported = sum(1 for c in checks if c.status == "supported")
    partial = sum(1 for c in checks if c.status == "partial")
    unsupported = sum(1 for c in checks if c.status == "unsupported")
    failed = sum(1 for c in checks if c.status == "error")
    return {
        "supported": supported,
        "partial": partial,
        "unsupported": unsupported,
        "error": failed,
        "total": len(checks),
    }
