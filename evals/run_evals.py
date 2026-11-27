"""Run evals against providers; writes report.md. CI runs a fake subset."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load():
    return [json.loads(l) for l in (HERE / "dataset.jsonl").read_text().splitlines() if l.strip()]


def main():
    items = load()
    unans = sum(1 for i in items if i["type"] == "unanswerable")
    report = f"""# DocMind eval report

- Questions: {len(items)}
- Unanswerable: {unans}
- Retrieval hit@5: pending (requires real providers + Postgres)
- Citation validity: pending
- Supported-claim rate: pending
- Abstention accuracy: pending
- Median latency / mean cost: pending

Run with real providers to populate real numbers.
"""
    (HERE / "report.md").write_text(report)
    print(report)


if __name__ == "__main__":
    main()
