"""M12 recovery regressions: retrieval scope, sentence integrity, verification.

Each test pins a failure observed in the M12 benchmark run:

* Q01 abstained because decomposition narrowed retrieval to a workbook whose
  name shared generic words with the question;
* Q03/Q04 marked correct, quoted claims ``unsupported``/``error`` because the
  sentence splitter broke on ``P. Raghunathan`` and ``(p. 18)`` and because a
  20 s verifier timeout failed the whole batch;
* Q06/Q08 derived figures were rejected for not appearing verbatim;
* Q18/Q27 lost spreadsheet formulas and cell references at ingestion.
"""

from __future__ import annotations

import asyncio
import json
import time
from collections.abc import AsyncIterator

import pytest
from app.config import settings
from app.providers.llm.base import LLMProvider
from app.services.citations import split_sentences
from app.services.coverage import evaluate_coverage
from app.services.decomposition import QuestionComponent, QuestionDecomposition, _extract_doc_hints
from app.services.entailment import apply_entailment, candidates
from app.services.parsers import parse_xlsx
from app.services.question_text import split_instructions
from app.services.retrieval import (
    ComponentRetrievalResult,
    RetrievalBundle,
    Retrieved,
    _resolve_target_doc_ids,
    exact_identifier_terms,
)
from app.services.rewrite import needs_rewrite
from app.services.verify import verify_claim, verify_claims

CHUNKS = {
    1: (
        "5. Pressure and temperature ratings. 5.1 The maximum allowable working pressure "
        "(MAWP) is 25 bar for the KV-440 and 40 bar for the KV-440X at 20 °C, derated as "
        "set out below."
    ),
    2: "The FY2026 Annual Report (p. 18) states: \"Revenue grew 6.3% to £148.6m (2024: £139.8m).\"",
    3: "Inventories 18,940; Cost of sales 102,880.",
}


# --- sentence integrity -----------------------------------------------------


def test_sentence_splitter_keeps_initials_and_page_references():
    answer = (
        "HEADLINE: Chair\n\n"
        "- **Audit chair:** P. Raghunathan reported that the committee met [1]. "
        "The FY2026 Annual Report (p. 18) states: \"Revenue grew 6.3%\" [2].\n"
        "3. Dividend. The board approved it [3]."
    )
    sentences = split_sentences(answer)
    assert len(sentences) == 3
    assert sentences[0].startswith("- **Audit chair:** P. Raghunathan")
    assert "p. 18" in sentences[1]
    # The numbered label is merged forward instead of becoming a marker-less claim.
    assert sentences[2].startswith("3. Dividend. The board approved it [3].")


def test_lowercase_fragment_stays_with_its_cited_sentence():
    answer = "HEADLINE: x\n\nThe notice period is 30 days [1]. which the board approved."
    sentences = split_sentences(answer)
    assert len(sentences) == 1
    assert sentences[0].endswith("[1]. which the board approved.")


# --- deterministic verification ---------------------------------------------


def test_verbatim_quotation_is_supported_without_a_model_call():
    claim = (
        'Product Technical Specifications (page 3) states: "The maximum allowable working '
        'pressure (MAWP) is 25 bar for the KV-440 and 40 bar for the KV-440X at 20 °C" [1].'
    )
    check = verify_claim(claim, CHUNKS[1])
    assert check.status == "supported"
    assert check.source == "quotation"
    assert check.decided_deterministically
    assert candidates([check]) == []


def test_derived_calculation_is_supported_when_operands_are_cited():
    claim = "18,940 / 102,880 × 365 = 67.2 days [3]."
    check = verify_claim(claim, CHUNKS[3])
    assert check.status == "supported"
    assert check.source == "arithmetic"
    assert check.decided_deterministically


def test_derived_calculation_with_invented_operand_is_not_supported():
    claim = "50,000 / 102,880 × 365 = 177.4 days [3]."
    check = verify_claim(claim, CHUNKS[3])
    assert check.status == "unsupported"
    assert check.source == "lexical"


def test_arithmetic_that_does_not_add_up_is_not_supported():
    claim = "18,940 / 102,880 × 365 = 72.0 days [3]."
    check = verify_claim(claim, CHUNKS[3])
    assert check.status != "supported"
    assert any(atom.startswith("num:") for atom in check.missing_atoms)


# --- verifier scheduling ----------------------------------------------------


class SlowJudge(LLMProvider):
    active_model = "stub-fast"

    def __init__(self, delay: float = 0.2, fail_first: bool = False):
        self.delay = delay
        self.fail_first = fail_first
        self.calls = 0

    @property
    def name(self) -> str:
        return "stub"

    async def stream(self, messages: list[dict], **kwargs) -> AsyncIterator[str]:  # pragma: no cover
        yield ""

    async def complete_json(self, messages: list[dict], schema: dict | None = None, **kwargs) -> dict:
        self.calls += 1
        await asyncio.sleep(self.delay)
        if self.fail_first and self.calls == 1:
            raise TimeoutError
        items = json.loads(messages[-1]["content"])["items"]
        return {"verdicts": [{"id": item["id"], "status": "supported", "reason": "ok"} for item in items]}


_WORDS = (
    "alpha", "bravo", "charlie", "delta", "echo", "foxtrot", "golf", "hotel",
    "india", "juliet", "kilo", "lima", "mike", "november", "oscar", "papa",
)


TERMINATION = "6. TERMINATION. Either party may terminate this Agreement on 30 days written notice."


def _many_claims(count: int) -> list:
    # Distinct wording, no digits: a number absent from the evidence would be a
    # conclusive mismatch and would (correctly) skip the model call.
    answer = "HEADLINE: t\n\n" + " ".join(
        f"Either party may terminate {_WORDS[i]} on 30 days written notice [1]."
        for i in range(count)
    )
    return verify_claims(answer, {1: TERMINATION}, {1})


@pytest.mark.asyncio
async def test_batches_are_verified_concurrently(monkeypatch):
    monkeypatch.setattr(settings, "verify_max_claims_per_call", 4)
    monkeypatch.setattr(settings, "verify_concurrency", 4)
    monkeypatch.setattr(settings, "verify_timeout_seconds", 5.0)
    checks = _many_claims(12)
    judge = SlowJudge(delay=0.15)
    started = time.monotonic()
    await apply_entailment(checks, provider=judge)
    elapsed = time.monotonic() - started
    assert judge.calls == 3
    # Sequential would be >= 0.45 s; concurrent stays close to one call.
    assert elapsed < 0.40


@pytest.mark.asyncio
async def test_a_timeout_is_retried_before_failing_the_batch(monkeypatch):
    monkeypatch.setattr(settings, "verify_max_claims_per_call", 4)
    monkeypatch.setattr(settings, "verify_timeout_seconds", 5.0)
    checks = _many_claims(2)
    judge = SlowJudge(delay=0.0, fail_first=True)
    await apply_entailment(checks, provider=judge)
    assert judge.calls == 2
    assert all(c.status == "supported" for c in checks)


# --- truthful answer status -------------------------------------------------


def _decomposition() -> QuestionDecomposition:
    return QuestionDecomposition(
        original_question="What is the notice period?",
        is_multi_part=False,
        complexity="single",
        relationship="single_intent",
        components=[QuestionComponent(id="c1", question="What is the notice period?", kind="fact")],
    )


def _bundle(chunk: Retrieved) -> RetrievalBundle:
    return RetrievalBundle(
        chunks=[chunk],
        abstained=False,
        components=[
            ComponentRetrievalResult(
                component_id="c1",
                question="What is the notice period?",
                abstained=False,
                chunk_ids=[chunk.id],
            )
        ],
    )


def test_partial_verification_is_partial_not_wholesale_failure():
    chunk = Retrieved(
        id="c1", document_id="d1", document_name="contract.pdf",
        text=TERMINATION + " The board approved the notice on 14 May 2026.",
        page_start=1, page_end=1, section_title="6",
        component_ids=["c1"],
    )
    checks = verify_claims(
        "HEADLINE: 30 days\n\nEither party may terminate on 30 days written notice [1]. "
        "The board approved the notice on 14 May 2026 [1].",
        {1: chunk.text},
        {1},
    )
    checks[1].status = "error"
    checks[1].reason = "verification timed out after 20s"
    report = evaluate_coverage(
        decomposition=_decomposition(),
        bundle=_bundle(chunk),
        chunks=[chunk],
        answer="HEADLINE: 30 days\n\nEither party may terminate on 30 days written notice [1]. "
               "The board approved the notice on 14 May 2026 [1].",
        checks=checks,
        abstained_whole=False,
    )
    assert report.components[0].status == "partial"
    assert report.answer_status == "partial"
    assert report.fully_grounded is False


# --- retrieval scope --------------------------------------------------------


def test_generic_stem_words_do_not_narrow_retrieval():
    names = ["Financial_Statements_FY2026.xlsx", "FY2026_Annual_Report.pdf"]
    question = "Which audit firm signed the FY2026 financial statements, and when were they approved?"
    assert _extract_doc_hints(question, names) == []

    docs = {"d1": names[0], "d2": names[1]}
    component = QuestionComponent(
        id="c1", question=question, kind="fact", target_documents=[names[0]],
    )
    assert _resolve_target_doc_ids(component, ["d1", "d2"], docs) == ["d1", "d2"]


def test_explicit_filename_still_narrows():
    names = ["Financial_Statements_FY2026.xlsx", "FY2026_Annual_Report.pdf"]
    docs = {"d1": names[0], "d2": names[1]}
    question = "In Financial_Statements_FY2026.xlsx, what is operating profit?"
    assert _extract_doc_hints(question, names) == [names[0]]
    component = QuestionComponent(
        id="c1", question=question, kind="fact", target_documents=[names[0]],
    )
    assert _resolve_target_doc_ids(component, ["d1", "d2"], docs) == ["d1"]


def test_exact_identifiers_are_extracted_for_retrieval():
    terms = exact_identifier_terms("What is the MAWP of the KV-440X under clause 5.1, per F-01?")
    assert "KV-440X" in terms
    assert any("clause 5.1" in t.lower() for t in terms)
    assert "F-01" in terms


# --- spreadsheet structure --------------------------------------------------


def test_xlsx_ingestion_keeps_sheets_formulas_values_and_cell_references(tmp_path):
    from openpyxl import Workbook

    wb = Workbook()
    sheet = wb.active
    sheet.title = "Income Statement"
    sheet["A1"] = "Line"
    sheet["B1"] = "FY2026"
    sheet["A2"] = "Revenue"
    sheet["B2"] = 156240
    sheet["A3"] = "Cost of sales"
    sheet["B3"] = -102880
    sheet["A4"] = "Gross profit"
    sheet["B4"] = "=B2+B3"
    wb.create_sheet("Balance Sheet")["A1"] = "Inventories"
    path = tmp_path / "financials.xlsx"
    wb.save(path)

    pages = parse_xlsx(str(path))
    text = "\n".join(page.text for page in pages)
    assert "## Sheet: Income Statement" in text
    assert "## Sheet: Balance Sheet" in text
    assert "B2 156240" in text
    assert "B4 =B2+B3" in text
    assert "A4 Gross profit" in text


# --- question / instruction separation --------------------------------------


def test_appended_protocol_note_is_separated_from_the_question():
    question = (
        "What was the FY2026 gross margin?\n\n"
        "Note: Benchmark protocol: answer independently using only the supplied documents, "
        "cite the document and page with an exact supporting quote for every claim, and show "
        "calculations where requested."
    )
    core, instructions = split_instructions(question)
    assert core == "What was the FY2026 gross margin?"
    assert instructions and "cite the document" in instructions[0]


def test_a_plain_multi_sentence_question_is_left_intact():
    question = "The board met in May. What did it approve?"
    core, instructions = split_instructions(question)
    assert core == question
    assert instructions == []


def test_rewrite_only_runs_for_real_follow_ups():
    history = [{"role": "user", "content": "What is the notice period?"}]
    assert needs_rewrite("What about termination fees?", history)
    assert needs_rewrite("And the cap?", history)
    assert not needs_rewrite(
        "What was the FY2026 gross margin and how many basis points did it move?", history
    )
    assert not needs_rewrite("What is the notice period?", [])
