"""Regression gates for claim-level verification quality.

The labelled set in `evals/claims.jsonl` is the independent measure of whether the
verifier is right about individual claims. Deterministic checks run in CI; the
model-based accuracy gate runs when RECTO_LIVE_VERIFY_EVAL=1 so a CI job with
provider credentials can enforce it without every local test spending tokens.
"""

from __future__ import annotations

import importlib.util
import os
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("run_claim_evals", ROOT / "evals" / "run_claim_evals.py")
assert SPEC and SPEC.loader
claim_evals = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = claim_evals
SPEC.loader.exec_module(claim_evals)

CASES = claim_evals.load_cases()
VERDICTS = {"supported", "partial", "unsupported"}
CATEGORIES = {
    "supported_paraphrase",
    "negation",
    "entity_swap",
    "number_mismatch",
    "date_mismatch",
    "contradiction",
    "partial",
    "absent",
}


def test_dataset_is_labelled_and_covers_every_failure_mode():
    assert len(CASES) >= 40
    assert len({case["id"] for case in CASES}) == len(CASES)
    assert {case["gold"] for case in CASES} <= VERDICTS
    assert {case["category"] for case in CASES} == CATEGORIES
    for case in CASES:
        assert case["claim"].strip()
        assert case["evidence"].strip()


def test_lexical_layer_never_passes_a_wrong_number():
    report = claim_evals.asyncio.run(claim_evals.evaluate("lexical", CASES))
    by_category = report.by_category()
    assert by_category["number_mismatch"]["false_support"] == 0
    assert by_category["number_mismatch"]["accuracy"] == 1.0
    # Paraphrases must not be rejected wholesale by the lexical layer.
    assert by_category["supported_paraphrase"]["accuracy"] >= 0.75
    assert report.accuracy >= 0.5


@pytest.mark.skipif(
    not os.environ.get("RECTO_LIVE_VERIFY_EVAL"),
    reason="set RECTO_LIVE_VERIFY_EVAL=1 (and provider credentials) to run the model-backed gate",
)
def test_hybrid_verifier_beats_lexical_on_claim_accuracy():
    lexical = claim_evals.asyncio.run(claim_evals.evaluate("lexical", CASES))
    hybrid = claim_evals.asyncio.run(claim_evals.evaluate("hybrid", CASES))
    assert hybrid.run is not None and hybrid.run.failures == 0
    assert hybrid.accuracy >= 0.85
    assert hybrid.accuracy > lexical.accuracy
    assert hybrid.false_support == []
    assert hybrid.run.calls <= max(1, len(CASES) // 10)
