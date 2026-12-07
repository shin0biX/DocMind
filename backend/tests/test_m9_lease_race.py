"""M9 — the processing lease must also guard derived rows, not just status.

Reproduces a takeover race that M8's status guard does not cover:

  A acquires the lease, parses, computes embeddings (pausing here);
  A's lease expires, B takes over, deletes the partial rows and rebuilds;
  A resumes and commits its chunks — the ORM write is unconditional, so the
  index ends up with B's rows *and* A's stale rows, and A only discovers it
  lost the lease afterwards when its status write is rejected.

The chunks a stale run produced must never reach the database once another run
owns the document.
"""

from __future__ import annotations

import asyncio
import uuid
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest
import pytest_asyncio
from alembic import command
from alembic.config import Config
from app.config import settings
from app.models import Chunk, Document, User
from app.worker import _run_heartbeat_key, _set_status, process_document
from sqlalchemy import func, select, text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

BACKEND_DIR = Path(__file__).resolve().parents[1]
PLAIN = "text/plain"


def _ensure_db_ready() -> None:
    cfg = Config(str(BACKEND_DIR / "alembic.ini"))
    cfg.set_main_option("script_location", str(BACKEND_DIR / "alembic"))
    try:
        command.upgrade(cfg, "head")
    except Exception as exc:  # pragma: no cover - environment guard
        pytest.skip(f"Postgres unavailable for M9 lease race tests: {exc}")


@pytest.fixture(scope="module", autouse=True)
def _migrated_db():
    _ensure_db_ready()


@pytest_asyncio.fixture
async def db_session():
    engine = create_async_engine(settings.database_url, poolclass=NullPool)
    maker = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    try:
        async with maker() as session:
            yield session
    finally:
        await engine.dispose()


@pytest_asyncio.fixture(autouse=True)
async def _worker_sessionmaker(monkeypatch):
    engine = create_async_engine(settings.database_url, poolclass=NullPool)
    maker = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    monkeypatch.setattr("app.worker.SessionLocal", maker)
    yield maker
    await engine.dispose()


@pytest.fixture(autouse=True)
def _fake_providers(monkeypatch):
    monkeypatch.setattr(settings, "llm_provider", "fake")
    monkeypatch.setattr(settings, "embedding_provider", "fake")


async def _create_document(db: AsyncSession, root: Path, owner_id: str | None = None) -> Document:
    user_id = owner_id or str(uuid.uuid4())
    doc_id = str(uuid.uuid4())
    if owner_id is None:
        db.add(User(id=user_id, email=f"m9-race-{uuid.uuid4().hex[:10]}@example.com", is_guest=False))
    body = (
        "The Project Atlas budget is 48500 dollars total. "
        "The vendor is Northwind Systems and the term is twelve months. "
        "Payment is due within thirty days of the invoice date."
    )
    key = f"{user_id}/{doc_id}.txt"
    (root / user_id).mkdir(parents=True, exist_ok=True)
    (root / key).write_text(body)
    doc = Document(
        id=doc_id,
        user_id=user_id,
        name="atlas.txt",
        mime_type=PLAIN,
        size_bytes=len(body),
        file_hash=uuid.uuid4().hex,
        storage_key=key,
        status="uploaded",
    )
    db.add(doc)
    await db.commit()
    return doc


async def _cleanup(db: AsyncSession, doc_id: str) -> None:
    owner = await db.scalar(text("SELECT user_id FROM documents WHERE id = :d"), {"d": doc_id})
    await db.execute(text("DELETE FROM documents WHERE id = :d"), {"d": doc_id})
    if owner:
        await db.execute(text("DELETE FROM users WHERE id = :u"), {"u": owner})
    await db.commit()


async def _chunk_count(db: AsyncSession, doc_id: str) -> int:
    return int(
        await db.scalar(
            select(func.count()).select_from(Chunk).where(Chunk.document_id == doc_id)
        )
        or 0
    )


@pytest.mark.asyncio
async def test_stale_worker_cannot_commit_chunks_after_takeover(
    db_session, monkeypatch, tmp_path
):
    monkeypatch.setattr(settings, "storage_local_path", str(tmp_path))

    async def _noop_publish(*_args, **_kwargs):
        return None

    monkeypatch.setattr("app.worker._publish", _noop_publish)

    paused = asyncio.Event()
    resume = asyncio.Event()

    class _PausingEmbeddings:
        """Pause the first run only; the takeover run must not block."""

        def __init__(self):
            self.calls = 0

        async def embed(self, texts):
            self.calls += 1
            if self.calls == 1:
                paused.set()
                await asyncio.wait_for(resume.wait(), timeout=30)
            return [[0.01] * settings.embedding_dim for _ in texts]

    provider = _PausingEmbeddings()
    monkeypatch.setattr("app.worker.get_embedding_provider", lambda: provider)

    doc = await _create_document(db_session, tmp_path)
    try:
        stale_run = asyncio.create_task(process_document(None, doc.id))
        await asyncio.wait_for(paused.wait(), timeout=20)

        # The lease is now old enough for another worker to reclaim it.
        await db_session.execute(
            text(
                "UPDATE documents SET processing_started_at = now() - "
                "(:stale * interval '1 second') WHERE id = :d"
            ),
            {"d": doc.id, "stale": settings.document_processing_stale_seconds + 60},
        )
        await db_session.commit()

        # B takes over and finishes a correct rebuild while A is paused.
        await asyncio.wait_for(process_document(None, doc.id), timeout=60)
        healthy = await _chunk_count(db_session, doc.id)
        assert healthy > 0
        expected = await db_session.scalar(
            text("SELECT chunk_count FROM documents WHERE id = :d"), {"d": doc.id}
        )
        assert expected == healthy

        # A resumes: its chunks must not land next to B's.
        resume.set()
        await asyncio.wait_for(stale_run, timeout=60)

        final = await _chunk_count(db_session, doc.id)
        assert final == healthy, (
            f"stale run committed {final - healthy} duplicate chunk(s) after takeover"
        )
        status = await db_session.scalar(
            text("SELECT status FROM documents WHERE id = :d"), {"d": doc.id}
        )
        assert status == "ready"
    finally:
        resume.set()
        await _cleanup(db_session, doc.id)


def _drop_run_heartbeat(document_id: str) -> None:
    try:
        import redis

        client = redis.Redis.from_url(settings.redis_url)
        client.delete(_run_heartbeat_key(document_id))
        client.close()
    except Exception:
        pass


@pytest.mark.asyncio
async def test_retry_after_a_killed_run_takes_over_before_the_stale_window(
    db_session, monkeypatch, tmp_path
):
    """arq stops a job at `job_timeout`; its retry must not be blocked by the lease.

    The lease is fresh (much younger than DOCUMENT_PROCESSING_STALE_SECONDS) but
    no run heartbeat exists, so the owner is dead and the retry may reclaim it.
    """
    monkeypatch.setattr(settings, "storage_local_path", str(tmp_path))

    async def _noop_publish(*_args, **_kwargs):
        return None

    monkeypatch.setattr("app.worker._publish", _noop_publish)
    doc = await _create_document(db_session, tmp_path)
    age = settings.document_run_heartbeat_grace_seconds + 30
    await db_session.execute(
        text(
            "UPDATE documents SET status='parsing', processing_token='killed-run', "
            "processing_started_at = now() - (:age * interval '1 second') WHERE id=:d"
        ),
        {"d": doc.id, "age": age},
    )
    await db_session.commit()
    _drop_run_heartbeat(doc.id)
    try:
        await asyncio.wait_for(process_document(None, doc.id), timeout=60)
        row = (
            await db_session.execute(
                text("SELECT status, processing_token FROM documents WHERE id=:d"),
                {"d": doc.id},
            )
        ).one()
        assert row.status == "ready"
        assert row.processing_token is None
    finally:
        _drop_run_heartbeat(doc.id)
        await _cleanup(db_session, doc.id)


@pytest.mark.asyncio
async def test_a_just_started_run_is_not_stolen(db_session, monkeypatch, tmp_path):
    monkeypatch.setattr(settings, "storage_local_path", str(tmp_path))
    doc = await _create_document(db_session, tmp_path)
    await db_session.execute(
        text(
            "UPDATE documents SET status='parsing', processing_token='live-run', "
            "processing_started_at=now() - interval '2 seconds' WHERE id=:d"
        ),
        {"d": doc.id},
    )
    await db_session.commit()
    _drop_run_heartbeat(doc.id)
    try:
        await asyncio.wait_for(process_document(None, doc.id), timeout=30)
        row = (
            await db_session.execute(
                text("SELECT status, processing_token FROM documents WHERE id=:d"),
                {"d": doc.id},
            )
        ).one()
        assert row.status == "parsing"
        assert row.processing_token == "live-run"
    finally:
        await _cleanup(db_session, doc.id)


@pytest.mark.asyncio
async def test_status_writes_renew_the_lease(db_session, monkeypatch, tmp_path):
    monkeypatch.setattr(settings, "storage_local_path", str(tmp_path))

    async def _noop_publish(*_args, **_kwargs):
        return None

    monkeypatch.setattr("app.worker._publish", _noop_publish)
    doc = await _create_document(db_session, tmp_path)
    started = datetime.now(UTC) - timedelta(seconds=600)
    await db_session.execute(
        text(
            "UPDATE documents SET status='parsing', processing_token='slow-run', "
            "processing_started_at=:started WHERE id=:d"
        ),
        {"d": doc.id, "started": started},
    )
    await db_session.commit()
    try:
        await _set_status(db_session, doc.id, "slow-run", "chunking")
        renewed = await db_session.scalar(
            text("SELECT processing_started_at FROM documents WHERE id=:d"), {"d": doc.id}
        )
        assert renewed is not None
        if renewed.tzinfo is None:
            renewed = renewed.replace(tzinfo=UTC)
        # The lease timestamp moved forward to roughly now, not 600s in the past.
        assert (datetime.now(UTC) - renewed).total_seconds() < 120
    finally:
        await _cleanup(db_session, doc.id)
