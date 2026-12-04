from __future__ import annotations

import re
from contextlib import suppress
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
    "does", "did", "can", "could", "would", "should", "this", "that", "from",
    "are", "was", "were", "has", "have", "had", "not", "you", "your", "its",
    "into", "give", "explain", "describe", "answer", "question", "many", "much",
    "use", "using", "used", "tell", "show", "find", "list", "about", "there",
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
    """Cosine floor for the configured embedding model.

    Feature-hash and neural embeddings do not share a scale, so the floor is
    per provider instead of a single number plus a provider name check.
    """
    if embedding_provider in {"openai", "gemini"}:
        return settings.min_similarity
    return settings.local_min_similarity


def _or_tsquery_str(question: str) -> str:
    """Build a safe Postgres OR tsquery from alphanumeric content tokens."""
    tokens = sorted(_content_tokens(question))
    safe = [re.sub(r"[^a-z0-9]", "", t) for t in tokens if len(t) >= 3]
    return " | ".join(safe[:12])


def _has_strong_lexical_match(question: str, strict_ids: list[str], relaxed_texts: list[str]) -> bool:
    if strict_ids:
        return True
    q_tokens = _content_tokens(question)
    if not q_tokens or not relaxed_texts:
        return False
    needed = 1 if len(q_tokens) <= 1 else 2
    for txt in relaxed_texts:
        low = txt.lower()
        hits = sum(
            1 for tok in q_tokens
            if tok in low or (len(tok) > 4 and tok.endswith("s") and tok[:-1] in low)
        )
        if hits >= needed:
            return True
    return False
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

LEXICAL_OR_SQL = text("""
    SELECT c.id, c.document_id, c.text, c.page_start, c.page_end, c.section_title,
           c.bboxes, c.char_start, c.char_end, d.name,
           ts_rank_cd(c.tsv, to_tsquery('english', :or_q)) AS similarity,
           NULL
    FROM chunks c
    JOIN documents d ON d.id = c.document_id
    WHERE (c.user_id = :uid OR d.is_demo)
      AND c.document_id IN :document_ids
      AND c.tsv @@ to_tsquery('english', :or_q)
    ORDER BY similarity DESC
    LIMIT :k
""").bindparams(bindparam("document_ids", expanding=True))

VECTOR_PER_DOC_SQL = text("""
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
        WHERE (c.user_id = :uid OR d.is_demo)
          AND c.document_id IN :document_ids
    ) ranked
    WHERE rn <= :per_doc_k
    ORDER BY similarity DESC
""").bindparams(bindparam("document_ids", expanding=True))

LEXICAL_PER_DOC_SQL = text("""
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
        WHERE (c.user_id = :uid OR d.is_demo)
          AND c.document_id IN :document_ids
          AND c.tsv @@ websearch_to_tsquery('english', :q)
    ) ranked
    WHERE rn <= :per_doc_k
    ORDER BY similarity DESC
""").bindparams(bindparam("document_ids", expanding=True))

LEXICAL_OR_PER_DOC_SQL = text("""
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
        WHERE (c.user_id = :uid OR d.is_demo)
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
        sampled = await _sample_all_documents(
            db, user_id, document_ids, settings.study_context_tokens
        )
        if sampled:
            return sampled
    if len(document_ids) > 1 and OVERVIEW_RE.search(question):
        overview_budget = min(
            settings.study_context_tokens, max(6000, len(document_ids) * 1400)
        )
        sampled = await _sample_all_documents(db, user_id, document_ids, overview_budget)
        if sampled:
            return sampled
    # Widen pgvector HNSW candidate graph & enable iterative scan so filtered multi-doc
    # queries still search every page/document cleanly without graph starvation.
    with suppress(Exception):
        async with db.begin_nested():
            await db.execute(text("SET LOCAL hnsw.ef_search = 200"))
            await db.execute(text("SET LOCAL hnsw.iterative_scan = 'relaxed_order'"))

    multi_doc = len(document_ids) > 1
    is_exhaustive = bool(EXHAUSTIVE_RE.search(question))
    k_vec = max(settings.retrieve_k_vector, 60) if is_exhaustive else settings.retrieve_k_vector
    k_lex = max(settings.retrieve_k_lexical, 60) if is_exhaustive else settings.retrieve_k_lexical
    target_top_n = max(settings.rerank_top_n, 12)
    if multi_doc:
        target_top_n = max(target_top_n, min(len(document_ids) * 3, 32))
    if is_exhaustive:
        target_top_n = max(target_top_n, min(max(settings.rerank_top_n * 3, 18), 24))

    provider = get_embedding_provider()
    qvec = (await provider.embed([question]))[0]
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
    strong_lexical = _has_strong_lexical_match(
        question, strict_lex_ids, [str(r[2]) for r in lexical_rows[: max(12, len(document_ids) * 3)]]
    )
    best_similarity = max((float(r[10] or 0.0) for r in vector_rows), default=0.0)

    if should_abstain(lexical_ids if strong_lexical else [], best_similarity, settings.embedding_provider):
        if not OVERVIEW_RE.search(question):
            return []
        overview_budget = min(max(settings.study_context_tokens // 2, 4000), 6000)
        return await _sample_all_documents(
            db, user_id, document_ids, overview_budget, zero_similarity=True
        )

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
    fused_limit = max(20, target_top_n * 3 if multi_doc else target_top_n * 2)
    fused = reciprocal_rank_fusion(rankings)[:fused_limit]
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
            target_top_n,
        )
    else:
        ranked = mmr(fused, embeddings, qvec, target_top_n)

    balanced = _balance_multi_doc(ranked, fused, meta, document_ids, target_top_n)
    order = exact_ids + [cid for cid in balanced if cid not in exact_ids]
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
