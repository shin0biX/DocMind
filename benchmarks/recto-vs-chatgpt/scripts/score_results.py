#!/usr/bin/env python3
"""Aggregate human-scored benchmark results into comparable metrics.

Reads one CSV per system in the format of score_template.csv (the columns are
fixed) and writes a machine-readable summary plus a Markdown comparison table.
It does not scrape or grade model output itself: grading is a human judgement
against private/answer_key.json, recorded row by row.

Usage:
    python scripts/score_results.py                 # reads results/*/scores.csv
    python scripts/score_results.py --root results --out results/comparison.md
    python scripts/score_results.py --scores results/recto/scores.csv --label recto

Expected CSV columns (extra columns are ignored, blank metrics are allowed):
    system, run_id, test_date, model_or_product, tier_or_plan, question_id, category,
    difficulty, score_0_5, factual_accuracy, claim_coverage_pct, numerical_accuracy,
    citation_validity, citation_entailment, citation_completeness,
    unsupported_claim_rate, fabricated_citation_rate, correct_abstention,
    false_abstention, contradiction_detection, misleading_premise_rejection,
    latency_s, cost_usd, evidence_verification_min, notes
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import random
import statistics
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent

UNANSWERABLE = "unanswerable"
CATEGORIES = [
    "direct_factual",
    "numerical",
    "multi_document",
    "contradiction_version",
    "unanswerable",
    "citation_evidence",
    "misleading_premise",
]
# Metrics stored as 0-1 fractions in the CSV and reported as percentages.
FRACTION_METRICS = [
    "factual_accuracy",
    "numerical_accuracy",
    "citation_validity",
    "citation_entailment",
    "citation_completeness",
    "unsupported_claim_rate",
    "fabricated_citation_rate",
    "correct_abstention",
    "false_abstention",
    "contradiction_detection",
    "misleading_premise_rejection",
]


def number(value: str) -> float | None:
    value = (value or "").strip()
    if not value:
        return None
    try:
        return float(value)
    except ValueError:
        return None


def load(path: Path) -> list[dict]:
    with path.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    parsed = []
    for row in rows:
        if not (row.get("question_id") or "").strip():
            continue
        score = number(row.get("score_0_5", ""))
        if score is None:
            continue
        if not 0 <= score <= 5:
            raise ValueError(f"{path.name}: score {score} outside 0-5 for {row['question_id']}")
        record = {
            "question_id": row["question_id"].strip(),
            "category": (row.get("category") or "").strip(),
            "difficulty": (row.get("difficulty") or "").strip(),
            "score": score,
            "latency_s": number(row.get("latency_s", "")),
            "cost_usd": number(row.get("cost_usd", "")),
            "evidence_verification_min": number(row.get("evidence_verification_min", "")),
            "claim_coverage_pct": number(row.get("claim_coverage_pct", "")),
            "run_id": (row.get("run_id") or "").strip(),
            "test_date": (row.get("test_date") or "").strip(),
            "model_or_product": (row.get("model_or_product") or "").strip(),
            "tier_or_plan": (row.get("tier_or_plan") or "").strip(),
        }
        for metric in FRACTION_METRICS:
            record[metric] = number(row.get(metric, ""))
        parsed.append(record)
    return parsed


def mean(values: list[float]) -> float | None:
    clean = [v for v in values if v is not None]
    return round(statistics.fmean(clean), 4) if clean else None


def summarise(records: list[dict]) -> dict:
    by_category = {}
    for category in CATEGORIES:
        subset = [r for r in records if r["category"] == category]
        by_category[category] = {
            "n": len(subset),
            "mean_score": mean([r["score"] for r in subset]),
            "mean_claim_coverage_pct": mean([r["claim_coverage_pct"] for r in subset]),
        }
    answerable = [r for r in records if r["category"] != UNANSWERABLE]
    unanswerable = [r for r in records if r["category"] == UNANSWERABLE]
    latencies = sorted(r["latency_s"] for r in records if r["latency_s"] is not None)
    costs = [r["cost_usd"] for r in records if r["cost_usd"] is not None]
    verification = [r["evidence_verification_min"] for r in records
                    if r["evidence_verification_min"] is not None]
    summary = {
        "questions_scored": len(records),
        "mean_score": mean([r["score"] for r in records]),
        "score_distribution": {
            str(score): sum(1 for r in records if r["score"] == score) for score in range(6)
        },
        "categories": by_category,
        "difficulty": {
            level: mean([r["score"] for r in records if r["difficulty"] == level])
            for level in ("easy", "medium", "hard")
        },
        "metrics_pct": {
            metric: (None if (value := mean([r[metric] for r in records])) is None else round(value * 100, 1))
            for metric in FRACTION_METRICS
        },
        "claim_coverage_pct": mean([r["claim_coverage_pct"] for r in records]),
        "latency_s": {
            "median": round(statistics.median(latencies), 2) if latencies else None,
            "mean": mean(latencies),
            "p90": round(latencies[int(math.ceil(0.9 * len(latencies))) - 1], 2) if latencies else None,
            "max": max(latencies) if latencies else None,
        },
        "cost_usd": {
            "total": round(sum(costs), 6) if costs else None,
            "mean": round(statistics.fmean(costs), 6) if costs else None,
            "questions_with_cost": len(costs),
        },
        "evidence_verification_min_mean": mean(verification),
        "answerable_questions": len(answerable),
        "unanswerable_questions": len(unanswerable),
        "correct_abstention_rate_pct": (
            round(100 * sum(1 for r in unanswerable if r["score"] >= 4) / len(unanswerable), 1)
            if unanswerable else None
        ),
        "false_abstention_rate_pct": (
            round(100 * sum(1 for r in answerable
                            if (r["false_abstention"] or 0) >= 0.5 or r["score"] <= 1) / len(answerable), 1)
            if answerable else None
        ),
    }
    return summary


def bootstrap_delta(a: list[float], b: list[float], iterations: int = 5000, seed: int = 7) -> dict:
    """Paired bootstrap of mean(a) - mean(b) on per-question scores."""
    if len(a) != len(b) or not a:
        return {"mean_delta": None, "ci95": [None, None], "n": 0}
    diffs = [x - y for x, y in zip(a, b)]
    observed = statistics.fmean(diffs)
    rng = random.Random(seed)
    estimates = []
    for _ in range(iterations):
        sample = [rng.choice(diffs) for _ in range(len(diffs))]
        estimates.append(statistics.fmean(sample))
    estimates.sort()
    lower = estimates[int(0.025 * iterations)]
    upper = estimates[int(0.975 * iterations) - 1]
    return {
        "mean_delta": round(observed, 3),
        "ci95": [round(lower, 3), round(upper, 3)],
        "n": len(diffs),
        "p_positive": round(sum(1 for e in estimates if e > 0) / iterations, 3),
    }


def compare(systems: dict[str, list[dict]]) -> dict:
    names = sorted(systems)
    out = {}
    for i, left in enumerate(names):
        for right in names[i + 1:]:
            left_rows = {r["question_id"]: r for r in systems[left]}
            right_rows = {r["question_id"]: r for r in systems[right]}
            shared = sorted(set(left_rows) & set(right_rows))
            a = [left_rows[q]["score"] for q in shared]
            b = [right_rows[q]["score"] for q in shared]
            per_category = {}
            for category in CATEGORIES:
                qs = [q for q in shared if left_rows[q]["category"] == category]
                if qs:
                    per_category[category] = round(
                        statistics.fmean([left_rows[q]["score"] - right_rows[q]["score"] for q in qs]), 3
                    )
            out[f"{left}_vs_{right}"] = {
                "questions_paired": len(shared),
                "mean_delta": bootstrap_delta(a, b),
                "per_category_delta": per_category,
            }
    return out


def markdown_report(summaries: dict[str, dict], comparisons: dict, systems: list[str]) -> str:
    lines = ["# Benchmark comparison", ""]
    lines.append("Mean score is out of 5. Percentages are reported as recorded by the human scorer.")
    lines.append("")
    header = "| Metric | " + " | ".join(systems) + " |"
    divider = "|---|" + "---|" * len(systems)
    lines += [header, divider]

    def row(label: str, getter) -> str:
        cells = []
        for system in systems:
            value = getter(summaries.get(system, {}))
            cells.append("\u2014" if value is None else str(value))
        return f"| {label} | " + " | ".join(cells) + " |"

    lines.append(row("Questions scored", lambda s: s.get("questions_scored")))
    lines.append(row("Mean score (0\u20135)", lambda s: s.get("mean_score")))
    lines.append(row("Factual accuracy %", lambda s: s["metrics_pct"].get("factual_accuracy")))
    lines.append(row("Required claim coverage %", lambda s: s.get("claim_coverage_pct")))
    lines.append(row("Numerical accuracy %", lambda s: s["metrics_pct"].get("numerical_accuracy")))
    lines.append(row("Citation validity %", lambda s: s["metrics_pct"].get("citation_validity")))
    lines.append(row("Citation entailment %", lambda s: s["metrics_pct"].get("citation_entailment")))
    lines.append(row("Citation completeness %", lambda s: s["metrics_pct"].get("citation_completeness")))
    lines.append(row("Unsupported claim rate %", lambda s: s["metrics_pct"].get("unsupported_claim_rate")))
    lines.append(row("Fabricated citation rate %", lambda s: s["metrics_pct"].get("fabricated_citation_rate")))
    lines.append(row("Correct abstention %", lambda s: s.get("correct_abstention_rate_pct")))
    lines.append(row("False abstention %", lambda s: s.get("false_abstention_rate_pct")))
    lines.append(row("Contradiction detection %", lambda s: s["metrics_pct"].get("contradiction_detection")))
    lines.append(row("Misleading-premise rejection %",
                     lambda s: s["metrics_pct"].get("misleading_premise_rejection")))
    lines.append(row("Median latency (s)", lambda s: s["latency_s"].get("median")))
    lines.append(row("Mean cost per question (USD)", lambda s: s["cost_usd"].get("mean")))
    lines.append(row("Mean evidence-verification time (min)", lambda s: s.get("evidence_verification_min_mean")))
    lines.append("")
    lines.append("## By category (mean score)")
    lines.append("")
    lines.append("| Category | " + " | ".join(systems) + " |")
    lines.append(divider)
    for category in CATEGORIES:
        cells = []
        for system in systems:
            value = summaries.get(system, {}).get("categories", {}).get(category, {}).get("mean_score")
            cells.append("\u2014" if value is None else str(value))
        lines.append(f"| {category} | " + " | ".join(cells) + " |")
    lines.append("")
    lines.append("## Pairwise comparisons")
    lines.append("")
    for pair, data in comparisons.items():
        delta = data["mean_delta"]
        if delta.get("mean_delta") is None:
            lines.append(f"- **{pair}**: no paired questions.")
            continue
        lines.append(
            f"- **{pair}**: mean difference {delta['mean_delta']:+.3f} points on {delta['n']} questions "
            f"(95% bootstrap CI {delta['ci95'][0]:+.3f} to {delta['ci95'][1]:+.3f}; "
            f"share of resamples above zero {delta['p_positive']:.2f})."
        )
    lines.append("")
    lines.append("A confidence interval that spans zero means the difference is not distinguishable from "
                 "scoring noise at this sample size (35 questions, 5 per category).")
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=str(ROOT / "results"),
                        help="directory containing one sub-directory per system with scores.csv")
    parser.add_argument("--scores", action="append", default=None,
                        help="explicit CSV path; may be repeated. Overrides --root discovery.")
    parser.add_argument("--label", action="append", default=None,
                        help="label for each --scores path, in the same order.")
    parser.add_argument("--out", default=None, help="Markdown output path")
    parser.add_argument("--json-out", default=None, help="JSON output path")
    args = parser.parse_args()

    systems: dict[str, list[dict]] = {}
    if args.scores:
        labels = args.label or [Path(p).parent.name for p in args.scores]
        for label, path in zip(labels, args.scores):
            systems[label] = load(Path(path))
    else:
        root = Path(args.root)
        for score_file in sorted(root.glob("*/scores.csv")):
            systems[score_file.parent.name] = load(score_file)

    if not systems:
        print("No scores found. Fill in score_template.csv per system as results/<system>/scores.csv.")
        return 2

    missing = [name for name, rows in systems.items() if not rows]
    for name in missing:
        print(f"warning: {name} has no scored rows")

    summaries = {name: summarise(rows) for name, rows in systems.items() if rows}
    comparisons = compare({name: rows for name, rows in systems.items() if rows})
    ordered = sorted(summaries)
    report = markdown_report(summaries, comparisons, ordered)

    out = Path(args.out) if args.out else Path(args.root) / "comparison.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(report, encoding="utf-8")
    payload = {"systems": summaries, "comparisons": comparisons}
    json_out = Path(args.json_out) if args.json_out else out.with_suffix(".json")
    json_out.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    for name in ordered:
        summary = summaries[name]
        print(f"{name}: {summary['questions_scored']} questions, mean {summary['mean_score']}/5, "
              f"median {summary['latency_s']['median']}s")
    print(f"wrote {out} and {json_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
