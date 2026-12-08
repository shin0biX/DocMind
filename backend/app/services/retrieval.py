from __future__ import annotations

import logging
import math
import re
import time
from contextlib import suppress
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from app.config import settings
from app.providers.embeddings import get_embedding_provider
from app.services.chunking import count_tokens
from app.services.rerank import (
    blended_relevance_scores,
    lexical_rerank_with_scores,
    mmr,
    reciprocal_rank_fusion,
    rerank_candidates_with_scores,
)
from app.services.sufficiency import assess as assess_sufficiency
from app.services.text_structure import is_answers_section
from app.services.visibility import CHUNK_VISIBILITY_SQL
from sqlalchemy import bindparam, text
from sqlalchemy.ext.asyncio import AsyncSession

if TYPE_CHECKING:
    from app.services.decomposition import QuestionComponent, QuestionDecomposition

logger = logging.getLogger(__name__)


@dataclass
class Retrieved:
    id: str
    document_id: str
    document_name: str
    text: str
    page_start: int
    page_end: int
    section_title: str | None
    bboxes: list = field(default_factory=list)
    char_start: int = 0
    char_end: int = 0
    similarity: float = 0.0
    lexical: bool = False
    lexical_score: float = 0.0
    rerank_score: float = 0.0
    component_ids: list[str] = field(default_factory=list)


@dataclass
class ComponentRetrievalResult:
    """Per-component retrieval outcome, scores, and abstention decision."""

    component_id: str
    question: str
    abstained: bool
    abstain_reason: str = ""
    failed: bool = False
    error: str | None = None
    best_vector_score: float = 0.0
    best_rerank_score: float | None = None
    rerank_backend: str = "none"
    best_lexical_score: float = 0.0
    strict_lexical_hits: int = 0
    strong_lexical: bool = False
    content_coverage: float = 0.0
    sufficiency: dict = field(default_factory=dict)
    contradictions: list[dict] = field(default_factory=list)
    chunk_ids: list[str] = field(default_factory=list)
    candidate_pages: list[int] = field(default_factory=list)

    def as_dict(self) -> dict:
        return {
            "component_id": self.component_id,
            "question": self.question,
            "abstained": self.abstained,
            "abstain_reason": self.abstain_reason,
            "failed": self.failed,
            "error": self.error,
            "best_vector_score": round(self.best_vector_score, 4),
            "best_rerank_score": (
                round(self.best_rerank_score, 4) if self.best_rerank_score is not None else None
            ),
            "rerank_backend": self.rerank_backend,
            "best_lexical_score": round(self.best_lexical_score, 4),
            "strict_lexical_hits": self.strict_lexical_hits,
            "strong_lexical": self.strong_lexical,
            "content_coverage": round(self.content_coverage, 4),
            "sufficiency": dict(self.sufficiency),
            "contradictions": list(self.contradictions),
            "chunk_ids": list(self.chunk_ids),
            "candidate_pages": list(self.candidate_pages),
        }


@dataclass
class RetrievalBundle:
    """Merged candidate pool and component-level retrieval diagnostics."""

    chunks: list[Retrieved]
    abstained: bool
    abstain_reason: str = ""
    best_vector_score: float = 0.0
    best_rerank_score: float | None = None
    rerank_backend: str = "none"
    best_lexical_score: float = 0.0
    contradictions: list[dict] = field(default_factory=list)
    components: list[ComponentRetrievalResult] = field(default_factory=list)
    warm_pages: dict[str, list[int]] = field(default_factory=dict)


def as_vector(value) -> list[float]:
    """Normalise pgvector values (str, list, numpy array) into a float list."""
    if value is None:
        return []
    if isinstance(value, str):
        raw = value.strip().removeprefix("[").removesuffix("]")
        return [float(part) for part in raw.split(",") if part.strip()]
    if hasattr(value, "tolist"):
        value = value.tolist()
    return [float(x) for x in value]


NUMBER_RE = re.compile(r"\b(?:question|q)\s*(?:no\.?)?\s*#?(\d{1,3})\b", re.IGNORECASE)
_TYPED_QTY_RE = re.compile(
    r"(?:(usd|eur|gbp|inr|\$|€|£|₹)\s*(\d[\d,]*(?:\.\d+)?)|"
    r"(\d[\d,]*(?:\.\d+)?)\s*(%|percent|minutes?|mins?|hours?|hrs?|days?|months?|years?)\b)",
    re.IGNORECASE,
)
_CONTRA_BOILERPLATE = frozenset({
    "agreement", "party", "parties", "section", "clause", "contract", "provider",
    "customer", "northwind", "helios", "acme", "page", "document", "effective",
    "terms", "conditions", "services", "hereunder", "thereof", "shall", "must",
    "written", "prior", "notice", "notic",
})
_NEGATION_RE = re.compile(
    r"\b(?:not|never|neither|nor|no|cannot|can't|won't|may\s+not|shall\s+not|prohibited|excluded|without)\b",
    re.IGNORECASE,
)
_ASSERT_MODAL_RE = re.compile(
    r"\b(?:may|shall|must|will|required|permitted|entitled|includes?|covers?|applies|renews)\b",
    re.IGNORECASE,
)

STOPWORDS = {
    "the", "and", "for", "with", "what", "which", "how", "why", "when", "where",
    "who", "whom", "whose", "does", "did", "can", "could", "would", "should", "may",
    "might", "must", "will", "shall", "this", "that", "these", "those", "from",
    "are", "was", "were", "has", "have", "had", "not", "you", "your", "its",
    "into", "give", "explain", "describe", "answer", "question", "many", "much",
    "use", "using", "used", "tell", "show", "find", "list", "about", "there",
    "per", "result",
    "say", "says", "said", "mention", "mentions", "mentioned", "state", "states",
    "stated", "specify", "specifies", "specified", "document", "documents", "file",
    "files", "according", "between", "any",
}


def _content_tokens(text: str) -> set[str]:
    cleaned = re.sub(r"\b[a-z0-9_.-]+\.(?:pdf|docx?|txt)\b", " ", text.lower())
    return {
        token for token in re.findall(r"[a-z0-9]{3,}", cleaned)
        if token not in STOPWORDS
    }


def _stem(token: str) -> str:
    for suffix in ("ies", "ing", "ed", "es", "s"):
        if len(token) > len(suffix) + 3 and token.endswith(suffix):
            return (token[:-3] + "y") if suffix == "ies" else token[: -len(suffix)]
    return token


def _is_heading_only(text: str) -> bool:
    lines = [line for line in text.splitlines() if line.strip()]
    return bool(lines) and all(line.strip().startswith("#") for line in lines)


OVERVIEW_RE = re.compile(
    r"\b("
    r"what\s+(?:(?:is|are)\s+)?(?:all\s+(?:of\s+)?)?(?:this|these|those|the|my)\s+"
    r"(?:document|documents|doc|docs|file|files|pdf|pdfs|ppt|ppts|pptx|"
    r"presentation|presentations|deck|decks|slides?)(?:\s+(?:is|are))?\s+about|"
    r"what\s+(?:does|do)\s+(?:all\s+(?:of\s+)?)?(?:this|these|those|the|my)\s+"
    r"(?:document|documents|doc|docs|file|files|pdf|pdfs|ppt|ppts|pptx|"
    r"presentation|presentations|deck|decks|slides?)\s+(?:cover|contain|describe|include)|"
    r"what(?:'s|\s+is|\s+are)\s+(?:contained\s+)?in\s+(?:all\s+(?:of\s+)?)?"
    r"(?:this|these|those|the|my)\s+(?:project|workspace|folder|collection|files|documents)|"
    r"(?:tell\s+me|explain)\s+about\s+(?:all\s+(?:of\s+)?|each\s+(?:of\s+)?)?"
    r"(?:these|those|the)\s+(?:documents?|docs?|files?)|"
    r"each\s+(?:document|doc|file)|"
    r"summar(?:y|ise|ize)|overview|table of contents|"
    r"(?:main|key) (?:topic|topics|point|points|idea|ideas|subject|subjects|fact|facts|theme|themes|finding|findings|takeaway|takeaways)|"
    r"(?:compare|contrast|synthesize)\b.*\b(?:documents?|files?|pdfs?|slides?|ppts?)|"
    r"across (?:all|every|these|selected) (?:documents?|files?)"
    r")\b",
    re.IGNORECASE,
)

COMPREHENSIVE_RE = re.compile(
    r"\b("
    r"teach\s+me(\s+everything|\s+this|\s+the|\s+about|\s+in\s+detail)?|"
    r"walk\s+me\s+through|"
    r"study\s+guide|"
    r"(explain|cover|summarize|summarise)\s+(all|every|the\s+whole|the\s+entire|this\s+entire|this\s+whole)\b|"
    r"explain\s+(this|the)\s+(document|doc|pdf|ppt|pptx|presentation|deck|file|slides|chapter|unit|notes)"
    r"\s+(in\s+detail|step\s+by\s+step|from\s+start|completely|thoroughly)|"
    r"(full|complete|comprehensive|detailed)\s+(walkthrough|lesson|breakdown|explanation|study\s+notes)|"
    r"everything\s+in\s+(this|the)\s+(document|doc|pdf|ppt|pptx|presentation|deck|file|slides)"
    r")\b",
    re.IGNORECASE,
)


EXHAUSTIVE_RE = re.compile(
    r"\b("
    r"all|every|list|complete|entire|exhaustive|throughout|everything|each|compare|"
    r"differences|distinguish|types\s+of|kinds\s+of|categories|points|principles|"
    r"stages|steps|clauses|requirements|misunderstandings|topics|"
    r"summar(?:y|ise|ize)|end\s+to\s+end|whole"
    r")\b",
    re.IGNORECASE,
)


def is_comprehensive_query(question: str) -> bool:
    """Return True when the user wants a full-document lesson, walkthrough, or complete slide coverage."""
    return bool(COMPREHENSIVE_RE.search(question))


def _balance_multi_doc(
    ranked_ids: list[str],
    candidate_pool: list[str],
    meta: dict[str, Retrieved],
    document_ids: list[str],
    target_n: int,
) -> list[str]:
    """Preserve top relevance while guaranteeing multi-doc coverage across every matching file."""
    if len(document_ids) <= 1:
        return ranked_ids[:target_n]
    head_slots = min(settings.rerank_top_n, max(1, target_n - len(document_ids)))
    out: list[str] = list(ranked_ids[:head_slots])
    seen = set(out)
    per_doc: dict[str, int] = {}
    for cid in out:
        item = meta.get(cid)
        if item is not None:
            per_doc[item.document_id] = per_doc.get(item.document_id, 0) + 1
    # First seed at least 1 match per document before filling up to 2 matches per document.
    for cap in (1, 2):
        for did in document_ids:
            if per_doc.get(did, 0) >= cap:
                continue
            for cid in candidate_pool:
                if len(out) >= target_n:
                    break
                item = meta.get(cid)
                if item is None or item.document_id != did or cid in seen:
                    continue
                out.append(cid)
                seen.add(cid)
                per_doc[did] = per_doc.get(did, 0) + 1
                if per_doc[did] >= cap:
                    break
    for cid in ranked_ids:
        if len(out) >= target_n:
            break
        if cid not in seen:
            out.append(cid)
            seen.add(cid)
    return out[:target_n]


def _sample_comprehensive_chunks(
    chunks_by_doc: dict[str, list[Retrieved]],
    token_counts: dict[str, int],
    max_tokens: int,
) -> list[Retrieved]:
    """Return all ordered chunks when under budget, otherwise evenly sample across every file's span."""
    total_tokens = sum(token_counts.values())
    ordered_all: list[Retrieved] = []
    for doc_chunks in chunks_by_doc.values():
        ordered_all.extend(doc_chunks)
    if total_tokens <= max_tokens:
        return ordered_all

    n_docs = max(len(chunks_by_doc), 1)
    per_doc_budget = max(600, max_tokens // n_docs)
    selected: list[Retrieved] = []
    for doc_chunks in chunks_by_doc.values():
        doc_total = sum(token_counts.get(c.id, 1) for c in doc_chunks)
        if doc_total <= per_doc_budget:
            selected.extend(doc_chunks)
            continue
        # Estimate evenly spaced indices so start, middle, and closing slides/sections are all covered.
        avg_tok = max(1, doc_total // max(len(doc_chunks), 1))
        target_k = max(2, min(len(doc_chunks), per_doc_budget // avg_tok))
        indices = sorted({round(i * (len(doc_chunks) - 1) / max(target_k - 1, 1)) for i in range(target_k)})
        used = 0
        for idx in indices:
            chunk = doc_chunks[idx]
            ctok = token_counts.get(chunk.id, 1)
            if selected and used + ctok > per_doc_budget and used > 0:
                continue
            selected.append(chunk)
            used += ctok
    return selected


def similarity_threshold(embedding_provider: str) -> float:
    """Cosine floor for the configured embedding model."""
    if embedding_provider in {"openai", "gemini"}:
        return settings.min_similarity
    return settings.local_min_similarity


def _or_tsquery_str(question: str) -> str:
    """Build a safe Postgres OR tsquery from alphanumeric content tokens."""
    tokens = sorted(_content_tokens(question))
    safe = [re.sub(r"[^a-z0-9]", "", t) for t in tokens if len(t) >= 3]
    return " | ".join(safe[:12])


_IDENTIFIER_RE = re.compile(
    r"\b(?=[A-Z0-9][A-Z0-9/\-]{3,}\b)(?=[A-Z0-9/\-]*\d)(?=[A-Z0-9/\-]*[-/])"
    r"[A-Z][A-Z0-9]*(?:[-/][A-Z0-9]+)+\b"
)
_CLAUSE_REF_RE = re.compile(r"\b(?:clause|section|para(?:graph)?|appendix|schedule|annex)\s+\d+(?:\.\d+)*\b", re.IGNORECASE)


def exact_identifier_terms(question: str) -> list[str]:
    """Part numbers, finding IDs, exception codes and clause references in a question.

    These strings are rare and exact, so a hybrid ranker can lose them behind
    prose chunks that share topic words. Retrieving them explicitly keeps
    ``KV-440X``, ``F-01``, ``EX-2026-03`` and ``clause 6.4`` reachable.
    """
    found = [*_IDENTIFIER_RE.findall(question), *_CLAUSE_REF_RE.findall(question)]
    return list(dict.fromkeys(found))[:4]


def _content_coverage(question: str, texts: list[str]) -> float:
    """Best single-passage stemmed content-token recall for ``question``."""
    q_tokens = {_stem(t) for t in _content_tokens(question)}
    if not q_tokens or not texts:
        return 0.0
    best = 0.0
    for txt in texts:
        hay_tokens = {_stem(t) for t in re.findall(r"[a-z0-9]{3,}", txt.lower())}
        overlap = sum(1 for tok in q_tokens if tok in hay_tokens)
        best = max(best, overlap / len(q_tokens))
    return best


def _has_strong_lexical_match(question: str, strict_ids: list[str], relaxed_texts: list[str]) -> bool:
    if strict_ids:
        return True
    q_tokens = _content_tokens(question)
    if not q_tokens or not relaxed_texts:
        return False
    needed = 1 if len(q_tokens) <= 2 else 2
    for txt in relaxed_texts:
        low = txt.lower()
        hits = sum(
            1 for tok in q_tokens
            if tok in low or _stem(tok) in low
        )
        if hits >= needed:
            return True
    return False


def evaluate_abstention(
    *,
    strict_lexical_hits: int,
    lexical_strong: bool,
    best_similarity: float,
    embedding_provider: str,
    best_rerank_score: float | None = None,
    rerank_backend: str = "none",
    content_coverage: float | None = None,
    query_token_count: int | None = None,
) -> tuple[bool, str]:
    """Combined abstention decision over vector, lexical, and reranker scores (R-05).

    Returns ``(should_abstain, reason)``. Keeps zero-cost abstention intact when
    all signals are weak, rejects low-score CrossEncoder candidates, and prevents
    scattered generic boilerplate matches from forcing unanswerable queries
    through.
    """
    sim_floor = similarity_threshold(embedding_provider)

    if (
        rerank_backend == "cross_encoder"
        and best_rerank_score is not None
        and best_rerank_score < settings.rerank_min_score
        and (strict_lexical_hits == 0 or best_similarity < sim_floor)
    ):
        return True, (
            f"cross-encoder score {best_rerank_score:.2f} below floor "
            f"{settings.rerank_min_score:.2f}"
        )

    if embedding_provider == "fake":
        if strict_lexical_hits == 0 and not lexical_strong:
            return True, "no lexical match under fake embeddings"
        return False, ""

    if (
        best_rerank_score is not None
        and rerank_backend in {"lexical_fallback", "lexical"}
        and strict_lexical_hits == 0
        and best_rerank_score < settings.rerank_lexical_min_score
    ):
        return True, (
            f"lexical rerank score {best_rerank_score:.2f} below floor "
            f"{settings.rerank_lexical_min_score:.2f} with no strict match"
        )

    if strict_lexical_hits > 0:
        return False, ""

    # Entity-anchored unanswerable queries ("subscriptions churned INC-2026-0912",
    # "bug bounty payout ceiling") match topic tokens yet lack core target concepts
    # (very low dense cosine < 0.065 and < 60% query concept coverage).
    if (
        query_token_count is not None
        and query_token_count >= 4
        and content_coverage is not None
        and content_coverage < 0.60
        and best_similarity < 0.065
    ):
        return True, (
            f"weak semantic match ({best_similarity:.3f} < 0.065) with half of query concepts absent"
        )

    if lexical_strong:
        if (
            content_coverage is not None
            and content_coverage < 0.40
            and best_similarity < max(sim_floor + 0.05, 0.16)
            and (best_rerank_score is None or best_rerank_score < max(settings.rerank_lexical_min_score, 0.28))
        ):
            return True, "partial keyword overlap insufficient without strict or semantic match"
        return False, ""

    if best_similarity < sim_floor:
        return True, f"best similarity {best_similarity:.3f} below floor {sim_floor:.2f} with no lexical match"
    return False, ""


def should_abstain(
    lexical_ids: list[str],
    best_similarity: float,
    embedding_provider: str,
    *,
    rerank_score: float | None = None,
    rerank_backend: str = "none",
    strict_lexical_hits: int | None = None,
    lexical_strong: bool | None = None,
    content_coverage: float | None = None,
) -> bool:
    """Abstain when retrieval signals fall below calibrated floors (R-05).

    Backwards-compatible positional API while exposing optional rerank & strictness
    signals for calibrated abstention decisions.
    """
    strong = bool(lexical_ids) if lexical_strong is None else lexical_strong
    strict = len(lexical_ids) if strict_lexical_hits is None else strict_lexical_hits
    abstain, _ = evaluate_abstention(
        strict_lexical_hits=strict,
        lexical_strong=strong,
        best_similarity=best_similarity,
        embedding_provider=embedding_provider,
        best_rerank_score=rerank_score,
        rerank_backend=rerank_backend,
        content_coverage=content_coverage,
    )
    return abstain


def _typed_quantities(text: str) -> dict[str, set[str]]:
    out: dict[str, set[str]] = {}
    for m in _TYPED_QTY_RE.finditer(text):
        if m.group(1) and m.group(2):
            unit = "money"
            val = m.group(2).replace(",", "")
        else:
            raw_u = (m.group(4) or "").lower()
            unit = {
                "%": "pct",
                "percent": "pct",
                "min": "minutes",
                "mins": "minutes",
                "minute": "minutes",
                "hr": "hours",
                "hrs": "hours",
                "hour": "hours",
                "day": "days",
                "month": "months",
                "year": "years",
            }.get(raw_u, raw_u)
            val = (m.group(3) or "").replace(",", "")
        if val:
            out.setdefault(unit, set()).add(val)
    return out


def detect_source_contradictions(chunks: list[Retrieved], question: str) -> list[dict]:
    """Identify sentence pairs across chunks expressing conflicting typed figures or polarity on the same topic."""
    if len(chunks) < 2:
        return []
    q_tokens = {_stem(t) for t in _content_tokens(question)} - _CONTRA_BOILERPLATE
    conflicts: list[dict] = []
    seen_pairs: set[tuple[str, str]] = set()

    # Extract sentence-level units per chunk so unrelated clauses sharing a contract header never collide.
    chunk_sents: list[tuple[Retrieved, str, set[str], dict[str, set[str]], bool, bool]] = []
    for ch in chunks[:12]:
        for sent in re.split(r"(?<=[.!?])\s+|\n+", ch.text):
            sent_s = sent.strip()
            if len(sent_s) < 16:
                continue
            toks = {_stem(t) for t in _content_tokens(sent_s)} - _CONTRA_BOILERPLATE
            qtys = _typed_quantities(sent_s)
            has_neg = bool(_NEGATION_RE.search(sent_s))
            has_pos = bool(_ASSERT_MODAL_RE.search(sent_s))
            if qtys or has_neg or has_pos:
                chunk_sents.append((ch, sent_s, toks, qtys, has_neg, has_pos))

    for i, (ca, _sa, ta, qa, nega, posa) in enumerate(chunk_sents):
        for cb, _sb, tb, qb, negb, posb in chunk_sents[i + 1 :]:
            if ca.id == cb.id:
                continue
            pair = (min(ca.id, cb.id), max(ca.id, cb.id))
            if pair in seen_pairs:
                continue
            shared = ta & tb
            relevant = shared & q_tokens if q_tokens else shared
            if len(shared) < 2 or (q_tokens and len(relevant) < 1):
                continue

            reasons: list[str] = []
            # Conflict 1: identical unit category with disjoint scalar values on the same subject.
            for unit in set(qa) & set(qb):
                va, vb = qa[unit], qb[unit]
                if va and vb and va != vb and not (va <= vb or vb <= va):
                    reasons.append(f"conflicting {unit} ({', '.join(sorted(va)[:2])} vs {', '.join(sorted(vb)[:2])})")

            # Conflict 2: opposing modal polarity ("may terminate" vs "neither party may terminate")
            # requiring strong predicate overlap (>= 3 specific tokens).
            if ((nega and posb and not negb) or (negb and posa and not nega)) and len(shared) >= 3 and len(relevant) >= 2:
                reasons.append("opposing polarity (affirms vs negates)")

            if reasons:
                seen_pairs.add(pair)
                conflicts.append({
                    "chunk_a_id": ca.id,
                    "doc_a": ca.document_name,
                    "page_a": ca.page_start,
                    "chunk_b_id": cb.id,
                    "doc_b": cb.document_name,
                    "page_b": cb.page_start,
                    "reason": "; ".join(reasons),
                    "overlap_terms": sorted(shared)[:6],
                })
    return conflicts


VECTOR_SQL = text(f"""
    SELECT c.id, c.document_id, c.text, c.page_start, c.page_end, c.section_title,
           c.bboxes, c.char_start, c.char_end, d.name,
           1 - (c.embedding <=> CAST(:qvec AS vector)) AS similarity,
           c.embedding
    FROM chunks c
    JOIN documents d ON d.id = c.document_id
    WHERE {CHUNK_VISIBILITY_SQL}
      AND c.document_id IN :document_ids
    ORDER BY c.embedding <=> CAST(:qvec AS vector)
    LIMIT :k
""").bindparams(bindparam("document_ids", expanding=True))

OPENING_SQL = text(f"""
    SELECT c.id, c.document_id, c.text, c.page_start, c.page_end, c.section_title,
           c.bboxes, c.char_start, c.char_end, d.name,
           0.0 AS similarity,
           c.embedding
    FROM chunks c
    JOIN documents d ON d.id = c.document_id
    WHERE {CHUNK_VISIBILITY_SQL}
      AND c.document_id IN :document_ids
    ORDER BY c.document_id, c.ordinal
    LIMIT :k
""").bindparams(bindparam("document_ids", expanding=True))

FULL_ORDERED_SQL = text(f"""
    SELECT c.id, c.document_id, c.text, c.page_start, c.page_end, c.section_title,
           c.bboxes, c.char_start, c.char_end, d.name,
           0.0 AS similarity,
           NULL
    FROM chunks c
    JOIN documents d ON d.id = c.document_id
    WHERE {CHUNK_VISIBILITY_SQL}
      AND c.document_id IN :document_ids
    ORDER BY c.document_id, c.ordinal
""").bindparams(bindparam("document_ids", expanding=True))

EXACT_ITEM_SQL = text(f"""
    SELECT c.id, c.document_id, c.text, c.page_start, c.page_end, c.section_title,
           c.bboxes, c.char_start, c.char_end, d.name,
           0.0 AS similarity,
           c.embedding
    FROM chunks c
    JOIN documents d ON d.id = c.document_id
    WHERE {CHUNK_VISIBILITY_SQL}
      AND c.document_id IN :document_ids
      AND c.text ~ :pattern
    ORDER BY c.document_id, c.ordinal
    LIMIT :k
""").bindparams(bindparam("document_ids", expanding=True))

LEXICAL_SQL = text(f"""
    SELECT c.id, c.document_id, c.text, c.page_start, c.page_end, c.section_title,
           c.bboxes, c.char_start, c.char_end, d.name,
           ts_rank_cd(c.tsv, websearch_to_tsquery('english', :q)) AS similarity,
           NULL
    FROM chunks c
    JOIN documents d ON d.id = c.document_id
    WHERE {CHUNK_VISIBILITY_SQL}
      AND c.document_id IN :document_ids
      AND c.tsv @@ websearch_to_tsquery('english', :q)
    ORDER BY similarity DESC
    LIMIT :k
""").bindparams(bindparam("document_ids", expanding=True))

LEXICAL_OR_SQL = text(f"""
    SELECT c.id, c.document_id, c.text, c.page_start, c.page_end, c.section_title,
           c.bboxes, c.char_start, c.char_end, d.name,
           ts_rank_cd(c.tsv, to_tsquery('english', :or_q)) AS similarity,
           NULL
    FROM chunks c
    JOIN documents d ON d.id = c.document_id
    WHERE {CHUNK_VISIBILITY_SQL}
      AND c.document_id IN :document_ids
      AND c.tsv @@ to_tsquery('english', :or_q)
    ORDER BY similarity DESC
    LIMIT :k
""").bindparams(bindparam("document_ids", expanding=True))

VECTOR_PER_DOC_SQL = text(f"""
    SELECT id, document_id, text, page_start, page_end, section_title,
           bboxes, char_start, char_end, name, similarity, embedding
    FROM (
        SELECT c.id, c.document_id, c.text, c.page_start, c.page_end, c.section_title,
               c.bboxes, c.char_start, c.char_end, d.name,
               1 - (c.embedding <=> CAST(:qvec AS vector)) AS similarity,
               c.embedding,
               ROW_NUMBER() OVER (
                   PARTITION BY c.document_id
                   ORDER BY c.embedding <=> CAST(:qvec AS vector)
               ) AS rn
        FROM chunks c
        JOIN documents d ON d.id = c.document_id
        WHERE {CHUNK_VISIBILITY_SQL}
          AND c.document_id IN :document_ids
    ) ranked
    WHERE rn <= :per_doc_k
    ORDER BY similarity DESC
""").bindparams(bindparam("document_ids", expanding=True))

LEXICAL_PER_DOC_SQL = text(f"""
    SELECT id, document_id, text, page_start, page_end, section_title,
           bboxes, char_start, char_end, name, similarity, NULL
    FROM (
        SELECT c.id, c.document_id, c.text, c.page_start, c.page_end, c.section_title,
               c.bboxes, c.char_start, c.char_end, d.name,
               ts_rank_cd(c.tsv, websearch_to_tsquery('english', :q)) AS similarity,
               ROW_NUMBER() OVER (
                   PARTITION BY c.document_id
                   ORDER BY ts_rank_cd(c.tsv, websearch_to_tsquery('english', :q)) DESC
               ) AS rn
        FROM chunks c
        JOIN documents d ON d.id = c.document_id
        WHERE {CHUNK_VISIBILITY_SQL}
          AND c.document_id IN :document_ids
          AND c.tsv @@ websearch_to_tsquery('english', :q)
    ) ranked
    WHERE rn <= :per_doc_k
    ORDER BY similarity DESC
""").bindparams(bindparam("document_ids", expanding=True))

LEXICAL_OR_PER_DOC_SQL = text(f"""
    SELECT id, document_id, text, page_start, page_end, section_title,
           bboxes, char_start, char_end, name, similarity, NULL
    FROM (
        SELECT c.id, c.document_id, c.text, c.page_start, c.page_end, c.section_title,
               c.bboxes, c.char_start, c.char_end, d.name,
               ts_rank_cd(c.tsv, to_tsquery('english', :or_q)) AS similarity,
               ROW_NUMBER() OVER (
                   PARTITION BY c.document_id
                   ORDER BY ts_rank_cd(c.tsv, to_tsquery('english', :or_q)) DESC
               ) AS rn
        FROM chunks c
        JOIN documents d ON d.id = c.document_id
        WHERE {CHUNK_VISIBILITY_SQL}
          AND c.document_id IN :document_ids
          AND c.tsv @@ to_tsquery('english', :or_q)
    ) ranked
    WHERE rn <= :per_doc_k
    ORDER BY similarity DESC
""").bindparams(bindparam("document_ids", expanding=True))


async def _sample_all_documents(
    db: AsyncSession,
    user_id: str,
    document_ids: list[str],
    budget: int,
    *,
    zero_similarity: bool = False,
) -> list[Retrieved]:
    full_rows = (
        await db.execute(
            FULL_ORDERED_SQL,
            {"uid": user_id, "document_ids": document_ids},
        )
    ).fetchall()
    chunks_by_doc: dict[str, list[Retrieved]] = {}
    fallback_by_doc: dict[str, list[Retrieved]] = {}
    token_counts: dict[str, int] = {}
    for row in full_rows:
        item = _row_meta(row)
        if zero_similarity:
            item.similarity = 0.0
        token_counts[item.id] = max(1, len(item.text) // 4)
        fallback_by_doc.setdefault(item.document_id, []).append(item)
        if _is_heading_only(item.text):
            continue
        chunks_by_doc.setdefault(item.document_id, []).append(item)
    # Keep at least one chunk for short files whose text looks heading-only.
    for did in document_ids:
        if did not in chunks_by_doc and fallback_by_doc.get(did):
            chunks_by_doc[did] = fallback_by_doc[did][:1]
    if not chunks_by_doc:
        return []
    ordered_by_doc = {did: chunks_by_doc[did] for did in document_ids if did in chunks_by_doc}
    for did, doc_chunks in chunks_by_doc.items():
        ordered_by_doc.setdefault(did, doc_chunks)
    return _sample_comprehensive_chunks(ordered_by_doc, token_counts, budget)


_CORPUS_TEXT_CACHE: dict[tuple[str, ...], tuple[float, list[str]]] = {}
_CORPUS_TEXT_TTL = 120.0


async def _corpus_texts(
    db: AsyncSession, user_id: str, document_ids: list[str]
) -> list[str]:
    """All chunk text of the target documents, cached briefly.

    Sufficiency has to distinguish "this relation is nowhere in the documents"
    from "retrieval picked weaker chunks" — only the whole document set can say
    that. The corpus is immutable while a document is ready, so a short cache is
    enough and keeps the extra query off the per-question hot path.
    """
    key = tuple(sorted(document_ids))
    now = time.monotonic()
    cached = _CORPUS_TEXT_CACHE.get(key)
    if cached and now - cached[0] < _CORPUS_TEXT_TTL:
        return cached[1]
    rows = (
        await db.execute(
            text(
                f"""
                SELECT c.text FROM chunks c
                JOIN documents d ON d.id = c.document_id
                WHERE {CHUNK_VISIBILITY_SQL}
                  AND c.document_id IN :document_ids
                """
            ).bindparams(bindparam("document_ids", expanding=True)),
            {"uid": user_id, "document_ids": document_ids},
        )
    ).fetchall()
    texts = [str(row[0]) for row in rows]
    if len(_CORPUS_TEXT_CACHE) > 64:
        _CORPUS_TEXT_CACHE.clear()
    _CORPUS_TEXT_CACHE[key] = (now, texts)
    return texts


def _safe_float(value) -> float:
    try:
        num = float(value or 0.0)
        return num if math.isfinite(num) else 0.0
    except (TypeError, ValueError):
        return 0.0


def _row_meta(row) -> Retrieved:
    return Retrieved(
        id=str(row[0]),
        document_id=str(row[1]),
        document_name=str(row[9]),
        text=row[2],
        page_start=int(row[3]),
        page_end=int(row[4]),
        section_title=row[5],
        bboxes=row[6] or [],
        char_start=int(row[7] or 0),
        char_end=int(row[8] or 0),
        similarity=_safe_float(row[10]),
    )


async def _retrieve_component_candidates(
    db: AsyncSession,
    user_id: str,
    document_ids: list[str],
    component_id: str,
    question: str,
    qvec: list[float],
    provider,
) -> tuple[list[Retrieved], ComponentRetrievalResult, dict[str, list[int]]]:
    """Run hybrid retrieval + reranking + abstention assessment for one component."""
    multi_doc = len(document_ids) > 1
    is_exhaustive = bool(EXHAUSTIVE_RE.search(question))
    k_vec = max(settings.retrieve_k_vector, 60) if is_exhaustive else settings.retrieve_k_vector
    k_lex = max(settings.retrieve_k_lexical, 60) if is_exhaustive else settings.retrieve_k_lexical
    target_top_n = max(settings.rerank_top_n, 12)
    if multi_doc:
        target_top_n = max(target_top_n, min(len(document_ids) * 3, 32))
    if is_exhaustive:
        target_top_n = max(target_top_n, min(max(settings.rerank_top_n * 3, 18), 24))

    params = {
        "qvec": "[" + ",".join(str(x) for x in qvec) + "]",
        "uid": user_id,
        "document_ids": document_ids,
        "q": question,
    }

    if multi_doc:
        per_doc_k = max(4, (k_vec // len(document_ids)) + 2)
        vector_rows = (
            await db.execute(VECTOR_PER_DOC_SQL, {**params, "per_doc_k": per_doc_k})
        ).fetchall()
        strict_lex_rows = (
            await db.execute(LEXICAL_PER_DOC_SQL, {**params, "per_doc_k": per_doc_k})
        ).fetchall()
    else:
        vector_rows = (await db.execute(VECTOR_SQL, {**params, "k": k_vec})).fetchall()
        strict_lex_rows = (await db.execute(LEXICAL_SQL, {**params, "k": k_lex})).fetchall()
    strict_lex_ids = [str(r[0]) for r in strict_lex_rows]

    lexical_rows = list(strict_lex_rows)
    or_q = _or_tsquery_str(question)
    if len(strict_lex_rows) < (max(8, len(document_ids) * 2) if multi_doc else 8) and or_q:
        if multi_doc:
            relaxed_rows = (
                await db.execute(
                    LEXICAL_OR_PER_DOC_SQL,
                    {**params, "or_q": or_q, "per_doc_k": max(4, (k_lex // len(document_ids)) + 2)},
                )
            ).fetchall()
        else:
            relaxed_rows = (
                await db.execute(LEXICAL_OR_SQL, {**params, "or_q": or_q, "k": k_lex})
            ).fetchall()
        seen_lex = set(strict_lex_ids)
        for row in relaxed_rows:
            cid = str(row[0])
            if cid not in seen_lex:
                lexical_rows.append(row)
                seen_lex.add(cid)

    vector_ids = [str(r[0]) for r in vector_rows]
    lexical_ids = [str(r[0]) for r in lexical_rows]
    top_lex_texts = [str(r[2]) for r in lexical_rows[: max(12, len(document_ids) * 3)]]
    strong_lexical = _has_strong_lexical_match(question, strict_lex_ids, top_lex_texts)
    best_similarity = max((_safe_float(r[10]) for r in vector_rows), default=0.0)
    best_lexical_score = max((_safe_float(r[10]) for r in lexical_rows), default=0.0)

    number = NUMBER_RE.search(question)
    exact_rows = []
    if number is not None:
        exact_rows = (await db.execute(EXACT_ITEM_SQL, {
            **params,
            "pattern": rf"^\s*{int(number.group(1))}\s*[.)]\s",
            "k": 20,
        })).fetchall()

    # Exact identifiers (part numbers, finding IDs, clause references) are rare
    # strings that a bag-of-words ranker can bury under topical prose.
    identifier_rows: list = []
    identifier_terms = exact_identifier_terms(question)
    if identifier_terms:
        clauses = " OR ".join(
            f"c.text ILIKE :ident{i}" for i in range(len(identifier_terms))
        )
        identifier_sql = text(f"""
            SELECT c.id, c.document_id, c.text, c.page_start, c.page_end, c.section_title,
                   c.bboxes, c.char_start, c.char_end, d.name,
                   0.0 AS similarity,
                   NULL
            FROM chunks c
            JOIN documents d ON d.id = c.document_id
            WHERE {CHUNK_VISIBILITY_SQL}
              AND c.document_id IN :document_ids
              AND ({clauses})
            ORDER BY c.document_id, c.ordinal
            LIMIT :k
        """).bindparams(bindparam("document_ids", expanding=True))
        ident_params = {
            **params,
            "k": 16,
            **{f"ident{i}": f"%{term}%" for i, term in enumerate(identifier_terms)},
        }
        identifier_rows = (await db.execute(identifier_sql, ident_params)).fetchall()

    rankings = [lexical_ids]
    weights = [1.0]
    if settings.embedding_provider != "fake":
        rankings = [vector_ids, lexical_ids]
        # Local feature-hash vectors are a weak lexical signal and duplicate what
        # Postgres full-text already does better; the ablation measured +5.7 pts
        # Hit@5 from down-weighting them. Hosted embeddings keep equal weight.
        weights = [
            1.0 if settings.embedding_provider in {"openai", "gemini"} else 1.0 / settings.lexical_fusion_weight,
            settings.lexical_fusion_weight,
        ]
    fused_limit = max(20, target_top_n * 3 if multi_doc else target_top_n * 2)
    fused = reciprocal_rank_fusion(rankings, weights=weights)[:fused_limit]
    if identifier_rows:
        exact_hits = [str(row[0]) for row in identifier_rows]
        fused = list(dict.fromkeys(exact_hits + fused))

    meta: dict[str, Retrieved] = {}
    embeddings: dict[str, list[float]] = {}
    warm_pages: dict[str, set[int]] = {}
    lex_score_by_id = {str(r[0]): _safe_float(r[10]) for r in lexical_rows}
    for row in list(vector_rows) + list(lexical_rows) + list(exact_rows) + list(identifier_rows):
        cid = str(row[0])
        if cid not in meta:
            item = _row_meta(row)
            item.lexical = cid in lexical_ids
            item.lexical_score = lex_score_by_id.get(cid, 0.0)
            item.component_ids = [component_id]
            meta[cid] = item
        vector = as_vector(row[11])
        if vector:
            embeddings[cid] = vector

    for cid in fused:
        item = meta.get(cid)
        if item is not None:
            for pno in range(item.page_start, item.page_end + 1):
                warm_pages.setdefault(item.document_id, set()).add(pno)

    exact_ids = _rank_exact_items([str(r[0]) for r in exact_rows], meta, question)[:6]
    candidates = [
        meta[cid] for cid in exact_ids + fused
        if cid in meta and not _is_heading_only(meta[cid].text)
    ]

    candidate_texts = [(cid, meta[cid].text) for cid in fused if cid in meta and not _is_heading_only(meta[cid].text)]
    all_texts = [c.text for c in candidates[:12]]
    cov = _content_coverage(question, all_texts)

    best_rerank_score: float | None = None
    rerank_backend = "none"
    rerank_score_map: dict[str, float] = {}

    if settings.reranker == "local" and candidate_texts:
        scored_pairs, rerank_backend = await rerank_candidates_with_scores(
            question, candidate_texts, target_top_n
        )
        ranked = [cid for cid, _ in scored_pairs]
        rerank_score_map = dict(scored_pairs)
        best_rerank_score = max((s for _, s in scored_pairs), default=None)
    else:
        if candidate_texts:
            diag_scores = lexical_rerank_with_scores(question, candidate_texts, len(candidate_texts))
            rerank_score_map = dict(diag_scores)
            best_rerank_score = max((s for _, s in diag_scores), default=None)
            rerank_backend = "lexical"
        if settings.mmr_enabled:
            missing = [c for c in candidates if c.id not in embeddings]
            if missing:
                for cand, vec in zip(missing, await provider.embed([c.text for c in missing])):
                    embeddings[cand.id] = vec
            rel_scores = blended_relevance_scores(
                fused,
                embeddings,
                qvec,
                rerank_score_map,
                {cid: meta[cid].text for cid in fused if cid in meta},
            )
            ranked = mmr(fused, embeddings, qvec, target_top_n, relevance_scores=rel_scores)
        else:
            # Keep the fused (relevance) order. MMR's diversity penalty dropped
            # the answer chunk far enough to cut Hit@5 from 71.4% to 37.1% on the
            # M12 corpus, because a question's evidence often spans near-duplicate
            # chunks. Diversity remains available via MMR_ENABLED.
            ranked = fused[:target_top_n]

    for cid, sc in rerank_score_map.items():
        if cid in meta:
            meta[cid].rerank_score = sc

    abstained, abstain_reason = evaluate_abstention(
        strict_lexical_hits=len(strict_lex_ids),
        lexical_strong=strong_lexical,
        best_similarity=best_similarity,
        embedding_provider=settings.embedding_provider,
        best_rerank_score=best_rerank_score,
        rerank_backend=rerank_backend,
        content_coverage=cov,
        query_token_count=len(_content_tokens(question)),
    )

    warm_sorted = {did: sorted(pages) for did, pages in warm_pages.items()}
    all_cand_pages = sorted({p for pages in warm_sorted.values() for p in pages})

    if abstained or (not fused and not exact_rows):
        res = ComponentRetrievalResult(
            component_id=component_id,
            question=question,
            abstained=True,
            abstain_reason=abstain_reason or "no matching passages",
            best_vector_score=best_similarity,
            best_rerank_score=best_rerank_score,
            rerank_backend=rerank_backend,
            best_lexical_score=best_lexical_score,
            strict_lexical_hits=len(strict_lex_ids),
            strong_lexical=strong_lexical,
            content_coverage=cov,
            candidate_pages=all_cand_pages,
        )
        return [], res, warm_sorted

    balanced = _balance_multi_doc(ranked, fused, meta, document_ids, target_top_n)
    order = exact_ids + [cid for cid in balanced if cid not in exact_ids]
    order = _prefer_question_matches(order, meta, question)
    by_id = {c.id: c for c in candidates}
    ordered_chunks = [by_id[cid] for cid in order if cid in by_id]

    # Similarity and lexical scores said "this is about the subject". Whether the
    # documents actually contain the relation that was asked for is a different
    # question, answered from the text: named identifiers, absent concepts, and
    # the coverage of the question by the evidence. Without this, an unanswerable
    # question about a real supplier still retrieves five topical chunks and the
    # model is asked a question the corpus never addresses.
    if settings.evidence_sufficiency:
        verdict = assess_sufficiency(
            question,
            [c.text for c in ordered_chunks],
            corpus_texts=await _corpus_texts(db, user_id, document_ids),
            min_coverage=settings.sufficiency_min_coverage,
        )
        if not verdict.sufficient:
            return [], ComponentRetrievalResult(
                component_id=component_id,
                question=question,
                abstained=True,
                abstain_reason=verdict.reason or "insufficient evidence",
                best_vector_score=best_similarity,
                best_rerank_score=best_rerank_score,
                rerank_backend=rerank_backend,
                best_lexical_score=best_lexical_score,
                strict_lexical_hits=len(strict_lex_ids),
                strong_lexical=strong_lexical,
                content_coverage=cov,
                sufficiency=verdict.as_dict(),
                candidate_pages=all_cand_pages,
            ), warm_sorted

    conflicts = detect_source_contradictions(ordered_chunks, question)
    # Keep conflicting partner chunks in front if detected.
    if conflicts:
        conflict_ids = {c["chunk_a_id"] for c in conflicts} | {c["chunk_b_id"] for c in conflicts}
        extra = [meta[cid] for cid in conflict_ids if cid in meta and cid not in {x.id for x in ordered_chunks}]
        ordered_chunks.extend(extra)

    res = ComponentRetrievalResult(
        component_id=component_id,
        question=question,
        abstained=False,
        best_vector_score=best_similarity,
        best_rerank_score=best_rerank_score,
        rerank_backend=rerank_backend,
        best_lexical_score=best_lexical_score,
        strict_lexical_hits=len(strict_lex_ids),
        strong_lexical=strong_lexical,
        content_coverage=cov,
        contradictions=conflicts,
        chunk_ids=[c.id for c in ordered_chunks],
        sufficiency=verdict.as_dict() if settings.evidence_sufficiency else {},
        candidate_pages=all_cand_pages,
    )
    return ordered_chunks, res, warm_sorted


def _resolve_target_doc_ids(
    component: QuestionComponent,
    document_ids: list[str],
    doc_names: dict[str, str] | None,
) -> list[str]:
    if not component.target_documents or not doc_names or len(document_ids) <= 1:
        return document_ids
    # Narrow only when the question itself says the file name; a hint inferred
    # from loose keyword overlap must never hide the document that answers it.
    question_low = " ".join(component.question.lower().split())
    literal = [
        hint for hint in component.target_documents
        if hint.lower() in question_low
        or re.sub(r"[_\-.]+", " ", hint.rsplit(".", 1)[0].lower()).strip() in question_low
    ]
    if not literal:
        return document_ids
    name_to_ids: dict[str, list[str]] = {}
    for did in document_ids:
        name = doc_names.get(did, "")
        if name:
            name_to_ids.setdefault(name.lower(), []).append(did)
    matched: list[str] = []
    for hint in literal:
        matched.extend(name_to_ids.get(hint.lower(), []))
    unique = list(dict.fromkeys(matched))
    return unique if unique else document_ids


def _merge_component_pools(
    per_comp_chunks: list[tuple[str, list[Retrieved]]],
    *,
    max_chunks: int,
    max_tokens: int,
) -> list[Retrieved]:
    """Deduplicated round-robin merge across evidenced components under strict bounds."""
    selected: list[Retrieved] = []
    selected_by_id: dict[str, Retrieved] = {}
    used_tokens = 0

    def try_add(comp_id: str, chunk: Retrieved, *, force_first: bool = False) -> bool:
        nonlocal used_tokens
        if chunk.id in selected_by_id:
            if comp_id not in selected_by_id[chunk.id].component_ids:
                selected_by_id[chunk.id].component_ids.append(comp_id)
            return True
        if len(selected) >= max_chunks:
            return False
        ctok = max(1, count_tokens(chunk.text))
        if selected and used_tokens + ctok > max_tokens and not force_first:
            return False
        if comp_id not in chunk.component_ids:
            chunk.component_ids.append(comp_id)
        selected.append(chunk)
        selected_by_id[chunk.id] = chunk
        used_tokens += ctok
        return True

    # Pass 1: guarantee at least 1 top chunk for every evidenced component before filling remaining budget.
    for comp_id, chunks in per_comp_chunks:
        if chunks:
            try_add(comp_id, chunks[0], force_first=True)

    # Pass 2: round-robin depth across components while respecting shared token & chunk caps.
    max_depth = max((len(chunks) for _, chunks in per_comp_chunks), default=0)
    for depth in range(1, max_depth):
        for comp_id, chunks in per_comp_chunks:
            if depth < len(chunks):
                try_add(comp_id, chunks[depth])
        if len(selected) >= max_chunks or used_tokens >= max_tokens:
            break

    return selected


async def retrieve_bundle(
    db: AsyncSession,
    user_id: str,
    document_ids: list[str],
    question: str,
    *,
    decomposition: QuestionDecomposition | None = None,
    doc_names: dict[str, str] | None = None,
) -> RetrievalBundle:
    """Retrieve ranked evidence plus component-level scores, conflicts, and abstention decisions."""
    if not document_ids:
        return RetrievalBundle(chunks=[], abstained=True, abstain_reason="no documents selected")

    is_multi = decomposition is not None and decomposition.is_multi_part and len(decomposition.components) > 1

    if not is_multi and is_comprehensive_query(question):
        sampled = await _sample_all_documents(
            db, user_id, document_ids, settings.study_context_tokens
        )
        if sampled:
            return RetrievalBundle(
                chunks=sampled,
                abstained=False,
                components=[
                    ComponentRetrievalResult(
                        component_id="c1",
                        question=question,
                        abstained=False,
                        chunk_ids=[c.id for c in sampled],
                    )
                ],
            )
    if not is_multi and len(document_ids) > 1 and OVERVIEW_RE.search(question):
        overview_budget = min(
            settings.study_context_tokens, max(6000, len(document_ids) * 1400)
        )
        sampled = await _sample_all_documents(db, user_id, document_ids, overview_budget)
        if sampled:
            return RetrievalBundle(
                chunks=sampled,
                abstained=False,
                components=[
                    ComponentRetrievalResult(
                        component_id="c1",
                        question=question,
                        abstained=False,
                        chunk_ids=[c.id for c in sampled],
                    )
                ],
            )

    # Widen pgvector HNSW candidate graph & enable iterative scan so filtered multi-doc
    # queries still search every page/document cleanly without graph starvation.
    with suppress(Exception):
        async with db.begin_nested():
            await db.execute(text("SET LOCAL hnsw.ef_search = 200"))
            await db.execute(text("SET LOCAL hnsw.iterative_scan = 'relaxed_order'"))

    provider = get_embedding_provider()

    if not is_multi:
        comp_id = decomposition.components[0].id if (decomposition and decomposition.components) else "c1"
        comp_q = decomposition.components[0].question if (decomposition and decomposition.components) else question
        target_ids = (
            _resolve_target_doc_ids(decomposition.components[0], document_ids, doc_names)
            if (decomposition and decomposition.components)
            else document_ids
        )
        try:
            qvec = (await provider.embed([comp_q]))[0]
            chunks, comp_res, warm_pages = await _retrieve_component_candidates(
                db, user_id, target_ids, comp_id, comp_q, qvec, provider
            )
            if comp_res.abstained and target_ids != document_ids:
                # A narrowed scope found nothing: search every attached document
                # before reporting the answer absent.
                chunks, comp_res, warm_pages = await _retrieve_component_candidates(
                    db, user_id, document_ids, comp_id, comp_q, qvec, provider
                )
        except Exception as exc:
            logger.warning("retrieval.failed error=%s", type(exc).__name__)
            err_msg = f"retrieval failed ({type(exc).__name__})"
            return RetrievalBundle(
                chunks=[],
                abstained=False,
                abstain_reason=err_msg,
                components=[
                    ComponentRetrievalResult(
                        component_id=comp_id,
                        question=comp_q,
                        abstained=False,
                        failed=True,
                        error=err_msg,
                    )
                ],
            )

        if comp_res.abstained and OVERVIEW_RE.search(question):
            overview_budget = min(max(settings.study_context_tokens // 2, 4000), 6000)
            sampled = await _sample_all_documents(
                db, user_id, document_ids, overview_budget, zero_similarity=True
            )
            if sampled:
                comp_res.abstained = False
                comp_res.abstain_reason = ""
                comp_res.chunk_ids = [c.id for c in sampled]
                return RetrievalBundle(
                    chunks=sampled,
                    abstained=False,
                    best_vector_score=comp_res.best_vector_score,
                    best_rerank_score=comp_res.best_rerank_score,
                    rerank_backend=comp_res.rerank_backend,
                    best_lexical_score=comp_res.best_lexical_score,
                    components=[comp_res],
                    warm_pages=warm_pages,
                )

        return RetrievalBundle(
            chunks=chunks,
            abstained=comp_res.abstained,
            abstain_reason=comp_res.abstain_reason,
            best_vector_score=comp_res.best_vector_score,
            best_rerank_score=comp_res.best_rerank_score,
            rerank_backend=comp_res.rerank_backend,
            best_lexical_score=comp_res.best_lexical_score,
            contradictions=comp_res.contradictions,
            components=[comp_res],
            warm_pages=warm_pages,
        )

    assert decomposition is not None
    components = decomposition.components
    try:
        qvecs = await provider.embed([c.question for c in components])
    except Exception as exc:
        logger.warning("retrieval.batch_embed_failed error=%s", type(exc).__name__)
        err_msg = f"retrieval failed ({type(exc).__name__})"
        return RetrievalBundle(
            chunks=[],
            abstained=False,
            abstain_reason=err_msg,
            components=[
                ComponentRetrievalResult(
                    component_id=c.id,
                    question=c.question,
                    abstained=False,
                    failed=True,
                    error=err_msg,
                )
                for c in components
            ],
        )

    per_comp_chunks: list[tuple[str, list[Retrieved]]] = []
    comp_results: list[ComponentRetrievalResult] = []
    warm_union: dict[str, set[int]] = {}
    for comp, qvec in zip(components, qvecs):
        target_ids = _resolve_target_doc_ids(comp, document_ids, doc_names)
        try:
            comp_chunks, comp_res, comp_warm = await _retrieve_component_candidates(
                db, user_id, target_ids, comp.id, comp.question, qvec, provider
            )
            if comp_res.abstained and target_ids != document_ids:
                comp_chunks, comp_res, comp_warm = await _retrieve_component_candidates(
                    db, user_id, document_ids, comp.id, comp.question, qvec, provider
                )
            per_comp_chunks.append((comp.id, comp_chunks))
            comp_results.append(comp_res)
            for did, pnos in comp_warm.items():
                warm_union.setdefault(did, set()).update(pnos)
        except Exception as exc:
            logger.warning("retrieval.component_failed id=%s error=%s", comp.id, type(exc).__name__)
            err_msg = f"retrieval failed ({type(exc).__name__})"
            comp_results.append(
                ComponentRetrievalResult(
                    component_id=comp.id,
                    question=comp.question,
                    abstained=False,
                    failed=True,
                    error=err_msg,
                )
            )

    max_chunks = max(settings.rerank_top_n, min(len(components) * 4, settings.multi_part_max_chunks))
    if len(document_ids) > 1:
        max_chunks = max(max_chunks, min(len(document_ids) * 3, settings.multi_part_max_chunks))
    merged = _merge_component_pools(
        per_comp_chunks,
        max_chunks=max_chunks,
        max_tokens=settings.multi_part_context_tokens,
    )
    pool_conflicts = detect_source_contradictions(merged, question)
    all_abstained = bool(comp_results) and all(c.abstained and not c.failed for c in comp_results)
    any_succeeded = any(not c.abstained and not c.failed for c in comp_results)
    all_failed = bool(comp_results) and all(c.failed for c in comp_results)

    best_vec = max((c.best_vector_score for c in comp_results), default=0.0)
    rerank_vals = [c.best_rerank_score for c in comp_results if c.best_rerank_score is not None]
    best_rr = max(rerank_vals) if rerank_vals else None
    rr_backend = next((c.rerank_backend for c in comp_results if c.rerank_backend != "none"), "none")
    best_lex = max((c.best_lexical_score for c in comp_results), default=0.0)

    return RetrievalBundle(
        chunks=merged if any_succeeded else [],
        abstained=all_abstained,
        abstain_reason=("no component found relevant evidence" if all_abstained else (
            "all components failed retrieval" if all_failed else ""
        )),
        best_vector_score=best_vec,
        best_rerank_score=best_rr,
        rerank_backend=rr_backend,
        best_lexical_score=best_lex,
        contradictions=pool_conflicts,
        components=comp_results,
        warm_pages={did: sorted(pnos) for did, pnos in warm_union.items()},
    )


async def retrieve(
    db: AsyncSession, user_id: str, document_ids: list[str], question: str
) -> list[Retrieved]:
    """Backwards-compatible single-query retrieval entrypoint returning ranked chunks."""
    bundle = await retrieve_bundle(db, user_id, document_ids, question)
    return bundle.chunks


def _rank_exact_items(
    ids: list[str], meta: dict[str, Retrieved], question: str
) -> list[str]:
    """Order exact "N." items: right scope first, then answer vs question section."""
    scope = next(
        (scope for scope in ("short", "long") if re.search(rf"\b{scope}\b", question, re.IGNORECASE)),
        None,
    )
    wants_answer = bool(re.search(r"\banswers?\b", question, re.IGNORECASE))

    question_tokens = _content_tokens(question)

    def key(chunk_id: str) -> tuple:
        chunk = meta[chunk_id]
        section = (chunk.section_title or "").lower()
        overlap = len(question_tokens & _content_tokens(chunk.text))
        return (
            0 if scope and scope in section else 1,
            0 if is_answers_section(chunk.section_title) == wants_answer else 1,
            -overlap,
            chunk.page_start,
            chunk.id,
        )

    return sorted(ids, key=key)


def _prefer_question_matches(
    order: list[str], meta: dict[str, Retrieved], question: str
) -> list[str]:
    """Put the chunk with the asked question number (and scope) first."""
    scope = next(
        (scope for scope in ("short", "long") if re.search(rf"\b{scope}\b", question, re.IGNORECASE)),
        None,
    )
    number = NUMBER_RE.search(question)
    question_tokens = _content_tokens(question)

    def score(chunk_id: str) -> int:
        chunk = meta.get(chunk_id)
        if chunk is None:
            return 0
        value = 0
        section = (chunk.section_title or "").lower()
        if scope and scope in section:
            value += 2
        if re.search(r"\banswers?\b", question, re.IGNORECASE) and is_answers_section(chunk.section_title):
            value += 2
        elif re.search(r"\bquestions?\b", question, re.IGNORECASE) and not is_answers_section(chunk.section_title):
            value += 1
        if number and re.search(rf"(?:^|\n)\s*{number.group(1)}\s*[.)]\s", chunk.text):
            value += 1
            value += min(len(question_tokens & _content_tokens(chunk.text)), 3)
        return value

    if scope is None and number is None:
        return order
    return sorted(order, key=lambda cid: -score(cid))
