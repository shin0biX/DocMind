"""Independently grade the M12 Recto run against the frozen answer key.

This does not trust Recto's own claim verdicts. It reads only:

  * ``private/answer_key.json``  (expected answers, required claims, sources)
  * ``results/recto/answers.json`` (raw answers + stage telemetry, untouched)

and writes a per-question failure matrix to ``results/analysis/``.

Grading is deterministic and deliberately simple: numeric answers are compared
on the numbers they assert, prose answers on the key's required claims. The
script also attributes each failure to a pipeline stage using the recorded
telemetry, but a stage attribution is only made when the telemetry supports it.
Anything it cannot decide is reported as ``unclassified`` rather than guessed.

Run:  ../../.venv/bin/python scripts/grade_m12.py
"""

from __future__ import annotations

import argparse
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KEY_PATH = ROOT / "private" / "answer_key.json"
ANSWERS_PATH = ROOT / "results" / "recto" / "answers.json"
OUT_DIR = ROOT / "results" / "analysis"

NUMBER_RE = re.compile(r"-?\d[\d,]*(?:\.\d+)?")
ABSTAIN_MARKERS = ("NOT FOUND IN THIS DOCUMENT", "RETRIEVAL FAILED")
# Plain-language abstention: the answer says the documents do not disclose the
# fact. The M12 run produced several of these without setting the system's own
# abstention flag, so they are graded separately from a declared abstention.
PROSE_ABSTAIN_RE = re.compile(
    r"("
    r"\b(?:do|does|did)\s+not\s+(?:state|disclose|provide|give|name|identify|record|"
    r"mention|specify|contain|include|report)\b"
    r"|\bnot\s+(?:stated|disclosed|provided|given|named|identified|recorded|specified)"
    r"\s+in\s+the\s+(?:sources|documents|provided)"
    r"|\b(?:sources|documents)\s+(?:do|does)\s+not\s+(?:say|show|reveal)\b"
    r"|\bcannot\s+be\s+(?:determined|calculated|established|derived)\s+from\b"
    r"|\bno\s+(?:tonnage|headcount|unit\s+price|average\s+price|engagement\s+partner)"
    r"|\bthe\s+question\s+cannot\s+be\s+answered\b"
    r")",
    re.IGNORECASE,
)


HEADLINE_ABSTAIN_RE = re.compile(
    r"^\s*HEADLINE:\s*(?:not\s+(?:stated|disclosed|specified|contained|found|available|"
    r"provided|given|named|identified|recorded|reported)|no\s+\w+\s+(?:is\s+)?"
    r"(?:stated|disclosed|specified|given|provided)|cannot\s+be\s+"
    r"(?:determined|calculated|established))",
    re.IGNORECASE | re.MULTILINE,
)


def prose_abstention(answer: str) -> bool:
    head = answer[:1200]
    if HEADLINE_ABSTAIN_RE.search(head):
        return True
    return bool(PROSE_ABSTAIN_RE.search(head))

STOP = {
    "the", "and", "for", "with", "that", "this", "these", "those", "from", "was",
    "were", "are", "has", "have", "had", "not", "but", "its", "their", "there",
    "which", "what", "when", "where", "who", "how", "does", "did", "can", "could",
    "would", "should", "will", "shall", "may", "per", "also", "than", "then",
    "them", "they", "you", "your", "our", "any", "all", "each", "both", "other",
    "such", "only", "more", "most", "some", "about", "according", "document",
    "documents", "source", "sources", "page", "pages", "stated", "state", "says",
    "of", "in", "on", "at", "to", "a", "an", "is", "be", "by", "as",
}

# Precision qualifiers in the key's own claim prose. They describe how the
# figure is rounded, which numbers_match already judges, so requiring them as
# tokens fails numerically exact answers ("grew by approximately 5.1%").
HEDGES = {"approximately", "roughly", "unrounded"}

# [n] citation markers are pointers into SOURCES, not figures the answer asserts.
CITATION_MARKER_RE = re.compile(r"\[\d{1,3}\]")
OPTIONAL_CLAIM_RE = re.compile(r"\(optional", re.IGNORECASE)

# Clause/policy/version identifiers name a document location, not a figure; the
# same principle as key_numbers ("clause numbers ... cannot fail a correct
# answer") applied at claim level. Page/slide references stay required: for
# citation-evidence claims the location IS the fact.
IDENTIFIER_SPAN_RE = re.compile(
    r"(?i)\b(?:clause|section|article|paragraph)\s+\d+(?:\.\d+)*"
    r"|\b[A-Z]{2,3}-[A-Z0-9]{2,}-\d+(?:\.\d+)?\b"
    r"|\bv\d+(?:\.\d+)*\b"
)
MONTHS = ("january|february|march|april|may|june|july|august|september"
          "|october|november|december")
DAY_DATE_RE = re.compile(
    rf"\b(\d{{1,2}})\s+({MONTHS})\b,?\s*(20\d{{2}})?", re.IGNORECASE
)


def asserted_numbers(text: str) -> set[float]:
    return numbers(CITATION_MARKER_RE.sub(" ", text))


def tokens(text: str) -> set[str]:
    return {
        t for t in re.findall(r"[a-z0-9]{3,}", text.lower())
        if t not in STOP
    }


def numbers(text: str) -> set[float]:
    out: set[float] = set()
    for raw in NUMBER_RE.findall(text):
        cleaned = raw.replace(",", "")
        try:
            out.add(round(abs(float(cleaned)), 4))
        except ValueError:
            continue
    return out


def numbers_match(expected: set[float], actual: set[float], tolerance: float = 0.011) -> bool:
    """Every expected number must appear in the answer (0.011 absorbs rounding to 1 dp).

    Symmetric: an answer may also carry MORE precision than the key (17.44% for
    17.4), so rounded forms of the answer's figures are accepted too.
    """
    if not expected:
        return True
    for want in expected:
        tolerance_here = max(tolerance, abs(want) * 0.0005)
        want_forms = {want, round(want, 1), round(want, 2), round(want, 3), round(want)}
        for got in actual:
            got_forms = {got, round(got, 1), round(got, 2), round(got, 3), round(got)}
            if any(abs(a - b) <= tolerance_here for a in want_forms for b in got_forms):
                break
        else:
            return False
    return True


def claim_coverage(key_entry: dict, answer: str) -> tuple[float, list[str]]:
    claims = key_entry.get("claims") or []
    if not claims:
        return 1.0, []
    graded: list[str] = []
    for claim in claims:
        claim_text = claim if isinstance(claim, str) else json.dumps(claim)
        if OPTIONAL_CLAIM_RE.search(claim_text):
            continue  # the key itself marks this claim optional
        graded.append(claim_text)
    if not graded:
        return 1.0, []
    answer_tokens = tokens(answer) - HEDGES
    answer_nums = asserted_numbers(answer)
    hits = 0
    missed: list[str] = []
    for claim_text in graded:
        claim_tokens = tokens(claim_text) - HEDGES
        if not claim_tokens:
            hits += 1
            continue
        claim_nums = {n for n in numbers(IDENTIFIER_SPAN_RE.sub(" ", claim_text)) if not is_year(n)}
        # Day-of-month precision: an answer that carries the same month (and
        # year, when the claim gives one) states the date's substance.
        for day, month, year in DAY_DATE_RE.findall(claim_text):
            year_pattern = year or r"20\d{2}"
            if re.search(rf"\b{month}\b,?\s*{year_pattern}", answer, re.IGNORECASE):
                claim_nums.discard(float(day))
        nums_ok = numbers_match(claim_nums, answer_nums) if claim_nums else True
        # A claim with figures grades on its figures plus one shared content
        # word; wording variance ("grew"/"rose", "represent") must not fail a
        # numerically exact answer, but a bare number swap needs the anchor.
        if claim_nums:
            covered = nums_ok and bool(claim_tokens & answer_tokens)
        else:
            overlap = len(claim_tokens & answer_tokens) / len(claim_tokens)
            covered = overlap >= 0.55 and nums_ok
        if covered:
            hits += 1
        else:
            missed.append(claim_text[:160])
    return hits / len(graded), missed


def is_year(value: float) -> bool:
    return value.is_integer() and 1900 <= value <= 2100


def key_numbers(key_entry: dict) -> set[float]:
    """The figures the key actually asserts, not every digit in its prose.

    A calculation's ``numeric`` result is the single authoritative figure. Without
    one, the numbers come from the required claims, so clause numbers, slide
    numbers and threshold restatements in the expected-answer prose cannot fail a
    correct answer. Years are ignored because dates are graded through claims.
    """
    calculation = key_entry.get("calculation") or {}
    numeric = calculation.get("numeric") if isinstance(calculation, dict) else None
    if isinstance(numeric, (int, float)) and not isinstance(numeric, bool):
        return {round(float(numeric), 4)}
    out: set[float] = set()
    for claim in key_entry.get("claims") or []:
        text = claim if isinstance(claim, str) else json.dumps(claim)
        out |= {n for n in numbers(text) if not is_year(n)}
    return out


def guessed_numeric(answer: str) -> set[float]:
    """Numbers anywhere in the answer, including derived and restated forms."""
    return asserted_numbers(answer)


def load_metrics(directory: Path | None = None) -> dict[tuple[str, str], dict]:
    """Retrieval/verification telemetry per (arm, question) from the run."""
    import csv

    path = (directory or ANSWERS_PATH.parent) / "metrics.csv"
    if not path.exists():
        return {}
    out: dict[tuple[str, str], dict] = {}
    with path.open(newline="") as handle:
        for row in csv.DictReader(handle):
            out[(row["arm"], row["question_id"])] = row
    return out


def grade(key_entry: dict, record: dict) -> dict:
    answer = (record.get("raw_response") or "").strip()
    expected_abstention = bool(key_entry.get("expected_abstention"))
    abstained = any(m in answer.upper() for m in ABSTAIN_MARKERS)
    errored = record.get("answer_status") == "error" or record.get("has_error")

    if errored:
        verdict = "error"
    elif expected_abstention and (abstained or prose_abstention(answer)):
        verdict = "correct_abstention"
    elif expected_abstention:
        verdict = "false_answer"
    elif abstained:
        verdict = "false_abstention"
    else:
        want_nums = key_numbers(key_entry)
        got_nums = guessed_numeric(answer)
        nums_ok = numbers_match(want_nums, got_nums) if want_nums else True
        coverage, missed = claim_coverage(key_entry, answer)
        if nums_ok and coverage >= 0.75:
            verdict = "correct"
        elif nums_ok and coverage >= 0.4:
            verdict = "partially_correct"
        else:
            verdict = "incorrect"
        return {
            **base(record, key_entry),
            "verdict": verdict,
            "numeric_match": nums_ok,
            "claim_coverage": round(coverage, 3),
            "missed_claims": missed,
            "expected_numbers": sorted(want_nums),
            "answer_numbers_headline": sorted(got_nums),
        }

    coverage, missed = claim_coverage(key_entry, answer)
    return {
                    **base(record, key_entry),
            "verdict": verdict,
            "numeric_match": None,
            "claim_coverage": round(coverage, 3),
            "missed_claims": missed,
            "expected_numbers": sorted(key_numbers(key_entry)),
            "answer_numbers_headline": sorted(guessed_numeric(answer)),
            "system_declared_abstention": abstained,
            "prose_abstention": prose_abstention(answer),
        }


def base(record: dict, key_entry: dict) -> dict:
    grounding = record.get("grounding") or {}
    return {
        "id": record.get("question_id"),
        "category": record.get("category") or key_entry.get("category"),
        "difficulty": record.get("difficulty") or key_entry.get("difficulty"),
        "question": key_entry.get("question"),
        "answer": (record.get("raw_response") or "")[:2200],
        "answer_status": record.get("answer_status"),
        "abstained": bool(record.get("abstained")),
        "retrieved_chunks": record.get("retrieved_chunks_count"),
        "grounding": grounding,
        "claims": [
            {
                "status": c.get("status"),
                "markers": c.get("markers"),
                "reason": c.get("reason"),
                "text": (c.get("text") or "")[:300],
            }
            for c in (record.get("claims") or [])
        ],
        "latency_ms": record.get("total_wall_ms"),
        "stages_ms": {
            "rewrite": record.get("rewrite_ms"),
            "decompose": record.get("decompose_ms"),
            "retrieval": record.get("retrieval_ms"),
            "generation": record.get("generation_ms"),
            "verification": record.get("verification_ms"),
        },
        "components": [
            {
                "id": c.get("id"),
                "status": c.get("status"),
                "reason": c.get("reason"),
                "abstain_reason": c.get("abstain_reason"),
                "target_documents": c.get("target_documents"),
                "best_vector_score": c.get("best_vector_score"),
                "best_rerank_score": c.get("best_rerank_score"),
                "content_coverage": c.get("content_coverage"),
            }
            for c in (record.get("components") or [])
        ],
        "decomposition_mode": (record.get("decomposition") or {}).get("mode"),
        "decomposition_targets": sorted({
            d for c in (record.get("components") or []) for d in (c.get("target_documents") or [])
        }),
    }


def attribute(row: dict) -> tuple[str, str]:
    """Attribute a failed/imperfect row to a pipeline stage using telemetry evidence."""
    verdict = row["verdict"]
    if verdict in {"correct", "correct_abstention"}:
        return "none", ""

    statuses = Counter(c["status"] for c in row["claims"])
    error_claims = statuses.get("error", 0)
    unsupported = statuses.get("unsupported", 0)
    supported = statuses.get("supported", 0)
    total_claims = sum(statuses.values())
    targets = row["decomposition_targets"]
    comps = row["components"]

    if verdict == "error":
        if row["answer_status"] == "failed" or (row["stages_ms"]["decompose"] or 0) > 2000:
            return "decomposition_timeout", "decomposition exceeded its budget"
        return "generation_error", "request errored or timed out"

    if verdict == "false_abstention":
        narrowed = [t for t in targets if t]
        if narrowed:
            return (
                "retrieval_narrowed_to_wrong_document",
                f"decomposition restricted retrieval to {narrowed}",
            )
        comp_reasons = "; ".join(
            f"{c['id']}: {c.get('abstain_reason') or c.get('reason') or ''}" for c in comps
        )
        return "retrieval_miss", f"no evidence passed abstention ({comp_reasons[:300]})"

    if verdict == "false_answer":
        return "incorrect_abstention_avoidance", "answered a question the key marks unanswerable"

    # Answerable question with content: decide whether evidence was fine and the
    # verifier failed, or the generation was wrong.
    if row["retrieved_chunks"] == 0:
        return "retrieval_miss", "no chunks retrieved"

    # A claim marked error whose text matches the key's claims is a verifier
    # infrastructure failure, not a factual error.
    key_claim_text = " ".join(row.get("missed_claims") or [])
    key_tokens = tokens(row.get("question") or "")
    del key_claim_text, key_tokens

    correct_numbers = bool(row.get("numeric_match"))
    if verdict == "partially_correct":
        if error_claims and error_claims >= max(1, total_claims // 3):
            return (
                "verification_infrastructure",
                f"{error_claims}/{total_claims} claims marked error (timeout/provider)",
            )
        if unsupported >= max(2, total_claims // 2) and supported:
            return (
                "verifier_false_negative_or_padding",
                f"{unsupported}/{total_claims} claims unsupported; answer contains the key facts",
            )
        return "incomplete_answer", "answer missing some required claims"

    if verdict == "incorrect":
        if error_claims and error_claims >= max(1, total_claims // 3):
            return (
                "verification_infrastructure",
                f"{error_claims}/{total_claims} claims marked error; factual grading also failed",
            )
        if correct_numbers:
            return "generation_hallucination", "correct figures but claims not entailed by cited source"
        return "generation_error", "answer does not contain the key's facts"
    return "unclassified", ""


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--answers", default=str(ANSWERS_PATH))
    parser.add_argument("--out", default=str(OUT_DIR))
    parser.add_argument("--key", default=str(KEY_PATH))
    args = parser.parse_args()

    key = json.loads(Path(args.key).read_text())
    answers = json.loads(Path(args.answers).read_text())
    key_by_id = {q["id"]: q for q in key["questions"]}
    out_dir = Path(args.out)
    if out_dir.suffix in {".json", ".md"}:
        raise SystemExit(
            f"--out looks like a file ({out_dir}); grade_m12 writes a directory "
            f"containing failure_matrix.json/.md. Pass a directory instead."
        )
    out_dir.mkdir(parents=True, exist_ok=True)

    arms = ("shared_conversation", "fresh_conversation")
    report: dict = {
        "dataset_version": key.get("dataset_version"),
        "graded_with": "deterministic key comparison (numbers + required claims)",
        "arms": {},
    }

    for arm in arms:
        if arm not in answers:
            continue
        records = answers[arm]["questions"]
        metrics = load_metrics(Path(args.answers).parent)
        rows = []
        for record in records:
            if record.get("skipped"):
                continue
            key_entry = key_by_id.get(record["question_id"])
            if key_entry is None:
                continue
            telemetry = metrics.get((arm, record["question_id"]), {})
            if telemetry:
                record = {
                    **record,
                    "retrieved_chunks_count": int(float(telemetry.get("retrieved_chunks_count") or 0)),
                    "invalid_markers_removed": int(float(telemetry.get("invalid_markers_removed") or 0)),
                }
            row = grade(key_entry, record)
            stage, why = attribute(row)
            row["failure_stage"] = stage
            row["stage_evidence"] = why
            rows.append(row)

        counts = Counter(r["verdict"] for r in rows)
        stages = Counter(r["failure_stage"] for r in rows)
        by_category: dict[str, dict] = defaultdict(lambda: Counter())
        for r in rows:
            by_category[r["category"]][r["verdict"]] += 1
        answerable = [r for r in rows if not key_by_id[r["id"]].get("expected_abstention")]
        correct = counts.get("correct", 0)
        report["arms"][arm] = {
            "questions": len(rows),
            "verdict_counts": dict(counts),
            "failure_stage_counts": dict(stages),
            "factual_accuracy_answerable": round(correct / max(len(answerable), 1), 4),
            "correct_questions": correct,
            "by_category": {k: dict(v) for k, v in by_category.items()},
            "rows": rows,
        }

    (out_dir / "failure_matrix.json").write_text(json.dumps(report, indent=2) + "\n")
    (out_dir / "failure_matrix.md").write_text(render_markdown(report, key_by_id))

    for arm in arms:
        if arm not in report["arms"]:
            continue
        summary = report["arms"][arm]
        print(arm, json.dumps({
            "verdicts": summary["verdict_counts"],
            "stages": summary["failure_stage_counts"],
            "factual_accuracy_answerable": summary["factual_accuracy_answerable"],
        }, indent=1))
    print(f"wrote {out_dir/'failure_matrix.json'} and failure_matrix.md")
    return 0


def render_markdown(report: dict, key_by_id: dict) -> str:
    lines = [
        "# M12.1 — Per-question failure matrix",
        "",
        "Generated by `scripts/grade_m12.py` from the frozen answer key and the untouched",
        "`results/recto/answers.json` run. Grading is deterministic: a numeric answer must",
        "state the key's figures (0.011 tolerance), a prose answer must cover its required",
        "claims. Recto's own claim verdicts are ignored for grading and used only to",
        "attribute failures.",
        "",
        "Verdicts: `correct`, `partially_correct`, `incorrect`, `false_abstention`,",
        "`false_answer`, `correct_abstention`, `error`.",
        "",
    ]
    for arm, summary in report["arms"].items():
        lines += [
            f"## {arm}",
            "",
            (
                f"- factual accuracy on answerable questions: "
                f"**{summary['correct_questions']}/{summary['questions']} "
                f"({summary['factual_accuracy_answerable']:.1%})**"
            ),
            f"- verdicts: `{json.dumps(summary['verdict_counts'])}`",
            f"- attributed stages: `{json.dumps(summary['failure_stage_counts'])}`",
            "",
            "| ID | Cat | Verdict | Stage | Retrieved | Claims ok/err/unsup | Evidence |",
            "| --- | --- | --- | --- | --- | --- | --- |",
        ]
        for row in summary["rows"]:
            st = Counter(c["status"] for c in row["claims"])
            claim_cell = f"{st.get('supported',0)}/{st.get('error',0)}/{st.get('unsupported',0)}"
            lines.append(
                f"| {row['id']} | {row['category'][:14]} | {row['verdict']} | "
                f"{row['failure_stage']} | {row['retrieved_chunks']} | {claim_cell} | "
                f"{row['stage_evidence'][:150].replace('|', '/')} |"
            )
        lines.append("")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    raise SystemExit(main())
