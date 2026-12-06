"""M8 — security: guest expiry, cache tenancy and background-job tenancy.

M5 proved the HTTP authorization matrix. M8 adds the indirect paths that a route
matrix cannot see:

* guest expiry is enforced on access tokens, not only refreshes and API keys
  (M8-14, found during this phase);
* the multi-summary cache key is tenant scoped, so two users with identical
  documents can never read each other's cached summary;
* a background job derives its tenant from the persisted row (question bank
  owner), not from a client-supplied id, and only writes that tenant's items.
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
    Chunk,
    DocPage,
    Document,
    QuestionBank,
    QuestionBankItem,
    User,
)
from app.routers.summaries import _multi_summary_cache_key
from app.security import decode_token
from app.worker import process_question_bank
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
        pytest.skip(f"Postgres unavailable for M8 security tests: {exc}")


def _clear_rate_limits() -> None:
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


@pytest_asyncio.fixture(autouse=True)
async def _worker_sessionmaker(monkeypatch):
    engine = create_async_engine(settings.database_url, poolclass=NullPool)
    maker = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    monkeypatch.setattr("app.worker.SessionLocal", maker)
    yield maker
    await engine.dispose()


@pytest.fixture(autouse=True)
def _fake_models(monkeypatch):
    monkeypatch.setattr(settings, "llm_provider", "fake")
    monkeypatch.setattr(settings, "embedding_provider", "fake")


@pytest.mark.asyncio
async def test_expired_guest_access_token_is_rejected_everywhere(
    client: AsyncClient, db_session: AsyncSession
):
    """An access token must not outlive the guest session it belongs to."""
    guest = await client.post("/api/v1/auth/guest")
    assert guest.status_code == 200
    token = guest.json()["access_token"]
    guest_id = decode_token(token)["sub"]
    headers = {"Authorization": f"Bearer {token}"}

    # Valid first: the boundary is expiry, not guest status.
    assert (await client.get("/api/v1/usage", headers=headers)).status_code == 200

    user = await db_session.get(User, guest_id)
    assert user is not None
    user.expires_at = datetime.now(UTC) - timedelta(minutes=1)
    await db_session.commit()

    for method, path, kwargs in (
        ("GET", "/api/v1/usage", {}),
        ("GET", "/api/v1/documents", {}),
        ("POST", "/api/v1/chat", {"json": {"document_ids": [], "question": "hi"}}),
        ("GET", "/api/v1/auth/me/export", {}),
        ("POST", "/api/v1/api-keys", {"json": {"name": "too-late"}}),
    ):
        res = await client.request(method, path, headers=headers, **kwargs)
        assert res.status_code == 401, f"expired guest {method} {path} -> {res.status_code}"
        assert "expired" in res.json()["error"]["message"].lower()

    await db_session.execute(text("DELETE FROM api_keys WHERE user_id = :u"), {"u": guest_id})
    await db_session.execute(text("DELETE FROM users WHERE id = :u"), {"u": guest_id})
    await db_session.commit()


def test_multi_summary_cache_key_is_tenant_scoped():
    """Identical documents under two accounts must not share a cache entry."""
    docs = [
        Document(
            id="doc-1",
            user_id="user-a",
            name="a.pdf",
            mime_type="application/pdf",
            size_bytes=1,
            file_hash="h1",
            storage_key="k1",
            status="ready",
            page_count=2,
            chunk_count=3,
        )
    ]
    key_a = _multi_summary_cache_key("user-a", docs, "model-x", "Project")
    key_b = _multi_summary_cache_key("user-b", docs, "model-x", "Project")
    assert key_a.startswith("msum:user-a:")
    assert key_b.startswith("msum:user-b:")
    assert key_a != key_b
    # Deterministic for the same tenant and inputs (cache hits still work).
    assert key_a == _multi_summary_cache_key("user-a", docs, "model-x", "Project")
    # A changed document version is a different key.
    docs[0].chunk_count = 4
    assert _multi_summary_cache_key("user-a", docs, "model-x", "Project") != key_a


@pytest.mark.asyncio
async def test_question_bank_job_only_writes_its_own_tenant(db_session: AsyncSession):
    """The worker derives ownership from the bank row, never from the job arg."""
    owner_a, owner_b = str(uuid.uuid4()), str(uuid.uuid4())
    db_session.add_all([
        User(id=owner_a, email=f"m8-bank-a-{uuid.uuid4().hex[:8]}@example.com", is_guest=False),
        User(id=owner_b, email=f"m8-bank-b-{uuid.uuid4().hex[:8]}@example.com", is_guest=False),
    ])
    doc_a, doc_b = str(uuid.uuid4()), str(uuid.uuid4())
    for owner, doc_id, text_body in (
        (owner_a, doc_a, "The Alpha contract term is twelve months."),
        (owner_b, doc_b, "The Beta contract term is twenty-four months."),
    ):
        db_session.add(
            Document(
                id=doc_id,
                user_id=owner,
                name="contract.txt",
                mime_type="text/plain",
                size_bytes=len(text_body),
                file_hash=uuid.uuid4().hex,
                storage_key=f"{owner}/{doc_id}.txt",
                status="ready",
                page_count=1,
                chunk_count=1,
            )
        )
        db_session.add(
            DocPage(
                id=str(uuid.uuid4()),
                document_id=doc_id,
                page_no=1,
                text=text_body,
                char_count=len(text_body),
                is_scanned=False,
            )
        )
        db_session.add(
            Chunk(
                id=str(uuid.uuid4()),
                document_id=doc_id,
                user_id=owner,
                ordinal=0,
                text=text_body,
                token_count=8,
                page_start=1,
                page_end=1,
                char_start=0,
                char_end=len(text_body),
                bboxes=[],
                embedding=[0.0] * settings.embedding_dim,
            )
        )
    bank_a, bank_b = str(uuid.uuid4()), str(uuid.uuid4())
    db_session.add_all([
        QuestionBank(
            id=bank_a, document_id=doc_a, user_id=owner_a, name="A", source="uploaded",
            status="queued", item_count=1,
        ),
        QuestionBank(
            id=bank_b, document_id=doc_b, user_id=owner_b, name="B", source="uploaded",
            status="queued", item_count=1,
        ),
    ])
    item_a, item_b = str(uuid.uuid4()), str(uuid.uuid4())
    db_session.add_all([
        QuestionBankItem(id=item_a, bank_id=bank_a, ordinal=1, question="What is the term?", status="pending"),
        QuestionBankItem(id=item_b, bank_id=bank_b, ordinal=1, question="What is the term?", status="pending"),
    ])
    await db_session.commit()

    try:
        await process_question_bank(None, bank_a)

        refreshed_a = await db_session.get(QuestionBankItem, item_a, populate_existing=True)
        refreshed_b = await db_session.get(QuestionBankItem, item_b, populate_existing=True)
        bank_a_row = await db_session.get(QuestionBank, bank_a, populate_existing=True)
        assert refreshed_a is not None and refreshed_a.status == "done"
        assert bank_a_row is not None and bank_a_row.status == "ready"
        # The other tenant's bank was not touched by this job.
        assert refreshed_b is not None and refreshed_b.status == "pending"
        assert refreshed_b.answer is None
    finally:
        for owner in (owner_a, owner_b):
            await db_session.execute(
                text("DELETE FROM question_banks WHERE user_id = :u"), {"u": owner}
            )
            await db_session.execute(text("DELETE FROM documents WHERE user_id = :u"), {"u": owner})
            await db_session.execute(text("DELETE FROM users WHERE id = :u"), {"u": owner})
        await db_session.commit()
