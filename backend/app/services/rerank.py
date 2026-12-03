from __future__ import annotations

import asyncio
import itertools
import re
from functools import lru_cache

from app.config import settings

_WORD_RE = re.compile(r"[a-z0-9]{2,}")


def reciprocal_rank_fusion(rankings: list[list[str]], k: int = 60) -> list[str]:
    """Fuse ranked ID lists with RRF. Returns IDs sorted by fused score."""
    scores: dict[str, float] = {}
    for ranking in rankings:
        for rank, doc_id in enumerate(ranking, start=1):
            scores[doc_id] = scores.get(doc_id, 0.0) + 1.0 / (k + rank)
    return sorted(scores, key=lambda d: -scores[d])


def mmr(candidates: list[str], embeddings: dict[str, list[float]], query: list[float],
        top_n: int, lambda_: float = 0.7) -> list[str]:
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
            relevance = sim(query, embeddings.get(cand, []))
            redundancy = max((sim(embeddings.get(cand, []), embeddings.get(s, [])) for s in selected), default=0.0)
            scored.append((lambda_ * relevance - (1 - lambda_) * redundancy, cand))
        best = max(scored, key=lambda x: x[0])[1]
        selected.append(best)
        remaining.remove(best)
    return selected


def _terms(text: str) -> list[str]:
    return _WORD_RE.findall(text.lower())


def lexical_rerank(question: str, candidates: list[tuple[str, str]], top_n: int) -> list[str]:
    """Zero-dependency local relevance reranker combining token overlap, bigrams, and phrase hits."""
    if not candidates:
        return []
    q_terms = _terms(question)
    q_set = set(q_terms)
    q_bigrams = set(itertools.pairwise(q_terms))
    q_norm = " ".join(q_terms)

    scored: list[tuple[float, int, str]] = []
    for idx, (cid, text) in enumerate(candidates):
        c_terms = _terms(text)
        c_set = set(c_terms)
        c_bigrams = set(itertools.pairwise(c_terms))
        uni = len(q_set & c_set) / max(len(q_set), 1)
        bi = len(q_bigrams & c_bigrams) / max(len(q_bigrams), 1) if q_bigrams else 0.0
        phrase = 0.25 if q_norm and q_norm in " ".join(c_terms) else 0.0
        score = uni * 0.65 + bi * 0.35 + phrase
        scored.append((score, -idx, cid))

    scored.sort(reverse=True)
    return [cid for _, _, cid in scored[:top_n]]


@lru_cache(maxsize=1)
def _load_cross_encoder(model_name: str):
    from sentence_transformers import CrossEncoder

    return CrossEncoder(model_name)


class LocalReranker:
    """Local CrossEncoder reranker with lightweight lexical fallback when optional deps are absent."""

    def __init__(self, model_name: str | None = None) -> None:
        self._model_name = model_name or settings.rerank_model

    def score_sync(self, question: str, candidates: list[tuple[str, str]], top_n: int) -> list[str]:
        if not candidates:
            return []
        try:
            model = _load_cross_encoder(self._model_name)
        except Exception:
            return lexical_rerank(question, candidates, top_n)
        pairs = [(question, text) for _, text in candidates]
        scores = model.predict(pairs)
        ranked = sorted(
            zip(scores, range(len(candidates), 0, -1), candidates),
            key=lambda item: (float(item[0]), item[1]),
            reverse=True,
        )
        return [cid for _, _, (cid, _) in ranked[:top_n]]

    async def rerank(self, question: str, candidates: list[tuple[str, str]], top_n: int) -> list[str]:
        return await asyncio.to_thread(self.score_sync, question, candidates, top_n)


def get_reranker() -> LocalReranker:
    return LocalReranker()


async def rerank_candidates(
    question: str, candidates: list[tuple[str, str]], top_n: int
) -> list[str]:
    return await get_reranker().rerank(question, candidates, top_n)
