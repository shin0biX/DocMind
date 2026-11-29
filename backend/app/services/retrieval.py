from __future__ import annotations

import re
from dataclasses import dataclass, field

from app.config import settings
from app.providers.embeddings import get_embedding_provider
from app.services.rerank import mmr, reciprocal_rank_fusion
from sqlalchemy import bindparam, text
from sqlalchemy.ext.asyncio import AsyncSession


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


LOCAL_MIN_SIMILARITY = 0.04

OVERVIEW_RE = re.compile(
    r"\b(what is (this|the) (document|file|pdf) about|what does (this|the) (document|file|pdf)"
    r" (cover|contain|describe)|summar(y|ise|ize)|overview|main (topic|point|idea)|table of contents)\b",
    re.IGNORECASE,
)


def should_abstain(lexical_ids: list[str], best_similarity: float, embedding_provider: str) -> bool:
    """Abstain when nothing matched lexically and the dense signal is unusable or weak."""
    if lexical_ids:
        return False
    if embedding_provider == "fake":
        # Hash embeddings carry no semantic signal, so a weak lexical match means no evidence.
        return True
    threshold = settings.min_similarity if embedding_provider == "openai" else LOCAL_MIN_SIMILARITY
    return best_similarity < threshold


VECTOR_SQL = text("""
    SELECT c.id, c.document_id, c.text, c.page_start, c.page_end, c.section_title,
           c.bboxes, c.char_start, c.char_end, d.name,
           1 - (c.embedding <=> CAST(:qvec AS vector)) AS similarity,
           c.embedding
    FROM chunks c
    JOIN documents d ON d.id = c.document_id
    WHERE (c.user_id = :uid OR d.is_demo)
      AND c.document_id IN :document_ids
    ORDER BY c.embedding <=> CAST(:qvec AS vector)
    LIMIT :k
""").bindparams(bindparam("document_ids", expanding=True))

OPENING_SQL = text("""
    SELECT c.id, c.document_id, c.text, c.page_start, c.page_end, c.section_title,
           c.bboxes, c.char_start, c.char_end, d.name,
           0.0 AS similarity,
           c.embedding
    FROM chunks c
    JOIN documents d ON d.id = c.document_id
    WHERE (c.user_id = :uid OR d.is_demo)
      AND c.document_id IN :document_ids
    ORDER BY c.document_id, c.ordinal
    LIMIT :k
""").bindparams(bindparam("document_ids", expanding=True))

LEXICAL_SQL = text("""
    SELECT c.id, c.document_id, c.text, c.page_start, c.page_end, c.section_title,
           c.bboxes, c.char_start, c.char_end, d.name,
           ts_rank_cd(c.tsv, websearch_to_tsquery('english', :q)) AS similarity,
           NULL
    FROM chunks c
    JOIN documents d ON d.id = c.document_id
    WHERE (c.user_id = :uid OR d.is_demo)
      AND c.document_id IN :document_ids
      AND c.tsv @@ websearch_to_tsquery('english', :q)
    ORDER BY similarity DESC
    LIMIT :k
""").bindparams(bindparam("document_ids", expanding=True))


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
        similarity=float(row[10] or 0.0),
    )


async def retrieve(
    db: AsyncSession, user_id: str, document_ids: list[str], question: str
) -> list[Retrieved]:
    if not document_ids:
        return []
    provider = get_embedding_provider()
    qvec = (await provider.embed([question]))[0]
    params = {
        "qvec": "[" + ",".join(str(x) for x in qvec) + "]",
        "uid": user_id,
        "document_ids": document_ids,
        "q": question,
    }

    vector_rows = (await db.execute(
        VECTOR_SQL, {**params, "k": settings.retrieve_k_vector}
    )).fetchall()
    lexical_rows = (await db.execute(
        LEXICAL_SQL, {**params, "k": settings.retrieve_k_lexical}
    )).fetchall()

    vector_ids = [str(r[0]) for r in vector_rows]
    lexical_ids = [str(r[0]) for r in lexical_rows]
    best_similarity = max((float(r[10] or 0.0) for r in vector_rows), default=0.0)

    if should_abstain(lexical_ids, best_similarity, settings.embedding_provider):
        if not OVERVIEW_RE.search(question):
            return []
        # "What is this document about?" has no content terms to match. Answer it
        # from the opening chunks so the model can describe the document.
        opening_rows = (await db.execute(
            OPENING_SQL, {**params, "k": settings.rerank_top_n * 3}
        )).fetchall()
        per_document: dict[str, int] = {}
        opening: list[Retrieved] = []
        for row in opening_rows:
            document_id = str(row[1])
            per_document[document_id] = per_document.get(document_id, 0) + 1
            if per_document[document_id] <= 2:
                item = _row_meta(row)
                item.similarity = 0.0
                opening.append(item)
        return opening[: settings.rerank_top_n]

    rankings = [lexical_ids]
    if settings.embedding_provider != "fake":
        rankings = [vector_ids, lexical_ids]
    fused = reciprocal_rank_fusion(rankings)[:20]
    if not fused:
        return []

    meta: dict[str, Retrieved] = {}
    embeddings: dict[str, list[float]] = {}
    for row in list(vector_rows) + list(lexical_rows):
        cid = str(row[0])
        if cid not in meta:
            item = _row_meta(row)
            item.lexical = cid in lexical_ids
            meta[cid] = item
        vector = as_vector(row[11])
        if vector:
            embeddings[cid] = vector

    candidates = [meta[cid] for cid in fused if cid in meta]
    missing = [c for c in candidates if c.id not in embeddings]
    if missing:
        texts = [c.text for c in missing]
        for cand, vec in zip(missing, await provider.embed(texts)):
            embeddings[cand.id] = vec

    if settings.reranker == "none":
        order = mmr(fused, embeddings, qvec, settings.rerank_top_n)
    else:
        order = fused[: settings.rerank_top_n]

    by_id = {c.id: c for c in candidates}
    return [by_id[cid] for cid in order if cid in by_id]
