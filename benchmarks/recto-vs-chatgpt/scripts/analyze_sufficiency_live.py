#!/usr/bin/env python
"""Probe the evidence-sufficiency gate offline against the frozen corpus.

The M12.5 live run never abstained: all five unanswerable questions were answered
and verified. This replays the gate against text parsed from the real corpus, so
the behaviour can be explained without spending a provider call.

    PYTHONPATH=backend ../../.venv/bin/python scripts/analyze_sufficiency_live.py
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def pdf_text(path: Path) -> str:
    import pymupdf

    with pymupdf.open(path) as doc:
        return "\n".join(page.get_text() for page in doc)


def docx_text(path: Path) -> str:
    import docx

    document = docx.Document(str(path))
    parts = [paragraph.text for paragraph in document.paragraphs]
    for table in document.tables:
        for row in table.rows:
            parts.append(" | ".join(cell.text for cell in row.cells))
    return "\n".join(parts)


def xlsx_text(path: Path) -> str:
    import openpyxl

    workbook = openpyxl.load_workbook(str(path), data_only=True)
    parts: list[str] = []
    for sheet in workbook.worksheets:
        parts.append(f"Sheet: {sheet.title}")
        for row in sheet.iter_rows(values_only=True):
            cells = [str(value) for value in row if value is not None]
            if cells:
                parts.append(" | ".join(cells))
    return "\n".join(parts)


def pptx_text(path: Path) -> str:
    from pptx import Presentation

    presentation = Presentation(str(path))
    parts: list[str] = []
    for index, slide in enumerate(presentation.slides, start=1):
        parts.append(f"Slide {index}")
        for shape in slide.shapes:
            if shape.has_text_frame:
                parts.append(shape.text_frame.text)
        notes = getattr(slide, "notes_slide", None)
        if notes is not None and notes.notes_text_frame is not None:
            parts.append(f"Notes: {notes.notes_text_frame.text}")
    return "\n".join(parts)


EXTRACT = {".pdf": pdf_text, ".docx": docx_text, ".xlsx": xlsx_text, ".pptx": pptx_text}


def paragraphs(text: str, size: int = 1200) -> list[str]:
    """Split into retrieval-sized passages so the gate sees realistic evidence."""
    blocks = [block.strip() for block in re.split(r"\n\s*\n", text) if block.strip()]
    out: list[str] = []
    buffer = ""
    for block in blocks:
        if len(buffer) + len(block) <= size:
            buffer = f"{buffer}\n{block}".strip()
            continue
        if buffer:
            out.append(buffer)
        buffer = block
    if buffer:
        out.append(buffer)
    return out


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--corpus", default=str(ROOT / "corpus"))
    parser.add_argument("--questions", default=str(ROOT / "questions.json"))
    parser.add_argument("--key", default=str(ROOT / "private" / "answer_key.json"))
    parser.add_argument("--out", default=str(ROOT / "results" / "analysis" / "m12_6_sufficiency_live.json"))
    args = parser.parse_args()

    from app.services.sufficiency import assess

    corpus_parts: list[str] = []
    for path in sorted(Path(args.corpus).iterdir()):
        extractor = EXTRACT.get(path.suffix.lower())
        if extractor:
            corpus_parts.extend(paragraphs(extractor(path)))
    corpus_texts = corpus_parts

    questions = json.loads(Path(args.questions).read_text())["questions"]
    key = {row["id"]: row for row in json.loads(Path(args.key).read_text())["questions"]}

    rows = []
    for question in questions:
        qid = question["id"]
        expected_abstention = bool(key.get(qid, {}).get("expected_abstention"))
        verdict = assess(
            question["question"],
            corpus_texts[:40],
            corpus_texts=corpus_texts,
            min_coverage=0.35,
        )
        rows.append(
            {
                "id": qid,
                "category": key.get(qid, {}).get("category"),
                "expected_abstention": expected_abstention,
                "sufficient": verdict.sufficient,
                "reason": verdict.reason,
                "coverage": getattr(verdict, "coverage", None),
            }
        )

    unanswerable = [row for row in rows if row["expected_abstention"]]
    answerable = [row for row in rows if not row["expected_abstention"]]
    summary = {
        "passages": len(corpus_texts),
        "unanswerable_flagged": [row["id"] for row in unanswerable if not row["sufficient"]],
        "unanswerable_total": len(unanswerable),
        "answerable_blocked": [row["id"] for row in answerable if not row["sufficient"]],
        "answerable_total": len(answerable),
        "rows": rows,
    }
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(summary, indent=2))
    print(json.dumps({k: v for k, v in summary.items() if k != "rows"}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
