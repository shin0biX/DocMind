from __future__ import annotations

from datetime import UTC, datetime, timedelta
from uuid import uuid4

from app.config import settings
from app.db import get_db
from app.models import Chunk, Collection, Conversation, Document, Extraction, QuestionBank, User
from app.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)
from fastapi import APIRouter, Depends, HTTPException, Request, Response
from pydantic import BaseModel, EmailStr
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter(prefix="/auth", tags=["auth"])


def _cookie_secure() -> bool:
    return settings.cookie_secure or settings.environment == "production"


class RegisterIn(BaseModel):
    email: EmailStr
    password: str


class LoginIn(BaseModel):
    email: EmailStr
    password: str


def _bearer_user_id(request: Request) -> str | None:
    """Best-effort current user from the Authorization header (registration stays anonymous-friendly)."""
    header = request.headers.get("authorization") or ""
    if not header.lower().startswith("bearer "):
        return None
    try:
        payload = decode_token(header[7:].strip())
    except Exception:
        return None
    if payload.get("type") != "access":
        return None
    return payload.get("sub")


async def _claim_guest_content(db: AsyncSession, guest_id: str, user_id: str) -> dict[str, int]:
    """Hand a guest's uploads, chats and extractions to the account that just signed up."""
    claimed: dict[str, int] = {}
    for name, model in (
        ("documents", Document),
        ("chunks", Chunk),
        ("conversations", Conversation),
        ("extractions", Extraction),
        ("question_banks", QuestionBank),
        ("collections", Collection),
    ):
        result = await db.execute(
            update(model).where(model.user_id == guest_id).values(user_id=user_id)
        )
        claimed[name] = int(result.rowcount or 0)
    return claimed


@router.post("/register")
async def register(body: RegisterIn, request: Request, db: AsyncSession = Depends(get_db)):
    email = body.email.strip().lower()
    existing = await db.execute(select(User).where(User.email == email))
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=409, detail="Email already registered")
    user = User(id=str(uuid4()), email=email, password_hash=hash_password(body.password))
    db.add(user)

    # If the caller is still on an anonymous guest session, move their work onto the new account
    # instead of leaving it behind on a session that expires in 24 hours.
    claimed = {"documents": 0, "chunks": 0, "conversations": 0, "extractions": 0,
               "question_banks": 0, "collections": 0}
    guest_id = _bearer_user_id(request)
    if guest_id:
        guest = await db.get(User, guest_id)
        if guest is not None and guest.is_guest:
            claimed = await _claim_guest_content(db, guest.id, user.id)

    await db.commit()
    return {"id": user.id, "email": user.email, "claimed": claimed}


@router.post("/login")
async def login(body: LoginIn, response: Response, db: AsyncSession = Depends(get_db)):
    email = body.email.strip().lower()
    result = await db.execute(select(User).where(User.email == email))
    user = result.scalar_one_or_none()
    if not user or not user.password_hash or not verify_password(body.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    response.set_cookie(
        "refresh_token",
        create_refresh_token(user.id),
        httponly=True,
        samesite="lax",
        secure=_cookie_secure(),
    )
    return {"access_token": create_access_token(user.id)}


@router.post("/guest")
async def guest(response: Response, db: AsyncSession = Depends(get_db)):
    user = User(
        id=str(uuid4()),
        is_guest=True,
        expires_at=datetime.now(UTC) + timedelta(hours=24),
    )
    db.add(user)
    await db.commit()
    response.set_cookie(
        "refresh_token",
        create_refresh_token(user.id),
        httponly=True,
        samesite="lax",
        secure=_cookie_secure(),
    )
    return {"access_token": create_access_token(user.id)}


@router.post("/refresh")
async def refresh(request: Request, response: Response, db: AsyncSession = Depends(get_db)):
    token = request.cookies.get("refresh_token")
    if not token:
        raise HTTPException(status_code=401, detail="No refresh session")
    try:
        payload = decode_token(token)
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid refresh token")
    if payload.get("type") != "refresh":
        raise HTTPException(status_code=401, detail="Invalid refresh token")
    user = await db.get(User, payload["sub"])
    if not user:
        raise HTTPException(status_code=401, detail="Unknown session")
    if user.is_guest and user.expires_at is not None:
        expires_at = user.expires_at
        if expires_at.tzinfo is None:
            expires_at = expires_at.replace(tzinfo=UTC)
        if expires_at < datetime.now(UTC):
            raise HTTPException(status_code=401, detail="Guest session expired")
    response.set_cookie(
        "refresh_token",
        create_refresh_token(user.id),
        httponly=True,
        samesite="lax",
        secure=_cookie_secure(),
    )
    return {"access_token": create_access_token(user.id)}


@router.post("/logout")
async def logout(response: Response):
    response.delete_cookie("refresh_token", samesite="lax", secure=_cookie_secure())
    return {"ok": True}
