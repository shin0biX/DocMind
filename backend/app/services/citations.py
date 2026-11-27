from __future__ import annotations

import re
from dataclasses import dataclass

MARKER_RE = re.compile(r"\[(\d+)\]")


@dataclass
class Citation:
    n: int
    chunk_id: str


def parse_markers(answer: str, k: int) -> list[int]:
    """Extract valid 1..k markers, drop rest."""
    return sorted({int(m) for m in MARKER_RE.findall(answer) if 1 <= int(m) <= k})


def split_sentences(answer: str) -> list[str]:
    lines = [l for l in answer.split("\n") if not l.strip().upper().startswith("HEADLINE:")]
    text = "\n".join(lines)
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n+", text) if s.strip()]


def grounding(answer: str, valid_markers: set[int]) -> tuple[int, int]:
    """Count sentences carrying a valid marker."""
    sentences = split_sentences(answer)
    supported = sum(1 for s in sentences if any(int(m) in valid_markers for m in MARKER_RE.findall(s)))
    return supported, len(sentences)


def parse_headline(answer: str) -> tuple[str, str]:
    """Return (headline, body). Headline from HEADLINE: first line."""
    lines = answer.split("\n", 1)
    first = lines[0].strip()
    if first.upper().startswith("HEADLINE:"):
        headline = first.split(":", 1)[1].strip()
        body = lines[1].strip() if len(lines) > 1 else ""
        return headline, body
    return "", answer
