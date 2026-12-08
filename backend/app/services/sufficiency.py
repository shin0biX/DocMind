"""Evidence sufficiency: is there evidence, or merely a topical match?

Similarity thresholds answer "did retrieval find something about this subject?",
which is not the same question as "do the documents contain the fact that was
asked for?". An unanswerable question such as *"What average price per tonne did
Kestrelvale pay Aalton Steel Group?"* retrieves supplier, entity and contract
chunks with healthy cosine scores; the missing thing is the relation itself.

This module inspects the evidence rather than the score:

* hard anchors (part numbers, clause references, quoted strings) must appear in
  the retrieved evidence, otherwise the answer would describe a different object;
* "absent concepts" — content words of the question that appear nowhere in the
  target documents — mark a relation the corpus does not discuss;
* content coverage measures whether the evidence actually talks about what was
  asked.

Every judgement is deterministic and explainable: the result names the anchors
and concepts that were missing, and that reason is shown to the user.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

# Words that describe the *act of asking* rather than the subject. They never
# count as a concept the documents must contain.
GENERIC = frozenset(
    """
    a an the and or but if then than that this these those there here it its they
    them their we our you your i me my he she his her who whom whose which what
    when where why how is are was were be been being am do does did done have has
    had having can could would should will shall may might must not no yes any all
    each both other some such only more most much many few several about above
    after again against also among around because before below between during
    into over under until while with within without from for to of in on at by as
    per via across per-cent percent
    according document documents report reports source sources page pages stated
    says said show shows shown give gives given list lists provide provides
    identify explain describe state mention mentioned note noted total amount
    value figure figures number numbers please answer question questions
    company group business entity organisation organization firm
    fiscal year years fy half quarter period end ending as at
    result results outcome answer finding findings detail details
    quote quoted quoting exact exactly wording word verbatim cite cited citation
    calculate calculated compute computed calculation using use used show shown
    work workings reconcile reconciled quantify quantified explain describes
    describe identify identified compare compared comparison result results
    round rounded decimal place places one two three combined calculate
    entitled produce produced keep keeping buying different occurred involving
    applied since removed scheme claimed satisfy represent largest smallest
    based following per-cent percentage-point percentage-points
    """.split()  # noqa: SIM905 - readable word list
)

# Same identifier shape the retrieval layer matches literally: KV-440X, F-01,
# EX-2026-03, INC-2026-0912.
_IDENTIFIER_RE = re.compile(
    r"\b(?=[A-Z0-9][A-Z0-9/\-]{2,}\b)(?=[A-Z0-9/\-]*\d)[A-Z][A-Z0-9]*(?:[-/][A-Z0-9]+)+\b"
)
_CLAUSE_REF_RE = re.compile(
    r"\b(?:clause|section|schedule|paragraph|note)\s+\d+(?:\.\d+)*", re.IGNORECASE
)
_QUOTED_RE = re.compile(r"[\"\u201c\u2018']([^\"\u201d\u2019']{5,})[\"\u201d\u2019']")
_WORD_RE = re.compile(r"[a-z0-9][a-z0-9%.\-]*", re.IGNORECASE)
_POSSESSIVE_RE = re.compile(r"['\u2019]s\b")
_CAPITALIZED_RE = re.compile(r"\b[A-Z][a-z]{2,}(?:\s+[A-Z][a-z]{2,}){0,2}\b")
_MONTHS = frozenset(
    {
        "january", "february", "march", "april", "may", "june",
        "july", "august", "september", "october", "november", "december",
    }
)


@dataclass
class Sufficiency:
    sufficient: bool
    score: float
    reason: str = ""
    missing_anchors: list[str] = field(default_factory=list)
    absent_concepts: list[str] = field(default_factory=list)
    missing_concepts: list[str] = field(default_factory=list)

    def as_dict(self) -> dict:
        return {
            "sufficient": self.sufficient,
            "score": round(self.score, 3),
            "reason": self.reason,
            "missing_anchors": self.missing_anchors,
            "absent_concepts": self.absent_concepts,
            "missing_concepts": self.missing_concepts,
        }


def normalize(text: str) -> str:
    text = _POSSESSIVE_RE.sub("", text.lower())
    text = re.sub(r"[^a-z0-9%£$€.\- ]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def _stem(word: str) -> str:
    if len(word) > 5 and word.endswith("ies"):
        return word[:-3] + "y"
    if len(word) > 4 and word.endswith("es") and not word.endswith("ses"):
        return word[:-2]
    if len(word) > 4 and word.endswith("s") and not word.endswith("ss"):
        return word[:-1]
    return word


def exact_identifier_terms(question: str) -> list[str]:
    """Literal identifiers and clause references the question names."""
    found = [
        *_IDENTIFIER_RE.findall(question),
        *_CLAUSE_REF_RE.findall(question),
    ]
    out: list[str] = []
    for term in found:
        clean = term.strip()
        if clean and clean.lower() not in {t.lower() for t in out}:
            out.append(clean)
    return out


def quoted_terms(question: str) -> list[str]:
    return [m.group(1).strip() for m in _QUOTED_RE.finditer(question) if m.group(1).strip()]


def entity_terms(question: str) -> list[str]:
    """Proper-noun phrases the question is about (Kestrelvale, Aalton Steel Group)."""
    out: list[str] = []
    for match in _CAPITALIZED_RE.finditer(question):
        phrase = match.group(0).strip()
        words = [w.lower() for w in phrase.split()]
        if words[0] in GENERIC or words[0] in _MONTHS:
            continue
        if all(word in GENERIC for word in words):
            continue
        # A capitalized word that opens a sentence is usually an instruction
        # verb ("Quote the exact wording…"), not the name of a thing.
        prefix = question[: match.start()].rstrip()
        if not prefix or prefix[-1] in ".?!:\n":
            continue
        if phrase not in out:
            out.append(phrase)
    return out


def content_terms(question: str) -> list[str]:
    """Stemmed content words of the question, in order, without duplicates."""
    words = [w.lower() for w in _WORD_RE.findall(question)]
    out: list[str] = []
    for word in words:
        word = word.strip(".-")
        if len(word) < 3 or word in GENERIC:
            continue
        if re.fullmatch(r"\d{1,4}", word) or re.fullmatch(r"fy\d{2,4}", word):
            continue  # numbers and periods are handled by the anchors
        stem = _stem(word)
        if stem not in out:
            out.append(stem)
    return out


def _is_attribute_noun(stem: str) -> bool:
    """Content word that names a thing, not a verb form or a modifier.

    Only nouns can be "a relation the documents never discuss". A paraphrase in a
    verb ("accounted for" vs "represented") or an adjective must not turn a
    perfectly answerable question into an abstention.
    """
    if len(stem) < 4:
        return False
    return not stem.endswith(("ed", "ing", "ly", "ous", "ive", "al", "ic"))


def absent_attributes(question: str, corpus_texts: list[str]) -> list[str]:
    """Question nouns that appear nowhere in the target documents.

    Measured on the M12 corpus: requiring two such nouns fires on the questions
    that ask about an absent relation (an engagement partner, a price per tonne)
    and not on the answerable ones, whose disagreements with the corpus are
    verb forms or paraphrases.
    """
    corpus_norm = " \n ".join(normalize(text) for text in corpus_texts)
    entity_stems = {
        _stem(word)
        for entity in entity_terms(question)
        for word in _WORD_RE.findall(entity.lower())
    }
    out: list[str] = []
    for stem in content_terms(question):
        if stem in entity_stems or not _is_attribute_noun(stem):
            continue
        if not _concept_present(stem, corpus_norm):
            out.append(stem)
    return out


def _present(term: str, texts: list[str]) -> bool:
    needle = normalize(term)
    if not needle:
        return True
    return any(needle in normalize(text) for text in texts)


def _concept_present(stem: str, text_norm: str) -> bool:
    return re.search(rf"(?<![a-z0-9]){re.escape(stem)}", text_norm) is not None


def relation_gaps(
    question: str, corpus_texts: list[str], *, window: int = 10
) -> list[str]:
    """Entities that never appear near any attribute the question asks about.

    *"How many people were employed at the Leeds distribution centre?"* retrieves
    chunks full of Leeds and full of headcount, but if no passage puts a number of
    employees next to Leeds, the document does not answer the question. Proximity
    in the source is a crude but honest proxy for "this relation is discussed".
    """
    entities = entity_terms(question)
    if not entities:
        return []
    stems = content_terms(question)
    entity_stems = {
        _stem(word) for entity in entities for word in _WORD_RE.findall(entity.lower())
    }
    attributes = [stem for stem in stems if stem not in entity_stems]
    if not attributes:
        return []
    tokens = normalize(" \n ".join(corpus_texts)).split()
    if not tokens:
        return entities
    positions: dict[str, list[int]] = {entity: [] for entity in entities}
    for index, token in enumerate(tokens):
        stem = _stem(token.strip(".-%"))
        for entity in entities:
            if stem in {
                _stem(word) for word in _WORD_RE.findall(entity.lower())
            } and index not in positions[entity]:
                positions[entity].append(index)
    gaps: list[str] = []
    for entity, spots in positions.items():
        if not spots:
            gaps.append(entity)
            continue
        supported = False
        for spot in spots[:200]:
            lo, hi = max(0, spot - window), min(len(tokens), spot + window + 1)
            if any(
                _stem(token) in attributes for token in tokens[lo:hi]
            ):
                supported = True
                break
        if not supported:
            gaps.append(entity)
    return gaps


def assess(
    question: str,
    evidence: list[str],
    *,
    corpus_texts: list[str] | None = None,
    min_coverage: float = 0.5,
    require_absent_concepts: bool = True,
) -> Sufficiency:
    """Judge whether ``evidence`` can answer ``question``.

    ``corpus_texts`` is the text of the target documents (all chunks). When it is
    provided, a question concept that appears nowhere in the corpus is treated as
    a relation the documents do not discuss — the signature of a topical but
    unanswerable question. Without it only evidence coverage is judged, because
    "absent from these three chunks" cannot be told apart from "retrieved badly".
    """
    if not evidence:
        return Sufficiency(False, 0.0, "no evidence retrieved")

    evidence_norm = [normalize(text) for text in evidence]
    joined = " \n ".join(evidence_norm)
    corpus_norm = " \n ".join(normalize(text) for text in corpus_texts) if corpus_texts else ""

    missing_anchors = [
        term
        for term in [*exact_identifier_terms(question), *quoted_terms(question)]
        if not _present(term, evidence)
    ]

    concepts = content_terms(question)
    absent: list[str] = []
    missing: list[str] = []
    for stem in concepts:
        if corpus_texts and not _concept_present(stem, corpus_norm):
            absent.append(stem)
        elif not _concept_present(stem, joined):
            missing.append(stem)

    coverage = 1.0 if not concepts else (len(concepts) - len(absent) - len(missing)) / len(concepts)
    score = coverage

    if missing_anchors:
        return Sufficiency(
            False,
            score,
            f"the question names {', '.join(missing_anchors)}, which the retrieved evidence does not contain",
            missing_anchors=missing_anchors,
            absent_concepts=absent,
            missing_concepts=missing,
        )
    absent_nouns = absent_attributes(question, corpus_texts) if corpus_texts else []
    if require_absent_concepts and len(absent_nouns) >= 2:
        return Sufficiency(
            False,
            score,
            f"the documents do not discuss {', '.join(absent_nouns[:4])}",
            absent_concepts=absent,
            missing_concepts=missing,
        )

    if coverage < min_coverage:
        return Sufficiency(
            False,
            score,
            f"only {coverage:.0%} of the question's concepts appear in the evidence"
            + (f" (missing: {', '.join(missing[:4])})" if missing else ""),
            absent_concepts=absent,
            missing_concepts=missing,
        )
    return Sufficiency(True, score, "", absent_concepts=absent, missing_concepts=missing)
