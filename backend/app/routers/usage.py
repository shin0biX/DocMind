from __future__ import annotations

from datetime import UTC, datetime, timedelta

from app.config import settings
from app.db import get_db
from app.deps import get_current_user
from app.models import UsageLedger, User
from app.services.budget import cap_for
from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter(tags=["usage"])


def _account_email(user: User | None) -> str | None:
    return user.email if user is not None and user.email else None


@router.get("/usage")
async def usage(user_id: str = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    since = datetime.now(UTC) - timedelta(days=1)
    result = await db.execute(select(UsageLedger).where(UsageLedger.user_id == user_id, UsageLedger.created_at >= since))
    rows = result.scalars().all()
    user = await db.get(User, user_id)
    is_guest = bool(user and user.is_guest)
    by_kind: dict[str, float] = {}
    tokens_today = 0
    for r in rows:
        by_kind[r.kind] = by_kind.get(r.kind, 0.0) + (r.cost_usd or 0.0)
        tokens_today += (r.prompt_tokens or 0) + (r.completion_tokens or 0)
    return {
        "today_usd": sum(by_kind.values()),
        "daily_cap_usd": cap_for(is_guest),
        "is_guest": is_guest,
        "email": _account_email(user),
        "email_verified": bool(user and user.email_verified_at is not None),
        "tokens_today": tokens_today,
        "by_kind": by_kind,
        "max_upload_mb": settings.guest_max_upload_mb if is_guest else settings.max_upload_mb,
        "account_max_upload_mb": settings.max_upload_mb,
        "max_pages": settings.guest_max_pages if is_guest else settings.max_pages,
    }
