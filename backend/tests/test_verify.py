"""Claim-level verification: a citation must support the sentence, not just accompany it."""

from app.services.citations import grounding
from app.services.verify import summarize, verify_claim, verify_claims

CHUNKS = {
    1: "6. TERMINATION. Either party may terminate this Agreement on 30 days written notice.",
    2: "The liability cap is USD 2,000,000 per contract year. Governed by Delaware law.",
    3: "The initial term is 24 months from 1 February 2026.",
}


def test_number_mismatch_is_not_supported():
    check = verify_claim("The termination notice period is 45 days [1].", CHUNKS[1])
    assert check.status == "unsupported"
    assert any(atom.startswith("num:") for atom in check.missing_atoms)
    # The old marker-only grounding would have called this supported.
    assert grounding("The termination notice period is 45 days [1].", {1}) == (1, 1)


def test_matching_number_and_paraphrase_is_supported():
    check = verify_claim("Either party can terminate on 30 days written notice [1].", CHUNKS[1])
    assert check.status == "supported"
    assert check.missing_atoms == []


def test_sentence_without_marker_is_unsupported():
    check = verify_claim("The contract renews automatically every year.", CHUNKS[1])
    assert check.status == "unsupported"
    assert check.markers == []


def test_wrong_source_for_claim_is_not_supported():
    check = verify_claim("The termination notice period is 30 days [2].", CHUNKS[2])
    assert check.status in {"partial", "unsupported"}
    assert any(atom.startswith("num:") for atom in check.missing_atoms)


def test_currency_atom_must_appear_in_evidence():
    ok = verify_claim("The liability cap is USD 2,000,000 [2].", CHUNKS[2])
    assert ok.status == "supported"
    bad = verify_claim("The liability cap is USD 5,000,000 [2].", CHUNKS[2])
    assert bad.status == "unsupported"


def test_fully_unsupported_overlap_is_unsupported():
    claim = "Employees receive stock options after four years of service [3]."
    assert verify_claim(claim, CHUNKS[3]).status == "unsupported"


def test_verify_claims_maps_markers_and_counts():
    answer = (
        "HEADLINE: 30 days\n\n"
        "The termination notice period is 30 days [1]. "
        "The agreement is governed by Delaware law [2]. "
        "It also guarantees a 12-month price freeze [1]."
    )
    checks = verify_claims(answer, CHUNKS, {1, 2})
    statuses = [c.status for c in checks]
    assert statuses[0] == "supported"
    assert statuses[1] == "supported"
    assert statuses[2] == "unsupported"

    counts = summarize(checks)
    assert counts["total"] == 3
    assert counts["supported"] == 2
    assert counts["unsupported"] == 1


def test_multi_source_claim_can_be_supported():
    evidence = CHUNKS[1] + "\n" + CHUNKS[3]
    check = verify_claim("The term is 24 months with 30 days notice [1][3].", evidence)
    assert check.status == "supported"
    assert check.markers == [1, 3]


def test_dates_from_other_sources_do_not_verify():
    check = verify_claim("The agreement started on 1 March 2025 [3].", CHUNKS[3])
    assert check.status != "supported"
    assert any(atom.startswith(("num:", "date:")) for atom in check.missing_atoms)
