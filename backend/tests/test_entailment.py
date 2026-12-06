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
