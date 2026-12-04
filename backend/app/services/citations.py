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
    lines = [line for line in answer.split("\n") if not line.strip().upper().startswith("HEADLINE:")]
    text = "\n".join(lines)
    sentences: list[str] = []
    for part in re.split(r"(?<=[.!?])\s+|\n+", text):
        cleaned = part.strip()
        if not cleaned:
            continue
        if not re.search(r"[A-Za-z0-9]", MARKER_RE.sub("", cleaned)):
            # A marker split off from its sentence ("... 100. [1]") belongs to the
            # sentence before it, so support is not lost.
            if sentences:
                sentences[-1] = f"{sentences[-1]} {cleaned}".strip()
            continue
        sentences.append(cleaned)
    return sentences


def grounding(answer: str, valid_markers: set[int]) -> tuple[int, int]:
    """Count sentences carrying a valid marker."""
    sentences = split_sentences(answer)
    supported = sum(1 for s in sentences if any(int(m) in valid_markers for m in MARKER_RE.findall(s)))
    return supported, len(sentences)


def claims_breakdown(answer: str, valid_markers: set[int]) -> list[dict]:
    """Return per-sentence verification status and cited markers for the Evidence Inspector."""
    claims: list[dict] = []
    for sentence in split_sentences(answer):
        markers = [
            int(m)
            for m in dict.fromkeys(MARKER_RE.findall(sentence))
            if int(m) in valid_markers
        ]
        claims.append(
            {
                "text": sentence,
                "supported": bool(markers),
                "markers": markers,
            }
        )
    return claims


def parse_headline(answer: str) -> tuple[str, str]:
    """Return (headline, body). Headline from HEADLINE: first line."""
    lines = answer.split("\n", 1)
    first = lines[0].strip()
    if first.upper().startswith("HEADLINE:"):
        headline = MARKER_RE.sub("", first.split(":", 1)[1]).strip()
        body = lines[1].strip() if len(lines) > 1 else ""
        return headline, body
    return "", answer
