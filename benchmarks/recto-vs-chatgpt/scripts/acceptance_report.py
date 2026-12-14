#!/usr/bin/env python
"""Measure one live run against the M12 acceptance targets.

Every number here comes from a run directory (``answers.json``,
``metrics.csv``, ``ingestion_report.json``) plus the graded failure matrix.
Nothing is estimated: a target that the run did not record is reported as
``not measured`` instead of being assumed to pass.

    ../../.venv/bin/python scripts/acceptance_report.py \
        --run results/recovery/m12-5-live-v2 \
        --out results/analysis/m12_5_acceptance.md
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MARKER_RE = re.compile(r"\[(\d{1,3})\]")


def load_json(path: Path) -> dict:
    return json.loads(path.read_text()) if path.exists() else {}


def load_metrics(directory: Path) -> list[dict]:
    path = directory / "metrics.csv"
    if not path.exists():
        return []
    with path.open(newline="") as handle:
        return list(csv.DictReader(handle))


def as_float(value) -> float | None:
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def collect(directory: Path) -> dict:
    answers = load_json(directory / "answers.json")
    metrics = load_metrics(directory)
    graded_path = directory / "analysis" / "failure_matrix.json"
    if not graded_path.exists():
        raise SystemExit(
            f"graded failure matrix not found at {graded_path}; run grade_m12.py "
            f"with --out {directory / 'analysis'} first. Refusing to report "
            f"'not measured' for a run that was never graded."
        )
    graded = load_json(graded_path)
    ingestion = load_json(directory / "ingestion_report.json")
    if isinstance(ingestion, dict):
        documents = ingestion.get("documents") or []
    else:
        documents = ingestion or []
    ready_count = sum(1 for doc in documents if doc.get("status") == "ready")

    records = [
        record
        for arm in ("shared_conversation", "fresh_conversation")
        for record in (answers.get(arm) or {}).get("questions") or []
        if not record.get("skipped")
    ]

    claims_total = claims_supported = claims_unsupported = claims_error = 0
    markers_total = markers_valid = 0
    for record in records:
        for claim in record.get("claims") or []:
            status = (claim or {}).get("status")
            claims_total += 1
            if status == "supported":
                claims_supported += 1
            elif status == "unsupported":
                claims_unsupported += 1
            elif status == "error":
                claims_error += 1
        citation_numbers = {c.get("n") for c in record.get("citations") or []}
        for match in MARKER_RE.findall(record.get("raw_response") or ""):
            markers_total += 1
            if int(match) in citation_numbers:
                markers_valid += 1

    graded_rows = [
        row
        for arm in (graded.get("arms") or {}).values()
        for row in arm.get("rows") or []
    ]
    answerable = [row for row in graded_rows if row.get("verdict") not in (
        "correct_abstention", "false_answer", "false_abstention",
    )]
    unanswerable = [row for row in graded_rows if row.get("verdict") in (
        "correct_abstention", "false_answer",
    )]
    correct = sum(1 for row in graded_rows if row["verdict"] == "correct")
    correct_abstention = sum(1 for row in graded_rows if row["verdict"] == "correct_abstention")

    # A claim the verifier marked supported inside an answer that factual grading
    # said was wrong is false support: the marker passed, the substance did not.
    wrong_answers = {
        (arm, row["id"])
        for arm, summary in (graded.get("arms") or {}).items()
        for row in summary.get("rows") or []
        if row["verdict"] in ("incorrect", "false_answer")
    }
    supported_in_wrong = 0
    supported_in_wrong_total = 0
    for arm in ("shared_conversation", "fresh_conversation"):
        for record in (answers.get(arm) or {}).get("questions") or []:
            key = (arm, record.get("question_id"))
            if key not in wrong_answers:
                continue
            for claim in record.get("claims") or []:
                if (claim or {}).get("status") == "supported":
                    supported_in_wrong += 1
                supported_in_wrong_total += 1

    wall = [as_float(row.get("total_wall_ms")) for row in metrics]
    wall = [value for value in wall if value is not None]
    wall.sort()

    return {
        "records": len(records),
        "graded_rows": len(graded_rows),
        "factual_accuracy": correct / len(answerable) if answerable else None,
        "supported_claim_rate": claims_supported / claims_total if claims_total else None,
        "claims_total": claims_total,
        "claims_supported": claims_supported,
        "claims_unsupported": claims_unsupported,
        "claims_error": claims_error,
        "entailment_rate": (
            claims_supported / (claims_total - claims_error)
            if claims_total - claims_error
            else None
        ),
        "citation_validity": markers_valid / markers_total if markers_total else None,
        "markers_total": markers_total,
        "abstention_accuracy": (
            correct_abstention / len(unanswerable) if unanswerable else None
        ),
        "unanswerable": len(unanswerable),
        # False support: claims the verifier passed inside answers that factual
        # grading called wrong, as a share of every claim it passed.
        "false_support_rate": (
            supported_in_wrong / claims_supported if claims_supported else None
        ),
        "supported_in_wrong": supported_in_wrong,
        "verifier_failure_rate": claims_error / claims_total if claims_total else None,
        "median_latency_s": statistics.median(wall) / 1000 if wall else None,
        "p95_latency_s": (
            wall[min(len(wall) - 1, int(len(wall) * 0.95))] / 1000 if wall else None
        ),
        "ingestion_ready": (ready_count, len(documents)),
    }


TARGETS = [
    ("Factual accuracy on answerable questions", "factual_accuracy", ">=", 0.90, True),
    ("Supported claim rate", "supported_claim_rate", ">=", 0.95, True),
    ("Citation validity", "citation_validity", ">=", 1.0, True),
    ("Entailment (supported / non-error claims)", "entailment_rate", ">=", 0.95, True),
    ("Abstention accuracy", "abstention_accuracy", ">=", 0.90, True),
    ("False support", "false_support_rate", "<=", 0.02, True),
    ("Verifier failures", "verifier_failure_rate", "<=", 0.02, True),
    ("Median latency (s)", "median_latency_s", "<=", 15.0, False),
    ("p95 latency (s)", "p95_latency_s", "<=", 35.0, False),
]


def verdict(value, op: str, target: float) -> str:
    if value is None:
        return "not measured"
    ok = value >= target if op == ">=" else value <= target
    return "PASS" if ok else "FAIL"


def render(run: Path, data: dict) -> str:
    lines = [
        "# M12 acceptance targets — live run",
        "",
        f"Run: `{run}`",
        "",
        "| Target | Required | Measured | Verdict |",
        "| --- | --- | ---: | --- |",
    ]
    for label, key, op, target, is_ratio in TARGETS:
        value = data.get(key)
        if value is None:
            shown, want = "n/a", f"{op} {target}"
        elif is_ratio:
            shown, want = f"{value * 100:.1f}%", f"{op} {target * 100:.0f}%"
        else:
            shown, want = f"{value:.1f}", f"{op} {target:.0f}"
        lines.append(f"| {label} | {want} | {shown} | {verdict(value, op, target)} |")
    ready, total = data.get("ingestion_ready", (None, None))
    ingestion = (
        f"| Ingestion | 10/10 ready | {ready}/{total} | "
        f"{'PASS' if ready == total and total else 'not measured'} |"
    )
    lines.append(ingestion)
    lines += [
        "",
        f"- Graded rows: {data['graded_rows']} ({data['records']} answers recorded)",
        (
            f"- Claims: {data['claims_total']} total, {data['claims_supported']} supported, "
            f"{data['claims_unsupported']} unsupported, {data['claims_error']} error"
        ),
        (
            f"- Citation markers: {data['markers_total']} in answers, "
            f"{data['citation_validity'] * 100 if data['citation_validity'] is not None else 0:.1f}% "
            "matched a rendered citation"
        ),
        (
            "- Supported claims inside answers that factual grading marked wrong: "
            f"{data['supported_in_wrong']}"
        ),
        f"- Unanswerable questions: {data['unanswerable']}",
        "",
        "Not measured means the run did not record the data. It is not a pass.",
        "",
    ]
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--run", required=True)
    parser.add_argument("--out", default=str(ROOT / "results" / "analysis" / "m12_5_acceptance.md"))
    args = parser.parse_args()
    run = Path(args.run)
    data = collect(run)
    text = render(run, data)
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(text)
    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
