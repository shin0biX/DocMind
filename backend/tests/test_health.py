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


@pytest.mark.asyncio
async def test_sse_heartbeats_preserves_apply_llm_config_context():
    from app.services.model_config import (
        ACTIVE_LLM_CONFIG,
        RuntimeLLMConfig,
        active_chat_model,
        apply_llm_config,
    )

    cfg = RuntimeLLMConfig(
        provider="openai",
        chat_model="custom-sse-model",
        fast_model="custom-fast-model",
        vision_model="custom-vision-model",
        api_key="sk-test",
    )

    async def context_stream():
        async with apply_llm_config(cfg):
            yield f"1:{active_chat_model()}"
            await asyncio.sleep(0.01)
            yield f"2:{active_chat_model()}"

    async def never_disconnected():
        return False

    out = [c async for c in with_sse_heartbeats(context_stream(), never_disconnected, interval=1.0)]
    assert out == ["1:custom-sse-model", "2:custom-sse-model"]
    assert ACTIVE_LLM_CONFIG.get() is None


@pytest.mark.asyncio
async def test_s3_storage_operations():
    import io

    from app.services.storage import S3Storage

    calls: list[tuple] = []

    class _FakeS3:
        def list_buckets(self):
            calls.append(("list_buckets",))
            return {"Buckets": []}

        def head_bucket(self, Bucket):
            calls.append(("head_bucket", Bucket))

        def put_object(self, Bucket, Key, Body):
            calls.append(("put_object", Bucket, Key, Body))

        def get_object(self, Bucket, Key):
            calls.append(("get_object", Bucket, Key))
            return {"Body": io.BytesIO(b"hello-s3")}

        def delete_object(self, Bucket, Key):
            calls.append(("delete_object", Bucket, Key))

    storage = S3Storage.__new__(S3Storage)
    storage.bucket = "docmind-test"
    storage._client = _FakeS3()

    await storage.check()
    assert await storage.put("u/a.pdf", b"bytes") == "u/a.pdf"
    assert await storage.get("u/a.pdf") == b"hello-s3"
    await storage.delete("u/a.pdf")
    assert [c[0] for c in calls] == [
        "list_buckets", "head_bucket", "put_object", "get_object", "delete_object"
    ]


@pytest.mark.asyncio
async def test_readyz_reports_storage_error_when_unavailable(monkeypatch):
    class _BrokenStorage:
        async def check(self):
            raise RuntimeError("disk offline")

    monkeypatch.setattr("app.main.get_storage", lambda: _BrokenStorage())
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
        res = await c.get("/readyz")
        assert res.status_code == 503
        body = res.json()
        assert body["error"]["code"] == "not_ready"
        assert body["storage"] == "error"


@pytest.mark.asyncio
async def test_unhandled_exception_returns_json_error_shape():
    from app.main import unhandled_exception_handler
    from starlette.requests import Request

    req = Request({"type": "http", "method": "GET", "path": "/boom", "headers": []})
    res = await unhandled_exception_handler(req, RuntimeError("db leaked detail"))
    assert res.status_code == 500
    assert res.body == b'{"error":{"code":"internal_error","message":"Internal server error"}}'