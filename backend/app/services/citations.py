from __future__ import annotations

import re
from collections.abc import Iterable
from dataclasses import dataclass

MARKER_RE = re.compile(r"\[(\d+)\]")
# A fragment that could still become a marker, e.g. "[", "[1", "[12".
_PARTIAL_MARKER_RE = re.compile(r"\[\d{0,3}")
# Dots that never end a sentence: titles, references ("p. 18", "cl. 5.1"),
# initials ("P. Raghunathan"), month abbreviations, and numbered list markers.
_ABBR_DOT_RE = re.compile(
    r"\b(?:vs|No|Nos|Inc|Ltd|Corp|Co|Sec|Art|Arts|Para|Cl|Cls|Fig|Figs|Dr|Mr|Ms|Mrs|Prof|"
    r"St|Ave|Vol|Ch|p|pp|approx|Dept|e\.g|i\.e|etc)\.(?=\s|$)"
    r"|\b[A-Z]\.(?=\s+(?:[A-Z0-9]|de|van|von))"
    r"|\b(?:Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)\.(?=\s+\d)"
    r"|(?<=\n)[ \t]*\d{1,2}\.(?=\s+[A-Z])",
    re.IGNORECASE,
)
_STRUCTURAL_HEADER_RE = re.compile(
    r"^(?:#{1,6}\s+.+|(?:[-*]\s+)?(?:\*{1,2}(?:\[c\d+\]\s*)?[^*\n]{1,140}[:?]\*{1,2}|\[c\d+\]\s+[^.\n]{1,140}\?))$",
    re.IGNORECASE,
)


@dataclass
class Citation:
    n: int
    chunk_id: str


def parse_markers(answer: str, k: int) -> list[int]:
    """Extract valid 1..k markers, drop rest."""
    return sorted({int(m) for m in MARKER_RE.findall(answer) if 1 <= int(m) <= k})


def _is_structural_header(line: str) -> bool:
    """True when a line is solely a formatting label or restated component question without claims."""
    if MARKER_RE.search(line):
        return False
    stripped = line.strip()
    if _STRUCTURAL_HEADER_RE.match(stripped):
        return len(stripped.split()) <= 18
    return False


def split_sentences(answer: str) -> list[str]:
    lines = [line for line in answer.split("\n") if not line.strip().upper().startswith("HEADLINE:")]
    text = "\n".join(lines)
    # Protect periods in common abbreviations ("Amendment No. 1", "v1 vs. v2") from splitting clauses.
    protected = _ABBR_DOT_RE.sub(lambda m: m.group(0)[:-1] + "<ABBR_DOT>", text)
    sentences: list[str] = []
    for part in re.split(r"(?<=[.!?])\s+|\n+", protected):
        cleaned = part.replace("<ABBR_DOT>", ".").strip()
        if not cleaned:
            continue
        if _is_structural_header(cleaned):
            continue
        if not re.search(r"[A-Za-z0-9]", MARKER_RE.sub("", cleaned)):
            # A marker split off from its sentence ("... 100. [1]") belongs to the
            # sentence before it, so support is not lost.
            if sentences:
                sentences[-1] = f"{sentences[-1]} {cleaned}".strip()
            continue
        # "... on 30 days written notice. [1] Termination for cause..." splits so the
        # marker opens the next sentence; it was written for the clause before it, and
        # leaving it there would mark a cited claim as having no source at all.
        leading = re.match(r"^((?:\[\d+\]\s*)+)", cleaned)
        if leading and sentences:
            sentences[-1] = f"{sentences[-1]} {leading.group(1).strip()}".strip()
            cleaned = cleaned[leading.end():].strip()
            if not re.search(r"[A-Za-z0-9]", MARKER_RE.sub("", cleaned)):
                continue
        # A lower-case fragment continues the previous clause: it is a quotation
        # breaking on an abbreviation this list does not know, or the tail of a
        # list item. Keeping it with its sentence preserves the citation.
        if sentences and not MARKER_RE.search(cleaned) and cleaned[:1].islower():
            sentences[-1] = f"{sentences[-1]} {cleaned}".strip()
            continue
        sentences.append(cleaned)

    # A numbered list label ("3. Dividend.") is a heading, not a claim. Merging
    # it forward keeps it out of the grounding denominator while preserving the
    # words it introduced.
    merged: list[str] = []
    carry = ""
    for sentence in sentences:
        if carry:
            sentence = f"{carry} {sentence}".strip()
            carry = ""
        if (
            not MARKER_RE.search(sentence)
            and re.fullmatch(r"(?:\d{1,2}[.)]|[-*•])\s+[A-Za-z][\w /&-]{0,40}\.", sentence.strip())
        ):
            carry = sentence.strip()
            continue
        merged.append(sentence)
    if carry:
        merged.append(carry)
    return merged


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


def strip_invalid_markers(text: str, valid: Iterable[int]) -> tuple[str, int]:
    """Remove markers the model was never given, returning (clean_text, removed_count).

    Invented markers are worse than no citation: they point at a source that does
    not exist while looking exactly like a real one.
    """
    allowed = set(valid)
    removed = 0

    def replace(match: re.Match[str]) -> str:
        nonlocal removed
        if int(match.group(1)) in allowed:
            return match.group(0)
        removed += 1
        return ""

    cleaned = MARKER_RE.sub(replace, text)
    if removed:
        cleaned = re.sub(r"[ \t]{2,}", " ", cleaned)
        cleaned = re.sub(r"[ \t]+([.,;:])", r"\1", cleaned)
    return cleaned, removed


class StreamingMarkerFilter:
    """Drop invented citation markers from a token stream as it is emitted.

    Providers split "[1]" across tokens, so a marker is held back until it is
    complete. Valid markers pass through unchanged; markers outside the source
    range are removed and counted. `flush` releases any held tail at the end.
    """

    def __init__(self, valid: Iterable[int]):
        self._valid = set(valid)
        self._buffer = ""
        self.removed = 0

    def feed(self, token: str) -> str:
        if not token:
            return ""
        self._buffer += token
        out: list[str] = []
        while self._buffer:
            start = self._buffer.find("[")
            if start == -1:
                out.append(self._buffer)
                self._buffer = ""
                break
            if start:
                out.append(self._buffer[:start])
                self._buffer = self._buffer[start:]
            match = re.match(r"\[(\d+)\]", self._buffer)
            if match:
                if int(match.group(1)) in self._valid:
                    out.append(match.group(0))
                else:
                    self.removed += 1
                self._buffer = self._buffer[match.end():]
                continue
            if _PARTIAL_MARKER_RE.fullmatch(self._buffer):
                # Might still become a marker, so wait for more tokens.
                break
            # A literal bracket that cannot be a marker ("[see note]"): emit it.
            out.append("[")
            self._buffer = self._buffer[1:]
        return "".join(out)

    def flush(self) -> str:
        rest, self._buffer = self._buffer, ""
        if rest and _PARTIAL_MARKER_RE.fullmatch(rest):
            self.removed += 1
            return ""
        return rest


def parse_headline(answer: str) -> tuple[str, str]:
    """Return (headline, body). Headline from HEADLINE: first line."""
    lines = answer.split("\n", 1)
    first = lines[0].strip()
    if first.upper().startswith("HEADLINE:"):
        headline = MARKER_RE.sub("", first.split(":", 1)[1]).strip()
        body = lines[1].strip() if len(lines) > 1 else ""
        return headline, body
    return "", answer
