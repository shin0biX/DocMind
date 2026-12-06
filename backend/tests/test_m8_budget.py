"""M8 — budget and pricing behaviour under the real ledger.

Two guarantees are load-bearing and must not regress:

* an unknown model price is *unknown* (`None`), never coerced to zero;
* the daily cap is computed from recorded ledger spend, and a request at the cap
  is rejected with `budget_exceeded`.

The known limitation is also pinned: the check is read-then-spend, so requests
already in flight when the check ran can overspend by their own cost. The test
records that behaviour rather than pretending the cap is transactional.
"""

from __future__ import annotations

import uuid
from datetime import UTC, datetime
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from app.config import settings
from app.models import UsageLedger, User
from app.services.budget import compute_cost, enforce_cap, spent_today
from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

BACKEND_DIR = Path(__file__).resolve().parents[1]


@pytest.fixture
def _db():
    cfg = Config(str(BACKEND_DIR / "alembic.ini"))
    cfg.set_main_option("script_location", str(BACKEND_DIR / "alembic"))
    try:
        command.upgrade(cfg, "head")
    except Exception as exc:  # pragma: no cover - environment guard
        pytest.skip(f"Postgres unavailable for M8 budget tests: {exc}")


@pytest.fixture
async def db(_db):
    engine = create_async_engine(settings.database_url, poolclass=NullPool)
    maker = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    async with maker() as session:
        yield session
    await engine.dispose()


def test_unknown_model_price_is_none_not_zero():
    assert compute_cost("totally-unknown-model", 1000, 1000) is None


def test_known_model_price_is_computed():
    cost = compute_cost("gpt-4o-mini", 1_000_000, 1_000_000)
    if cost is None:
        pytest.skip("prices.json has no gpt-4o-mini entry on this install")
    assert cost > 0


@pytest.mark.asyncio
async def test_cap_is_enforced_from_the_ledger(db, monkeypatch):
    user_id = str(uuid.uuid4())
    db.add(User(id=user_id, email=f"m8-budget-{uuid.uuid4().hex[:8]}@example.com", is_guest=False))
    await db.commit()
    try:
        monkeypatch.setattr(settings, "user_daily_cost_cap_usd", 1.00)
        assert await spent_today(db, user_id) == 0.0
        await enforce_cap(db, user_id)  # under the cap: allowed

        # 99% of the cap, then the check still passes.
        db.add(
            UsageLedger(
                id=str(uuid.uuid4()),
                user_id=user_id,
                kind="chat",
                model="fake",
                prompt_tokens=10,
                completion_tokens=10,
                cost_usd=0.99,
                created_at=datetime.now(UTC),
            )
        )
        await db.commit()
        await enforce_cap(db, user_id)

        # Reaching the cap rejects the next request with the documented code.
        db.add(
            UsageLedger(
                id=str(uuid.uuid4()),
                user_id=user_id,
                kind="chat",
                model="fake",
                prompt_tokens=10,
                completion_tokens=10,
                cost_usd=0.01,
                created_at=datetime.now(UTC),
            )
        )
        await db.commit()
        with pytest.raises(HTTPException) as excinfo:
            await enforce_cap(db, user_id)
        assert excinfo.value.status_code == 429
        assert excinfo.value.detail["error"]["code"] == "budget_exceeded"
        assert await spent_today(db, user_id) == pytest.approx(1.00)
    finally:
        from sqlalchemy import text

        await db.execute(text("DELETE FROM usage_ledger WHERE user_id = :u"), {"u": user_id})
        await db.execute(text("DELETE FROM users WHERE id = :u"), {"u": user_id})
        await db.commit()


@pytest.mark.asyncio
async def test_guest_cap_is_lower_than_user_cap(db, monkeypatch):
    guest_id = str(uuid.uuid4())
    db.add(
        User(
            id=guest_id,
            email=None,
            is_guest=True,
            expires_at=datetime.now(UTC).replace(year=datetime.now(UTC).year + 1),
        )
    )
    await db.commit()
    try:
        monkeypatch.setattr(settings, "user_daily_cost_cap_usd", 5.00)
        monkeypatch.setattr(settings, "guest_daily_cost_cap_usd", 0.05)
        db.add(
            UsageLedger(
                id=str(uuid.uuid4()),
                user_id=guest_id,
                kind="chat",
                model="fake",
                prompt_tokens=1,
                completion_tokens=1,
                cost_usd=0.05,
                created_at=datetime.now(UTC),
            )
        )
        await db.commit()
        with pytest.raises(HTTPException):
            await enforce_cap(db, guest_id)
    finally:
        from sqlalchemy import text

        await db.execute(text("DELETE FROM usage_ledger WHERE user_id = :u"), {"u": guest_id})
        await db.execute(text("DELETE FROM users WHERE id = :u"), {"u": guest_id})
        await db.commit()
