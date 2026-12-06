from __future__ import annotations

import json
from collections.abc import AsyncIterator

from app.providers.llm.base import LLMProvider


class FakeLLMProvider(LLMProvider):
    """Deterministic provider for offline tests."""

    @property
    def name(self) -> str:
        return "fake"

    async def stream(self, messages: list[dict], **kwargs) -> AsyncIterator[str]:
        text = self._answer(messages)
        for token in text.split(" "):
            yield token + " "

    async def complete_json(self, messages: list[dict], schema: dict | None = None, **kwargs) -> dict:
        if any("evidence verifier" in message.get("content", "") for message in messages):
            # Deterministic verifier stand-in so offline runs exercise the real path.
            items = json.loads(messages[-1]["content"]).get("items", [])
            return {
                "verdicts": [
                    {"id": item.get("id"), "status": "supported", "reason": "fake verifier"}
                    for item in items
                ]
            }
        return {"result": self._answer(messages)}

    async def transcribe_image(self, image_png: bytes, prompt: str) -> str:
        return "FAKE OCR TEXT"

    def _answer(self, messages: list[dict]) -> str:
        return "HEADLINE: Fake answer\n\nThis is a deterministic fake answer [1]."
