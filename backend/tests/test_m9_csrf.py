"""M9 — CSRF protection for cookie-authenticated refresh and logout.

The refresh cookie is httpOnly and sent automatically, so refresh is protected by
a double-submit token plus an Origin allow-list. These tests cover the legitimate
browser flow (including guests and rotation) and the attack shapes: missing token,
wrong token, and a foreign Origin.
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
from httpx import ASGITransport, AsyncClient
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

BACKEND_DIR = Path(__file__).resolve().parents[1]
ALLOWED_ORIGIN = "http://localhost:5173"
EVIL_ORIGIN = "https://evil.example"


def _ensure_db_ready() -> None:
    cfg = Config(str(BACKEND_DIR / "alembic.ini"))
    cfg.set_main_option("script_location", str(BACKEND_DIR / "alembic"))
    try:
        command.upgrade(cfg, "head")
    except Exception as exc:  # pragma: no cover - environment guard
        pytest.skip(f"Postgres unavailable for M9 CSRF tests: {exc}")


def _clear_limits() -> None:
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
    _clear_limits()
    yield
    _clear_limits()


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


async def _login(client: AsyncClient, email: str, password: str = "pw-m9-csrf") -> None:
    assert (
        await client.post("/api/v1/auth/register", json={"email": email, "password": password})
    ).status_code == 200
    assert (
        await client.post("/api/v1/auth/login", json={"email": email, "password": password})
    ).status_code == 200


def _csrf(client: AsyncClient) -> str:
    value = client.cookies.get("csrf_token")
    assert value, "login must issue a CSRF cookie"
    return value


async def _cleanup(db: AsyncSession, email: str) -> None:
    await db.execute(text("DELETE FROM users WHERE email = :e"), {"e": email})
    await db.commit()


@pytest.mark.asyncio
async def test_refresh_succeeds_with_cookie_and_matching_header(client, db_session):
    email = f"m9-csrf-{uuid.uuid4().hex[:10]}@example.com"
    await _login(client, email)
    token = _csrf(client)
    response = await client.post(
        "/api/v1/auth/refresh",
        headers={"X-CSRF-Token": token, "Origin": ALLOWED_ORIGIN},
    )
    assert response.status_code == 200
    assert response.json()["access_token"]
    rotated = _csrf(client)
    assert (
        await client.post(
            "/api/v1/auth/logout", headers={"X-CSRF-Token": rotated, "Origin": ALLOWED_ORIGIN}
        )
    ).status_code == 200
    # Logout with no session left is idempotent and needs no token.
    assert (await client.post("/api/v1/auth/logout")).status_code == 200
    await _cleanup(db_session, email)


@pytest.mark.asyncio
async def test_refresh_without_a_header_is_rejected(client, db_session):
    email = f"m9-csrf-{uuid.uuid4().hex[:10]}@example.com"
    await _login(client, email)
    response = await client.post("/api/v1/auth/refresh")
    assert response.status_code == 403
    assert response.json()["error"]["code"] == "csrf_failed"
    # The refresh cookie is still present: rejection is not a logout.
    assert client.cookies.get("refresh_token")
    await _cleanup(db_session, email)


@pytest.mark.asyncio
@pytest.mark.parametrize("header", ["", "wrong-token", "  ", "x" * 64])
async def test_refresh_with_an_invalid_header_is_rejected(client, db_session, header):
    email = f"m9-csrf-{uuid.uuid4().hex[:10]}@example.com"
    await _login(client, email)
    response = await client.post("/api/v1/auth/refresh", headers={"X-CSRF-Token": header})
    assert response.status_code == 403
    assert response.json()["error"]["code"] == "csrf_failed"
    await _cleanup(db_session, email)


@pytest.mark.asyncio
async def test_foreign_origin_is_rejected_even_with_a_valid_token(client, db_session):
    email = f"m9-csrf-{uuid.uuid4().hex[:10]}@example.com"
    await _login(client, email)
    response = await client.post(
        "/api/v1/auth/refresh",
        headers={"X-CSRF-Token": _csrf(client), "Origin": EVIL_ORIGIN},
    )
    assert response.status_code == 403
    assert response.json()["error"]["code"] == "forbidden_origin"
    await _cleanup(db_session, email)


@pytest.mark.asyncio
async def test_a_request_without_origin_still_needs_the_token(client, db_session):
    email = f"m9-csrf-{uuid.uuid4().hex[:10]}@example.com"
    await _login(client, email)
    assert (await client.post("/api/v1/auth/refresh")).status_code == 403
    assert (
        await client.post("/api/v1/auth/refresh", headers={"X-CSRF-Token": _csrf(client)})
    ).status_code == 200
    await _cleanup(db_session, email)


@pytest.mark.asyncio
async def test_csrf_token_rotates_on_each_refresh(client, db_session):
    email = f"m9-csrf-{uuid.uuid4().hex[:10]}@example.com"
    await _login(client, email)
    first = _csrf(client)
    assert (
        await client.post("/api/v1/auth/refresh", headers={"X-CSRF-Token": first})
    ).status_code == 200
    second = _csrf(client)
    assert second and second != first
    stale = await client.post("/api/v1/auth/refresh", headers={"X-CSRF-Token": first})
    assert stale.status_code == 403
    await _cleanup(db_session, email)


@pytest.mark.asyncio
async def test_guest_refresh_requires_and_accepts_csrf(client):
    assert (await client.post("/api/v1/auth/guest")).status_code == 200
    assert (await client.post("/api/v1/auth/refresh")).status_code == 403
    response = await client.post(
        "/api/v1/auth/refresh",
        headers={"X-CSRF-Token": _csrf(client), "Origin": ALLOWED_ORIGIN},
    )
    assert response.status_code == 200
    token = response.json()["access_token"]
    assert (
        await client.get("/api/v1/documents", headers={"Authorization": f"Bearer {token}"})
    ).status_code == 200


@pytest.mark.asyncio
async def test_expired_guest_still_cannot_refresh(client, db_session):
    assert (await client.post("/api/v1/auth/guest")).status_code == 200
    guest_id = (
        await db_session.execute(
            text("SELECT id FROM users WHERE is_guest = true ORDER BY created_at DESC LIMIT 1")
        )
    ).scalar_one()
    await db_session.execute(
        text("UPDATE users SET expires_at = :past WHERE id = :id"),
        {"past": datetime.now(UTC) - timedelta(hours=1), "id": guest_id},
    )
    await db_session.commit()
    response = await client.post(
        "/api/v1/auth/refresh",
        headers={"X-CSRF-Token": _csrf(client), "Origin": ALLOWED_ORIGIN},
    )
    assert response.status_code == 401
    await db_session.execute(text("DELETE FROM users WHERE id = :id"), {"id": guest_id})
    await db_session.commit()


@pytest.mark.asyncio
async def test_logout_requires_csrf_when_a_session_exists(client, db_session):
    email = f"m9-csrf-{uuid.uuid4().hex[:10]}@example.com"
    await _login(client, email)
    blocked = await client.post("/api/v1/auth/logout")
    assert blocked.status_code == 403
    assert client.cookies.get("refresh_token"), "a rejected logout must not end the session"
    allowed = await client.post("/api/v1/auth/logout", headers={"X-CSRF-Token": _csrf(client)})
    assert allowed.status_code == 200
    assert client.cookies.get("refresh_token") in (None, "")
    await _cleanup(db_session, email)


@pytest.mark.asyncio
async def test_api_key_authentication_is_unaffected(client, db_session):
    email = f"m9-csrf-{uuid.uuid4().hex[:10]}@example.com"
    await _login(client, email)
    bearer = (
        await client.post("/api/v1/auth/refresh", headers={"X-CSRF-Token": _csrf(client)})
    ).json()["access_token"]
    secret = (
        await client.post(
            "/api/v1/api-keys", headers={"Authorization": f"Bearer {bearer}"}, json={}
        )
    ).json()["secret"]
    assert (await client.get("/api/v1/documents", headers={"X-API-Key": secret})).status_code == 200
    await _cleanup(db_session, email)


@pytest.mark.asyncio
async def test_cors_does_not_echo_a_foreign_origin(client):
    response = await client.options(
        "/api/v1/auth/refresh",
        headers={
            "Origin": EVIL_ORIGIN,
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "x-csrf-token",
        },
    )
    assert response.headers.get("access-control-allow-origin") != EVIL_ORIGIN
