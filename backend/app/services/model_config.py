from __future__ import annotations

import base64
import hashlib
from contextlib import asynccontextmanager
from contextvars import ContextVar
from dataclasses import dataclass
from typing import Literal

import httpx
from app.config import settings
from app.models.user_model_settings import UserModelSettings
from cryptography.fernet import Fernet, InvalidToken
from sqlalchemy.ext.asyncio import AsyncSession

ProviderName = Literal["opencode-go", "gemini", "openai", "anthropic", "groq", "ollama", "fake"]

PROVIDER_CATALOG: list[dict] = [
    {"id": "opencode-go", "label": "OpenCode Go", "requires_key": True},
    {"id": "gemini", "label": "Google Gemini", "requires_key": True},
    {"id": "openai", "label": "OpenAI", "requires_key": True},
    {"id": "anthropic", "label": "Anthropic Claude", "requires_key": True},
    {"id": "groq", "label": "Groq", "requires_key": True},
    {"id": "ollama", "label": "Ollama (Local)", "requires_key": False},
    {"id": "fake", "label": "Fake (Offline Test)", "requires_key": False},
]

SUPPORTED_PROVIDERS = {entry["id"] for entry in PROVIDER_CATALOG}


@dataclass(frozen=True)
class RuntimeLLMConfig:
    provider: str
    chat_model: str
    fast_model: str
    vision_model: str | None = None
    api_key: str | None = None


ACTIVE_LLM_CONFIG: ContextVar[RuntimeLLMConfig | None] = ContextVar(
    "active_llm_config", default=None
)


def _fernet() -> Fernet:
    digest = hashlib.sha256(settings.jwt_secret.encode("utf-8")).digest()
    return Fernet(base64.urlsafe_b64encode(digest))


def encrypt_secret(raw: str) -> str:
    return _fernet().encrypt(raw.encode("utf-8")).decode("ascii")


def decrypt_secret(token: str) -> str | None:
    try:
        return _fernet().decrypt(token.encode("ascii")).decode("utf-8")
    except (InvalidToken, Exception):
        return None


def mask_secret(raw: str) -> str:
    cleaned = raw.strip()
    if len(cleaned) <= 8:
        return "***"
    return f"{cleaned[:4]}…{cleaned[-4:]}"


def server_key_for(provider: str) -> str | None:
    mapping = {
        "opencode-go": settings.opencode_api_key,
        "gemini": settings.gemini_api_key,
        "openai": settings.openai_api_key,
        "anthropic": settings.anthropic_api_key,
        "groq": settings.groq_api_key,
    }
    return mapping.get(provider)


def default_runtime_config() -> RuntimeLLMConfig:
    provider = settings.llm_provider
    return RuntimeLLMConfig(
        provider=provider,
        chat_model=settings.llm_model_chat,
        fast_model=settings.llm_model_fast,
        vision_model=settings.vision_model or settings.llm_model_chat,
        api_key=server_key_for(provider),
    )


def active_runtime_config() -> RuntimeLLMConfig:
    return ACTIVE_LLM_CONFIG.get() or default_runtime_config()


def active_chat_model() -> str:
    cfg = ACTIVE_LLM_CONFIG.get()
    return cfg.chat_model if cfg is not None else settings.llm_model_chat


def active_fast_model() -> str:
    cfg = ACTIVE_LLM_CONFIG.get()
    return cfg.fast_model if cfg is not None else settings.llm_model_fast


def active_vision_model() -> str:
    cfg = ACTIVE_LLM_CONFIG.get()
    if cfg is not None:
        return cfg.vision_model or cfg.chat_model
    return settings.vision_model or settings.llm_model_chat


def provider_catalog() -> list[dict]:
    return [
        {
            **entry,
            "env_configured": (not entry["requires_key"]) or bool(server_key_for(entry["id"])),
        }
        for entry in PROVIDER_CATALOG
    ]


async def load_user_llm_config(db: AsyncSession, user_id: str) -> RuntimeLLMConfig | None:
    row = await db.get(UserModelSettings, user_id)
    if row is None:
        return None
    decrypted = decrypt_secret(row.encrypted_api_key) if row.encrypted_api_key else None
    api_key = decrypted or server_key_for(row.provider)
    return RuntimeLLMConfig(
        provider=row.provider,
        chat_model=row.chat_model,
        fast_model=row.fast_model or row.chat_model,
        vision_model=row.vision_model or row.chat_model,
        api_key=api_key,
    )


@asynccontextmanager
async def apply_llm_config(cfg: RuntimeLLMConfig | None):
    if cfg is None:
        yield
        return
    token = ACTIVE_LLM_CONFIG.set(cfg)
    try:
        yield
    finally:
        ACTIVE_LLM_CONFIG.reset(token)


@asynccontextmanager
async def user_llm_context(db: AsyncSession, user_id: str):
    cfg = await load_user_llm_config(db, user_id)
    async with apply_llm_config(cfg):
        yield cfg


async def discover_models(provider: str, api_key: str | None = None) -> list[str]:
    """Fetch available model IDs from an allowlisted provider endpoint."""
    if provider not in SUPPORTED_PROVIDERS:
        raise ValueError(f"Unsupported provider: {provider}")
    if provider == "fake":
        return ["fake"]

    effective_key = (api_key or "").strip() or server_key_for(provider)
    if provider not in {"ollama", "fake"} and not effective_key:
        raise ValueError(f"API key is required to list models for {provider}")

    if provider == "gemini":
        from google import genai

        client = genai.Client(api_key=effective_key)
        pager = await client.aio.models.list()
        names: list[str] = []
        async for model in pager:
            name = (getattr(model, "name", "") or "").removeprefix("models/").strip()
            if name and "embedding" not in name.lower():
                names.append(name)
        return sorted(dict.fromkeys(names))

    if provider == "ollama":
        root = settings.ollama_base_url.rstrip("/").removesuffix("/v1")
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.get(f"{root}/api/tags")
            if resp.status_code == 200:
                tags = resp.json().get("models") or []
                models = [str(m.get("name") or "").strip() for m in tags if m.get("name")]
                return sorted(dict.fromkeys(models))
            resp_v1 = await client.get(f"{root}/v1/models")
            resp_v1.raise_for_status()
            data = resp_v1.json().get("data") or []
            return sorted(dict.fromkeys(str(m.get("id") or "") for m in data if m.get("id")))

    if provider == "anthropic":
        url = f"{settings.anthropic_base_url.rstrip('/')}/models"
        headers = {
            "x-api-key": str(effective_key),
            "anthropic-version": "2023-06-01",
        }
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.get(url, headers=headers)
            resp.raise_for_status()
            data = resp.json().get("data") or []
            return sorted(dict.fromkeys(str(m.get("id") or "") for m in data if m.get("id")))

    base_urls = {
        "opencode-go": settings.opencode_base_url,
        "groq": settings.groq_base_url,
        "openai": settings.openai_base_url or "https://api.openai.com/v1",
    }
    url = f"{base_urls[provider].rstrip('/')}/models"
    headers = {"Authorization": f"Bearer {effective_key}"}
    if provider == "opencode-go":
        headers["User-Agent"] = "docmind/0.1"
        headers["x-opencode-session"] = settings.opencode_go_session_id

    async with httpx.AsyncClient(timeout=15.0) as client:
        resp = await client.get(url, headers=headers)
        resp.raise_for_status()
        data = resp.json().get("data") or []
        models = [
            str(m.get("id") or "").strip()
            for m in data
            if m.get("id") and "embedding" not in str(m.get("id")).lower()
        ]
        return sorted(dict.fromkeys(models))
