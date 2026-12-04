from __future__ import annotations

import json
import re
from abc import ABC, abstractmethod
from collections.abc import AsyncIterator
from dataclasses import dataclass


def decode_json(content: str) -> dict:
    """Parse a JSON object from a model reply, tolerating code fences and surrounding prose."""
    text = content.strip()
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        fenced = re.search(r"```(?:json)?\s*([\s\S]*?)```", text, flags=re.IGNORECASE)
        if fenced:
            try:
                data = json.loads(fenced.group(1).strip())
            except json.JSONDecodeError:
                data = None
        else:
            data = None
        if data is None:
            decoder = json.JSONDecoder()
            for idx, ch in enumerate(text):
                if ch != "{":
                    continue
                try:
                    candidate, _ = decoder.raw_decode(text, idx)
                    if isinstance(candidate, dict):
                        return candidate
                except json.JSONDecodeError:
                    continue
            raise
    if not isinstance(data, dict):
        raise TypeError("Provider returned JSON that is not an object")
    return data


def format_llm_error(exc: Exception, action: str = "Model request") -> str:
    """Turn upstream provider exceptions into concise, actionable SETTINGS guidance."""
    name = type(exc).__name__
    if is_rate_limit_error(exc):
        return (
            f"{action} blocked by upstream rate/usage limit ({name}). "
            "Switch model/provider or update your API key in SETTINGS."
        )
    lowered = f"{name} {exc}".lower()
    if "authentication" in lowered or "unauthorized" in lowered or "invalid api key" in lowered:
        return f"{action} failed authentication ({name}). Check your API key in SETTINGS."
    return f"{action} failed ({name}). Check your model or API key in SETTINGS."


def is_rate_limit_error(exc: BaseException) -> bool:
    name = type(exc).__name__
    lowered = f"{name} {exc}".lower()
    return "ratelimit" in lowered or "429" in lowered or "usage limit" in lowered


@dataclass
class LLMUsage:
    model: str
    prompt_tokens: int = 0
    completion_tokens: int = 0


class LLMProvider(ABC):
    @abstractmethod
    async def stream(self, messages: list[dict], **kwargs) -> AsyncIterator[str]:
        ...

    @abstractmethod
    async def complete_json(self, messages: list[dict], schema: dict | None = None, **kwargs) -> dict:
        ...

    async def complete_text(self, messages: list[dict], **kwargs) -> str:
        """Return a complete text response for short non-streamed prompts."""
        parts: list[str] = []
        async for token in self.stream(messages, **kwargs):
            parts.append(token)
        return "".join(parts).strip()

    @property
    @abstractmethod
    def name(self) -> str:
        ...

    async def transcribe_image(self, image_png: bytes, prompt: str) -> str:
        """Transcribe a page image. Providers without vision support raise NotImplementedError."""
        raise NotImplementedError(f"{type(self).__name__} does not support image input")


class FallbackLLMProvider(LLMProvider):
    """Wrap an ordered list of (model_id, LLMProvider) candidates, failing over on 429 limits."""

    def __init__(self, candidates: list[tuple[str, LLMProvider]]):
        if not candidates:
            raise ValueError("FallbackLLMProvider requires at least one candidate")
        self._candidates = candidates
        self.active_model = candidates[0][0]

    @property
    def name(self) -> str:
        return self._candidates[0][1].name

    @property
    def _model(self) -> str:
        return self.active_model

    async def stream(self, messages: list[dict], **kwargs) -> AsyncIterator[str]:
        last_exc: Exception | None = None
        for idx, (model_id, provider) in enumerate(self._candidates):
            emitted_visible = False
            try:
                async for delta in provider.stream(messages, **kwargs):
                    if delta:
                        emitted_visible = True
                    self.active_model = model_id
                    yield delta
                return
            except Exception as exc:
                last_exc = exc
                if emitted_visible or not is_rate_limit_error(exc) or idx == len(self._candidates) - 1:
                    raise
        if last_exc is not None:
            raise last_exc

    async def complete_json(self, messages: list[dict], schema: dict | None = None, **kwargs) -> dict:
        last_exc: Exception | None = None
        for idx, (model_id, provider) in enumerate(self._candidates):
            try:
                res = await provider.complete_json(messages, schema=schema, **kwargs)
                self.active_model = model_id
                return res
            except Exception as exc:
                last_exc = exc
                if not is_rate_limit_error(exc) or idx == len(self._candidates) - 1:
                    raise
        assert last_exc is not None
        raise last_exc

    async def transcribe_image(self, image_png: bytes, prompt: str) -> str:
        last_exc: Exception | None = None
        for idx, (model_id, provider) in enumerate(self._candidates):
            try:
                res = await provider.transcribe_image(image_png, prompt)
                self.active_model = model_id
                return res
            except Exception as exc:
                last_exc = exc
                if not is_rate_limit_error(exc) or idx == len(self._candidates) - 1:
                    raise
        assert last_exc is not None
        raise last_exc
