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


def _balanced_doc_excerpt(doc_name: str, paged_texts: list[tuple[int, str]], budget_tokens: int) -> str:
    """Build an evenly sampled page-labeled excerpt for one document within its token share."""
    non_empty = [(p, txt.strip()) for p, txt in paged_texts if (txt or "").strip()]
    if not non_empty:
        return f"[No extracted text in {doc_name}]"
    entries = [f"[Page {p}]\n{txt}" for p, txt in non_empty]
    entry_tokens = [count_tokens(e) for e in entries]
    total_tok = sum(entry_tokens)
    if total_tok <= budget_tokens:
        return "\n\n".join(entries)

    # Sample opening, middle, and closing pages evenly while respecting budget_tokens.
    avg_tok = max(1, total_tok // max(len(entries), 1))
    target_k = max(2, min(len(entries), budget_tokens // avg_tok))
    indices = sorted({round(i * (len(entries) - 1) / max(target_k - 1, 1)) for i in range(target_k)})
    parts: list[str] = []
    used = 0
    last_idx = indices[-1]
    last_tok = entry_tokens[last_idx] if last_idx != indices[0] else 0
    max_chars = max(600, budget_tokens * 3)
    for idx in indices:
        chunk = entries[idx]
        if len(chunk) > max_chars and not parts:
            chunk = chunk[:max_chars]
        ctok = count_tokens(chunk)
        reserved = last_tok if idx != last_idx else 0
        if parts and used + ctok + reserved > budget_tokens:
            continue
        parts.append(chunk)
        used += ctok
    return "\n\n".join(parts)


async def summarize_multi_documents_with_usage(
    docs_with_pages: list[tuple[str, list[tuple[int, str]]]],
    label: str,
    provider=None,
) -> tuple[dict, int, int]:
    """Synthesize a unified summary across every document in the active project/selection."""
    provider = provider or get_llm_provider()
    if not docs_with_pages:
        return SummaryResult(tldr="No content available.").model_dump(), 0, 0

    total_budget = min(max(settings.summary_context_tokens, 8000), 28000)
    per_doc_budget = max(1200, total_budget // len(docs_with_pages))
    sections: list[str] = []
    for idx, (doc_name, paged_texts) in enumerate(docs_with_pages, start=1):
        excerpt = _balanced_doc_excerpt(doc_name, paged_texts, per_doc_budget)
        sections.append(f"=== DOCUMENT {idx}/{len(docs_with_pages)}: {doc_name} ===\n{excerpt}")

    combined_prompt = (
        "Synthesize EVERY document below rather than focusing on only one file. "
        "Cover each file in tldr and key_points. Prefix each key_point.text and action_item.text "
        "with `[filename] ` and put its integer page number(s) in `pages`.\n\n"
        + "\n\n".join(sections)
    )
    return await _summary_call(provider, label, combined_prompt)
