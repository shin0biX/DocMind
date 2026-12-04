from __future__ import annotations

import base64
from collections.abc import AsyncIterator

from app.providers.llm.base import LLMProvider, decode_json
from openai import AsyncOpenAI, BadRequestError

# Remember endpoints/models (such as OpenCode Go) that reject `response_format: json_object`
# so subsequent summarize/compare calls skip the guaranteed 400 round-trip.
_JSON_MODE_UNSUPPORTED: set[tuple[str, str]] = set()


def _with_json_instruction(messages: list[dict]) -> list[dict]:
    copied = [dict(m) for m in messages]
    suffix = "\n\nRespond with a valid JSON object only, with no prose or markdown fences."
    if copied and copied[-1].get("role") == "user" and isinstance(copied[-1].get("content"), str):
        copied[-1]["content"] = copied[-1]["content"] + suffix
    else:
        copied.append({"role": "user", "content": suffix.strip()})
    return copied


class OpenAICompatibleProvider(LLMProvider):
    """OpenAI-compatible provider for OpenAI, Groq, Ollama, vLLM, and similar APIs."""

    def __init__(
        self,
        *,
        api_key: str,
        base_url: str | None,
        model: str,
        name: str,
        headers: dict[str, str] | None = None,
    ) -> None:
        self._client = AsyncOpenAI(
            api_key=api_key,
            base_url=base_url,
            timeout=45.0,
            max_retries=1,
            default_headers=headers,
        )
        self._model = model
        self._name = name
        self._base_url_key = str(base_url or "default")
        self._session_id = headers.get("x-opencode-session") if headers else None

    @property
    def name(self) -> str:
        return self._name

    async def stream(self, messages: list[dict], **kwargs) -> AsyncIterator[str]:
        options = dict(kwargs)
        temperature = options.pop("temperature", 0.1)
        session_id = options.pop("session_id", None)
        stream = await self._client.chat.completions.create(
            model=self._model,
            messages=messages,
            temperature=temperature,
            stream=True,
            extra_headers=self._headers_for(session_id),
            **options,
        )
        async for event in stream:
            if not event.choices:
                continue
            delta_obj = event.choices[0].delta
            delta = delta_obj.content
            if delta:
                yield delta
                continue
            extra = getattr(delta_obj, "model_extra", None) or {}
            if (
                getattr(delta_obj, "reasoning_content", None)
                or extra.get("reasoning_content")
                or extra.get("reasoning")
            ):
                # Keep the stream alive while thinking models emit hidden reasoning chunks.
                yield ""

    async def complete_json(self, messages: list[dict], schema: dict | None = None, **kwargs) -> dict:
        options = dict(kwargs)
        temperature = options.pop("temperature", 0.1)
        session_id = options.pop("session_id", None)
        options.pop("stream", None)
        explicit_format = options.pop("response_format", None)
        key = (self._base_url_key, self._model)

        if explicit_format is not None or key not in _JSON_MODE_UNSUPPORTED:
            try:
                response = await self._client.chat.completions.create(
                    model=self._model,
                    messages=messages,
                    temperature=temperature,
                    response_format=explicit_format or {"type": "json_object"},
                    extra_headers=self._headers_for(session_id),
                    **options,
                )
                return self._decode_json(response.choices[0].message.content or "{}")
            except BadRequestError:
                if explicit_format is not None:
                    raise
                _JSON_MODE_UNSUPPORTED.add(key)

        response = await self._client.chat.completions.create(
            model=self._model,
            messages=_with_json_instruction(messages),
            temperature=temperature,
            extra_headers=self._headers_for(session_id),
            **options,
        )
        content = response.choices[0].message.content or "{}"
        return self._decode_json(content)

    async def transcribe_image(self, image_png: bytes, prompt: str) -> str:
        encoded = base64.b64encode(image_png).decode("ascii")
        response = await self._client.chat.completions.create(
            model=self._model,
            temperature=0,
            messages=[{
                "role": "user",
                "content": [
                    {"type": "text", "text": prompt},
                    {
                        "type": "image_url",
                        "image_url": {"url": f"data:image/png;base64,{encoded}"},
                    },
                ],
            }],
            extra_headers=self._headers_for(None),
        )
        return (response.choices[0].message.content or "").strip()

    def _headers_for(self, session_id: str | None) -> dict[str, str] | None:
        if not session_id or session_id == self._session_id:
            return None
        return {"x-opencode-session": session_id}

    @staticmethod
    def _decode_json(content: str) -> dict:
        return decode_json(content)
