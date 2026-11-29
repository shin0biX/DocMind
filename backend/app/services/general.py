from __future__ import annotations

import re
from asyncio import wait_for

from app.config import settings
from app.providers.llm import get_llm_provider

GREETING_RE = re.compile(
    r"^\s*(hi|hey|hello|yo|thanks|thank you|how are you|good morning|good evening|what'?s up)\b",
    re.IGNORECASE,
)


def is_greeting(question: str) -> bool:
    return bool(GREETING_RE.match(question.strip()))


async def general_answer(question: str, history: list[dict] | None = None) -> dict:
    """Answer without document context so conversational and general questions still work."""
    provider = get_llm_provider()
    messages: list[dict] = [{
        "role": "system",
        "content": (
            "You are DocMind, a helpful document assistant. If asked who you are, say you are "
            "DocMind and briefly explain that you answer questions about uploaded documents and "
            "can also chat normally. Reply naturally and conversationally. Do not use headings, "
            "section labels or bullet prefixes unless the user asks for them. Return JSON with only "
            "the key 'answer'. If you do not know, say so."
        ),
    }]
    for turn in history or []:
        messages.append({"role": turn["role"], "content": turn["content"]})
    messages.append({"role": "user", "content": question})
    raw = await wait_for(provider.complete_json(messages, schema={"type": "object"}), settings.llm_timeout_seconds)
    answer = str(raw.get("answer") or "").strip() if isinstance(raw, dict) else ""
    if not answer and isinstance(raw, dict) and isinstance(raw.get("result"), str):
        answer = raw["result"].strip()
    return {"answer": answer}
