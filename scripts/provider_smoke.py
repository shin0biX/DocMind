#!/usr/bin/env python3
"""One-prompt provider smoke check.

Use before a live benchmark: builds the app's LLM provider exactly as
the API does (``get_llm_provider`` — settings + fallbacks + per-user
config hook) and sends a single tiny prompt. Nothing is spent beyond
that one call, and no document text is involved.

Exit codes:
    0  provider answered
    2  rate/usage limited (e.g. HTTP 429 monthly cap)
    3  policy-blocked (e.g. the 400 train-on-data gate)
    4  authentication failed
    5  any other failure (network, timeout, malformed reply)

Run from the repo root:
    PYTHONPATH=backend uv run python scripts/provider_smoke.py
"""
from __future__ import annotations

import asyncio
import sys
import time

sys.path.insert(0, "backend")

from app.config import settings  # noqa: E402
from app.providers.llm import get_fast_llm_provider, get_llm_provider  # noqa: E402
from app.providers.llm.base import format_llm_error  # noqa: E402

PROMPT = [{"role": "user", "content": "Reply with exactly: OK"}]


def classify(exc: Exception) -> int:
    text = f"{type(exc).__name__} {exc}".lower()
    if "ratelimit" in text or "429" in text or "usage limit" in text:
        return 2
    if "400" in text or "train" in text or "policy" in text or "blocked" in text:
        return 3
    if "authentication" in text or "unauthorized" in text or "invalid api key" in text or "401" in text:
        return 4
    return 5


async def probe(label: str, provider) -> int:
    print(f"{label}: provider={provider.name} model={getattr(provider, '_model', '?')}")
    started = time.monotonic()
    try:
        reply = await provider.complete_text(PROMPT)
    except Exception as exc:  # noqa: BLE001 - smoke script reports, never crashes
        code = classify(exc)
        print(f"{label}: FAILED ({format_llm_error(exc, label)})")
        return code
    elapsed = time.monotonic() - started
    print(f"{label}: OK in {elapsed:.1f}s -> {reply[:80]!r}")
    return 0


async def main() -> int:
    print(
        f"LLM_PROVIDER={settings.llm_provider} "
        f"LLM_MODEL_CHAT={settings.llm_model_chat} "
        f"LLM_MODEL_FAST={settings.llm_model_fast}"
    )
    fast_code = await probe("fast", get_fast_llm_provider())
    chat_code = await probe("chat", get_llm_provider())
    # A rate-limited fast model with a working chat model is the usual
    # free-tier shape; report the worst non-zero signal.
    return fast_code or chat_code


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
