"""M8 — operations, readiness, proxy identity and configuration hardening.

Covers findings M8-02 (rate-limit identity behind the proxy), M8-03 (readiness
semantics + worker liveness), M8-04 (`/metrics`), M8-06 (lock registry growth)
and M8-07 (production configuration validation).

These are unit/API tests: no worker process, no Docker. Every dependency the
readiness probe consults is stubbed, so the result does not depend on what this
machine happens to have running.
"""

from __future__ import annotations

import asyncio

import pytest
from app.config import Settings
from app.main import _worker_status, app, client_ip
from app.services import metrics
from httpx import ASGITransport, AsyncClient
from pydantic import ValidationError
from starlette.requests import Request

BASE = {
    "DATABASE_URL": "postgresql+asyncpg://recto:recto@localhost:5432/recto",
    "REDIS_URL": "redis://localhost:6379/0",
    "JWT_SECRET": "x" * 48,
}


def _request(peer: str, forwarded: str | None = None) -> Request:
    headers = []
    if forwarded is not None:
        headers.append((b"x-forwarded-for", forwarded.encode()))
    return Request(
        {
            "type": "http",
            "method": "GET",
            "path": "/",
            "headers": headers,
            "client": (peer, 12345),
            "query_string": b"",
            "server": ("test", 80),
            "scheme": "http",
        }
    )


# --- M8-07: production configuration --------------------------------------


def test_production_rejects_debug():
    with pytest.raises(ValidationError, match="DEBUG must be false"):
        Settings(**BASE, environment="production", debug=True, cookie_secure=True)


def test_production_rejects_insecure_cookie():
    with pytest.raises(ValidationError, match="COOKIE_SECURE must be true"):
        Settings(**BASE, environment="production", cookie_secure=False)


def test_production_rejects_empty_cors():
    with pytest.raises(ValidationError, match="CORS_ORIGINS must list"):
        Settings(**BASE, environment="production", cookie_secure=True, cors_origins=" , ")


def test_production_rejects_wildcard_cors():
    with pytest.raises(ValidationError, match=r"cannot contain '\*'"):
        Settings(
            **BASE,
            environment="production",
            cookie_secure=True,
            cors_origins="https://recto.example,*",
        )


def test_safe_production_config_constructs():
    settings = Settings(
        **BASE,
        environment="production",
        cookie_secure=True,
        cors_origins="https://recto.example",
    )
    assert settings.environment == "production"
    assert settings.document_processing_stale_seconds == 900


# --- M8-02: client address behind a proxy ---------------------------------


def test_untrusted_peer_cannot_spoof_forwarded_for(monkeypatch):
    from app import main

    monkeypatch.setattr(main.settings, "trusted_proxy_cidrs", "127.0.0.1/32")
    assert client_ip(_request("203.0.113.9", "10.9.9.9")) == "203.0.113.9"


def test_trusted_proxy_unwraps_forwarded_for(monkeypatch):
    from app import main

    monkeypatch.setattr(main.settings, "trusted_proxy_cidrs", "127.0.0.1/32,172.16.0.0/12")
    assert client_ip(_request("172.18.0.5", "203.0.113.9")) == "203.0.113.9"


def test_spoofed_leading_entry_is_ignored(monkeypatch):
    from app import main

    monkeypatch.setattr(main.settings, "trusted_proxy_cidrs", "127.0.0.1/32,172.16.0.0/12")
    # Client sent its own XFF; nginx appended the address it actually saw.
    request = _request("172.18.0.5", "1.2.3.4, 203.0.113.9")
    assert client_ip(request) == "203.0.113.9"


def test_chained_trusted_proxies_are_skipped(monkeypatch):
    from app import main

    monkeypatch.setattr(main.settings, "trusted_proxy_cidrs", "10.0.0.0/8")
    request = _request("10.0.0.2", "198.51.100.7,10.0.0.3,10.0.0.2")
    assert client_ip(request) == "198.51.100.7"


# --- M8-03: readiness semantics -------------------------------------------


class _FakeSession:
    async def __aenter__(self):
        return self

    async def __aexit__(self, *_exc):
        return False

    async def execute(self, *_args, **_kwargs):
        return None

    async def scalar(self, *_args, **_kwargs):
        return 0


class _OkStorage:
    async def check(self):
        return None


class _BrokenStorage:
    async def check(self):
        raise RuntimeError("disk offline")


class _Redis:
    def __init__(self, *, ping_ok: bool = True, heartbeat: str | None = None):
        self.ping_ok = ping_ok
        self.heartbeat = heartbeat

    async def ping(self):
        if not self.ping_ok:
            raise ConnectionError("redis down")
        return True

    async def get(self, _key):
        return self.heartbeat

    async def zcard(self, _key):
        return 0


def _readyz_stubs(monkeypatch, *, redis_client, storage=None):
    from app import main

    monkeypatch.setattr(main, "SessionLocal", lambda: _FakeSession())
    monkeypatch.setattr(main, "shared_redis", lambda: redis_client)
    monkeypatch.setattr(main, "get_storage", lambda: storage or _OkStorage())


@pytest.mark.asyncio
async def test_readyz_degraded_when_redis_is_down(monkeypatch):
    import time

    _readyz_stubs(monkeypatch, redis_client=_Redis(ping_ok=False))
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
        res = await c.get("/readyz")
        assert res.status_code == 200
        body = res.json()
        assert body["status"] == "degraded"
        assert body["redis"] == "error"
        assert body["postgres"] == "ok"

        strict = await c.get("/readyz?strict=1")
        assert strict.status_code == 503

    # A fresh heartbeat means the worker is alive.
    fresh = _Redis(heartbeat=str(time.time()))
    _readyz_stubs(monkeypatch, redis_client=fresh)
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
        body = (await c.get("/readyz")).json()
        assert body["status"] == "ready"
        assert body["worker"] == "ok"


@pytest.mark.asyncio
async def test_readyz_reports_stale_worker(monkeypatch):
    _readyz_stubs(monkeypatch, redis_client=_Redis(heartbeat="1.0"))
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
        res = await c.get("/readyz")
        assert res.status_code == 200
        assert res.json()["worker"] == "stale"
        assert (await c.get("/readyz?strict=1")).status_code == 503


@pytest.mark.asyncio
async def test_readyz_hard_failure_stays_503(monkeypatch):
    _readyz_stubs(monkeypatch, redis_client=_Redis(), storage=_BrokenStorage())
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
        res = await c.get("/readyz")
        assert res.status_code == 503
        assert res.json()["error"]["code"] == "not_ready"
        assert res.json()["storage"] == "error"


@pytest.mark.asyncio
async def test_worker_status_unknown_without_redis():
    assert await _worker_status(None) == ("unknown", None)


@pytest.mark.asyncio
async def test_healthz_never_consults_dependencies(monkeypatch):
    from app import main

    def _explode(*_a, **_k):
        raise AssertionError("healthz must not touch dependencies")

    monkeypatch.setattr(main, "SessionLocal", _explode)
    monkeypatch.setattr(main, "shared_redis", _explode)
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
        res = await c.get("/healthz")
        assert res.status_code == 200


# --- M8-04: metrics -------------------------------------------------------


@pytest.mark.asyncio
async def test_metrics_reports_requests_latency_and_bounded_labels(monkeypatch):
    from app import main

    monkeypatch.setattr(main.settings, "metrics_enabled", True)
    monkeypatch.setattr(main.settings, "metrics_token", None)
    metrics.reset()

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
        assert (await c.get("/healthz")).status_code == 200
        assert (await c.get("/definitely-not-a-route")).status_code in {404, 405}
        body = (await c.get("/metrics")).text

    assert 'recto_http_requests_total{method="GET",route="/healthz",status="2xx"}' in body
    assert "recto_http_request_duration_seconds_bucket" in body
    assert 'route="unmatched"' in body
    assert "recto_http_requests_in_flight" in body
    # Raw paths never become labels, and tenant identifiers never appear.
    assert "/definitely-not-a-route" not in body


@pytest.mark.asyncio
async def test_metrics_token_gate(monkeypatch):
    from app import main

    monkeypatch.setattr(main.settings, "metrics_enabled", True)
    monkeypatch.setattr(main.settings, "metrics_token", "scrape-secret")
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
        assert (await c.get("/metrics")).status_code == 401
        ok = await c.get("/metrics", headers={"X-Metrics-Token": "scrape-secret"})
        assert ok.status_code == 200
        bearer = await c.get("/metrics", headers={"Authorization": "Bearer scrape-secret"})
        assert bearer.status_code == 200

    monkeypatch.setattr(main.settings, "metrics_enabled", False)
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
        assert (await c.get("/metrics")).status_code == 404


# --- M8-06: preview lock registry ----------------------------------------


def test_preview_lock_registry_does_not_grow():
    import weakref

    from app.routers import documents

    lock = asyncio.Lock()
    reference = weakref.ref(lock)
    documents._PREVIEW_LOCKS["doc-under-test"] = lock
    assert "doc-under-test" in documents._PREVIEW_LOCKS
    del lock
    # The registry holds a weak reference, so the entry disappears as soon as
    # the last request's lock goes out of scope (no gc.collect() needed).
    assert reference() is None
    assert "doc-under-test" not in documents._PREVIEW_LOCKS


# --- metrics helpers ------------------------------------------------------


def test_metrics_histogram_is_cumulative_and_escapes_labels():
    metrics.reset()
    metrics.observe("recto_test_seconds", 0.02, route='/a"b')
    metrics.inc("recto_test_total", route='/a"b')
    body = metrics.render()
    assert 'route="/a\\"b"' in body
    assert 'recto_test_seconds_bucket{route="/a\\"b",le="0.01"} 0' in body
    assert 'recto_test_seconds_bucket{route="/a\\"b",le="0.025"} 1' in body
    assert 'recto_test_seconds_bucket{route="/a\\"b",le="+Inf"} 1' in body
    assert 'recto_test_seconds_count{route="/a\\"b"} 1' in body
    metrics.reset()
