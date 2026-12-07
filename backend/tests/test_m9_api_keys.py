"""M9 — API-key format, legacy acceptance and write throttling.

New keys carry the `rc_` prefix; `dm_` keys issued before M9 keep working during
the transition. Authentication is always the SHA-256 hash lookup — the prefix is
a routing hint that can never authenticate on its own. Key management is
throttled per account and fails open if Redis is unavailable.
"""

from __future__ import annotations

import uuid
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
        pytest.skip(f"Postgres unavailable for M9 API-key tests: {exc}")


def _redis():
    import redis

    return redis.Redis.from_url(settings.redis_url)


def _clear(scopes: tuple[str, ...]) -> None:
    try:
        client = _redis()
        for scope in scopes:
            for key in client.scan_iter(f"rl:{scope}:*"):
                client.delete(key)
        client.close()
    except Exception:
        pass


@pytest.fixture(scope="module", autouse=True)
def _migrated_db():
    _ensure_db_ready()


@pytest.fixture(autouse=True)
def _limits():
    _clear(("api", "apikeys"))
    yield
    _clear(("api", "apikeys"))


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


@pytest_asyncio.fixture
async def account(client):
    email = f"m9-key-{uuid.uuid4().hex[:10]}@example.com"
    password = "pw-m9-api-keys"
    assert (
        await client.post("/api/v1/auth/register", json={"email": email, "password": password})
    ).status_code == 200
    token = (
        await client.post("/api/v1/auth/login", json={"email": email, "password": password})
    ).json()["access_token"]
    yield {"email": email, "headers": {"Authorization": f"Bearer {token}"}}


async def _cleanup(db: AsyncSession, email: str) -> None:
    await db.execute(
        text("DELETE FROM users WHERE email = :e"),
        {"e": email},
    )
    await db.commit()


@pytest.mark.asyncio
async def test_new_keys_use_the_rc_prefix_and_store_only_a_hash(client, db_session, account):
    response = await client.post(
        "/api/v1/api-keys", headers=account["headers"], json={"name": "ci"}
    )
    assert response.status_code == 200
    body = response.json()
    secret = body["secret"]
    assert secret.startswith("rc_")
    assert body["prefix"] == secret[:8] == "rc_" + secret[3:8]
    assert len(secret) > 30

    stored = (
        await db_session.execute(
            text("SELECT key_hash, prefix FROM api_keys WHERE id = :id"), {"id": body["id"]}
        )
    ).one()
    assert stored.key_hash == hash_api_key(secret)
    assert stored.key_hash != secret
    assert "rc_" + secret[3:] not in stored.key_hash
    await _cleanup(db_session, account["email"])


@pytest.mark.asyncio
async def test_new_key_authenticates(client, db_session, account):
    secret = (
        await client.post("/api/v1/api-keys", headers=account["headers"], json={})
    ).json()["secret"]
    response = await client.get("/api/v1/documents", headers={"X-API-Key": secret})
    assert response.status_code == 200
    bearer = await client.get(
        "/api/v1/documents", headers={"Authorization": f"Bearer {secret}"}
    )
    assert bearer.status_code == 200
    await _cleanup(db_session, account["email"])


@pytest.mark.asyncio
async def test_legacy_dm_key_still_authenticates(client, db_session, account):
    user_id = (
        await db_session.execute(
            text("SELECT id FROM users WHERE email = :e"), {"e": account["email"]}
        )
    ).scalar_one()
    legacy = "dm_" + uuid.uuid4().hex + uuid.uuid4().hex
    await db_session.execute(
        text(
            "INSERT INTO api_keys (id, user_id, name, prefix, key_hash, created_at) "
            "VALUES (:id, :u, 'legacy', :p, :h, now())"
        ),
        {
            "id": str(uuid.uuid4()),
            "u": user_id,
            "p": legacy[:8],
            "h": hash_api_key(legacy),
        },
    )
    await db_session.commit()
    assert (
        await client.get("/api/v1/documents", headers={"X-API-Key": legacy})
    ).status_code == 200
    await _cleanup(db_session, account["email"])


@pytest.mark.asyncio
async def test_revoked_key_stops_working(client, db_session, account):
    created = (
        await client.post("/api/v1/api-keys", headers=account["headers"], json={})
    ).json()
    assert (
        await client.get("/api/v1/documents", headers={"X-API-Key": created["secret"]})
    ).status_code == 200
    deleted = await client.delete(
        f"/api/v1/api-keys/{created['id']}", headers=account["headers"]
    )
    assert deleted.status_code == 200
    assert (
        await client.get("/api/v1/documents", headers={"X-API-Key": created["secret"]})
    ).status_code == 401
    await _cleanup(db_session, account["email"])


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "credential",
    [
        "rc_deadbeefdeadbeefdeadbeef",
        "dm_deadbeefdeadbeefdeadbeef",
        "rc_",
        "dm_",
        "xx_" + "z" * 40,
        "rc_ ",
        "not-a-key",
    ],
)
async def test_malformed_or_unknown_keys_are_rejected(client, credential):
    response = await client.get("/api/v1/documents", headers={"X-API-Key": credential})
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "unauthorized"


@pytest.mark.asyncio
async def test_a_wrong_prefix_is_not_a_credential_type(client, db_session, account):
    """A JWT whose text starts with an unrecognised prefix must not fall through."""
    response = await client.get(
        "/api/v1/documents", headers={"Authorization": f"Bearer zz_{uuid.uuid4().hex}"}
    )
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "unauthorized"
    await _cleanup(db_session, account["email"])


@pytest.mark.asyncio
async def test_prefix_collisions_do_not_authenticate_each_other(client, db_session, account):
    """Two keys may share the first 8 characters; only the hash decides."""
    user_id = (
        await db_session.execute(
            text("SELECT id FROM users WHERE email = :e"), {"e": account["email"]}
        )
    ).scalar_one()
    shared = "rc_shared"
    first, second = "rc_shared-alpha-secret-111111", "rc_shared-beta-secret-222222"
    for secret in (first, second):
        await db_session.execute(
            text(
                "INSERT INTO api_keys (id, user_id, name, prefix, key_hash, created_at) "
                "VALUES (:id, :u, 'dup', :p, :h, now())"
            ),
            {
                "id": str(uuid.uuid4()),
                "u": user_id,
                "p": shared,
                "h": hash_api_key(secret),
            },
        )
    await db_session.commit()
    for secret in (first, second):
        assert (
            await client.get("/api/v1/documents", headers={"X-API-Key": secret})
        ).status_code == 200
    assert (
        await client.get("/api/v1/documents", headers={"X-API-Key": "rc_shared-gamma"})
    ).status_code == 401
    await _cleanup(db_session, account["email"])


@pytest.mark.asyncio
async def test_key_management_is_throttled_per_account(client, db_session, account, monkeypatch):
    monkeypatch.setattr(settings, "api_key_management_per_min", 3)
    statuses = []
    for _ in range(4):
        response = await client.post("/api/v1/api-keys", headers=account["headers"], json={})
        statuses.append(response.status_code)
    assert statuses[:3] == [200, 200, 200]
    assert statuses[3] == 429
    limited = await client.post("/api/v1/api-keys", headers=account["headers"], json={})
    assert limited.json()["error"]["code"] == "rate_limited"
    assert limited.headers.get("Retry-After") == "60"
    await _cleanup(db_session, account["email"])


@pytest.mark.asyncio
async def test_listing_is_not_throttled(client, db_session, account, monkeypatch):
    monkeypatch.setattr(settings, "api_key_management_per_min", 2)
    for _ in range(2):
        assert (
            await client.post("/api/v1/api-keys", headers=account["headers"], json={})
        ).status_code == 200
    for _ in range(5):
        assert (await client.get("/api/v1/api-keys", headers=account["headers"])).status_code == 200
    # ...but the next mutation is refused.
    assert (
        await client.post("/api/v1/api-keys", headers=account["headers"], json={})
    ).status_code == 429
    await _cleanup(db_session, account["email"])


@pytest.mark.asyncio
async def test_limiter_fails_open_when_redis_is_broken(client, db_session, account, monkeypatch):
    class _Broken:
        async def get(self, *_a, **_k):
            raise ConnectionError("redis down")

        async def set(self, *_a, **_k):
            raise ConnectionError("redis down")

        async def incr(self, *_a, **_k):
            raise ConnectionError("redis down")

        def pipeline(self, **_k):
            raise ConnectionError("redis down")

    monkeypatch.setattr("app.services.ratelimit._shared_redis", lambda _dsn: _Broken())
    response = await client.post("/api/v1/api-keys", headers=account["headers"], json={})
    assert response.status_code == 200
    await _cleanup(db_session, account["email"])


@pytest.mark.asyncio
async def test_spoofed_forwarded_address_does_not_reset_the_account_bucket(
    client, db_session, account, monkeypatch
):
    monkeypatch.setattr(settings, "api_key_management_per_min", 2)
    spoofed = {"X-Forwarded-For": "203.0.113.9"}
    assert (
        await client.post("/api/v1/api-keys", headers={**account["headers"], **spoofed}, json={})
    ).status_code == 200
    assert (
        await client.post("/api/v1/api-keys", headers={**account["headers"], **spoofed}, json={})
    ).status_code == 200
    assert (
        await client.post(
            "/api/v1/api-keys",
            headers={**account["headers"], "X-Forwarded-For": "198.51.100.7"},
            json={},
        )
    ).status_code == 429
    await _cleanup(db_session, account["email"])
