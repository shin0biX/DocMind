import asyncio

import pytest
from app.main import app
from app.routers.chat import with_sse_heartbeats
from httpx import ASGITransport, AsyncClient


@pytest.mark.asyncio
async def test_healthz():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
        r = await c.get("/healthz")
        assert r.status_code == 200
        assert r.json()["status"] == "ok"


@pytest.mark.asyncio
async def test_sse_heartbeats_and_disconnect():
    cancelled = False

    async def slow_stream():
        nonlocal cancelled
        try:
            await asyncio.sleep(0.05)
            yield "event: token\ndata: {}\n\n"
            await asyncio.sleep(1.0)
            yield "event: done\ndata: {}\n\n"
        except asyncio.CancelledError:
            cancelled = True
            raise

    disconnected = False

    async def is_disconnected():
        return disconnected

    chunks = []
    async for chunk in with_sse_heartbeats(slow_stream(), is_disconnected, interval=0.015):
        chunks.append(chunk)
        if chunk.startswith("event: token"):
            disconnected = True

    assert ": heartbeat\n\n" in chunks
    assert "event: token\ndata: {}\n\n" in chunks
    assert "event: done\ndata: {}\n\n" not in chunks
    assert cancelled is True