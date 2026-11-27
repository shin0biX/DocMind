from __future__ import annotations

from fastapi import APIRouter, HTTPException

router = APIRouter(tags=["chat"])


@router.post("/chat")
async def chat():
    raise HTTPException(status_code=501, detail="M2: chat not implemented yet")
