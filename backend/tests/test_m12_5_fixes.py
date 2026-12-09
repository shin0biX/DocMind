"""M12.5 regressions: sufficiency, spreadsheet formulas, rewrite fidelity, notes."""

from __future__ import annotations

from app.services import sufficiency
from app.services.formula import evaluate_sheet
from app.services.parsers import parse_pptx, parse_xlsx
from app.services.rewrite import _clean_rewrite, preserves_constraints


class TestSufficiency:
    def test_missing_identifier_is_insufficient(self):
        verdict = sufficiency.assess(
            "What is the liability cap in clause 9.2?",
            ["The liability cap in this agreement is limited."],
        )
        assert not verdict.sufficient
        assert "clause 9.2" in verdict.reason

    def test_present_identifier_is_sufficient(self):
        verdict = sufficiency.assess(
            "What is the liability cap in clause 9.2?",
            ["Clause 9.2 The liability cap is 2,000,000."],
        )
        assert verdict.sufficient

    def test_absent_attribute_relation_is_detected(self):
        corpus = [
            (
                "Kestrelvale procures steel from Aalton Steel Group under a supply "
                "agreement. Volumes are reviewed quarterly."
            )
        ]
        verdict = sufficiency.assess(
            "What average price per tonne did Kestrelvale pay Aalton Steel Group?",
            [corpus[0]],
            corpus_texts=corpus,
        )
        assert not verdict.sufficient
        assert "price" in verdict.reason or "tonne" in verdict.reason

    def test_verbs_and_paraphrases_do_not_trigger_abstention(self):
        corpus = [
            (
                "The Northern region accounted for the largest share of revenue and "
                "the difference against plan was reconciled by finance."
            )
        ]
        verdict = sufficiency.assess(
            "Which region accounted for the largest share, and what difference "
            "was reconciled?",
            [corpus[0]],
            corpus_texts=corpus,
        )
        assert verdict.sufficient

    def test_instruction_sentences_are_not_entities(self):
        assert sufficiency.entity_terms("Quote the exact wording from the audit report") == [
            "Quote"  # sentence-initial verb is dropped
        ] or sufficiency.entity_terms("Quote the exact wording from the audit report") == []

    def test_empty_evidence_is_insufficient(self):
        verdict = sufficiency.assess("What is revenue?", [])
        assert not verdict.sufficient
        assert verdict.reason == "no evidence retrieved"


class TestFormulaEvaluation:
    def test_sum_and_derived_chain(self):
        formulas = {
            "D4": "=SUM(B2:B3)",
            "D5": "=D4*2",
        }
        cached = {"B2": 10, "B3": 15}
        result = evaluate_sheet(formulas, cached)
        assert result.values["D4"] == 25
        assert result.values["D5"] == 50
        assert not result.unsupported

    def test_round_average_and_if(self):
        formulas = {
            "C1": "=ROUND(AVERAGE(A1:A3),1)",
            "C2": "=IF(C1>10,\"high\",\"low\")",
        }
        result = evaluate_sheet(formulas, {"A1": 9, "A2": 12, "A3": 13})
        assert result.values["C1"] == 11.3
        assert result.values["C2"] == "high"

    def test_division_by_zero_is_unsupported_not_zero(self):
        result = evaluate_sheet({"B1": "=A1/A2"}, {"A1": 5, "A2": 0})
        assert "B1" in result.unsupported
        assert "B1" not in result.values

    def test_unknown_function_is_flagged(self):
        result = evaluate_sheet({"B1": "=VLOOKUP(A1,A2:B4,2,FALSE)"}, {"A1": "x"})
        assert "unsupported function VLOOKUP" in result.unsupported["B1"]

    def test_circular_reference_is_flagged(self):
        result = evaluate_sheet({"B1": "=C1", "C1": "=B1"}, {})
        assert result.circular or "B1" in result.unsupported
        assert "B1" not in result.values

    def test_text_in_range_is_ignored_by_sum(self):
        result = evaluate_sheet({"D1": "=SUM(C1:C3)"}, {"C1": 1, "C2": "note", "C3": 2})
        assert result.values["D1"] == 3


class TestSpreadsheetIngestion:
    def test_uncached_formula_is_computed_and_keeps_provenance(self, tmp_path):
        from openpyxl import Workbook

        wb = Workbook()
        sheet = wb.active
        sheet.title = "Trading"
        sheet.append(["Item", "Amount"])
        sheet.append(["Revenue", 1000])
        sheet.append(["Cost", 400])
        sheet.append(["Operating profit", "=B2-B3"])
        sheet.append(["Total", "=SUM(B2:B3)"])
        sheet.append(["Text", '=TEXTJOIN(",",TRUE,B2:B3)'])
        path = tmp_path / "workbook.xlsx"
        wb.save(path)

        pages = parse_xlsx(str(path))
        text = "\n".join(page.text for page in pages)
        assert "=B2-B3 → 600 (computed)" in text
        assert "=SUM(B2:B3) → 1400 (computed)" in text
        assert "unsupported" in text
        assert "B5" in text  # the cell reference survives


class TestRewriteFidelity:
    def test_constraints_must_survive(self):
        assert preserves_constraints(
            "What did the £1.2m provision cover in FY2026?",
            "What did the £1.2m provision cover in FY2026?",
        )
        assert not preserves_constraints(
            "What did the £1.2m provision cover?",
            "What did the provision cover?",
        )

    def test_rewrite_that_drops_an_amount_falls_back_to_original(self):
        original = "And what was the KV-440X variance of £96,300?"
        rewritten = _clean_rewrite("What was the variance?", original)
        assert rewritten == original

    def test_rewrite_that_keeps_constraints_is_used(self):
        original = "And what about the £96,300 variance?"
        rewritten = _clean_rewrite("What was the £96,300 variance?", original)
        assert rewritten == "What was the £96,300 variance?"


class TestPptxNotes:
    def test_speaker_notes_are_ingested(self, tmp_path):
        from pptx import Presentation

        prs = Presentation()
        slide = prs.slides.add_slide(prs.slide_layouts[1])
        slide.shapes.title.text = "FY2026 trading"
        slide.placeholders[1].text = "Revenue grew 8%."
        slide.notes_slide.notes_text_frame.text = (
            "Analyst note: the growth excludes the disposed fuels business."
        )
        path = tmp_path / "deck.pptx"
        prs.save(str(path))

        pages = parse_pptx(str(path))
        assert "Revenue grew 8%." in pages[0].text
        assert "Notes: Analyst note: the growth excludes the disposed fuels business." in pages[0].text


def test_malformed_formula_is_reported_not_guessed():
    result = evaluate_sheet({"A1": "=1+"}, {})
    assert "A1" not in result.values
    assert "A1" in result.unsupported


