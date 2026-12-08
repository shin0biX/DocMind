"""Controlled retrieval ablations on the frozen M12 corpus and questions.

One variable changes at a time:

  hash_vector      local feature-hash embeddings (the M12 production setting)
  semantic_vector  sentence-transformers/all-MiniLM-L6-v2
  lexical          BM25 over the same chunks
  hybrid_hash      RRF of hash vectors + lexical
  hybrid_semantic  RRF of semantic vectors + lexical
  hybrid_semantic_rerank   hybrid_semantic top-20 re-scored by a cross-encoder
  hybrid_hash_mmr  hybrid_hash with the app's MMR diversity step

The corpus is parsed and chunked with the application's own parsers and chunker,
so the chunks are the ones Recto would have indexed. Gold chunks come from the
frozen answer key's sources: a chunk is relevant when it comes from the named
file and contains the key's quoted evidence.

Everything runs offline from the repository. Embedding/reranker models are
loaded from the local Hugging Face cache; if one is unavailable the affected
configuration is reported as skipped rather than estimated.

Run from this directory:
    ../../.venv/bin/python scripts/ablate_retrieval.py
"""

from __future__ import annotations

import argparse
import json
import math
import re
import statistics
import time
from collections import Counter
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
CORPUS = ROOT / "corpus"
KEY = ROOT / "private" / "answer_key.json"
OUT = ROOT / "results" / "analysis"

TOP_K = 12
STOP = {
    "the", "and", "for", "with", "that", "this", "these", "those", "from", "was",
    "were", "are", "has", "have", "had", "not", "but", "its", "their", "there",
    "which", "what", "when", "where", "who", "how", "does", "did", "can", "could",
    "would", "should", "will", "shall", "may", "per", "also", "than", "then",
    "them", "they", "you", "your", "our", "any", "all", "each", "both", "other",
    "such", "only", "more", "most", "some", "about", "according", "document",
    "documents", "source", "sources", "page", "pages", "stated", "and", "of",
    "in", "on", "at", "to", "a", "an", "is", "be", "by", "as", "it", "or", "if",
}


def norm(text: str) -> str:
    return re.sub(r"[^a-z0-9% ]+", " ", text.lower())


def tokens(text: str) -> list[str]:
    return [t for t in re.findall(r"[a-z0-9]{2,}", text.lower()) if t not in STOP]


def load_chunks() -> list[dict]:
    from app.services.chunking import chunk_pages
    from app.services.ingest import parse_document, parse_pdf, validate_upload

    chunks: list[dict] = []
    for path in sorted(CORPUS.iterdir()):
        if path.suffix.lower() not in {".pdf", ".docx", ".pptx", ".xlsx"}:
            continue
        # parse_document deliberately excludes PDF (the worker handles it), so a
        # PDF routed through it falls back to plain text and indexes raw bytes.
        if path.suffix.lower() == ".pdf":
            pages = parse_pdf(str(path))
        else:
            mime = validate_upload(path.read_bytes(), path.name)
            pages = parse_document(str(path), mime)
        for chunk in chunk_pages(pages):
            chunks.append(
                {
                    "id": len(chunks),
                    "document": path.name,
                    "text": chunk.text,
                    "page_start": chunk.page_start,
                    "page_end": chunk.page_end,
                    "section": chunk.section_title or "",
                }
            )
    return chunks


def quote_match(chunk_text: str, quote: str) -> bool:
    hay = norm(chunk_text)
    needle = " ".join(norm(quote).split())
    if needle and needle in hay:
        return True
    quote_tokens = set(tokens(quote))
    if not quote_tokens:
        return False
    overlap = sum(1 for t in quote_tokens if t in hay) / len(quote_tokens)
    return overlap >= 0.8


def gold_for(question: dict, chunks: list[dict]) -> set[int]:
    gold: set[int] = set()
    for source in question["sources"]:
        filename = source["file"]
        for chunk in chunks:
            if chunk["document"] != filename:
                continue
            text = chunk["text"]
            page = source.get("page") or source.get("slide")
            location_ok = page is None or (
                chunk["page_start"] <= page <= chunk["page_end"]
            )
            if source.get("sheet"):
                location_ok = source["sheet"].lower() in text.lower()
            if source.get("section"):
                location_ok = norm(source["section"])[:40] in norm(text)
            if quote_match(text, source["quote"]) and (location_ok or not source.get("page")):
                gold.add(chunk["id"])
            elif quote_match(text, source["quote"]) and location_ok:
                gold.add(chunk["id"])
    return gold


# --- scorers ----------------------------------------------------------------


def cosine_ranking(matrix: np.ndarray, query: np.ndarray, k: int = 30) -> list[int]:
    scores = matrix @ query
    order = np.argsort(-scores)[:k]
    return [int(i) for i in order]


def bm25_ranking(
    chunk_tokens: list[list[str]], query_tokens: list[str], k: int = 30
) -> list[int]:
    n = len(chunk_tokens)
    avgdl = sum(len(t) for t in chunk_tokens) / max(n, 1)
    df = Counter()
    for toks in chunk_tokens:
        for term in set(toks):
            df[term] += 1
    scores = np.zeros(n)
    k1, b = 1.2, 0.75
    for term, qf in Counter(query_tokens).items():
        if not df.get(term):
            continue
        idf = math.log(1 + (n - df[term] + 0.5) / (df[term] + 0.5))
        for i, toks in enumerate(chunk_tokens):
            tf = toks.count(term)
            if not tf:
                continue
            norm_len = 1 - b + b * len(toks) / avgdl
            scores[i] += idf * (tf * (k1 + 1)) / (tf + k1 * norm_len) * qf
    order = np.argsort(-scores)[:k]
    return [int(i) for i in order if scores[i] > 0]


def rrf(
    rankings: list[list[int]], k: int = 60, limit: int = 30, weights: list[float] | None = None
) -> list[int]:
    scores: dict[int, float] = {}
    weights = weights or [1.0] * len(rankings)
    for ranking, weight in zip(rankings, weights):
        for rank, idx in enumerate(ranking, start=1):
            scores[idx] = scores.get(idx, 0.0) + weight / (k + rank)
    return sorted(scores, key=lambda i: -scores[i])[:limit]


def mmr(
    query_vec: np.ndarray,
    matrix: np.ndarray,
    candidates: list[int],
    k: int = 12,
    lam: float = 0.7,
) -> list[int]:
    relevance = {i: float(matrix[i] @ query_vec) for i in candidates}
    selected: list[int] = []
    pool = list(candidates)
    while pool and len(selected) < k:
        best, best_score = None, -1e9
        for cand in pool:
            diversity = max(
                (float(matrix[cand] @ matrix[s]) for s in selected), default=0.0
            )
            score = lam * relevance[cand] - (1 - lam) * diversity
            if score > best_score:
                best, best_score = cand, score
        assert best is not None
        selected.append(best)
        pool.remove(best)
    return selected


def evaluate(
    config: str, rankings: dict[str, list[int]], golds: dict[str, set[int]], latency: dict[str, float]
) -> dict:
    hit5 = hit12 = 0
    reciprocal = 0.0
    answerable = 0
    for qid, ranking in rankings.items():
        gold = golds[qid]
        if not gold:
            continue
        answerable += 1
        top5 = set(ranking[:5])
        if top5 & gold:
            hit5 += 1
        if set(ranking[:TOP_K]) & gold:
            hit12 += 1
        for rank, idx in enumerate(ranking[:TOP_K], start=1):
            if idx in gold:
                reciprocal += 1.0 / rank
                break
    return {
        "config": config,
        "answerable_questions": answerable,
        "hit_at_5": round(hit5 / max(answerable, 1), 4),
        "hit_at_12": round(hit12 / max(answerable, 1), 4),
        "mrr_at_12": round(reciprocal / max(answerable, 1), 4),
        "median_query_ms": round(statistics.median(latency.values()), 2) if latency else None,
        "p95_query_ms": (
            round(sorted(latency.values())[int(len(latency) * 0.95) - 1], 2)
            if latency else None
        ),
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default=str(OUT))
    args = parser.parse_args()
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    questions = json.loads(KEY.read_text())["questions"]
    chunks = load_chunks()
    texts = [c["text"] for c in chunks]
    chunk_tokens = [tokens(t) for t in texts]
    golds = {q["id"]: gold_for(q, chunks) for q in questions}
    missing_gold = [qid for qid, gold in golds.items() if not gold]
    print(f"chunks={len(chunks)} questions={len(questions)} no_gold={len(missing_gold)}")
    if missing_gold:
        print("  questions with no gold chunk:", missing_gold)

    from app.providers.embeddings.local import LocalEmbeddingProvider
    import asyncio

    started = time.monotonic()
    hash_matrix = np.array(
        asyncio.run(LocalEmbeddingProvider(1536).embed(texts)), dtype=np.float32
    )
    hash_matrix /= np.linalg.norm(hash_matrix, axis=1, keepdims=True) + 1e-9
    print(f"hash embeddings in {time.monotonic() - started:.1f}s")

    semantic_matrix = None
    model_note = ""
    try:
        from sentence_transformers import SentenceTransformer

        model = SentenceTransformer(
            "sentence-transformers/all-MiniLM-L6-v2", local_files_only=True
        )
        started = time.monotonic()
        semantic_matrix = model.encode(
            texts, batch_size=64, convert_to_numpy=True, normalize_embeddings=True
        ).astype(np.float32)
        print(f"semantic embeddings in {time.monotonic() - started:.1f}s")
    except Exception as exc:  # offline host or missing cache
        model_note = f"semantic embeddings unavailable ({type(exc).__name__})"

    cross_encoder = None
    if semantic_matrix is not None:
        try:
            from sentence_transformers import CrossEncoder

            cross_encoder = CrossEncoder(
                "cross-encoder/ms-marco-MiniLM-L-6-v2", local_files_only=True
            )
        except Exception as exc:
            model_note = (
                model_note + f"; reranker unavailable ({type(exc).__name__})"
            ).strip("; ")

    rankings: dict[str, dict[str, list[int]]] = {}
    latencies: dict[str, dict[str, float]] = {}

    def record(config: str, qid: str, ranked: list[int], elapsed: float) -> None:
        rankings.setdefault(config, {})[qid] = ranked
        latencies.setdefault(config, {})[qid] = elapsed

    for question in questions:
        qid = question["id"]
        query = question["question"]
        query_tokens = tokens(query)

        started = time.monotonic()
        lex = bm25_ranking(chunk_tokens, query_tokens)
        record("lexical", qid, lex, (time.monotonic() - started) * 1000)

        started = time.monotonic()
        hash_query = np.array(
            asyncio.run(LocalEmbeddingProvider(1536).embed([query]))[0], dtype=np.float32
        )
        hash_query /= np.linalg.norm(hash_query) + 1e-9
        hash_rank = cosine_ranking(hash_matrix, hash_query)
        record("hash_vector", qid, hash_rank, (time.monotonic() - started) * 1000)

        started = time.monotonic()
        hybrid_hash = rrf([hash_rank, lex])
        record("hybrid_hash", qid, hybrid_hash, (time.monotonic() - started) * 1000)

        started = time.monotonic()
        hybrid_hash_lex = rrf([hash_rank, lex], weights=[1.0, 2.0])
        record("hybrid_hash_lex2", qid, hybrid_hash_lex, (time.monotonic() - started) * 1000)

        hash_candidates = hybrid_hash[:12]
        started = time.monotonic()
        mmr_rank = mmr(hash_query, hash_matrix, hybrid_hash[:20], k=12)
        record("hybrid_hash_mmr", qid, mmr_rank, (time.monotonic() - started) * 1000)
        del hash_candidates

        if semantic_matrix is not None:
            started = time.monotonic()
            query_vec = model.encode(
                [query], convert_to_numpy=True, normalize_embeddings=True
            )[0].astype(np.float32)
            semantic_rank = cosine_ranking(semantic_matrix, query_vec)
            record("semantic_vector", qid, semantic_rank, (time.monotonic() - started) * 1000)

            started = time.monotonic()
            hybrid_semantic = rrf([semantic_rank, lex])
            record(
                "hybrid_semantic", qid, hybrid_semantic, (time.monotonic() - started) * 1000
            )

            started = time.monotonic()
            hybrid_semantic_lex = rrf([semantic_rank, lex], weights=[1.0, 2.0])
            record(
                "hybrid_semantic_lex2",
                qid,
                hybrid_semantic_lex,
                (time.monotonic() - started) * 1000,
            )

            if cross_encoder is not None:
                started = time.monotonic()
                pool = hybrid_semantic[:20]
                scores = cross_encoder.predict([(query, texts[i]) for i in pool])
                order = [pool[i] for i in np.argsort(-np.array(scores))][:12]
                record(
                    "hybrid_semantic_rerank",
                    qid,
                    order,
                    (time.monotonic() - started) * 1000,
                )

    results = [
        evaluate(config, rankings[config], golds, latencies[config])
        for config in rankings
    ]
    results.sort(key=lambda r: -r["mrr_at_12"])

    payload = {
        "corpus_chunks": len(chunks),
        "questions": len(questions),
        "questions_with_gold": len(questions) - len(missing_gold),
        "questions_without_gold": missing_gold,
        "notes": model_note,
        "configs": results,
    }
    (out_dir / "retrieval_ablation.json").write_text(json.dumps(payload, indent=2) + "\n")
    (out_dir / "retrieval_ablation.md").write_text(render(payload))
    print(json.dumps(payload["configs"], indent=1))
    return 0


def render(payload: dict) -> str:
    lines = [
        "# M12.2 — Retrieval ablations (frozen corpus, 35 questions)",
        "",
        f"- chunks indexed: `{payload['corpus_chunks']}`",
        f"- questions with gold evidence: `{payload['questions_with_gold']}`",
        f"- questions without a locatable gold chunk: `{payload['questions_without_gold']}`",
    ]
    if payload["notes"]:
        lines.append(f"- notes: {payload['notes']}")
    lines += [
        "",
        "| Config | Hit@5 | Hit@12 | MRR@12 | median ms | p95 ms |",
        "| --- | ---: | ---: | ---: | ---: | ---: |",
    ]
    for row in payload["configs"]:
        lines.append(
            f"| {row['config']} | {row['hit_at_5']:.1%} | {row['hit_at_12']:.1%} | "
            f"{row['mrr_at_12']:.3f} | {row['median_query_ms']} | {row['p95_query_ms']} |"
        )
    lines.append("")
    return "\n".join(lines)


if __name__ == "__main__":
    raise SystemExit(main())
