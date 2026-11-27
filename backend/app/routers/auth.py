from __future__ import annotations

from datetime import datetime, timedelta, timezone
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, Response
from pydantic import BaseModel, EmailStr
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.db import get_db
from app.models import User
from app.security import create_access_token, create_refresh_token, hash_password, verify_password

router = APIRouter(prefix="/auth", tags=["auth"])


class RegisterIn(BaseModel):
    email: EmailStr
    password: str


class LoginIn(BaseModel):
    email: EmailStr
    password: str


@router.post("/register")
async def register(body: RegisterIn, db: AsyncSession = Depends(get_db)):
    existing = await db.execute(select(User).where(User.email == body.email))
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=409, detail="Email already registered")
    user = User(id=str(uuid4()), email=body.email, password_hash=hash_password(body.password))
    db.add(user)
    await db.commit()
    return {"id": user.id, "email": user.email}


@router.post("/login")
async def login(body: LoginIn, response: Response, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.email == body.email))
    user = result.scalar_one_or_none()
    if not user or not user.password_hash or not verify_password(body.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    response.set_cookie("refresh_token", create_refresh_token(user.id), httponly=True, samesite="lax")
    return {"access_token": create_access_token(user.id)}


@router.post("/guest")
async def guest(response: Response, db: AsyncSession = Depends(get_db)):
    user = User(
        id=str(uuid4()),
        is_guest=True,
        expires_at=datetime.now(timezone.utc) + timedelta(hours=24),
    )
    db.add(user)
    await db.commit()
    response.set_cookie("refresh_token", create_refresh_token(user.id), httponly=True, samesite="lax")
    return {"access_token": create_access_token(user.id)}


@router.post("/refresh")
async def refresh():
    raise HTTPException(status_code=501, detail="Use /login or /guest to obtain a token")


@router.post("/logout")
async def logout(response: Response):
    response.delete_cookie("refresh_token")
    return {"ok": True}
