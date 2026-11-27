from __future__ import annotations

import re
from difflib import SequenceMatcher

INVOICE_FIELDS = ["vendor", "invoice_number", "issue_date", "due_date", "currency",
                  "subtotal", "tax", "total", "line_items"]
CONTRACT_FIELDS = ["parties", "effective_date", "term", "auto_renewal",
                   "termination_notice_period", "governing_law", "payment_terms",
                   "liability_cap", "confidentiality_term"]


def preset_fields(preset: str) -> list[str]:
    if preset == "invoice":
        return INVOICE_FIELDS
    if preset == "contract":
        return CONTRACT_FIELDS
    return []


def verify_quote(quote: str, page_text: str, threshold: float = 0.9) -> bool:
    if not quote:
        return False
    norm = lambda s: re.sub(r"\s+", " ", s).strip().lower()
    q = norm(quote)
    p = norm(page_text)
    if q in p:
        return True
    return SequenceMatcher(None, q, p).ratio() >= threshold


def confidence(value, verified: bool) -> str:
    if value is None or value == "":
        return "low"
    return "high" if verified else "low"
