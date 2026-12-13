"""Storage consistency: upload/delete failure paths, reconciliation, process kill."""

from __future__ import annotations

import asyncio
import importlib.util
import os
import subprocess
import threading
import time
import uuid
from pathlib import Path

import pytest
import pytest_asyncio
from alembic import command
from alembic.config import Config
from app.config import settings
from app.db import get_db
from app.main import app
from app.models import Document, StorageGC
from app.routers import documents as documents_router
from app.security import decode_token
from app.services import parsers, storage_gc
from app.services.storage import LocalStorage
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
    async with AsyncClient(
        transport=ASGITransport(app=app, raise_app_exceptions=False), base_url="http://test"
    ) as c:
        yield c


@pytest_asyncio.fixture
async def storage(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "storage_local_path", str(tmp_path))
    return LocalStorage(str(tmp_path))


async def _account(client: AsyncClient) -> tuple[str, str]:
    email = f"storage-{uuid.uuid4().hex[:8]}@example.com"
    password = "pw-123456"
    res = await client.post("/api/v1/auth/register", json={"email": email, "password": password})
    assert res.status_code == 200
    login = await client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert login.status_code == 200
    token = login.json()["access_token"]
    return decode_token(token)["sub"], token


async def _upload(client: AsyncClient, token: str, name: str, body: str):
    return await client.post(
        "/api/v1/documents",
        headers={"Authorization": f"Bearer {token}"},
        files=[("files", (name, body.encode(), "text/plain"))],
    )


def _keys(storage: LocalStorage) -> list[str]:
    root = Path(storage.root)
    return sorted(p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file())


@pytest.mark.asyncio
async def test_upload_db_failure_after_put_leaves_no_object_or_row(
    client: AsyncClient, db_session: AsyncSession, storage, monkeypatch
):
    user_id, token = await _account(client)

    async def boom(*args, **kwargs):
        raise RuntimeError("simulated commit failure")

    monkeypatch.setattr(documents_router.storage_gc, "claim_object", boom)
    res = await _upload(client, token, "commit-fail.txt", "hello commit failure")
    assert res.status_code == 500
    assert "upload_failed" in res.text

    rows = (
        await db_session.execute(select(Document).where(Document.user_id == user_id))
    ).scalars().all()
    assert rows == []
    assert _keys(storage) == []
    queued = (
        await db_session.execute(select(StorageGC).where(StorageGC.reason == "upload-pending"))
    ).scalars().all()
    assert all("hello" not in row.storage_key for row in queued)
    await db_session.execute(text("DELETE FROM users WHERE id = :u"), {"u": user_id})
    await db_session.commit()


@pytest.mark.asyncio
async def test_delete_commit_failure_keeps_row_and_object(
    client: AsyncClient, db_session: AsyncSession, storage, monkeypatch
):
    user_id, token = await _account(client)
    res = await _upload(client, token, "keep.txt", "keep this file")
    assert res.status_code == 200
    doc_id = res.json()[0]["id"]
    assert len(_keys(storage)) == 1

    real_commit = AsyncSession.commit

    async def fail_commit(self):
        raise RuntimeError("simulated commit failure")

    monkeypatch.setattr(AsyncSession, "commit", fail_commit)
    try:
        deleted = await client.delete(
            f"/api/v1/documents/{doc_id}", headers={"Authorization": f"Bearer {token}"}
        )
    finally:
        monkeypatch.setattr(AsyncSession, "commit", real_commit)
    assert deleted.status_code >= 500

    db_session.expire_all()
    assert (await db_session.execute(select(Document).where(Document.id == doc_id))).scalar_one_or_none()
    assert len(_keys(storage)) == 1
    await db_session.execute(text("DELETE FROM documents WHERE user_id = :u"), {"u": user_id})
    await db_session.execute(text("DELETE FROM users WHERE id = :u"), {"u": user_id})
    await db_session.commit()


class _FlakyDeleteStorage(LocalStorage):
    def __init__(self, root: str):
        super().__init__(root)
        self.fail = True

    async def delete(self, key: str) -> None:
        if self.fail:
            raise OSError("storage unavailable")
        await super().delete(key)


@pytest.mark.asyncio
async def test_delete_storage_failure_is_queued_and_retried(
    client: AsyncClient, db_session: AsyncSession, storage, monkeypatch
):
    user_id, token = await _account(client)
    res = await _upload(client, token, "retry.txt", "delete me later")
    assert res.status_code == 200
    doc_id = res.json()[0]["id"]
    keys = _keys(storage)
    assert len(keys) == 1

    flaky = _FlakyDeleteStorage(str(storage.root))
    monkeypatch.setattr(documents_router, "get_storage", lambda: flaky)
    deleted = await client.delete(
        f"/api/v1/documents/{doc_id}", headers={"Authorization": f"Bearer {token}"}
    )
    assert deleted.status_code == 200

    db_session.expire_all()
    assert not (
        await db_session.execute(select(Document).where(Document.id == doc_id))
    ).scalar_one_or_none()
    assert _keys(storage) == keys  # object still there, but tracked
    queued = (
        await db_session.execute(
            select(StorageGC).where(StorageGC.storage_key == keys[0])
        )
    ).scalar_one()
    assert queued.reason == "document-delete" and queued.attempts >= 1

    flaky.fail = False
    # The failed attempt pushed the intent into backoff; make it due again.
    from datetime import UTC, datetime

    await db_session.execute(
        text("UPDATE storage_gc SET not_before = :now WHERE storage_key = :k"),
        {"now": datetime.now(UTC), "k": keys[0]},
    )
    await db_session.commit()
    result = await storage_gc.drain(db_session, flaky)
    assert result.deleted >= 1
    assert _keys(storage) == []
    remaining = (
        await db_session.execute(select(StorageGC).where(StorageGC.storage_key == keys[0]))
    ).scalar_one_or_none()
    assert remaining is None
    await db_session.execute(text("DELETE FROM users WHERE id = :u"), {"u": user_id})
    await db_session.commit()


@pytest.mark.asyncio
async def test_concurrent_deletes_are_idempotent(
    client: AsyncClient, db_session: AsyncSession, storage
):
    user_id, token = await _account(client)
    res = await _upload(client, token, "race.txt", "two deletes at once")
    doc_id = res.json()[0]["id"]
    keys = _keys(storage)
    headers = {"Authorization": f"Bearer {token}"}

    first, second = await asyncio.gather(
        client.delete(f"/api/v1/documents/{doc_id}", headers=headers),
        client.delete(f"/api/v1/documents/{doc_id}", headers=headers),
    )
    assert sorted([first.status_code, second.status_code]) == [200, 404]
    assert _keys(storage) == []
    leftover = (
        await db_session.execute(
            select(StorageGC).where(StorageGC.storage_key.in_([k for key in keys for k in (key, f"{key}.preview.pdf")]))
        )
    ).scalars().all()
    assert leftover == []
    await db_session.execute(text("DELETE FROM users WHERE id = :u"), {"u": user_id})
    await db_session.commit()


@pytest.mark.asyncio
async def test_concurrent_guest_uploads_cannot_exceed_file_cap(
    client: AsyncClient, db_session: AsyncSession, storage, monkeypatch
):
    monkeypatch.setattr(settings, "guest_max_files", 1)
    guest = await client.post("/api/v1/auth/guest", json={"name": "race"})
    assert guest.status_code == 200
    token = guest.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    first, second = await asyncio.gather(
        client.post(
            "/api/v1/documents",
            headers=headers,
            files=[("files", ("one.txt", b"first guest file", "text/plain"))],
        ),
        client.post(
            "/api/v1/documents",
            headers=headers,
            files=[("files", ("two.txt", b"second guest file", "text/plain"))],
        ),
    )
    assert sorted([first.status_code, second.status_code]) == [200, 429]
    guest_id = decode_token(token)["sub"]
    docs = (
        await db_session.execute(
            select(Document).where(Document.user_id == guest_id)
        )
    ).scalars().all()
    assert len(docs) == 1
    await db_session.execute(
        text("DELETE FROM storage_gc WHERE storage_key IN (SELECT storage_key FROM documents WHERE user_id = :u)"),
        {"u": guest_id},
    )
    await db_session.execute(text("DELETE FROM documents WHERE user_id = :u"), {"u": guest_id})
    await db_session.execute(text("DELETE FROM users WHERE id = :u"), {"u": guest_id})
    await db_session.commit()
    for key in _keys(storage):
        await storage.delete(key)


@pytest.mark.asyncio
async def test_archive_validation_runs_within_the_configured_concurrency(
    client: AsyncClient, db_session: AsyncSession, storage, monkeypatch
):
    user_id, token = await _account(client)
    state = {"active": 0, "peak": 0}
    lock = threading.Lock()

    def slow_validate(*args, **kwargs):
        with lock:
            state["active"] += 1
            state["peak"] = max(state["peak"], state["active"])
        time.sleep(0.2)
        with lock:
            state["active"] -= 1
        return "text/plain"

    monkeypatch.setattr(documents_router, "validate_upload", slow_validate)
    monkeypatch.setattr(documents_router, "_ARCHIVE_SEMAPHORE", asyncio.Semaphore(1))
    headers = {"Authorization": f"Bearer {token}"}
    await asyncio.gather(
        client.post(
            "/api/v1/documents",
            headers=headers,
            files=[("files", ("a.txt", b"first", "text/plain"))],
        ),
        client.post(
            "/api/v1/documents",
            headers=headers,
            files=[("files", ("b.txt", b"second", "text/plain"))],
        ),
    )
    assert state["peak"] == 1
    await db_session.execute(
        text("DELETE FROM storage_gc WHERE storage_key IN (SELECT storage_key FROM documents WHERE user_id = :u)"),
        {"u": user_id},
    )
    await db_session.execute(text("DELETE FROM documents WHERE user_id = :u"), {"u": user_id})
    await db_session.execute(text("DELETE FROM users WHERE id = :u"), {"u": user_id})
    await db_session.commit()


@pytest.mark.asyncio
async def test_duplicate_concurrent_upload_keeps_one_row_and_one_object(
    client: AsyncClient, db_session: AsyncSession, storage
):
    user_id, token = await _account(client)
    headers = {"Authorization": f"Bearer {token}"}
    payload = b"identical bytes uploaded twice"

    first, second = await asyncio.gather(
        client.post(
            "/api/v1/documents",
            headers=headers,
            files=[("files", ("dup-a.txt", payload, "text/plain"))],
        ),
        client.post(
            "/api/v1/documents",
            headers=headers,
            files=[("files", ("dup-b.txt", payload, "text/plain"))],
        ),
    )
    assert (first.status_code, second.status_code) == (200, 200), second.text
    ids = {first.json()[0]["id"], second.json()[0]["id"]}
    assert len(ids) == 1
    rows = (
        await db_session.execute(select(Document).where(Document.user_id == user_id))
    ).scalars().all()
    assert len(rows) == 1
    assert _keys(storage) == [rows[0].storage_key]
    await db_session.execute(
        text("DELETE FROM storage_gc WHERE storage_key IN (SELECT storage_key FROM documents WHERE user_id = :u)"),
        {"u": user_id},
    )
    await db_session.execute(text("DELETE FROM documents WHERE user_id = :u"), {"u": user_id})
    await db_session.execute(text("DELETE FROM users WHERE id = :u"), {"u": user_id})
    await db_session.commit()
    for key in _keys(storage):
        await storage.delete(key)


@pytest.mark.asyncio
async def test_abandoned_upload_intent_is_drained_after_the_grace_period(
    db_session: AsyncSession, storage
):
    key = f"abandoned/{uuid.uuid4()}.txt"
    await storage.put(key, b"uploaded but never recorded")
    from datetime import UTC, datetime, timedelta

    db_session.add(
        StorageGC(
            storage_key=key,
            reason="upload-pending",
            not_before=datetime.now(UTC) - timedelta(seconds=1),
            attempts=0,
        )
    )
    await db_session.commit()

    not_due = await storage_gc.drain(
        db_session, storage, now=datetime.now(UTC) - timedelta(seconds=5)
    )
    assert not_due.deleted == 0
    assert (Path(storage.root) / key).exists()

    result = await storage_gc.drain(db_session, storage)
    assert result.deleted == 1
    assert not (Path(storage.root) / key).exists()
    assert (
        await db_session.execute(select(StorageGC).where(StorageGC.storage_key == key))
    ).scalar_one_or_none() is None

    # Re-running the drainer is a no-op, not an error.
    again = await storage_gc.drain(db_session, storage)
    assert again.deleted == 0


@pytest.mark.asyncio
async def test_worker_failure_keeps_the_document_file_for_retry(
    db_session: AsyncSession, storage, monkeypatch
):
    from app import worker

    user_id, _token = await _account_for_worker(db_session)
    key = f"{user_id}/{uuid.uuid4()}.txt"
    await storage.put(key, b"a document that fails to parse")
    doc = Document(
        id=str(uuid.uuid4()), user_id=user_id, name="broken.txt", mime_type="text/plain",
        size_bytes=30, file_hash=uuid.uuid4().hex, storage_key=key, status="uploaded",
    )
    db_session.add(doc)
    await db_session.commit()
    doc_id = doc.id

    async def explode(*args, **kwargs):
        raise RuntimeError("parser exploded")

    monkeypatch.setattr(worker.ingest, "parse_bounded", explode)
    monkeypatch.setattr(
        worker, "SessionLocal", async_sessionmaker(db_session.bind, class_=AsyncSession, expire_on_commit=False)
    )
    await worker.process_document({}, doc_id)

    db_session.expire_all()
    row = (await db_session.execute(select(Document).where(Document.id == doc_id))).scalar_one()
    assert row.status == "failed"
    assert row.storage_key == key
    assert (Path(storage.root) / key).exists()
    await db_session.execute(text("DELETE FROM documents WHERE id = :d"), {"d": doc_id})
    await db_session.execute(text("DELETE FROM users WHERE id = :u"), {"u": user_id})
    await db_session.commit()
    await storage.delete(key)


async def _account_for_worker(db_session: AsyncSession) -> tuple[str, str]:
    from app.models import User

    user_id = str(uuid.uuid4())
    db_session.add(User(id=user_id, email=f"worker-{user_id[:8]}@example.com", is_guest=False))
    await db_session.commit()
    return user_id, ""


def _load_reconcile_module():
    path = BACKEND_DIR.parent / "scripts" / "storage_reconcile.py"
    spec = importlib.util.spec_from_file_location("storage_reconcile", path)
    module = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(module)
    return module


@pytest.mark.asyncio
async def test_reconcile_dry_run_then_apply_is_idempotent(
    db_session: AsyncSession, storage, monkeypatch, tmp_path
):
    module = _load_reconcile_module()
    module.SessionLocal = async_sessionmaker(db_session.bind, class_=AsyncSession, expire_on_commit=False)
    module.get_storage = lambda: storage

    user_id = str(uuid.uuid4())
    keep = f"{user_id}/{uuid.uuid4()}.txt"
    import asyncio as _asyncio

    await storage.put(keep, b"referenced")
    doc = Document(
        id=str(uuid.uuid4()), user_id=user_id, name="keep.txt", mime_type="text/plain",
        size_bytes=10, file_hash=uuid.uuid4().hex, storage_key=keep, status="ready",
    )
    db_session.add(doc)
    orphan = f"{user_id}/{uuid.uuid4()}.txt"
    await storage.put(orphan, b"orphan")
    old = time.time() - 10 * 86400
    os.utime(Path(storage.root) / orphan, (old, old))
    fresh = f"{user_id}/{uuid.uuid4()}.txt"
    await storage.put(fresh, b"just written")
    await db_session.commit()

    dry = await module.reconcile(apply=False, limit=100, retention_seconds=86400)
    assert dry["orphan_objects"] == 1
    assert dry["deleted_objects"] == 0
    assert dry["skipped_recent"] >= 1
    assert (Path(storage.root) / orphan).exists()

    applied = await module.reconcile(apply=True, limit=100, retention_seconds=86400)
    assert applied["deleted_objects"] == 1
    assert not (Path(storage.root) / orphan).exists()
    assert (Path(storage.root) / keep).exists()
    assert (Path(storage.root) / fresh).exists()

    again = await module.reconcile(apply=True, limit=100, retention_seconds=86400)
    assert again["deleted_objects"] == 0
    assert again["orphan_objects"] == 0

    await db_session.execute(
        text("DELETE FROM storage_gc WHERE storage_key IN (:k)"), {"k": keep}
    )
    await db_session.execute(text("DELETE FROM documents WHERE id = :d"), {"d": doc.id})
    await db_session.commit()
    await _asyncio.gather(*(storage.delete(key) for key in (keep, fresh)))


@pytest.mark.asyncio
async def test_reconcile_marks_missing_files_failed_without_deleting_rows(
    db_session: AsyncSession, storage
):
    module = _load_reconcile_module()
    module.SessionLocal = async_sessionmaker(db_session.bind, class_=AsyncSession, expire_on_commit=False)
    module.get_storage = lambda: storage

    user_id = str(uuid.uuid4())
    doc = Document(
        id=str(uuid.uuid4()), user_id=user_id, name="gone.txt", mime_type="text/plain",
        size_bytes=10, file_hash=uuid.uuid4().hex,
        storage_key=f"{user_id}/{uuid.uuid4()}.txt", status="ready",
    )
    doc_id = doc.id
    db_session.add(doc)
    await db_session.commit()

    dry = await module.reconcile(apply=False, limit=100, retention_seconds=86400)
    assert dry["marked_failed"] == 0
    assert dry["missing_objects"] >= 1

    applied = await module.reconcile(apply=True, limit=100, retention_seconds=86400)
    assert applied["marked_failed"] >= 1
    db_session.expire_all()
    row = (await db_session.execute(select(Document).where(Document.id == doc_id))).scalar_one()
    assert row.status == "failed"
    assert "storage_missing" in (row.error or "")
    await db_session.execute(text("DELETE FROM documents WHERE id = :d"), {"d": doc_id})
    await db_session.commit()


@pytest.mark.asyncio
async def test_reconcile_never_deletes_a_key_with_a_pending_intent(
    db_session: AsyncSession, storage
):
    module = _load_reconcile_module()
    module.SessionLocal = async_sessionmaker(db_session.bind, class_=AsyncSession, expire_on_commit=False)
    module.get_storage = lambda: storage
    key = f"pending/{uuid.uuid4()}.txt"
    await storage.put(key, b"in flight")
    old = time.time() - 10 * 86400
    os.utime(Path(storage.root) / key, (old, old))
    # A not-yet-due intent belongs to the drainer, not to reconciliation.
    from datetime import UTC, datetime, timedelta

    db_session.add(
        StorageGC(
            storage_key=key,
            reason="upload-pending",
            not_before=datetime.now(UTC) + timedelta(hours=1),
            attempts=0,
        )
    )
    await db_session.commit()
    result = await module.reconcile(apply=True, limit=100, retention_seconds=86400)
    assert result["orphan_objects"] == 0
    assert (Path(storage.root) / key).exists()
    await db_session.execute(text("DELETE FROM storage_gc WHERE storage_key = :k"), {"k": key})
    await db_session.commit()
    await storage.delete(key)


def _wait_for_pids(pidfile: Path, count: int = 2, timeout: float = 10.0) -> list[int]:
    """Wait until the fake soffice has recorded its pids.

    Under full-suite load the shell script can be slow to start, so the
    1-second production timeout used to fire before either pid was
    written and the test read a short/empty pidfile. Poll instead.
    """
    deadline = time.time() + timeout
    pids: list[int] = []
    while time.time() < deadline:
        if pidfile.exists():
            pids = [int(p) for p in pidfile.read_text().split() if p.strip()]
            if len(pids) >= count:
                return pids
        time.sleep(0.05)
    return pids


def _alive(pid: int) -> bool:
    out = subprocess.run(
        ["ps", "-o", "stat=", "-p", str(pid)], check=False, capture_output=True, text=True
    )
    state = out.stdout.strip()
    return bool(state) and "Z" not in state


def _fake_soffice(tmp_path: Path) -> Path:
    script = tmp_path / "fake-soffice.sh"
    pidfile = tmp_path / "pids"
    script.write_text(
        "#!/bin/sh\n"
        f'echo $$ > "{pidfile}"\n'
        "sleep 30 &\n"
        f'echo $! >> "{pidfile}"\n'
        "wait\n"
    )
    script.chmod(0o755)
    return script


def test_soffice_timeout_kills_the_process_group(tmp_path):
    script = _fake_soffice(tmp_path)
    src = tmp_path / "deck.pptx"
    src.write_bytes(b"not really a deck")
    # Generous timeout so the fake has time to record both pids even
    # under load; the production default is unchanged.
    out = parsers._run_soffice(
        str(script), str(tmp_path / "profile"), str(tmp_path / "out"), "pdf", "pdf",
        str(src), timeout=10,
    )
    assert out is None
    pids = _wait_for_pids(tmp_path / "pids")
    assert len(pids) == 2, f"fake soffice recorded {len(pids)} pids: {pids}"
    deadline = time.time() + 5
    while time.time() < deadline and any(_alive(pid) for pid in pids):
        time.sleep(0.1)
    assert not any(_alive(pid) for pid in pids)


@pytest.mark.asyncio
async def test_async_conversion_timeout_kills_the_process_group(tmp_path):
    from app.services.slides import convert_office_to_pdf_async

    script = _fake_soffice(tmp_path)
    result = await convert_office_to_pdf_async(
        b"not really a deck", ".pptx", timeout=10, soffice_path=str(script)
    )
    assert result is None
    pids = _wait_for_pids(tmp_path / "pids")
    assert len(pids) == 2, f"fake soffice recorded {len(pids)} pids: {pids}"
    deadline = time.time() + 5
    while time.time() < deadline and any(_alive(pid) for pid in pids):
        await asyncio.sleep(0.1)
    assert not any(_alive(pid) for pid in pids)
