from __future__ import annotations

import json
import uuid
from pathlib import Path

import pytest
import pytest_asyncio
from alembic import command
from alembic.config import Config
from app.config import settings
from app.db import get_db
from app.main import app
from app.models import Chunk, Conversation, DocPage, Document, Message, UsageLedger, User
from app.security import decode_token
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
    except Exception as exc:
        pytest.skip(f"Postgres unavailable for API integration tests: {exc}")


def _clear_test_rate_limits() -> None:
    try:
        import redis

        r = redis.Redis.from_url(settings.redis_url)
        for key in r.scan_iter("rl:api:*"):
            r.delete(key)
        r.close()
    except Exception:
        pass


@pytest.fixture(scope="module", autouse=True)
def _migrated_db():
    _ensure_db_ready()
    _clear_test_rate_limits()
    yield
    _clear_test_rate_limits()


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


def _parse_sse(raw: str) -> list[tuple[str, dict]]:
    events: list[tuple[str, dict]] = []
    event_name = "message"
    for line in raw.splitlines():
        if line.startswith("event:"):
            event_name = line.split(":", 1)[1].strip()
        elif line.startswith("data:"):
            events.append((event_name, json.loads(line.split(":", 1)[1].strip())))
    return events


@pytest.mark.asyncio
async def test_auth_refresh_and_api_key_flow(client: AsyncClient, db_session: AsyncSession):
    email = f"u-{uuid.uuid4().hex[:8]}@example.com"
    reg = await client.post("/api/v1/auth/register", json={"email": email, "password": "pw"})
    assert reg.status_code == 200
    user_id = reg.json()["id"]

    try:
        dup = await client.post("/api/v1/auth/register", json={"email": email, "password": "pw"})
        assert dup.status_code == 409

        login = await client.post("/api/v1/auth/login", json={"email": email, "password": "pw"})
        assert login.status_code == 200
        token = login.json()["access_token"]
        assert decode_token(token)["sub"] == user_id

        refreshed = await client.post(
            "/api/v1/auth/refresh",
            headers={"X-CSRF-Token": client.cookies.get("csrf_token") or ""},
        )
        assert refreshed.status_code == 200
        assert decode_token(refreshed.json()["access_token"])["sub"] == user_id

        key_res = await client.post(
            "/api/v1/api-keys",
            headers={"Authorization": f"Bearer {token}"},
            json={"name": "cli"},
        )
        assert key_res.status_code == 200
        key_id = key_res.json()["id"]
        secret = key_res.json()["secret"]
        assert secret.startswith("rc_")

        by_x_header = await client.get("/api/v1/usage", headers={"X-API-Key": secret})
        assert by_x_header.status_code == 200

        by_bearer = await client.get(
            "/api/v1/usage", headers={"Authorization": f"Bearer {secret}"}
        )
        assert by_bearer.status_code == 200

        bad_key = await client.get("/api/v1/usage", headers={"X-API-Key": "dm_invalid"})
        assert bad_key.status_code == 401

        deleted = await client.delete(
            f"/api/v1/api-keys/{key_id}", headers={"Authorization": f"Bearer {token}"}
        )
        assert deleted.status_code == 200

        revoked = await client.get("/api/v1/usage", headers={"X-API-Key": secret})
        assert revoked.status_code == 401
    finally:
        await db_session.execute(text("DELETE FROM api_keys WHERE user_id = :u"), {"u": user_id})
        await db_session.execute(text("DELETE FROM users WHERE id = :u"), {"u": user_id})
        await db_session.commit()


@pytest.mark.asyncio
async def test_tenancy_isolation_returns_404(client: AsyncClient, db_session: AsyncSession):
    g1 = await client.post("/api/v1/auth/guest")
    t1 = g1.json()["access_token"]
    u1 = decode_token(t1)["sub"]

    g2 = await client.post("/api/v1/auth/guest")
    t2 = g2.json()["access_token"]
    u2 = decode_token(t2)["sub"]

    doc_id = str(uuid.uuid4())
    conv_id = str(uuid.uuid4())
    try:
        db_session.add(Document(
            id=doc_id, user_id=u1, name="secret.txt", mime_type="text/plain",
            size_bytes=20, file_hash=uuid.uuid4().hex, storage_key=f"test/{doc_id}.txt",
            status="ready", page_count=1, chunk_count=1, is_demo=False,
        ))
        db_session.add(DocPage(
            id=str(uuid.uuid4()), document_id=doc_id, page_no=1,
            text="Confidential salary $500000", char_count=27, is_scanned=False,
        ))
        db_session.add(Conversation(id=conv_id, user_id=u1, title="Secret chat"))
        db_session.add(Message(id=str(uuid.uuid4()), conversation_id=conv_id, role="user", content="hi"))
        await db_session.commit()

        h2 = {"Authorization": f"Bearer {t2}"}
        assert (await client.get(f"/api/v1/documents/{doc_id}", headers=h2)).status_code == 404
        assert (await client.get(f"/api/v1/documents/{doc_id}/file", headers=h2)).status_code == 404
        assert (await client.get(f"/api/v1/documents/{doc_id}/pages", headers=h2)).status_code == 404
        assert (await client.get(f"/api/v1/documents/{doc_id}/events", headers=h2)).status_code == 404
        assert (await client.delete(f"/api/v1/documents/{doc_id}", headers=h2)).status_code == 404
        assert (
            await client.post(f"/api/v1/documents/{doc_id}/summarize", headers=h2, json={})
        ).status_code == 404
        assert (
            await client.post(f"/api/v1/documents/{doc_id}/extract", headers=h2, json={"preset": "invoice"})
        ).status_code == 404
        assert (
            await client.post("/api/v1/chat", headers=h2, json={"document_ids": [doc_id], "question": "salary?"})
        ).status_code == 404
        assert (await client.get(f"/api/v1/conversations/{conv_id}/messages", headers=h2)).status_code == 404
        assert (await client.get(f"/api/v1/conversations/{conv_id}/export", headers=h2)).status_code == 404
        assert (await client.delete(f"/api/v1/conversations/{conv_id}", headers=h2)).status_code == 404

        h1 = {"Authorization": f"Bearer {t1}"}
        msgs = await client.get(f"/api/v1/conversations/{conv_id}/messages", headers=h1)
        assert msgs.status_code == 200
        assert len(msgs.json()) == 1

        # Creating a conversation referencing another user's document must return 404.
        bad_conv = await client.post(
            "/api/v1/conversations",
            headers=h2,
            json={"title": "Stolen ref", "document_ids": [doc_id]},
        )
        assert bad_conv.status_code == 404
    finally:
        await db_session.execute(text("DELETE FROM documents WHERE id = :d"), {"d": doc_id})
        await db_session.execute(text("DELETE FROM conversations WHERE id = :c"), {"c": conv_id})
        await db_session.execute(text("DELETE FROM users WHERE id IN (:a, :b)"), {"a": u1, "b": u2})
        await db_session.commit()


@pytest.mark.asyncio
async def test_upload_validation_and_dedup(
    client: AsyncClient, db_session: AsyncSession, monkeypatch, tmp_path
):
    enqueued: list[str] = []

    class _FakePool:
        async def enqueue_job(self, name: str, doc_id: str):
            enqueued.append(f"{name}:{doc_id}")

    async def _fake_create_pool(_settings):
        return _FakePool()

    monkeypatch.setattr("app.routers.documents.create_pool", _fake_create_pool)
    monkeypatch.setattr(settings, "storage_local_path", str(tmp_path))

    guest = await client.post("/api/v1/auth/guest")
    token = guest.json()["access_token"]
    user_id = decode_token(token)["sub"]
    headers = {"Authorization": f"Bearer {token}"}

    try:
        mismatch = await client.post(
            "/api/v1/documents",
            headers=headers,
            files={"files": ("fake.pdf", b"plain text pretending to be pdf", "application/pdf")},
        )
        assert mismatch.status_code == 415

        bad_bytes = await client.post(
            "/api/v1/documents",
            headers=headers,
            files={"files": ("bad.txt", b"\xff\xfe\x00\x01", "application/octet-stream")},
        )
        assert bad_bytes.status_code == 415

        payload = b"Invoice INV-99 total is $420.00."
        up1 = await client.post(
            "/api/v1/documents",
            headers=headers,
            files={"files": ("note.txt", payload, "text/plain")},
        )
        assert up1.status_code == 200
        doc_id = up1.json()[0]["id"]

        up2 = await client.post(
            "/api/v1/documents",
            headers=headers,
            files={"files": ("note.txt", payload, "text/plain")},
        )
        assert up2.status_code == 200
        assert up2.json()[0]["id"] == doc_id
        assert len(enqueued) == 1
    finally:
        await db_session.execute(text("DELETE FROM documents WHERE user_id = :u"), {"u": user_id})
        await db_session.execute(text("DELETE FROM users WHERE id = :u"), {"u": user_id})
        await db_session.commit()


@pytest.mark.asyncio
async def test_budget_cap_and_chat_sse_order(
    client: AsyncClient, db_session: AsyncSession, monkeypatch
):
    monkeypatch.setattr(settings, "llm_provider", "fake")
    monkeypatch.setattr(settings, "embedding_provider", "fake")

    guest = await client.post("/api/v1/auth/guest")
    token = guest.json()["access_token"]
    user_id = decode_token(token)["sub"]
    headers = {"Authorization": f"Bearer {token}"}

    doc_id = str(uuid.uuid4())
    chunk_id = str(uuid.uuid4())
    try:
        user = await db_session.get(User, user_id)
        assert user is not None and user.is_guest

        db_session.add(Document(
            id=doc_id, user_id=user_id, name="invoice.txt", mime_type="text/plain",
            size_bytes=50, file_hash=uuid.uuid4().hex, storage_key=f"test/{doc_id}.txt",
            status="ready", page_count=1, chunk_count=1, is_demo=False,
        ))
        db_session.add(DocPage(
            id=str(uuid.uuid4()), document_id=doc_id, page_no=1,
            text="ACME Supplies invoice total is $10,355.00.", char_count=41, is_scanned=False,
        ))
        db_session.add(Chunk(
            id=chunk_id, document_id=doc_id, user_id=user_id, ordinal=0,
            text="ACME Supplies invoice total is $10,355.00.", token_count=10,
            section_title="Summary", page_start=1, page_end=1, char_start=0, char_end=41,
            bboxes=[{"page": 1, "x0": 0.1, "y0": 0.1, "x1": 0.8, "y1": 0.2}],
            embedding=[0.0] * settings.embedding_dim,
        ))
        await db_session.commit()

        res = await client.post(
            "/api/v1/chat",
            headers=headers,
            json={"document_ids": [doc_id], "question": "What is the ACME Supplies invoice total?"},
        )
        assert res.status_code == 200
        events = _parse_sse(res.text)
        names = [name for name, _ in events]
        assert names[0] == "conversation"
        for required in ("status", "heat", "sources", "token", "citations", "usage", "done"):
            assert required in names
        assert names.index("sources") < names.index("token") < names.index("citations") < names.index("done")
        citations_payload = dict(events)["citations"]
        assert citations_payload["citations"][0]["chunk_id"] == chunk_id
        assert citations_payload["citations"][0]["verified"] is True
        assert len(citations_payload["claims"]) >= 1
        assert dict(events)["done"]["ok"] is True

        # Abstain on unmatched query
        abstain_res = await client.post(
            "/api/v1/chat",
            headers=headers,
            json={"document_ids": [doc_id], "question": "xyzzy quantum unicorn"},
        )
        assert abstain_res.status_code == 200
        abstain_events = dict(_parse_sse(abstain_res.text))
        assert abstain_events["done"].get("abstained") is True

        # Exceed guest daily spend cap
        db_session.add(UsageLedger(
            id=str(uuid.uuid4()), user_id=user_id, kind="chat", model="fake",
            prompt_tokens=100, completion_tokens=50, cost_usd=settings.guest_daily_cost_cap_usd,
        ))
        await db_session.commit()

        usage_res = await client.get("/api/v1/usage", headers=headers)
        assert usage_res.status_code == 200
        assert usage_res.json()["today_usd"] >= settings.guest_daily_cost_cap_usd
        assert usage_res.json()["daily_cap_usd"] == settings.guest_daily_cost_cap_usd
        assert usage_res.json()["is_guest"] is True

        capped = await client.post(
            "/api/v1/chat",
            headers=headers,
            json={"document_ids": [doc_id], "question": "What is the total?"},
        )
        assert capped.status_code == 429
        assert capped.json()["error"]["code"] == "budget_exceeded"
    finally:
        await db_session.execute(text("DELETE FROM usage_ledger WHERE user_id = :u"), {"u": user_id})
        await db_session.execute(text("DELETE FROM documents WHERE id = :d"), {"d": doc_id})
        await db_session.execute(text("DELETE FROM conversations WHERE user_id = :u"), {"u": user_id})
        await db_session.execute(text("DELETE FROM users WHERE id = :u"), {"u": user_id})
        await db_session.commit()


@pytest.mark.asyncio
async def test_chat_followup_triggers_query_rewrite_and_logs_usage(
    client: AsyncClient, db_session: AsyncSession, monkeypatch
):
    from app.providers.llm.base import LLMProvider

    class _Rewriter(LLMProvider):
        @property
        def name(self) -> str:
            return "stub-fast"

        async def stream(self, messages: list[dict], **kwargs):
            yield "What is the ACME Supplies invoice due date?"

        async def complete_json(self, messages: list[dict], schema: dict | None = None, **kwargs) -> dict:
            return {}

    monkeypatch.setattr(settings, "llm_provider", "fake")
    monkeypatch.setattr(settings, "embedding_provider", "fake")
    monkeypatch.setattr("app.services.rewrite.get_fast_llm_provider", lambda: _Rewriter())

    guest = await client.post("/api/v1/auth/guest")
    token = guest.json()["access_token"]
    user_id = decode_token(token)["sub"]
    headers = {"Authorization": f"Bearer {token}"}

    doc_id = str(uuid.uuid4())
    conv_id = str(uuid.uuid4())
    chunk_id = str(uuid.uuid4())
    try:
        db_session.add(Document(
            id=doc_id, user_id=user_id, name="invoice.txt", mime_type="text/plain",
            size_bytes=50, file_hash=uuid.uuid4().hex, storage_key=f"test/{doc_id}.txt",
            status="ready", page_count=1, chunk_count=1, is_demo=False,
        ))
        db_session.add(Chunk(
            id=chunk_id, document_id=doc_id, user_id=user_id, ordinal=0,
            text="ACME Supplies invoice due date is 2026-04-30.", token_count=10,
            section_title="Terms", page_start=1, page_end=1, char_start=0, char_end=45,
            bboxes=[{"page": 1, "x0": 0.1, "y0": 0.1, "x1": 0.8, "y1": 0.2}],
            embedding=[0.0] * settings.embedding_dim,
        ))
        db_session.add(Conversation(id=conv_id, user_id=user_id, title="Invoice chat"))
        db_session.add(Message(
            id=str(uuid.uuid4()), conversation_id=conv_id, role="user", content="Who is the vendor?"
        ))
        db_session.add(Message(
            id=str(uuid.uuid4()), conversation_id=conv_id, role="assistant", content="ACME Supplies [1]."
        ))
        await db_session.commit()

        # Ambiguous pronoun follow-up: without rewriting, "When is it?" has no invoice tokens.
        res = await client.post(
            "/api/v1/chat",
            headers=headers,
            json={"conversation_id": conv_id, "document_ids": [doc_id], "question": "When is it?"},
        )
        assert res.status_code == 200
        events = _parse_sse(res.text)
        assert any(name == "status" and data.get("stage") == "rewriting" for name, data in events)
        assert dict(events)["sources"]["sources"][0]["id"] == chunk_id

        kinds = (await db_session.execute(
            text("SELECT kind FROM usage_ledger WHERE user_id = :u"), {"u": user_id}
        )).scalars().all()
        assert "rewrite" in kinds
    finally:
        await db_session.execute(text("DELETE FROM usage_ledger WHERE user_id = :u"), {"u": user_id})
        await db_session.execute(text("DELETE FROM documents WHERE id = :d"), {"d": doc_id})
        await db_session.execute(text("DELETE FROM conversations WHERE user_id = :u"), {"u": user_id})
        await db_session.execute(text("DELETE FROM users WHERE id = :u"), {"u": user_id})
        await db_session.commit()


@pytest.mark.asyncio
async def test_extraction_persistence_export_and_tenancy(
    client: AsyncClient, db_session: AsyncSession, monkeypatch
):
    from app.providers.llm.base import LLMProvider

    class _Extractor(LLMProvider):
        @property
        def name(self) -> str:
            return "stub-extractor"

        async def stream(self, messages: list[dict], **kwargs):
            yield "{}"

        async def complete_json(self, messages: list[dict], schema: dict | None = None, **kwargs) -> dict:
            return {
                "vendor": {"value": "ACME Supplies Ltd", "quote": "Vendor: ACME Supplies Ltd", "page": 1},
                "total": {"value": "$10,355.00", "quote": "Total: $10,355.00", "page": 2},
            }

    monkeypatch.setattr("app.routers.extractions.get_llm_provider", lambda: _Extractor())

    g1 = await client.post("/api/v1/auth/guest")
    t1 = g1.json()["access_token"]
    u1 = decode_token(t1)["sub"]
    g2 = await client.post("/api/v1/auth/guest")
    t2 = g2.json()["access_token"]
    u2 = decode_token(t2)["sub"]

    doc_id = str(uuid.uuid4())
    try:
        db_session.add(Document(
            id=doc_id, user_id=u1, name="inv.pdf", mime_type="application/pdf",
            size_bytes=50, file_hash=uuid.uuid4().hex, storage_key=f"test/{doc_id}.pdf",
            status="ready", page_count=2, chunk_count=2, is_demo=False,
        ))
        db_session.add(DocPage(
            id=str(uuid.uuid4()), document_id=doc_id, page_no=1,
            text="Vendor: ACME Supplies Ltd", char_count=25, is_scanned=False,
        ))
        db_session.add(DocPage(
            id=str(uuid.uuid4()), document_id=doc_id, page_no=2,
            text="Total: $10,355.00", char_count=17, is_scanned=False,
        ))
        db_session.add(Chunk(
            id=str(uuid.uuid4()), document_id=doc_id, user_id=u1, ordinal=1,
            text="Total: $10,355.00", token_count=6, section_title="Totals",
            page_start=2, page_end=2, char_start=27, char_end=44,
            bboxes=[{"page": 2, "x0": 0.1, "y0": 0.5, "x1": 0.4, "y1": 0.55}],
            embedding=[0.0] * settings.embedding_dim,
        ))
        await db_session.commit()

        h1 = {"Authorization": f"Bearer {t1}"}
        h2 = {"Authorization": f"Bearer {t2}"}
        res = await client.post(
            f"/api/v1/documents/{doc_id}/extract",
            headers=h1,
            json={"preset": "invoice"},
        )
        assert res.status_code == 200
        body = res.json()
        ext_id = body["id"]
        assert body["result"]["total"]["source"]["page"] == 2
        assert body["result"]["total"]["source"]["verified"] is True
        assert body["result"]["total"]["source"]["bboxes"]

        listed = await client.get(f"/api/v1/documents/{doc_id}/extractions", headers=h1)
        assert listed.status_code == 200
        assert len(listed.json()) == 1

        csv_res = await client.get(f"/api/v1/extractions/{ext_id}/export?format=csv", headers=h1)
        assert csv_res.status_code == 200
        assert "ACME Supplies Ltd" in csv_res.text

        json_res = await client.get(f"/api/v1/extractions/{ext_id}/export?format=json", headers=h1)
        assert json_res.status_code == 200
        assert json_res.json()["id"] == ext_id

        # Tenancy: User 2 cannot list or export User 1's extractions
        assert (await client.get(f"/api/v1/documents/{doc_id}/extractions", headers=h2)).status_code == 404
        assert (await client.get(f"/api/v1/extractions/{ext_id}/export?format=csv", headers=h2)).status_code == 404

        kinds = (await db_session.execute(
            text("SELECT kind FROM usage_ledger WHERE user_id = :u"), {"u": u1}
        )).scalars().all()
        assert "extract" in kinds
    finally:
        await db_session.execute(text("DELETE FROM usage_ledger WHERE user_id IN (:a, :b)"), {"a": u1, "b": u2})
        await db_session.execute(text("DELETE FROM extractions WHERE document_id = :d"), {"d": doc_id})
        await db_session.execute(text("DELETE FROM documents WHERE id = :d"), {"d": doc_id})
        await db_session.execute(text("DELETE FROM users WHERE id IN (:a, :b)"), {"a": u1, "b": u2})
        await db_session.commit()


@pytest.mark.asyncio
async def test_summary_cache_refresh_and_usage_ledger(
    client: AsyncClient, db_session: AsyncSession, monkeypatch
):
    from app.providers.llm.base import LLMProvider

    calls = 0

    class _Summarizer(LLMProvider):
        @property
        def name(self) -> str:
            return "stub-summary"

        async def stream(self, messages: list[dict], **kwargs):
            yield "{}"

        async def complete_json(self, messages: list[dict], schema: dict | None = None, **kwargs) -> dict:
            nonlocal calls
            calls += 1
            return {
                "tldr": f"Summary v{calls}",
                "key_points": [{"text": "Point 1", "pages": [1]}],
                "action_items": [],
            }

    monkeypatch.setattr("app.routers.summaries.get_llm_provider", lambda: _Summarizer())
    monkeypatch.setattr("app.services.summarize.get_llm_provider", lambda: _Summarizer())

    guest = await client.post("/api/v1/auth/guest")
    token = guest.json()["access_token"]
    user_id = decode_token(token)["sub"]
    headers = {"Authorization": f"Bearer {token}"}

    doc_id = str(uuid.uuid4())
    try:
        db_session.add(Document(
            id=doc_id, user_id=user_id, name="msa.pdf", mime_type="application/pdf",
            size_bytes=40, file_hash=uuid.uuid4().hex, storage_key=f"test/{doc_id}.pdf",
            status="ready", page_count=1, chunk_count=1, is_demo=False,
        ))
        db_session.add(DocPage(
            id=str(uuid.uuid4()), document_id=doc_id, page_no=1,
            text="Agreement page 1", char_count=16, is_scanned=False,
        ))
        await db_session.commit()

        r1 = await client.post(f"/api/v1/documents/{doc_id}/summarize", headers=headers, json={})
        assert r1.status_code == 200
        assert r1.json()["cached"] is False
        assert r1.json()["result"]["tldr"] == "Summary v1"

        r2 = await client.post(f"/api/v1/documents/{doc_id}/summarize", headers=headers, json={})
        assert r2.status_code == 200
        assert r2.json()["cached"] is True
        assert calls == 1

        r3 = await client.post(
            f"/api/v1/documents/{doc_id}/summarize", headers=headers, json={"refresh": True}
        )
        assert r3.status_code == 200
        assert r3.json()["cached"] is False
        assert r3.json()["result"]["tldr"] == "Summary v2"
        assert calls == 2

        kinds = (await db_session.execute(
            text("SELECT kind FROM usage_ledger WHERE user_id = :u"), {"u": user_id}
        )).scalars().all()
        assert kinds.count("summary") == 2

        pdf_sum = await client.get(f"/api/v1/documents/{doc_id}/summarize/export?format=pdf", headers=headers)
        assert pdf_sum.status_code == 200
        assert pdf_sum.headers["content-type"].startswith("application/pdf")
        assert pdf_sum.content.startswith(b"%PDF-")

        md_sum = await client.get(f"/api/v1/documents/{doc_id}/summarize/export?format=md", headers=headers)
        assert md_sum.status_code == 200
        assert "Summary v2" in md_sum.text

        # Chat PDF export returns a valid PDF report with tenancy protection.
        conv_res = await client.post(
            "/api/v1/conversations",
            headers=headers,
            json={"title": "Audit brief", "document_ids": [doc_id]},
        )
        assert conv_res.status_code == 200
        conv_id = conv_res.json()["id"]
        db_session.add(Message(id=str(uuid.uuid4()), conversation_id=conv_id, role="user", content="Summary?"))
        db_session.add(Message(id=str(uuid.uuid4()), conversation_id=conv_id, role="assistant", headline="Agreement", content="Looks valid [1]."))
        await db_session.commit()

        pdf_chat = await client.get(f"/api/v1/conversations/{conv_id}/export?format=pdf", headers=headers)
        assert pdf_chat.status_code == 200
        assert pdf_chat.headers["content-type"].startswith("application/pdf")
        assert pdf_chat.content.startswith(b"%PDF-")
    finally:
        await db_session.execute(text("DELETE FROM usage_ledger WHERE user_id = :u"), {"u": user_id})
        await db_session.execute(text("DELETE FROM conversations WHERE user_id = :u"), {"u": user_id})
        await db_session.execute(text("DELETE FROM summaries WHERE document_id = :d"), {"d": doc_id})
        await db_session.execute(text("DELETE FROM documents WHERE id = :d"), {"d": doc_id})
        await db_session.execute(text("DELETE FROM users WHERE id = :u"), {"u": user_id})
        await db_session.commit()


@pytest.mark.asyncio
async def test_readyz_rate_limit_and_guest_purge(
    client: AsyncClient, db_session: AsyncSession, monkeypatch
):
    from datetime import UTC, datetime, timedelta

    from app.worker import purge_expired_guests

    ready = await client.get("/readyz")
    assert ready.status_code == 200
    assert ready.json()["postgres"] == "ok"
    assert ready.json()["redis"] == "ok"

    # Rate limiter test with low per-minute threshold and in-memory mock Redis
    counts: dict[str, int] = {}

    class _FakeRedis:
        async def incr(self, key: str) -> int:
            counts[key] = counts.get(key, 0) + 1
            return counts[key]

        async def expire(self, key: str, ttl: int) -> None:
            return None

        async def aclose(self) -> None:
            return None

    monkeypatch.setattr(settings, "rate_limit_per_min", 2)
    monkeypatch.setattr("app.services.ratelimit.Redis.from_url", lambda _url: _FakeRedis())

    r1 = await client.post("/api/v1/auth/guest")
    r2 = await client.post("/api/v1/auth/guest")
    r3 = await client.post("/api/v1/auth/guest")
    assert r1.status_code == 200
    assert r2.status_code == 200
    assert r3.status_code == 429
    assert r3.json()["error"]["code"] == "rate_limited"

    for res in (r1, r2):
        uid = decode_token(res.json()["access_token"])["sub"]
        await db_session.execute(text("DELETE FROM users WHERE id = :u"), {"u": uid})
    await db_session.commit()

    # Guest purge deletes expired guests and their rows, keeping active guests
    from app.db import engine as app_engine

    expired_id = str(uuid.uuid4())
    active_id = str(uuid.uuid4())
    exp_doc = str(uuid.uuid4())

    db_session.add(User(
        id=expired_id, is_guest=True, expires_at=datetime.now(UTC) - timedelta(hours=1),
    ))
    db_session.add(User(
        id=active_id, is_guest=True, expires_at=datetime.now(UTC) + timedelta(hours=23),
    ))
    db_session.add(Document(
        id=exp_doc, user_id=expired_id, name="old.txt", mime_type="text/plain",
        size_bytes=10, file_hash=uuid.uuid4().hex, storage_key=f"nonexistent/{exp_doc}.txt",
        status="ready", page_count=1, chunk_count=0, is_demo=False,
    ))
    await db_session.commit()

    try:
        purged = await purge_expired_guests()
        assert purged >= 1
        db_session.expire_all()
        assert await db_session.get(User, expired_id) is None
        assert await db_session.get(Document, exp_doc) is None
        assert await db_session.get(User, active_id) is not None
    finally:
        await app_engine.dispose()
        await db_session.execute(text("DELETE FROM documents WHERE user_id IN (:a, :b)"), {"a": expired_id, "b": active_id})
        await db_session.execute(text("DELETE FROM users WHERE id IN (:a, :b)"), {"a": expired_id, "b": active_id})
        await db_session.commit()


@pytest.mark.asyncio
async def test_delete_document_and_conversation_cascade(
    client: AsyncClient, db_session: AsyncSession, monkeypatch, tmp_path
):
    from app.models import ConversationDocument, Extraction, QuestionBank, QuestionBankItem, Summary

    monkeypatch.setattr(settings, "storage_local_path", str(tmp_path))

    guest = await client.post("/api/v1/auth/guest")
    token = guest.json()["access_token"]
    user_id = decode_token(token)["sub"]
    headers = {"Authorization": f"Bearer {token}"}

    doc_id = str(uuid.uuid4())
    conv_id = str(uuid.uuid4())
    bank_id = str(uuid.uuid4())
    storage_key = f"{user_id}/{doc_id}.txt"
    stored_file = tmp_path / storage_key
    stored_file.parent.mkdir(parents=True, exist_ok=True)
    stored_file.write_bytes(b"cascade test content")

    try:
        db_session.add(Document(
            id=doc_id, user_id=user_id, name="cascade.txt", mime_type="text/plain",
            size_bytes=20, file_hash=uuid.uuid4().hex, storage_key=storage_key,
            status="ready", page_count=1, chunk_count=1, is_demo=False,
        ))
        db_session.add(DocPage(
            id=str(uuid.uuid4()), document_id=doc_id, page_no=1,
            text="cascade test content", char_count=20, is_scanned=False,
        ))
        db_session.add(Chunk(
            id=str(uuid.uuid4()), document_id=doc_id, user_id=user_id, ordinal=0,
            text="cascade test content", token_count=5, section_title=None,
            page_start=1, page_end=1, char_start=0, char_end=20, bboxes=[],
            embedding=[0.0] * settings.embedding_dim,
        ))
        db_session.add(Summary(
            id=str(uuid.uuid4()), document_id=doc_id, model="fake", prompt_version="v1",
            result={"tldr": "t", "key_points": [], "action_items": []},
        ))
        db_session.add(Extraction(
            id=str(uuid.uuid4()), document_id=doc_id, user_id=user_id, name="custom",
            schema={"type": "object"}, result={}, status="ready",
        ))
        db_session.add(QuestionBank(
            id=bank_id, document_id=doc_id, user_id=user_id, name="q", source="uploaded",
            status="ready", item_count=1,
        ))
        db_session.add(QuestionBankItem(
            id=str(uuid.uuid4()), bank_id=bank_id, ordinal=1, question="What?",
            answer="That.", status="done", citations=[],
        ))
        db_session.add(Conversation(id=conv_id, user_id=user_id, title="Cascade chat"))
        db_session.add(ConversationDocument(conversation_id=conv_id, document_id=doc_id))
        db_session.add(Message(
            id=str(uuid.uuid4()), conversation_id=conv_id, role="user", content="What?"
        ))
        await db_session.commit()

        del_doc = await client.delete(f"/api/v1/documents/{doc_id}", headers=headers)
        assert del_doc.status_code == 200
        assert not stored_file.exists()

        for table, col in [
            ("doc_pages", "document_id"),
            ("chunks", "document_id"),
            ("summaries", "document_id"),
            ("extractions", "document_id"),
            ("question_banks", "document_id"),
            ("conversation_documents", "document_id"),
        ]:
            rem = (await db_session.execute(
                text(f"SELECT count(*) FROM {table} WHERE {col} = :id"), {"id": doc_id}
            )).scalar_one()
            assert rem == 0, f"{table} left orphan rows after document delete"
        item_rem = (await db_session.execute(
            text("SELECT count(*) FROM question_bank_items WHERE bank_id = :b"), {"b": bank_id}
        )).scalar_one()
        assert item_rem == 0

        del_conv = await client.delete(f"/api/v1/conversations/{conv_id}", headers=headers)
        assert del_conv.status_code == 200
        msg_rem = (await db_session.execute(
            text("SELECT count(*) FROM messages WHERE conversation_id = :c"), {"c": conv_id}
        )).scalar_one()
        assert msg_rem == 0
    finally:
        await db_session.execute(text("DELETE FROM documents WHERE user_id = :u"), {"u": user_id})
        await db_session.execute(text("DELETE FROM conversations WHERE user_id = :u"), {"u": user_id})
        await db_session.execute(text("DELETE FROM users WHERE id = :u"), {"u": user_id})
        await db_session.commit()


@pytest.mark.asyncio
async def test_guest_upload_quotas_encrypted_pdf_and_file_security_headers(
    client: AsyncClient, db_session: AsyncSession, monkeypatch, tmp_path
):
    import fitz

    class _FakePool:
        async def enqueue_job(self, *_args):
            return None

        async def aclose(self):
            return None

    async def _fake_create_pool(_settings):
        return _FakePool()

    monkeypatch.setattr("app.routers.documents.create_pool", _fake_create_pool)
    monkeypatch.setattr(settings, "storage_local_path", str(tmp_path))
    monkeypatch.setattr(settings, "guest_max_files", 1)

    guest = await client.post("/api/v1/auth/guest")
    token = guest.json()["access_token"]
    user_id = decode_token(token)["sub"]
    headers = {"Authorization": f"Bearer {token}"}

    try:
        # Encrypted PDFs must be rejected immediately on upload.
        pdf = fitz.open()
        pdf.new_page()
        enc_bytes = pdf.tobytes(
            encryption=fitz.PDF_ENCRYPT_AES_256,
            owner_pw="owner123",
            user_pw="user123",
        )
        pdf.close()
        enc_res = await client.post(
            "/api/v1/documents",
            headers=headers,
            files={"files": ("secret.pdf", enc_bytes, "application/pdf")},
        )
        assert enc_res.status_code == 415

        # Active HTML uploads can ingest, and get_file must serve with sandbox + attachment headers.
        html_bytes = b"<html><body><script>alert(1)</script><p>hi</p></body></html>"
        up1 = await client.post(
            "/api/v1/documents",
            headers=headers,
            files={"files": ("page.html", html_bytes, "text/html")},
        )
        assert up1.status_code == 200
        doc_id = up1.json()[0]["id"]

        file_res = await client.get(f"/api/v1/documents/{doc_id}/file", headers=headers)
        assert file_res.status_code == 200
        assert file_res.headers["x-content-type-options"] == "nosniff"
        assert "sandbox" in file_res.headers["content-security-policy"]
        assert file_res.headers["content-disposition"].startswith("attachment;")

        # Second distinct upload breaches guest_max_files=1.
        up2 = await client.post(
            "/api/v1/documents",
            headers=headers,
            files={"files": ("second.txt", b"another file", "text/plain")},
        )
        assert up2.status_code == 429
        assert up2.json()["error"]["code"] == "guest_file_limit"
    finally:
        await db_session.execute(text("DELETE FROM documents WHERE user_id = :u"), {"u": user_id})
        await db_session.execute(text("DELETE FROM users WHERE id = :u"), {"u": user_id})
        await db_session.commit()


def test_production_settings_reject_weak_jwt_and_wildcard_cors():
    from app.config import Settings
    from pydantic import ValidationError

    with pytest.raises(ValidationError, match="JWT_SECRET"):
        Settings(
            environment="production",
            database_url="postgresql+asyncpg://recto:recto@localhost/recto",
            redis_url="redis://localhost:6379/0",
            jwt_secret="change-me-to-a-32-char-minimum-secret-value",
            cors_origins="https://app.example.com",
            _env_file=None,
        )

    with pytest.raises(ValidationError, match="CORS_ORIGINS"):
        Settings(
            environment="production",
            database_url="postgresql+asyncpg://recto:recto@localhost/recto",
            redis_url="redis://localhost:6379/0",
            jwt_secret="a-real-random-production-secret-32chars!",
            cors_origins="*",
            _env_file=None,
        )


@pytest.mark.asyncio
async def test_model_settings_isolation_discovery_and_secret_masking(
    client: AsyncClient, db_session: AsyncSession, monkeypatch
):
    g1 = await client.post("/api/v1/auth/guest")
    t1 = g1.json()["access_token"]
    u1 = decode_token(t1)["sub"]
    h1 = {"Authorization": f"Bearer {t1}"}

    g2 = await client.post("/api/v1/auth/guest")
    t2 = g2.json()["access_token"]
    u2 = decode_token(t2)["sub"]
    h2 = {"Authorization": f"Bearer {t2}"}

    async def _fake_discover(provider: str, api_key: str | None = None) -> list[str]:
        return ["glm-5.3-flash", "claude-haiku-5-5"]

    monkeypatch.setattr("app.routers.models.discover_models", _fake_discover)

    try:
        initial = await client.get("/api/v1/models/settings", headers=h1)
        assert initial.status_code == 200
        assert initial.json()["is_custom"] is False

        disc = await client.post(
            "/api/v1/models/discover",
            headers=h1,
            json={"provider": "openai", "api_key": "sk-secret-value-9999"},
        )
        assert disc.status_code == 200
        assert disc.json()["models"] == ["glm-5.3-flash", "claude-haiku-5-5"]

        saved = await client.put(
            "/api/v1/models/settings",
            headers=h1,
            json={
                "provider": "openai",
                "chat_model": "gpt-4.1",
                "fast_model": "gpt-4.1-mini",
                "vision_model": "gpt-4.1",
                "api_key": "sk-secret-value-9999",
            },
        )
        assert saved.status_code == 200
        body = saved.json()
        assert body["is_custom"] is True
        assert body["provider"] == "openai"
        assert body["chat_model"] == "gpt-4.1"
        assert body["has_custom_key"] is True
        assert "sk-secret-value-9999" not in saved.text

        # User 2 remains completely isolated from User 1's key and model choice.
        other = await client.get("/api/v1/models/settings", headers=h2)
        assert other.status_code == 200
        assert other.json()["is_custom"] is False
        assert "sk-secret-value-9999" not in other.text

        reset = await client.delete("/api/v1/models/settings", headers=h1)
        assert reset.status_code == 200
        assert reset.json()["is_custom"] is False
    finally:
        await db_session.execute(text("DELETE FROM users WHERE id IN (:a, :b)"), {"a": u1, "b": u2})
        await db_session.commit()


@pytest.mark.asyncio
async def test_upload_size_defaults_usage_limits_and_413_error(
    client: AsyncClient, db_session: AsyncSession, monkeypatch
):
    from app.config import Settings

    defaults = Settings(
        database_url="postgresql+asyncpg://recto:recto@localhost/recto",
        redis_url="redis://localhost:6379/0",
        jwt_secret="a-real-random-unit-test-secret-32chars!",
        _env_file=None,
    )
    assert defaults.max_upload_mb == 100
    assert defaults.guest_max_upload_mb == 50

    guest = await client.post("/api/v1/auth/guest")
    token = guest.json()["access_token"]
    user_id = decode_token(token)["sub"]
    headers = {"Authorization": f"Bearer {token}"}

    try:
        usage_res = await client.get("/api/v1/usage", headers=headers)
        assert usage_res.status_code == 200
        usage_body = usage_res.json()
        assert usage_body["is_guest"] is True
        assert usage_body["max_upload_mb"] == settings.guest_max_upload_mb
        assert usage_body["account_max_upload_mb"] == settings.max_upload_mb
        assert usage_body["max_pages"] == settings.guest_max_pages

        monkeypatch.setattr(settings, "guest_max_upload_mb", 1)
        monkeypatch.setattr(settings, "max_upload_mb", 2)
        payload = b"a" * (1024 * 1024 + 64)
        up = await client.post(
            "/api/v1/documents",
            headers=headers,
            files={"files": ("big.txt", payload, "text/plain")},
        )
        assert up.status_code == 413
        assert "1 MB guest limit (sign in for up to 2 MB)" in up.json()["error"]["message"]
    finally:
        await db_session.execute(text("DELETE FROM documents WHERE user_id = :u"), {"u": user_id})
        await db_session.execute(text("DELETE FROM users WHERE id = :u"), {"u": user_id})
        await db_session.commit()


@pytest.mark.asyncio
async def test_collections_crud_tenancy_and_cascade_cleanup(
    client: AsyncClient, db_session: AsyncSession
):
    g1 = await client.post("/api/v1/auth/guest")
    u1 = decode_token(g1.json()["access_token"])["sub"]
    h1 = {"Authorization": f"Bearer {g1.json()['access_token']}"}

    g2 = await client.post("/api/v1/auth/guest")
    u2 = decode_token(g2.json()["access_token"])["sub"]
    h2 = {"Authorization": f"Bearer {g2.json()['access_token']}"}

    d1 = str(uuid.uuid4())
    d2 = str(uuid.uuid4())

    try:
        db_session.add(Document(
            id=d1, user_id=u1, name="alpha.txt", mime_type="text/plain",
            size_bytes=12, file_hash=uuid.uuid4().hex, storage_key=f"test/{d1}.txt",
            status="ready", page_count=1, chunk_count=0, is_demo=False,
        ))
        db_session.add(Document(
            id=d2, user_id=u1, name="beta.txt", mime_type="text/plain",
            size_bytes=12, file_hash=uuid.uuid4().hex, storage_key=f"test/{d2}.txt",
            status="ready", page_count=1, chunk_count=0, is_demo=False,
        ))
        await db_session.commit()

        created = await client.post(
            "/api/v1/collections",
            headers=h1,
            json={"name": "Q4 Audits", "description": "Audit files", "document_ids": [d1]},
        )
        assert created.status_code == 200
        col = created.json()
        cid = col["id"]
        assert col["name"] == "Q4 Audits"
        assert col["document_ids"] == [d1]
        assert col["document_count"] == 1

        added = await client.post(
            f"/api/v1/collections/{cid}/documents",
            headers=h1,
            json={"document_id": d2},
        )
        assert added.status_code == 200
        assert added.json()["document_count"] == 2

        renamed = await client.patch(
            f"/api/v1/collections/{cid}",
            headers=h1,
            json={"name": "Vendor Audits"},
        )
        assert renamed.status_code == 200
        assert renamed.json()["name"] == "Vendor Audits"

        # User 2 must see 404 on User 1's collection and cannot attach User 1's doc.
        assert (await client.patch(
            f"/api/v1/collections/{cid}", headers=h2, json={"name": "Hijack"}
        )).status_code == 404
        assert (await client.delete(f"/api/v1/collections/{cid}", headers=h2)).status_code == 404
        assert (await client.post(
            "/api/v1/collections", headers=h2, json={"name": "Steal", "document_ids": [d1]}
        )).status_code == 404
        assert (await client.get("/api/v1/collections", headers=h2)).json() == []

        removed = await client.delete(f"/api/v1/collections/{cid}/documents/{d2}", headers=h1)
        assert removed.status_code == 200
        assert removed.json()["document_ids"] == [d1]

        deleted = await client.delete(f"/api/v1/collections/{cid}", headers=h1)
        assert deleted.status_code == 200
        assert await db_session.get(Document, d1) is not None
    finally:
        await db_session.execute(text("DELETE FROM documents WHERE user_id IN (:a, :b)"), {"a": u1, "b": u2})
        await db_session.execute(text("DELETE FROM users WHERE id IN (:a, :b)"), {"a": u1, "b": u2})
        await db_session.commit()


@pytest.mark.asyncio
async def test_cross_document_compare_contradiction_and_tenancy(
    client: AsyncClient, db_session: AsyncSession, monkeypatch
):
    monkeypatch.setattr(settings, "llm_provider", "fake")
    g1 = await client.post("/api/v1/auth/guest")
    u1 = decode_token(g1.json()["access_token"])["sub"]
    h1 = {"Authorization": f"Bearer {g1.json()['access_token']}"}

    g2 = await client.post("/api/v1/auth/guest")
    u2 = decode_token(g2.json()["access_token"])["sub"]
    h2 = {"Authorization": f"Bearer {g2.json()['access_token']}"}

    doc_a = str(uuid.uuid4())
    doc_b = str(uuid.uuid4())

    try:
        text_a = "Termination requires 30 days written notice before renewal."
        text_b = "Termination requires 60 days written notice before renewal."
        db_session.add_all([
            Document(
                id=doc_a, user_id=u1, name="msa_2025.txt", mime_type="text/plain",
                size_bytes=len(text_a), file_hash=uuid.uuid4().hex, storage_key=f"test/{doc_a}.txt",
                status="ready", page_count=1, chunk_count=1, is_demo=False,
            ),
            Document(
                id=doc_b, user_id=u1, name="msa_2026.txt", mime_type="text/plain",
                size_bytes=len(text_b), file_hash=uuid.uuid4().hex, storage_key=f"test/{doc_b}.txt",
                status="ready", page_count=1, chunk_count=1, is_demo=False,
            ),
            DocPage(id=str(uuid.uuid4()), document_id=doc_a, page_no=1, text=text_a, char_count=len(text_a), is_scanned=False),
            DocPage(id=str(uuid.uuid4()), document_id=doc_b, page_no=1, text=text_b, char_count=len(text_b), is_scanned=False),
            Chunk(
                id=str(uuid.uuid4()), document_id=doc_a, user_id=u1, ordinal=0,
                text=text_a, token_count=10, section_title="Termination",
                page_start=1, page_end=1, char_start=0, char_end=len(text_a),
                bboxes=[{"page": 1, "x0": 0.1, "y0": 0.1, "x1": 0.8, "y1": 0.2}],
                embedding=[0.0] * settings.embedding_dim,
            ),
            Chunk(
                id=str(uuid.uuid4()), document_id=doc_b, user_id=u1, ordinal=0,
                text=text_b, token_count=10, section_title="Termination",
                page_start=1, page_end=1, char_start=0, char_end=len(text_b),
                bboxes=[{"page": 1, "x0": 0.1, "y0": 0.1, "x1": 0.8, "y1": 0.2}],
                embedding=[0.0] * settings.embedding_dim,
            ),
        ])
        await db_session.commit()

        res = await client.post(
            "/api/v1/compare",
            headers=h1,
            json={"document_ids": [doc_a, doc_b], "topic": "Termination notice period"},
        )
        assert res.status_code == 200
        body = res.json()
        assert body["doc_a"]["name"] == "msa_2025.txt"
        assert body["doc_b"]["name"] == "msa_2026.txt"
        assert body["counts"]["contradiction"] >= 1
        first = body["comparisons"][0]
        assert first["status"] == "contradiction"
        assert first["source_a"]["verified"] is True
        assert first["source_a"]["page"] == 1
        assert first["source_b"]["verified"] is True
        assert first["source_b"]["page"] == 1

        # Cross-tenant compare must return 404.
        forbidden = await client.post(
            "/api/v1/compare",
            headers=h2,
            json={"document_ids": [doc_a, doc_b], "topic": "Notice"},
        )
        assert forbidden.status_code == 404
    finally:
        await db_session.execute(text("DELETE FROM documents WHERE user_id IN (:a, :b)"), {"a": u1, "b": u2})
        await db_session.execute(text("DELETE FROM users WHERE id IN (:a, :b)"), {"a": u1, "b": u2})
        await db_session.commit()


@pytest.mark.asyncio
async def test_presentation_slides_endpoint_and_tenancy(
    client: AsyncClient, db_session: AsyncSession, monkeypatch, tmp_path
):
    from pptx import Presentation

    monkeypatch.setattr(settings, "storage_local_path", str(tmp_path))

    g1 = await client.post("/api/v1/auth/guest")
    u1 = decode_token(g1.json()["access_token"])["sub"]
    h1 = {"Authorization": f"Bearer {g1.json()['access_token']}"}

    g2 = await client.post("/api/v1/auth/guest")
    u2 = decode_token(g2.json()["access_token"])["sub"]
    h2 = {"Authorization": f"Bearer {g2.json()['access_token']}"}

    pptx_path = tmp_path / "deck.pptx"
    prs = Presentation()
    s1 = prs.slides.add_slide(prs.slide_layouts[1])
    s1.shapes.title.text = "Visual Deck"
    s1.placeholders[1].text = "Rendered directly inside Slide Viewer."
    prs.save(str(pptx_path))
    raw = pptx_path.read_bytes()

    doc_id = str(uuid.uuid4())
    storage_key = f"{u1}/{doc_id}.pptx"
    (tmp_path / u1).mkdir(parents=True, exist_ok=True)
    (tmp_path / storage_key).write_bytes(raw)

    try:
        db_session.add_all([
            Document(
                id=doc_id, user_id=u1, name="deck.pptx",
                mime_type="application/vnd.openxmlformats-officedocument.presentationml.presentation",
                size_bytes=len(raw), file_hash=uuid.uuid4().hex, storage_key=storage_key,
                status="ready", page_count=1, chunk_count=1, is_demo=False,
            ),
            DocPage(
                id=str(uuid.uuid4()), document_id=doc_id, page_no=1,
                text="## Slide 1: Visual Deck\n\nRendered directly inside Slide Viewer.",
                char_count=60, is_scanned=False,
            ),
        ])
        await db_session.commit()

        slides_res = await client.get(f"/api/v1/documents/{doc_id}/slides", headers=h1)
        assert slides_res.status_code == 200
        body = slides_res.json()
        assert body["source"] == "pptx"
        assert body["slides"][0]["title"] == "Visual Deck"

        # Another user gets 404.
        assert (await client.get(f"/api/v1/documents/{doc_id}/slides", headers=h2)).status_code == 404
        assert (await client.get(f"/api/v1/documents/{doc_id}/preview", headers=h2)).status_code == 404

        # Missing underlying storage file returns 404 cleanly instead of 500.
        (tmp_path / storage_key).unlink()
        assert (await client.get(f"/api/v1/documents/{doc_id}/slides", headers=h1)).status_code == 404
        assert (await client.get(f"/api/v1/documents/{doc_id}/preview", headers=h1)).status_code == 404
    finally:
        await db_session.execute(text("DELETE FROM documents WHERE user_id IN (:a, :b)"), {"a": u1, "b": u2})
        await db_session.execute(text("DELETE FROM users WHERE id IN (:a, :b)"), {"a": u1, "b": u2})
        await db_session.commit()


@pytest.mark.asyncio
async def test_multi_summary_endpoint_and_tenancy(
    client: AsyncClient, db_session: AsyncSession, monkeypatch
):
    from app.providers.llm.base import LLMProvider

    g1 = await client.post("/api/v1/auth/guest")
    u1 = decode_token(g1.json()["access_token"])["sub"]
    h1 = {"Authorization": f"Bearer {g1.json()['access_token']}"}

    g2 = await client.post("/api/v1/auth/guest")
    u2 = decode_token(g2.json()["access_token"])["sub"]
    h2 = {"Authorization": f"Bearer {g2.json()['access_token']}"}

    d1, d2 = str(uuid.uuid4()), str(uuid.uuid4())
    captured: list[str] = []

    class _MultiSumLLM(LLMProvider):
        @property
        def name(self) -> str:
            return "stub-multi-api"

        async def stream(self, messages: list[dict], **kwargs):
            yield "{}"

        async def complete_json(self, messages: list[dict], schema: dict | None = None, **kwargs) -> dict:
            captured.append(messages[-1]["content"])
            return {
                "tldr": "Covers invoice A and certificate B.",
                "key_points": [
                    {"text": "[a.pdf] Total due is $500.", "pages": [1]},
                    {"text": "[b.pdf] Issued for Python track.", "pages": [1]},
                ],
                "action_items": [],
            }

    monkeypatch.setattr("app.routers.summaries.get_llm_provider", lambda: _MultiSumLLM())

    cache_store: dict[str, dict] = {}

    async def _cache_get(key: str):
        return cache_store.get(key)

    async def _cache_set(key: str, value: dict, ttl_seconds: int | None = None):
        cache_store[key] = value
        return True

    monkeypatch.setattr("app.routers.summaries.cache_get_json", _cache_get)
    monkeypatch.setattr("app.routers.summaries.cache_set_json", _cache_set)

    try:
        db_session.add_all([
            Document(
                id=d1, user_id=u1, name="a.pdf", mime_type="application/pdf",
                size_bytes=128, file_hash=uuid.uuid4().hex, storage_key=f"{u1}/{d1}.pdf",
                status="ready", page_count=1, chunk_count=1, is_demo=False,
            ),
            Document(
                id=d2, user_id=u1, name="b.pdf", mime_type="application/pdf",
                size_bytes=128, file_hash=uuid.uuid4().hex, storage_key=f"{u1}/{d2}.pdf",
                status="ready", page_count=1, chunk_count=1, is_demo=False,
            ),
            DocPage(
                id=str(uuid.uuid4()), document_id=d1, page_no=1,
                text="Invoice total due $500", char_count=22, is_scanned=False,
            ),
            DocPage(
                id=str(uuid.uuid4()), document_id=d2, page_no=1,
                text="Certificate for Python track", char_count=28, is_scanned=False,
            ),
        ])
        await db_session.commit()

        res = await client.post(
            "/api/v1/summaries/multi",
            headers=h1,
            json={"document_ids": [d1, d2], "title": "CHECK"},
        )
        assert res.status_code == 200
        body = res.json()
        assert body["document_ids"] == [d1, d2]
        assert len(body["result"]["key_points"]) == 2
        assert "Invoice total due $500" in captured[0]
        assert "Certificate for Python track" in captured[0]
        assert body["cached"] is False

        # The same project summary is served from cache without another model call.
        again = await client.post(
            "/api/v1/summaries/multi",
            headers=h1,
            json={"document_ids": [d1, d2], "title": "CHECK"},
        )
        assert again.status_code == 200
        assert again.json()["cached"] is True
        assert again.json()["result"] == body["result"]
        assert len(captured) == 1

        # refresh=true bypasses the cache and regenerates.
        refreshed = await client.post(
            "/api/v1/summaries/multi",
            headers=h1,
            json={"document_ids": [d1, d2], "title": "CHECK", "refresh": True},
        )
        assert refreshed.status_code == 200
        assert refreshed.json()["cached"] is False
        assert len(captured) == 2

        export_md = await client.post(
            "/api/v1/summaries/multi/export",
            headers=h1,
            json={
                "title": "CHECK",
                "model": body["model"],
                "format": "md",
                "result": body["result"],
            },
        )
        assert export_md.status_code == 200
        assert "# Summary: CHECK" in export_md.text

        # Other user cannot summarize u1's documents.
        denied = await client.post(
            "/api/v1/summaries/multi",
            headers=h2,
            json={"document_ids": [d1, d2]},
        )
        assert denied.status_code == 404
    finally:
        await db_session.execute(text("DELETE FROM usage_ledger WHERE user_id IN (:a, :b)"), {"a": u1, "b": u2})
        await db_session.execute(text("DELETE FROM documents WHERE user_id IN (:a, :b)"), {"a": u1, "b": u2})
        await db_session.execute(text("DELETE FROM users WHERE id IN (:a, :b)"), {"a": u1, "b": u2})
        await db_session.commit()


@pytest.mark.asyncio
async def test_compare_export_markdown_and_pdf(client: AsyncClient):
    g = await client.post("/api/v1/auth/guest")
    h = {"Authorization": f"Bearer {g.json()['access_token']}"}
    report = {
        "doc_a": {"id": "a", "name": "a.pdf", "page_count": 3},
        "doc_b": {"id": "b", "name": "b.pdf", "page_count": 4},
        "topic": "termination notice",
        "summary": "The notice periods differ.",
        "counts": {"contradiction": 1, "aligned": 0, "unique_a": 0, "unique_b": 0},
        "comparisons": [
            {
                "topic": "Notice period",
                "status": "contradiction",
                "explanation": "A requires 30 days; B requires 60 days.",
                "source_a": {"document_id": "a", "document_name": "a.pdf", "page": 2, "quote": "30 days written notice"},
                "source_b": {"document_id": "b", "document_name": "b.pdf", "page": 3, "quote": "sixty (60) days notice"},
            },
            {
                "topic": "Governing law",
                "status": "aligned",
                "explanation": "Both name the same jurisdiction.",
                "source_a": {"document_id": "a", "document_name": "a.pdf", "page": 3, "quote": "laws of the State of Delaware"},
                "source_b": None,
            },
        ],
    }

    md = await client.post("/api/v1/compare/export", headers=h, json={**report, "format": "md"})
    assert md.status_code == 200
    assert "# Comparison: a.pdf vs b.pdf" in md.text
    assert "### Notice period — CONTRADICTION" in md.text
    assert "### Governing law — ALIGNED" in md.text
    assert "30 days written notice" in md.text
    assert "sixty (60) days notice" in md.text

    pdf = await client.post("/api/v1/compare/export", headers=h, json={**report, "format": "pdf"})
    assert pdf.status_code == 200
    assert pdf.content.startswith(b"%PDF")
    assert len(pdf.content) > 1200

    # Export is owner-scoped like every other route.
    assert (await client.post("/api/v1/compare/export", json={**report, "format": "md"})).status_code == 401


@pytest.mark.asyncio
async def test_register_claims_guest_content_and_reports_account(
    client: AsyncClient, db_session: AsyncSession
):
    import uuid as _uuid

    guest = await client.post("/api/v1/auth/guest")
    guest_token = guest.json()["access_token"]
    guest_id = decode_token(guest_token)["sub"]

    doc_id = str(_uuid.uuid4())
    try:
        db_session.add(
            Document(
                id=doc_id,
                user_id=guest_id,
                name="guest-upload.txt",
                mime_type="text/plain",
                size_bytes=42,
                file_hash=_uuid.uuid4().hex,
                storage_key=f"{guest_id}/{doc_id}.txt",
                status="ready",
                page_count=1,
                chunk_count=1,
                is_demo=False,
            )
        )
        await db_session.commit()

        email = f"claim-{_uuid.uuid4().hex[:10]}@example.com"
        created = await client.post(
            "/api/v1/auth/register",
            headers={"Authorization": f"Bearer {guest_token}"},
            json={"email": email, "password": "secret123"},
        )
        assert created.status_code == 200
        body = created.json()
        assert body["email"] == email
        assert body["claimed"]["documents"] == 1

        login = await client.post(
            "/api/v1/auth/login", json={"email": email, "password": "secret123"}
        )
        assert login.status_code == 200
        new_token = login.json()["access_token"]
        new_id = decode_token(new_token)["sub"]
        assert new_id != guest_id

        # The uploaded file now belongs to the account, not the guest session.
        owned = await client.get(
            "/api/v1/documents", headers={"Authorization": f"Bearer {new_token}"}
        )
        assert owned.status_code == 200
        assert doc_id in [d["id"] for d in owned.json()]
        assert (
            await client.get(
                f"/api/v1/documents/{doc_id}",
                headers={"Authorization": f"Bearer {guest_token}"},
            )
        ).status_code == 404

        # The account reports its email and is not flagged as a guest.
        usage = await client.get(
            "/api/v1/usage", headers={"Authorization": f"Bearer {new_token}"}
        )
        assert usage.status_code == 200
        assert usage.json()["email"] == email
        assert usage.json()["is_guest"] is False

        # Anonymous registration never claims anything.
        anon = await client.post(
            "/api/v1/auth/register",
            json={"email": f"anon-{_uuid.uuid4().hex[:10]}@example.com", "password": "secret123"},
        )
        assert anon.status_code == 200
        assert anon.json()["claimed"]["documents"] == 0
    finally:
        await db_session.execute(
            text("DELETE FROM documents WHERE id = :d"), {"d": doc_id}
        )
        await db_session.execute(
            text("DELETE FROM users WHERE email LIKE 'claim-%@example.com' OR email LIKE 'anon-%@example.com'")
        )
        await db_session.commit()


@pytest.mark.asyncio
async def test_password_reset_flow(client: AsyncClient, db_session: AsyncSession):
    import uuid as _uuid

    email = f"reset-{_uuid.uuid4().hex[:10]}@example.com"
    old_password = "old-secret-123"
    new_password = "new-secret-456"
    try:
        assert (
            await client.post(
                "/api/v1/auth/register", json={"email": email, "password": old_password}
            )
        ).status_code == 200
        login = await client.post(
            "/api/v1/auth/login", json={"email": email, "password": old_password}
        )
        assert login.status_code == 200
        old_cookie = client.cookies.get("refresh_token")
        assert old_cookie

        # Unknown emails get the same response without a token, so accounts cannot be enumerated.
        unknown = await client.post(
            "/api/v1/auth/password/forgot",
            json={"email": f"nobody-{_uuid.uuid4().hex[:8]}@example.com"},
        )
        assert unknown.status_code == 200
        assert unknown.json()["reset_token"] is None

        forgot = await client.post("/api/v1/auth/password/forgot", json={"email": email})
        assert forgot.status_code == 200
        token = forgot.json()["reset_token"]
        assert token

        long_enough = await client.post(
            "/api/v1/auth/password/reset", json={"token": token, "password": "short"}
        )
        assert long_enough.status_code == 422

        reset = await client.post(
            "/api/v1/auth/password/reset", json={"token": token, "password": new_password}
        )
        assert reset.status_code == 200
        assert reset.json()["email"] == email
        assert reset.json()["access_token"]

        # The reset signs you in, and the old password and old refresh session stop working.
        assert (
            await client.post(
                "/api/v1/auth/login", json={"email": email, "password": old_password}
            )
        ).status_code == 401
        assert (
            await client.post(
                "/api/v1/auth/login", json={"email": email, "password": new_password}
            )
        ).status_code == 200
        stale = await client.post(
            "/api/v1/auth/refresh",
            cookies={"refresh_token": old_cookie, "csrf_token": "stale-csrf"},
            headers={"X-CSRF-Token": "stale-csrf"},
        )
        assert stale.status_code == 401

        # Tokens are single use.
        reuse = await client.post(
            "/api/v1/auth/password/reset", json={"token": token, "password": "another-pass-789"}
        )
        assert reuse.status_code == 400
    finally:
        await db_session.execute(
            text("DELETE FROM users WHERE email LIKE 'reset-%@example.com'")
        )
        await db_session.commit()


@pytest.mark.asyncio
async def test_email_verification_flow(client: AsyncClient, db_session: AsyncSession, monkeypatch):
    from app.config import settings
    from app.services import email as email_service

    monkeypatch.setattr(settings, "email_provider", "console")
    email_service.OUTBOX.clear()

    email = f"verify-{uuid.uuid4().hex[:10]}@example.com"
    password = "verify-pass-123"
    try:
        reg = await client.post(
            "/api/v1/auth/register", json={"email": email, "password": password}
        )
        assert reg.status_code == 200
        assert reg.json()["verification_sent"] is True
        assert email_service.OUTBOX, "registration must email a verification link"

        link = email_service.OUTBOX[-1]["text"]
        token = link.split("?verify=", 1)[1].split()[0]

        login = await client.post(
            "/api/v1/auth/login", json={"email": email, "password": password}
        )
        headers = {"Authorization": f"Bearer {login.json()['access_token']}"}
        assert (await client.get("/api/v1/usage", headers=headers)).json()["email_verified"] is False

        verified = await client.post("/api/v1/auth/verify", json={"token": token})
        assert verified.status_code == 200
        assert verified.json()["email"] == email
        assert (await client.get("/api/v1/usage", headers=headers)).json()["email_verified"] is True

        # Single use, and asking again is a no-op rather than a second email.
        assert (
            await client.post("/api/v1/auth/verify", json={"token": token})
        ).status_code == 400
        again = await client.post("/api/v1/auth/verify/request", headers=headers)
        assert again.status_code == 200
        assert again.json()["already_verified"] is True
    finally:
        await db_session.execute(text("DELETE FROM users WHERE email LIKE 'verify-%@example.com'"))
        await db_session.commit()


@pytest.mark.asyncio
async def test_password_reset_is_emailed_when_delivery_is_configured(
    client: AsyncClient, db_session: AsyncSession, monkeypatch
):
    from app.config import settings
    from app.services import email as email_service

    monkeypatch.setattr(settings, "email_provider", "console")
    email_service.OUTBOX.clear()

    email = f"mailreset-{uuid.uuid4().hex[:10]}@example.com"
    try:
        await client.post(
            "/api/v1/auth/register", json={"email": email, "password": "mail-pass-123"}
        )
        res = await client.post("/api/v1/auth/password/forgot", json={"email": email})
        assert res.status_code == 200
        body = res.json()
        assert body["delivered"] is True
        # With delivery configured the token never comes back in the response.
        assert body["reset_token"] is None
        assert any("?reset=" in message["text"] and message["to"] == email
                   for message in email_service.OUTBOX)
    finally:
        await db_session.execute(
            text("DELETE FROM users WHERE email LIKE 'mailreset-%@example.com'")
        )
        await db_session.commit()


@pytest.mark.asyncio
async def test_account_export_and_delete(client: AsyncClient, db_session: AsyncSession, tmp_path):
    tag = uuid.uuid4().hex[:8]
    emails = {who: f"lifecycle-{tag}-{who}@example.com" for who in ("a", "b")}
    tokens: dict[str, str] = {}
    try:
        for who, email in emails.items():
            await client.post(
                "/api/v1/auth/register", json={"email": email, "password": "lifecycle-pass-1"}
            )
            login = await client.post(
                "/api/v1/auth/login", json={"email": email, "password": "lifecycle-pass-1"}
            )
            tokens[who] = login.json()["access_token"]
            upload = await client.post(
                "/api/v1/documents",
                headers={"Authorization": f"Bearer {tokens[who]}"},
                files={"files": (f"{who}-notes.txt", b"alpha beta gamma\n", "text/plain")},
            )
            assert upload.status_code == 200

        headers = {"Authorization": f"Bearer {tokens['a']}"}
        exported = await client.get("/api/v1/auth/me/export", headers=headers)
        assert exported.status_code == 200
        assert exported.headers["content-disposition"].endswith('account-export.json"')
        body = exported.json()
        assert body["account"]["email"] == emails["a"]
        assert [doc["name"] for doc in body["documents"]] == ["a-notes.txt"]
        assert body["usage"]["tokens"] >= 0

        deleted = await client.delete("/api/v1/auth/me", headers=headers)
        assert deleted.status_code == 200
        assert deleted.json()["documents_removed"] == 1

        # The account is gone, so its token is worthless and nothing it owned remains.
        assert (await client.get("/api/v1/usage", headers=headers)).status_code == 401
        assert (
            await db_session.execute(
                text("SELECT count(*) FROM documents d JOIN users u ON u.id = d.user_id "
                     "WHERE u.email = :e"),
                {"e": emails["a"]},
            )
        ).scalar_one() == 0
        # The other account is untouched.
        other = await client.get(
            "/api/v1/documents", headers={"Authorization": f"Bearer {tokens['b']}"}
        )
        names = [doc["name"] for doc in other.json()]
        assert "b-notes.txt" in names
        assert "a-notes.txt" not in names
    finally:
        await db_session.execute(text("DELETE FROM users WHERE email LIKE 'lifecycle-%@example.com'"))
        await db_session.commit()


@pytest.mark.asyncio
async def test_requests_carry_a_traceable_request_id(client: AsyncClient):
    health = await client.get("/healthz")
    assert health.headers.get("x-request-id")
    echoed = await client.get("/healthz", headers={"X-Request-ID": "trace-me-123"})
    assert echoed.headers["x-request-id"] == "trace-me-123"
