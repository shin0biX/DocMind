"""M5 Authorization Matrix & Tenant Isolation Suite (R-15, R-16).

Verifies:
1. Route exhaustiveness: every FastAPI endpoint registered on `app` is classified in
   `ROUTE_AUTH_MATRIX` and documented in `docs/authorization-matrix.md`. Adding an
   unclassified router fails this test immediately.
2. Centralized visibility predicate: retrieval SQL uses `CHUNK_VISIBILITY_SQL` cleanly and
   no user-reachable Pydantic schema accepts `is_demo`.
3. Cross-tenant IDOR matrix: iterates every resource route across `User B` (JWT & API keys)
   with ID substitution (`User A` resource IDs & mixed `[User B, User A]` multi-doc calls)
   asserting 404 (never 403/200), plus 401 when unauthenticated.
4. Demo boundary: demo docs are readable across users (`200`), produce user-scoped derived
   resources (`Collection`, `QuestionBank` invisible to other tenants -> 404), and block
   mutation (`DELETE` / `reprocess` -> 403).
5. Confirmed M5 hardening fixes: expired guest API keys rejected (`401`), question-bank upload
   bounded (`413`), `POST /compare` rejects mixed >2-item payloads wholesale (`404`), and
   guest->account claim transfers API keys & model settings while keeping summaries/collections intact.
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
from app.models import (
    ApiKey,
    Chunk,
    Collection,
    CollectionDocument,
    Conversation,
    ConversationDocument,
    DocPage,
    Document,
    Extraction,
    Message,
    QuestionBank,
    QuestionBankItem,
    Summary,
    User,
)
from app.security import decode_token, hash_api_key
from app.services.visibility import CHUNK_VISIBILITY_SQL
from fastapi.routing import APIRoute
from httpx import ASGITransport, AsyncClient
from pydantic import BaseModel
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

BACKEND_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = BACKEND_DIR.parent

# Every HTTP (method, path) on `app` MUST appear here cleanly.
ROUTE_AUTH_MATRIX: dict[tuple[str, str], str] = {
    ("GET", "/healthz"): "public",
    ("GET", "/readyz"): "public",
    ("GET", "/metrics"): "public_gated",
    ("POST", "/api/v1/auth/register"): "public",
    ("POST", "/api/v1/auth/login"): "public",
    ("POST", "/api/v1/auth/password/forgot"): "public",
    ("POST", "/api/v1/auth/verify/request"): "auth_self",
    ("POST", "/api/v1/auth/verify"): "token_single_use",
    ("POST", "/api/v1/auth/password/reset"): "token_single_use",
    ("POST", "/api/v1/auth/guest"): "public",
    ("POST", "/api/v1/auth/refresh"): "cookie_refresh",
    ("POST", "/api/v1/auth/logout"): "public",
    ("GET", "/api/v1/auth/me/export"): "auth_self",
    ("DELETE", "/api/v1/auth/me"): "auth_self",
    ("POST", "/api/v1/api-keys"): "auth_self",
    ("GET", "/api/v1/api-keys"): "auth_self",
    ("DELETE", "/api/v1/api-keys/{key_id}"): "owner_only",
    ("GET", "/api/v1/usage"): "auth_self",
    ("GET", "/api/v1/models/settings"): "auth_self",
    ("POST", "/api/v1/models/discover"): "auth_self",
    ("PUT", "/api/v1/models/settings"): "auth_self",
    ("DELETE", "/api/v1/models/settings"): "auth_self",
    ("POST", "/api/v1/documents"): "auth_self",
    ("GET", "/api/v1/documents"): "owner_or_demo_list",
    ("GET", "/api/v1/documents/{document_id}"): "owner_or_demo_read",
    ("GET", "/api/v1/documents/{document_id}/file"): "owner_or_demo_read",
    ("GET", "/api/v1/documents/{document_id}/pages"): "owner_or_demo_read",
    ("GET", "/api/v1/documents/{document_id}/preview"): "owner_or_demo_read",
    ("GET", "/api/v1/documents/{document_id}/slides"): "owner_or_demo_read",
    ("GET", "/api/v1/documents/{document_id}/events"): "owner_or_demo_read",
    ("POST", "/api/v1/documents/{document_id}/reprocess"): "owner_only_demo_403",
    ("DELETE", "/api/v1/documents/{document_id}"): "owner_only_demo_403",
    ("GET", "/api/v1/collections"): "owner_only",
    ("POST", "/api/v1/collections"): "owner_and_visible_docs",
    ("PATCH", "/api/v1/collections/{collection_id}"): "owner_and_visible_docs",
    ("POST", "/api/v1/collections/{collection_id}/documents"): "owner_and_visible_docs",
    ("DELETE", "/api/v1/collections/{collection_id}/documents/{document_id}"): "owner_only",
    ("DELETE", "/api/v1/collections/{collection_id}"): "owner_only",
    ("POST", "/api/v1/chat"): "owner_and_visible_docs",
    ("GET", "/api/v1/conversations"): "owner_only",
    ("POST", "/api/v1/conversations"): "owner_and_visible_docs",
    ("GET", "/api/v1/conversations/{conversation_id}/messages"): "owner_only",
    ("GET", "/api/v1/conversations/{conversation_id}/export"): "owner_only",
    ("DELETE", "/api/v1/conversations/{conversation_id}"): "owner_only",
    ("POST", "/api/v1/documents/{document_id}/summarize"): "owner_or_demo_read",
    ("GET", "/api/v1/documents/{document_id}/summarize/export"): "owner_or_demo_read",
    ("POST", "/api/v1/summaries/multi"): "owner_and_visible_docs",
    ("POST", "/api/v1/summaries/multi/export"): "auth_stateless_export",
    ("POST", "/api/v1/compare"): "owner_and_visible_docs",
    ("POST", "/api/v1/compare/export"): "auth_stateless_export",
    ("POST", "/api/v1/documents/{document_id}/extract"): "owner_or_demo_read",
    ("GET", "/api/v1/documents/{document_id}/extractions"): "owner_or_demo_read",
    ("GET", "/api/v1/extractions/{extraction_id}/export"): "owner_only",
    ("POST", "/api/v1/documents/{document_id}/question-bank/upload"): "owner_or_demo_read",
    ("POST", "/api/v1/documents/{document_id}/question-bank/generate"): "owner_or_demo_read",
    ("POST", "/api/v1/documents/{document_id}/question-bank/extract"): "owner_or_demo_read",
    ("GET", "/api/v1/documents/{document_id}/question-bank"): "owner_or_demo_read",
    ("GET", "/api/v1/question-banks/{bank_id}/export"): "owner_only",
    ("GET", "/api/v1/question-banks/{bank_id}/events"): "owner_only",
}


def _ensure_db_ready() -> None:
    cfg = Config(str(BACKEND_DIR / "alembic.ini"))
    cfg.set_main_option("script_location", str(BACKEND_DIR / "alembic"))
    try:
        command.upgrade(cfg, "head")
    except Exception as exc:
        pytest.skip(f"Postgres unavailable for authorization matrix tests: {exc}")


def _clear_rate_limits() -> None:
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
    _clear_rate_limits()
    yield
    _clear_rate_limits()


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


def test_all_routes_classified_and_documented():
    """Fail immediately if a new router or route is added without an M5 authorization entry."""
    discovered = {
        (method.upper(), path)
        for path, methods in app.openapi()["paths"].items()
        for method in methods
    }
    missing = discovered - set(ROUTE_AUTH_MATRIX)
    extra = set(ROUTE_AUTH_MATRIX) - discovered
    assert not missing, f"Unclassified routes missing from ROUTE_AUTH_MATRIX: {sorted(missing)}"
    assert not extra, f"Stale entries in ROUTE_AUTH_MATRIX no longer on app: {sorted(extra)}"

    matrix_doc = (REPO_ROOT / "docs" / "authorization-matrix.md").read_text(encoding="utf-8")
    for method, path in sorted(ROUTE_AUTH_MATRIX):
        assert f"| `{method}` | `{path}` |" in matrix_doc, (
            f"Route {method} {path} is missing from docs/authorization-matrix.md"
        )


def test_visibility_centralized_and_no_input_exposes_is_demo():
    """Assert R-15: single chunk visibility fragment and no Pydantic input schema exposes `is_demo`."""
    from app.services import retrieval as ret_mod

    retrieval_src = (BACKEND_DIR / "app" / "services" / "retrieval.py").read_text(encoding="utf-8")
    assert "from app.services.visibility import CHUNK_VISIBILITY_SQL" in retrieval_src
    assert "(c.user_id = :uid OR d.is_demo)" not in retrieval_src
    for stmt_name in (
        "VECTOR_SQL",
        "OPENING_SQL",
        "FULL_ORDERED_SQL",
        "EXACT_ITEM_SQL",
        "LEXICAL_SQL",
        "LEXICAL_OR_SQL",
        "VECTOR_PER_DOC_SQL",
        "LEXICAL_PER_DOC_SQL",
        "LEXICAL_OR_PER_DOC_SQL",
    ):
        assert CHUNK_VISIBILITY_SQL in getattr(ret_mod, stmt_name).text

    # Check every router input schema subclassing BaseModel.
    for route in app.routes:
        if isinstance(route, APIRoute):
            for dep in route.dependant.body_params:
                model_cls = getattr(dep, "type_", None)
                if isinstance(model_cls, type) and issubclass(model_cls, BaseModel):
                    assert "is_demo" not in model_cls.model_fields, (
                        f"Input model {model_cls.__name__} must not expose `is_demo`"
                    )


@pytest.mark.asyncio
async def test_cross_tenant_idor_and_actor_matrix(
    client: AsyncClient, db_session: AsyncSession, monkeypatch, tmp_path
):
    """Run every resource route across actors with foreign/mixed/demo ID substitution."""
    async def _fake_pool(_settings):
        class _Pool:
            async def enqueue_job(self, *_args, **_kwargs):
                return None

            async def aclose(self):
                return None

        return _Pool()

    monkeypatch.setattr("app.routers.documents.create_pool", _fake_pool)
    monkeypatch.setattr("app.routers.question_bank.create_pool", _fake_pool)
    monkeypatch.setattr(settings, "llm_provider", "fake")
    monkeypatch.setattr(settings, "embedding_provider", "fake")
    monkeypatch.setattr(settings, "storage_local_path", str(tmp_path))

    u_a_email = f"matrix-a-{uuid.uuid4().hex[:8]}@example.com"
    u_b_email = f"matrix-b-{uuid.uuid4().hex[:8]}@example.com"
    assert (await client.post("/api/v1/auth/register", json={"email": u_a_email, "password": "pw-matrix-1"})).status_code == 200
    assert (await client.post("/api/v1/auth/register", json={"email": u_b_email, "password": "pw-matrix-2"})).status_code == 200
    a_tok = (await client.post("/api/v1/auth/login", json={"email": u_a_email, "password": "pw-matrix-1"})).json()["access_token"]
    b_tok = (await client.post("/api/v1/auth/login", json={"email": u_b_email, "password": "pw-matrix-2"})).json()["access_token"]
    a_uid = decode_token(a_tok)["sub"]
    b_uid = decode_token(b_tok)["sub"]
    a_h = {"Authorization": f"Bearer {a_tok}"}
    b_h = {"Authorization": f"Bearer {b_tok}"}

    b_key_res = await client.post("/api/v1/api-keys", headers=b_h, json={"name": "b-matrix"})
    assert b_key_res.status_code == 200
    b_raw_key = b_key_res.json()["secret"]
    b_xkey_h = {"X-API-Key": b_raw_key}
    b_bearer_key_h = {"Authorization": f"Bearer {b_raw_key}"}

    g_res = await client.post("/api/v1/auth/guest")
    assert g_res.status_code == 200
    g_h = {"Authorization": f"Bearer {g_res.json()['access_token']}"}

    demo_uid = str(uuid.uuid4())
    a_doc, b_doc, demo_doc = str(uuid.uuid4()), str(uuid.uuid4()), str(uuid.uuid4())
    a_conv, a_ext, a_col, b_col, a_bank, a_key = (
        str(uuid.uuid4()), str(uuid.uuid4()), str(uuid.uuid4()),
        str(uuid.uuid4()), str(uuid.uuid4()), str(uuid.uuid4()),
    )

    # Create backing storage files so happy/demo reads return bytes, not 404 from missing disk file.
    for uid, did, body in (
        (a_uid, a_doc, b"User A secret contract text"),
        (b_uid, b_doc, b"User B invoice text"),
        (demo_uid, demo_doc, b"Public demo contract terms"),
    ):
        (tmp_path / uid).mkdir(parents=True, exist_ok=True)
        (tmp_path / uid / f"{did}.txt").write_bytes(body)

    try:
        db_session.add(User(id=demo_uid, email=f"demo-{uuid.uuid4().hex[:8]}@example.com", is_guest=False))
        db_session.add_all([
            Document(
                id=a_doc, user_id=a_uid, name="a_secret.txt", mime_type="text/plain",
                size_bytes=27, file_hash=uuid.uuid4().hex, storage_key=f"{a_uid}/{a_doc}.txt",
                status="ready", page_count=1, chunk_count=1, is_demo=False,
            ),
            Document(
                id=b_doc, user_id=b_uid, name="b_inv.txt", mime_type="text/plain",
                size_bytes=19, file_hash=uuid.uuid4().hex, storage_key=f"{b_uid}/{b_doc}.txt",
                status="ready", page_count=1, chunk_count=1, is_demo=False,
            ),
            Document(
                id=demo_doc, user_id=demo_uid, name="demo_msa.txt", mime_type="text/plain",
                size_bytes=24, file_hash=uuid.uuid4().hex, storage_key=f"{demo_uid}/{demo_doc}.txt",
                status="ready", page_count=1, chunk_count=1, is_demo=True,
            ),
            DocPage(id=str(uuid.uuid4()), document_id=a_doc, page_no=1, text="User A secret", char_count=13, is_scanned=False),
            DocPage(id=str(uuid.uuid4()), document_id=b_doc, page_no=1, text="User B invoice", char_count=14, is_scanned=False),
            DocPage(id=str(uuid.uuid4()), document_id=demo_doc, page_no=1, text="Demo MSA text", char_count=13, is_scanned=False),
            Chunk(
                id=str(uuid.uuid4()), document_id=a_doc, user_id=a_uid, ordinal=0, text="User A secret",
                token_count=3, page_start=1, page_end=1, char_start=0, char_end=13,
                bboxes=[], embedding=[0.0] * settings.embedding_dim,
            ),
            Chunk(
                id=str(uuid.uuid4()), document_id=b_doc, user_id=b_uid, ordinal=0, text="User B invoice",
                token_count=3, page_start=1, page_end=1, char_start=0, char_end=14,
                bboxes=[], embedding=[0.0] * settings.embedding_dim,
            ),
            Chunk(
                id=str(uuid.uuid4()), document_id=demo_doc, user_id=demo_uid, ordinal=0, text="Demo MSA text",
                token_count=3, page_start=1, page_end=1, char_start=0, char_end=13,
                bboxes=[], embedding=[0.0] * settings.embedding_dim,
            ),
            Conversation(id=a_conv, user_id=a_uid, title="A private chat"),
            ConversationDocument(conversation_id=a_conv, document_id=a_doc),
            Message(id=str(uuid.uuid4()), conversation_id=a_conv, role="user", content="Secret?"),
            Summary(id=str(uuid.uuid4()), document_id=a_doc, model="fake", prompt_version="v1", result={"tldr": "A tldr", "key_points": [], "action_items": []}, usage={}),
            Extraction(id=a_ext, document_id=a_doc, user_id=a_uid, name="A extract", schema={}, result={}, status="ready", usage={}),
            Collection(id=a_col, user_id=a_uid, name="A folder"),
            CollectionDocument(collection_id=a_col, document_id=a_doc),
            Collection(id=b_col, user_id=b_uid, name="B folder"),
            QuestionBank(id=a_bank, document_id=a_doc, user_id=a_uid, name="A bank", source="uploaded", status="ready", item_count=1),
            QuestionBankItem(id=str(uuid.uuid4()), bank_id=a_bank, ordinal=1, question="Q?", answer="A", status="ready"),
            ApiKey(id=a_key, user_id=a_uid, name="A key", prefix="dm_ak", key_hash=hash_api_key("dm_a_" + uuid.uuid4().hex)),
        ])
        await db_session.commit()

        # Table of cross-tenant calls targeting User A resources (must return 401 anon, 404 User B JWT & API keys).
        cross_tenant_cases: list[tuple[str, str, dict]] = [
            ("GET", f"/api/v1/documents/{a_doc}", {}),
            ("GET", f"/api/v1/documents/{a_doc}/file", {}),
            ("GET", f"/api/v1/documents/{a_doc}/pages", {}),
            ("GET", f"/api/v1/documents/{a_doc}/preview", {}),
            ("GET", f"/api/v1/documents/{a_doc}/slides", {}),
            ("GET", f"/api/v1/documents/{a_doc}/events", {}),
            ("POST", f"/api/v1/documents/{a_doc}/reprocess", {}),
            ("DELETE", f"/api/v1/documents/{a_doc}", {}),
            ("POST", "/api/v1/chat", {"json": {"document_ids": [a_doc], "question": "secret?"}}),
            ("POST", "/api/v1/chat", {"json": {"document_ids": [b_doc, a_doc], "question": "mixed?"}}),
            ("POST", "/api/v1/chat", {"json": {"document_ids": [b_doc], "conversation_id": a_conv, "question": "hijack?"}}),
            ("POST", "/api/v1/conversations", {"json": {"title": "steal", "document_ids": [a_doc]}}),
            ("POST", "/api/v1/conversations", {"json": {"title": "mixed", "document_ids": [b_doc, a_doc]}}),
            ("GET", f"/api/v1/conversations/{a_conv}/messages", {}),
            ("GET", f"/api/v1/conversations/{a_conv}/export?format=md", {}),
            ("GET", f"/api/v1/conversations/{a_conv}/export?format=pdf", {}),
            ("DELETE", f"/api/v1/conversations/{a_conv}", {}),
            ("POST", f"/api/v1/documents/{a_doc}/summarize", {"json": {}}),
            ("GET", f"/api/v1/documents/{a_doc}/summarize/export?format=pdf", {}),
            ("POST", "/api/v1/summaries/multi", {"json": {"document_ids": [b_doc, a_doc]}}),
            ("POST", "/api/v1/compare", {"json": {"document_ids": [b_doc, a_doc]}}),
            # Regression: Compare with >2 IDs where foreign doc is at index 2 must still 404 wholesale.
            ("POST", "/api/v1/compare", {"json": {"document_ids": [b_doc, demo_doc, a_doc]}}),
            ("POST", f"/api/v1/documents/{a_doc}/extract", {"json": {"preset": "invoice"}}),
            ("GET", f"/api/v1/documents/{a_doc}/extractions", {}),
            ("GET", f"/api/v1/extractions/{a_ext}/export?format=json", {}),
            ("POST", f"/api/v1/documents/{a_doc}/question-bank/upload", {"files": {"files": ("q.txt", b"1. Q?\n", "text/plain")}}),
            ("POST", f"/api/v1/documents/{a_doc}/question-bank/generate", {"json": {"count": 2}}),
            ("POST", f"/api/v1/documents/{a_doc}/question-bank/extract", {}),
            ("GET", f"/api/v1/documents/{a_doc}/question-bank", {}),
            ("GET", f"/api/v1/question-banks/{a_bank}/export?format=json", {}),
            ("GET", f"/api/v1/question-banks/{a_bank}/events", {}),
            ("PATCH", f"/api/v1/collections/{a_col}", {"json": {"name": "hacked"}}),
            ("PATCH", f"/api/v1/collections/{b_col}", {"json": {"document_ids": [a_doc]}}),
            ("POST", "/api/v1/collections", {"json": {"name": "mix", "document_ids": [b_doc, a_doc]}}),
            ("POST", f"/api/v1/collections/{a_col}/documents", {"json": {"document_id": b_doc}}),
            ("POST", f"/api/v1/collections/{b_col}/documents", {"json": {"document_id": a_doc}}),
            ("DELETE", f"/api/v1/collections/{a_col}/documents/{a_doc}", {}),
            ("DELETE", f"/api/v1/collections/{a_col}", {}),
            ("DELETE", f"/api/v1/api-keys/{a_key}", {}),
        ]

        # Test every cross-tenant vector across unauthenticated, JWT, X-API-Key, Bearer API key, and guest.
        for method, path, kwargs in cross_tenant_cases:
            anon_res = await client.request(method, path, **kwargs)
            assert anon_res.status_code == 401, f"Anon {method} {path} returned {anon_res.status_code}"

            for label, hdrs in (
                ("UserB-JWT", b_h),
                ("UserB-XAPIKey", b_xkey_h),
                ("UserB-BearerKey", b_bearer_key_h),
                ("Guest", g_h),
            ):
                res = await client.request(method, path, headers=hdrs, **kwargs)
                assert res.status_code == 404, (
                    f"{label} {method} {path} returned {res.status_code} ({res.text[:120]}) instead of 404"
                )

        # Auth-only utility/export routes must still reject unauthenticated callers with 401.
        for method, path, kwargs in (
            ("GET", "/api/v1/usage", {}),
            ("GET", "/api/v1/auth/me/export", {}),
            ("GET", "/api/v1/models/settings", {}),
            ("POST", "/api/v1/summaries/multi/export", {"json": {"title": "T", "model": "m", "format": "md", "result": {"tldr": "x", "key_points": [], "action_items": []}}}),
            ("POST", "/api/v1/compare/export", {"json": {"doc_a": {"id": "a", "name": "a"}, "doc_b": {"id": "b", "name": "b"}, "summary": "s", "counts": {}, "comparisons": [], "format": "md"}}),
        ):
            r = await client.request(method, path, **kwargs)
            assert r.status_code == 401, f"Anon {method} {path} returned {r.status_code}"

        # List isolation: User B never sees User A's resources in collections/documents/conversations/keys.
        b_docs = (await client.get("/api/v1/documents", headers=b_h)).json()
        assert a_doc not in {d["id"] for d in b_docs}
        assert demo_doc in {d["id"] for d in b_docs}
        b_cols = (await client.get("/api/v1/collections", headers=b_h)).json()
        assert a_col not in {c["id"] for c in b_cols}
        b_convs = (await client.get("/api/v1/conversations", headers=b_h)).json()
        assert a_conv not in {c["id"] for c in b_convs}
        b_keys = (await client.get("/api/v1/api-keys", headers=b_h)).json()
        assert a_key not in {k["id"] for k in b_keys}

        # Demo boundary: readable across users, derived collections/banks stay private, mutations return 403.
        assert (await client.get(f"/api/v1/documents/{demo_doc}", headers=b_h)).status_code == 200
        assert (await client.get(f"/api/v1/documents/{demo_doc}/file", headers=b_h)).status_code == 200
        assert (await client.get(f"/api/v1/documents/{demo_doc}/pages", headers=g_h)).status_code == 200

        b_demo_col = await client.post("/api/v1/collections", headers=b_h, json={"name": "B demo", "document_ids": [demo_doc]})
        assert b_demo_col.status_code == 200
        b_demo_bank = await client.post(
            f"/api/v1/documents/{demo_doc}/question-bank/upload",
            headers=b_h,
            files={"files": ("q.txt", b"1. What is the demo term?\n", "text/plain")},
        )
        assert b_demo_bank.status_code == 200
        b_bank_id = b_demo_bank.json()["id"]

        # User A cannot see User B's collection or question bank created from the shared demo doc.
        assert (await client.patch(f"/api/v1/collections/{b_demo_col.json()['id']}", headers=a_h, json={"name": "x"})).status_code == 404
        assert (await client.get(f"/api/v1/question-banks/{b_bank_id}/export", headers=a_h)).status_code == 404

        # Demo documents remain strictly read-only for every user (including reprocess & delete).
        for hdrs in (a_h, b_h, g_h):
            assert (await client.post(f"/api/v1/documents/{demo_doc}/reprocess", headers=hdrs)).status_code == 403
            assert (await client.delete(f"/api/v1/documents/{demo_doc}", headers=hdrs)).status_code == 403
        assert await db_session.get(Document, demo_doc) is not None
    finally:
        for table_sql in (
            "DELETE FROM question_banks WHERE user_id IN (:a, :b, :d)",
            "DELETE FROM extractions WHERE user_id IN (:a, :b, :d)",
            "DELETE FROM collections WHERE user_id IN (:a, :b, :d)",
            "DELETE FROM conversations WHERE user_id IN (:a, :b, :d)",
            "DELETE FROM api_keys WHERE user_id IN (:a, :b, :d)",
            "DELETE FROM documents WHERE user_id IN (:a, :b, :d)",
            "DELETE FROM users WHERE id IN (:a, :b, :d)",
        ):
            await db_session.execute(text(table_sql), {"a": a_uid, "b": b_uid, "d": demo_uid})
        await db_session.commit()


@pytest.mark.asyncio
async def test_confirmed_m5_hardening_fixes(
    client: AsyncClient, db_session: AsyncSession, monkeypatch, tmp_path
):
    """Verify expired-guest API keys, bounded question-bank reads, is_demo immutability, and full guest claims."""
    async def _fake_pool(_settings):
        class _Pool:
            async def enqueue_job(self, *_args, **_kwargs):
                return None

            async def aclose(self):
                return None

        return _Pool()

    monkeypatch.setattr("app.routers.documents.create_pool", _fake_pool)
    monkeypatch.setattr("app.routers.question_bank.create_pool", _fake_pool)
    monkeypatch.setattr(settings, "storage_local_path", str(tmp_path))

    # 1. Expired guest API key must return 401 across both X-API-Key and Bearer dm_ forms.
    g_res = await client.post("/api/v1/auth/guest")
    g_tok = g_res.json()["access_token"]
    exp_guest_id = decode_token(g_tok)["sub"]
    exp_key_res = await client.post(
        "/api/v1/api-keys", headers={"Authorization": f"Bearer {g_tok}"}, json={"name": "expired"}
    )
    assert exp_key_res.status_code == 200
    exp_raw_key = exp_key_res.json()["secret"]

    exp_user = await db_session.get(User, exp_guest_id)
    assert exp_user is not None
    exp_user.expires_at = datetime.now(UTC) - timedelta(minutes=5)
    await db_session.commit()

    assert (await client.get("/api/v1/usage", headers={"X-API-Key": exp_raw_key})).status_code == 401
    assert (await client.get("/api/v1/documents", headers={"Authorization": f"Bearer {exp_raw_key}"})).status_code == 401

    # 2. Bounded question-bank upload rejects >5MB payload with 413 without OOM.
    live_g = await client.post("/api/v1/auth/guest")
    live_tok = live_g.json()["access_token"]
    live_uid = decode_token(live_tok)["sub"]
    live_h = {"Authorization": f"Bearer {live_tok}"}

    doc_id = ""
    col_id = ""
    guest_raw_key = ""
    claimed_email = f"claimed-{uuid.uuid4().hex[:8]}@example.com"
    try:
        up = await client.post(
            "/api/v1/documents",
            headers=live_h,
            files={"files": ("notes.txt", b"Section one content line.", "text/plain")},
            data={"is_demo": "true"},
        )
        assert up.status_code == 200
        doc_id = up.json()[0]["id"]
        doc_row = await db_session.get(Document, doc_id)
        assert doc_row is not None and doc_row.is_demo is False

        # Oversize upload (>5MB) fails cleanly at 413 before reading unbounded text into memory.
        oversized = b"1. " + (b"a" * (5 * 1024 * 1024 + 64))
        qb_over = await client.post(
            f"/api/v1/documents/{doc_id}/question-bank/upload",
            headers=live_h,
            files={"files": ("huge.txt", oversized, "text/plain")},
        )
        assert qb_over.status_code == 413

        # 3. Guest -> Account claiming migrates API keys, model settings, collections, and keeps summaries linked.
        guest_key_res = await client.post("/api/v1/api-keys", headers=live_h, json={"name": "guest-cli"})
        assert guest_key_res.status_code == 200
        guest_raw_key = guest_key_res.json()["secret"]

        ms = await client.put(
            "/api/v1/models/settings",
            headers=live_h,
            json={"provider": "ollama", "chat_model": "llama3.2", "fast_model": "llama3.2"},
        )
        assert ms.status_code == 200

        col = await client.post(
            "/api/v1/collections", headers=live_h, json={"name": "Guest Folder", "document_ids": [doc_id]}
        )
        assert col.status_code == 200
        col_id = col.json()["id"]

        db_session.add(
            Summary(
                id=str(uuid.uuid4()),
                document_id=doc_id,
                model="fake",
                prompt_version="v1",
                result={"tldr": "Guest doc summary", "key_points": [], "action_items": []},
                usage={},
            )
        )
        await db_session.commit()

        reg = await client.post(
            "/api/v1/auth/register",
            headers=live_h,
            json={"email": claimed_email, "password": "strong-password-1"},
        )
        assert reg.status_code == 200
        claimed_body = reg.json()
        assert claimed_body["claimed"]["documents"] == 1
        assert claimed_body["claimed"]["collections"] == 1
        assert claimed_body["claimed"]["api_keys"] == 1
        assert claimed_body["claimed"]["model_settings"] == 1

        login = await client.post(
            "/api/v1/auth/login",
            json={"email": claimed_email, "password": "strong-password-1"},
        )
        acct_h = {"Authorization": f"Bearer {login.json()['access_token']}"}

        # Claimed collection keeps its document link, claimed API key authenticates as the new account,
        # claimed model settings carry forward, and summary remains readable for the new account.
        acct_cols = (await client.get("/api/v1/collections", headers=acct_h)).json()
        assert any(c["id"] == col_id and doc_id in c["document_ids"] for c in acct_cols)
        assert (await client.get("/api/v1/models/settings", headers=acct_h)).json()["chat_model"] == "llama3.2"
        key_usage = await client.get("/api/v1/usage", headers={"X-API-Key": guest_raw_key})
        assert key_usage.status_code == 200 and key_usage.json()["email"] == claimed_email
        sum_exp = await client.get(f"/api/v1/documents/{doc_id}/summarize/export?format=md", headers=acct_h)
        assert sum_exp.status_code == 200 and "Guest doc summary" in sum_exp.text

        # Old guest JWT no longer owns or can read any of the claimed resources.
        assert (await client.get(f"/api/v1/documents/{doc_id}", headers=live_h)).status_code == 404
        assert (await client.patch(f"/api/v1/collections/{col_id}", headers=live_h, json={"name": "nope"})).status_code == 404
    finally:
        for table_sql in (
            "DELETE FROM collections WHERE user_id = :g OR id = :c",
            "DELETE FROM api_keys WHERE user_id IN (:e, :g) OR prefix = :p",
            "DELETE FROM user_model_settings WHERE user_id IN (:e, :g)",
            "DELETE FROM documents WHERE id = :d OR user_id IN (:e, :g)",
            "DELETE FROM users WHERE id IN (:e, :g) OR email = :em",
        ):
            await db_session.execute(
                text(table_sql),
                {
                    "e": exp_guest_id,
                    "g": live_uid,
                    "c": col_id or "__none__",
                    "d": doc_id or "__none__",
                    "p": (guest_raw_key or "__none__")[:8],
                    "em": claimed_email,
                },
            )
        await db_session.commit()
