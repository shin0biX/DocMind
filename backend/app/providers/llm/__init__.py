from __future__ import annotations

from app.config import settings
from app.providers.llm.anthropic import AnthropicProvider
from app.providers.llm.base import FallbackLLMProvider, LLMProvider
from app.providers.llm.fake import FakeLLMProvider
from app.providers.llm.gemini import GeminiProvider
from app.providers.llm.openai import OpenAICompatibleProvider
from app.services.model_config import ACTIVE_LLM_CONFIG


def _provider_for(
    model: str,
    suffix: str = "",
    *,
    provider_name: str | None = None,
    api_key: str | None = None,
) -> LLMProvider:
    active = provider_name or settings.llm_provider
    if active == "fake":
        return FakeLLMProvider()
    if active == "groq":
        return OpenAICompatibleProvider(
            api_key=api_key or settings.groq_api_key or "",
            base_url=settings.groq_base_url,
            model=model,
            name=f"groq{suffix}",
        )
    if active == "openai":
        return OpenAICompatibleProvider(
            api_key=api_key or settings.openai_api_key or "",
            base_url=settings.openai_base_url,
            model=model,
            name=f"openai{suffix}",
        )
    if active == "ollama":
        return OpenAICompatibleProvider(
            api_key="ollama",
            base_url=settings.ollama_base_url,
            model=model,
            name=f"ollama{suffix}",
        )
    if active == "anthropic":
        return AnthropicProvider(
            api_key=api_key or settings.anthropic_api_key or "",
            base_url=settings.anthropic_base_url,
            model=model,
            name=f"anthropic{suffix}",
        )
    if active == "gemini":
        return GeminiProvider(
            api_key=api_key or settings.gemini_api_key or "",
            model=model,
            name=f"gemini{suffix}",
        )
    if active == "opencode-go":
        return OpenAICompatibleProvider(
            api_key=api_key or settings.opencode_api_key or "",
            base_url=settings.opencode_base_url,
            model=model,
            name=f"opencode-go{suffix}",
            headers={
                "User-Agent": "docmind/0.1",
                "x-opencode-session": settings.opencode_go_session_id,
            },
        )
    raise NotImplementedError(f"LLM provider {active} not implemented yet")


def _with_fallbacks(
    primary_model: str,
    suffix: str,
    *,
    provider_name: str | None = None,
    api_key: str | None = None,
) -> LLMProvider:
    active = provider_name or settings.llm_provider
    primary = _provider_for(primary_model, suffix, provider_name=provider_name, api_key=api_key)
    raw_fallbacks = settings.llm_fallback_models.strip()
    if not raw_fallbacks or active != settings.llm_provider:
        return primary
    extras = [
        m.strip()
        for m in raw_fallbacks.split(",")
        if m.strip() and m.strip() != primary_model
    ]
    if not extras:
        return primary
    candidates: list[tuple[str, LLMProvider]] = [(primary_model, primary)]
    for fb in dict.fromkeys(extras):
        candidates.append((fb, _provider_for(fb, suffix, provider_name=provider_name, api_key=api_key)))
    return FallbackLLMProvider(candidates)


def get_llm_provider() -> LLMProvider:
    cfg = ACTIVE_LLM_CONFIG.get()
    if cfg is not None:
        return _with_fallbacks(
            cfg.chat_model, "", provider_name=cfg.provider, api_key=cfg.api_key
        )
    return _with_fallbacks(settings.llm_model_chat, "")


def get_fast_llm_provider() -> LLMProvider:
    """Fast, cheap model used for query rewriting and lightweight tasks."""
    cfg = ACTIVE_LLM_CONFIG.get()
    if cfg is not None:
        return _with_fallbacks(
            cfg.fast_model, "-fast", provider_name=cfg.provider, api_key=cfg.api_key
        )
    return _with_fallbacks(settings.llm_model_fast, "-fast")


def get_vision_provider() -> LLMProvider:
    """Provider used for image transcription; defaults to the chat model."""
    cfg = ACTIVE_LLM_CONFIG.get()
    if cfg is not None:
        model = cfg.vision_model or cfg.chat_model
        return _with_fallbacks(
            model, "-vision", provider_name=cfg.provider, api_key=cfg.api_key
        )
    return _with_fallbacks(settings.vision_model or settings.llm_model_chat, "-vision")


__all__ = ["get_fast_llm_provider", "get_llm_provider", "get_vision_provider"]
