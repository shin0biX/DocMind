"""Measure the evidence-sufficiency check against the frozen M12 corpus.

Offline analysis only: parses the corpus with the application's own parsers and
chunker, then reports, per question, which of its concepts appear nowhere in the
document it names. The point is calibration — an answerable question that trips
the check would become a false abstention, so the false-positive list matters
more than the detection list.

    PYTHONPATH=backend ../../.venv/bin/python scripts/analyze_sufficiency.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT.parents[1] / "backend"))

from app.services import sufficiency  # noqa: E402
from app.services.chunking import chunk_pages  # noqa: E402
from app.services.ingest import parse_document, parse_pdf, validate_upload  # noqa: E402

QFILE = ROOT / "questions.json"
KEY = ROOT / "private" / "answer_key.json"
OUT = ROOT / "results" / "analysis" / "sufficiency_calibration.json"


def load_documents() -> dict[str, str]:
    docs: dict[str, str] = {}
    for path in sorted((ROOT / "corpus").iterdir()):
        if path.suffix.lower() not in {".pdf", ".docx", ".pptx", ".xlsx"}:
            continue
        if path.suffix.lower() == ".pdf":
            pages = parse_pdf(str(path))
        else:
            mime = validate_upload(path.read_bytes(), path.name)
            pages = parse_document(str(path), mime)
        docs[path.name] = "\n\n".join(chunk.text for chunk in chunk_pages(pages))
    return docs


def main() -> int:
    questions = json.loads(QFILE.read_text())["questions"]
    keyed = json.loads(KEY.read_text())["questions"]
    gold_by_id = {row["id"]: row for row in keyed if isinstance(row, dict) and "id" in row}
    docs = load_documents()

    rows = []
    fp_answerable: list[str] = []
    detected_unanswerable: list[str] = []
    for question in questions:
        gold = gold_by_id.get(question["id"]) or {}
        files = sorted({str(src.get("file")) for src in gold.get("sources") or [] if src.get("file")})
        corpus = "\n\n".join(docs.get(name, "") for name in files)
        terms = sufficiency.content_terms(question["question"])
        absent = [t for t in terms if corpus and t not in sufficiency.normalize(corpus)]
        gold_text = "\n".join(
            str(src.get("quote") or "") for src in gold.get("sources") or [] if isinstance(src, dict)
        )
        gold_absent = [t for t in terms if gold_text and t not in sufficiency.normalize(gold_text)]
        gaps = sufficiency.relation_gaps(question["question"], [corpus]) if corpus else []
        verdict = sufficiency.assess(
            question["question"],
            [gold_text] if gold_text else [corpus[:4000]],
            corpus_texts=[corpus] if corpus else None,
        )
        # What a topical retrieval looks like: a few chunks that mention the
        # subject but may not contain the relation.
        topical = [corpus[i:i + 1500] for i in range(0, min(len(corpus), 6000), 1500)]
        topical_verdict = sufficiency.assess(
            question["question"], topical, corpus_texts=[corpus] if corpus else None
        )
        missing_nouns = sufficiency.absent_attributes(question["question"], [corpus]) if corpus else []
        flagged = len(missing_nouns) >= 2
        row = {
            "id": question["id"],
            "category": question.get("category"),
            "document": ",".join(files),
            "concepts": terms,
            "absent_concepts": absent,
            "gold_absent_concepts": gold_absent,
            "entities": sufficiency.entity_terms(question["question"]),
            "relation_gaps": gaps,
            "gold_sufficient": verdict.sufficient,
            "gold_reason": verdict.reason,
            "topical_sufficient": topical_verdict.sufficient,
            "topical_reason": topical_verdict.reason,
            "coverage": round(verdict.score, 3),
            "missing_attribute_nouns": missing_nouns,
        }
        rows.append(row)
        if question.get("category") != "unanswerable" and flagged:
            fp_answerable.append(question["id"])
        if question.get("category") == "unanswerable" and flagged:
            detected_unanswerable.append(question["id"])

    unanswerable = [q["id"] for q in questions if q.get("category") == "unanswerable"]
    report = {
        "documents": len(docs),
        "questions": len(questions),
        "answerable_with_absent_concept": fp_answerable,
        "unanswerable_detected": detected_unanswerable,
        "unanswerable_total": unanswerable,
        "rows": rows,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(report, indent=2))
    print(json.dumps({k: report[k] for k in (
        "documents", "questions", "answerable_with_absent_concept",
        "unanswerable_detected", "unanswerable_total",
    )}, indent=2))
    for row in rows:
        if row["missing_attribute_nouns"]:
            print(
                f"{row['id']:>4} {row['category']:<18}"
                f" nouns={row['missing_attribute_nouns']} flagged={row['missing_attribute_nouns'].__len__() >= 2}"
            )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
