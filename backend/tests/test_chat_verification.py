"""End-to-end chat verification: marker cleanup, entailment telemetry, explicit failures."""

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
from app.models import Chunk, DocPage, Document, Message, User
from app.providers.llm.base import LLMProvider
from app.security import decode_token
from httpx import ASGITransport, AsyncClient
from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

BACKEND_DIR = Path(__file__).resolve().parents[1]
PAGE_TEXT = "ACME Supplies invoice total is $10,355.00, payable within 30 days."


def _ensure_db_ready() -> None:
    cfg = Config(str(BACKEND_DIR / "alembic.ini"))
    cfg.set_main_option("script_location", str(BACKEND_DIR / "alembic"))
    try:
        command.upgrade(cfg, "head")
    except Exception as exc:  # pragma: no cover - environment dependent
        pytest.skip(f"Postgres unavailable for API integration tests: {exc}")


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


class ScriptedChat(LLMProvider):
    """Answers with a fixed string, split across tokens like a real provider."""

    active_model = "scripted-chat"

    def __init__(self, answer: str):
        self.answer = answer

    @property
    def name(self) -> str:
        return "scripted"

    async def stream(self, messages: list[dict], **kwargs) -> AsyncIterator[str]:
        step = 6
        for i in range(0, len(self.answer), step):
            yield self.answer[i:i + step]

    async def complete_json(self, messages: list[dict], schema: dict | None = None, **kwargs) -> dict:
        return {"result": ""}


class ScriptedVerifier(LLMProvider):
    active_model = "scripted-fast"

    def __init__(self, *, fail: bool = False, status: str = "supported"):
        self.fail = fail
        self.status = status
        self.calls: list[list[dict]] = []

    @property
    def name(self) -> str:
        return "scripted-verifier"

    async def stream(self, messages: list[dict], **kwargs) -> AsyncIterator[str]:  # pragma: no cover
        yield ""

    async def complete_json(self, messages: list[dict], schema: dict | None = None, **kwargs) -> dict:
        self.calls.append(messages)
        if self.fail:
            raise RuntimeError("verifier upstream down")
        items = json.loads(messages[-1]["content"])["items"]
        return {
            "verdicts": [
                {"id": item["id"], "status": self.status, "reason": "scripted"}
                for item in items
            ]
        }


async def _seed(db_session: AsyncSession, user_id: str) -> str:
    doc_id = str(uuid.uuid4())
    db_session.add(Document(
        id=doc_id, user_id=user_id, name="invoice.txt", mime_type="text/plain",
        size_bytes=len(PAGE_TEXT), file_hash=uuid.uuid4().hex,
        storage_key=f"test/{doc_id}.txt", status="ready", page_count=1,
        chunk_count=1, is_demo=False,
    ))
    db_session.add(DocPage(
        id=str(uuid.uuid4()), document_id=doc_id, page_no=1, text=PAGE_TEXT,
        char_count=len(PAGE_TEXT), is_scanned=False,
    ))
    db_session.add(Chunk(
        id=str(uuid.uuid4()), document_id=doc_id, user_id=user_id, ordinal=0,
        text=PAGE_TEXT, token_count=12, section_title="Summary",
        page_start=1, page_end=1, char_start=0, char_end=len(PAGE_TEXT),
        bboxes=[{"page": 1, "x0": 0.1, "y0": 0.1, "x1": 0.8, "y1": 0.2}],
        embedding=[0.0] * settings.embedding_dim,
    ))
    await db_session.commit()
    return doc_id


async def _cleanup(db_session: AsyncSession, user_id: str) -> None:
    await db_session.execute(text("DELETE FROM documents WHERE user_id = :u"), {"u": user_id})
    await db_session.execute(text("DELETE FROM users WHERE id = :u"), {"u": user_id})
    await db_session.commit()


@pytest.mark.asyncio
async def test_invented_marker_is_dropped_from_stream_and_storage(
    client: AsyncClient, db_session: AsyncSession, monkeypatch
):
    monkeypatch.setattr(settings, "llm_provider", "fake")
    monkeypatch.setattr(settings, "embedding_provider", "fake")
    answer = (
        "HEADLINE: Total due\n\n"
        "The invoice total is $10,355.00 [1]. "
        "A loyalty rebate of $500.00 applies [9]."
    )
    monkeypatch.setattr("app.routers.chat.get_llm_provider", lambda: ScriptedChat(answer))
    verifier = ScriptedVerifier()
    monkeypatch.setattr(
        "app.providers.llm.get_fast_llm_provider", lambda: verifier
    )

    guest = await client.post("/api/v1/auth/guest")
    token = guest.json()["access_token"]
    user_id = decode_token(token)["sub"]
    headers = {"Authorization": f"Bearer {token}"}
    doc_id = await _seed(db_session, user_id)

    try:
        res = await client.post(
            "/api/v1/chat",
            headers=headers,
            json={"document_ids": [doc_id], "question": "What is the invoice total?"},
        )
        assert res.status_code == 200
        events = _parse_sse(res.text)
        streamed = "".join(d["text"] for name, d in events if name == "token")
        assert "[1]" in streamed
        assert "[9]" not in streamed
        assert "$10,355.00" in streamed

        usage = dict(events)["usage"]
        assert usage["invalid_markers"] == 1
        assert usage["verification"]["calls"] == 1
        assert usage["verification"]["outcomes"]["supported"] == 1
        assert len(verifier.calls) == 1

        citations_event = dict(events)["citations"]
        assert citations_event["grounding"] == {
            "supported": 1, "partial": 0, "unsupported": 1, "error": 0, "total": 2,
        }
        assert citations_event["claims"][1]["status"] == "unsupported"
        assert citations_event["claims"][1]["markers"] == []

        stored = (await db_session.execute(
            select(Message).where(
                Message.conversation_id == dict(events)["conversation"]["id"],
                Message.role == "assistant",
            )
        )).scalar_one()
        assert "[9]" not in stored.content
        assert stored.usage["invalid_markers"] == 1

        verify_rows = (await db_session.execute(
            text("SELECT count(*) FROM usage_ledger WHERE user_id = :u AND kind = 'verify'"),
            {"u": user_id},
        )).scalar_one()
        assert verify_rows == 1
    finally:
        await _cleanup(db_session, user_id)


@pytest.mark.asyncio
async def test_verifier_failure_is_reported_and_never_supported(
    client: AsyncClient, db_session: AsyncSession, monkeypatch
):
    monkeypatch.setattr(settings, "llm_provider", "fake")
    monkeypatch.setattr(settings, "embedding_provider", "fake")
    answer = "HEADLINE: Notice\n\nThe invoice is payable within 30 days [1]."
    monkeypatch.setattr("app.routers.chat.get_llm_provider", lambda: ScriptedChat(answer))
    monkeypatch.setattr(
        "app.providers.llm.get_fast_llm_provider", lambda: ScriptedVerifier(fail=True)
    )

    guest = await client.post("/api/v1/auth/guest")
    token = guest.json()["access_token"]
    user_id = decode_token(token)["sub"]
    headers = {"Authorization": f"Bearer {token}"}
    doc_id = await _seed(db_session, user_id)

    try:
        res = await client.post(
            "/api/v1/chat",
            headers=headers,
            json={"document_ids": [doc_id], "question": "When is the invoice payable?"},
        )
        events = _parse_sse(res.text)
        citations_event = dict(events)["citations"]
        assert citations_event["grounding"]["error"] == 1
        assert citations_event["grounding"]["supported"] == 0
        claim = citations_event["claims"][0]
        assert claim["status"] == "error"
        assert claim["supported"] is False
        assert "verification failed" in claim["reason"]
        usage = dict(events)["usage"]
        assert usage["verification"]["failures"] == 1
        # The answer is still delivered; it is marked unverified rather than withheld.
        assert dict(events)["done"]["ok"] is True
    finally:
        await _cleanup(db_session, user_id)


@pytest.mark.asyncio
async def test_greeting_skips_verification(
    client: AsyncClient, db_session: AsyncSession, monkeypatch
):
    monkeypatch.setattr(settings, "llm_provider", "fake")
    monkeypatch.setattr(settings, "embedding_provider", "fake")
    monkeypatch.setattr(
        "app.routers.chat.get_llm_provider",
        lambda: ScriptedChat("HEADLINE: Hello\n\nHi, how can I help?"),
    )
    verifier = ScriptedVerifier()
    monkeypatch.setattr("app.providers.llm.get_fast_llm_provider", lambda: verifier)

    guest = await client.post("/api/v1/auth/guest")
    token = guest.json()["access_token"]
    user_id = decode_token(token)["sub"]
    headers = {"Authorization": f"Bearer {token}"}
    doc_id = await _seed(db_session, user_id)

    try:
        res = await client.post(
            "/api/v1/chat",
            headers=headers,
            json={"document_ids": [doc_id], "question": "hello there"},
        )
        events = _parse_sse(res.text)
        usage = dict(events)["usage"]
        assert usage["verification"]["mode"] == "skipped"
        assert verifier.calls == []
        assert dict(events)["done"].get("general") is True
        assert (await db_session.get(User, user_id)) is not None
    finally:
        await _cleanup(db_session, user_id)


@pytest.mark.asyncio
async def test_retrieval_recalls_the_chunk_that_holds_the_clause(
    client: AsyncClient, db_session: AsyncSession, monkeypatch
):
    """The live failure case: the answering sentence sits at the end of a 2k-char chunk."""
    from app.services.retrieval import retrieve

    monkeypatch.setattr(settings, "embedding_provider", "fake")
    monkeypatch.setattr(settings, "llm_provider", "fake")
    filler = (
        "This clause relates to services, payment and confidentiality. "
        "Section 6.30: The parties agree to the terms set out herein. "
    ) * 20
    clause_chunk = filler[:2020] + " Termination notice period: 30 days written notice."
    other_chunk = "Section 9.11: The parties agree to the terms set out herein. " * 40

    guest = await client.post("/api/v1/auth/guest")
    token = guest.json()["access_token"]
    user_id = decode_token(token)["sub"]
    doc_id = str(uuid.uuid4())
    try:
        db_session.add(Document(
            id=doc_id, user_id=user_id, name="msa-like.txt", mime_type="text/plain",
            size_bytes=len(clause_chunk) + len(other_chunk), file_hash=uuid.uuid4().hex,
            storage_key=f"test/{doc_id}.txt", status="ready", page_count=1,
            chunk_count=2, is_demo=False,
        ))
        for ordinal, text_body in enumerate((clause_chunk, other_chunk)):
            db_session.add(Chunk(
                id=str(uuid.uuid4()), document_id=doc_id, user_id=user_id, ordinal=ordinal,
                text=text_body, token_count=500, section_title="6. Termination",
                page_start=1, page_end=1, char_start=ordinal * 2200,
                char_end=ordinal * 2200 + len(text_body),
                bboxes=[{"page": 1, "x0": 0.1, "y0": 0.1, "x1": 0.8, "y1": 0.2}],
                embedding=[0.0] * settings.embedding_dim,
            ))
        await db_session.commit()

        results = await retrieve(
            db_session, user_id, [doc_id], "What is the termination notice period?"
        )
        texts = [item.text for item in results]
        assert any("30 days written notice" in text for text in texts)
        assert all(item.document_id == doc_id for item in results)
        # Precision: the unrelated chunk is not pulled in just to increase recall.
        assert all("Section 9.11" not in text for text in texts)
    finally:
        await _cleanup(db_session, user_id)
