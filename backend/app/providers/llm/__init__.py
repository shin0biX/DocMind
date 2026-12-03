from __future__ import annotations

from app.config import settings
from app.providers.llm.anthropic import AnthropicProvider
from app.providers.llm.base import LLMProvider
from app.providers.llm.fake import FakeLLMProvider
from app.providers.llm.gemini import GeminiProvider
from app.providers.llm.openai import OpenAICompatibleProvider


def _provider_for(model: str, suffix: str = "") -> LLMProvider:
    if settings.llm_provider == "fake":
        return FakeLLMProvider()
    if settings.llm_provider == "groq":
        return OpenAICompatibleProvider(
            api_key=settings.groq_api_key or "",
            base_url=settings.groq_base_url,
            model=model,
            name=f"groq{suffix}",
        )
    if settings.llm_provider == "openai":
        return OpenAICompatibleProvider(
            api_key=settings.openai_api_key or "",
            base_url=settings.openai_base_url,
            model=model,
            name=f"openai{suffix}",
        )
    if settings.llm_provider == "ollama":
        return OpenAICompatibleProvider(
            api_key="ollama",
            base_url=settings.ollama_base_url,
            model=model,
            name=f"ollama{suffix}",
        )
    if settings.llm_provider == "anthropic":
        return AnthropicProvider(
            api_key=settings.anthropic_api_key or "",
            base_url=settings.anthropic_base_url,
            model=model,
            name=f"anthropic{suffix}",
        )
    if settings.llm_provider == "gemini":
        return GeminiProvider(
            api_key=settings.gemini_api_key or "",
            model=model,
            name=f"gemini{suffix}",
        )
    if settings.llm_provider == "opencode-go":
        return OpenAICompatibleProvider(
            api_key=settings.opencode_api_key or "",
            base_url=settings.opencode_base_url,
            model=model,
            name=f"opencode-go{suffix}",
            headers={
                "User-Agent": "docmind/0.1",
                "x-opencode-session": settings.opencode_go_session_id,
            },
        )
    raise NotImplementedError(f"LLM provider {settings.llm_provider} not implemented yet")


def get_llm_provider() -> LLMProvider:
    return _provider_for(settings.llm_model_chat)


def get_fast_llm_provider() -> LLMProvider:
    """Fast, cheap model used for query rewriting and lightweight tasks."""
    return _provider_for(settings.llm_model_fast, "-fast")


def get_vision_provider() -> LLMProvider:
    """Provider used for image transcription; defaults to the chat model."""
    return _provider_for(settings.vision_model or settings.llm_model_chat, "-vision")


__all__ = ["get_fast_llm_provider", "get_llm_provider", "get_vision_provider"]
