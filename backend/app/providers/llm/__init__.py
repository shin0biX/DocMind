from __future__ import annotations

from app.config import settings
from app.providers.llm.base import LLMProvider
from app.providers.llm.fake import FakeLLMProvider
from app.providers.llm.openai import OpenAICompatibleProvider


def get_llm_provider() -> LLMProvider:
    if settings.llm_provider == "fake":
        return FakeLLMProvider()
    if settings.llm_provider == "groq":
        return OpenAICompatibleProvider(
            api_key=settings.groq_api_key or "",
            base_url=settings.groq_base_url,
            model=settings.llm_model_chat,
            name="groq",
        )
    if settings.llm_provider == "openai":
        return OpenAICompatibleProvider(
            api_key=settings.openai_api_key or "",
            base_url=settings.openai_base_url,
            model=settings.llm_model_chat,
            name="openai",
        )
    if settings.llm_provider == "ollama":
        return OpenAICompatibleProvider(
            api_key="ollama",
            base_url=settings.ollama_base_url,
            model=settings.llm_model_chat,
            name="ollama",
        )
    if settings.llm_provider == "opencode-go":
        return OpenAICompatibleProvider(
            api_key=settings.opencode_api_key or "",
            base_url=settings.opencode_base_url,
            model=settings.llm_model_chat,
            name="opencode-go",
            headers={
                "User-Agent": "docmind/0.1",
                "x-opencode-session": settings.opencode_go_session_id,
            },
        )
    raise NotImplementedError(f"LLM provider {settings.llm_provider} not implemented yet")
