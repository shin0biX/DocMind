from __future__ import annotations

import json
from pathlib import Path

from app.config import settings

_PRICES = Path(__file__).resolve().parents[2] / "prices.json"


def price_for(model: str) -> dict | None:
    try:
        prices = json.loads(_PRICES.read_text())
    except Exception:
        return None
    return prices.get(model)


def compute_cost(model: str, prompt_tokens: int, completion_tokens: int) -> float | None:
    p = price_for(model)
    if not p:
        return None
    return (prompt_tokens * p["input"] + completion_tokens * p["output"]) / 1_000_000


def cap_for(is_guest: bool) -> float:
    return settings.guest_daily_cost_cap_usd if is_guest else settings.user_daily_cost_cap_usd


def check_cap(spent_today: float, is_guest: bool) -> bool:
    return spent_today < cap_for(is_guest)
