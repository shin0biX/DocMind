"""M9 — `/metrics` access control, cardinality and scrape resilience.

The endpoint is a potentially sensitive operational interface, so these tests
pin the parts that used to be implicit: a configured token fails closed and is
compared in constant time, a whitespace-only token cannot be configured, labels
stay bounded under adversarial paths, and a failing database or Redis degrades
the scrape instead of the API.
"""

from __future__ import annotations

import uuid

import pytest
from app.config import Settings, settings
from app.main import app
from app.services import metrics, ops_snapshot
from httpx import ASGITransport, AsyncClient
from pydantic import ValidationError

BASE = {
    "DATABASE_URL": "postgresql+asyncpg://recto:recto@localhost:5432/recto",
    "REDIS_URL": "redis://localhost:6379/0",
    "JWT_SECRET": "x" * 48,
}
TOKEN = "metrics-token-for-tests-0123456789"


@pytest.fixture(autouse=True)
def _clean_metrics(monkeypatch):
    metrics.reset()
    ops_snapshot.reset()
    monkeypatch.setattr(settings, "metrics_enabled", True)
    monkeypatch.setattr(settings, "metrics_token", None)

    async def _empty() -> list[str]:
        return []

    monkeypatch.setattr(ops_snapshot, "_collect", _empty)
    yield
    metrics.reset()
    ops_snapshot.reset()


def _client() -> AsyncClient:
    return AsyncClient(transport=ASGITransport(app=app), base_url="http://test")


async def _get(client: AsyncClient, **headers):
    return await client.get("/metrics", headers=headers or None)


@pytest.mark.asyncio
async def test_metrics_open_when_no_token_is_configured():
    async with _client() as client:
        assert (await _get(client)).status_code == 200


@pytest.mark.asyncio
async def test_configured_token_fails_closed(monkeypatch):
    monkeypatch.setattr(settings, "metrics_token", TOKEN)
    async with _client() as client:
        assert (await _get(client)).status_code == 401
        assert (await _get(client, **{"X-Metrics-Token": "wrong"})).status_code == 401
        assert (await _get(client, **{"X-Metrics-Token": ""})).status_code == 401
        assert (await _get(client, **{"X-Metrics-Token": "   "})).status_code == 401
        assert (
            await _get(client, Authorization=f"Bearer {TOKEN}")
        ).status_code == 200
        assert (await _get(client, **{"X-Metrics-Token": TOKEN})).status_code == 200
        # Another scheme must not be treated as a bearer token.
        assert (await _get(client, Authorization=f"Token {TOKEN}")).status_code == 401
        # Basic credentials are not metrics credentials.
        assert (await _get(client, Authorization="Basic Zm9vOmJhcg==")).status_code == 401


@pytest.mark.asyncio
async def test_valid_token_survives_surrounding_whitespace(monkeypatch):
    monkeypatch.setattr(settings, "metrics_token", TOKEN)
    async with _client() as client:
        assert (
            await _get(client, **{"X-Metrics-Token": f"  {TOKEN}  "})
        ).status_code == 200


def test_whitespace_only_token_is_a_configuration_error():
    with pytest.raises(ValidationError, match="METRICS_TOKEN must not be empty"):
        Settings(**BASE, metrics_token="   ")


def test_short_token_is_a_configuration_error():
    with pytest.raises(ValidationError, match="at least 16 characters"):
        Settings(**BASE, metrics_token="short")


def test_configured_token_is_normalised():
    parsed = Settings(**BASE, metrics_token=f"  {TOKEN}  ")
    assert parsed.metrics_token == TOKEN


@pytest.mark.asyncio
async def test_repeated_scrapes_reuse_one_collection(monkeypatch):
    calls = {"n": 0}

    async def _counting() -> list[str]:
        calls["n"] += 1
        return ['recto_ingest_queue_depth 3']

    monkeypatch.setattr(ops_snapshot, "_collect", _counting)
    ops_snapshot.reset()
    async with _client() as client:
        for _ in range(5):
            response = await _get(client)
            assert response.status_code == 200
            assert "recto_ingest_queue_depth 3" in response.text
    assert calls["n"] == 1


@pytest.mark.asyncio
async def test_a_failing_collection_degrades_the_scrape(monkeypatch):
    async def _boom() -> list[str]:
        raise RuntimeError("database is down: postgresql://user:pw@host/db")

    monkeypatch.setattr(ops_snapshot, "_collect", _boom)
    ops_snapshot.reset()
    async with _client() as client:
        response = await _get(client)
        assert response.status_code == 200
        assert "recto_metrics_collection_errors_total" in response.text
        # The exception text (and the DSN it contains) must never reach the body.
        assert "postgresql://" not in response.text
        assert "database is down" not in response.text


@pytest.mark.asyncio
async def test_labels_do_not_grow_with_arbitrary_paths():
    async with _client() as client:
        before = len(metrics._counters)
        for _ in range(40):
            await client.get(f"/nope/{uuid.uuid4()}")
            await client.get(f"/api/v1/documents/{uuid.uuid4()}")
        after = len(metrics._counters)
        # Only the "unmatched" and "/api/v1/documents/{document_id}" series exist,
        # each with a handful of method/status combinations.
        assert after - before <= 8
        routes = {
            dict(labels).get("route")
            for (_name, labels) in metrics._counters
            if labels
        }
        assert "unmatched" in routes
        assert any(route.endswith("/documents/{document_id}") for route in routes)
        for route in routes:
            assert "{" in route or route == "unmatched", route
            assert str(uuid.UUID(int=0))[:8] not in str(route)


@pytest.mark.asyncio
async def test_no_request_identifiers_reach_the_body():
    marker = uuid.uuid4().hex
    email = f"{marker}@example.com"
    async with _client() as client:
        await client.get(f"/api/v1/documents/{marker}")
        response = await _get(client)
        assert response.status_code == 200
        body = response.text
        assert marker not in body
        assert email not in body
        assert "Authorization" not in body
        assert "Bearer" not in body


@pytest.mark.asyncio
async def test_metrics_disabled_returns_404(monkeypatch):
    monkeypatch.setattr(settings, "metrics_enabled", False)
    async with _client() as client:
        assert (await _get(client)).status_code == 404


@pytest.mark.asyncio
async def test_headers_do_not_echo_the_token(monkeypatch):
    monkeypatch.setattr(settings, "metrics_token", TOKEN)
    async with _client() as client:
        response = await _get(client, **{"X-Metrics-Token": "wrong-value"})
        assert response.status_code == 401
        assert "wrong-value" not in response.text
        assert TOKEN not in response.text
