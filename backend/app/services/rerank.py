from __future__ import annotations

import asyncio
import itertools
import re
from functools import lru_cache

from app.config import settings

_WORD_RE = re.compile(r"[a-z0-9]{2,}")
_STOPWORDS = frozenset({
    "the", "and", "for", "with", "what", "which", "how", "why", "when", "where",
    "who", "whom", "whose", "does", "did", "can", "could", "would", "should", "may",
    "might", "must", "will", "shall", "this", "that", "these", "those", "from",
    "are", "was", "were", "has", "have", "had", "not", "you", "your", "its",
    "into", "give", "explain", "describe", "answer", "question", "many", "much",
    "use", "using", "used", "tell", "show", "find", "list", "about", "there", "is",
    "in", "on", "at", "to", "of", "by", "an", "as", "or", "be", "if",
    "per", "result",
    "say", "says", "said", "mention", "mentions", "mentioned", "state", "states",
    "stated", "specify", "specifies", "specified", "document", "documents", "file",
    "files", "according", "between", "any",
})


def reciprocal_rank_fusion(
    rankings: list[list[str]], k: int = 60, weights: list[float] | None = None
) -> list[str]:
    """Fuse ranked ID lists with (optionally weighted) RRF.

    Weights matter when one retriever is much weaker: on the M12 corpus, local
    feature-hash vectors added noise to lexically strong questions, and weighting
    the lexical ranking 2x lifted Hit@5 from 71.4% to 77.1% (ablate_retrieval.py).
    """
    scores: dict[str, float] = {}
    active = list(zip(rankings, weights or [1.0] * len(rankings)))
    for ranking, weight in active:
        for rank, doc_id in enumerate(ranking, start=1):
            scores[doc_id] = scores.get(doc_id, 0.0) + weight / (k + rank)
    return sorted(scores, key=lambda d: -scores[d])


def mmr(
    candidates: list[str],
    embeddings: dict[str, list[float]],
    query: list[float],
    top_n: int,
    lambda_: float = 0.7,
    relevance_scores: dict[str, float] | None = None,
) -> list[str]:
    """Maximal Marginal Relevance diversity reranking."""
    if not candidates:
        return []
    selected: list[str] = []
    remaining = list(candidates)

    def sim(a: list[float], b: list[float]) -> float:
        dot = sum(x * y for x, y in zip(a, b))
        na = sum(x * x for x in a) ** 0.5
        nb = sum(y * y for y in b) ** 0.5
        return dot / (na * nb) if na and nb else 0.0

    while remaining and len(selected) < top_n:
        scored = []
        for cand in remaining:
            relevance = (
                relevance_scores[cand]
                if relevance_scores is not None and cand in relevance_scores
                else sim(query, embeddings.get(cand, []))
            )
            redundancy = max((sim(embeddings.get(cand, []), embeddings.get(s, [])) for s in selected), default=0.0)
            scored.append((lambda_ * relevance - (1 - lambda_) * redundancy, cand))
        best = max(scored, key=lambda x: x[0])[1]
        selected.append(best)
        remaining.remove(best)
    return selected


def blended_relevance_scores(
    candidates: list[str],
    embeddings: dict[str, list[float]],
    query: list[float],
    rerank_scores: dict[str, float],
    texts: dict[str, str],
) -> dict[str, float]:
    """Blend dense similarity with lexical overlap so MMR does not drop top lexical matches."""
    def _cos(a: list[float], b: list[float]) -> float:
        dot = sum(x * y for x, y in zip(a, b))
        na = sum(x * x for x in a) ** 0.5
        nb = sum(y * y for y in b) ** 0.5
        return dot / (na * nb) if na and nb else 0.0

    scores: dict[str, float] = {}
    for cid in candidates:
        vec_sim = max(0.0, _cos(query, embeddings.get(cid, [])))
        lex_sc = min(max(0.0, rerank_scores.get(cid, 0.0)), 1.0)
        rel = 0.55 * vec_sim + 0.45 * lex_sc
        txt = texts.get(cid, "").strip()
        if txt and len(txt.split()) <= 10 and not re.search(r"[.!?;:]", txt) and lex_sc < 0.35:
            rel -= 0.20
        scores[cid] = rel
    return scores


def _strip_filenames(text: str) -> str:
    return re.sub(r"\b[a-z0-9_.-]+\.(?:pdf|docx?|txt)\b", " ", text, flags=re.IGNORECASE)


def _terms(text: str) -> list[str]:
    return _WORD_RE.findall(_strip_filenames(text).lower())


def _stem(word: str) -> str:
    for suf in ("ations", "ation", "ments", "ment", "ings", "ing", "ies", "es", "ed", "ly", "s"):
        if len(word) > len(suf) + 3 and word.endswith(suf):
            return (word[:-3] + "y") if suf == "ies" else word[: -len(suf)]
    return word


def _content_terms(text: str) -> list[str]:
    return [_stem(w) for w in _WORD_RE.findall(_strip_filenames(text).lower()) if w not in _STOPWORDS]


def lexical_rerank_with_scores(
    question: str, candidates: list[tuple[str, str]], top_n: int
) -> list[tuple[str, float]]:
    """Zero-dependency local relevance reranker returning (chunk_id, score) pairs.

    Filters function words and stems tokens so plural/tense variants ("widgets" vs
    "widget") score accurately while stopword overlap ("what is the") cannot inflate
    unanswerable queries.
    """
    if not candidates:
        return []
    q_terms = _content_terms(question) or _terms(question)
    q_set = set(q_terms)
    q_bigrams = set(itertools.pairwise(q_terms))
    q_norm = " ".join(q_terms)

    scored: list[tuple[float, int, str]] = []
    for idx, (cid, text) in enumerate(candidates):
        c_terms = _content_terms(text) or _terms(text)
        c_set = set(c_terms)
        c_bigrams = set(itertools.pairwise(c_terms))
        uni = len(q_set & c_set) / max(len(q_set), 1)
        bi = len(q_bigrams & c_bigrams) / max(len(q_bigrams), 1) if q_bigrams else 0.0
        phrase = 0.25 if q_norm and len(q_set) >= 2 and q_norm in " ".join(c_terms) else 0.0
        score = uni * 0.65 + bi * 0.35 + phrase
        scored.append((round(score, 4), -idx, cid))

    scored.sort(reverse=True)
    return [(cid, score) for score, _, cid in scored[:top_n]]


def lexical_rerank(question: str, candidates: list[tuple[str, str]], top_n: int) -> list[str]:
    """Zero-dependency local relevance reranker combining token overlap, bigrams, and phrase hits."""
    return [cid for cid, _ in lexical_rerank_with_scores(question, candidates, top_n)]


@lru_cache(maxsize=1)
def _load_cross_encoder(model_name: str):
    from sentence_transformers import CrossEncoder

    return CrossEncoder(model_name)


def _get_reranker_revision(model_name: str | None = None) -> str | None:
    """Return local HuggingFace snapshot SHA if cached offline, without network calls."""
    from pathlib import Path

    name = (model_name or settings.rerank_model).strip()
    if not name:
        return None
    cache_dir = Path.home() / ".cache" / "huggingface" / "hub" / f"models--{name.replace('/', '--')}"
    ref = cache_dir / "refs" / "main"
    if ref.exists():
        return ref.read_text().strip()[:40] or None
    return None


class LocalReranker:
    """Local CrossEncoder reranker with lightweight lexical fallback when optional deps are absent."""

    def __init__(self, model_name: str | None = None) -> None:
        self._model_name = model_name or settings.rerank_model

    def score_with_scores_sync(
        self, question: str, candidates: list[tuple[str, str]], top_n: int
    ) -> tuple[list[tuple[str, float]], str]:
        if not candidates:
            return [], "none"
        try:
            model = _load_cross_encoder(self._model_name)
        except Exception:
            return lexical_rerank_with_scores(question, candidates, top_n), "lexical_fallback"
        pairs = [(question, text) for _, text in candidates]
        scores = model.predict(pairs)
        ranked = sorted(
            zip(scores, range(len(candidates), 0, -1), candidates),
            key=lambda item: (float(item[0]), item[1]),
            reverse=True,
        )
        return [(cid, float(score)) for score, _, (cid, _) in ranked[:top_n]], "cross_encoder"

    def score_sync(self, question: str, candidates: list[tuple[str, str]], top_n: int) -> list[str]:
        scored, _ = self.score_with_scores_sync(question, candidates, top_n)
        return [cid for cid, _ in scored]

    async def rerank_with_scores(
        self, question: str, candidates: list[tuple[str, str]], top_n: int
    ) -> tuple[list[tuple[str, float]], str]:
        return await asyncio.to_thread(self.score_with_scores_sync, question, candidates, top_n)

    async def rerank(self, question: str, candidates: list[tuple[str, str]], top_n: int) -> list[str]:
        return await asyncio.to_thread(self.score_sync, question, candidates, top_n)


def get_reranker() -> LocalReranker:
    return LocalReranker()


async def rerank_candidates(
    question: str, candidates: list[tuple[str, str]], top_n: int
) -> list[str]:
    return await get_reranker().rerank(question, candidates, top_n)


async def rerank_candidates_with_scores(
    question: str, candidates: list[tuple[str, str]], top_n: int
) -> tuple[list[tuple[str, float]], str]:
    return await get_reranker().rerank_with_scores(question, candidates, top_n)
