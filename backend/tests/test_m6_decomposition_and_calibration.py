"""M6 regression tests: multi-part decomposition, calibrated abstention,
contradiction awareness, component evidence statuses, and end-to-end chat SSE.
"""

from __future__ import annotations

import json
import uuid
from collections.abc import AsyncIterator
from pathlib import Path

import pytest
import pytest_asyncio
from alembic import command
from alembic.config import Config
from app.config import settings
from app.db import get_db
from app.main import app
from app.models import Chunk, DocPage, Document, Message
from app.providers.llm.base import LLMProvider
from app.providers.llm.fake import FakeLLMProvider
from app.security import decode_token
from app.services.citations import split_sentences
from app.services.coverage import evaluate_coverage
from app.services.decomposition import decompose_question, needs_decomposition_check
from app.services.rerank import lexical_rerank_with_scores
from app.services.retrieval import (
    ComponentRetrievalResult,
    RetrievalBundle,
    Retrieved,
    detect_source_contradictions,
    evaluate_abstention,
    retrieve_bundle,
    should_abstain,
)
from app.services.verify import verify_claims
from httpx import ASGITransport, AsyncClient
from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

BACKEND_DIR = Path(__file__).resolve().parents[1]


def _ensure_db_ready() -> None:
    cfg = Config(str(BACKEND_DIR / "alembic.ini"))
    cfg.set_main_option("script_location", str(BACKEND_DIR / "alembic"))
    try:
        command.upgrade(cfg, "head")
    except Exception as exc:  # pragma: no cover - environment dependent
        pytest.skip(f"Postgres unavailable for M6 integration tests: {exc}")


@pytest.fixture(scope="module", autouse=True)
def _migrated_db():
    _ensure_db_ready()
    yield


@pytest_asyncio.fixture
async def db_session():
    engine = create_async_engine(settings.database_url, poolclass=NullPool)
    maker = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async def _override_db():
        async with maker() as session:
            yield session

    app.dependency_overrides[get_db] = _override_db
    try:
        async with maker() as session:
            yield session
    finally:
        app.dependency_overrides.pop(get_db, None)
        await engine.dispose()


@pytest_asyncio.fixture
async def client(db_session):
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
        yield c


def _parse_sse(raw: str) -> list[tuple[str, dict]]:
    events: list[tuple[str, dict]] = []
    name = "message"
    for line in raw.splitlines():
        if line.startswith("event:"):
            name = line.split(":", 1)[1].strip()
        elif line.startswith("data:"):
            events.append((name, json.loads(line.split(":", 1)[1].strip())))
    return events


class _StubDecomposeProvider(LLMProvider):
    active_model = "stub-fast"

    def __init__(self, payload: dict | Exception):
        self.payload = payload
        self.calls = 0

    @property
    def name(self) -> str:
        return "stub-decompose"

    async def stream(self, messages: list[dict], **kwargs) -> AsyncIterator[str]:  # pragma: no cover
        yield ""

    async def complete_json(self, messages: list[dict], schema: dict | None = None, **kwargs) -> dict:
        self.calls += 1
        if isinstance(self.payload, Exception):
            raise self.payload
        return self.payload


class _ScriptedChat(LLMProvider):
    active_model = "scripted-chat"

    def __init__(self, answer: str):
        self.answer = answer

    @property
    def name(self) -> str:
        return "scripted"

    async def stream(self, messages: list[dict], **kwargs) -> AsyncIterator[str]:
        for idx in range(0, len(self.answer), 10):
            yield self.answer[idx : idx + 10]

    async def complete_json(self, messages: list[dict], schema: dict | None = None, **kwargs) -> dict:
        return {"result": ""}


class _ScriptedVerifier(LLMProvider):
    active_model = "scripted-fast"

    def __init__(self, verdicts_by_substr: dict[str, tuple[str, str]] | None = None, *, fail: bool = False):
        self.verdicts_by_substr = verdicts_by_substr or {}
        self.fail = fail

    @property
    def name(self) -> str:
        return "scripted-verifier"

    async def stream(self, messages: list[dict], **kwargs) -> AsyncIterator[str]:  # pragma: no cover
        yield ""

    async def complete_json(self, messages: list[dict], schema: dict | None = None, **kwargs) -> dict:
        if self.fail:
            raise RuntimeError("verifier upstream unavailable")
        items = json.loads(messages[-1]["content"])["items"]
        out = []
        for item in items:
            status, reason = "supported", "verified"
            for substr, pair in self.verdicts_by_substr.items():
                if substr.lower() in item["claim"].lower():
                    status, reason = pair
                    break
            out.append({"id": item["id"], "status": status, "reason": reason})
        return {"verdicts": out}


# ---------------------------------------------------------------------------
# 1. Multi-part question decomposition
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_single_part_and_framing_sentences_are_not_over_split():
    stub = _StubDecomposeProvider({"is_multi_part": True, "components": []})
    for q in (
        "What is the termination notice period?",
        "We are reviewing the vendor agreement ahead of renewal. What state laws govern disputes?",
        "What are the terms and conditions regarding indirect or consequential damages?",
        "What is the agreement between Northwind Labs Inc. and Helios Financial Corp.?",
    ):
        assert needs_decomposition_check(q) is False
        res = await decompose_question(q, provider=stub)
        assert res.is_multi_part is False
        assert len(res.components) == 1
        assert res.components[0].id == "c1"
        assert res.components[0].evidence_required
    assert stub.calls == 0


@pytest.mark.asyncio
async def test_compound_conditional_comparison_and_multidoc_decomposition():
    fake = FakeLLMProvider()

    # Two-part compound
    d1 = await decompose_question(
        "What is the termination notice period, and what is the aggregate liability cap?",
        provider=fake,
    )
    assert d1.is_multi_part is True
    assert len(d1.components) == 2
    assert "termination" in d1.components[0].question.lower()
    assert "liability cap" in d1.components[1].question.lower()

    # Conditional "if so" dependency preservation
    d2 = await decompose_question(
        "May either party terminate early, and if so what notice period applies?",
        provider=fake,
    )
    assert d2.is_multi_part is True
    assert d2.complexity == "conditional"
    assert d2.components[1].depends_on == ["c1"]
    assert d2.components[1].constraints

    # Multi-document comparison preserves target_documents and dimension
    d3 = await decompose_question(
        "Compare the liability cap between atlas_contract_v1.pdf and atlas_amendment_v2.pdf.",
        document_names=["atlas_contract_v1.pdf", "atlas_amendment_v2.pdf"],
        provider=fake,
    )
    assert d3.is_multi_part is True
    assert d3.complexity == "comparison"
    assert len(d3.components) == 2
    assert d3.components[0].target_documents == ["atlas_contract_v1.pdf"]
    assert d3.components[1].target_documents == ["atlas_amendment_v2.pdf"]


@pytest.mark.asyncio
async def test_decomposition_timeout_or_error_fails_explicitly(monkeypatch):
    monkeypatch.setattr(settings, "decompose_mode", "model")
    failing = _StubDecomposeProvider(TimeoutError())
    res = await decompose_question(
        "What is the notice period and what is the liability cap?",
        provider=failing,
    )
    assert failing.calls == 1
    assert res.status == "failed"
    assert res.mode == "fallback"
    assert res.error is not None and "timed out" in res.error
    # Best-effort fallback components remain structured cleanly.
    assert len(res.components) == 2


# ---------------------------------------------------------------------------
# 2. Reranker scoring, abstention calibration & contradiction detection
# ---------------------------------------------------------------------------

def test_rerank_scores_and_calibrated_abstention(monkeypatch):
    monkeypatch.setattr(settings, "rerank_min_score", 0.25)
    monkeypatch.setattr(settings, "rerank_lexical_min_score", 0.20)
    monkeypatch.setattr(settings, "local_min_similarity", 0.12)

    # Low CrossEncoder score without strict match abstains cleanly
    abstain_ce, reason_ce = evaluate_abstention(
        strict_lexical_hits=0,
        lexical_strong=True,
        best_similarity=0.35,
        embedding_provider="openai",
        best_rerank_score=-2.1,
        rerank_backend="cross_encoder",
    )
    assert abstain_ce is True
    assert "cross-encoder" in reason_ce

    # High CrossEncoder score retains evidence
    keep_ce, _ = evaluate_abstention(
        strict_lexical_hits=2,
        lexical_strong=True,
        best_similarity=0.45,
        embedding_provider="openai",
        best_rerank_score=3.8,
        rerank_backend="cross_encoder",
    )
    assert keep_ce is False

    # Scattered boilerplate without strict match and low lexical rerank abstains
    abstain_lex, _ = evaluate_abstention(
        strict_lexical_hits=0,
        lexical_strong=True,
        best_similarity=0.11,
        embedding_provider="local",
        best_rerank_score=0.14,
        rerank_backend="lexical",
        content_coverage=0.4,
    )
    assert abstain_lex is True

    # Verify lexical_rerank_with_scores filters stopwords and stems plurals ("widgets" -> "widget")
    scored = lexical_rerank_with_scores(
        "How many widgets were ordered?",
        [("c_hit", "Line items: 10 x Widget A @ $950.00"), ("c_miss", "Governing law is Delaware.")],
        2,
    )
    assert scored[0][0] == "c_hit"
    assert scored[0][1] > scored[1][1]
    assert should_abstain(["c1"], 0.0, "openai") is False


def test_detect_source_contradictions_across_chunks():
    c1 = Retrieved(
        id="c1",
        document_id="d1",
        document_name="atlas_contract_v1.pdf",
        text="Section 5 aggregate cumulative liability cap is USD 2,500,000 per contract year.",
        page_start=3,
        page_end=3,
        section_title="5. Liability",
    )
    c2 = Retrieved(
        id="c2",
        document_id="d2",
        document_name="atlas_amendment_v2.pdf",
        text="Section 5 aggregate cumulative liability cap is revised to USD 4,000,000 per contract year.",
        page_start=1,
        page_end=1,
        section_title="2. Liability",
    )
    conflicts = detect_source_contradictions([c1, c2], "What is the aggregate liability cap?")
    assert len(conflicts) == 1
    assert "2500000" in conflicts[0]["reason"] and "4000000" in conflicts[0]["reason"]


# ---------------------------------------------------------------------------
# 3. Component-level evidence evaluation & partial vs fully grounded
# ---------------------------------------------------------------------------

def test_partial_answer_with_unanswerable_part_is_never_fully_grounded():
    chunk = Retrieved(
        id="ch1",
        document_id="d1",
        document_name="msa.pdf",
        text="Termination notice period: 30 days written notice.",
        page_start=6,
        page_end=6,
        section_title="Termination",
        component_ids=["c1"],
    )
    import asyncio

    decomp = asyncio.run(
        decompose_question(
            "What is the termination notice period, and what is the liability cap?",
            provider=FakeLLMProvider(),
        )
    )
    bundle = RetrievalBundle(
        chunks=[chunk],
        abstained=False,
        components=[
            ComponentRetrievalResult(component_id="c1", question=decomp.components[0].question, abstained=False, chunk_ids=["ch1"]),
            ComponentRetrievalResult(component_id="c2", question=decomp.components[1].question, abstained=True, abstain_reason="no match"),
        ],
    )
    answer = (
        "HEADLINE: 30 days\n\n"
        "The termination notice period is 30 days written notice [1]. "
        "The liability cap is not stated in the provided sources."
    )
    checks = verify_claims(answer, {1: chunk.text}, {1})
    report = evaluate_coverage(
        decomposition=decomp,
        bundle=bundle,
        chunks=[chunk],
        answer=answer,
        checks=checks,
        abstained_whole=False,
    )
    assert report.answer_status == "partial"
    assert report.fully_grounded is False
    assert [c.status for c in report.components] == ["supported", "not_answerable"]
    # Honest abstention for c2 must not be counted as a hallucinated unsupported claim.
    assert report.grounding == {"supported": 1, "partial": 0, "unsupported": 0, "error": 0, "total": 1}


# ---------------------------------------------------------------------------
# 4. End-to-end Postgres retrieval + /api/v1/chat SSE component payload
# ---------------------------------------------------------------------------

async def _seed_two_docs(db_session: AsyncSession, user_id: str) -> tuple[str, str]:
    d1, d2 = str(uuid.uuid4()), str(uuid.uuid4())
    txt1 = "Initial term is 24 months. Termination notice period is 30 days written notice."
    txt2 = "Aggregate liability cap in v2 is USD 4,000,000 per contract year."
    for did, name, txt in ((d1, "contract_a.txt", txt1), (d2, "contract_b.txt", txt2)):
        db_session.add(Document(
            id=did, user_id=user_id, name=name, mime_type="text/plain",
            size_bytes=len(txt), file_hash=uuid.uuid4().hex, storage_key=f"test/{did}.txt",
            status="ready", page_count=1, chunk_count=1, is_demo=False,
        ))
        db_session.add(DocPage(
            id=str(uuid.uuid4()), document_id=did, page_no=1, text=txt,
            char_count=len(txt), is_scanned=False,
        ))
        db_session.add(Chunk(
            id=str(uuid.uuid4()), document_id=did, user_id=user_id, ordinal=0,
            text=txt, token_count=18, section_title="Terms", page_start=1, page_end=1,
            char_start=0, char_end=len(txt),
            bboxes=[{"page": 1, "x0": 0.1, "y0": 0.1, "x1": 0.8, "y1": 0.2}],
            embedding=[0.0] * settings.embedding_dim,
        ))
    await db_session.commit()
    return d1, d2


async def _cleanup_user(db_session: AsyncSession, user_id: str) -> None:
    await db_session.execute(text("DELETE FROM documents WHERE user_id = :u"), {"u": user_id})
    await db_session.execute(text("DELETE FROM users WHERE id = :u"), {"u": user_id})
    await db_session.commit()


@pytest.mark.asyncio
async def test_multipart_chat_sse_exposes_partial_component_coverage_and_persists(
    client: AsyncClient, db_session: AsyncSession, monkeypatch
):
    monkeypatch.setattr(settings, "llm_provider", "fake")
    monkeypatch.setattr(settings, "embedding_provider", "fake")
    answer = (
        "HEADLINE: 30 days notice\n\n"
        "The termination notice period is 30 days written notice [1]. "
        "The governing law authority is not stated in the sources."
    )
    monkeypatch.setattr("app.routers.chat.get_llm_provider", lambda: _ScriptedChat(answer))
    monkeypatch.setattr("app.providers.llm.get_fast_llm_provider", lambda: _ScriptedVerifier())

    guest = await client.post("/api/v1/auth/guest")
    token = guest.json()["access_token"]
    user_id = decode_token(token)["sub"]
    headers = {"Authorization": f"Bearer {token}"}
    d1, _ = await _seed_two_docs(db_session, user_id)

    try:
        res = await client.post(
            "/api/v1/chat",
            headers=headers,
            json={
                "document_ids": [d1],
                "question": "What is the termination notice period, and what is the governing law authority?",
            },
        )
        assert res.status_code == 200
        events = _parse_sse(res.text)
        cit_evt = dict(events)["citations"]
        assert cit_evt["grounding"] == {
            "supported": 1, "partial": 0, "unsupported": 0, "error": 0, "total": 1,
        }
        assert cit_evt["answer_status"] == "partial"
        assert cit_evt["fully_grounded"] is False
        assert [c["status"] for c in cit_evt["components"]] == ["supported", "not_answerable"]

        conv_id = dict(events)["conversation"]["id"]
        msgs_res = await client.get(f"/api/v1/conversations/{conv_id}/messages", headers=headers)
        assert msgs_res.status_code == 200
        assistant = next(m for m in msgs_res.json() if m["role"] == "assistant")
        assert assistant["grounding"]["answer_status"] == "partial"
        assert assistant["grounding"]["fully_grounded"] is False
        assert len(assistant["grounding"]["components"]) == 2
    finally:
        await _cleanup_user(db_session, user_id)


@pytest.mark.asyncio
async def test_retrieval_failure_reports_failed_status_instead_of_abstain(
    client: AsyncClient, db_session: AsyncSession, monkeypatch
):
    monkeypatch.setattr(settings, "llm_provider", "fake")
    monkeypatch.setattr(settings, "embedding_provider", "local")

    class _BrokenEmbedder:
        async def embed(self, texts: list[str]) -> list[list[float]]:
            raise RuntimeError("embedding service offline")

    monkeypatch.setattr("app.services.retrieval.get_embedding_provider", lambda: _BrokenEmbedder())
    guest = await client.post("/api/v1/auth/guest")
    token = guest.json()["access_token"]
    user_id = decode_token(token)["sub"]
    headers = {"Authorization": f"Bearer {token}"}
    d1, _ = await _seed_two_docs(db_session, user_id)

    try:
        res = await client.post(
            "/api/v1/chat",
            headers=headers,
            json={"document_ids": [d1], "question": "What is the termination notice period?"},
        )
        assert res.status_code == 200
        events = _parse_sse(res.text)
        cit_evt = dict(events)["citations"]
        assert cit_evt["answer_status"] == "failed"
        assert cit_evt["fully_grounded"] is False
        assert cit_evt["components"][0]["status"] == "failed"
        assert dict(events)["done"].get("error") == "retrieval_failed"
        # Must never store fake "NOT FOUND IN THIS DOCUMENT" on failure
        saved = (
            await db_session.execute(
                select(Message).where(
                    Message.conversation_id == dict(events)["conversation"]["id"],
                    Message.role == "assistant",
                )
            )
        ).scalar_one()
        assert "RETRIEVAL FAILED" in saved.content
    finally:
        await _cleanup_user(db_session, user_id)


@pytest.mark.asyncio
async def test_multipart_retrieve_bundle_deduplicates_shared_pool_across_two_docs(
    client: AsyncClient, db_session: AsyncSession, monkeypatch
):
    monkeypatch.setattr(settings, "llm_provider", "fake")
    monkeypatch.setattr(settings, "embedding_provider", "fake")
    guest = await client.post("/api/v1/auth/guest")
    token = guest.json()["access_token"]
    user_id = decode_token(token)["sub"]
    d1, d2 = await _seed_two_docs(db_session, user_id)
    try:
        decomp = await decompose_question(
            "What is the termination notice period, and what is the aggregate liability cap?",
            document_names=["contract_a.txt", "contract_b.txt"],
            provider=FakeLLMProvider(),
        )
        bundle = await retrieve_bundle(
            db_session,
            user_id,
            [d1, d2],
            decomp.original_question,
            decomposition=decomp,
            doc_names={d1: "contract_a.txt", d2: "contract_b.txt"},
        )
        assert bundle.abstained is False
        ids = [c.id for c in bundle.chunks]
        assert len(ids) == len(set(ids))
        assert {c.document_name for c in bundle.chunks} == {"contract_a.txt", "contract_b.txt"}
        assert all(not comp.abstained for comp in bundle.components)
    finally:
        await _cleanup_user(db_session, user_id)


def test_claim_verifier_ignores_component_tags_list_numbers_and_headers():
    answer = (
        "HEADLINE: Breach Notice and Late Fee\n\n"
        "**[c1] What is the notification deadline?**\n"
        "- [c1] If unencrypted PII is exposed: Northwind must notify affected customers within 24 hours [1].\n"
        "2) Northwind applies a 1.5% monthly interest rate on overdue balances [2].\n"
        "- In Atlas v1 under atlas_contract_v1.pdf vs. prior drafts, non-renewal notice is 45 days [1].\n"
        "**Comparison:**\n"
    )
    chunks = {
        1: "Section 2 renewal: Under prior drafts, written non-renewal notice is 45 days. If unencrypted PII is exposed, Northwind notifies affected customers within 24 hours.",
        2: "Amendment terms apply a 1.5% monthly interest rate on overdue balances.",
    }
    sentences = split_sentences(answer)
    # Structural headers (**[c1]...**, **Comparison:**) must not emit uncited claims,
    # and abbreviations ("vs.") must not tear a single sentence in half.
    assert len(sentences) == 3
    checks = verify_claims(answer, chunks, {1, 2})
    assert [c.status for c in checks] == ["supported", "supported", "supported"]
    assert all(not c.missing_atoms for c in checks)


def test_contradiction_detector_separates_distinct_notice_clauses_within_one_contract():
    non_renewal = Retrieved(
        id="c1", document_id="doc1", document_name="contract.pdf",
        text="Renewal requires written non-renewal notice at least 45 days prior to expiration.",
        page_start=1, page_end=1, section_title=None, bboxes=[],
    )
    audit = Retrieved(
        id="c2", document_id="doc1", document_name="contract.pdf",
        text="Customer may perform one security audit per year upon 30 days prior written notice.",
        page_start=5, page_end=5, section_title=None, bboxes=[],
    )
    outage_p1 = Retrieved(
        id="c3", document_id="doc2", document_name="postmortem.pdf",
        text="Executive Summary: The API gateway suffered an outage lasting 47 minutes.",
        page_start=1, page_end=1, section_title=None, bboxes=[],
    )
    outage_p2 = Retrieved(
        id="c4", document_id="doc2", document_name="postmortem.pdf",
        text="Draft Note: Telemetry initially flagged the outage duration as 52 minutes.",
        page_start=2, page_end=2, section_title=None, bboxes=[],
    )
    assert detect_source_contradictions([non_renewal, audit], "What is the non-renewal notice deadline?") == []
    conflicts = detect_source_contradictions([outage_p1, outage_p2], "How long did the outage last?")
    assert len(conflicts) == 1
    assert "minutes" in conflicts[0]["reason"]

