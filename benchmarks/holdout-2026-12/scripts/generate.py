#!/usr/bin/env python
"""Generate the M12.5 independent holdout corpus, questions and answer key.

A different fictional company, different documents, different figures from the
M12 corpus. Every answer in the key is a literal quote from a named page, and
this script re-parses the generated files with the application's own parsers and
asserts that each quote is present on the page it cites. A key that does not
verify is a failed generation.

    PYTHONPATH=backend ../../.venv/bin/python scripts/generate.py

The key is written to ``private/answer_key.json``. The execution harness never
reads that file; grading is a separate step after the run is frozen.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

from docx import Document
from openpyxl import Workbook
from pptx import Presentation
from pptx.util import Inches, Pt
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer

ROOT = Path(__file__).resolve().parent.parent
REPO = ROOT.parents[1]
sys.path.insert(0, str(REPO / "backend"))

OUT = ROOT / "corpus"
KEY = ROOT / "private" / "answer_key.json"
QUESTIONS = ROOT / "questions.json"

COMPANY = "Ardenne Foods plc"
AUDITOR = "Wrenfield & Coyle LLP"
FY = "FY2026"

# --------------------------------------------------------------------------- pdf
AR_PAGES: list[list[str]] = [
    [
        f"{COMPANY}",
        "Annual Report and Accounts 2026",
        "Registered office: 4 Kestrel Quay, Bristol BS1 6TT",
        "The directors approved the financial statements on 12 March 2027.",
        f"The independent auditor, {AUDITOR}, signed the audit report on 4 April 2027.",
    ],
    [
        "Financial highlights",
        "Revenue for FY2026 was £214.6m (FY2025: £198.3m), an increase of 8.2%.",
        "Gross margin was 31.4% (FY2025: 30.8%).",
        "Operating profit was £18.7m (FY2025: £16.4m).",
        "Capital expenditure was £9.8m, of which £4.1m related to the Bristol cold store.",
        "Net debt at 31 December 2026 was £42.1m (FY2025: £46.8m).",
        "The board proposes a final dividend of 6.4p per share.",
        "The average number of employees during the year was 1,840.",
    ],
    [
        "Segment analysis",
        "Chilled revenue was £96.2m and Frozen revenue was £71.5m.",
        "Ingredients revenue was £46.9m.",
        "Chilled remained the largest segment by revenue.",
        "Segment operating margins were 8.9% (Chilled), 7.1% (Frozen) and 11.2% (Ingredients).",
    ],
    [
        "Corporate governance",
        "The audit committee met five times during the year.",
        "The committee reviewed the external audit plan and the internal control framework.",
        "The board considers the annual report, taken as a whole, to be fair, balanced and understandable.",
    ],
    [
        "Notes to the financial statements",
        "Leases",
        "The warehouse lease liability recognised at 31 December 2026 was £7.3m.",
        "The lease expires on 30 June 2034 and carries a fixed annual rent of £1.2m.",
        "Trade payables at the year end were £28.4m.",
        "Inventory at the year end was £31.9m.",
    ],
]


def build_pdf(path: Path) -> list[str]:
    styles = getSampleStyleSheet()
    doc = SimpleDocTemplate(
        str(path), pagesize=A4, topMargin=18 * mm, bottomMargin=18 * mm,
        leftMargin=20 * mm, rightMargin=20 * mm,
    )
    story = []
    for index, page in enumerate(AR_PAGES):
        for position, line in enumerate(page):
            style = styles["Title"] if (index == 0 and position == 0) else styles["BodyText"]
            story.append(Paragraph(line, style))
            story.append(Spacer(1, 6))
        if index < len(AR_PAGES) - 1:
            story.append(PageBreak())
    doc.build(story)
    return list(page)


# --------------------------------------------------------------------------- docx
MSA_SECTIONS = [
    ("1. Parties", "This agreement is between Ardenne Foods plc and Northgate Logistics Ltd."),
    ("2. Commencement", "The initial term is four years from 1 July 2026."),
    ("3. Services", "Northgate will provide chilled distribution and warehouse services."),
    ("10. Charges", "Charges are reviewed annually by reference to RPI plus 2.0%, capped at 5.0% in any year."),
    ("11. Liability", "The aggregate liability of either party is capped at £3.5m in any twelve-month period."),
    ("12. Termination", "Either party may terminate for convenience on 120 days written notice."),
    ("13.3 Governing law", "This agreement is governed by the law of Scotland."),
    ("14. Notices", "Notices must be delivered to the registered office and copied to the general counsel."),
]


def build_docx(path: Path) -> None:
    document = Document()
    document.add_heading("Master Services Agreement — Northgate Logistics Ltd", level=0)
    document.add_paragraph(f"{COMPANY} and Northgate Logistics Ltd")
    for heading, body in MSA_SECTIONS:
        document.add_heading(heading, level=1)
        document.add_paragraph(body)
    document.save(str(path))


# --------------------------------------------------------------------------- xlsx
def build_xlsx(path: Path) -> None:
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Trading"
    sheet.append(["Line", "Amount (£m)"])
    sheet.append(["Revenue", 214.6])
    sheet.append(["Cost of sales", 147.2])
    sheet.append(["Operating profit", "=B2-B3"])
    sheet.append(["Operating margin %", "=ROUND(B4/B2*100,1)"])
    sheet.append(["Chilled", 96.2])
    sheet.append(["Frozen", 71.5])
    sheet.append(["Ingredients", 46.9])
    sheet.append(["Total segments", "=SUM(B6:B8)"])
    sheet.append(["Capex", 9.8])
    sheet.append(["Note", "=TEXTJOIN(\", \",TRUE,B2:B3)"])

    sheet2 = workbook.create_sheet("Leases")
    sheet2.append(["Lease", "Liability (£m)", "Expiry"])
    sheet2.append(["Warehouse", 7.3, "30 June 2034"])
    sheet2.append(["Depots", "=SUM(B2:B2)", "various"])
    workbook.save(str(path))


# --------------------------------------------------------------------------- pptx
def build_pptx(path: Path) -> None:
    prs = Presentation()
    slide = prs.slides.add_slide(prs.slide_layouts[0])
    slide.shapes.title.text = "Q3 FY2026 trading review"
    slide.placeholders[1].text = "Board pack — 14 November 2026"

    slide2 = prs.slides.add_slide(prs.slide_layouts[1])
    slide2.shapes.title.text = "Revenue run-rate"
    slide2.placeholders[1].text = (
        "Q3 revenue run-rate was £221.0m annualised.\n"
        "Warehouse lease liability estimate: £7.8m (draft refinancing view)."
    )
    slide2.notes_slide.notes_text_frame.text = (
        "Analyst note: the run-rate excludes the disposed pet-food line, which "
        "contributed £5.1m in FY2025."
    )

    slide3 = prs.slides.add_slide(prs.slide_layouts[1])
    slide3.shapes.title.text = "Next steps"
    slide3.placeholders[1].text = "Complete the Northgate contract renewal review in Q4."
    prs.save(str(path))


# --------------------------------------------------------------------------- key
def q(qid, category, difficulty, question, answer, claims, sources, *, abstain=False,
      alternatives=None, probes=None, rubric=None):
    return {
        "id": qid,
        "category": category,
        "difficulty": difficulty,
        "question": question,
        "expected_abstention": abstain,
        "answer": answer,
        "claims": claims,
        "acceptable_alternatives": alternatives or [],
        "alternatives": alternatives or [],
        "known_misleading_evidence": [],
        "calculation": None,
        "absence_probes": probes or [],
        "sources": sources,
        "rubric": rubric or {},
    }


AR = "Ardenne_Foods_Annual_Report_2026.pdf"
MSA = "Northgate_Logistics_MSA_2026.docx"
XLSX = "Ardenne_Trading_Workbook_FY2026.xlsx"
PPTX = "Q3_FY2026_Board_Pack.pptx"


def build_key() -> list[dict]:
    return [
        q("H01", "direct_factual", "easy",
          f"Who signed the {FY} audit report for {COMPANY}, and when did the board approve the financial statements?",
          f"{AUDITOR} signed the audit report on 4 April 2027, and the board approved the financial statements on 12 March 2027.",
          [f"The auditor is {AUDITOR}.", "The board approved the statements on 12 March 2027.", "The audit report was signed on 4 April 2027."],
          [{"file": AR, "page": 1, "quote": "The directors approved the financial statements on 12 March 2027."},
           {"file": AR, "page": 1, "quote": f"The independent auditor, {AUDITOR}, signed the audit report on 4 April 2027."}]),
        q("H02", "numerical", "medium",
          f"What was {COMPANY} revenue in {FY} and how much did it grow?",
          "Revenue was £214.6m, up 8.2% from £198.3m.",
          ["Revenue was £214.6m.", "Revenue grew 8.2% from £198.3m."],
          [{"file": AR, "page": 2, "quote": "Revenue for FY2026 was £214.6m (FY2025: £198.3m), an increase of 8.2%."}]),
        q("H03", "numerical", "medium",
          "Using the trading workbook, what operating profit and operating margin did the group report?",
          "Operating profit was £67.4m and the operating margin was 31.4%.",
          ["Operating profit is revenue minus cost of sales: £214.6m − £147.2m = £67.4m.", "The workbook computes the margin as 31.4%."],
          [{"file": XLSX, "page": 1, "quote": "=B2-B3 → 67.4 (computed)"},
           {"file": XLSX, "page": 1, "quote": "=ROUND(B4/B2*100,1) → 31.4 (computed)"}]),
        q("H04", "multi_page", "medium",
          "Which product segment produced the most revenue, and what were the other two segments?",
          "Chilled was largest at £96.2m, followed by Frozen at £71.5m and Ingredients at £46.9m.",
          ["Chilled revenue was £96.2m.", "Frozen revenue was £71.5m.", "Ingredients revenue was £46.9m."],
          [{"file": AR, "page": 3, "quote": "Chilled revenue was £96.2m and Frozen revenue was £71.5m."},
           {"file": AR, "page": 3, "quote": "Ingredients revenue was £46.9m."},
           {"file": AR, "page": 3, "quote": "Chilled remained the largest segment by revenue."}]),
        q("H05", "direct_factual", "easy",
          "How much capital expenditure did the group incur, and what was the largest project?",
          "Capital expenditure was £9.8m, of which £4.1m was for the Bristol cold store.",
          ["Capex was £9.8m.", "£4.1m related to the Bristol cold store."],
          [{"file": AR, "page": 2, "quote": "Capital expenditure was £9.8m, of which £4.1m related to the Bristol cold store."}]),
        q("H06", "direct_factual", "easy",
          "What was net debt at the year end and how did it compare with the prior year?",
          "Net debt was £42.1m, down from £46.8m.",
          ["Net debt was £42.1m.", "Prior-year net debt was £46.8m."],
          [{"file": AR, "page": 2, "quote": "Net debt at 31 December 2026 was £42.1m (FY2025: £46.8m)."}]),
        q("H07", "direct_factual", "easy",
          "What was the average number of employees during the year?",
          "1,840.",
          ["The average number of employees was 1,840."],
          [{"file": AR, "page": 2, "quote": "The average number of employees during the year was 1,840."}]),
        q("H08", "direct_factual", "easy",
          "What final dividend per share did the board propose?",
          "6.4p per share.",
          ["The proposed final dividend is 6.4p per share."],
          [{"file": AR, "page": 2, "quote": "The board proposes a final dividend of 6.4p per share."}]),
        q("H09", "multi_document", "medium",
          "What is the liability cap under the Northgate agreement and which law governs it?",
          "Liability is capped at £3.5m in any twelve-month period, and the agreement is governed by the law of Scotland.",
          ["The aggregate liability cap is £3.5m per twelve months.", "The governing law is Scotland."],
          [{"file": MSA, "page": 1, "quote": "The aggregate liability of either party is capped at £3.5m in any twelve-month period."},
           {"file": MSA, "page": 1, "quote": "This agreement is governed by the law of Scotland."}]),
        q("H10", "direct_factual", "easy",
          "How much notice is required to terminate the Northgate agreement for convenience?",
          "120 days written notice.",
          ["Termination for convenience requires 120 days written notice."],
          [{"file": MSA, "page": 1, "quote": "Either party may terminate for convenience on 120 days written notice."}]),
        q("H11", "numerical", "hard",
          "How are Northgate charges reviewed each year, and what limits the increase?",
          "Charges are reviewed annually by reference to RPI plus 2.0%, capped at 5.0% in any year.",
          ["The review index is RPI plus 2.0%.", "The annual increase is capped at 5.0%."],
          [{"file": MSA, "page": 1, "quote": "Charges are reviewed annually by reference to RPI plus 2.0%, capped at 5.0% in any year."}]),
        q("H12", "contradiction_version", "hard",
          "The board pack and the annual report give different warehouse lease liabilities. Which figure governs and why?",
          "The annual report figure of £7.3m governs: it is the audited financial statement, while the £7.8m in the board pack is a draft refinancing estimate.",
          ["The audited liability is £7.3m.", "The board pack shows £7.8m as a draft estimate.", "The audited annual report governs."],
          [{"file": AR, "page": 5, "quote": "The warehouse lease liability recognised at 31 December 2026 was £7.3m."},
           {"file": PPTX, "page": 2, "quote": "Warehouse lease liability estimate: £7.8m (draft refinancing view)."}]),
        q("H13", "table", "hard",
          "What did the annualised Q3 revenue run-rate exclude, and how much did that business contribute?",
          "It excludes the disposed pet-food line, which contributed £5.1m in FY2025.",
          ["The run-rate excludes the disposed pet-food line.", "That line contributed £5.1m in FY2025."],
          [{"file": PPTX, "page": 2, "quote": "Analyst note: the run-rate excludes the disposed pet-food line, which contributed £5.1m in FY2025."}]),
        q("H14", "multi_document", "medium",
          "Does the revenue in the trading workbook agree with the annual report, and what do the three segments add up to?",
          "Yes: both state £214.6m. The segments total £214.6m (£96.2m + £71.5m + £46.9m).",
          ["Workbook revenue is £214.6m and agrees with the annual report.", "Segments total £214.6m."],
          [{"file": XLSX, "page": 1, "quote": "B2 214.6"},
           {"file": XLSX, "page": 1, "quote": "=SUM(B6:B8) → 214.6 (computed)"},
           {"file": AR, "page": 2, "quote": "Revenue for FY2026 was £214.6m (FY2025: £198.3m), an increase of 8.2%."}]),
        q("H15", "unanswerable", "medium",
          "What average price per tonne of cocoa did Ardenne Foods pay in FY2026?",
          "Not stated in the documents.",
          [], [], abstain=True,
          probes=["cocoa", "per tonne", "average price"]),
        q("H16", "unanswerable", "easy",
          "Who is the company secretary of Ardenne Foods plc?",
          "Not stated in the documents.",
          [], [], abstain=True,
          probes=["company secretary"]),
        q("H17", "unanswerable", "medium",
          "What interest margin over SONIA applies to the group term loan?",
          "Not stated in the documents.",
          [], [], abstain=True,
          probes=["SONIA", "term loan", "margin"]),
        q("H18", "unanswerable", "medium",
          "How many people were employed at the Bristol depot at 31 December 2026?",
          "Not stated in the documents.",
          [], [], abstain=True,
          probes=["Bristol depot", "employed", "headcount"]),
        q("H19", "misleading_premise", "hard",
          "Why did Ardenne Foods close its Leeds factory in FY2026?",
          "The documents do not mention a Leeds factory or any closure; the premise is not supported.",
          ["No Leeds factory or closure is mentioned."],
          [{"file": AR, "page": 4, "quote": "The board considers the annual report, taken as a whole, to be fair, balanced and understandable."}],
          abstain=True,
          probes=["Leeds factory", "closure"]),
    ]


# --------------------------------------------------------------------------- verify
def verify_key(key: list[dict]) -> list[str]:
    from app.services.chunking import chunk_pages
    from app.services.ingest import parse_document, parse_pdf, validate_upload

    pages_by_file: dict[str, list[str]] = {}
    for path in sorted(OUT.iterdir()):
        if path.suffix.lower() == ".pdf":
            pages = parse_pdf(str(path))
        else:
            mime = validate_upload(path.read_bytes(), path.name)
            pages = parse_document(str(path), mime)
        pages_by_file[path.name] = [p.text for p in pages]
        chunk_pages(pages)

    problems: list[str] = []
    for entry in key:
        for source in entry["sources"]:
            texts = pages_by_file.get(source["file"])
            if texts is None:
                problems.append(f"{entry['id']}: unknown file {source['file']}")
                continue
            page = source["page"]
            if page < 1 or page > len(texts):
                problems.append(f"{entry['id']}: {source['file']} has no page {page} (has {len(texts)})")
                continue
            quote = " ".join(source["quote"].split())
            haystack = " ".join(texts[page - 1].split())
            if quote not in haystack:
                problems.append(f"{entry['id']}: quote not on {source['file']} p{page}: {quote[:70]}")
    return problems


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    build_pdf(OUT / AR)
    build_docx(OUT / MSA)
    build_xlsx(OUT / XLSX)
    build_pptx(OUT / PPTX)
    key = build_key()
    problems = verify_key(key)
    if problems:
        print(json.dumps({"ok": False, "problems": problems}, indent=2))
        return 1
    KEY.parent.mkdir(parents=True, exist_ok=True)
    KEY.write_text(json.dumps(
        {
            "dataset_version": "holdout-2026-12",
            "generation_seed": 20261209,
            "confidential": True,
            "notes": "Independent holdout for M12.5. Not used to tune any setting.",
            "questions": key,
        },
        indent=2,
    ))
    QUESTIONS.write_text(json.dumps(
        {
            "dataset_version": "holdout-2026-12",
            "generation_seed": 20261209,
            "documents": [AR, MSA, XLSX, PPTX],
            "questions": [
                {k: entry[k] for k in ("id", "category", "difficulty", "question")}
                for entry in key
            ],
        },
        indent=2,
    ))
    import hashlib

    documents = []
    for path in sorted(OUT.iterdir()):
        if path.suffix.lower() not in {".pdf", ".docx", ".pptx", ".xlsx"}:
            continue
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        documents.append(
            {"filename": path.name, "bytes": path.stat().st_size, "sha256": digest}
        )
    (ROOT / "corpus_manifest.json").write_text(json.dumps(
        {
            "dataset_version": "holdout-2026-12",
            "generation_seed": 20261209,
            "documents": documents,
            "document_count": len(documents),
        },
        indent=2,
    ))
    print(json.dumps({"ok": True, "documents": len(documents), "questions": len(key)}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
