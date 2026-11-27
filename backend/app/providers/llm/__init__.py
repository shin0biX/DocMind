from __future__ import annotations

from app.config import settings
from app.providers.llm.base import LLMProvider
from app.providers.llm.fake import FakeLLMProvider


def get_llm_provider() -> LLMProvider:
    if settings.llm_provider == "fake":
        return FakeLLMProvider()
    raise NotImplementedError(f"LLM provider {settings.llm_provider} not implemented yet")
