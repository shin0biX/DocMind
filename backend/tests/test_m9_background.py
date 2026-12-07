"""M9 — background work must respect a guest session that ended before it ran.

Request-time checks cannot cover a job that was enqueued while the guest was
valid and executes later. Spending a provider call for an expired session is
wasted money and keeps a purged account alive.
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
from app.models import Document, QuestionBank, QuestionBankItem, User
from app.worker import process_question_bank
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
        pytest.skip(f"Postgres unavailable for M9 background tests: {exc}")


@pytest.fixture(scope="module", autouse=True)
def _migrated_db():
    _ensure_db_ready()


@pytest_asyncio.fixture
async def db_session():
    engine = create_async_engine(settings.database_url, poolclass=NullPool)
    maker = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    try:
        async with maker() as session:
            yield session
    finally:
        await engine.dispose()


@pytest_asyncio.fixture(autouse=True)
async def _worker_sessionmaker(monkeypatch):
    engine = create_async_engine(settings.database_url, poolclass=NullPool)
    maker = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    monkeypatch.setattr("app.worker.SessionLocal", maker)
    yield maker
    await engine.dispose()


async def _bank(db: AsyncSession, expired: bool) -> tuple[QuestionBank, str]:
    user_id = str(uuid.uuid4())
    doc_id = str(uuid.uuid4())
    db.add(
        User(
            id=user_id,
            is_guest=True,
            expires_at=datetime.now(UTC) - timedelta(hours=2)
            if expired
            else datetime.now(UTC) + timedelta(hours=2),
        )
    )
    db.add(
        Document(
            id=doc_id,
            user_id=user_id,
            name="notes.txt",
            mime_type="text/plain",
            size_bytes=10,
            file_hash=uuid.uuid4().hex,
            storage_key=f"{user_id}/{doc_id}.txt",
            status="ready",
        )
    )
    bank = QuestionBank(
        id=str(uuid.uuid4()),
        document_id=doc_id,
        user_id=user_id,
        name="questions",
        source="manual",
        status="processing",
        item_count=1,
    )
    db.add(bank)
    db.add(
        QuestionBankItem(
            id=str(uuid.uuid4()),
            bank_id=bank.id,
            ordinal=0,
            question="What is the budget?",
            status="pending",
        )
    )
    await db.commit()
    return bank, user_id


async def _cleanup(db: AsyncSession, user_id: str) -> None:
    await db.execute(text("DELETE FROM users WHERE id = :u"), {"u": user_id})
    await db.commit()


@pytest.mark.asyncio
async def test_question_bank_for_an_expired_guest_is_not_answered(db_session, monkeypatch):
    bank, user_id = await _bank(db_session, expired=True)

    async def _must_not_answer(*_args, **_kwargs):
        raise AssertionError("provider must not be called for an expired guest")

    monkeypatch.setattr("app.worker.answer_question", _must_not_answer)
    try:
        await process_question_bank(None, bank.id)
        status = await db_session.scalar(
            text("SELECT status FROM question_banks WHERE id = :b"), {"b": bank.id}
        )
        assert status == "failed"
        item_status = await db_session.scalar(
            text("SELECT status FROM question_bank_items WHERE bank_id = :b"), {"b": bank.id}
        )
        assert item_status == "pending"
    finally:
        await _cleanup(db_session, user_id)


@pytest.mark.asyncio
async def test_question_bank_for_a_live_guest_still_runs(db_session, monkeypatch):
    bank, user_id = await _bank(db_session, expired=False)
    called = {"n": 0}

    async def _answer(_db, _user_id, _doc_ids, question):
        called["n"] += 1
        return {
            "answer": "The budget is 48500 dollars [1].",
            "headline": "budget",
            "citations": [],
            "grounding": {"supported": 1, "total": 1},
        }

    monkeypatch.setattr("app.worker.answer_question", _answer)
    try:
        await process_question_bank(None, bank.id)
        assert called["n"] == 1
        status = await db_session.scalar(
            text("SELECT status FROM question_banks WHERE id = :b"), {"b": bank.id}
        )
        assert status == "ready"
    finally:
        await _cleanup(db_session, user_id)
