from __future__ import annotations

import re
from asyncio import wait_for

from app.config import settings
from app.providers.llm import get_fast_llm_provider
from app.providers.llm.base import LLMProvider
from app.services.chunking import count_tokens

SYSTEM_PROMPT = (
    "You rewrite conversational follow-up questions into clear, standalone search queries. "
    "Use the recent conversation turns only to resolve pronouns, references, and omitted subjects. "
    "Return ONLY the rewritten question as plain text — no quotes, no markdown fences, and no commentary. "
    "If the question is already standalone, return it unchanged."
)

# Keep the last 4 turns (each turn = user + assistant = 2 messages).
MAX_HISTORY_MESSAGES = 8


def _clean_rewrite(raw: str, original: str) -> str:
    text = raw.strip()
    if text.startswith("```"):
        text = re.sub(r"^```[a-zA-Z0-9_-]*\s*", "", text)
        text = re.sub(r"\s*```$", "", text).strip()
    if len(text) >= 2 and text[0] == text[-1] and text[0] in {'"', "'"}:
        text = text[1:-1].strip()
    text = re.sub(r"\s+", " ", text).strip()
    if not text or len(text) > max(len(original) * 4, 400):
        return original
    return text


async def rewrite_question(
    question: str,
    history: list[dict],
    provider: LLMProvider | None = None,
) -> tuple[str, int, int]:
    """Rewrite a follow-up question into a standalone retrieval query.

    Returns (standalone_question, prompt_tokens, completion_tokens).
    Falls back to the original question on empty history, fake providers, or errors.
    """
    if not history:
        return question, 0, 0

    active_provider = provider or get_fast_llm_provider()
    if active_provider.name.startswith("fake"):
        return question, 0, 0

    recent = history[-MAX_HISTORY_MESSAGES:]
    messages: list[dict] = [{"role": "system", "content": SYSTEM_PROMPT}]
    for turn in recent:
        role = "assistant" if turn.get("role") in {"assistant", "model"} else "user"
        content = str(turn.get("content") or "").strip()
        if content:
            messages.append({"role": role, "content": content})
    messages.append({"role": "user", "content": question})

    timeout = min(settings.llm_timeout_seconds, settings.llm_first_token_seconds)
    try:
        raw = await wait_for(active_provider.complete_text(messages, temperature=0), timeout)
    except Exception:
        return question, 0, 0

    rewritten = _clean_rewrite(raw, question)
    prompt_tokens = sum(count_tokens(str(m["content"])) for m in messages)
    completion_tokens = count_tokens(raw)
    return rewritten, prompt_tokens, completion_tokens
