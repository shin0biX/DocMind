"""Unit tests for the M12 grader's claim-coverage semantics.

These pin the behaviours the regrade relies on so a later edit cannot
silently swing the frozen-run accuracy again:

- numbers are compared with rounding tolerated in **both** directions;
- ``[n]`` citation markers are pointers, not asserted figures;
- claims the key marks ``(optional`` are not graded;
- clause/version identifiers are not required figures;
- a day-of-month is satisfied by the same month (and year);
- hedge words ("approximately") do not fail an exact answer.
"""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"
sys.path.insert(0, str(SCRIPTS))

import grade_m12 as G


@pytest.mark.parametrize(
    ("expected", "actual"),
    [
        ({17.4}, {17.44}),   # answer carries more precision than the key
        ({17.44}, {17.4}),   # key carries more precision than the answer
        ({67.195}, {67.2}),
        ({67.195}, {67.19}),
    ],
)
def test_numbers_match_tolerates_rounding_both_directions(expected, actual):
    assert G.numbers_match(expected, actual)


@pytest.mark.parametrize(
    ("expected", "actual"),
    [({17.4}, {18.0}), ({250000}, {205000}), ({4.5}, {45})],
)
def test_numbers_match_rejects_a_different_figure(expected, actual):
    assert not G.numbers_match(expected, actual)


def test_citation_markers_are_not_asserted_figures():
    assert G.asserted_numbers("Total is 250 [3] and 17.5% [12]") == {250.0, 17.5}
    assert G.guessed_numeric("value 12 [4]") == {12.0}


def test_optional_claims_are_skipped():
    key = {"claims": ["Vendor is Acme", "Due date is 3 March (optional)"]}
    score, missed = G.claim_coverage(key, "The vendor is Acme.")
    assert score == 1.0 and missed == []


def test_all_optional_claims_count_as_covered():
    score, missed = G.claim_coverage({"claims": ["x (optional)"]}, "")
    assert (score, missed) == (1.0, [])


def test_identifier_spans_are_not_required_figures():
    key = {"claims": ["Clause 4.6 caps liability at 250000"]}
    score, missed = G.claim_coverage(key, "Liability is capped at 250000.")
    assert score == 1.0, missed


def test_day_of_month_passes_on_month_and_year():
    key = {"claims": ["Effective 1 March 2027"]}
    score, missed = G.claim_coverage(key, "It is effective March 2027.")
    assert score == 1.0, missed


def test_hedge_words_do_not_fail_an_exact_answer():
    key = {"claims": ["Revenue grew by approximately 5.1%"]}
    score, missed = G.claim_coverage(key, "Revenue grew by 5.1%.")
    assert score == 1.0, missed


def test_a_number_swap_without_an_anchor_is_not_covered():
    key = {"claims": ["Total is 841000 for Q3"]}
    score, missed = G.claim_coverage(key, "Total is 93500 for Q3.")
    assert score < 1.0 and missed
