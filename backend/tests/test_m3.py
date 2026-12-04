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
from app.services.summarize import (
    summarize_document_with_usage,
    summarize_multi_documents_with_usage,
)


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


def test_pdf_export_for_chat_and_summary():
    import unicodedata

    import fitz
    from app.services.pdf_export import build_chat_pdf, build_summary_markdown, build_summary_pdf

    chat_pdf = build_chat_pdf(
        title="Integrity Audit Q&A",
        document_names=["report.pdf"],
        messages=[
            {"role": "user", "content": "What changed?"},
            {
                "role": "assistant",
                "headline": "report.txt altered",
                "content": "SHA-256 mismatch on report.txt [1].",
                "citations": [
                    {"n": 1, "page_start": 5, "document_name": "report.pdf", "snippet": "report.txt FAILED"}
                ],
                "grounding": {"supported": 1, "total": 1},
                "usage": {"model": "glm-5.3-flash", "latency_ms": 1200},
            },
        ],
    )
    assert chat_pdf.startswith(b"%PDF-")
    with fitz.open(stream=chat_pdf, filetype="pdf") as pdf:
        extracted = "\n".join(page.get_text() for page in pdf)
    assert "CONVERSATION SUMMARY" in extracted
    assert "What changed?" in extracted
    assert "report.txt altered" in extracted
    assert "p.5" in extracted

    sum_pdf = build_summary_pdf(
        document_name="report.pdf",
        model="glm-5.3-flash",
        result={
            "tldr": "One file failed hash verification.",
            "key_points": [{"text": "report.txt changed", "pages": [5]}],
            "action_items": [{"text": "Rotate baseline", "owner": "SecOps", "due": "2026-12-05", "pages": [6]}],
        },
    )
    assert sum_pdf.startswith(b"%PDF-")
    with fitz.open(stream=sum_pdf, filetype="pdf") as pdf:
        sum_text = unicodedata.normalize("NFKC", "\n".join(page.get_text() for page in pdf))
    assert "One file failed hash verification." in sum_text
    assert "Rotate baseline" in sum_text

    md = build_summary_markdown(
        document_name="report.pdf",
        model="glm-5.3-flash",
        result={"tldr": "Short.", "key_points": [], "action_items": []},
    )
    assert "# Summary: report.pdf" in md


@pytest.mark.asyncio
async def test_multi_doc_summary_balances_every_document():
    from app.providers.llm.base import LLMProvider

    seen_prompts: list[str] = []

    class _StubProvider(LLMProvider):
        @property
        def name(self) -> str:
            return "stub-multi"

        async def stream(self, messages: list[dict], **kwargs):
            yield "{}"

        async def complete_json(self, messages: list[dict], schema: dict | None = None, **kwargs) -> dict:
            seen_prompts.append(messages[-1]["content"])
            return {
                "tldr": "Combined brief across invoice, certificate, and deck.",
                "key_points": [
                    {"text": "[invoice.pdf] Invoice total $1,200.", "pages": [1]},
                    {"text": "[cert.pdf] Certificate issued to Ujjawal.", "pages": [1]},
                ],
                "action_items": [],
            }

    huge_deck = [(i, f"Slide {i} content " * 120) for i in range(1, 30)]
    docs_with_pages = [
        ("deck.pptx", huge_deck),
        ("invoice.pdf", [(1, "Invoice #42 Total $1,200 due May 1.")]),
        ("cert.pdf", [(1, "Certificate of Completion awarded to Ujjawal.")]),
    ]
    result, p_tok, c_tok = await summarize_multi_documents_with_usage(
        docs_with_pages, "Project CHECK", provider=_StubProvider()
    )
    assert "invoice" in seen_prompts[0] and "Ujjawal" in seen_prompts[0] and "Slide 29 content" in seen_prompts[0]
    assert len(result["key_points"]) == 2
    assert p_tok > 0 and c_tok > 0


def test_chat_pdf_renders_markdown_tables_unicode_and_clean_title():
    import fitz
    from app.services.pdf_export import build_chat_pdf

    md_body = (
        "HEADLINE: Self and Body Co-existence\n\n"
        "## Chapter 1: Basics\n\n"
        "- A human being is co-existence of **Self (मैं)** and **Body (शरीर)**. [1]\n\n"
        "| Need (आवश्यकता) | Self (मैं) | Body (शरीर) |\n"
        "| --- | --- | --- |\n"
        "| Happiness | Respect (सम्मान) | Physical Facility |\n"
    )
    pdf_bytes = build_chat_pdf(
        title="do one thing create chapters of this pdf and teach me the wh",
        document_names=["Unit-2.ppt"],
        messages=[
            {
                "role": "user",
                "content": "do one thing create chapters of this pdf and teach me the whole contents cleanly",
            },
            {
                "role": "assistant",
                "headline": "Self and Body Co-existence",
                "content": md_body,
                "citations": [
                    {
                        "n": p,
                        "page_start": p,
                        "document_name": "Unit-2.ppt",
                        "snippet": "| Need | Happiness | Full phrase without midword clipping test string.",
                    }
                    for p in [1, 2, 3, 4, 10]
                ],
            },
        ],
    )
    assert pdf_bytes.startswith(b"%PDF-")
    with fitz.open(stream=pdf_bytes, filetype="pdf") as pdf:
        full_text = "\n".join(page.get_text() for page in pdf)
    assert "whole contents cleanly" in full_text
    assert "HEADLINE:" not in full_text
    assert "| --- |" not in full_text
    assert "p.1–4, p.10" in full_text
    assert "■" not in full_text
    assert "Chapter 1: Basics" in full_text
