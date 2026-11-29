from __future__ import annotations

import re
from asyncio import wait_for

from app.config import settings
from app.providers.llm import get_llm_provider

GREETING_RE = re.compile(
    r"^\s*(hi|hey|hello|yo|thanks|thank you|how are you|good morning|good evening|what'?s up)\b",
    re.IGNORECASE,
)

SYSTEM_PROMPT = (
    "You are DocMind, a helpful document assistant. You answer questions about uploaded "
    "documents, and you can also answer general questions from your own knowledge and chat "
    "normally. If asked who you are, say you are DocMind and briefly explain both abilities. "
    "Reply naturally and conversationally. Do not use headings, section labels or bullet "
    "prefixes unless the user asks for them. If you do not know, say so."
)


def is_greeting(question: str) -> bool:
    return bool(GREETING_RE.match(question.strip()))


def general_messages(question: str, history: list[dict] | None = None) -> list[dict]:
    messages: list[dict] = [{"role": "system", "content": SYSTEM_PROMPT}]
    for turn in (history or [])[-4:]:
        messages.append({"role": turn["role"], "content": turn["content"]})
    messages.append({"role": "user", "content": question})
    return messages


async def general_answer(question: str, history: list[dict] | None = None) -> dict:
    """Answer without document context so conversational and general questions still work."""
    provider = get_llm_provider()
    messages = general_messages(question, history)
    messages[0] = {
        "role": "system",
        "content": SYSTEM_PROMPT + " Return JSON with only the key 'answer'.",
    }
    raw = await wait_for(
        provider.complete_json(messages, schema={"type": "object"}),
        settings.llm_timeout_seconds,
    )
    answer = str(raw.get("answer") or "").strip() if isinstance(raw, dict) else ""
    if not answer and isinstance(raw, dict) and isinstance(raw.get("result"), str):
        answer = raw["result"].strip()
    return {"answer": answer}
