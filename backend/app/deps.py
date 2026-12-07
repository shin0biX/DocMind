from __future__ import annotations

from datetime import UTC, datetime

from app.db import get_db
from app.models import ApiKey, User
from app.security import decode_token, hash_api_key
from fastapi import Depends, Header, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession


async def _user_from_api_key(raw_key: str, db: AsyncSession) -> str:
    result = await db.execute(select(ApiKey).where(ApiKey.key_hash == hash_api_key(raw_key)))
    key = result.scalar_one_or_none()
    if not key:
        raise HTTPException(status_code=401, detail="Invalid API key")
    user = await db.get(User, key.user_id)
    if user is None:
        raise HTTPException(status_code=401, detail="Session no longer valid")
    if user.is_guest and user.expires_at is not None:
        expires_at = user.expires_at if user.expires_at.tzinfo else user.expires_at.replace(tzinfo=UTC)
        if expires_at < datetime.now(UTC):
            raise HTTPException(status_code=401, detail="Guest session expired")
    key.last_used_at = datetime.now(UTC)
    await db.commit()
    return key.user_id


async def get_current_user(
    authorization: str | None = Header(None),
    x_api_key: str | None = Header(None, alias="X-API-Key"),
    db: AsyncSession = Depends(get_db),
) -> str:
    if x_api_key:
        return await _user_from_api_key(x_api_key.strip(), db)

    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(status_code=401, detail="Not authenticated")

    token = authorization.split(" ", 1)[1].strip()
    # `rc_` is the current API-key brand prefix; `dm_` keys issued before M9 keep
    # authenticating during the documented transition. Prefixes only route a
    # credential to the hash lookup — they never authenticate on their own.
    if token.startswith(("rc_", "dm_")):
        return await _user_from_api_key(token, db)

    try:
        payload = decode_token(token)
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid token")
    if payload.get("type", "access") != "access":
        raise HTTPException(status_code=401, detail="Invalid token")
    user_id = payload["sub"]
    # A signed access token outlives the account it names: without this lookup a deleted
    # account keeps working until the token expires.
    user = await db.get(User, user_id)
    if user is None:
        raise HTTPException(status_code=401, detail="Session no longer valid")
    # Guest expiry applies to access tokens too, not only to refreshes and API
    # keys: otherwise a guest whose session ended keeps a 15-minute window of use.
    if user.is_guest and user.expires_at is not None:
        expires_at = user.expires_at if user.expires_at.tzinfo else user.expires_at.replace(tzinfo=UTC)
        if expires_at < datetime.now(UTC):
            raise HTTPException(status_code=401, detail="Guest session expired")
    return user_id


__all__ = ["get_current_user", "get_db"]