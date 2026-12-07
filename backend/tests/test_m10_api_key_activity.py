"""M10 — API-key `last_used_at` is throttled and never gates authentication.

R-09: writing the activity timestamp on every authenticated call turned a read
path into a write path. It is now a conditional, monotonic, database-time update
at most once per interval. A failed activity write must not reject a valid key,
and a revoked key must stay revoked.
"""

from __future__ import annotations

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
from app.security import hash_api_key
from httpx import ASGITransport, AsyncClient
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

BACKEND_DIR = Path(__file__).resolve().parents[1]


def _ensure_db_ready() -> None:
    cfg = Config(str(BACKEND_DIR / "alembic.ini"))
    cfg.set_main_option("script_location", str(BACKEND_DIR / "alembic"))
    try:
        command.upgrade(cfg, "head")
    except Exception as exc:  # pragma: no cover - environment guard
        pytest.skip(f"Postgres unavailable for M10 activity tests: {exc}")


@pytest.fixture(scope="module", autouse=True)
def _migrated_db():
    _ensure_db_ready()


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


async def _account_with_key(db: AsyncSession) -> tuple[str, str, str]:
    user_id = str(uuid.uuid4())
    email = f"m10-activity-{uuid.uuid4().hex[:10]}@example.com"
    await db.execute(
        text("INSERT INTO users (id, email, is_guest, created_at) VALUES (:id, :e, false, now())"),
        {"id": user_id, "e": email},
    )
    secret = "rc_" + uuid.uuid4().hex + uuid.uuid4().hex
    key_id = str(uuid.uuid4())
    await db.execute(
        text(
            "INSERT INTO api_keys (id, user_id, name, prefix, key_hash, created_at) "
            "VALUES (:id, :u, 'test', :p, :h, now())"
        ),
        {"id": key_id, "u": user_id, "p": secret[:8], "h": hash_api_key(secret)},
    )
    await db.commit()
    return user_id, key_id, secret


async def _last_used(db: AsyncSession, key_id: str) -> datetime | None:
    value = await db.scalar(
        text("SELECT last_used_at FROM api_keys WHERE id = :id"), {"id": key_id}
    )
    if value is None:
        return None
    return value if value.tzinfo else value.replace(tzinfo=UTC)


async def _cleanup(db: AsyncSession, user_id: str) -> None:
    await db.execute(text("DELETE FROM users WHERE id = :u"), {"u": user_id})
    await db.commit()


@pytest.mark.asyncio
async def test_first_use_sets_the_timestamp(client, db_session):
    user_id, key_id, secret = await _account_with_key(db_session)
    try:
        assert (await client.get("/api/v1/documents", headers={"X-API-Key": secret})).status_code == 200
        assert await _last_used(db_session, key_id) is not None
    finally:
        await _cleanup(db_session, user_id)


@pytest.mark.asyncio
async def test_repeated_use_inside_the_interval_does_not_write(client, db_session):
    user_id, key_id, secret = await _account_with_key(db_session)
    try:
        assert (await client.get("/api/v1/documents", headers={"X-API-Key": secret})).status_code == 200
        first = await _last_used(db_session, key_id)
        for _ in range(5):
            assert (
                await client.get("/api/v1/documents", headers={"X-API-Key": secret})
            ).status_code == 200
        second = await _last_used(db_session, key_id)
        assert first == second
    finally:
        await _cleanup(db_session, user_id)


@pytest.mark.asyncio
async def test_use_after_the_interval_updates_the_timestamp(client, db_session, monkeypatch):
    monkeypatch.setattr(settings, "api_key_last_used_interval_seconds", 60)
    user_id, key_id, secret = await _account_with_key(db_session)
    try:
        stale = datetime.now(UTC) - timedelta(minutes=10)
        await db_session.execute(
            text("UPDATE api_keys SET last_used_at = :t WHERE id = :id"),
            {"t": stale, "id": key_id},
        )
        await db_session.commit()
        assert (await client.get("/api/v1/documents", headers={"X-API-Key": secret})).status_code == 200
        updated = await _last_used(db_session, key_id)
        assert updated is not None and updated > stale
    finally:
        await _cleanup(db_session, user_id)


@pytest.mark.asyncio
async def test_activity_write_can_be_disabled(client, db_session, monkeypatch):
    monkeypatch.setattr(settings, "api_key_last_used_interval_seconds", 0)
    user_id, key_id, secret = await _account_with_key(db_session)
    try:
        assert (await client.get("/api/v1/documents", headers={"X-API-Key": secret})).status_code == 200
        assert await _last_used(db_session, key_id) is None
    finally:
        await _cleanup(db_session, user_id)


@pytest.mark.asyncio
async def test_failed_activity_write_does_not_reject_a_valid_key(
    client, db_session, monkeypatch
):
    user_id, _key_id, secret = await _account_with_key(db_session)

    import app.deps as deps_module

    async def _boom(*_args, **_kwargs):
        raise RuntimeError("database is read-only")

    monkeypatch.setattr(deps_module, "_touch_last_used", _boom)
    try:
        assert (await client.get("/api/v1/documents", headers={"X-API-Key": secret})).status_code == 200
    finally:
        await _cleanup(db_session, user_id)


@pytest.mark.asyncio
async def test_revoked_key_still_fails_after_a_throttled_window(client, db_session):
    user_id, key_id, secret = await _account_with_key(db_session)
    try:
        assert (await client.get("/api/v1/documents", headers={"X-API-Key": secret})).status_code == 200
        await db_session.execute(text("DELETE FROM api_keys WHERE id = :id"), {"id": key_id})
        await db_session.commit()
        assert (await client.get("/api/v1/documents", headers={"X-API-Key": secret})).status_code == 401
    finally:
        await _cleanup(db_session, user_id)


@pytest.mark.asyncio
async def test_timestamp_never_moves_backward(client, db_session):
    user_id, key_id, secret = await _account_with_key(db_session)
    try:
        future = datetime.now(UTC) + timedelta(hours=1)
        await db_session.execute(
            text("UPDATE api_keys SET last_used_at = :t WHERE id = :id"),
            {"t": future, "id": key_id},
        )
        await db_session.commit()
        assert (await client.get("/api/v1/documents", headers={"X-API-Key": secret})).status_code == 200
        after = await _last_used(db_session, key_id)
        assert after is not None and after >= future
    finally:
        await _cleanup(db_session, user_id)
