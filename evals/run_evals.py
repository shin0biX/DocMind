"""Run DocMind retrieval, citation, grounding, and abstention evals."""
from __future__ import annotations

import argparse
import asyncio
import hashlib
import json
import math
import os
import re
import statistics
import sys
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
BACKEND = ROOT / "backend"
if str(BACKEND) not in sys.path:
    sys.path.insert(0, str(BACKEND))
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

# Ensure Settings can initialize cleanly in offline CI/local evals even without .env.
os.environ.setdefault("DATABASE_URL", "postgresql+asyncpg://docmind:docmind@localhost:5432/docmind")
os.environ.setdefault("REDIS_URL", "redis://localhost:6379/0")
os.environ.setdefault("JWT_SECRET", "eval-only-placeholder-secret-at-least-32-chars")

from app.config import settings
from app.providers.embeddings import get_embedding_provider
from app.providers.embeddings.local import LocalEmbeddingProvider
from app.providers.llm import get_llm_provider
from app.providers.llm.fake import FakeLLMProvider
from app.services.budget import compute_cost
from app.services.chunking import Chunk, chunk_pages, count_tokens
from app.services.citations import MARKER_RE, grounding, parse_markers
from app.services.ingest import parse_pdf
from app.services.rerank import mmr, reciprocal_rank_fusion, rerank_candidates
from app.services.retrieval import STOPWORDS, should_abstain
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
DATASET_PATH = HERE / "dataset.jsonl"
REPORT_PATH = HERE / "report.md"
CHART_PATH = HERE / "report.png"

EVAL_SYSTEM_PROMPT = (
    "You answer questions using only the SOURCES provided. Rules: put a marker like [1] after "
    "every claim; never invent a marker or cite a source that is not listed; if the sources are "
    "insufficient, say so plainly instead of guessing. The first line must be 'HEADLINE: ' "
    "followed by at most six words, then a blank line, then the answer."
)


@dataclass
class EvalRow:
    question: str
    document: str
    qtype: str
    gold_pages: list[int]
    retrieved_pages: list[int]
    abstained: bool
    valid_markers: int
    total_markers: int
    supported_claims: int
    total_claims: int
    latency_ms: float
    cost_usd: float | None


def load_dataset(path: Path = DATASET_PATH) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def hit_at_k(retrieved_pages: list[int], gold_pages: list[int], k: int = 5) -> float:
    if not gold_pages:
        return 0.0
    gold = set(gold_pages)
    return 1.0 if any(page in gold for page in retrieved_pages[:k]) else 0.0


def reciprocal_rank(retrieved_pages: list[int], gold_pages: list[int]) -> float:
    if not gold_pages:
        return 0.0
    gold = set(gold_pages)
    for rank, page in enumerate(retrieved_pages, start=1):
        if page in gold:
            return 1.0 / rank
    return 0.0


def ranked_unique_pages(chunks: list[Chunk]) -> list[int]:
    seen: set[int] = set()
    pages: list[int] = []
    for chunk in chunks:
        for page in range(chunk.page_start, chunk.page_end + 1):
            if page not in seen:
                seen.add(page)
                pages.append(page)
    return pages


def _cosine(a: list[float], b: list[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    na = sum(x * x for x in a) ** 0.5
    nb = sum(y * y for y in b) ** 0.5
    return dot / (na * nb) if na and nb else 0.0


def _stem(tok: str) -> str:
    if len(tok) > 4 and tok.endswith("ies"):
        return tok[:-3] + "y"
    if len(tok) > 3 and tok.endswith("s") and not tok.endswith("ss"):
        return tok[:-1]
    return tok


def _tokens(text: str) -> set[str]:
    return {
        _stem(tok) for tok in re.findall(r"[a-z0-9]{2,}", text.lower())
        if tok not in STOPWORDS
    }


def _lexical_rank(question: str, chunks: list[Chunk]) -> list[tuple[int, float]]:
    q_tokens = _tokens(question)
    if not q_tokens or not chunks:
        return []
    n_docs = len(chunks)
    chunk_tokens = [_tokens(chunk.text) for chunk in chunks]
    df = {tok: sum(1 for ct in chunk_tokens if tok in ct) for tok in q_tokens}
    scored: list[tuple[int, float]] = []
    for idx, c_tokens in enumerate(chunk_tokens):
        overlap = q_tokens & c_tokens
        if not overlap:
            continue
        score = sum(math.log(1.0 + (n_docs - df[t] + 0.5) / (df[t] + 0.5)) for t in overlap)
        scored.append((idx, score))
    scored.sort(key=lambda item: -item[1])
    return scored


def summarize_results(rows: list[EvalRow]) -> dict[str, Any]:
    answerable = [r for r in rows if r.qtype != "unanswerable" and r.gold_pages]
    unanswerable = [r for r in rows if r.qtype == "unanswerable"]

    hit5 = (
        sum(hit_at_k(r.retrieved_pages, r.gold_pages, 5) for r in answerable) / len(answerable)
        if answerable
        else 0.0
    )
    mrr = (
        sum(reciprocal_rank(r.retrieved_pages, r.gold_pages) for r in answerable) / len(answerable)
        if answerable
        else 0.0
    )
    total_markers = sum(r.total_markers for r in rows)
    valid_markers = sum(r.valid_markers for r in rows)
    citation_validity = valid_markers / total_markers if total_markers else 0.0

    total_claims = sum(r.total_claims for r in rows if not r.abstained)
    supported_claims = sum(r.supported_claims for r in rows if not r.abstained)
    supported_rate = supported_claims / total_claims if total_claims else 0.0

    abstention_acc = (
        sum(1 for r in unanswerable if r.abstained) / len(unanswerable)
        if unanswerable
        else 0.0
    )
    false_abstains = (
        sum(1 for r in answerable if r.abstained) / len(answerable)
        if answerable
        else 0.0
    )
    latencies = [r.latency_ms for r in rows]
    median_latency_ms = statistics.median(latencies) if latencies else 0.0
    costs = [r.cost_usd for r in rows if r.cost_usd is not None]
    mean_cost_usd = sum(costs) / len(costs) if costs else 0.0

    by_type: dict[str, dict[str, Any]] = {}
    for qtype in sorted({r.qtype for r in rows}):
        subset = [r for r in rows if r.qtype == qtype]
        if qtype == "unanswerable":
            acc = sum(1 for r in subset if r.abstained) / len(subset)
            by_type[qtype] = {"count": len(subset), "abstention_accuracy": acc}
        else:
            by_type[qtype] = {
                "count": len(subset),
                "hit_at_5": sum(hit_at_k(r.retrieved_pages, r.gold_pages, 5) for r in subset) / len(subset),
                "mrr": sum(reciprocal_rank(r.retrieved_pages, r.gold_pages) for r in subset) / len(subset),
            }

    return {
        "total_questions": len(rows),
        "answerable": len(answerable),
        "unanswerable": len(unanswerable),
        "hit_at_5": hit5,
        "mrr": mrr,
        "citation_validity": citation_validity,
        "supported_claim_rate": supported_rate,
        "abstention_accuracy": abstention_acc,
        "false_abstain_rate": false_abstains,
        "median_latency_ms": median_latency_ms,
        "mean_cost_usd": mean_cost_usd,
        "by_type": by_type,
    }


def render_chart(metrics: dict[str, Any], out_path: Path, mode_label: str) -> None:
    """Render a Case File styled evaluation metrics bar chart PNG."""
    width, height = 960, 520
    bone = (239, 235, 224)
    paper = (255, 254, 250)
    ink = (17, 17, 17)
    muted = (85, 81, 74)
    evidence = (246, 226, 26)
    action = (45, 59, 255)

    img = Image.new("RGB", (width, height), bone)
    draw = ImageDraw.Draw(img)
    title_font = ImageFont.load_default(size=18)
    font = ImageFont.load_default(size=14)
    small_font = ImageFont.load_default(size=12)

    # Outer Case File card with hard drop shadow
    card = (28, 24, width - 36, height - 32)
    draw.rectangle((card[0] + 8, card[1] + 8, card[2] + 8, card[3] + 8), fill=ink)
    draw.rectangle(card, fill=paper, outline=ink, width=3)

    # Header band
    draw.rectangle((card[0], card[1], card[2], card[1] + 68), fill=ink)
    draw.rectangle((card[0] + 18, card[1] + 18, card[0] + 46, card[1] + 46), fill=evidence)
    draw.text((card[0] + 62, card[1] + 14), "DOCMIND EVALUATION REPORT", fill=bone, font=title_font)
    draw.text(
        (card[0] + 62, card[1] + 40),
        f"MODE: {mode_label.upper()}  |  QUESTIONS: {metrics['total_questions']}  |  "
        f"MEDIAN LATENCY: {metrics['median_latency_ms']:.1f} MS  |  "
        f"MEAN COST: ${metrics['mean_cost_usd']:.5f}",
        fill=evidence,
        font=small_font,
    )

    bars = [
        ("RETRIEVAL HIT@5", metrics["hit_at_5"], evidence),
        ("RETRIEVAL MRR", metrics["mrr"], action),
        ("CITATION VALIDITY", metrics["citation_validity"], evidence),
        ("SUPPORTED CLAIMS", metrics["supported_claim_rate"], evidence),
        ("ABSTENTION ACCURACY", metrics["abstention_accuracy"], action),
    ]

    bar_x = card[0] + 240
    bar_w = 540
    start_y = card[1] + 104
    row_h = 68

    for idx, (label, value, fill_color) in enumerate(bars):
        y = start_y + idx * row_h
        draw.text((card[0] + 24, y + 10), label, fill=ink, font=font)
        # Track background
        draw.rectangle((bar_x, y + 4, bar_x + bar_w, y + 36), fill=bone, outline=ink, width=2)
        fill_px = max(0, min(bar_w, round(bar_w * value)))
        if fill_px > 0:
            draw.rectangle((bar_x, y + 4, bar_x + fill_px, y + 36), fill=fill_color, outline=ink, width=2)
        draw.text((bar_x + bar_w + 18, y + 10), f"{value * 100:5.1f}%", fill=ink, font=font)

    draw.text(
        (card[0] + 24, card[3] - 28),
        f"ANSWERABLE: {metrics['answerable']}  |  UNANSWERABLE: {metrics['unanswerable']}  |  "
        f"FALSE ABSTAIN RATE: {metrics['false_abstain_rate'] * 100:.1f}%",
        fill=muted,
        font=small_font,
    )
    img.save(out_path, format="PNG")


def format_report(metrics: dict[str, Any], mode_label: str, chart_name: str = "report.png") -> str:
    lines = [
        "# DocMind Evaluation Report",
        "",
        f"- **Mode**: `{mode_label}`",
        f"- **Questions**: {metrics['total_questions']} ({metrics['answerable']} answerable, {metrics['unanswerable']} unanswerable)",
        f"- **Retrieval Hit@5**: {metrics['hit_at_5'] * 100:.1f}%",
        f"- **Retrieval MRR**: {metrics['mrr']:.3f}",
        f"- **Citation validity rate**: {metrics['citation_validity'] * 100:.1f}%",
        f"- **Supported-claim rate**: {metrics['supported_claim_rate'] * 100:.1f}%",
        f"- **Abstention accuracy**: {metrics['abstention_accuracy'] * 100:.1f}%",
        f"- **False-abstain rate**: {metrics['false_abstain_rate'] * 100:.1f}%",
        f"- **Median latency**: {metrics['median_latency_ms']:.1f} ms",
        f"- **Mean cost per query**: ${metrics['mean_cost_usd']:.6f}",
        "",
        f"![DocMind Evaluation Chart]({chart_name})",
        "",
        "## Breakdown by Question Type",
        "",
        "| Type | Count | Hit@5 | MRR | Abstention Acc |",
        "| --- | ---: | ---: | ---: | ---: |",
    ]
    for qtype, stats in metrics["by_type"].items():
        if qtype == "unanswerable":
            lines.append(
                f"| `{qtype}` | {stats['count']} | — | — | {stats['abstention_accuracy'] * 100:.1f}% |"
            )
        else:
            lines.append(
                f"| `{qtype}` | {stats['count']} | {stats['hit_at_5'] * 100:.1f}% | {stats['mrr']:.3f} | — |"
            )
    lines.append("")
    return "\n".join(lines)


def _ensure_demo_pdfs() -> dict[str, Path]:
    demo_dir = ROOT / "data" / "demo"
    expected = {name: demo_dir / name for name in ("invoice.pdf", "msa.pdf", "report.pdf")}
    if not all(path.exists() for path in expected.values()):
        from scripts.make_demo_docs import make_contract, make_invoice, make_report

        make_invoice()
        make_contract()
        make_report()
    return expected


async def run_offline_eval(
    items: list[dict[str, Any]],
    *,
    use_configured_llm: bool = False,
    use_configured_embeddings: bool = False,
) -> tuple[list[EvalRow], str]:
    pdf_paths = _ensure_demo_pdfs()
    emb_provider = (
        get_embedding_provider()
        if use_configured_embeddings
        else LocalEmbeddingProvider(dimension=settings.embedding_dim)
    )
    emb_kind = settings.embedding_provider if use_configured_embeddings else "local"
    llm_provider = get_llm_provider() if use_configured_llm else FakeLLMProvider()

    doc_chunks: dict[str, list[Chunk]] = {}
    doc_vectors: dict[str, dict[str, list[float]]] = {}
    for doc_name, path in pdf_paths.items():
        pages = parse_pdf(str(path))
        chunks = chunk_pages(pages)
        doc_chunks[doc_name] = chunks
        texts = [f"{doc_name} > {c.section_title or ''}\n{c.text}" for c in chunks]
        vecs = await emb_provider.embed(texts)
        doc_vectors[doc_name] = {str(i): vec for i, vec in enumerate(vecs)}

    rows: list[EvalRow] = []
    for item in items:
        started = time.perf_counter()
        doc_name = item["document"]
        chunks = doc_chunks[doc_name]
        vectors = doc_vectors[doc_name]
        qvec = (await emb_provider.embed([item["question"]]))[0]

        vec_scored = sorted(
            ((str(i), _cosine(qvec, vectors[str(i)])) for i in range(len(chunks))),
            key=lambda pair: -pair[1],
        )[: settings.retrieve_k_vector]
        lex_scored = _lexical_rank(item["question"], chunks)[: settings.retrieve_k_lexical]

        vector_ids = [cid for cid, _ in vec_scored]
        lexical_ids = [str(idx) for idx, _ in lex_scored]
        best_sim = vec_scored[0][1] if vec_scored else 0.0

        abstained = should_abstain(lexical_ids, best_sim, emb_kind)

        if abstained:
            rows.append(EvalRow(
                question=item["question"],
                document=doc_name,
                qtype=item["type"],
                gold_pages=item["gold_pages"],
                retrieved_pages=[],
                abstained=True,
                valid_markers=0,
                total_markers=0,
                supported_claims=0,
                total_claims=0,
                latency_ms=(time.perf_counter() - started) * 1000,
                cost_usd=0.0,
            ))
            continue

        fused = reciprocal_rank_fusion([vector_ids, lexical_ids])[:20]
        if settings.reranker == "local":
            selected_ids = await rerank_candidates(
                item["question"],
                [(cid, chunks[int(cid)].text) for cid in fused],
                settings.rerank_top_n,
            )
        else:
            selected_ids = mmr(fused, vectors, qvec, settings.rerank_top_n)
        selected_chunks = [chunks[int(cid)] for cid in selected_ids]
        retrieved_pages = ranked_unique_pages(selected_chunks)

        sources_text = "\n\n".join(
            f"[{idx}] (doc: {doc_name}, page: {c.page_start})\n{c.text}"
            for idx, c in enumerate(selected_chunks, start=1)
        )
        prompt = f"SOURCES:\n{sources_text}\n\nQUESTION:\n{item['question']}"
        answer = await llm_provider.complete_text([
            {"role": "system", "content": EVAL_SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
        ], temperature=0.1)

        all_markers = [int(m) for m in MARKER_RE.findall(answer)]
        valid = set(parse_markers(answer, len(selected_chunks)))
        valid_count = sum(1 for m in all_markers if m in valid)
        supported, total_claims = grounding(answer, valid)
        model_name = "fake" if llm_provider.name == "fake" else settings.llm_model_chat
        cost = compute_cost(model_name, count_tokens(prompt), count_tokens(answer))

        rows.append(EvalRow(
            question=item["question"],
            document=doc_name,
            qtype=item["type"],
            gold_pages=item["gold_pages"],
            retrieved_pages=retrieved_pages,
            abstained=False,
            valid_markers=valid_count,
            total_markers=len(all_markers),
            supported_claims=supported,
            total_claims=total_claims,
            latency_ms=(time.perf_counter() - started) * 1000,
            cost_usd=cost,
        ))

    label = f"offline ({emb_kind} + {llm_provider.name})"
    return rows, label


def _eval_document_name(name: str, path: Path) -> str:
    """Unique per-file name for the eval's own upload, so it never reuses a seeded demo row."""
    digest = hashlib.sha256(path.read_bytes()).hexdigest()[:8]
    return f"eval-{digest}-{name}"


async def run_api_eval(items: list[dict[str, Any]], base_url: str, token: str | None) -> tuple[list[EvalRow], str]:
    import httpx

    api = base_url.rstrip("/")
    pdf_paths = _ensure_demo_pdfs()
    async with httpx.AsyncClient(timeout=120.0) as client:
        if not token:
            auth_res = await client.post(f"{api}/auth/guest")
            auth_res.raise_for_status()
            token = auth_res.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        docs_res = await client.get(f"{api}/documents", headers=headers)
        docs_res.raise_for_status()
        # Seeded demo rows are readable by everyone but owned by nobody, so they cannot be
        # reprocessed and may predate the current chunker. Never evaluate against them.
        doc_map = {d["name"]: d for d in docs_res.json() if not d.get("is_demo")}
        served_name = {name: _eval_document_name(name, path) for name, path in pdf_paths.items()}
        already_ingested = [n for n in served_name.values() if n in doc_map]

        for name, path in pdf_paths.items():
            upload_name = served_name[name]
            if upload_name in doc_map:
                continue
            with path.open("rb") as f:
                up = await client.post(
                    f"{api}/documents",
                    headers=headers,
                    files={"files": (upload_name, f, "application/pdf")},
                )
                up.raise_for_status()
                doc_map[upload_name] = up.json()[0]

        # A stored document is deduplicated by file hash, so a previous eval run (or an older
        # chunker) can leave chunks whose page provenance no longer matches the pipeline. Rebuild
        # them, otherwise the eval silently scores stale data instead of the current retrieval.
        for upload_name in already_ingested:
            res = await client.post(
                f"{api}/documents/{doc_map[upload_name]['id']}/reprocess", headers=headers
            )
            if res.status_code >= 400:
                raise RuntimeError(
                    f"Could not reprocess {upload_name} ({res.status_code}): {res.text[:200]}"
                )

        for name, info in list(doc_map.items()):
            if name not in served_name.values():
                continue
            for _ in range(120):
                detail = await client.get(f"{api}/documents/{info['id']}", headers=headers)
                detail.raise_for_status()
                status = detail.json()["status"]
                if status == "ready":
                    break
                if status == "failed":
                    raise RuntimeError(f"Demo document {name} failed ingestion: {detail.json().get('error')}")
                await asyncio.sleep(1.0)
            else:
                raise RuntimeError(f"Demo document {name} did not finish ingesting")

        rows: list[EvalRow] = []
        for item in items:
            doc_id = doc_map[served_name[item["document"]]]["id"]
            started = time.perf_counter()
            events: dict[str, Any] = {"tokens": [], "sources": [], "citations": [], "grounding": {}, "usage": {}, "done": {}}
            async with client.stream(
                "POST",
                f"{api}/chat",
                headers=headers,
                json={"document_ids": [doc_id], "question": item["question"]},
            ) as resp:
                resp.raise_for_status()
                current_event = "message"
                async for line in resp.aiter_lines():
                    if line.startswith("event:"):
                        current_event = line.split(":", 1)[1].strip()
                    elif line.startswith("data:"):
                        payload = json.loads(line.split(":", 1)[1].strip())
                        if current_event == "token":
                            events["tokens"].append(payload.get("text", ""))
                        elif current_event == "sources":
                            events["sources"] = payload.get("sources", [])
                        elif current_event == "citations":
                            events["citations"] = payload.get("citations", [])
                            events["grounding"] = payload.get("grounding", {})
                        elif current_event == "usage":
                            events["usage"] = payload
                        elif current_event == "done":
                            events["done"] = payload

            answer_text = "".join(events["tokens"])
            retrieved_pages: list[int] = []
            for src in events["sources"]:
                p = int(src.get("page", 0))
                if p and p not in retrieved_pages:
                    retrieved_pages.append(p)
            all_markers = [int(m) for m in MARKER_RE.findall(answer_text)]
            valid_set = set(parse_markers(answer_text, len(events["sources"])))
            valid_count = sum(1 for m in all_markers if m in valid_set)
            gr = events["grounding"] or {"supported": 0, "total": 0}
            usage = events["usage"] or {}
            abstained = bool(events["done"].get("abstained")) or "NOT FOUND IN THIS DOCUMENT" in answer_text.upper()

            rows.append(EvalRow(
                question=item["question"],
                document=item["document"],
                qtype=item["type"],
                gold_pages=item["gold_pages"],
                retrieved_pages=retrieved_pages,
                abstained=abstained,
                valid_markers=valid_count,
                total_markers=len(all_markers),
                supported_claims=int(gr.get("supported", 0)),
                total_claims=int(gr.get("total", 0)),
                latency_ms=float(usage.get("latency_ms", (time.perf_counter() - started) * 1000)),
                cost_usd=usage.get("cost_usd"),
            ))
    return rows, f"api ({api})"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run DocMind evaluation suite.")
    parser.add_argument("--mode", choices=["offline", "api"], default="offline")
    parser.add_argument("--base-url", default="http://127.0.0.1:8000/api/v1")
    parser.add_argument("--token", default=os.environ.get("DOCMIND_TOKEN"))
    parser.add_argument("--limit", type=int, default=0, help="Optional cap on number of eval questions.")
    parser.add_argument("--with-llm", action="store_true", help="Use configured LLM_PROVIDER in offline mode.")
    parser.add_argument(
        "--with-embeddings",
        action="store_true",
        help="Use configured EMBEDDING_PROVIDER in offline mode.",
    )
    args = parser.parse_args(argv)

    items = load_dataset()
    if args.limit > 0:
        items = items[: args.limit]

    if args.mode == "api":
        rows, mode_label = asyncio.run(run_api_eval(items, args.base_url, args.token))
    else:
        rows, mode_label = asyncio.run(
            run_offline_eval(
                items,
                use_configured_llm=args.with_llm,
                use_configured_embeddings=args.with_embeddings,
            )
        )

    metrics = summarize_results(rows)
    render_chart(metrics, CHART_PATH, mode_label)
    report = format_report(metrics, mode_label, chart_name=CHART_PATH.name)
    REPORT_PATH.write_text(report)
    print(report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
