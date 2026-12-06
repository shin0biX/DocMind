"""Measure whether claim verification is actually right, per claim.

Two modes, same gold labels:

    lexical   the deterministic overlap check alone (the pre-M2 behaviour)
    hybrid    lexical pre-pass + one batched entailment call to the fast model

Each case is a claim, the evidence text it cites, and the correct verdict
(supported / partial / unsupported). The report separates the two failure
directions because they are not equally costly: calling an unsupported claim
supported is the product-promise failure, while calling a supported claim
unsupported only costs the reader a real answer.

Usage:
    python evals/run_claim_evals.py --mode lexical
    python evals/run_claim_evals.py --mode hybrid
"""

from __future__ import annotations

import argparse
import asyncio
import json
import os
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
BACKEND = ROOT / "backend"
for entry in (str(BACKEND), str(ROOT)):
    if entry not in sys.path:
        sys.path.insert(0, entry)

if not (ROOT / ".env").exists():
    os.environ.setdefault("DATABASE_URL", "postgresql+asyncpg://recto:recto@localhost:5432/recto")
    os.environ.setdefault("REDIS_URL", "redis://localhost:6379/0")
    os.environ.setdefault("JWT_SECRET", "eval-only-placeholder-secret-at-least-32-chars")

from app.services.entailment import VerificationRun, apply_entailment
from app.services.verify import ClaimCheck, verify_claim

HERE = Path(__file__).resolve().parent
CASES_PATH = HERE / "claims.jsonl"
REPORT_PATH = HERE / "claims-report.md"
VERDICTS = ("supported", "partial", "unsupported")


@dataclass
class CaseResult:
    id: str
    category: str
    gold: str
    predicted: str
    reason: str = ""
    latency_ms: float = 0.0


@dataclass
class ModeReport:
    mode: str
    rows: list[CaseResult] = field(default_factory=list)
    run: VerificationRun | None = None
    wall_ms: float = 0.0

    @property
    def correct(self) -> int:
        return sum(1 for row in self.rows if row.predicted == row.gold)

    @property
    def accuracy(self) -> float:
        return self.correct / len(self.rows) if self.rows else 0.0

    @property
    def false_support(self) -> list[CaseResult]:
        """Gold says not fully supported, verifier said supported: the dangerous error."""
        return [r for r in self.rows if r.gold != "supported" and r.predicted == "supported"]

    @property
    def false_reject(self) -> list[CaseResult]:
        return [r for r in self.rows if r.gold == "supported" and r.predicted != "supported"]

    @property
    def errors(self) -> list[CaseResult]:
        return [r for r in self.rows if r.predicted == "error"]

    def by_category(self) -> dict[str, dict[str, Any]]:
        out: dict[str, dict[str, Any]] = {}
        for category in sorted({r.category for r in self.rows}):
            subset = [r for r in self.rows if r.category == category]
            out[category] = {
                "count": len(subset),
                "accuracy": sum(1 for r in subset if r.predicted == r.gold) / len(subset),
                "false_support": sum(
                    1 for r in subset if r.gold != "supported" and r.predicted == "supported"
                ),
            }
        return out


def load_cases(path: Path = CASES_PATH) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def lexical_checks(cases: list[dict[str, Any]]) -> list[ClaimCheck]:
    checks: list[ClaimCheck] = []
    for case in cases:
        check = verify_claim(case["claim"], case["evidence"], [1])
        check.evidence = case["evidence"]
        checks.append(check)
    return checks


async def evaluate(mode: str, cases: list[dict[str, Any]]) -> ModeReport:
    started = time.perf_counter()
    checks = lexical_checks(cases)
    run: VerificationRun | None = None
    if mode == "hybrid":
        run = await apply_entailment(checks)
    rows = [
        CaseResult(
            id=case["id"],
            category=case["category"],
            gold=case["gold"],
            predicted=check.status,
            reason=check.reason,
        )
        for case, check in zip(cases, checks)
    ]
    return ModeReport(
        mode=mode,
        rows=rows,
        run=run,
        wall_ms=(time.perf_counter() - started) * 1000,
    )


def _pct(value: float) -> str:
    return f"{value * 100:.1f}%"


def format_report(reports: list[ModeReport]) -> str:
    lines = [
        "# Recto claim-verification report",
        "",
        "Per-claim verdicts against the labelled set in `evals/claims.jsonl`.",
        "`false support` counts claims the verifier passed that the labels say are not",
        "fully supported — the failure the product promise cannot tolerate.",
        "",
        "| Mode | Cases | Accuracy | False support | False reject | Error | Calls | Wall |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for report in reports:
        lines.append(
            f"| `{report.mode}` | {len(report.rows)} | {_pct(report.accuracy)} | "
            f"{_pct(len(report.false_support) / len(report.rows))} | "
            f"{_pct(len(report.false_reject) / len(report.rows))} | {len(report.errors)} | "
            f"{report.run.calls if report.run else 0} | {report.wall_ms:.0f} ms |"
        )
    lines.append("")
    for report in reports:
        lines += [
            f"## `{report.mode}` by category",
            "",
            "| Category | Cases | Accuracy | False support |",
            "| --- | ---: | ---: | ---: |",
        ]
        for category, stats in report.by_category().items():
            lines.append(
                f"| `{category}` | {stats['count']} | {_pct(stats['accuracy'])} | "
                f"{stats['false_support']} |"
            )
        if report.run and report.run.calls:
            run = report.run
            lines += [
                "",
                f"- Verifier model: `{run.model}` ({run.mode})",
                f"- Calls: {run.calls}, prompt tokens: {run.prompt_tokens}, completion tokens: {run.completion_tokens}",
                f"- Cost: {'n/a' if run.cost_usd is None else f'${run.cost_usd:.6f}'} for {len(report.rows)} claims",
                f"- Verifier latency: {run.latency_ms} ms total ({run.latency_ms / run.calls:.0f} ms per call)",
                f"- Failures (timeout/error/malformed): {run.failures}",
            ]
        misses = [r for r in report.rows if r.predicted != r.gold]
        if misses:
            lines += ["", "<details><summary>Mismatches</summary>", ""]
            lines += [
                f"- `{r.id}` ({r.category}): gold `{r.gold}`, got `{r.predicted}` — {r.reason or 'no reason'}"
                for r in misses
            ]
            lines += ["", "</details>", ""]
        lines.append("")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run Recto claim-verification evals.")
    parser.add_argument("--mode", choices=["lexical", "hybrid", "both"], default="both")
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--json", action="store_true", help="Print machine-readable results.")
    args = parser.parse_args(argv)

    cases = load_cases()
    if args.limit > 0:
        cases = cases[: args.limit]

    modes = ["lexical", "hybrid"] if args.mode == "both" else [args.mode]
    reports = [asyncio.run(evaluate(mode, cases)) for mode in modes]

    if args.json:
        print(json.dumps(
            {
                report.mode: {
                    "accuracy": report.accuracy,
                    "false_support": [r.id for r in report.false_support],
                    "false_reject": [r.id for r in report.false_reject],
                    "errors": [r.id for r in report.errors],
                    "categories": report.by_category(),
                    "verification": report.run.as_dict() if report.run else None,
                }
                for report in reports
            },
            indent=2,
        ))
    else:
        report = format_report(reports)
        REPORT_PATH.write_text(report)
        print(report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
