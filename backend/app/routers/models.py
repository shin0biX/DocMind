from __future__ import annotations

import httpx
from app.db import get_db
from app.deps import get_current_user
from app.models.user_model_settings import UserModelSettings
from app.services.model_config import (
    SUPPORTED_PROVIDERS,
    decrypt_secret,
    default_runtime_config,
    discover_models,
    encrypt_secret,
    mask_secret,
    provider_catalog,
    server_key_for,
)
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter(prefix="/models", tags=["models"])


class DiscoverIn(BaseModel):
    provider: str
    api_key: str | None = None


class ModelSettingsIn(BaseModel):
    provider: str
    chat_model: str
    fast_model: str | None = None
    vision_model: str | None = None
    api_key: str | None = None
    clear_key: bool = False


def _serialize_settings(row: UserModelSettings | None) -> dict:
    defaults = default_runtime_config()
    if row is None:
        return {
            "provider": defaults.provider,
            "chat_model": defaults.chat_model,
            "fast_model": defaults.fast_model,
            "vision_model": defaults.vision_model or defaults.chat_model,
            "is_custom": False,
            "has_custom_key": False,
            "key_hint": None,
            "providers": provider_catalog(),
        }
    return {
        "provider": row.provider,
        "chat_model": row.chat_model,
        "fast_model": row.fast_model,
        "vision_model": row.vision_model or row.chat_model,
        "is_custom": True,
        "has_custom_key": bool(row.encrypted_api_key),
        "key_hint": row.key_hint,
        "providers": provider_catalog(),
    }


@router.get("/settings")
async def get_model_settings(
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    row = await db.get(UserModelSettings, user_id)
    return _serialize_settings(row)


@router.post("/discover")
async def discover_provider_models(
    body: DiscoverIn,
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    provider = body.provider.strip()
    if provider not in SUPPORTED_PROVIDERS:
        raise HTTPException(status_code=400, detail=f"Unsupported provider: {provider}")

    supplied_key = (body.api_key or "").strip() or None
    if not supplied_key:
        row = await db.get(UserModelSettings, user_id)
        if row and row.provider == provider and row.encrypted_api_key:
            supplied_key = decrypt_secret(row.encrypted_api_key)

    try:
        models = await discover_models(provider, supplied_key)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except httpx.HTTPStatusError as exc:
        status = exc.response.status_code
        msg = "Provider rejected API key" if status in {401, 403} else f"Provider returned HTTP {status}"
        raise HTTPException(status_code=502, detail=msg)
    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail=f"Could not fetch models from {provider}: {type(exc).__name__}",
        )

    return {"provider": provider, "models": models}


@router.put("/settings")
async def update_model_settings(
    body: ModelSettingsIn,
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    provider = body.provider.strip()
    if provider not in SUPPORTED_PROVIDERS:
        raise HTTPException(status_code=400, detail=f"Unsupported provider: {provider}")

    chat_model = body.chat_model.strip()
    if not chat_model:
        raise HTTPException(status_code=400, detail="chat_model is required")
    fast_model = (body.fast_model or "").strip() or chat_model
    vision_model = (body.vision_model or "").strip() or chat_model

    row = await db.get(UserModelSettings, user_id)
    raw_key = (body.api_key or "").strip() or None

    encrypted = None if body.clear_key else (row.encrypted_api_key if row and row.provider == provider else None)
    hint = None if body.clear_key else (row.key_hint if row and row.provider == provider else None)
    if raw_key:
        encrypted = encrypt_secret(raw_key)
        hint = mask_secret(raw_key)

    requires_key = provider not in {"ollama", "fake"}
    if requires_key and not encrypted and not server_key_for(provider):
        raise HTTPException(
            status_code=400,
            detail=f"An API key is required for {provider}. Paste a key first.",
        )

    if row is None:
        row = UserModelSettings(
            user_id=user_id,
            provider=provider,
            chat_model=chat_model,
            fast_model=fast_model,
            vision_model=vision_model,
            encrypted_api_key=encrypted,
            key_hint=hint,
        )
        db.add(row)
    else:
        row.provider = provider
        row.chat_model = chat_model
        row.fast_model = fast_model
        row.vision_model = vision_model
        row.encrypted_api_key = encrypted
        row.key_hint = hint

    await db.commit()
    return _serialize_settings(row)


@router.delete("/settings")
async def reset_model_settings(
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    row = await db.get(UserModelSettings, user_id)
    if row is not None:
        await db.delete(row)
        await db.commit()
    return _serialize_settings(None)
