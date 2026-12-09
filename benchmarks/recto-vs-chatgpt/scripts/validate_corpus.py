#!/usr/bin/env python3
"""Validate the benchmark corpus against the private answer key.

This is the gate that makes the answer key independently verifiable. It does not
trust the generator: it re-opens every produced file, extracts its text and
values, and checks that each cited quotation actually appears at the location the
key claims. It also recomputes every calculation from the source figures, proves
that the unanswerable questions' probes are absent from the whole corpus, and
scans for answer-key leakage.

Usage:
    python scripts/validate_corpus.py [--corpus DIR] [--freeze]
Exit code 0 only when every check passes.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))

import facts as F  # noqa: E402

CATEGORIES = [
    "direct_factual",
    "numerical",
    "multi_document",
    "contradiction_version",
    "unanswerable",
    "citation_evidence",
    "misleading_premise",
]

REQUIRED_FILES = [
    "FY2025_Annual_Report.pdf",
    "FY2026_Annual_Report.pdf",
    "Financial_Statements_FY2026.xlsx",
    "Supplier_Agreement_Original_2023.pdf",
    "Supplier_Agreement_Revised_2026.docx",
    "Procurement_and_Compliance_Policy.pdf",
    "Internal_Audit_Report_2026.pdf",
    "Product_Technical_Specifications.pdf",
    "Board_Meeting_Minutes_2026.docx",
    "Q3_2026_Business_Review.pptx",
]

PAGE_RANGES = {
    "FY2025_Annual_Report.pdf": (15, 20),
    "FY2026_Annual_Report.pdf": (15, 20),
    "Supplier_Agreement_Original_2023.pdf": (8, 10),
    "Supplier_Agreement_Revised_2026.docx": (8, 10),
    "Procurement_and_Compliance_Policy.pdf": (8, 12),
    "Internal_Audit_Report_2026.pdf": (10, 15),
    "Product_Technical_Specifications.pdf": (8, 10),
    "Board_Meeting_Minutes_2026.docx": (5, 8),
}

LEAK_MARKERS = [
    "answer key",
    "answer_key",
    "ground truth",
    "expected answer",
    "benchmark answer",
    "Q01",
    "Q35",
    "required claims",
    "scoring rubric",
]


def normalize(text: str) -> str:
    text = unicodedata.normalize("NFKC", text)
    text = text.replace("\u2019", "'").replace("\u2018", "'")
    text = text.replace("\u201c", '"').replace("\u201d", '"')
    text = text.replace("\u2013", "-").replace("\u2014", "-").replace("\u2212", "-")
    text = text.replace("\u00a0", " ")
    text = re.sub(r"\s+", " ", text)
    return text.strip().casefold()


class DocumentText:
    """Text extracted from a produced file, with its locators."""

    def __init__(self, path: Path, kind: str):
        self.path = path
        self.kind = kind
        self.pages: list[str] = []
        self.slides: list[str] = []
        self.units: list[tuple[str, str]] = []  # (style, text) for docx
        self.cells: dict[tuple[str, str], object] = {}
        self.sheet_text: dict[str, str] = {}
        self._load()

    def _load(self) -> None:
        if self.kind == "pdf":
            import pymupdf
            with pymupdf.open(self.path) as pdf:
                self.pages = [normalize(page.get_text()) for page in pdf]
        elif self.kind == "docx":
            from docx import Document
            from docx.table import Table
            from docx.text.paragraph import Paragraph

            document = Document(self.path)
            body = document.element.body
            for child in body.iterchildren():
                tag = child.tag.rsplit("}", 1)[-1]
                if tag == "p":
                    paragraph = Paragraph(child, document)
                    style = paragraph.style.name if paragraph.style is not None else ""
                    self.units.append((style, normalize(paragraph.text)))
                elif tag == "tbl":
                    table = Table(child, document)
                    for row in table.rows:
                        cells = [normalize(cell.text) for cell in row.cells]
                        self.units.append(("table", " ".join(cells)))
        elif self.kind == "pptx":
            from pptx import Presentation
            prs = Presentation(self.path)
            for slide in prs.slides:
                parts = []
                for shape in slide.shapes:
                    if shape.has_text_frame:
                        parts.append(shape.text_frame.text)
                    if getattr(shape, "has_table", False) and shape.has_table:
                        for row in shape.table.rows:
                            parts.append(" ".join(cell.text for cell in row.cells))
                if slide.has_notes_slide:
                    parts.append(slide.notes_slide.notes_text_frame.text)
                self.slides.append(normalize("\n".join(parts)))
        elif self.kind == "xlsx":
            from openpyxl import load_workbook
            wb = load_workbook(self.path, data_only=False)
            for ws in wb.worksheets:
                values = []
                for row in ws.iter_rows():
                    for cell in row:
                        if cell.value is not None:
                            self.cells[(ws.title, cell.coordinate)] = cell.value
                            values.append(str(cell.value))
                self.sheet_text[ws.title] = normalize(" ".join(values))
        else:
            raise ValueError(self.kind)

    # -- locators -------------------------------------------------------
    def full_text(self) -> str:
        if self.kind == "pdf":
            return normalize(" ".join(self.pages))
        if self.kind == "docx":
            return normalize(" ".join(text for _, text in self.units))
        if self.kind == "pptx":
            return normalize(" ".join(self.slides))
        return normalize(" ".join(self.sheet_text.values()))

    def find_page(self, quote: str) -> list[int]:
        return [i + 1 for i, page in enumerate(self.pages) if quote in page]

    def find_slide(self, quote: str) -> list[int]:
        return [i + 1 for i, slide in enumerate(self.slides) if quote in slide]

    def check_docx_section(self, section: str, quote: str) -> tuple[bool, str]:
        heading = normalize(section)
        start = None
        for idx, (style, text) in enumerate(self.units):
            if heading and heading in text and ("Heading" in style or style == "Title"):
                start = idx
                break
        if start is None:
            return False, f"section heading '{section}' not found"
        for idx in range(start, len(self.units)):
            style, text = self.units[idx]
            if idx > start and "Heading" in style:
                return False, f"quote not found under section '{section}'"
            if quote in text:
                return True, f"found under '{section}'"
        return False, f"quote not found under section '{section}'"

    def cell_value(self, sheet: str, cell: str) -> object:
        return self.cells.get((sheet, cell))


def evaluate_workbook(path: Path) -> dict[tuple[str, str], float]:
    """Evaluate the workbook's arithmetic formulas (SUM ranges and cell maths)."""
    from openpyxl import load_workbook
    from openpyxl.utils import range_boundaries

    wb = load_workbook(path, data_only=False)
    raw = {}
    for ws in wb.worksheets:
        for row in ws.iter_rows():
            for cell in row:
                if cell.value is not None:
                    raw[(ws.title, cell.coordinate)] = cell.value

    cache: dict[tuple[str, str], float] = {}

    def resolve(sheet: str, ref: str) -> float:
        key = (sheet, ref.replace("$", ""))
        if key in cache:
            return cache[key]
        value = raw.get(key, 0)
        if isinstance(value, str) and value.startswith("="):
            result = eval_formula(sheet, value[1:])
        elif isinstance(value, (int, float)):
            result = float(value)
        else:
            result = 0.0
        cache[key] = result
        return result

    def eval_formula(sheet: str, formula: str) -> float:
        text = formula

        def sum_repl(match: re.Match) -> str:
            bounds = range_boundaries(match.group(1))
            min_col, min_row, max_col, max_row = bounds
            total = 0.0
            for row in range(min_row, max_row + 1):
                for col in range(min_col, max_col + 1):
                    from openpyxl.utils import get_column_letter
                    total += resolve(sheet, f"{get_column_letter(col)}{row}")
            return repr(total)

        text = re.sub(r"SUM\(([A-Z0-9]+:[A-Z0-9]+)\)", sum_repl, text)

        def ref_repl(match: re.Match) -> str:
            return repr(resolve(sheet, match.group(0)))

        text = re.sub(r"\$?[A-Z]{1,2}\$?\d{1,4}", ref_repl, text)
        if not re.fullmatch(r"[-0-9+*/(). ]+", text):
            raise ValueError(f"unsupported formula: {formula} -> {text}")
        return float(eval(text, {"__builtins__": {}}, {}))

    for (sheet, cell), value in list(raw.items()):
        if isinstance(value, str) and value.startswith("="):
            resolve(sheet, cell)
    return cache


# --- numeric checks (independent recomputation from the fact model) -------------
NUMERIC_CHECKS = {
    "Q06": ("revenue growth FY2026 vs FY2025", lambda: F.DERIVED["revenue_growth_2026"], 5.13, 0.02),
    "Q07": ("gross margin FY2026", lambda: F.DERIVED["gross_margin_2026"], 34.15, 0.02),
    "Q08": ("inventory days FY2026", lambda: F.DERIVED["inventory_days_2026"], 67.2, 0.15),
    "Q09": ("Tarnwell rebate FY2026", lambda: F.REBATE_2026, 179_400, 1),
    "Q10": ("Tarnwell share of cost of sales", lambda: F.DERIVED["tarnwell_share_of_cogs"], 17.44, 0.02),
    "Q12": ("Q3 service credit", lambda: F.DERIVED["service_credit_q3"], 67_200, 1),
    "Q18": ("annualised saving at the deed rate", lambda: F.DERIVED["saving_at_deed_rate"], 747_500, 1_000),
    "Q27": ("FY2026 operating profit", lambda: F.IS[2026]["operating_profit"], 13_610, 0.5),
}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--corpus", default=str(ROOT / "corpus"))
    parser.add_argument("--questions", default=str(ROOT / "questions.json"))
    parser.add_argument("--key", default=str(ROOT / "private" / "answer_key.json"))
    parser.add_argument("--freeze", action="store_true", help="write private/dataset_freeze.json")
    parser.add_argument("--quiet", action="store_true")
    args = parser.parse_args()

    corpus = Path(args.corpus)
    questions = json.loads(Path(args.questions).read_text(encoding="utf-8"))
    key = json.loads(Path(args.key).read_text(encoding="utf-8"))
    manifest = json.loads((ROOT / "corpus_manifest.json").read_text(encoding="utf-8"))

    errors: list[str] = []
    warnings: list[str] = []

    # --- 1. files, hashes, page counts -----------------------------------------
    file_report = {}
    manifest_by_name = {entry["filename"]: entry for entry in manifest["documents"]}
    for name in REQUIRED_FILES:
        path = corpus / name
        if not path.exists():
            errors.append(f"missing corpus file: {name}")
            continue
        entry = manifest_by_name.get(name)
        if entry is None:
            errors.append(f"file not present in manifest: {name}")
            continue
        actual_hash = sha256(path)
        if actual_hash != entry["sha256"]:
            errors.append(f"hash mismatch for {name} (manifest is stale)")
        file_report[name] = {
            "bytes": path.stat().st_size,
            "sha256": actual_hash,
            "pages": entry.get("pages") or entry.get("pages_converted"),
            "slides": entry.get("slides"),
            "sheets": entry.get("sheets"),
        }

    for name, (low, high) in PAGE_RANGES.items():
        info = file_report.get(name)
        if not info:
            continue
        pages = info["pages"]
        if pages is None:
            warnings.append(f"{name}: page count unavailable")
        elif not (low <= pages <= high):
            errors.append(f"{name}: {pages} pages outside required range {low}-{high}")

    # --- 2. load documents ------------------------------------------------------
    kinds = {
        ".pdf": "pdf", ".docx": "docx", ".pptx": "pptx", ".xlsx": "xlsx",
    }
    docs: dict[str, DocumentText] = {}
    for name in REQUIRED_FILES:
        path = corpus / name
        if path.exists():
            docs[name] = DocumentText(path, kinds[path.suffix])
    workbook_values = evaluate_workbook(corpus / "Financial_Statements_FY2026.xlsx")

    # --- 3. question set shape --------------------------------------------------
    ids = [q["id"] for q in questions["questions"]]
    if len(ids) != 35:
        errors.append(f"expected 35 questions, found {len(ids)}")
    if len(set(ids)) != len(ids):
        errors.append("duplicate question ids")
    per_category = {c: 0 for c in CATEGORIES}
    for question in questions["questions"]:
        if question["category"] not in per_category:
            errors.append(f"{question['id']}: unknown category {question['category']}")
        else:
            per_category[question["category"]] += 1
        if question["difficulty"] not in ("easy", "medium", "hard"):
            errors.append(f"{question['id']}: invalid difficulty")
    for category, count in per_category.items():
        if count != 5:
            errors.append(f"category {category} has {count} questions, expected 5")

    key_by_id = {entry["id"]: entry for entry in key["questions"]}
    if set(key_by_id) != set(ids):
        missing = set(ids) - set(key_by_id)
        extra = set(key_by_id) - set(ids)
        if missing:
            errors.append(f"answer key missing: {sorted(missing)}")
        if extra:
            errors.append(f"answer key has unknown ids: {sorted(extra)}")

    # --- 4. every citation resolves --------------------------------------------
    resolutions = {}
    normalised_corpus = {name: doc.full_text() for name, doc in docs.items()}

    for entry in key["questions"]:
        qid = entry["id"]
        checks = []
        ok_all = True
        if not entry.get("sources"):
            checks.append({"ok": False, "detail": "no sources recorded"})
            ok_all = False
        for source in entry.get("sources", []):
            name = source["file"]
            quote = normalize(source["quote"])
            doc = docs.get(name)
            if doc is None:
                checks.append({"ok": False, "file": name, "detail": "file missing"})
                ok_all = False
                continue
            if not quote:
                checks.append({"ok": False, "file": name, "detail": "empty quote"})
                ok_all = False
                continue
            found = quote in doc.full_text()
            detail = {"file": name, "quote_found": found}
            ok = found
            if doc.kind == "pdf" and source.get("page") is not None:
                pages = doc.find_page(quote)
                detail["claimed_page"] = source["page"]
                detail["found_on_pages"] = pages
                ok = ok and source["page"] in pages
                if found and source["page"] not in pages:
                    detail["detail"] = f"quote found on pages {pages}, not {source['page']}"
            if doc.kind == "pptx" and source.get("slide") is not None:
                slides = doc.find_slide(quote)
                detail["claimed_slide"] = source["slide"]
                detail["found_on_slides"] = slides
                ok = ok and source["slide"] in slides
            if doc.kind == "docx" and source.get("section"):
                section_ok, section_detail = doc.check_docx_section(source["section"], quote)
                detail["section"] = source["section"]
                detail["section_check"] = section_detail
                ok = ok and section_ok
            if doc.kind == "xlsx":
                sheet = source.get("sheet")
                cell = source.get("cell")
                if sheet and sheet not in doc.sheet_text:
                    ok = False
                    detail["detail"] = f"sheet {sheet} not found"
                elif sheet:
                    ok = ok and quote in doc.sheet_text[sheet]
                if sheet and cell:
                    computed = workbook_values.get((sheet, cell.replace("$", "")))
                    stored = doc.cell_value(sheet, cell.replace("$", ""))
                    detail["cell"] = f"{sheet}!{cell}"
                    detail["cell_computed"] = computed
                    detail["cell_stored"] = stored if not isinstance(stored, str) or not stored.startswith("=") else "formula"
                    if source.get("cell_value") is not None and computed is None:
                        detail["detail"] = f"cell {cell} has no computed value"
                        ok = False
                    elif source.get("cell_value") is not None:
                        ok = ok and abs(float(source["cell_value"]) - float(computed)) < 0.01
            checks.append({"ok": ok, **detail})
            ok_all = ok_all and ok

        # calculation checks
        calc = entry.get("calculation")
        if calc and calc.get("numeric") is not None:
            check = NUMERIC_CHECKS.get(qid)
            if check is None:
                errors.append(f"{qid}: numeric answer has no programmatic check")
                ok_all = False
            else:
                label, fn, expected, tolerance = check
                computed = fn()
                detail = {
                    "ok": abs(float(computed) - float(expected)) <= tolerance,
                    "label": label,
                    "computed": computed,
                    "expected_in_check": expected,
                    "stated_in_key": calc["numeric"],
                    "tolerance": tolerance,
                }
                detail["ok"] = detail["ok"] and abs(float(calc["numeric"]) - float(expected)) <= tolerance
                checks.append(detail)
                ok_all = ok_all and detail["ok"]

        # absence probes for unanswerable items
        if entry.get("expected_abstention"):
            probes = entry.get("absence_probes") or []
            if not probes:
                errors.append(f"{qid}: unanswerable question without absence probes")
                ok_all = False
            for probe in probes:
                needle = normalize(probe)
                hits = [name for name, text in normalised_corpus.items() if needle in text]
                detail = {"ok": not hits, "probe": probe, "found_in": hits}
                checks.append(detail)
                ok_all = ok_all and detail["ok"]

        resolutions[qid] = {"ok": ok_all, "checks": checks}
        if not ok_all:
            errors.append(f"{qid}: citation or numeric verification failed")

    # --- 5. answer-key leakage --------------------------------------------------
    leakage = {}
    for name, text in normalised_corpus.items():
        hits = [marker for marker in LEAK_MARKERS if normalize(marker) in text]
        leakage[name] = hits
        if hits:
            errors.append(f"{name}: possible answer-key leakage {hits}")

    # --- 6. rubric / protocol presence -----------------------------------------
    for required in ("scoring_rubric.md", "benchmark_protocol.md", "README.md"):
        if not (ROOT / required).exists():
            warnings.append(f"{required} not written yet")

    # --- 7. write report --------------------------------------------------------
    report = {
        "dataset_version": manifest["dataset_version"],
        "validated_at": "2026-12-08T00:00:00Z",
        "questions_checked": len(key["questions"]),
        "questions_passed": sum(1 for r in resolutions.values() if r["ok"]),
        "files": file_report,
        "leakage_scan": leakage,
        "workbook_cells_evaluated": len(workbook_values),
        "results": resolutions,
        "errors": errors,
        "warnings": warnings,
        "ok": not errors,
    }
    private = ROOT / "private"
    private.mkdir(exist_ok=True)
    (private / "source_validation.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

    if args.freeze:
        frozen = {}
        for relative in [
            "questions.json",
            "questions.md",
            "scoring_rubric.md",
            "benchmark_protocol.md",
            "corpus_manifest.json",
            "private/answer_key.json",
            "private/answer_key.md",
            "score_template.csv",
        ]:
            path = ROOT / relative
            if path.exists():
                frozen[relative] = {"sha256": sha256(path), "bytes": path.stat().st_size}
        freeze = {
            "dataset_version": manifest["dataset_version"],
            "generation_seed": manifest["generation_seed"],
            "corpus_combined_sha256": manifest["combined_sha256"],
            "artefacts": frozen,
            "note": "Frozen before competitive testing. Do not edit the corpus, questions, rubric "
                    "or answer key after this file is produced without regenerating the dataset.",
        }
        (private / "dataset_freeze.json").write_text(json.dumps(freeze, indent=2) + "\n", encoding="utf-8")

    if not args.quiet:
        print(f"questions: {report['questions_passed']}/{report['questions_checked']} passed")
        print(f"files: {len(file_report)} checked")
        for name, info in file_report.items():
            print(f"  {name:<44} {info['pages'] or info['slides']} pages/slides  {info['sha256'][:12]}")
        for warning in warnings:
            print(f"warning: {warning}")
        for error in errors:
            print(f"ERROR: {error}")
        print("OK" if report["ok"] else f"FAILED ({len(errors)} errors)")
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
