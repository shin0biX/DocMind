"""Separate the user's question from appended protocol/instruction text.

A benchmark, an API client, or a product integration often appends standing
instructions to the question ("Note: cite the document and page ... show
calculations ..."). Those sentences are not part of what the user asked, and
feeding them to decomposition, retrieval and the rewrite model corrupted the
pipeline:

* decomposition split on the imperative verbs ("show", "explain", "cite") and
  produced components with the protocol sentence attached;
* retrieval embedded the instruction text, diluting the actual question;
* one 25 s decomposition timeout followed.

The question is split into the *core* request (used for routing, rewriting,
decomposition, retrieval and generation) and the *instructions* (kept only as
answer-style guidance, never retrieved against).
"""

from __future__ import annotations

import re

# A sentence that is instructing the answering system rather than asking it
# something. Deliberately specific: a false positive would delete a real part of
# a user's question, which is worse than leaving an instruction in.
_INSTRUCTION_RE = re.compile(
    r"("
    r"\bcite\s+(?:the\s+)?(?:document|page|source|slide|sheet|clause)s?\b"
    r"|\b(?:answer|respond)\s+(?:independently|using\s+only|only\s+from|from\s+the\s+supplied)\b"
    r"|\bwithout\s+(?:relying\s+on|any\s+outside|using\s+outside|external)\b"
    r"|\b(?:show|include|state)\s+(?:your\s+|the\s+)?calculations?\b"
    r"|\bexplain\s+any\s+conflicting\b"
    r"|\bexplicitly\s+say\s+if\b"
    r"|\bfor\s+every\s+claim\b"
    r"|\b(?:do\s+not|don't)\s+(?:guess|invent|hallucinate|use\s+outside)\b"
    r"|\buse\s+only\s+the\s+(?:supplied|provided|attached)\b"
    r"|\banswer\s+the\s+question\s+(?:below|above)\b"
    r"|\bfollow\s+(?:the\s+)?(?:format|instructions?)\b"
    r"|\bprovide\s+(?:an?\s+)?exact\s+(?:supporting\s+)?quote\b"
    r"|\bstate\s+which\s+(?:one\s+)?governs\b"
    r")",
    re.IGNORECASE,
)

_INSTRUCTION_PREFIX_RE = re.compile(
    r"^\s*(?:note|notes|instructions?|benchmark(?:\s+protocol)?|protocol|guidelines?)\s*:",
    re.IGNORECASE,
)

_ABBR_RE = re.compile(
    r"\b(?:vs|No|Inc|Ltd|Corp|Co|Sec|Art|Cl|Fig|Dr|Mr|Ms|Mrs|p|pp|e\.g|i\.e|etc)\.",
    re.IGNORECASE,
)


def _sentences(text: str) -> list[str]:
    protected = _ABBR_RE.sub(lambda m: m.group(0)[:-1] + "<DOT>", text)
    parts = [
        part.replace("<DOT>", ".").strip()
        for part in re.split(r"(?<=[.!?])\s+", protected)
        if part.strip()
    ]
    return parts


def split_instructions(question: str) -> tuple[str, list[str]]:
    """Return ``(core_question, instructions)``.

    Only a *trailing* block of instruction sentences is removed, and at least one
    sentence must remain. A question that is itself an instruction is returned
    unchanged.
    """
    text = question.strip()
    if not text:
        return question, []

    # An explicitly prefixed block ("...\n\nNote: ...") is unambiguous.
    head, separator, tail = text.partition("\n\n")
    if separator and _INSTRUCTION_PREFIX_RE.match(tail):
        return head.strip(), [re.sub(r"^\s*[^:]+:\s*", "", tail).strip()]

    sentences = _sentences(text)
    if len(sentences) <= 1:
        if _INSTRUCTION_PREFIX_RE.match(text) and _INSTRUCTION_RE.search(text):
            return question, []
        return text, []

    instructions: list[str] = []
    keep = list(sentences)
    while len(keep) > 1 and (
        _INSTRUCTION_PREFIX_RE.match(keep[-1]) or _INSTRUCTION_RE.search(keep[-1])
    ):
        instructions.insert(0, keep.pop())

    # Also drop a leading prefixed instruction block, but never the whole text.
    while len(keep) > 1 and _INSTRUCTION_PREFIX_RE.match(keep[0]):
        first = keep.pop(0)
        instructions.append(re.sub(r"^\s*[^:]+:\s*", "", first).strip())

    core = " ".join(keep).strip()
    if not core:
        return text, []
    return core, [i for i in instructions if i]


def style_block(instructions: list[str]) -> str:
    """One short line of answer-style guidance for the generation prompt."""
    if not instructions:
        return ""
    joined = " ".join(instructions)
    joined = re.sub(r"\s+", " ", joined).strip()
    return joined[:600]
