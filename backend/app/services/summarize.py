from __future__ import annotations

import json
from asyncio import wait_for

from app.config import settings
from app.providers.llm import get_llm_provider
from app.services.chunking import count_tokens
from pydantic import BaseModel, Field, ValidationError

PROMPT_VERSION = "v1"


class SummaryKeyPoint(BaseModel):
    text: str
    pages: list[int] = Field(default_factory=list)


class SummaryActionItem(BaseModel):
    text: str
    owner: str | None = None
    due: str | None = None
    pages: list[int] = Field(default_factory=list)


class SummaryResult(BaseModel):
    tldr: str
    key_points: list[SummaryKeyPoint] = Field(default_factory=list)
    action_items: list[SummaryActionItem] = Field(default_factory=list)


SUMMARY_SCHEMA = SummaryResult.model_json_schema()


async def summarize_document(name: str, pages: list[str]) -> dict:
    data, _, _ = await summarize_document_with_usage(name, pages)
    return data


async def summarize_document_with_usage(
    name: str,
    pages: list[str],
    provider=None,
) -> tuple[dict, int, int]:
    provider = provider or get_llm_provider()
    text = "\n\n".join(f"[p.{i + 1}] {p}" for i, p in enumerate(pages))
    total_in = 0
    total_out = 0
    if count_tokens(text) > settings.summary_context_tokens:
        step_chars = 32000
        groups = [text[i:i + step_chars] for i in range(0, len(text), step_chars)]
        partials = []
        for g in groups:
            part, p_in, p_out = await _summary_call(provider, name, g)
            total_in += p_in
            total_out += p_out
            partials.append(part)
        text = "\n".join(json.dumps(p) for p in partials)
    final, f_in, f_out = await _summary_call(provider, name, text)
    return final, total_in + f_in, total_out + f_out


async def _summary_call(provider, name: str, text: str) -> tuple[dict, int, int]:
    messages = [
        {
            "role": "system",
            "content": (
                "Summarize the document. Return a JSON object with keys: "
                "tldr (string), key_points (list of {text, pages}), "
                "action_items (list of {text, owner, due, pages})."
            ),
        },
        {"role": "user", "content": f"DOCUMENT: {name}\n\n{text}"},
    ]
    prompt_tokens = sum(count_tokens(m["content"]) for m in messages)
    completion_tokens = 0
    last_raw: dict | object = {}

    for attempt in range(2):
        raw = await wait_for(
            provider.complete_json(messages, schema=SUMMARY_SCHEMA),
            settings.llm_timeout_seconds,
        )
        last_raw = raw
        completion_tokens += count_tokens(json.dumps(raw) if isinstance(raw, dict) else str(raw))
        if isinstance(raw, dict) and "tldr" in raw:
            try:
                return SummaryResult.model_validate(raw).model_dump(), prompt_tokens, completion_tokens
            except ValidationError:
                pass
        if provider.name.startswith("fake"):
            break
        if attempt == 0:
            repair_msg = (
                "Your JSON did not match the schema. Return ONLY JSON with keys "
                "'tldr' (string), 'key_points' ([{text, pages}]), 'action_items' ([{text, owner, due, pages}])."
            )
            messages.append({"role": "user", "content": repair_msg})
            prompt_tokens += count_tokens(repair_msg)

    if isinstance(last_raw, dict):
        fallback_tldr = str(last_raw.get("tldr") or last_raw.get("result") or json.dumps(last_raw))
    else:
        fallback_tldr = str(last_raw)
    return SummaryResult(tldr=fallback_tldr).model_dump(), prompt_tokens, completion_tokens
