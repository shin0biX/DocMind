from __future__ import annotations

import re

# Section headings common in handouts, question banks and lecture notes.
HEADING_RE = re.compile(
    r"^(answers?\b.*|q\.?\s*no\.?\s*.*questions?.*|unit\s+\d+\b.*|chapter\s+\d+\b.*"
    r"|section\s+\d+\b.*|.*question\s+bank.*|.*answer\s+key.*)$",
    re.IGNORECASE,
)
ITEM_RE = re.compile(r"^\s*\d{1,2}\s*[.)]\s+")
# "Q. No. Short Answer Questions 1. ..." — the heading and first item share a line.
SPLIT_HEADING_RE = re.compile(
    r"^(q\.?\s*no\.?\s*[^0-9]{0,60}?questions?|answers?(?:\s*\([^)]*\))?)\s+(?=\d)",
    re.IGNORECASE,
)
CO_RE = re.compile(r"^CO\d+$", re.IGNORECASE)
# PDF layout often puts "Q. No." / "1." on their own visual line.
PENDING_HEADING_RE = re.compile(r"^(q\.?|q\.?\s*no\.?|answers?|answer\s+key)\s*$", re.IGNORECASE)
PENDING_PREFIX_RE = re.compile(r"^q\.?\s*no\.?\s*$", re.IGNORECASE)
PENDING_ITEM_RE = re.compile(r"^\d{1,2}\s*[.)]\s*$")
QUESTION_VERB_RE = re.compile(
    r"^(what|why|how|when|where|which|who|whom|define|state|explain|find|classify"
    r"|calculate|compute|show|prove|verify|determine|is|are|do|does|can|write|give"
    r"|describe|consider|suppose|assume|let|evaluate|solve|derive|draw|list|name"
    r"|identify|compare|discuss|illustrate)\b",
    re.IGNORECASE,
)


def is_answers_section(section: str | None) -> bool:
    return (section or "").strip().lower().startswith(("answer", "answer key"))


def structure_text(text: str) -> str:
    """Turn a flat page into blocks: `## heading` and one block per numbered item.

    PDF text extraction returns one long line-per-visual-line stream. Without this,
    a whole page becomes a single paragraph and questions and answers are chunked
    together.
    """
    blocks: list[str] = []
    current: list[str] = []
    pending: str | None = None
    pending_is_heading = False

    def flush() -> None:
        if current:
            blocks.append(" ".join(current))
            current.clear()

    for raw in text.splitlines():
        line = raw.strip()
        if line.startswith("## "):
            flush()
            blocks.append(line)
            continue
        if not line or CO_RE.match(line):
            # Keep a half-read heading/item across blank lines: PDF tables and
            # two-column layouts insert them between "Q." / "No." / item numbers.
            flush()
            continue
        if pending is not None:
            combined = f"{pending} {line}"
            if pending_is_heading and ITEM_RE.match(line):
                flush()
                blocks.append(f"## {pending}")
                pending = None
                # fall through to handle the item line
            elif pending_is_heading and PENDING_PREFIX_RE.match(combined):
                pending = combined
                continue
            elif pending_is_heading and len(combined) <= 100:
                flush()
                blocks.append(f"## {combined}")
                pending = None
                continue
            else:
                current.append(combined)
                pending = None
                continue
        if PENDING_HEADING_RE.match(line):
            pending, pending_is_heading = line, True
            continue
        if PENDING_ITEM_RE.match(line):
            pending, pending_is_heading = line, False
            continue
        split = SPLIT_HEADING_RE.match(line)
        if split:
            flush()
            blocks.append(f"## {split.group(1).strip()}")
            rest = line[split.end():].strip()
            if rest:
                current.append(rest)
            continue
        if HEADING_RE.match(line) and len(line) <= 100:
            flush()
            blocks.append(f"## {line}")
            continue
        if ITEM_RE.match(line):
            flush()
            current.append(line)
            continue
        current.append(line)
    if pending is not None:
        if pending_is_heading:
            flush()
            blocks.append(f"## {pending}")
        else:
            current.append(pending)
    flush()
    return "\n\n".join(blocks)


def display_text(text: str) -> str:
    """Text for the on-screen viewer: drop the internal `##` heading markers."""
    return re.sub(r"(?m)^##\s*", "", text)


def extract_questions(pages: list[str], limit: int = 100) -> list[str]:
    """Copy the numbered questions that already exist in a question-bank document."""
    structured = structure_text("\n\n".join(pages))
    questions: list[str] = []
    seen: set[str] = set()
    section = ""
    for block in structured.split("\n\n"):
        block = block.strip()
        if not block:
            continue
        if block.startswith("## "):
            section = block[3:].strip()
            continue
        if is_answers_section(section):
            continue
        match = ITEM_RE.match(block)
        if not match:
            continue
        body = block[match.end():].strip()
        body = re.split(r"\s+CO\d+\b", body)[0].strip()
        if len(body) < 8:
            continue
        if len(body) > 500:
            body = body[:500].rsplit(" ", 1)[0] + "…"
        key = body.lower()
        if key in seen:
            continue
        seen.add(key)
        questions.append(body)
        if len(questions) >= limit:
            break
    return questions
