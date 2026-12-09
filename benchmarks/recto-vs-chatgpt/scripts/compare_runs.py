#!/usr/bin/env python
"""Before/after comparison of two benchmark runs against one answer key.

Reads the graded failure matrix of each run plus its answers/metrics, and prints
(retrieval recall is only available when the harness recorded source pages, which
runs from this revision onward do).

    ../../.venv/bin/python scripts/compare_runs.py \
        --before results/recto --after results/recovery/m12-5-live \
        --key private/answer_key.json --out results/analysis/m12_5_comparison.md
"""

from __future__ import annotations

import argparse
import csv
import json
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load_json(path: Path) -> dict:
    return json.loads(path.read_text()) if path.exists() else {}


def load_metrics(directory: Path) -> list[dict]:
    path = directory / "metrics.csv"
    if not path.exists():
        return []
    with path.open(newline="") as handle:
        return list(csv.DictReader(handle))


def pct(value: float | None) -> str:
    return "n/a" if value is None else f"{value * 100:.1f}%"


def num(row: dict, key: str) -> float | None:
    raw = row.get(key)
    if raw in (None, "", "None"):
        return None
    try:
        return float(raw)
    except (TypeError, ValueError):
        return None


def summarise(directory: Path, key: dict, analysis: Path | None = None) -> dict:
    answers = load_json(directory / "answers.json")
    metrics = load_metrics(directory)
    key_by_id = {row["id"]: row for row in key["questions"]}
    records: list[dict] = []
    for arm in ("shared_conversation", "fresh_conversation"):
        for record in (answers.get(arm) or {}).get("questions") or []:
            if record.get("skipped"):
                continue
            if record.get("question_id") in key_by_id:
                records.append(record)

    graded = load_json(analysis) if analysis else (
        load_json(directory / "analysis" / "failure_matrix.json")
        or load_json(directory / "failure_matrix.json")
    )
    verdicts: dict[str, int] = {}
    for arm_summary in (graded.get("arms") or {}).values():
        for row in arm_summary.get("rows") or []:
            verdicts[row["verdict"]] = verdicts.get(row["verdict"], 0) + 1

    answerable = [r for r in records if not key_by_id[r["question_id"]].get("expected_abstention")]
    unanswerable = [r for r in records if key_by_id[r["question_id"]].get("expected_abstention")]

    grounded = supported = total_claims = error_claims = unsupported_claims = 0
    for record in records:
        claims = record.get("claims") or []
        total_claims += len(claims)
        for claim in claims:
            status = (claim or {}).get("status")
            if status == "supported":
                supported += 1
            elif status == "unsupported":
                unsupported_claims += 1
            elif status == "error":
                error_claims += 1
        grounding = record.get("grounding") or {}
        grounded += int(grounding.get("supported") or 0)

    latencies = [num(r, "total_wall_ms") for r in metrics if num(r, "total_wall_ms")]
    generation = [num(r, "generation_ms") for r in metrics if num(r, "generation_ms")]
    verification = [num(r, "verification_ms") for r in metrics if num(r, "verification_ms")]
    ttft = [
        float(record["ttft_ms"])
        for record in records
        if isinstance(record.get("ttft_ms"), (int, float))
    ]
    # Stage timings come from client-observed status events, so they do not sum to
    # the wall time. The residual after the first token is reported instead of
    # letting a short stream window look like the whole answer latency.
    unaccounted = [
        float(record["total_wall_ms"]) - float(record["ttft_ms"])
        for record in records
        if isinstance(record.get("ttft_ms"), (int, float))
        and isinstance(record.get("total_wall_ms"), (int, float))
    ]
    tokens = sum(
        (num(r, "generation_prompt_tokens") or 0) + (num(r, "generation_completion_tokens") or 0)
        for r in metrics
    )
    costs = [num(r, "generation_cost_usd") or 0.0 for r in metrics]

    recall_hits = recall_total = 0
    for record in records:
        gold = key_by_id[record["question_id"]].get("sources") or []
        if not gold or not record.get("sources"):
            continue
        pages = {
            ((s.get("document_name") or ""), s.get("page")) for s in record["sources"]
        }
        for source in gold:
            recall_total += 1
            file_name = source.get("file")
            page = source.get("page")
            if (file_name, page) in pages:
                recall_hits += 1

    abstained = sum(1 for r in records if r.get("abstained"))
    # Abstention is judged on the graded verdict, not on the system's own flag: a
    # plain-language "the documents do not state this" is an abstention too.
    graded_rows = [
        row
        for arm_summary in (graded.get("arms") or {}).values()
        for row in arm_summary.get("rows") or []
    ]
    unanswerable_ids = {r["question_id"] for r in unanswerable}
    graded_unanswerable = [row for row in graded_rows if row.get("id") in unanswerable_ids]
    correct_abstentions = sum(1 for row in graded_unanswerable if row["verdict"] == "correct_abstention")
    false_answers = sum(1 for row in graded_unanswerable if row["verdict"] == "false_answer")
    false_abstentions = sum(
        1 for row in graded_rows if row["verdict"] == "false_abstention"
    )

    def median(values: list[float]) -> float | None:
        return round(statistics.median(values), 1) if values else None

    def p95(values: list[float]) -> float | None:
        if not values:
            return None
        ordered = sorted(values)
        return round(ordered[min(len(ordered) - 1, int(len(ordered) * 0.95))], 1)

    return {
        "questions": len(records),
        "answerable": len(answerable),
        "unanswerable": len(unanswerable),
        "verdicts": verdicts,
        "correct": verdicts.get("correct", 0),
        "factual_accuracy": (
            verdicts.get("correct", 0) / len(answerable) if answerable else None
        ),
        "abstentions": abstained,
        "correct_abstentions": correct_abstentions,
        "false_abstentions": false_abstentions,
        "false_answers_unanswerable": false_answers,
        "abstention_accuracy": (
            correct_abstentions / len(graded_unanswerable) if graded_unanswerable else None
        ),
        "claims_total": total_claims,
        "claims_supported": supported,
        "claims_unsupported": unsupported_claims,
        "claims_error": error_claims,
        "supported_claim_rate": supported / total_claims if total_claims else None,
        "error_claim_rate": error_claims / total_claims if total_claims else None,
        "grounded_supported": grounded,
        "citation_recall": recall_hits / recall_total if recall_total else None,
        "recall_sources_recorded": recall_total > 0,
        "latency_p50_ms": median(latencies),
        "latency_p95_ms": p95(latencies),
        "ttft_p50_ms": median(ttft),
        "hourglass_p50_ms": median(unaccounted),
        "generation_p50_ms": median(generation),
        "verification_p50_ms": median(verification),
        "tokens": int(tokens),
        "cost_usd": round(sum(costs), 6),
        "cost_status": "prices.json entries are 0 for the free-tier models used",
    }


def render(before: dict, after: dict, labels: tuple[str, str]) -> str:
    rows = [
        ("Answerable questions", "answerable", False),
        ("Factual accuracy", "factual_accuracy", True),
        ("Correct answers", "correct", False),
        ("System-flagged abstentions", "abstentions", False),
        ("Correct abstentions (graded)", "correct_abstentions", False),
        ("False abstentions", "false_abstentions", False),
        ("False answers on unanswerable", "false_answers_unanswerable", False),
        ("Abstention accuracy", "abstention_accuracy", True),
        ("Supported claim rate", "supported_claim_rate", True),
        ("Verifier error claim rate", "error_claim_rate", True),
        ("Citation recall (gold sources)", "citation_recall", True),
        ("Total claims", "claims_total", False),
        ("Median latency (ms)", "latency_p50_ms", False),
        ("p95 latency (ms)", "latency_p95_ms", False),
        ("Median time to first token (ms)", "ttft_p50_ms", False),
        ("Median wall time after first token (ms)", "hourglass_p50_ms", False),
        ("Median stream window, first to last token (ms)", "generation_p50_ms", False),
        ("Median verification (ms)", "verification_p50_ms", False),
        ("Generation tokens", "tokens", False),
        ("Cost (USD)", "cost_usd", False),
    ]
    lines = [
        "# Live before/after comparison",
        "",
        f"| Metric | {labels[0]} | {labels[1]} |",
        "| --- | ---: | ---: |",
    ]
    for label, key, is_ratio in rows:
        left, right = before.get(key), after.get(key)
        if is_ratio:
            lines.append(f"| {label} | {pct(left)} | {pct(right)} |")
        else:
            lines.append(f"| {label} | {left} | {right} |")
    lines += [
        "",
        f"- {labels[0]} verdicts: `{json.dumps(before.get('verdicts'))}`",
        f"- {labels[1]} verdicts: `{json.dumps(after.get('verdicts'))}`",
        "",
        "Retrieval/citation recall compares the cited (document, page) pairs against the",
        "answer key's sources. Runs recorded before the harness stored source pages report",
        "`n/a` rather than an estimate.",
        "",
    ]
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--before", required=True)
    parser.add_argument("--after", required=True)
    parser.add_argument(
        "--before-analysis",
        help="graded failure_matrix.json for the before run, when it was regraded outside its directory",
    )
    parser.add_argument(
        "--after-analysis",
        help="graded failure_matrix.json for the after run, when it was regraded outside its directory",
    )
    parser.add_argument("--key", default=str(ROOT / "private" / "answer_key.json"))
    parser.add_argument("--out", default=str(ROOT / "results" / "analysis" / "m12_5_comparison.md"))
    args = parser.parse_args()
    key = json.loads(Path(args.key).read_text())
    before = summarise(Path(args.before), key, Path(args.before_analysis) if args.before_analysis else None)
    after = summarise(Path(args.after), key, Path(args.after_analysis) if args.after_analysis else None)
    text = render(before, after, ("Original M12 run", "M12.5 live run"))
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(text)
    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
