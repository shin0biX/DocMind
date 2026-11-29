from __future__ import annotations

import json
from asyncio import wait_for

from app.config import settings
from app.providers.llm import get_llm_provider

PROMPT_VERSION = "v1"


async def summarize_document(name: str, pages: list[str]) -> dict:
    provider = get_llm_provider()
    text = "\n\n".join(f"[p.{i+1}] {p}" for i, p in enumerate(pages))
    if len(text) > settings.summary_context_tokens * 4:
        groups = [text[i:i + 32000] for i in range(0, len(text), 32000)]
        partials = [await _summary_call(provider, name, g) for g in groups]
        text = "\n".join(json.dumps(p) for p in partials)
    return await _summary_call(provider, name, text)


async def _summary_call(provider, name: str, text: str) -> dict:
    result = await wait_for(provider.complete_json([
        {"role": "system", "content": "Summarize the document. Return JSON with tldr, key_points[{text,pages}], action_items[{text,owner,due,pages}]."},
        {"role": "user", "content": f"DOCUMENT: {name}\n\n{text}"},
    ], schema={"type": "object"}), settings.llm_timeout_seconds)
    return result if isinstance(result, dict) else {"tldr": str(result), "key_points": [], "action_items": []}
