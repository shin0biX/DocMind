import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from evals.run_evals import (
    EvalRow,
    hit_at_k,
    load_dataset,
    reciprocal_rank,
    render_chart,
    run_offline_eval,
    summarize_results,
)


def test_hit_at_k_and_mrr():
    assert hit_at_k([3, 6, 1], [6], k=5) == 1.0
    assert hit_at_k([1, 2, 3, 4, 5, 6], [6], k=5) == 0.0
    assert reciprocal_rank([3, 6, 1], [6]) == 0.5
    assert reciprocal_rank([1, 2], [6]) == 0.0


def test_summarize_and_chart_render(tmp_path):
    rows = [
        EvalRow("Q1", "invoice.pdf", "lookup", [1], [1, 2], False, 1, 1, 1, 1, 12.0, 0.001),
        EvalRow("Q2", "msa.pdf", "unanswerable", [], [], True, 0, 0, 0, 0, 4.0, 0.0),
    ]
    metrics = summarize_results(rows)
    assert metrics["hit_at_5"] == 1.0
    assert metrics["mrr"] == 1.0
    assert metrics["citation_validity"] == 1.0
    assert metrics["supported_claim_rate"] == 1.0
    assert metrics["abstention_accuracy"] == 1.0
    assert metrics["mean_cost_usd"] == 0.0005

    chart_path = tmp_path / "report.png"
    render_chart(metrics, chart_path, "test")
    assert chart_path.exists()
    assert chart_path.read_bytes()[:8] == b"\x89PNG\r\n\x1a\n"


@pytest.mark.asyncio
async def test_offline_eval_subset():
    items = load_dataset()[:6]
    rows, label = await run_offline_eval(items)
    assert "offline" in label
    assert len(rows) == 6
    metrics = summarize_results(rows)
    assert metrics["hit_at_5"] >= 0.8
