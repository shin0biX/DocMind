from __future__ import annotations

from dataclasses import dataclass

from app.config import settings
from app.providers.embeddings import get_embedding_provider
from app.services.rerank import mmr, reciprocal_rank_fusion
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession


@dataclass
class Retrieved:
    id: str
    document_id: str
    text: str
    page_start: int
    similarity: float


async def retrieve(db: AsyncSession, user_id: str, document_ids: list[str], question: str) -> list[Retrieved]:
    provider = get_embedding_provider()
    qvec = (await provider.embed([question]))[0]
    vec_str = "[" + ",".join(str(x) for x in qvec) + "]"
    ids = "," + ",".join(f"'{d}'" for d in document_ids) + ""

    vector_rows = (await db.execute(text(f"""
        SELECT id, document_id, text, page_start, 1 - (embedding <=> :qvec::vector) AS similarity
        FROM chunks
        WHERE (user_id = :uid) AND document_id = ANY(ARRAY[{ids}]::uuid[])
        ORDER BY embedding <=> :qvec::vector
        LIMIT :k
    """), {"qvec": vec_str, "uid": user_id, "k": settings.retrieve_k_vector})).fetchall()

    lexical_rows = (await db.execute(text(f"""
        SELECT id, document_id, text, page_start, ts_rank_cd(tsv, websearch_to_tsquery('english', :q)) AS similarity
        FROM chunks
        WHERE (user_id = :uid) AND document_id = ANY(ARRAY[{ids}]::uuid[]) AND tsv @@ websearch_to_tsquery('english', :q)
        ORDER BY similarity DESC
        LIMIT :k
    """), {"uid": user_id, "q": question, "k": settings.retrieve_k_lexical})).fetchall()

    vector_ids = [str(r[0]) for r in vector_rows]
    lexical_ids = [str(r[0]) for r in lexical_rows]
    fused = reciprocal_rank_fusion([vector_ids, lexical_ids])[:20]

    by_id = {str(r[0]): r for r in list(vector_rows) + list(lexical_rows)}
    candidates = []
    embeddings = {}
    for cid in fused:
        r = by_id.get(cid)
        if not r:
            continue
        candidates.append(Retrieved(id=cid, document_id=str(r[1]), text=r[2],
                                    page_start=int(r[3]), similarity=float(r[4] or 0)))
        embeddings[cid] = (await provider.embed([r[2]]))[0]

    if settings.reranker == "none":
        order = mmr(fused[:settings.rerank_top_n], embeddings, qvec, settings.rerank_top_n)
    else:
        order = [c.id for c in candidates[:settings.rerank_top_n]]
    ranked = {c.id: c for c in candidates}
    return [ranked[i] for i in order if i in ranked]
