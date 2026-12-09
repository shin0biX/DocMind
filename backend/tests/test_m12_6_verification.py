"""M12.6 adversarial verification: a quote or a number alone is not entailment.

Every case here passed the pre-M12.6 verifier while being wrong in the way the
M12.5 run showed 32 times: a correct figure attached to another entity, an
outdated contractual term, a real quotation carried alongside an invented fact,
and arithmetic that works but proves nothing about the question.
"""

from __future__ import annotations

from app.services.verify import verify_claim

SPEC = (
    "The maximum allowable working pressure (MAWP) is 25 bar for the KV-440 and "
    "40 bar for the KV-440X at 20 C. The full temperature range is -30 C to 150 C."
)

POLICY = (
    "PRO-PR-004 clause 6.4 requires a liability cap of at least GBP 500,000 for "
    "critical components. The earlier cap of GBP 250,000 was below that floor."
)

DEED = (
    "The variation deed dated 18 June 2026 raised the liability cap to GBP 750,000 "
    "with effect from 1 July 2026."
)


class TestEntityAttribution:
    def test_number_for_another_model_is_not_supported(self):
        # 40 bar is in the page, but for the KV-440X; the claim names the plain KV-440.
        two_models = (
            "The maximum allowable working pressure (MAWP) is 25 bar for the KV-440 at 20 C. "
            "The KV-440X is rated at 40 bar."
        )
        check = verify_claim("The KV-440 working pressure is 40 bar [1].", two_models)
        assert check.status != "supported"
        assert check.status in ("partial", "unsupported")

    def test_number_for_the_named_model_is_supported(self):
        check = verify_claim("The KV-440X working pressure is 40 bar [1].", SPEC)
        assert check.status == "supported"

    def test_identifier_absent_from_the_citation_refuses_support(self):
        # The number exists in the cited text but under a different policy.
        check = verify_claim("EX-2026-03 raises the cap to GBP 750,000 [1].", DEED)
        # Refused one way or the other: never shown as supported.
        assert check.status in ("partial", "unsupported")

    def test_money_attached_to_an_unmentioned_party_refuses_support(self):
        text = "Aalton Steel received a rebate of GBP 179,400 for the 2026 contract year."
        check = verify_claim("The Tarnwell rebate was GBP 179,400 [1].", text)
        assert check.status == "partial"


class TestOutdatedTerms:
    def test_superseded_cap_is_not_supported_by_the_new_deed(self):
        check = verify_claim("The liability cap is GBP 250,000 [1].", DEED)
        assert check.status != "supported"

    def test_current_cap_is_supported_by_the_deed(self):
        check = verify_claim("The liability cap is GBP 750,000 [1].", DEED)
        assert check.status == "supported"

    def test_policy_floor_is_supported_by_the_policy(self):
        check = verify_claim("The policy floor for critical components is GBP 500,000 [1].", POLICY)
        assert check.status == "supported"


class TestMisleadingQuotation:
    def test_quote_does_not_vouch_for_an_invented_figure(self):
        claim = (
            'The report says "the audit committee approved the dividend increase" '
            "and the payout was GBP 9,400,000 [1]."
        )
        evidence = "The audit committee approved the dividend increase on 12 February 2026."
        check = verify_claim(claim, evidence)
        assert check.status == "unsupported"
        assert any(atom.split(":")[0] in ("money", "num") for atom in check.missing_atoms)

    def test_quote_does_not_vouch_for_an_unrelated_assertion(self):
        claim = (
            'The register records "Approved by Board; ratified by Audit Committee 7 May 2026" '
            "and the exception covered the period after 30 June 2026 [1]."
        )
        evidence = "The register records: Approved by Board; ratified by Audit Committee 7 May 2026."
        check = verify_claim(claim, evidence)
        assert check.status != "supported"

    def test_a_plain_verbatim_quotation_is_still_supported(self):
        claim = (
            'The deed states "raised the liability cap to GBP 750,000 with effect from '
            '1 July 2026" [1].'
        )
        check = verify_claim(claim, DEED)
        assert check.status == "supported"
        assert check.source in ("quotation", "lexical", "arithmetic")


class TestArithmetic:
    def test_correct_maths_on_absent_operands_is_unsupported(self):
        # 18.7 x 4.5% really is 841.5, but the cited text never states 18.7.
        claim = "A 4.5% reduction on GBP 18.7m gives an annualised saving of GBP 841k [1]."
        evidence = "Price reduction of 4.5% applied to schedule prices from 1 August 2026."
        check = verify_claim(claim, evidence)
        assert check.status == "unsupported"

    def test_derived_figure_from_cited_operands_is_supported(self):
        claim = "(156,240 - 148,610) / 148,610 x 100 = 5.1% [1]."
        evidence = "Revenue 156,240 148,610 for the years ended 31 December 2026 and 2025."
        check = verify_claim(claim, evidence)
        assert check.status == "supported"

    def test_correct_maths_does_not_prove_a_claim_about_a_different_conclusion(self):
        claim = "The supplier spend of 18.7m times 4.5 percent is 841k, so the rebate is 841k [1]."
        evidence = "Supplier spend was GBP 18.7m. The rebate rate is 4.5 percent."
        check = verify_claim(claim, evidence)
        assert check.status in ("partial", "unsupported")


class TestAbsenceClaims:
    def test_absence_is_never_supported_by_a_passage(self):
        claim = 'The documents do not state the engagement partner [1].'
        check = verify_claim(claim, SPEC)
        assert check.status != "supported"
        assert check.status == "partial"
        assert "absent" in check.reason

    def test_absence_with_a_quotation_is_still_partial(self):
        claim = (
            'The sources do not state a fire, only that "The maximum allowable working '
            'pressure (MAWP) is 25 bar for the KV-440" [1].'
        )
        check = verify_claim(claim, SPEC)
        assert check.status == "partial"

    def test_negative_statement_is_detected(self):
        from app.services.verify import is_absence_claim

        assert is_absence_claim("The documents do not disclose the interest margin.")
        assert is_absence_claim("No mention of a fire at Leeds is recorded.")
        assert not is_absence_claim("The margin is 1.75% over SONIA.")


class TestAbstentionFlag:
    def test_plain_language_abstention_is_flagged(self):
        from app.services.verify import is_abstaining_answer

        assert is_abstaining_answer("Not stated", "The documents do not state the engagement partner.")
        assert is_abstaining_answer("Margin not stated", "The interest margin is not disclosed.")
        assert is_abstaining_answer("", "No mention of a fire at Leeds appears in the documents.")

    def test_a_normal_answer_is_not_flagged(self):
        from app.services.verify import is_abstaining_answer

        assert not is_abstaining_answer(
            "40 bar", "The KV-440X maximum allowable working pressure is 40 bar at 20 C. [1]"
        )
        assert not is_abstaining_answer("5.1%", "Revenue grew 5.1% from FY2025 to FY2026. [3]")

    def test_partial_answer_with_one_missing_part_is_not_flagged_whole(self):
        from app.services.verify import is_abstaining_answer

        answer = (
            "- The maximum allowable working pressure is 40 bar at 20 C [1].\n"
            "- The temperature range is not stated in the cited sources [2]."
        )
        assert not is_abstaining_answer("40 bar", answer)
