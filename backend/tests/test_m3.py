from types import SimpleNamespace

import pytest
from app.services.extract import (
    confidence,
    extraction_to_csv,
    locate_quote_source,
    normalize_extraction_result,
    preset_fields,
    validate_field_value,
    verify_quote,
)
from app.services.question_bank import parse_questions
from app.services.summarize import summarize_document_with_usage


def test_presets():
    assert "vendor" in preset_fields("invoice")
    assert "governing_law" in preset_fields("contract")


def test_verify_quote():
    assert verify_quote("Total: $1,200", "Invoice\nTotal: $1,200\nThank you")
    assert not verify_quote("not present", "Invoice Total: $1,200")


def test_parse_questions():
    text = "1. What is the total?\n- Who is the vendor?\n\nWhat is the total?\n"
    assert parse_questions(text) == ["What is the total?", "Who is the vendor?"]


def test_confidence():
    assert confidence("value", True) == "high"
    assert confidence("value", False) == "low"
    assert confidence(None, True) == "low"


def test_validate_dates_and_locate_quote_bboxes():
    assert validate_field_value("due_date", "April 30, 2026") == "2026-04-30"
    assert validate_field_value("issue_date", "2026-04-01") == "2026-04-01"

    pages = [
        SimpleNamespace(page_no=1, text="ACME Supplies Ltd"),
        SimpleNamespace(page_no=2, text="Due Date: April 30, 2026\nTotal: $10,355.00"),
    ]
    chunks = [
        SimpleNamespace(
            page_start=2, page_end=2,
            text="Due Date: April 30, 2026 Total: $10,355.00",
            bboxes=[{"page": 2, "x0": 0.1, "y0": 0.4, "x1": 0.6, "y1": 0.45}],
        ),
    ]
    source = locate_quote_source("Total: $10,355.00", pages, chunks)
    assert source is not None
    assert source["verified"] is True
    assert source["page"] == 2
    assert source["bboxes"] == [{"page": 2, "x0": 0.1, "y0": 0.4, "x1": 0.6, "y1": 0.45}]

    normalized = normalize_extraction_result(
        {
            "vendor": {"value": "ACME Supplies Ltd", "quote": "ACME Supplies Ltd", "page": 1},
            "due_date": {"value": "April 30, 2026", "quote": "Due Date: April 30, 2026", "page": 2},
            "total": {"value": "$999", "quote": "fabricated quote", "page": 1},
        },
        ["vendor", "due_date", "total"],
        pages,
        chunks,
    )
    assert normalized["vendor"]["confidence"] == "high"
    assert normalized["due_date"]["value"] == "2026-04-30"
    assert normalized["due_date"]["source"]["page"] == 2
    assert normalized["total"]["source"]["verified"] is False
    assert normalized["total"]["confidence"] == "low"

    csv_text = extraction_to_csv(normalized)
    assert "field,value,confidence,page,verified,quote" in csv_text
    assert "due_date,2026-04-30,high,2,True" in csv_text


@pytest.mark.asyncio
async def test_summary_repair_retry_validates_schema(monkeypatch):
    from app.providers.llm.base import LLMProvider

    attempts = 0

    class _RepairProvider(LLMProvider):
        @property
        def name(self) -> str:
            return "stub-summary"

        async def stream(self, messages: list[dict], **kwargs):
            yield "{}"

        async def complete_json(self, messages: list[dict], schema: dict | None = None, **kwargs) -> dict:
            nonlocal attempts
            attempts += 1
            if attempts == 1:
                return {"wrong_key": "oops"}
            return {
                "tldr": "Short summary.",
                "key_points": [{"text": "Notice is 30 days.", "pages": [6]}],
                "action_items": [{"text": "Review clause.", "owner": "Legal", "due": None, "pages": [6]}],
            }

    monkeypatch.setattr("app.services.summarize.get_llm_provider", lambda: _RepairProvider())
    result, prompt_tok, comp_tok = await summarize_document_with_usage("msa.pdf", ["Termination 30 days."])
    assert attempts == 2
    assert result["tldr"] == "Short summary."
    assert result["key_points"][0]["pages"] == [6]
    assert prompt_tok > 0 and comp_tok > 0
