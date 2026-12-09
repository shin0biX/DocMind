#!/usr/bin/env python
"""Explain verdict flips between two graded runs, question by question.

Reads the answers and graded matrices of two runs of the same dataset and prints
every question whose verdict changed, with the signals that could explain it:
retrieval breadth, claim count, answer length, numeric match and covered claims.

    ../../.venv/bin/python scripts/analyze_regression.py \
        --before results/recto --before-analysis results/analysis-regrade/failure_matrix.json \
        --after results/recovery/m12-5-live-v2 \
        --out results/analysis/m12_6_regression.md
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ARMS = ("shared_conversation", "fresh_conversation")


def load(path: Path) -> dict:
    return json.loads(path.read_text()) if path.exists() else {}


def answers_by_key(directory: Path) -> dict[tuple[str, str], dict]:
    data = load(directory / "answers.json")
    out: dict[tuple[str, str], dict] = {}
    for arm in ARMS:
        for record in (data.get(arm) or {}).get("questions") or []:
            out[(arm, record.get("question_id"))] = record
    return out


def graded_by_key(matrix: dict) -> dict[tuple[str, str], dict]:
    out: dict[tuple[str, str], dict] = {}
    for arm, summary in (matrix.get("arms") or {}).items():
        for row in summary.get("rows") or []:
            out[(arm, row.get("id"))] = row
    return out


def profile(record: dict, row: dict) -> dict:
    answer = record.get("raw_response") or ""
    claims = record.get("claims") or []
    return {
        "verdict": row.get("verdict"),
        "stage": row.get("stage"),
        "retrieved": record.get("retrieved_chunks_count"),
        "claims": len(claims),
        "supported": sum(1 for c in claims if c.get("status") == "supported"),
        "unsupported": sum(1 for c in claims if c.get("status") == "unsupported"),
        "answer_chars": len(answer),
        "sentences": answer.count(". "),
        "numeric_match": row.get("numeric_match"),
        "coverage": row.get("claim_coverage"),
        "missed": (row.get("missed_claims") or [])[:3],
        "question": row.get("question"),
        "answer": answer[:1800],
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--before", required=True)
    parser.add_argument("--after", required=True)
    parser.add_argument("--before-analysis", required=True)
    parser.add_argument("--after-analysis", default="")
    parser.add_argument("--out", default=str(ROOT / "results" / "analysis" / "m12_6_regression.md"))
    args = parser.parse_args()

    before_answers = answers_by_key(Path(args.before))
    after_answers = answers_by_key(Path(args.after))
    before_rows = graded_by_key(load(Path(args.before_analysis)))
    after_matrix_path = (
        Path(args.after_analysis)
        if args.after_analysis
        else Path(args.after) / "analysis" / "failure_matrix.json"
    )
    after_rows = graded_by_key(load(after_matrix_path))

    flips: list[dict] = []
    unchanged: dict[tuple[str, str], int] = {}
    for key_name in sorted(set(before_rows) & set(after_rows)):
        old = before_rows[key_name]
        new = after_rows[key_name]
        unchanged[(old["verdict"], new["verdict"])] = unchanged.get((old["verdict"], new["verdict"]), 0) + 1
        if old["verdict"] == new["verdict"]:
            continue
        flips.append(
            {
                "arm": key_name[0],
                "id": key_name[1],
                "before": profile(before_answers.get(key_name, {}), old),
                "after": profile(after_answers.get(key_name, {}), new),
            }
        )

    gained = [f for f in flips if f["before"]["verdict"] != "correct" and f["after"]["verdict"] == "correct"]
    lost = [f for f in flips if f["before"]["verdict"] == "correct" and f["after"]["verdict"] != "correct"]

    lines = [
        "# M12.6 accuracy regression — question by question",
        "",
        f"- before: `{args.before}` with `{args.before_analysis}`",
        f"- after: `{args.after}` with `{after_matrix_path}`",
        f"- questions compared: {sum(unchanged.values())} records",
        f"- verdicts gained (not correct → correct): {len(gained)}",
        f"- verdicts lost (correct → not correct): {len(lost)}",
        "",
        "## Verdict transitions",
        "",
        "| before → after | count |",
        "| --- | ---: |",
    ]
    for (old, new), count in sorted(unchanged.items(), key=lambda item: (-item[1], item[0])):
        lines.append(f"| {old} → {new} | {count} |")

    def detail(title: str, items: list[dict]) -> None:
        lines.extend(["", f"## {title}", ""])
        if not items:
            lines.append("None.")
            return
        lines.extend(
            [
                (
                    "| ID | Arm | Before | After | Retrieved before→after | Claims before→after |"
                    " Chars before→after | Numeric match after | Coverage after |"
                ),
                "| --- | --- | --- | --- | --- | --- | --- | --- | --- |",
            ]
        )
        for item in items:
            b, a = item["before"], item["after"]
            lines.append(
                f"| {item['id']} | {item['arm'][:6]} | {b['verdict']} | {a['verdict']} "
                f"| {b['retrieved']}→{a['retrieved']} | {b['claims']}→{a['claims']} "
                f"| {b['answer_chars']}→{a['answer_chars']} | {a['numeric_match']} "
                f"| {a['coverage']} |"
            )
        lines.extend(["", "### Missed claims after", ""])
        for item in items:
            missed = item["after"]["missed"]
            if missed:
                lines.append(f"- **{item['id']}**: " + "; ".join(missed))
                for claim in missed:
                    lines.append(f"  - {claim}")

    detail("Verdicts lost", lost)
    detail("Verdicts gained", gained)

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "before": args.before,
        "after": args.after,
        "lost": lost,
        "gained": gained,
        "transitions": {f"{old} -> {new}": count for (old, new), count in unchanged.items()},
    }
    out.with_suffix(".json").write_text(json.dumps(payload, indent=2))
    out.write_text("\n".join(lines) + "\n")
    print("\n".join(lines[:40]))
    print(f"wrote {out} and {out.with_suffix('.json')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
