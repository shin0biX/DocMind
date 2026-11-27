from __future__ import annotations

from fastapi import APIRouter, HTTPException

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register")
async def register():
    raise HTTPException(status_code=501, detail="M1: auth not implemented yet")


@router.post("/login")
async def login():
    raise HTTPException(status_code=501, detail="M1: auth not implemented yet")


@router.post("/guest")
async def guest():
    raise HTTPException(status_code=501, detail="M1: guest sessions not implemented yet")


@router.post("/refresh")
async def refresh():
    raise HTTPException(status_code=501, detail="M1: auth not implemented yet")


@router.post("/logout")
async def logout():
    raise HTTPException(status_code=501, detail="M1: auth not implemented yet")