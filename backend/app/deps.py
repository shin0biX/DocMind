from __future__ import annotations

from fastapi import Depends, Header, HTTPException

from app.db import get_db
from app.security import decode_token


async def get_current_user(authorization: str | None = Header(None)) -> str:
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(status_code=401, detail="Not authenticated")
    token = authorization.split(" ", 1)[1]
    try:
        payload = decode_token(token)
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid token")
    return payload["sub"]


__all__ = ["get_db", "get_current_user"]