from __future__ import annotations

import json
import re
from abc import ABC, abstractmethod
from collections.abc import AsyncIterator
from dataclasses import dataclass


def decode_json(content: str) -> dict:
    """Parse a JSON object from a model reply, tolerating a code fence."""
    text = content.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*", "", text, flags=re.IGNORECASE)
        text = re.sub(r"\s*```$", "", text)
    data = json.loads(text)
    if not isinstance(data, dict):
        raise TypeError("Provider returned JSON that is not an object")
    return data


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
