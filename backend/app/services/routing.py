from __future__ import annotations

import re
from asyncio import wait_for

from app.config import settings
from app.providers.llm import get_llm_provider

GREETING_RE = re.compile(
    r"^\s*(hi|hey|hello|yo|thanks|thank you|bye|goodbye|good morning|good evening|what'?s up)\b",
    re.IGNORECASE,
)
IDENTITY_RE = re.compile(
    r"\b(who are you|what are you|what can you do|your name|tell me about yourself|how are you)\b",
    re.IGNORECASE,
)
DOCUMENT_RE = re.compile(
    r"\b(document|pdf|file|page|pages|table|invoice|contract|section|according to|in this|from this|it says|extract|summar)\w*\b",
    re.IGNORECASE,
)


def obvious_route(question: str) -> str | None:
    text = question.strip()
    if GREETING_RE.match(text) or IDENTITY_RE.search(text):
        return "general"
    if DOCUMENT_RE.search(text):
        return "document"
    return None


async def can_answer_without_documents(question: str, history: list[dict] | None = None) -> bool:
    """After retrieval found nothing, decide whether general knowledge can answer instead."""
    if not settings.chat_allow_general:
        return False
    provider = get_llm_provider()
    messages: list[dict] = [{
        "role": "system",
        "content": (
            "The uploaded document had no passage relevant to the user's question. Decide whether "
            "the question can be answered from general knowledge (for example capitals, "
            "definitions, math, programming, well-known facts) by returning source='general', or "
            "whether it only makes sense from the document (for example its totals, parties, or "
            "clauses) by returning source='document'. Return JSON with only the key 'source'."
        ),
    }]
    for turn in (history or [])[-2:]:
        messages.append({"role": turn["role"], "content": turn["content"]})
    messages.append({"role": "user", "content": question})
    try:
        raw = await wait_for(
            provider.complete_json(messages, schema={"type": "object"}),
            min(settings.llm_timeout_seconds, settings.llm_first_token_seconds),
        )
        return str(raw.get("source") or "").strip().lower() == "general"
    except Exception:
        return False


async def route_question(question: str, history: list[dict] | None = None) -> str:
    """Decide whether a question should use the document or general knowledge."""
    if not settings.chat_allow_general:
        return "document"
    obvious = obvious_route(question)
    if obvious:
        return obvious

    provider = get_llm_provider()
    messages: list[dict] = [{
        "role": "system",
        "content": (
            "Classify the user's message. Return JSON with key 'source'. Use 'document' when the "
            "answer depends on an uploaded document's contents, including follow-ups that refer to "
            "it ('it', 'that', 'the total', 'who is the vendor'). Use 'general' for greetings, "
            "questions about you, small talk, or general knowledge unrelated to the document."
        ),
    }]
    for turn in history or []:
        messages.append({"role": turn["role"], "content": turn["content"]})
    messages.append({"role": "user", "content": question})
    try:
        raw = await wait_for(
            provider.complete_json(messages, schema={"type": "object"}),
            min(settings.llm_timeout_seconds, settings.llm_first_token_seconds),
        )
        source = str(raw.get("source") or "").strip().lower() if isinstance(raw, dict) else ""
        if source in {"document", "general"}:
            return source
    except Exception:
        pass
    return "document"
