from __future__ import annotations

import hashlib
import hmac
import logging
import secrets
from contextlib import suppress
from datetime import UTC, datetime, timedelta
from uuid import uuid4

from app.config import settings
from app.db import get_db
from app.deps import get_current_user
from app.models import (
    ApiKey,
    Chunk,
    Collection,
    Conversation,
    Document,
    Extraction,
    QuestionBank,
    User,
    UserModelSettings,
)
from app.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)
from app.services.cache import delete_prefix as cache_delete_prefix
from app.services.email import (
    delivery_enabled,
    send_email_verification,
    send_password_reset,
)
from app.services.ratelimit import shared_redis
from fastapi import APIRouter, Depends, HTTPException, Request, Response
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter(prefix="/auth", tags=["auth"])
logger = logging.getLogger(__name__)

PASSWORD_MIN_LENGTH = 8
# Double-submit CSRF: a readable cookie plus a header on cookie-authenticated
# state changes. SameSite=Lax is a helpful default, not a substitute, because a
# same-site subdomain or a browser that ignores it can still send the cookie.
CSRF_COOKIE = "csrf_token"
CSRF_HEADER = "x-csrf-token"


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


class VerifyEmailIn(BaseModel):
    token: str = Field(min_length=8, max_length=256)


async def _cooldown(bucket: str, key: str, seconds: int) -> bool:
    """True when this key already acted within the window, so the caller should stay quiet."""
    client = shared_redis()
    if client is None:
        return False
    redis_key = f"auth:{bucket}:{key}"
    try:
        if await client.get(redis_key):
            return True
        await client.set(redis_key, "1", ex=seconds)
    except Exception:
        return False
    return False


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
        path="/",
    )
    # Rotated with every session issuance, so a token captured from an earlier
    # response cannot be replayed against a later refresh.
    response.set_cookie(
        CSRF_COOKIE,
        secrets.token_urlsafe(32),
        httponly=False,
        samesite="lax",
        secure=_cookie_secure(),
        path="/",
    )


def _allowed_origins() -> set[str]:
    return {o.strip().rstrip("/") for o in settings.cors_origins.split(",") if o.strip()}


def _check_csrf(request: Request) -> None:
    """Reject a cookie-authenticated mutation unless it proves same-origin intent.

    Origin is checked first (a browser always sends it on a cross-site POST, so
    an attacker cannot suppress it), then the double-submit token is compared in
    constant time. A request with no Origin header still needs a matching token,
    so non-browser clients are not silently exempt.
    """
    origin = (request.headers.get("origin") or "").strip().rstrip("/")
    if origin and origin not in _allowed_origins():
        raise HTTPException(
            status_code=403,
            detail={
                "error": {
                    "code": "forbidden_origin",
                    "message": "Request origin is not allowed",
                }
            },
        )
    cookie = request.cookies.get(CSRF_COOKIE) or ""
    supplied = request.headers.get(CSRF_HEADER) or ""
    if not cookie or not supplied or not hmac.compare_digest(cookie, supplied):
        raise HTTPException(
            status_code=403,
            detail={
                "error": {
                    "code": "csrf_failed",
                    "message": "Missing or invalid CSRF token",
                }
            },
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
    """Hand a guest's uploads, chats, extractions, keys and settings to the account that just signed up."""
    claimed: dict[str, int] = {}
    for name, model in (
        ("documents", Document),
        ("chunks", Chunk),
        ("conversations", Conversation),
        ("extractions", Extraction),
        ("question_banks", QuestionBank),
        ("collections", Collection),
        ("api_keys", ApiKey),
    ):
        result = await db.execute(
            update(model).where(model.user_id == guest_id).values(user_id=user_id)
        )
        claimed[name] = int(result.rowcount or 0)
    if await db.get(UserModelSettings, user_id) is None:
        settings_res = await db.execute(
            update(UserModelSettings)
            .where(UserModelSettings.user_id == guest_id)
            .values(user_id=user_id)
        )
        claimed["model_settings"] = int(settings_res.rowcount or 0)
    else:
        claimed["model_settings"] = 0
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
    claimed = {
        "documents": 0,
        "chunks": 0,
        "conversations": 0,
        "extractions": 0,
        "question_banks": 0,
        "collections": 0,
        "api_keys": 0,
        "model_settings": 0,
    }
    claimed_guest_id: str | None = None
    guest_id = _bearer_user_id(request)
    if guest_id:
        guest = await db.get(User, guest_id)
        if guest is not None and guest.is_guest:
            claimed = await _claim_guest_content(db, guest.id, user.id)
            claimed_guest_id = guest.id

    await db.commit()
    if claimed_guest_id:
        with suppress(Exception):
            await cache_delete_prefix(f"msum:{claimed_guest_id}:")

    # No mail account is required to use Recto: without a provider the account works and the
    # user can ask for the link later from the account panel.
    verification_sent = False
    if delivery_enabled():
        verification_sent = await _issue_email_verification(db, user)
    return {
        "id": user.id,
        "email": user.email,
        "claimed": claimed,
        "verification_sent": verification_sent,
    }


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
        delivered = False
        if delivery_enabled() and not await _cooldown("pwreset", email, 60):
            delivered = await send_password_reset(
                user.email or email, token, settings.password_reset_ttl_minutes
            )
        payload["delivered"] = delivered
        if not delivered and settings.environment != "production":
            # No provider configured: hand the link back so development can finish the flow.
            # Production never returns a token to the caller, and a failed send stays silent.
            payload["reset_token"] = token
        elif not delivered:
            logger.warning("password_reset_requested_without_delivery")
    return payload


async def _issue_email_verification(db: AsyncSession, user: User) -> bool:
    token = secrets.token_urlsafe(32)
    user.email_verify_hash = _reset_hash(token)
    user.email_verify_expires_at = datetime.now(UTC) + timedelta(
        minutes=settings.email_verify_ttl_minutes
    )
    await db.commit()
    if not user.email:
        return False
    return await send_email_verification(
        user.email, token, settings.email_verify_ttl_minutes
    )


@router.post("/verify/request")
async def request_email_verification(
    user_id: str = Depends(get_current_user), db: AsyncSession = Depends(get_db)
):
    user = await db.get(User, user_id)
    if user is None or not user.email:
        raise HTTPException(status_code=400, detail="This session has no email to verify")
    if user.email_verified_at is not None:
        return {"ok": True, "already_verified": True, "sent": False}
    if await _cooldown("verifyreq", user_id, 60):
        return {"ok": True, "already_verified": False, "sent": True}
    sent = await _issue_email_verification(db, user)
    return {"ok": True, "already_verified": False, "sent": sent}


@router.post("/verify")
async def verify_email(body: VerifyEmailIn, db: AsyncSession = Depends(get_db)):
    user = (
        await db.execute(select(User).where(User.email_verify_hash == _reset_hash(body.token)))
    ).scalar_one_or_none()
    if user is None:
        raise HTTPException(status_code=400, detail="This verification link is invalid or used")
    expires_at = _as_utc(user.email_verify_expires_at)
    if expires_at is None or expires_at < datetime.now(UTC):
        user.email_verify_hash = None
        user.email_verify_expires_at = None
        await db.commit()
        raise HTTPException(status_code=400, detail="This verification link has expired")
    user.email_verified_at = datetime.now(UTC)
    user.email_verify_hash = None
    user.email_verify_expires_at = None
    await db.commit()
    return {"ok": True, "email": user.email}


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
    _check_csrf(request)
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
async def logout(request: Request, response: Response):
    # Logout is a cookie-authenticated state change too; without this an attacker
    # could sign a user out from a third-party page.
    if request.cookies.get("refresh_token"):
        _check_csrf(request)
    response.delete_cookie("refresh_token", samesite="lax", secure=_cookie_secure(), path="/")
    response.delete_cookie(CSRF_COOKIE, samesite="lax", secure=_cookie_secure(), path="/")
    return {"ok": True}
