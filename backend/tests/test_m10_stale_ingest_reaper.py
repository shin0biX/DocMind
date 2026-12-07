"""M10 — a killed worker must not strand a document in `parsing`.

Found while verifying restart behaviour on the real Compose stack: a SIGKILL
during ingest leaves the row leased and the arq job orphaned (the job never
raises, so arq's retry never fires). The reaper re-enqueues those documents and
the existing lease rules keep it safe:

* only processing statuses with an old lease are candidates;
* a run that still publishes a heartbeat is left alone;
* a fresh lease is never reaped;
* the enqueue is deduplicated per document per minute;
* the reaper is a no-op when disabled or when there is nothing stale.
"""

from __future__ import annotations

import uuid
from datetime import UTC, datetime, timedelta
from types import SimpleNamespace

import pytest
import pytest_asyncio
from alembic import command
from alembic.config import Config
from app.config import settings
from app.models import Document, User
from app.worker import (
    _run_heartbeat_key,
    find_stale_ingests,
    reap_stale_ingests,
    worker_startup,
)
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

BACKEND_DIR = __import__("pathlib").Path(__file__).resolve().parents[1]


def _ensure_db_ready() -> None:
    cfg = Config(str(BACKEND_DIR / "alembic.ini"))
    cfg.set_main_option("script_location", str(BACKEND_DIR / "alembic"))
    try:
        command.upgrade(cfg, "head")
    except Exception as exc:  # pragma: no cover - environment guard
        pytest.skip(f"Postgres unavailable for reaper tests: {exc}")


@pytest.fixture(scope="module", autouse=True)
def _migrated_db():
    _ensure_db_ready()
    yield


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


async def _create_document(
    db: AsyncSession,
    *,
    status: str = "parsing",
    lease_token: str | None = "crashed-run",
    lease_age_seconds: int = 0,
) -> Document:
    user_id = str(uuid.uuid4())
    doc_id = str(uuid.uuid4())
    db.add(User(id=user_id, email=f"m10-{uuid.uuid4().hex[:10]}@example.com", is_guest=False))
    doc = Document(
        id=doc_id,
        user_id=user_id,
        name="manual.pdf",
        mime_type="application/pdf",
        size_bytes=10,
        file_hash=uuid.uuid4().hex,
        storage_key=f"{user_id}/{doc_id}.pdf",
        status=status,
        processing_token=lease_token,
        processing_started_at=(
            datetime.now(UTC) - timedelta(seconds=lease_age_seconds) if lease_token else None
        ),
    )
    db.add(doc)
    await db.commit()
    return doc


async def _cleanup(db: AsyncSession, doc: Document) -> None:
    await db.execute(text("DELETE FROM documents WHERE id = :d"), {"d": doc.id})
    await db.execute(text("DELETE FROM users WHERE id = :u"), {"u": doc.user_id})
    await db.commit()


class _Redis:
    def __init__(self, alive: set[str] | None = None):
        self.alive = alive or set()

    async def exists(self, key: str) -> int:
        return 1 if key in self.alive else 0


class _Pool:
    def __init__(self, reject: bool = False):
        self.queued: list[tuple[str, str, str | None]] = []
        self.reject = reject

    async def enqueue_job(self, name, arg, _job_id=None):
        if self.reject or any(j[2] == _job_id for j in self.queued):
            return None
        self.queued.append((name, arg, _job_id))
        return SimpleNamespace(job_id=_job_id)

    async def aclose(self):
        return None


@pytest.mark.asyncio
async def test_only_old_leases_in_processing_statuses_are_candidates(db_session, monkeypatch):
    old = await _create_document(
        db_session, lease_age_seconds=settings.ingest_reaper_after_seconds + 30
    )
    fresh = await _create_document(db_session, lease_age_seconds=0)
    ready = await _create_document(
        db_session,
        status="ready",
        lease_age_seconds=settings.ingest_reaper_after_seconds + 30,
    )
    try:
        ids = await find_stale_ingests(
            db_session, after_seconds=settings.ingest_reaper_after_seconds
        )
        assert old.id in ids
        assert fresh.id not in ids
        assert ready.id not in ids
    finally:
        for doc in (old, fresh, ready):
            await _cleanup(db_session, doc)


@pytest.mark.asyncio
async def test_reaper_skips_a_run_that_still_heartbeats(db_session, monkeypatch):
    alive = await _create_document(
        db_session, lease_age_seconds=settings.ingest_reaper_after_seconds + 30
    )
    dead = await _create_document(
        db_session, lease_age_seconds=settings.ingest_reaper_after_seconds + 30
    )
    pool = _Pool()
    monkeypatch.setattr("app.worker.shared_redis", lambda: _Redis({_run_heartbeat_key(alive.id)}))
    monkeypatch.setattr("app.worker.create_pool", _fake_create_pool(pool))
    try:
        requeued = await reap_stale_ingests(None)
        queued_args = [arg for _name, arg, _job in pool.queued]
        assert requeued == 1
        assert dead.id in queued_args
        assert alive.id not in queued_args
    finally:
        for doc in (alive, dead):
            await _cleanup(db_session, doc)


@pytest.mark.asyncio
async def test_reaper_deduplicates_requeues_within_the_same_minute(db_session, monkeypatch):
    doc = await _create_document(
        db_session, lease_age_seconds=settings.ingest_reaper_after_seconds + 30
    )
    pool = _Pool()
    monkeypatch.setattr("app.worker.shared_redis", lambda: _Redis())
    monkeypatch.setattr("app.worker.create_pool", _fake_create_pool(pool))
    try:
        first = await reap_stale_ingests(None)
        second = await reap_stale_ingests(None)
        assert first == 1
        assert second == 0
        assert len(pool.queued) == 1
        assert pool.queued[0][0] == "process_document"
    finally:
        await _cleanup(db_session, doc)


@pytest.mark.asyncio
async def test_reaper_is_a_noop_when_disabled(db_session, monkeypatch):
    doc = await _create_document(
        db_session, lease_age_seconds=settings.ingest_reaper_after_seconds + 30
    )
    pool = _Pool()
    monkeypatch.setattr(settings, "ingest_reaper_enabled", False)
    monkeypatch.setattr("app.worker.shared_redis", lambda: _Redis())
    monkeypatch.setattr("app.worker.create_pool", _fake_create_pool(pool))
    try:
        assert await reap_stale_ingests(None) == 0
        assert pool.queued == []
    finally:
        await _cleanup(db_session, doc)


@pytest.mark.asyncio
async def test_worker_startup_requeues_an_orphaned_ingest(db_session, monkeypatch):
    doc = await _create_document(
        db_session, lease_age_seconds=settings.ingest_reaper_after_seconds + 30
    )
    pool = _Pool()

    async def _noop_heartbeat(ctx=None):
        return True

    monkeypatch.setattr("app.worker.worker_heartbeat", _noop_heartbeat)
    monkeypatch.setattr("app.worker.shared_redis", lambda: _Redis())
    monkeypatch.setattr("app.worker.create_pool", _fake_create_pool(pool))
    try:
        await worker_startup(None)
        assert [arg for _n, arg, _j in pool.queued] == [doc.id]
    finally:
        await _cleanup(db_session, doc)


def _fake_create_pool(pool):
    async def _create(*_args, **_kwargs):
        return pool

    return _create
