from __future__ import annotations

import json
from datetime import UTC, datetime, timedelta
from pathlib import Path

from app.config import settings
from app.models import UsageLedger, User
from fastapi import HTTPException
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

_PRICES = Path(__file__).resolve().parents[2] / "prices.json"


def price_for(model: str) -> dict | None:
    try:
        prices = json.loads(_PRICES.read_text())
    except Exception:
        return None
    return prices.get(model)


def compute_cost(model: str, prompt_tokens: int, completion_tokens: int) -> float | None:
    p = price_for(model)
    if not p:
        return None
    return (prompt_tokens * p["input"] + completion_tokens * p["output"]) / 1_000_000


def cap_for(is_guest: bool) -> float:
    return settings.guest_daily_cost_cap_usd if is_guest else settings.user_daily_cost_cap_usd


def check_cap(spent_today: float, is_guest: bool) -> bool:
    return spent_today < cap_for(is_guest)


async def spent_today(db: AsyncSession, user_id: str) -> float:
    since = datetime.now(UTC) - timedelta(days=1)
    total = (await db.execute(
        select(func.coalesce(func.sum(UsageLedger.cost_usd), 0.0)).where(
            UsageLedger.user_id == user_id, UsageLedger.created_at >= since
        )
    )).scalar_one()
    return float(total or 0.0)


async def enforce_cap(db: AsyncSession, user_id: str) -> None:
    user = await db.get(User, user_id)
    if not check_cap(await spent_today(db, user_id), bool(user and user.is_guest)):
        raise HTTPException(
            status_code=429,
            detail={
                "error": {
                    "code": "budget_exceeded",
                    "message": "Daily spend cap reached. Try again tomorrow.",
                }
            },
        )
