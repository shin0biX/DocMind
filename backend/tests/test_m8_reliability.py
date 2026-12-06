"""M8 — ingestion idempotency, processing leases and cancellation persistence.

Reproduces M8-01 (duplicate/concurrent ingestion, stranded documents) and M8-08
(cancelled stream persistence) against the real database, then pins the fixes:

* a live lease makes a second delivery a no-op;
* a stale lease can be taken over, so a crashed worker does not strand a row;
* a rerun is idempotent (no duplicated chunks);
* a status write from a run that no longer owns the lease is rejected;
* `scripts/recover_stale_jobs.py` finds and recovers stranded documents;
* `POST /documents/{id}/reprocess` returns 409 while a run holds the lease;
* cancelling a stream persists no partial assistant message.
"""

from __future__ import annotations

import asyncio
import importlib.util
import uuid
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest
import pytest_asyncio
from alembic import command
from alembic.config import Config
from app.config import settings
from app.db import get_db
from app.main import app
from app.models import Chunk, Document, User
from app.routers.chat import ChatIn
from app.routers.chat import chat as chat_endpoint
from app.security import decode_token
from app.worker import LeaseLost, _set_status, process_document
from httpx import ASGITransport, AsyncClient
from sqlalchemy import func, select, text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool
from starlette.requests import Request as StarletteRequest

BACKEND_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = BACKEND_DIR.parent
PLAIN = "text/plain"


def _ensure_db_ready() -> None:
    cfg = Config(str(BACKEND_DIR / "alembic.ini"))
    cfg.set_main_option("script_location", str(BACKEND_DIR / "alembic"))
    try:
        command.upgrade(cfg, "head")
    except Exception as exc:  # pragma: no cover - environment guard
        pytest.skip(f"Postgres unavailable for M8 reliability tests: {exc}")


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


@pytest.fixture(autouse=True)
def _fake_models(monkeypatch):
    monkeypatch.setattr(settings, "llm_provider", "fake")
    monkeypatch.setattr(settings, "embedding_provider", "fake")


@pytest_asyncio.fixture(autouse=True)
async def _worker_sessionmaker(monkeypatch):
    """Give the worker a NullPool session maker bound to this test's event loop.

    The production engine is pool-per-process; pytest creates a loop per test, so
    reusing the global engine would attach pooled asyncpg connections to a dead
    loop. NullPool has no cross-loop state and matches how the worker behaves
    for one job.
    """
    engine = create_async_engine(settings.database_url, poolclass=NullPool)
    maker = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    monkeypatch.setattr("app.worker.SessionLocal", maker)
    yield maker
    await engine.dispose()


async def _create_document(
    db: AsyncSession,
    storage_root: Path,
    *,
    text: str = "The Project Atlas budget is 48500 dollars total.",
    status: str = "uploaded",
    lease_token: str | None = None,
    lease_age_seconds: int = 0,
    owner_id: str | None = None,
) -> Document:
    user_id = owner_id or str(uuid.uuid4())
    doc_id = str(uuid.uuid4())
    if owner_id is None:
        db.add(User(id=user_id, email=f"m8-{uuid.uuid4().hex[:10]}@example.com", is_guest=False))
    key = f"{user_id}/{doc_id}.txt"
    (storage_root / user_id).mkdir(parents=True, exist_ok=True)
    (storage_root / key).write_text(text)
    doc = Document(
        id=doc_id,
        user_id=user_id,
        name="atlas.txt",
        mime_type=PLAIN,
        size_bytes=len(text),
        file_hash=uuid.uuid4().hex,
        storage_key=key,
        status=status,
        processing_token=lease_token,
        processing_started_at=(
            datetime.now(UTC) - timedelta(seconds=lease_age_seconds) if lease_token else None
        ),
    )
    db.add(doc)
    await db.commit()
    return doc


async def _cleanup(db: AsyncSession, *user_ids: str) -> None:
    for user_id in user_ids:
        await db.execute(text("DELETE FROM documents WHERE user_id = :u"), {"u": user_id})
        await db.execute(text("DELETE FROM users WHERE id = :u"), {"u": user_id})
    await db.commit()


async def _cleanup_doc(db: AsyncSession, doc_id: str) -> None:
    """Cleanup that reads the owner from SQL, so it works after expire_all()."""
    owner = await db.scalar(text("SELECT user_id FROM documents WHERE id = :d"), {"d": doc_id})
    if owner:
        await _cleanup(db, str(owner))


@pytest.mark.asyncio
async def test_live_lease_blocks_a_duplicate_delivery(db_session, monkeypatch, tmp_path):
    monkeypatch.setattr(settings, "storage_local_path", str(tmp_path))
    published: list[str] = []

    async def _capture(doc_id, status, progress):
        published.append(status)

    monkeypatch.setattr("app.worker._publish", _capture)
    doc = await _create_document(
        db_session, tmp_path, status="parsing", lease_token="live-run", lease_age_seconds=0
    )
    try:
        await process_document(None, doc.id)
        refreshed = await db_session.get(Document, doc.id, populate_existing=True)
        assert refreshed is not None
        assert refreshed.status == "parsing"
        assert refreshed.processing_token == "live-run"
        chunks = await db_session.scalar(
            select(func.count()).select_from(Chunk).where(Chunk.document_id == doc.id)
        )
        assert chunks == 0
        assert published == []
    finally:
        await _cleanup_doc(db_session, doc.id)


@pytest.mark.asyncio
async def test_stale_lease_is_taken_over(db_session, monkeypatch, tmp_path):
    monkeypatch.setattr(settings, "storage_local_path", str(tmp_path))

    async def _noop(*_args, **_kwargs):
        return None

    monkeypatch.setattr("app.worker._publish", _noop)
    doc = await _create_document(
        db_session,
        tmp_path,
        status="parsing",
        lease_token="crashed-run",
        lease_age_seconds=settings.document_processing_stale_seconds + 120,
    )
    try:
        await process_document(None, doc.id)
        refreshed = await db_session.get(Document, doc.id, populate_existing=True)
        assert refreshed is not None
        assert refreshed.status == "ready"
        assert refreshed.processing_token is None
        assert refreshed.processing_started_at is None
        assert (refreshed.chunk_count or 0) > 0
    finally:
        await _cleanup_doc(db_session, doc.id)


@pytest.mark.asyncio
async def test_rerun_is_idempotent(db_session, monkeypatch, tmp_path):
    monkeypatch.setattr(settings, "storage_local_path", str(tmp_path))

    async def _noop(*_args, **_kwargs):
        return None

    monkeypatch.setattr("app.worker._publish", _noop)
    doc = await _create_document(db_session, tmp_path)
    try:
        await process_document(None, doc.id)
        first = await db_session.scalar(
            select(func.count()).select_from(Chunk).where(Chunk.document_id == doc.id)
        )
        assert first > 0
        await process_document(None, doc.id)
        second = await db_session.scalar(
            select(func.count()).select_from(Chunk).where(Chunk.document_id == doc.id)
        )
        assert second == first
        pages = await db_session.scalar(
            text("SELECT count(*) FROM doc_pages WHERE document_id = :d"), {"d": doc.id}
        )
        assert pages == 1
    finally:
        await _cleanup_doc(db_session, doc.id)


@pytest.mark.asyncio
async def test_status_write_from_a_foreign_lease_is_rejected(db_session, monkeypatch, tmp_path):
    monkeypatch.setattr(settings, "storage_local_path", str(tmp_path))
    doc = await _create_document(db_session, tmp_path, status="parsing", lease_token="owner-run")
    try:
        with pytest.raises(LeaseLost):
            await _set_status(db_session, doc.id, "someone-else", "ready")
        refreshed = await db_session.get(Document, doc.id, populate_existing=True)
        assert refreshed is not None
        assert refreshed.status == "parsing"
    finally:
        await _cleanup_doc(db_session, doc.id)


@pytest.mark.asyncio
async def test_processing_a_deleted_document_is_a_noop(db_session, monkeypatch, tmp_path):
    monkeypatch.setattr(settings, "storage_local_path", str(tmp_path))
    doc = await _create_document(db_session, tmp_path)
    doc_id, user_id = doc.id, doc.user_id
    await db_session.delete(doc)
    await db_session.commit()
    # Must not raise, must not recreate anything.
    await process_document(None, doc_id)
    assert await db_session.get(Document, doc_id) is None
    await _cleanup(db_session, user_id)


def _recovery_module():
    path = REPO_ROOT / "scripts" / "recover_stale_jobs.py"
    spec = importlib.util.spec_from_file_location("m8_recover_stale_jobs", path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.mark.asyncio
async def test_stale_job_recovery_dry_run_then_apply(
    db_session, monkeypatch, tmp_path, _worker_sessionmaker
):
    monkeypatch.setattr(settings, "storage_local_path", str(tmp_path))
    doc = await _create_document(
        db_session,
        tmp_path,
        status="chunking",
        lease_token="forgotten",
        lease_age_seconds=settings.document_processing_stale_seconds + 300,
    )
    recovery = _recovery_module()
    monkeypatch.setattr(recovery, "SessionLocal", _worker_sessionmaker)
    try:
        found = await recovery.find_stale(settings.document_processing_stale_seconds, 200)
        assert doc.id in {row["id"] for row in found}
        # Dry run: no state change.
        still_stuck = await db_session.get(Document, doc.id, populate_existing=True)
        assert still_stuck is not None and still_stuck.processing_token == "forgotten"

        try:
            recovered = await recovery.recover(
                [row for row in found if row["id"] == doc.id],
                settings.document_processing_stale_seconds,
            )
        except Exception as exc:  # pragma: no cover - Redis unavailable
            pytest.skip(f"Redis unavailable for recovery enqueue: {exc}")

        assert recovered == 1
        refreshed = await db_session.get(Document, doc.id, populate_existing=True)
        assert refreshed is not None
        assert refreshed.status == "uploaded"
        assert refreshed.processing_token is None

        await process_document(None, doc.id)
        refreshed = await db_session.get(Document, doc.id, populate_existing=True)
        assert refreshed is not None and refreshed.status == "ready"
    finally:
        await _cleanup_doc(db_session, doc.id)


@pytest.mark.asyncio
async def test_reprocess_returns_409_while_a_run_holds_the_lease(
    client: AsyncClient, db_session, monkeypatch, tmp_path
):
    monkeypatch.setattr(settings, "storage_local_path", str(tmp_path))

    async def _fake_pool(_settings):
        class _Pool:
            async def enqueue_job(self, *_args, **_kwargs):
                return None

            async def aclose(self):
                return None

        return _Pool()

    monkeypatch.setattr("app.routers.documents.create_pool", _fake_pool)
    email = f"m8-reprocess-{uuid.uuid4().hex[:8]}@example.com"
    assert (
        await client.post("/api/v1/auth/register", json={"email": email, "password": "pw-m8-reprocess"})
    ).status_code == 200
    token = (
        await client.post("/api/v1/auth/login", json={"email": email, "password": "pw-m8-reprocess"})
    ).json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    doc_id = ""
    try:
        upload = await client.post(
            "/api/v1/documents",
            headers=headers,
            files={"files": ("notes.txt", b"Budget notes for the atlas project.", "text/plain")},
        )
        assert upload.status_code == 200
        doc_id = upload.json()[0]["id"]
        await db_session.execute(
            text(
                "UPDATE documents SET status='parsing', processing_token='live', "
                "processing_started_at=now() WHERE id=:id"
            ),
            {"id": doc_id},
        )
        await db_session.commit()
        res = await client.post(f"/api/v1/documents/{doc_id}/reprocess", headers=headers)
        assert res.status_code == 409
        assert res.json()["error"]["code"] == "document_processing"

        # Once the lease is stale, a reprocess is accepted again.
        await db_session.execute(
            text(
                "UPDATE documents SET processing_started_at = now() - "
                "(:stale * interval '1 second') WHERE id=:id"
            ),
            {"id": doc_id, "stale": settings.document_processing_stale_seconds + 60},
        )
        await db_session.commit()
        assert (await client.post(f"/api/v1/documents/{doc_id}/reprocess", headers=headers)).status_code == 200
    finally:
        await db_session.execute(
            text("DELETE FROM documents WHERE id = :d OR user_id = (SELECT id FROM users WHERE email=:e)"),
            {"d": doc_id or "__none__", "e": email},
        )
        await db_session.execute(text("DELETE FROM users WHERE email = :e"), {"e": email})
        await db_session.commit()


@pytest.mark.asyncio
async def test_cancelled_stream_persists_no_partial_message(
    client: AsyncClient, db_session, monkeypatch, tmp_path
):
    """Closing the response iterator mid-answer must persist nothing.

    Driven through the real route handler instead of ASGITransport, which
    buffers the response and therefore never propagates a client close. Closing
    `body_iterator` is exactly what the ASGI server does when the socket drops.
    """
    monkeypatch.setattr(settings, "storage_local_path", str(tmp_path))

    async def _fake_pool(_settings):
        class _Pool:
            async def enqueue_job(self, *_args, **_kwargs):
                return None

            async def aclose(self):
                return None

        return _Pool()

    monkeypatch.setattr("app.routers.documents.create_pool", _fake_pool)

    email = f"m8-cancel-{uuid.uuid4().hex[:8]}@example.com"
    assert (
        await client.post("/api/v1/auth/register", json={"email": email, "password": "pw-m8-cancel"})
    ).status_code == 200
    token = (
        await client.post("/api/v1/auth/login", json={"email": email, "password": "pw-m8-cancel"})
    ).json()["access_token"]
    user_id = decode_token(token)["sub"]

    doc = await _create_document(db_session, tmp_path, owner_id=user_id)
    # A chunk that the question lexically matches, so the chat reaches generation.
    db_session.add(
        Chunk(
            id=str(uuid.uuid4()),
            document_id=doc.id,
            user_id=user_id,
            ordinal=0,
            text="The Project Atlas budget is 48500 dollars total.",
            token_count=8,
            page_start=1,
            page_end=1,
            char_start=0,
            char_end=48,
            bboxes=[],
            embedding=[0.0] * settings.embedding_dim,
        )
    )
    await db_session.commit()
    await db_session.execute(
        text("INSERT INTO doc_pages (id, document_id, page_no, text, char_count, is_scanned) "
             "VALUES (:id, :d, 1, :t, :n, false)"),
        {"id": str(uuid.uuid4()), "d": doc.id, "t": "The Project Atlas budget is 48500 dollars total.", "n": 48},
    )
    await db_session.commit()

    async def slow_stream(_provider, _messages, _session_id):
        yield "HEADLINE: budget\n\n"
        await asyncio.sleep(5)
        yield "The budget is 48500 dollars [1]."

    monkeypatch.setattr("app.routers.chat.stream_with_retry", slow_stream)
    try:
        async def receive():
            return {"type": "http.request", "body": b"", "more_body": False}

        request = StarletteRequest(
            {
                "type": "http",
                "method": "POST",
                "path": "/api/v1/chat",
                "headers": [],
                "query_string": b"",
                "server": ("test", 80),
                "scheme": "http",
                "client": ("127.0.0.1", 1234),
            },
            receive,
        )
        response = await chat_endpoint(
            ChatIn(document_ids=[doc.id], question="What is the Project Atlas budget?"),
            request,
            user_id=user_id,
            db=db_session,
        )
        iterator = response.body_iterator
        async for chunk in iterator:
            if "event: token" in chunk:
                break
        await iterator.aclose()

        # Give a leaked background task a moment to (incorrectly) persist.
        await asyncio.sleep(0.3)
        messages = await db_session.scalar(
            text(
                "SELECT count(*) FROM messages m JOIN conversations c "
                "ON c.id = m.conversation_id WHERE c.user_id = :u"
            ),
            {"u": user_id},
        )
        assert messages == 0
        # The conversation row is created before generation and may remain; what
        # must not exist is a half-written or completed assistant message.
        convs = await db_session.scalar(
            text("SELECT count(*) FROM conversations WHERE user_id = :u"), {"u": user_id}
        )
        assert convs <= 1
    finally:
        await db_session.execute(
            text("DELETE FROM conversations WHERE user_id = :u"), {"u": user_id}
        )
        await db_session.commit()
        await _cleanup_doc(db_session, doc.id)
