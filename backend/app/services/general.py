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


async def general_answer(question: str) -> dict:
    """Answer without document context so conversational and general questions still work."""
    provider = get_llm_provider()
    raw = await wait_for(provider.complete_json([
        {
            "role": "system",
            "content": (
                "You are a helpful assistant. Answer the user directly from general knowledge. "
                "Be concise and friendly. Return JSON with keys 'headline' (at most six words) and 'answer'. "
                "If you do not know, say so."
            ),
        },
        {"role": "user", "content": question},
    ], schema={"type": "object"}), settings.llm_timeout_seconds)
    answer = str(raw.get("answer") or "").strip() if isinstance(raw, dict) else ""
    headline = str(raw.get("headline") or "").strip() if isinstance(raw, dict) else ""
    if not answer and isinstance(raw, dict) and isinstance(raw.get("result"), str):
        answer = raw["result"].strip()
    if not headline:
        headline = "General answer"
    return {"headline": headline, "answer": answer}
