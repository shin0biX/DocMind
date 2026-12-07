from __future__ import annotations

import secrets
import uuid

from app.config import settings
from app.db import get_db
from app.deps import get_current_user
from app.models import api_keys
from app.security import hash_api_key
from app.services.ratelimit import check_rate_limit
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter(prefix="/api-keys", tags=["api-keys"])


class KeyIn(BaseModel):
    name: str = Field(default="default", max_length=64)


async def _enforce_management_limit(user_id: str) -> None:
    """Throttle credential mutations per account.

    Fails open when Redis is unavailable (the limiter must not take key
    management offline), and is keyed on the authenticated user rather than a
    forwarded address, so a spoofed header cannot pick a fresh bucket.
    """
    allowed, _ = await check_rate_limit(
        f"user:{user_id}",
        scope="apikeys",
        limit=settings.api_key_management_per_min,
        window_seconds=60,
    )
    if not allowed:
        raise HTTPException(
            status_code=429,
            detail={
                "error": {
                    "code": "rate_limited",
                    "message": "Too many API key changes. Try again in a minute.",
                }
            },
            headers={"Retry-After": "60"},
        )


@router.post("")
async def create_key(body: KeyIn, user_id: str = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    await _enforce_management_limit(user_id)
    # New keys carry the `rc_` brand prefix. Existing `dm_` keys keep working:
    # authentication is the hash lookup, the prefix is only a routing hint.
    raw = "rc_" + secrets.token_urlsafe(32)
    prefix = raw[:8]
    key = api_keys.ApiKey(id=str(uuid.uuid4()), user_id=user_id, name=body.name.strip() or "default",
                          prefix=prefix, key_hash=hash_api_key(raw))
    db.add(key)
    await db.commit()
    return {"id": key.id, "name": key.name, "prefix": prefix, "secret": raw}


@router.get("")
async def list_keys(user_id: str = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(api_keys.ApiKey).where(api_keys.ApiKey.user_id == user_id))
    return [{"id": k.id, "name": k.name, "prefix": k.prefix, "last_used_at": k.last_used_at} for k in result.scalars().all()]


@router.delete("/{key_id}")
async def delete_key(key_id: str, user_id: str = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    await _enforce_management_limit(user_id)
    key = await db.get(api_keys.ApiKey, key_id)
    if not key or key.user_id != user_id:
        raise HTTPException(status_code=404, detail="API key not found")
    await db.delete(key)
    await db.commit()
    return {"ok": True}
