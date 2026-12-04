from __future__ import annotations

import hashlib
import logging
import secrets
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
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter(prefix="/auth", tags=["auth"])
logger = logging.getLogger(__name__)

PASSWORD_MIN_LENGTH = 8


def _cookie_secure() -> bool:
    return settings.cookie_secure or settings.environment == "production"


class RegisterIn(BaseModel):
    email: EmailStr
    password: str


class LoginIn(BaseModel):
    email: EmailStr
    password: str


class ForgotPasswordIn(BaseModel):
    email: EmailStr


class ResetPasswordIn(BaseModel):
    token: str = Field(min_length=8, max_length=256)
    password: str = Field(min_length=PASSWORD_MIN_LENGTH, max_length=256)


def _reset_hash(token: str) -> str:
    return hashlib.sha256(token.strip().encode()).hexdigest()


def _as_utc(value: datetime | None) -> datetime | None:
    if value is None:
        return None
    return value if value.tzinfo is not None else value.replace(tzinfo=UTC)


def _issue_session(response: Response, user: User) -> None:
    response.set_cookie(
        "refresh_token",
        create_refresh_token(user.id, user.session_version or 0),
        httponly=True,
        samesite="lax",
        secure=_cookie_secure(),
    )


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
    _issue_session(response, user)
    return {"access_token": create_access_token(user.id)}


@router.post("/password/forgot")
async def forgot_password(body: ForgotPasswordIn, db: AsyncSession = Depends(get_db)):
    """Issue a single-use reset token. Always returns the same shape so emails cannot be probed."""
    email = body.email.strip().lower()
    user = (await db.execute(select(User).where(User.email == email))).scalar_one_or_none()
    payload: dict = {"ok": True, "delivered": False, "reset_token": None}
    if user is not None and user.password_hash:
        token = secrets.token_urlsafe(32)
        user.password_reset_hash = _reset_hash(token)
        user.password_reset_expires_at = datetime.now(UTC) + timedelta(
            minutes=settings.password_reset_ttl_minutes
        )
        await db.commit()
        # Email delivery is not wired up yet. Until it is, development builds hand the link back
        # so the flow can be completed; production never returns a token to the caller.
        if settings.environment != "production":
            payload["reset_token"] = token
        else:
            logger.warning("password_reset_requested_without_email_delivery")
    return payload


@router.post("/password/reset")
async def reset_password(
    body: ResetPasswordIn, response: Response, db: AsyncSession = Depends(get_db)
):
    token_hash = _reset_hash(body.token)
    user = (
        await db.execute(select(User).where(User.password_reset_hash == token_hash))
    ).scalar_one_or_none()
    if user is None:
        raise HTTPException(status_code=400, detail="This reset link is invalid or already used")
    expires_at = _as_utc(user.password_reset_expires_at)
    if expires_at is None or expires_at < datetime.now(UTC):
        user.password_reset_hash = None
        user.password_reset_expires_at = None
        await db.commit()
        raise HTTPException(status_code=400, detail="This reset link has expired")

    user.password_hash = hash_password(body.password)
    user.password_reset_hash = None
    user.password_reset_expires_at = None
    # Bumping the session version invalidates every refresh token issued before the reset.
    user.session_version = int(user.session_version or 0) + 1
    await db.commit()
    _issue_session(response, user)
    return {"access_token": create_access_token(user.id), "email": user.email}


@router.post("/guest")
async def guest(response: Response, db: AsyncSession = Depends(get_db)):
    user = User(
        id=str(uuid4()),
        is_guest=True,
        expires_at=datetime.now(UTC) + timedelta(hours=24),
    )
    db.add(user)
    await db.commit()
    _issue_session(response, user)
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
    if int(payload.get("sv", 0)) != int(user.session_version or 0):
        raise HTTPException(
            status_code=401, detail="Session ended by a password change; sign in again"
        )
    if user.is_guest and user.expires_at is not None:
        expires_at = user.expires_at
        if expires_at.tzinfo is None:
            expires_at = expires_at.replace(tzinfo=UTC)
        if expires_at < datetime.now(UTC):
            raise HTTPException(status_code=401, detail="Guest session expired")
    _issue_session(response, user)
    return {"access_token": create_access_token(user.id)}


@router.post("/logout")
async def logout(response: Response):
    response.delete_cookie("refresh_token", samesite="lax", secure=_cookie_secure())
    return {"ok": True}
