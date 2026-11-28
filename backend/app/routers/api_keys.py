from __future__ import annotations

import secrets
import uuid

from app.db import get_db
from app.deps import get_current_user
from app.models import api_keys
from app.security import hash_api_key
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter(prefix="/api-keys", tags=["api-keys"])


class KeyIn(BaseModel):
    name: str = "default"


@router.post("")
async def create_key(body: KeyIn, user_id: str = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    raw = "dm_" + secrets.token_urlsafe(32)
    prefix = raw[:8]
    key = api_keys.ApiKey(id=str(uuid.uuid4()), user_id=user_id, name=body.name,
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
    key = await db.get(api_keys.ApiKey, key_id)
    if not key or key.user_id != user_id:
        raise HTTPException(status_code=404, detail="API key not found")
    await db.delete(key)
    await db.commit()
    return {"ok": True}
