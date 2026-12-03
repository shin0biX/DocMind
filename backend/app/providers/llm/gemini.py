from __future__ import annotations

import base64
from collections.abc import AsyncIterator

from app.providers.llm.base import LLMProvider, decode_json
from google import genai


class GeminiProvider(LLMProvider):
    """Google Gemini Interactions API provider (streaming, JSON, and vision)."""

    def __init__(
        self,
        *,
        api_key: str,
        model: str,
        name: str = "gemini",
    ) -> None:
        self._client = genai.Client(api_key=api_key)
        self._model = model
        self._name = name

    @property
    def name(self) -> str:
        return self._name

    @staticmethod
    def _split_and_format(messages: list[dict]) -> tuple[str | None, list[dict]]:
        system_parts: list[str] = []
        steps: list[dict] = []
        for message in messages:
            role = message.get("role", "user")
            content = str(message.get("content", ""))
            if role == "system":
                if content.strip():
                    system_parts.append(content)
                continue
            step_type = "model_output" if role in {"assistant", "model"} else "user_input"
            steps.append({
                "type": step_type,
                "content": [{"type": "text", "text": content}],
            })
        if not steps:
            steps = [{"type": "user_input", "content": [{"type": "text", "text": " "}]}]
        system_instruction = "\n\n".join(system_parts) or None
        return system_instruction, steps

    def _build_request(self, messages: list[dict], *, stream: bool, **kwargs) -> dict:
        options = dict(kwargs)
        temperature = options.pop("temperature", 0.1)
        max_tokens = options.pop("max_tokens", None)
        options.pop("session_id", None)
        options.pop("stream", None)

        system_instruction, steps = self._split_and_format(messages)
        generation_config: dict = {"temperature": temperature}
        if max_tokens is not None:
            generation_config["max_output_tokens"] = max_tokens

        request: dict = {
            "model": self._model,
            "input": steps,
            "store": False,
            "stream": stream,
            "generation_config": generation_config,
            **options,
        }
        if system_instruction:
            request["system_instruction"] = system_instruction
        return request

    async def stream(self, messages: list[dict], **kwargs) -> AsyncIterator[str]:
        request = self._build_request(messages, stream=True, **kwargs)
        response_stream = await self._client.aio.interactions.create(**request)
        async for event in response_stream:
            if getattr(event, "event_type", None) != "step.delta":
                continue
            delta = getattr(event, "delta", None)
            delta_type = getattr(delta, "type", None)
            if delta_type == "text":
                text = getattr(delta, "text", None)
                if text:
                    yield text
            elif delta_type == "thought":
                # Keep the stream alive while thinking models emit hidden thought deltas.
                yield ""

    async def complete_text(self, messages: list[dict], **kwargs) -> str:
        request = self._build_request(messages, stream=False, **kwargs)
        interaction = await self._client.aio.interactions.create(**request)
        return (getattr(interaction, "output_text", None) or "").strip()

    async def complete_json(self, messages: list[dict], schema: dict | None = None, **kwargs) -> dict:
        response_format: dict = {"type": "text", "mime_type": "application/json"}
        if isinstance(schema, dict) and any(k in schema for k in ("properties", "$defs", "anyOf")):
            response_format["schema"] = schema
        request = self._build_request(
            messages, stream=False, response_format=response_format, **kwargs
        )
        interaction = await self._client.aio.interactions.create(**request)
        return decode_json(getattr(interaction, "output_text", None) or "{}")

    async def transcribe_image(self, image_png: bytes, prompt: str) -> str:
        encoded = base64.b64encode(image_png).decode("ascii")
        interaction = await self._client.aio.interactions.create(
            model=self._model,
            store=False,
            generation_config={"temperature": 0},
            input=[
                {"type": "text", "text": prompt},
                {"type": "image", "data": encoded, "mime_type": "image/png"},
            ],
        )
        return (getattr(interaction, "output_text", None) or "").strip()
