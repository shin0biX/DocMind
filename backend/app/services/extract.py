from __future__ import annotations

import csv
import io
import json
import re
from datetime import date, datetime
from difflib import SequenceMatcher
from typing import Any

INVOICE_FIELDS = [
    "vendor",
    "invoice_number",
    "issue_date",
    "due_date",
    "currency",
    "subtotal",
    "tax",
    "total",
    "line_items",
]
CONTRACT_FIELDS = [
    "parties",
    "effective_date",
    "term",
    "auto_renewal",
    "termination_notice_period",
    "governing_law",
    "payment_terms",
    "liability_cap",
    "confidentiality_term",
]

_ISO_DATE_RE = re.compile(r"\b(\d{4}-\d{2}-\d{2})\b")
_WORD_RE = re.compile(r"[a-z0-9]{2,}")


def preset_fields(preset: str) -> list[str]:
    if preset == "invoice":
        return INVOICE_FIELDS
    if preset == "contract":
        return CONTRACT_FIELDS
    return []


def preset_schema(preset: str) -> dict[str, Any]:
    fields = preset_fields(preset)
    return {
        "type": "object",
        "properties": {
            field: {
                "type": "string",
                "description": field.replace("_", " "),
            }
            for field in fields
        },
    }


def _norm(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip().lower()


def verify_quote(quote: str, page_text: str, threshold: float = 0.9) -> bool:
    if not quote or not page_text:
        return False
    q = _norm(quote)
    p = _norm(page_text)
    if not q:
        return False
    if q in p:
        return True
    if len(q) >= len(p) * 0.5:
        return SequenceMatcher(None, q, p).ratio() >= threshold
    # Slide a window roughly matching quote length across longer pages.
    win = len(q)
    step = max(1, win // 4)
    for start in range(0, max(len(p) - win + 1, 1), step):
        snippet = p[start:start + win + 12]
        if SequenceMatcher(None, q, snippet).ratio() >= threshold:
            return True
    return False


def validate_field_value(field_name: str, value: Any, field_schema: dict | None = None) -> Any:
    """Validate/normalise common date and numeric/currency extraction fields."""
    if value is None or value == "":
        return value
    if not isinstance(value, str):
        return value
    cleaned = value.strip()
    fmt = (field_schema or {}).get("format") or (field_schema or {}).get("type") or ""
    is_date = fmt == "date" or field_name.endswith("_date")
    if is_date:
        match = _ISO_DATE_RE.search(cleaned)
        if match:
            return match.group(1)
        for pattern in ("%Y/%m/%d", "%B %d, %Y", "%b %d, %Y", "%m/%d/%Y", "%d/%m/%Y"):
            try:
                return datetime.strptime(cleaned, pattern).date().isoformat()
            except ValueError:
                continue
        try:
            return date.fromisoformat(cleaned).isoformat()
        except ValueError:
            return cleaned
    return cleaned


def confidence(value: Any, verified: bool, *, model_confidence: str | None = None) -> str:
    if value is None or value == "":
        return "low"
    if not verified:
        return "low"
    if model_confidence in {"high", "medium", "low"}:
        return model_confidence
    return "high"


def locate_quote_source(
    quote: str,
    pages: list[Any],
    chunks: list[Any] | None = None,
    *,
    preferred_page: int | None = None,
) -> dict[str, Any] | None:
    """Find the verified page and normalised chunk bboxes matching a quote."""
    if not quote or not str(quote).strip():
        return None
    quote_str = str(quote).strip()
    ordered_pages = list(pages)
    if preferred_page is not None:
        ordered_pages.sort(key=lambda p: (0 if p.page_no == preferred_page else 1, p.page_no))

    matched_page = None
    for page in ordered_pages:
        if verify_quote(quote_str, getattr(page, "text", "") or ""):
            matched_page = page
            break

    if matched_page is None:
        return {
            "page": preferred_page or 1,
            "quote": quote_str,
            "bboxes": [],
            "verified": False,
        }

    page_no = int(matched_page.page_no)
    bboxes: list[dict] = []
    if chunks:
        q_norm = _norm(quote_str)
        q_tokens = set(_WORD_RE.findall(q_norm))
        best_score = -1.0
        best_chunk = None
        for chunk in chunks:
            if chunk.page_start <= page_no <= chunk.page_end:
                c_norm = _norm(chunk.text)
                if q_norm in c_norm:
                    best_chunk = chunk
                    break
                c_tokens = set(_WORD_RE.findall(c_norm))
                score = len(q_tokens & c_tokens) / max(len(q_tokens), 1)
                if score > best_score:
                    best_score = score
                    best_chunk = chunk
        if best_chunk is not None:
            bboxes = [
                box for box in (best_chunk.bboxes or [])
                if int(box.get("page", page_no)) == page_no
            ]

    return {
        "page": page_no,
        "quote": quote_str,
        "bboxes": bboxes,
        "verified": True,
    }


def normalize_extraction_result(
    raw: dict[str, Any],
    fields: list[str],
    pages: list[Any],
    chunks: list[Any] | None = None,
    schema_props: dict[str, dict] | None = None,
) -> dict[str, dict[str, Any]]:
    """Build {field: {value, confidence, source}} with verified quotes and bboxes."""
    props = schema_props or {}
    out: dict[str, dict[str, Any]] = {}
    raw_dict = raw if isinstance(raw, dict) else {}

    for field in fields:
        entry = raw_dict.get(field)
        preferred_page: int | None = None
        model_conf: str | None = None
        quote = ""
        if isinstance(entry, dict) and ("value" in entry or "quote" in entry):
            value = entry.get("value")
            quote = str(entry.get("quote") or "").strip()
            if not quote and isinstance(value, (str, int, float)):
                quote = str(value)
            if isinstance(entry.get("page"), int) and entry["page"] >= 1:
                preferred_page = entry["page"]
            if entry.get("confidence") in {"high", "medium", "low"}:
                model_conf = entry["confidence"]
        else:
            value = entry
            if isinstance(value, (str, int, float)):
                quote = str(value)
            elif isinstance(value, (list, dict)) and value:
                quote = json.dumps(value)

        value = validate_field_value(field, value, props.get(field))
        source = locate_quote_source(quote, pages, chunks, preferred_page=preferred_page)
        verified = bool(source and source.get("verified"))
        out[field] = {
            "value": value,
            "confidence": confidence(value, verified, model_confidence=model_conf),
            "source": source,
        }
    return out


def extraction_to_csv(result: dict[str, Any]) -> str:
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["field", "value", "confidence", "page", "verified", "quote"])
    for field, item in (result or {}).items():
        if not isinstance(item, dict):
            continue
        source = item.get("source") or {}
        val = item.get("value")
        if isinstance(val, (dict, list)):
            val = json.dumps(val, ensure_ascii=False)
        writer.writerow([
            field,
            "" if val is None else str(val),
            item.get("confidence", "low"),
            source.get("page", ""),
            bool(source.get("verified", False)),
            source.get("quote", ""),
        ])
    return buf.getvalue()
