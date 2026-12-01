from __future__ import annotations

import base64
from collections.abc import AsyncIterator

from anthropic import AsyncAnthropic
from app.providers.llm.base import LLMProvider, decode_json

JSON_INSTRUCTION = "Respond with a single JSON object only. No prose, no code fence."


class AnthropicProvider(LLMProvider):
    """Anthropic Messages API provider (streaming, JSON and vision)."""

    def __init__(
        self,
        *,
        api_key: str,
        model: str,
        base_url: str | None = None,
        name: str = "anthropic",
    ) -> None:
        self._client = AsyncAnthropic(
            api_key=api_key,
            base_url=base_url,
            timeout=60.0,
            max_retries=2,
        )
        self._model = model
        self._name = name

    @property
    def name(self) -> str:
        return self._name

    @staticmethod
    def _split(messages: list[dict]) -> tuple[str, list[dict]]:
        system = "\n\n".join(
            str(message.get("content", ""))
            for message in messages
            if message.get("role") == "system"
        )
        conversation = [
            {"role": message["role"], "content": message.get("content", "")}
            for message in messages
            if message.get("role") != "system"
        ]
        if not conversation:
            conversation = [{"role": "user", "content": " "}]
        return system, conversation

    async def stream(self, messages: list[dict], **kwargs) -> AsyncIterator[str]:
        options = dict(kwargs)
        temperature = options.pop("temperature", 0.1)
        max_tokens = options.pop("max_tokens", 4096)
        options.pop("session_id", None)
        system, conversation = self._split(messages)
        async with self._client.messages.stream(
            model=self._model,
            system=system or None,
            messages=conversation,
            temperature=temperature,
            max_tokens=max_tokens,
            **options,
        ) as stream:
            async for text in stream.text_stream:
                yield text

    async def complete_json(self, messages: list[dict], schema: dict | None = None, **kwargs) -> dict:
        options = dict(kwargs)
        temperature = options.pop("temperature", 0.1)
        max_tokens = options.pop("max_tokens", 4096)
        options.pop("session_id", None)
        system, conversation = self._split(messages)
        response = await self._client.messages.create(
            model=self._model,
            system=f"{system}\n\n{JSON_INSTRUCTION}".strip(),
            messages=conversation,
            temperature=temperature,
            max_tokens=max_tokens,
            **options,
        )
        text = "".join(
            block.text for block in response.content if getattr(block, "type", "") == "text"
        )
        return decode_json(text)

    async def transcribe_image(self, image_png: bytes, prompt: str) -> str:
        encoded = base64.b64encode(image_png).decode("ascii")
        response = await self._client.messages.create(
            model=self._model,
            max_tokens=4096,
            temperature=0,
            messages=[{
                "role": "user",
                "content": [
                    {
                        "type": "image",
                        "source": {
                            "type": "base64",
                            "media_type": "image/png",
                            "data": encoded,
                        },
                    },
                    {"type": "text", "text": prompt},
                ],
            }],
        )
        return "".join(
            block.text for block in response.content if getattr(block, "type", "") == "text"
        ).strip()
