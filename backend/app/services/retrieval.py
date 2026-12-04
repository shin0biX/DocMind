from __future__ import annotations

import re
from dataclasses import dataclass, field

from app.config import settings
from app.providers.embeddings import get_embedding_provider
from app.services.rerank import mmr, reciprocal_rank_fusion, rerank_candidates
from app.services.text_structure import is_answers_section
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


NUMBER_RE = re.compile(r"\b(?:question|q)\s*(?:no\.?)?\s*#?(\d{1,3})\b", re.IGNORECASE)

STOPWORDS = {
    "the", "and", "for", "with", "what", "which", "how", "why", "when", "where",
    "does", "this", "that", "from", "are", "was", "were", "has", "have", "not",
    "you", "your", "its", "into", "give", "explain", "describe", "answer", "question",
}


def _content_tokens(text: str) -> set[str]:
    return {
        token for token in re.findall(r"[a-z0-9]{3,}", text.lower())
        if token not in STOPWORDS
    }


def _is_heading_only(text: str) -> bool:
    lines = [line for line in text.splitlines() if line.strip()]
    return bool(lines) and all(line.strip().startswith("#") for line in lines)


OVERVIEW_RE = re.compile(
    r"\b(what is (this|the) (document|file|pdf|ppt|pptx|presentation|deck|slides) about|"
    r"what does (this|the) (document|file|pdf|ppt|pptx|presentation|deck|slides)"
    r" (cover|contain|describe)|summar(y|ise|ize)|overview|main (topic|point|idea)|table of contents)\b",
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


def is_comprehensive_query(question: str) -> bool:
    """Return True when the user wants a full-document lesson, walkthrough, or complete slide coverage."""
    return bool(COMPREHENSIVE_RE.search(question))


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
    """Cosine floor for the configured embedding model.

    Feature-hash and neural embeddings do not share a scale, so the floor is
    per provider instead of a single number plus a provider name check.
    """
    if embedding_provider in {"openai", "gemini"}:
        return settings.min_similarity
    return settings.local_min_similarity


def should_abstain(lexical_ids: list[str], best_similarity: float, embedding_provider: str) -> bool:
    """Abstain when nothing matched lexically and the dense signal is unusable or weak."""
    if lexical_ids:
        return False
    if embedding_provider == "fake":
        # Hash embeddings carry no semantic signal, so a weak lexical match means no evidence.
        return True
    return best_similarity < similarity_threshold(embedding_provider)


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

FULL_ORDERED_SQL = text("""
    SELECT c.id, c.document_id, c.text, c.page_start, c.page_end, c.section_title,
           c.bboxes, c.char_start, c.char_end, d.name,
           0.0 AS similarity,
           NULL
    FROM chunks c
    JOIN documents d ON d.id = c.document_id
    WHERE (c.user_id = :uid OR d.is_demo)
      AND c.document_id IN :document_ids
    ORDER BY c.document_id, c.ordinal
""").bindparams(bindparam("document_ids", expanding=True))

EXACT_ITEM_SQL = text("""
    SELECT c.id, c.document_id, c.text, c.page_start, c.page_end, c.section_title,
           c.bboxes, c.char_start, c.char_end, d.name,
           0.0 AS similarity,
           c.embedding
    FROM chunks c
    JOIN documents d ON d.id = c.document_id
    WHERE (c.user_id = :uid OR d.is_demo)
      AND c.document_id IN :document_ids
      AND c.text ~ :pattern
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
    if is_comprehensive_query(question):
        full_rows = (
            await db.execute(
                FULL_ORDERED_SQL,
                {"uid": user_id, "document_ids": document_ids},
            )
        ).fetchall()
        chunks_by_doc: dict[str, list[Retrieved]] = {}
        token_counts: dict[str, int] = {}
        for row in full_rows:
            item = _row_meta(row)
            if _is_heading_only(item.text):
                continue
            chunks_by_doc.setdefault(item.document_id, []).append(item)
            token_counts[item.id] = max(1, len(item.text) // 4)
        if chunks_by_doc:
            return _sample_comprehensive_chunks(
                chunks_by_doc, token_counts, settings.study_context_tokens
            )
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

    number = NUMBER_RE.search(question)
    exact_rows = []
    if number is not None:
        exact_rows = (await db.execute(EXACT_ITEM_SQL, {
            **params,
            "pattern": rf"^\s*{int(number.group(1))}\s*[.)]\s",
            "k": 20,
        })).fetchall()

    rankings = [lexical_ids]
    if settings.embedding_provider != "fake":
        rankings = [vector_ids, lexical_ids]
    fused = reciprocal_rank_fusion(rankings)[:20]
    if not fused and not exact_rows:
        return []

    meta: dict[str, Retrieved] = {}
    embeddings: dict[str, list[float]] = {}
    for row in list(vector_rows) + list(lexical_rows) + list(exact_rows):
        cid = str(row[0])
        if cid not in meta:
            item = _row_meta(row)
            item.lexical = cid in lexical_ids
            meta[cid] = item
        vector = as_vector(row[11])
        if vector:
            embeddings[cid] = vector

    exact_ids = _rank_exact_items([str(r[0]) for r in exact_rows], meta, question)[:6]
    candidates = [
        meta[cid] for cid in exact_ids + fused
        if cid in meta and not _is_heading_only(meta[cid].text)
    ]
    missing = [c for c in candidates if c.id not in embeddings]
    if missing:
        texts = [c.text for c in missing]
        for cand, vec in zip(missing, await provider.embed(texts)):
            embeddings[cand.id] = vec

    if settings.reranker == "local":
        ranked = await rerank_candidates(
            question,
            [(cid, meta[cid].text) for cid in fused if cid in meta],
            settings.rerank_top_n,
        )
    else:
        ranked = mmr(fused, embeddings, qvec, settings.rerank_top_n)

    order = exact_ids + [cid for cid in ranked if cid not in exact_ids]
    order = _prefer_question_matches(order, meta, question)

    by_id = {c.id: c for c in candidates}
    return [by_id[cid] for cid in order if cid in by_id]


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
        # "8." is a common list number, so a numbered item in an unrelated
        # section can match. Prefer the item that also shares content words
        # with the question instead of trusting the number alone.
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
    """Put the chunk with the asked question number (and scope) first.

    "Short question 8" should retrieve the item "8." from the short-answers
    section, not some other chunk that merely mentions the number.
    """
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
