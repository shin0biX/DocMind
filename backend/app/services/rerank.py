from __future__ import annotations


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
