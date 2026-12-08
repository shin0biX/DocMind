"""Replay the M12 answers through the old and new claim segmentation.

The benchmark's claim counts came from splitting each answer into sentences. The
old splitter broke on initials and page references ("P. Raghunathan", "(p. 18)")
and on numbered list labels, producing marker-less fragments that were then
counted as unsupported claims. This script re-segments the same 70 recorded
answers with both rules and reports what changed, without calling any model.

Run from the benchmark directory:
    ../../.venv/bin/python scripts/replay_claim_extraction.py
"""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ANSWERS = ROOT / "results" / "recto" / "answers.json"
OUT = ROOT / "results" / "analysis"

MARKER_RE = re.compile(r"\[(\d+)\]")

# The pre-M12.1 rule, kept verbatim for comparison.
LEGACY_ABBR_RE = re.compile(
    r"\b(?:vs|No|Inc|Ltd|Corp|Co|Sec|Art|Para|Cl|Fig|Dr|Mr|Ms|Mrs|e\.g|i\.e|etc)\.",
    re.IGNORECASE,
)


def legacy_split(answer: str) -> list[str]:
    lines = [line for line in answer.split("\n") if not line.strip().upper().startswith("HEADLINE:")]
    text = "\n".join(lines)
    protected = LEGACY_ABBR_RE.sub(lambda m: m.group(0)[:-1] + "<ABBR_DOT>", text)
    out: list[str] = []
    for part in re.split(r"(?<=[.!?])\s+|\n+", protected):
        cleaned = part.replace("<ABBR_DOT>", ".").strip()
        if not cleaned:
            continue
        if not re.search(r"[A-Za-z0-9]", MARKER_RE.sub("", cleaned)):
            if out:
                out[-1] = f"{out[-1]} {cleaned}".strip()
            continue
        leading = re.match(r"^((?:\[\d+\]\s*)+)", cleaned)
        if leading and out:
            out[-1] = f"{out[-1]} {leading.group(1).strip()}".strip()
            cleaned = cleaned[leading.end():].strip()
            if not re.search(r"[A-Za-z0-9]", MARKER_RE.sub("", cleaned)):
                continue
        out.append(cleaned)
    return out


def is_fragment(sentence: str) -> bool:
    """A sentence that cannot stand as a claim: no marker, no terminal punctuation, 1-3 words."""
    stripped = sentence.strip()
    if MARKER_RE.search(stripped):
        return False
    words = stripped.split()
    if not words:
        return True
    return len(words) <= 3 or not stripped.endswith((".", "!", "?", '"', "”"))


def summarise(sentences: list[str], gold_claims: int) -> dict:
    markerless = [s for s in sentences if not MARKER_RE.search(s)]
    fragments = [s for s in sentences if is_fragment(s)]
    return {
        "sentences": len(sentences),
        "markerless": len(markerless),
        "fragments": len(fragments),
        "delta_vs_recorded_claims": len(sentences) - gold_claims,
        "fragment_examples": [s[:120] for s in fragments[:3]],
    }


def main() -> int:
    from app.services.citations import split_sentences

    answers = json.loads(ANSWERS.read_text())
    report: dict = {"arms": {}}
    for arm in ("shared_conversation", "fresh_conversation"):
        rows = []
        totals = {"legacy": {"sentences": 0, "fragments": 0}, "new": {"sentences": 0, "fragments": 0},
                  "recorded_claims": 0}
        for record in answers[arm]["questions"]:
            answer = record.get("raw_response") or ""
            recorded = len(record.get("claims") or [])
            old = summarise(legacy_split(answer), recorded)
            new = summarise(split_sentences(answer), recorded)
            if old["fragments"] or new["fragments"]:
                rows.append({
                    "id": record["question_id"],
                    "recorded_claims": recorded,
                    "legacy": old,
                    "new": new,
                })
            totals["recorded_claims"] += recorded
            for key in ("sentences", "fragments"):
                totals["legacy"][key] += old[key]
                totals["new"][key] += new[key]
        report["arms"][arm] = {"totals": totals, "changed_questions": rows}

    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "claim_extraction_replay.json").write_text(json.dumps(report, indent=2) + "\n")

    lines = [
        "# M12.2 — Claim segmentation replay (no model calls)",
        "",
        "Same recorded answers, old vs new sentence rules. A *fragment* is a sentence",
        "with no citation marker that cannot stand as a claim (1-3 words or no terminal",
        "punctuation); those were previously counted as unsupported claims.",
        "",
    ]
    for arm, data in report["arms"].items():
        t = data["totals"]
        lines += [
            f"## {arm}",
            "",
            f"- recorded claims: `{t['recorded_claims']}`",
            f"- legacy splitter: `{t['legacy']['sentences']}` sentences, "
            f"`{t['legacy']['fragments']}` fragments",
            f"- new splitter: `{t['new']['sentences']}` sentences, "
            f"`{t['new']['fragments']}` fragments",
            "",
        ]
        for row in data["changed_questions"][:12]:
            lines.append(
                f"- {row['id']}: fragments `{row['legacy']['fragments']}` -> "
                f"`{row['new']['fragments']}`, sentences `{row['legacy']['sentences']}` -> "
                f"`{row['new']['sentences']}`"
            )
        lines.append("")
    (OUT / "claim_extraction_replay.md").write_text("\n".join(lines) + "\n")
    print(json.dumps({arm: data["totals"] for arm, data in report["arms"].items()}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
