from __future__ import annotations

import re
from asyncio import wait_for

from app.config import settings
from app.providers.llm import get_fast_llm_provider
from app.providers.llm.base import LLMProvider
from app.services.chunking import count_tokens

# Constraints a rewrite must never drop: quoted strings, identifiers, amounts,
# percentages and dates. A follow-up rewrite that loses "£1.2m" or "KV-440X"
# silently changes the question, so the original is kept instead.
_CONSTRAINT_RE = re.compile(
    r'["\u201c][^"\u201d]{3,}["\u201d]'
    r"|\b[A-Z][A-Z0-9]*(?:[-/][A-Z0-9]+)+\b"
    r"|\b\d{1,2}\s+(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{4}\b"
    r"|[£$\u20ac]\s?\d[\d,.]*\s?(?:m|bn|k|million|billion)?"
    r"|\b\d[\d,]*(?:\.\d+)?\s?%"
    r"|\b(?:19|20)\d{2}\b",
    re.IGNORECASE,
)


def _constraints(text: str) -> list[str]:
    return [re.sub(r"\s+", " ", m.group(0)).strip().lower() for m in _CONSTRAINT_RE.finditer(text)]


def preserves_constraints(original: str, rewritten: str) -> bool:
    """True when the rewrite kept every number, amount, identifier and quote."""
    low = re.sub(r"\s+", " ", rewritten).lower()
    return all(item in low for item in _constraints(original))

# A turn only needs rewriting when it depends on the previous turn. Rewriting a
# standalone question costs a fast-model round trip (15-26 s on a free model)
# and can replace precise wording with a vaguer paraphrase.
_FOLLOWUP_START_RE = re.compile(
    r"^\s*(?:and|also|plus|then|so|what\s+about|how\s+about|why|what\s+else|"
    r"which\s+of\s+(?:these|those|them)|how\s+many\s+of\s+(?:these|those|them))\b",
    re.IGNORECASE,
)
_ANAPHOR_START_RE = re.compile(
    r"^\s*(?:it|its|this|that|these|those|they|them|their|he|she|his|her|"
    r"the\s+former|the\s+latter|the\s+same|the\s+above)\b",
    re.IGNORECASE,
)
_BARE_FOLLOWUP_RE = re.compile(
    r"^\s*(?:why|how|really|source|more|details?|elaborate)\s*\??\s*$", re.IGNORECASE
)


def needs_rewrite(question: str, history: list[dict] | None) -> bool:
    """True only when the question is clearly a follow-up that needs history."""
    if not history:
        return False
    text = " ".join(question.split())
    if _BARE_FOLLOWUP_RE.match(text):
        return True
    if _FOLLOWUP_START_RE.match(text) or _ANAPHOR_START_RE.match(text):
        return True
    return len(text.split()) <= 4


SYSTEM_PROMPT = (
    "You rewrite conversational follow-up questions into clear, standalone search queries. "
    "Use the recent conversation turns only to resolve pronouns, references, and omitted subjects. "
    "Keep every number, date, amount, identifier and quoted phrase exactly as written; never replace "
    "a specific value with a general word. Return ONLY the rewritten question as plain text — no "
    "quotes, no markdown fences, and no commentary. "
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
    if not preserves_constraints(original, text):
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
