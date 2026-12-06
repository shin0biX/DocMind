"""M8 — API-mode end-to-end: upload → ingest → answer → persist → delete.

Exercises the real HTTP request path (routing, auth, rate limit, SSE framing,
persistence) with the real worker function, not a replayed service call. Uses the
deterministic `fake` providers, so this is the CI integration test, not evidence
about model quality — the live API-mode run is `scripts/m8_api_e2e.py` and its
report is `docs/m8-api-e2e-report.md`.
"""

from __future__ import annotations

import json
import uuid
from pathlib import Path

import pytest
import pytest_asyncio
from alembic import command
from alembic.config import Config
from app.config import settings
from app.db import get_db
from app.main import app
from app.models import Chunk
from app.worker import process_document
from httpx import ASGITransport, AsyncClient
from sqlalchemy import func, select, text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

BACKEND_DIR = Path(__file__).resolve().parents[1]
FACT = "The Project Atlas budget is 48500 dollars total."
QUESTION = "What is the Project Atlas budget?"


def _ensure_db_ready() -> None:
    cfg = Config(str(BACKEND_DIR / "alembic.ini"))
    cfg.set_main_option("script_location", str(BACKEND_DIR / "alembic"))
    try:
        command.upgrade(cfg, "head")
    except Exception as exc:  # pragma: no cover - environment guard
        pytest.skip(f"Postgres unavailable for M8 API E2E: {exc}")


def _clear_rate_limits() -> None:
    try:
        import redis

        client = redis.Redis.from_url(settings.redis_url)
        for key in client.scan_iter("rl:api:*"):
            client.delete(key)
        client.close()
    except Exception:
        pass


@pytest.fixture(scope="module", autouse=True)
def _migrated_db():
    _ensure_db_ready()
    _clear_rate_limits()
    yield
    _clear_rate_limits()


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


@pytest_asyncio.fixture(autouse=True)
async def _worker_sessionmaker(monkeypatch):
    engine = create_async_engine(settings.database_url, poolclass=NullPool)
    maker = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    monkeypatch.setattr("app.worker.SessionLocal", maker)
    yield maker
    await engine.dispose()


@pytest.fixture(autouse=True)
def _offline_models(monkeypatch, tmp_path):
    monkeypatch.setattr(settings, "llm_provider", "fake")
    monkeypatch.setattr(settings, "embedding_provider", "fake")
    monkeypatch.setattr(settings, "storage_local_path", str(tmp_path))


async def _no_arq(_settings):
    class _Pool:
        async def enqueue_job(self, *_args, **_kwargs):
            return None

        async def aclose(self):
            return None

    return _Pool()


def _parse_sse(raw: str) -> list[tuple[str, dict]]:
    events: list[tuple[str, dict]] = []
    for block in raw.split("\n\n"):
        event, data = None, None
        for line in block.splitlines():
            if line.startswith("event:"):
                event = line[len("event:"):].strip()
            elif line.startswith("data:"):
                data = line[len("data:"):].strip()
        if event and data:
            events.append((event, json.loads(data)))
    return events


@pytest.mark.asyncio
async def test_upload_ingest_ask_persist_delete(client: AsyncClient, db_session, monkeypatch):
    monkeypatch.setattr("app.routers.documents.create_pool", _no_arq)
    email = f"m8-e2e-{uuid.uuid4().hex[:8]}@example.com"
    assert (
        await client.post("/api/v1/auth/register", json={"email": email, "password": "pw-m8-e2e"})
    ).status_code == 200
    token = (
        await client.post("/api/v1/auth/login", json={"email": email, "password": "pw-m8-e2e"})
    ).json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    doc_id = ""

    try:
        upload = await client.post(
            "/api/v1/documents",
            headers=headers,
            files={"files": ("atlas.txt", FACT.encode(), "text/plain")},
        )
        assert upload.status_code == 200, upload.text
        doc_id = upload.json()[0]["id"]

        # 1. Not searchable before ingestion: the answer must abstain, not guess.
        early = await client.post(
            "/api/v1/chat",
            headers=headers,
            json={"document_ids": [doc_id], "question": QUESTION},
        )
        early_events = dict(_parse_sse(early.text))
        assert early_events["done"].get("abstained") is True
        assert early_events["citations"]["citations"] == []

        # 2. Ingest through the real worker function.
        await process_document(None, doc_id)
        detail = (await client.get(f"/api/v1/documents/{doc_id}", headers=headers)).json()
        assert detail["status"] == "ready"
        assert detail["chunk_count"] >= 1

        # 3. Ask over HTTP; the SSE stream must carry sources, citations, grounding.
        response = await client.post(
            "/api/v1/chat",
            headers=headers,
            json={"document_ids": [doc_id], "question": QUESTION},
        )
        assert response.status_code == 200
        assert response.headers.get("x-request-id")
        events = _parse_sse(response.text)
        names = [name for name, _ in events]
        assert names[0] == "conversation"
        for required in ("sources", "token", "citations", "usage", "done"):
            assert required in names, f"missing SSE event {required}"
        assert names.index("citations") < names.index("done")

        payload = dict(events)
        conversation_id = payload["conversation"]["id"]
        streamed = "".join(
            data["text"] for name, data in events if name == "token"
        ).strip()
        citations = payload["citations"]["citations"]
        grounding = payload["citations"]["grounding"]
        assert citations, "expected at least one validated citation"
        assert grounding["total"] >= 1
        for citation in citations:
            assert citation["document_id"] == doc_id
            assert 1 <= citation["page_start"] <= detail["page_count"]
            chunk = await db_session.get(Chunk, citation["chunk_id"])
            assert chunk is not None and chunk.document_id == doc_id
        assert payload["done"].get("ok") is True
        if any(claim["status"] != "supported" for claim in payload["citations"]["claims"]):
            assert payload["citations"]["fully_grounded"] is False

        # 4. Reload: persisted assistant text is exactly what was streamed.
        messages = (
            await client.get(
                f"/api/v1/conversations/{conversation_id}/messages", headers=headers
            )
        ).json()
        assert [m["role"] for m in messages] == ["user", "assistant"]
        assert messages[0]["content"] == QUESTION
        assert messages[1]["content"].strip() == streamed
        assert messages[1]["citations"] and messages[1]["grounding"]["total"] >= 1

        # 5. Markdown export resolves the same conversation.
        export = await client.get(
            f"/api/v1/conversations/{conversation_id}/export?format=md", headers=headers
        )
        assert export.status_code == 200 and QUESTION in export.text

        # 6. Delete cascades rows and leaves no retrievable content.
        assert (await client.delete(f"/api/v1/documents/{doc_id}", headers=headers)).status_code == 200
        assert (await client.get(f"/api/v1/documents/{doc_id}", headers=headers)).status_code == 404
        chunks = await db_session.scalar(
            select(func.count()).select_from(Chunk).where(Chunk.document_id == doc_id)
        )
        assert chunks == 0
        assert (
            await client.get(
                f"/api/v1/conversations/{conversation_id}/messages", headers=headers
            )
        ).status_code == 200
    finally:
        await db_session.execute(
            text(
                "DELETE FROM conversations WHERE user_id = "
                "(SELECT id FROM users WHERE email = :e)"
            ),
            {"e": email},
        )
        await db_session.execute(
            text("DELETE FROM documents WHERE id = :d OR user_id = (SELECT id FROM users WHERE email = :e)"),
            {"d": doc_id or "__none__", "e": email},
        )
        await db_session.execute(text("DELETE FROM users WHERE email = :e"), {"e": email})
        await db_session.commit()


@pytest.mark.asyncio
async def test_upload_survives_a_worker_failure_without_looking_indexed(
    client: AsyncClient, db_session, monkeypatch, tmp_path
):
    """A failed ingest reports `failed` and never becomes searchable."""
    monkeypatch.setattr("app.routers.documents.create_pool", _no_arq)
    email = f"m8-e2e-fail-{uuid.uuid4().hex[:8]}@example.com"
    assert (
        await client.post("/api/v1/auth/register", json={"email": email, "password": "pw-m8-fail"})
    ).status_code == 200
    token = (
        await client.post("/api/v1/auth/login", json={"email": email, "password": "pw-m8-fail"})
    ).json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    doc_id = ""
    try:
        upload = await client.post(
            "/api/v1/documents",
            headers=headers,
            files={"files": ("atlas.txt", FACT.encode(), "text/plain")},
        )
        doc_id = upload.json()[0]["id"]

        async def _boom(*_args, **_kwargs):
            raise RuntimeError("parser exploded")

        monkeypatch.setattr("app.worker.ingest.parse_bounded", _boom)
        await process_document(None, doc_id)

        detail = (await client.get(f"/api/v1/documents/{doc_id}", headers=headers)).json()
        assert detail["status"] == "failed"
        assert "parser exploded" in (detail["error"] or "")
        assert (detail["chunk_count"] or 0) == 0

        chat = await client.post(
            "/api/v1/chat",
            headers=headers,
            json={"document_ids": [doc_id], "question": QUESTION},
        )
        events = dict(_parse_sse(chat.text))
        assert events["done"].get("abstained") is True
    finally:
        await db_session.execute(text("DELETE FROM documents WHERE id = :d"), {"d": doc_id or "__none__"})
        await db_session.execute(text("DELETE FROM users WHERE email = :e"), {"e": email})
        await db_session.commit()
