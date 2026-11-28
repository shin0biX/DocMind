from __future__ import annotations

from datetime import UTC, datetime, timedelta

from app.db import get_db
from app.deps import get_current_user
from app.models import UsageLedger
from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter(tags=["usage"])


@router.get("/usage")
async def usage(user_id: str = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    since = datetime.now(UTC) - timedelta(days=1)
    result = await db.execute(select(UsageLedger).where(UsageLedger.user_id == user_id, UsageLedger.created_at >= since))
    rows = result.scalars().all()
    by_kind: dict[str, float] = {}
    for r in rows:
        by_kind[r.kind] = by_kind.get(r.kind, 0.0) + (r.cost_usd or 0.0)
    return {"today_usd": sum(by_kind.values()), "by_kind": by_kind}
