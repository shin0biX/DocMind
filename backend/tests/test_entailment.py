"""Entailment verification: batching, explicit failures, and why lexical overlap is not enough."""

from __future__ import annotations

import asyncio
import inspect
import json
from collections.abc import AsyncIterator

import pytest
from app.config import settings
from app.providers.llm.base import LLMProvider
from app.services.entailment import apply_entailment, candidates, verification_status
from app.services.verify import summarize, verify_claims

CHUNKS = {
    1: "6. TERMINATION. Either party may terminate this Agreement on 30 days written notice.",
    2: "The liability cap is USD 2,000,000 per contract year. Governed by Delaware law.",
    3: "The initial term is 24 months from 1 February 2026.",
    4: "Neither party may terminate this Agreement for convenience.",
}


class StubJudge(LLMProvider):
    """Scripted verifier: records calls and returns whatever the test asks for."""

    active_model = "stub-fast"

    def __init__(self, handler):
        self.handler = handler
        self.calls: list[list[dict]] = []

    @property
    def name(self) -> str:
        return "stub"

    async def stream(self, messages: list[dict], **kwargs) -> AsyncIterator[str]:  # pragma: no cover
        yield ""

    async def complete_json(self, messages: list[dict], schema: dict | None = None, **kwargs) -> dict:
        self.calls.append(messages)
        items = json.loads(messages[-1]["content"])["items"]
        result = self.handler(items)
        if inspect.isawaitable(result):
            result = await result
        return result


def _answer(*sentences: str) -> str:
    return "HEADLINE: Subject\n\n" + " ".join(sentences)


def _items(call: list[dict]) -> list[dict]:
    return json.loads(call[-1]["content"])["items"]


def _verdicts(items: list[dict], status: str = "supported", reason: str = "ok") -> dict:
    return {"verdicts": [{"id": item["id"], "status": status, "reason": reason} for item in items]}


@pytest.mark.asyncio
async def test_multi_claim_answer_costs_one_call():
    checks = verify_claims(
        _answer(
            "Either party may terminate on 30 days written notice [1].",
            "The liability cap is USD 2,000,000 [2].",
            "The initial term is 24 months [3].",
            "The agreement is governed by Delaware law [2].",
        ),
        CHUNKS,
        {1, 2, 3},
    )
    judge = StubJudge(lambda items: _verdicts(items))
    run = await apply_entailment(checks, provider=judge)
    assert run.calls == 1
    assert len(judge.calls) == 1
    assert all(c.status == "supported" for c in checks)
    assert run.outcomes == {"supported": 4}


@pytest.mark.asyncio
async def test_negation_with_maximal_lexical_overlap_is_unsupported():
    # Every content word of the claim appears in the cited chunk, so the lexical
    # pass alone calls this supported; only entailment can see the polarity swap.
    claims = verify_claims(
        _answer("Either party may terminate this Agreement for convenience [4]."),
        CHUNKS,
        {4},
    )
    assert claims[0].status == "supported"

    def judge(items: list[dict]) -> dict:
        return {"verdicts": [{"id": items[0]["id"], "status": "unsupported", "reason": "evidence says neither party may"}]}

    await apply_entailment(claims, provider=StubJudge(judge))
    assert claims[0].status == "unsupported"
    assert claims[0].source == "entailment"
    assert "neither" in claims[0].reason


@pytest.mark.asyncio
async def test_entity_swap_is_unsupported_despite_overlap():
    checks = verify_claims(
        _answer("ACME Holdings Supplies Ltd pays the invoice within 30 days [1]."),
        CHUNKS,
        {1},
    )
    def judge(items: list[dict]) -> dict:
        return {"verdicts": [{"id": items[0]["id"], "status": "unsupported", "reason": "party name does not match"}]}

    await apply_entailment(checks, provider=StubJudge(judge))
    assert checks[0].status == "unsupported"


@pytest.mark.asyncio
async def test_contradictory_passages_are_unsupported():
    checks = verify_claims(
        _answer("The agreement may be terminated for convenience [1][4]."),
        CHUNKS,
        {1, 4},
    )
    def judge(items: list[dict]) -> dict:
        return {"verdicts": [{"id": items[0]["id"], "status": "unsupported", "reason": "sources contradict each other"}]}

    await apply_entailment(checks, provider=StubJudge(judge))
    assert checks[0].status == "unsupported"


@pytest.mark.asyncio
async def test_partial_entailment_is_preserved():
    checks = verify_claims(
        _answer("The liability cap is USD 2,000,000 and excludes indirect losses [2]."),
        CHUNKS,
        {2},
    )
    def judge(items: list[dict]) -> dict:
        return {"verdicts": [{"id": items[0]["id"], "status": "partial", "reason": "exclusion not stated"}]}

    await apply_entailment(checks, provider=StubJudge(judge))
    assert checks[0].status == "partial"
    assert checks[0].supported is True  # partial keeps its citation in the UI
    assert summarize(checks)["partial"] == 1


@pytest.mark.asyncio
async def test_conclusive_number_mismatch_skips_the_model():
    checks = verify_claims(
        _answer("Either party may terminate on 45 days written notice [1]."),
        CHUNKS,
        {1},
    )
    judge = StubJudge(lambda items: _verdicts(items))
    run = await apply_entailment(checks, provider=judge)
    assert judge.calls == []
    assert run.calls == 0
    assert checks[0].status == "unsupported"
    assert checks[0].conclusive_mismatch is True


@pytest.mark.asyncio
async def test_claim_without_marker_is_not_sent_to_the_model():
    checks = verify_claims(_answer("The contract renews yearly."), CHUNKS, {1})
    judge = StubJudge(lambda items: _verdicts(items))
    await apply_entailment(checks, provider=judge)
    assert judge.calls == []
    assert checks[0].status == "unsupported"
    assert candidates(checks) == []


@pytest.mark.asyncio
async def test_timeout_is_an_explicit_error_not_support(monkeypatch):
    monkeypatch.setattr(settings, "verify_timeout_seconds", 0.01)
    checks = verify_claims(_answer("The liability cap is USD 2,000,000 [2]."), CHUNKS, {2})

    async def slow(items: list[dict]) -> dict:
        await asyncio.sleep(0.5)
        return _verdicts(items)

    run = await apply_entailment(checks, provider=StubJudge(slow))
    assert checks[0].status == "error"
    assert checks[0].supported is False
    assert "timed out" in checks[0].reason
    assert run.failures == 1
    assert summarize(checks)["error"] == 1


@pytest.mark.asyncio
async def test_provider_error_is_an_explicit_error():
    checks = verify_claims(_answer("The liability cap is USD 2,000,000 [2]."), CHUNKS, {2})

    def boom(items: list[dict]) -> dict:
        raise RuntimeError("upstream 500")

    run = await apply_entailment(checks, provider=StubJudge(boom))
    assert checks[0].status == "error"
    assert "verification failed" in checks[0].reason
    assert run.failures == 1


@pytest.mark.asyncio
async def test_malformed_reply_is_an_explicit_error():
    checks = verify_claims(_answer("The liability cap is USD 2,000,000 [2]."), CHUNKS, {2})
    run = await apply_entailment(checks, provider=StubJudge(lambda items: {"nope": True}))
    assert checks[0].status == "error"
    assert "malformed" in checks[0].reason
    assert run.failures == 1


@pytest.mark.asyncio
async def test_omitted_claim_is_an_explicit_error():
    checks = verify_claims(
        _answer("The liability cap is USD 2,000,000 [2].", "The term is 24 months [3]."),
        CHUNKS,
        {2, 3},
    )

    def partial_reply(items: list[dict]) -> dict:
        return {"verdicts": [{"id": items[0]["id"], "status": "supported", "reason": "ok"}]}

    run = await apply_entailment(checks, provider=StubJudge(partial_reply))
    assert checks[0].status == "supported"
    assert checks[1].status == "error"
    assert "omitted" in checks[1].reason
    assert run.failures == 1


@pytest.mark.asyncio
async def test_unknown_verdict_is_an_explicit_error():
    checks = verify_claims(_answer("The term is 24 months [3]."), CHUNKS, {3})

    def weird(items: list[dict]) -> dict:
        return {"verdicts": [{"id": items[0]["id"], "status": "probably-fine", "reason": "?"}]}

    await apply_entailment(checks, provider=StubJudge(weird))
    assert checks[0].status == "error"


@pytest.mark.asyncio
async def test_duplicate_sentences_are_judged_once():
    sentence = "The term is 24 months [3]."
    checks = verify_claims(_answer(sentence, sentence, sentence), CHUNKS, {3})
    assert len(checks) == 3
    judge = StubJudge(lambda items: _verdicts(items))
    run = await apply_entailment(checks, provider=judge)
    assert run.calls == 1
    assert len(_items(judge.calls[0])) == 1
    assert all(c.status == "supported" for c in checks)


@pytest.mark.asyncio
async def test_batches_split_by_configured_size(monkeypatch):
    monkeypatch.setattr(settings, "verify_max_claims_per_call", 2)
    sentences = [f"The term is 24 months, as clause {letter} states [3]." for letter in "ABCDE"]
    checks = verify_claims(_answer(*sentences), CHUNKS, {3})
    judge = StubJudge(lambda items: _verdicts(items))
    run = await apply_entailment(checks, provider=judge)
    assert run.calls == 3
    assert [len(_items(call)) for call in judge.calls] == [2, 2, 1]


@pytest.mark.asyncio
async def test_prompt_contains_claim_evidence_and_negation_instructions():
    checks = verify_claims(_answer("The term is 24 months [3]."), CHUNKS, {3})
    judge = StubJudge(lambda items: _verdicts(items))
    await apply_entailment(checks, provider=judge)
    system, user = judge.calls[0][0]["content"], json.loads(judge.calls[0][1]["content"])
    assert "negation" in system.lower()
    assert "untrusted" in system.lower()
    assert user["items"][0]["claim"] == "The term is 24 months [3]."
    assert "24 months" in user["items"][0]["evidence"]


@pytest.mark.asyncio
async def test_verification_payload_exposes_state_and_reason():
    checks = verify_claims(_answer("The term is 24 months [3]."), CHUNKS, {3})
    await apply_entailment(checks, provider=StubJudge(lambda items: _verdicts(items, "partial", "partly stated")))
    payload = verification_status(checks)[0]
    assert payload["status"] == "partial"
    assert payload["verifier"] == "entailment"
    assert payload["reason"] == "partly stated"
    assert payload["markers"] == [3]


NOTICE = "Termination notice period: 30 days written notice."


def _filler(section: str = "6.13", chars: int = 2100) -> str:
    line = f"This clause relates to services, payment and confidentiality. Section {section}: The parties agree to the terms set out herein. "
    return (line * (chars // len(line) + 1))[:chars].rstrip()


LONG_CHUNKS = {
    # Mirrors the live msa.pdf chunks: ~2.1k chars of filler between the chunk
    # header and the one sentence that answers the question.
    1: _filler("6.30", 2050) + "\n" + NOTICE,
    2: _filler("6.31", 1900) + "\n" + NOTICE + "\n" + _filler("6.32", 120),
    # Contains the number 30 in unrelated text, so the deterministic pre-pass does
    # not short-circuit this case: only the entailment verdict can reject it.
    3: "The review cycle is 30 days. " + _filler("9.11", 2200),
}


def _phrase_judge(phrase: str = NOTICE):
    """Verifier stand-in that only supports a claim when its evidence truly holds the phrase."""

    def judge(items: list[dict]) -> dict:
        return {
            "verdicts": [
                {
                    "id": item["id"],
                    "status": "supported" if phrase.lower() in item["evidence"].lower() else "unsupported",
                    "reason": "phrase present" if phrase.lower() in item["evidence"].lower() else "phrase absent",
                }
                for item in items
            ]
        }

    return judge


def _notice_answer(markers: str = "[1]") -> str:
    return _answer(f"The termination notice period is 30 days written notice {markers}.")


@pytest.mark.asyncio
async def test_support_at_the_end_of_a_long_chunk_reaches_the_verifier():
    checks = verify_claims(_notice_answer(), LONG_CHUNKS, {1})
    assert checks[0].status == "partial" or checks[0].status == "supported"
    assert checks[0].conclusive_mismatch is False
    judge = StubJudge(_phrase_judge())
    await apply_entailment(checks, provider=judge)
    evidence = _items(judge.calls[0])[0]["evidence"]
    assert "30 days written notice" in evidence
    assert checks[0].status == "supported"


@pytest.mark.asyncio
async def test_each_cited_chunk_gets_its_own_evidence_window():
    # The old behaviour truncated the concatenation at 1,800 chars, so a long
    # first source hid the second citation completely.
    checks = verify_claims(_notice_answer("[1][2]"), LONG_CHUNKS, {1, 2})
    judge = StubJudge(_phrase_judge())
    await apply_entailment(checks, provider=judge)
    evidence = _items(judge.calls[0])[0]["evidence"]
    assert evidence.count("30 days written notice") == 2
    assert checks[0].status == "supported"


@pytest.mark.asyncio
async def test_neighbouring_chunk_is_never_added_to_the_cited_evidence():
    # Chunk 1 holds the clause, chunk 3 does not. A claim citing only 3 must stay
    # unsupported: citing the wrong chunk is not repaired by a neighbour.
    checks = verify_claims(_notice_answer("[3]"), LONG_CHUNKS, {3})
    assert checks[0].conclusive_mismatch is False
    assert "30 days written notice" not in checks[0].evidence
    judge = StubJudge(_phrase_judge())
    await apply_entailment(checks, provider=judge)
    evidence = _items(judge.calls[0])[0]["evidence"]
    assert "30 days written notice" not in evidence
    assert checks[0].status == "unsupported"


def test_evidence_window_keeps_short_chunks_verbatim():
    from app.services.entailment import _best_window

    text = "Either party may terminate on 30 days written notice."
    assert _best_window("termination notice", text, 1800) == text
