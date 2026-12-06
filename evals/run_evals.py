"""Run Recto retrieval, decomposition, coverage, citation, and abstention evals."""
from __future__ import annotations

import argparse
import asyncio
import hashlib
import itertools
import json
import math
import os
import re
import statistics
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
BACKEND = ROOT / "backend"
if str(BACKEND) not in sys.path:
    sys.path.insert(0, str(BACKEND))
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

# Ensure Settings can initialize cleanly in offline CI/local evals even without .env.
os.environ.setdefault("DATABASE_URL", "postgresql+asyncpg://recto:recto@localhost:5432/recto")
os.environ.setdefault("REDIS_URL", "redis://localhost:6379/0")
os.environ.setdefault("JWT_SECRET", "eval-only-placeholder-secret-at-least-32-chars")

from app.config import settings
from app.providers.embeddings import get_embedding_provider
from app.providers.embeddings.local import LocalEmbeddingProvider
from app.providers.llm import get_fast_llm_provider, get_llm_provider
from app.providers.llm.fake import FakeLLMProvider
from app.services.budget import compute_cost
from app.services.chunking import Chunk, chunk_pages, count_tokens
from app.services.citations import MARKER_RE, parse_markers
from app.services.coverage import (
    build_component_prompt_instructions,
    evaluate_coverage,
)
from app.services.decomposition import decompose_question
from app.services.entailment import apply_entailment
from app.services.ingest import parse_pdf, parse_txt
from app.services.rerank import (
    blended_relevance_scores,
    lexical_rerank_with_scores,
    mmr,
    reciprocal_rank_fusion,
    rerank_candidates_with_scores,
)
from app.services.retrieval import (
    STOPWORDS,
    ComponentRetrievalResult,
    RetrievalBundle,
    Retrieved,
    _content_coverage,
    _content_tokens,
    _has_strong_lexical_match,
    _is_heading_only,
    _merge_component_pools,
    detect_source_contradictions,
    evaluate_abstention,
)
from app.services.verify import verify_claims
from PIL import Image, ImageDraw, ImageFont

from evals.corpus import build_m6_corpus

HERE = Path(__file__).resolve().parent
DATASET_PATH = HERE / "dataset.jsonl"
REPORT_PATH = HERE / "report.md"
REPORT_JSON_PATH = HERE / "report.json"
CHART_PATH = HERE / "report.png"

EVAL_SYSTEM_PROMPT = (
    "You answer questions using only the SOURCES provided. Rules: put a marker like [1] after "
    "every claim; cite sources strictly using bracket markers like [1] without writing 'Source [1] (page X)' "
    "or listing markers in headings; never invent a marker or cite a source that is not listed; if the sources are "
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
    id: str = ""
    baseline: bool = False
    expected_answer_status: str = ""
    predicted_answer_status: str = "supported"
    expected_fully_grounded: bool = True
    predicted_fully_grounded: bool = False

    def __post_init__(self) -> None:
        if not self.expected_answer_status:
            self.expected_answer_status = "not_answerable" if self.qtype == "unanswerable" else "supported"
            self.expected_fully_grounded = self.expected_answer_status == "supported"
    decomp_precision: float = 1.0
    decomp_recall: float = 1.0
    component_retrieval_recall: float = 1.0
    answer_coverage: float = 1.0
    false_support_claims: int = 0
    partial_claims: int = 0
    unsupported_claims: int = 0
    verification_failures: int = 0
    verification_cost_usd: float = 0.0
    decomposition_cost_usd: float = 0.0
    best_vector_score: float = 0.0
    best_rerank_score: float | None = None
    contradiction_count: int = 0
    retrieved_doc_pages: set[tuple[str, int]] = field(default_factory=set)
    comp_retrieval_signals: list[dict[str, Any]] = field(default_factory=list)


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


def ranked_unique_pages(chunks: list[Any]) -> list[int]:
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
    for suf in ("ations", "ation", "ments", "ment", "ings", "ing", "ies", "es", "ed", "ly", "s"):
        if len(tok) > len(suf) + 3 and tok.endswith(suf):
            return (tok[:-3] + "y") if suf == "ies" else tok[: -len(suf)]
    return tok


def _tokens(text: str) -> set[str]:
    cleaned = re.sub(r"\b[a-z0-9_.-]+\.(?:pdf|docx?|txt)\b", " ", text.lower())
    return {
        _stem(tok) for tok in re.findall(r"[a-z0-9]{2,}", cleaned)
        if tok not in STOPWORDS
    }


def _strict_lexical_rank(question: str, chunks: list[Chunk]) -> list[tuple[int, float]]:
    """Approximate Postgres websearch_to_tsquery AND semantics cleanly offline."""
    q_tokens = _tokens(question)
    if not q_tokens or not chunks:
        return []
    n_docs = len(chunks)
    chunk_tokens = [_tokens(chunk.text) for chunk in chunks]
    df = {tok: sum(1 for ct in chunk_tokens if tok in ct) for tok in q_tokens}
    scored: list[tuple[int, float]] = []
    # Keep only informative terms appearing in query. Require ALL tokens if <= 3 query terms,
    # or >= max(2, ceil(0.75 * len)) for longer sub-questions so strict AND stays realistic.
    needed = len(q_tokens) if len(q_tokens) <= 3 else max(3, math.ceil(len(q_tokens) * 0.75))
    for idx, c_tokens in enumerate(chunk_tokens):
        overlap = q_tokens & c_tokens
        if len(overlap) < needed:
            continue
        score = sum(math.log(1.0 + (n_docs - df[t] + 0.5) / (df[t] + 0.5)) for t in overlap)
        scored.append((idx, score))
    scored.sort(key=lambda item: -item[1])
    return scored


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


def _match_components(
    pred_components: list[Any],
    gold_components: list[dict[str, Any]],
) -> tuple[float, float, dict[int, int]]:
    """Compute greedy 1-to-1 decomposition precision & recall + gold->pred map."""
    if not gold_components:
        return (1.0 if len(pred_components) <= 1 else 0.5, 1.0, {})
    if not pred_components:
        return (0.0, 0.0, {})

    pairs: list[tuple[float, int, int]] = []
    for g_idx, gold in enumerate(gold_components):
        gold_kw = {_stem(k.lower()) for k in gold.get("keywords", []) if k}
        gold_doc = str(gold.get("document") or "").rsplit(".", 1)[0].lower()
        for p_idx, pred in enumerate(pred_components):
            source_span = getattr(pred, "source_span", "")
            constraints = getattr(pred, "constraints", [])
            targets = getattr(pred, "target_documents", [])
            ptext = f"{pred.question} {source_span} {' '.join(constraints)} {' '.join(targets)}"
            ptokens = _tokens(ptext) | {w.lower() for w in re.findall(r"[a-z0-9._-]+", ptext)}
            hits = sum(1 for kw in gold_kw if kw in ptokens or any(kw in pt for pt in ptokens))
            sim = hits / max(len(gold_kw), 1)
            if gold_doc and gold_doc in ptext.lower():
                sim += 0.35
            if len(gold_components) == 1 and len(pred_components) == 1:
                sim = max(sim, 1.0)
            if sim >= 0.34:
                pairs.append((sim, g_idx, p_idx))

    pairs.sort(reverse=True)
    used_g: set[int] = set()
    used_p: set[int] = set()
    mapping: dict[int, int] = {}
    for _, g_idx, p_idx in pairs:
        if g_idx in used_g or p_idx in used_p:
            continue
        used_g.add(g_idx)
        used_p.add(p_idx)
        mapping[g_idx] = p_idx

    precision = len(mapping) / len(pred_components)
    recall = len(mapping) / len(gold_components)
    return precision, recall, mapping


def _component_retrieval_recall(
    gold_components: list[dict[str, Any]],
    retrieved_doc_pages: set[tuple[str, int]],
    fallback_doc: str,
) -> float:
    answerable = [g for g in gold_components if g.get("answerable", True) and g.get("gold_pages")]
    if not answerable:
        return 1.0
    hits = 0
    for gold in answerable:
        doc_name = str(gold.get("document") or fallback_doc)
        gpages = {int(p) for p in gold.get("gold_pages", [])}
        if any((doc_name, p) in retrieved_doc_pages for p in gpages):
            hits += 1
    return hits / len(answerable)


def _norm_status(item: dict[str, Any]) -> str:
    if item.get("expected_answer_status"):
        return str(item["expected_answer_status"])
    return "not_answerable" if item.get("type") == "unanswerable" else "supported"


def summarize_results(rows: list[EvalRow], *, claim_summary: dict[str, Any] | None = None) -> dict[str, Any]:
    answerable = [r for r in rows if r.expected_answer_status != "not_answerable" and r.gold_pages]
    unanswerable = [r for r in rows if r.expected_answer_status == "not_answerable"]
    partial_gold = [r for r in rows if r.expected_answer_status == "partial"]
    full_gold = [r for r in rows if r.expected_answer_status == "supported"]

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
    false_answer_rate = 1.0 - abstention_acc if unanswerable else 0.0
    false_abstains = (
        sum(1 for r in answerable if r.abstained) / len(answerable)
        if answerable
        else 0.0
    )

    comp_prec = sum(r.decomp_precision for r in rows) / len(rows) if rows else 0.0
    comp_rec = sum(r.decomp_recall for r in rows) / len(rows) if rows else 0.0
    comp_ret_rec = (
        sum(r.component_retrieval_recall for r in answerable) / len(answerable)
        if answerable
        else 0.0
    )
    ans_coverage = (
        sum(r.answer_coverage for r in rows) / len(rows)
        if rows
        else 0.0
    )
    partial_acc = (
        sum(1 for r in partial_gold if r.predicted_answer_status == "partial" and not r.predicted_fully_grounded)
        / len(partial_gold)
        if partial_gold
        else 0.0
    )
    # Fully grounded accuracy across full dataset (must trigger true for fully supported AND false otherwise).
    fully_grounded_correct = sum(
        1 for r in rows if bool(r.predicted_fully_grounded) == (r.expected_answer_status == "supported")
    )
    fully_grounded_acc = fully_grounded_correct / len(rows) if rows else 0.0
    full_recall = (
        sum(1 for r in full_gold if r.predicted_answer_status == "supported" and r.predicted_fully_grounded)
        / len(full_gold)
        if full_gold
        else 0.0
    )
    false_fully_grounded = sum(
        1 for r in rows if r.predicted_fully_grounded and r.expected_answer_status != "supported"
    )

    latencies = [r.latency_ms for r in rows]
    median_latency_ms = statistics.median(latencies) if latencies else 0.0
    costs = [r.cost_usd for r in rows if r.cost_usd is not None]
    mean_cost_usd = sum(costs) / len(costs) if costs else 0.0
    verify_cost_usd = sum(r.verification_cost_usd for r in rows)
    decomp_cost_usd = sum(r.decomposition_cost_usd for r in rows)

    by_type: dict[str, dict[str, Any]] = {}
    for qtype in sorted({r.qtype for r in rows}):
        subset = [r for r in rows if r.qtype == qtype]
        if qtype == "unanswerable":
            acc = sum(1 for r in subset if r.abstained) / len(subset)
            by_type[qtype] = {
                "count": len(subset),
                "abstention_accuracy": acc,
                "decomp_precision": sum(r.decomp_precision for r in subset) / len(subset),
                "decomp_recall": sum(r.decomp_recall for r in subset) / len(subset),
            }
        else:
            by_type[qtype] = {
                "count": len(subset),
                "hit_at_5": sum(hit_at_k(r.retrieved_pages, r.gold_pages, 5) for r in subset) / len(subset),
                "mrr": sum(reciprocal_rank(r.retrieved_pages, r.gold_pages) for r in subset) / len(subset),
                "comp_retrieval_recall": sum(r.component_retrieval_recall for r in subset) / len(subset),
                "answer_coverage": sum(r.answer_coverage for r in subset) / len(subset),
                "false_abstain_rate": sum(1 for r in subset if r.abstained) / len(subset),
            }

    baseline_rows = [r for r in rows if r.baseline]
    baseline_summary = None
    if baseline_rows and len(baseline_rows) < len(rows):
        b_ans = [r for r in baseline_rows if r.expected_answer_status != "not_answerable" and r.gold_pages]
        b_un = [r for r in baseline_rows if r.expected_answer_status == "not_answerable"]
        baseline_summary = {
            "count": len(baseline_rows),
            "hit_at_5": sum(hit_at_k(r.retrieved_pages, r.gold_pages, 5) for r in b_ans) / len(b_ans) if b_ans else 0.0,
            "mrr": sum(reciprocal_rank(r.retrieved_pages, r.gold_pages) for r in b_ans) / len(b_ans) if b_ans else 0.0,
            "abstention_accuracy": sum(1 for r in b_un if r.abstained) / len(b_un) if b_un else 0.0,
            "false_answer_rate": 1.0 - (sum(1 for r in b_un if r.abstained) / len(b_un)) if b_un else 0.0,
            "false_abstain_rate": sum(1 for r in b_ans if r.abstained) / len(b_ans) if b_ans else 0.0,
        }

    out = {
        "total_questions": len(rows),
        "answerable": len(answerable),
        "unanswerable": len(unanswerable),
        "partial_questions": len(partial_gold),
        "hit_at_5": hit5,
        "mrr": mrr,
        "citation_validity": citation_validity,
        "supported_claim_rate": supported_rate,
        "abstention_accuracy": abstention_acc,
        "false_answer_rate": false_answer_rate,
        "false_abstain_rate": false_abstains,
        "decomposition_precision": comp_prec,
        "decomposition_recall": comp_rec,
        "component_retrieval_recall": comp_ret_rec,
        "answer_coverage": ans_coverage,
        "partial_answer_accuracy": partial_acc,
        "fully_grounded_accuracy": fully_grounded_acc,
        "fully_grounded_recall": full_recall,
        "false_fully_grounded_count": false_fully_grounded,
        "median_latency_ms": median_latency_ms,
        "mean_cost_usd": mean_cost_usd,
        "verification_cost_usd": verify_cost_usd,
        "decomposition_cost_usd": decomp_cost_usd,
        "by_type": by_type,
        "baseline_frozen_30": baseline_summary,
    }
    if claim_summary is not None:
        out["claim_verification"] = claim_summary
    return out


def render_chart(metrics: dict[str, Any], out_path: Path, mode_label: str) -> None:
    """Render a Case File styled evaluation metrics bar chart PNG."""
    width, height = 960, 580
    bone = (239, 235, 224)
    paper = (255, 254, 250)
    ink = (17, 17, 17)
    muted = (85, 81, 74)
    evidence = (246, 226, 26)
    action = (45, 59, 255)

    img = Image.new("RGB", (width, height), bone)
    draw = ImageDraw.Draw(img)
    title_font = ImageFont.load_default(size=18)
    font = ImageFont.load_default(size=13)
    small_font = ImageFont.load_default(size=11)

    card = (28, 24, width - 36, height - 32)
    draw.rectangle((card[0] + 8, card[1] + 8, card[2] + 8, card[3] + 8), fill=ink)
    draw.rectangle(card, fill=paper, outline=ink, width=3)

    draw.rectangle((card[0], card[1], card[2], card[1] + 68), fill=ink)
    draw.rectangle((card[0] + 18, card[1] + 18, card[0] + 46, card[1] + 46), fill=evidence)
    draw.text((card[0] + 62, card[1] + 14), "RECTO EVALUATION REPORT (M6)", fill=bone, font=title_font)
    draw.text(
        (card[0] + 62, card[1] + 40),
        f"MODE: {mode_label.upper()}  |  QUESTIONS: {metrics['total_questions']}  |  "
        f"MEDIAN LATENCY: {metrics['median_latency_ms']:.1f} MS  |  "
        f"MEAN COST: ${metrics['mean_cost_usd']:.5f}",
        fill=evidence,
        font=small_font,
    )

    bars = [
        ("DECOMP PRECISION", metrics["decomposition_precision"], action),
        ("DECOMP RECALL", metrics["decomposition_recall"], action),
        ("COMP RETRIEVAL RECALL", metrics["component_retrieval_recall"], evidence),
        ("RETRIEVAL HIT@5", metrics["hit_at_5"], evidence),
        ("ABSTENTION ACCURACY", metrics["abstention_accuracy"], action),
        ("ANSWER COVERAGE", metrics["answer_coverage"], evidence),
        ("PARTIAL ACCURACY", metrics["partial_answer_accuracy"], action),
        ("SUPPORTED CLAIMS", metrics["supported_claim_rate"], evidence),
    ]

    bar_x = card[0] + 240
    bar_w = 540
    start_y = card[1] + 92
    row_h = 48

    for idx, (label, value, fill_color) in enumerate(bars):
        y = start_y + idx * row_h
        draw.text((card[0] + 24, y + 8), label, fill=ink, font=font)
        draw.rectangle((bar_x, y + 4, bar_x + bar_w, y + 30), fill=bone, outline=ink, width=2)
        fill_px = max(0, min(bar_w, round(bar_w * value)))
        if fill_px > 0:
            draw.rectangle((bar_x, y + 4, bar_x + fill_px, y + 30), fill=fill_color, outline=ink, width=2)
        draw.text((bar_x + bar_w + 18, y + 8), f"{value * 100:5.1f}%", fill=ink, font=font)

    draw.text(
        (card[0] + 24, card[3] - 28),
        f"ANSWERABLE: {metrics['answerable']}  |  UNANSWERABLE: {metrics['unanswerable']}  |  "
        f"FALSE ABSTAIN: {metrics['false_abstain_rate'] * 100:.1f}%  |  FALSE ANSWER: {metrics['false_answer_rate'] * 100:.1f}%",
        fill=muted,
        font=small_font,
    )
    img.save(out_path, format="PNG")


def format_report(metrics: dict[str, Any], mode_label: str, chart_name: str = "report.png") -> str:
    lines = [
        "# Recto Evaluation Report (M6)",
        "",
        f"- **Mode**: `{mode_label}`",
        f"- **Questions**: {metrics['total_questions']} ({metrics['answerable']} answerable/partial, {metrics['unanswerable']} unanswerable, {metrics['partial_questions']} partial-gold)",
        f"- **Decomposition precision / recall**: {metrics['decomposition_precision'] * 100:.1f}% / {metrics['decomposition_recall'] * 100:.1f}%",
        f"- **Component retrieval recall**: {metrics['component_retrieval_recall'] * 100:.1f}%",
        f"- **Retrieval Hit@5 / MRR**: {metrics['hit_at_5'] * 100:.1f}% / {metrics['mrr']:.3f}",
        f"- **Answer coverage**: {metrics['answer_coverage'] * 100:.1f}%",
        f"- **Abstention accuracy / False answer rate**: {metrics['abstention_accuracy'] * 100:.1f}% / {metrics['false_answer_rate'] * 100:.1f}%",
        f"- **False-abstain rate**: {metrics['false_abstain_rate'] * 100:.1f}%",
        f"- **Partial-answer accuracy**: {metrics['partial_answer_accuracy'] * 100:.1f}%",
        f"- **Fully grounded response accuracy**: {metrics['fully_grounded_accuracy'] * 100:.1f}% (false fully grounded: {metrics['false_fully_grounded_count']})",
        f"- **Citation validity rate**: {metrics['citation_validity'] * 100:.1f}%",
        f"- **Supported-claim rate**: {metrics['supported_claim_rate'] * 100:.1f}%",
        f"- **Median latency**: {metrics['median_latency_ms']:.1f} ms",
        f"- **Mean cost per query**: ${metrics['mean_cost_usd']:.6f} (verify: ${metrics['verification_cost_usd']:.6f}, decompose: ${metrics['decomposition_cost_usd']:.6f})",
    ]
    if "claim_verification" in metrics:
        cv = metrics["claim_verification"]
        lines.append(
            f"- **Independent Claim Set (`evals/claims.jsonl`, {cv['cases']} cases, `{cv['mode']}`)**: "
            f"accuracy {cv['accuracy'] * 100:.1f}% | false support {cv['false_support_rate'] * 100:.1f}% | false reject {cv['false_reject_rate'] * 100:.1f}%"
        )

    lines += [
        "",
        f"![Recto Evaluation Chart]({chart_name})",
        "",
    ]

    if metrics.get("baseline_frozen_30"):
        b = metrics["baseline_frozen_30"]
        lines += [
            "## Frozen Baseline Subset (M1 30 Questions)",
            "",
            f"- **Hit@5**: {b['hit_at_5'] * 100:.1f}% | **MRR**: {b['mrr']:.3f}",
            f"- **Abstention accuracy**: {b['abstention_accuracy'] * 100:.1f}% | **False answer rate**: {b['false_answer_rate'] * 100:.1f}% | **False-abstain rate**: {b['false_abstain_rate'] * 100:.1f}%",
            "",
        ]

    lines += [
        "## Breakdown by Question Type",
        "",
        "| Type | Count | Hit@5 | MRR | Comp Recall | Ans Coverage | Abstention Acc |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for qtype, stats in metrics["by_type"].items():
        if qtype == "unanswerable":
            lines.append(
                f"| `{qtype}` | {stats['count']} | — | — | — | — | {stats['abstention_accuracy'] * 100:.1f}% |"
            )
        else:
            lines.append(
                f"| `{qtype}` | {stats['count']} | {stats['hit_at_5'] * 100:.1f}% | {stats['mrr']:.3f} | "
                f"{stats['comp_retrieval_recall'] * 100:.1f}% | {stats['answer_coverage'] * 100:.1f}% | — |"
            )
    lines.append("")
    return "\n".join(lines)


def _ensure_all_eval_docs() -> dict[str, Path]:
    demo_dir = ROOT / "data" / "demo"
    expected_demo = {name: demo_dir / name for name in ("invoice.pdf", "msa.pdf", "report.pdf")}
    if not all(path.exists() for path in expected_demo.values()):
        from scripts.make_demo_docs import make_contract, make_invoice, make_report

        make_invoice()
        make_contract()
        make_report()
    corpus = build_m6_corpus()
    return {**expected_demo, **corpus}


def _load_and_parse_corpus(doc_paths: dict[str, Path]) -> dict[str, list[Chunk]]:
    parsed: dict[str, list[Chunk]] = {}
    for doc_name, path in doc_paths.items():
        pages = parse_pdf(str(path)) if doc_name.endswith(".pdf") else parse_txt(str(path))
        parsed[doc_name] = chunk_pages(pages)
    return parsed


def _retrieve_offline_component(
    *,
    component_id: str,
    comp_question: str,
    doc_pool_names: list[str],
    doc_chunks: dict[str, list[Chunk]],
    doc_vectors: dict[str, list[list[float]]],
    qvec: list[float],
    emb_kind: str,
) -> tuple[list[Retrieved], ComponentRetrievalResult]:
    """Run offline component-level retrieval & calibrated abstention over parsed chunks."""
    # Map local (doc_name, chunk_idx) pairs consistently to string IDs.
    candidates: list[tuple[str, str, int, Chunk, list[float]]] = []
    for doc_name in doc_pool_names:
        chunks = doc_chunks[doc_name]
        vecs = doc_vectors[doc_name]
        for idx, ch in enumerate(chunks):
            if _is_heading_only(ch.text):
                continue
            candidates.append((f"{doc_name}#{idx}", doc_name, idx, ch, vecs[idx]))

    vec_scored = sorted(
        ((uid, _cosine(qvec, vec)) for uid, _, _, _, vec in candidates),
        key=lambda item: -item[1],
    )[: settings.retrieve_k_vector]

    # Strict AND + relaxed OR lexical search across pool
    flat_chunks = [ch for _, _, _, ch, _ in candidates]
    flat_uids = [uid for uid, _, _, _, _ in candidates]
    strict_lex = _strict_lexical_rank(comp_question, flat_chunks)[: settings.retrieve_k_lexical]
    relaxed_lex = _lexical_rank(comp_question, flat_chunks)[: settings.retrieve_k_lexical]

    strict_ids = [flat_uids[idx] for idx, _ in strict_lex]
    lexical_rows: list[tuple[str, float, Chunk]] = [(flat_uids[idx], sc, flat_chunks[idx]) for idx, sc in strict_lex]
    seen_lex = set(strict_ids)
    for idx, sc in relaxed_lex:
        uid = flat_uids[idx]
        if uid not in seen_lex:
            lexical_rows.append((uid, sc, flat_chunks[idx]))
            seen_lex.add(uid)

    vector_ids = [uid for uid, _ in vec_scored]
    lexical_ids = [uid for uid, _, _ in lexical_rows]
    best_sim = vec_scored[0][1] if vec_scored else 0.0
    best_lex_sc = lexical_rows[0][1] if lexical_rows else 0.0

    top_lex_texts = [ch.text for _, _, ch in lexical_rows[: max(12, len(doc_pool_names) * 3)]]
    strong_lexical = _has_strong_lexical_match(comp_question, strict_ids, top_lex_texts)

    rankings = [lexical_ids] if emb_kind == "fake" else [vector_ids, lexical_ids]
    fused_limit = max(20, settings.rerank_top_n * 3 if len(doc_pool_names) > 1 else settings.rerank_top_n * 2)
    fused = reciprocal_rank_fusion(rankings)[:fused_limit]

    meta_map: dict[str, Retrieved] = {}
    vec_map: dict[str, list[float]] = {}
    sim_by_id = dict(vec_scored)
    lex_by_id = {uid: sc for uid, sc, _ in lexical_rows}
    for uid, doc_name, _idx, ch, vec in candidates:
        vec_map[uid] = vec
        meta_map[uid] = Retrieved(
            id=uid,
            document_id=doc_name,
            document_name=doc_name,
            text=ch.text,
            page_start=ch.page_start,
            page_end=ch.page_end,
            section_title=ch.section_title,
            bboxes=ch.bboxes,
            char_start=ch.char_start,
            char_end=ch.char_end,
            similarity=sim_by_id.get(uid, 0.0),
            lexical=uid in seen_lex,
            lexical_score=lex_by_id.get(uid, 0.0),
            component_ids=[component_id],
        )

    cand_texts = [(uid, meta_map[uid].text) for uid in fused if uid in meta_map]
    cov = _content_coverage(comp_question, [t for _, t in cand_texts[:12]])

    best_rr: float | None = None
    rr_backend = "none"
    target_n = settings.rerank_top_n
    if len(doc_pool_names) > 1:
        target_n = max(target_n, len(doc_pool_names) * 2)

    if settings.reranker == "local" and cand_texts:
        # Score asynchronously via threadpool inside async helper at caller if cross_encoder enabled
        scored_pairs = lexical_rerank_with_scores(comp_question, cand_texts, target_n)
        ranked = [cid for cid, _ in scored_pairs]
        rr_backend = "lexical_fallback"
        best_rr = max((s for _, s in scored_pairs), default=None)
    else:
        rr_map: dict[str, float] = {}
        if cand_texts:
            diag = lexical_rerank_with_scores(comp_question, cand_texts, len(cand_texts))
            rr_map = dict(diag)
            best_rr = max((s for _, s in diag), default=None)
            rr_backend = "lexical"
        rel_scores = blended_relevance_scores(
            fused,
            vec_map,
            qvec,
            rr_map,
            {uid: meta_map[uid].text for uid in fused if uid in meta_map},
        )
        ranked = mmr(fused, vec_map, qvec, target_n, relevance_scores=rel_scores)

    abstained, reason = evaluate_abstention(
        strict_lexical_hits=len(strict_ids),
        lexical_strong=strong_lexical,
        best_similarity=best_sim,
        embedding_provider=emb_kind,
        best_rerank_score=best_rr,
        rerank_backend=rr_backend,
        content_coverage=cov,
        query_token_count=len(_content_tokens(comp_question)),
    )

    if abstained or not ranked:
        return [], ComponentRetrievalResult(
            component_id=component_id,
            question=comp_question,
            abstained=True,
            abstain_reason=reason or "no matching passages",
            best_vector_score=best_sim,
            best_rerank_score=best_rr,
            rerank_backend=rr_backend,
            best_lexical_score=best_lex_sc,
            strict_lexical_hits=len(strict_ids),
            strong_lexical=strong_lexical,
            content_coverage=cov,
        )

    selected = [meta_map[uid] for uid in ranked[:target_n] if uid in meta_map]
    conflicts = detect_source_contradictions(selected, comp_question)
    return selected, ComponentRetrievalResult(
        component_id=component_id,
        question=comp_question,
        abstained=False,
        best_vector_score=best_sim,
        best_rerank_score=best_rr,
        rerank_backend=rr_backend,
        best_lexical_score=best_lex_sc,
        strict_lexical_hits=len(strict_ids),
        strong_lexical=strong_lexical,
        content_coverage=cov,
        contradictions=conflicts,
        chunk_ids=[c.id for c in selected],
        candidate_pages=ranked_unique_pages(selected),
    )


async def run_offline_eval(
    items: list[dict[str, Any]],
    *,
    use_configured_llm: bool = False,
    use_configured_embeddings: bool = False,
    _cached_corpus: tuple[dict[str, list[Chunk]], dict[str, list[list[float]]]] | None = None,
) -> tuple[list[EvalRow], str]:
    doc_paths = _ensure_all_eval_docs()
    emb_provider = (
        get_embedding_provider()
        if use_configured_embeddings
        else LocalEmbeddingProvider(dimension=settings.embedding_dim)
    )
    emb_kind = settings.embedding_provider if use_configured_embeddings else "local"
    llm_provider = get_llm_provider() if use_configured_llm else FakeLLMProvider()
    fast_provider = get_fast_llm_provider() if use_configured_llm else FakeLLMProvider()

    if _cached_corpus is not None:
        doc_chunks, doc_vectors = _cached_corpus
    else:
        doc_chunks = _load_and_parse_corpus(doc_paths)
        doc_vectors = {}
        for doc_name, chunks in doc_chunks.items():
            texts = [f"{doc_name} > {c.section_title or ''}\n{c.text}" for c in chunks]
            doc_vectors[doc_name] = await emb_provider.embed(texts)

    rows: list[EvalRow] = []
    for item in items:
        started = time.perf_counter()
        docs_in_scope: list[str] = list(item.get("documents") or [item["document"]])
        primary_doc = item["document"]
        expected_status = _norm_status(item)
        gold_components = item.get("expected_components") or [
            {"id": "c1", "keywords": [], "answerable": expected_status != "not_answerable", "document": primary_doc, "gold_pages": item.get("gold_pages", [])}
        ]

        decomposition = await decompose_question(
            item["question"],
            document_names=docs_in_scope,
            provider=fast_provider,
        )
        decomp_prec, decomp_rec, _ = _match_components(decomposition.components, gold_components)

        qvecs = await emb_provider.embed([c.question for c in decomposition.components])
        per_comp_chunks: list[tuple[str, list[Retrieved]]] = []
        comp_results: list[ComponentRetrievalResult] = []
        for comp, qvec in zip(decomposition.components, qvecs):
            pool = [d for d in comp.target_documents if d in doc_chunks] or docs_in_scope
            if settings.reranker == "local":
                # Keep reranker parity when CrossEncoder is installed.
                flat_chunks = [
                    (f"{d}#{idx}", ch.text)
                    for d in pool
                    for idx, ch in enumerate(doc_chunks[d])
                ]
                await rerank_candidates_with_scores(comp.question, flat_chunks[:20], settings.rerank_top_n)
            comp_chunks, comp_res = _retrieve_offline_component(
                component_id=comp.id,
                comp_question=comp.question,
                doc_pool_names=pool,
                doc_chunks=doc_chunks,
                doc_vectors=doc_vectors,
                qvec=qvec,
                emb_kind=emb_kind,
            )
            per_comp_chunks.append((comp.id, comp_chunks))
            comp_results.append(comp_res)

        max_chunks = max(settings.rerank_top_n, min(len(decomposition.components) * 4, settings.multi_part_max_chunks))
        if len(docs_in_scope) > 1:
            max_chunks = max(max_chunks, len(docs_in_scope) * 3)
        merged = _merge_component_pools(
            per_comp_chunks,
            max_chunks=max_chunks,
            max_tokens=settings.multi_part_context_tokens,
        )
        all_abstained = bool(comp_results) and all(c.abstained for c in comp_results)
        bundle = RetrievalBundle(
            chunks=[] if all_abstained else merged,
            abstained=all_abstained,
            best_vector_score=max((c.best_vector_score for c in comp_results), default=0.0),
            best_rerank_score=max((c.best_rerank_score for c in comp_results if c.best_rerank_score is not None), default=None),
            rerank_backend=comp_results[0].rerank_backend if comp_results else "none",
            contradictions=detect_source_contradictions(merged, item["question"]),
            components=comp_results,
        )

        retrieved_pages = ranked_unique_pages(bundle.chunks)
        ret_doc_pages = {
            (c.document_name, p)
            for c in bundle.chunks
            for p in range(c.page_start, c.page_end + 1)
        }
        comp_ret_rec = _component_retrieval_recall(gold_components, ret_doc_pages, primary_doc)

        if bundle.abstained:
            answer = "NOT FOUND IN THIS DOCUMENT"
            coverage = evaluate_coverage(
                decomposition=decomposition,
                bundle=bundle,
                chunks=[],
                answer=answer,
                checks=[],
                abstained_whole=True,
            )
            ans_cov = sum(1 for g, a in zip(gold_components, coverage.components) if (not g.get("answerable", True)) and a.status == "not_answerable") / max(len(gold_components), 1)
            rows.append(EvalRow(
                id=str(item.get("id") or ""),
                baseline=bool(item.get("baseline")),
                question=item["question"],
                document=primary_doc,
                qtype=item["type"],
                gold_pages=item["gold_pages"],
                retrieved_pages=[],
                abstained=True,
                valid_markers=0,
                total_markers=0,
                supported_claims=0,
                total_claims=0,
                latency_ms=(time.perf_counter() - started) * 1000,
                cost_usd=decomposition.cost_usd or 0.0,
                expected_answer_status=expected_status,
                predicted_answer_status=coverage.answer_status,
                expected_fully_grounded=expected_status == "supported",
                predicted_fully_grounded=coverage.fully_grounded,
                decomp_precision=decomp_prec,
                decomp_recall=decomp_rec,
                component_retrieval_recall=comp_ret_rec,
                answer_coverage=ans_cov,
                decomposition_cost_usd=decomposition.cost_usd or 0.0,
                best_vector_score=bundle.best_vector_score,
                best_rerank_score=bundle.best_rerank_score,
                retrieved_doc_pages=ret_doc_pages,
                comp_retrieval_signals=[c.as_dict() for c in comp_results],
            ))
            continue

        sources_text = "\n\n".join(
            f"[{idx}] (doc: {c.document_name}, page: {c.page_start})\n{c.text}"
            for idx, c in enumerate(bundle.chunks, start=1)
        )
        comp_guidance = build_component_prompt_instructions(decomposition, bundle, bundle.chunks)
        prompt = (
            f"SOURCES:\n{sources_text}\n\n"
            + (f"{comp_guidance}\n\n" if comp_guidance else "")
            + f"QUESTION:\n{item['question']}"
        )
        sys_prompt = EVAL_SYSTEM_PROMPT
        if decomposition.is_multi_part:
            sys_prompt += (
                " Address every component in QUESTION COMPONENTS explicitly; if a component has "
                "NO RELEVANT EVIDENCE FOUND or sources do not answer it, state plainly that it is not stated."
            )
        answer = ""
        gen_failed = False
        for attempt in range(2):
            try:
                answer = await asyncio.wait_for(
                    llm_provider.complete_text([
                        {"role": "system", "content": sys_prompt},
                        {"role": "user", "content": prompt},
                    ], temperature=0.0),
                    timeout=75.0,
                )
                gen_failed = False
                break
            except Exception as exc:
                gen_failed = True
                if attempt == 0 and use_configured_llm:
                    await asyncio.sleep(1.0)
                    continue
                answer = f"GENERATION FAILED: {type(exc).__name__}"

        all_markers = [int(m) for m in MARKER_RE.findall(answer)]
        valid = set(parse_markers(answer, len(bundle.chunks)))
        valid_count = sum(1 for m in all_markers if m in valid)
        checks = verify_claims(
            answer,
            {i + 1: c.text for i, c in enumerate(bundle.chunks)},
            valid,
        )
        v_cost = 0.0
        v_fails = 0
        if use_configured_llm and settings.verify_mode == "hybrid" and checks and not gen_failed:
            v_run = await apply_entailment(checks, provider=fast_provider)
            v_cost = float(v_run.cost_usd or 0.0)
            v_fails = v_run.failures

        coverage = evaluate_coverage(
            decomposition=decomposition,
            bundle=bundle,
            chunks=bundle.chunks,
            answer=answer,
            checks=checks,
            abstained_whole=False,
        )
        _, _, gold_map = _match_components(coverage.components, gold_components)
        covered_ok = 0
        for g_idx, g in enumerate(gold_components):
            p_idx = gold_map.get(g_idx)
            if p_idx is None:
                continue
            pred_status = coverage.components[p_idx].status
            if g.get("answerable", True):
                if pred_status in {"supported", "partial"}:
                    covered_ok += 1
            elif pred_status == "not_answerable":
                covered_ok += 1
        ans_cov = covered_ok / max(len(gold_components), 1)

        model_name = "fake" if llm_provider.name == "fake" else settings.llm_model_chat
        chat_cost = float(compute_cost(model_name, count_tokens(prompt), count_tokens(answer)) or 0.0)
        d_cost = float(decomposition.cost_usd or 0.0)

        rows.append(EvalRow(
            id=str(item.get("id") or ""),
            baseline=bool(item.get("baseline")),
            question=item["question"],
            document=primary_doc,
            qtype=item["type"],
            gold_pages=item["gold_pages"],
            retrieved_pages=retrieved_pages,
            abstained=False,
            valid_markers=valid_count,
            total_markers=len(all_markers),
            supported_claims=coverage.grounding["supported"],
            total_claims=coverage.grounding["total"],
            latency_ms=(time.perf_counter() - started) * 1000,
            cost_usd=chat_cost + v_cost + d_cost,
            expected_answer_status=expected_status,
            predicted_answer_status="failed" if gen_failed else coverage.answer_status,
            expected_fully_grounded=expected_status == "supported",
            predicted_fully_grounded=coverage.fully_grounded,
            decomp_precision=decomp_prec,
            decomp_recall=decomp_rec,
            component_retrieval_recall=comp_ret_rec,
            answer_coverage=ans_cov,
            partial_claims=coverage.grounding["partial"],
            unsupported_claims=coverage.grounding["unsupported"],
            verification_failures=v_fails,
            verification_cost_usd=v_cost,
            decomposition_cost_usd=d_cost,
            best_vector_score=bundle.best_vector_score,
            best_rerank_score=bundle.best_rerank_score,
            contradiction_count=len(bundle.contradictions),
            retrieved_doc_pages=ret_doc_pages,
            comp_retrieval_signals=[c.as_dict() for c in comp_results],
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
    doc_paths = _ensure_all_eval_docs()
    async with httpx.AsyncClient(timeout=120.0) as client:
        if not token:
            auth_res = await client.post(f"{api}/auth/guest")
            auth_res.raise_for_status()
            token = auth_res.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        docs_res = await client.get(f"{api}/documents", headers=headers)
        docs_res.raise_for_status()
        doc_map = {d["name"]: d for d in docs_res.json() if not d.get("is_demo")}
        served_name = {name: _eval_document_name(name, path) for name, path in doc_paths.items()}
        already_ingested = [n for n in served_name.values() if n in doc_map]

        for name, path in doc_paths.items():
            upload_name = served_name[name]
            if upload_name in doc_map:
                continue
            mime = "application/pdf" if name.endswith(".pdf") else "text/plain"
            with path.open("rb") as f:
                up = await client.post(
                    f"{api}/documents",
                    headers=headers,
                    files={"files": (upload_name, f, mime)},
                )
                up.raise_for_status()
                doc_map[upload_name] = up.json()[0]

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
                    raise RuntimeError(f"Eval document {name} failed ingestion: {detail.json().get('error')}")
                await asyncio.sleep(1.0)
            else:
                raise RuntimeError(f"Eval document {name} did not finish ingesting")

        id_to_canonical = {doc_map[served_name[k]]["id"]: k for k in doc_paths}
        rows: list[EvalRow] = []
        for item in items:
            docs_in_scope = list(item.get("documents") or [item["document"]])
            doc_ids = [doc_map[served_name[d]]["id"] for d in docs_in_scope]
            primary_doc = item["document"]
            expected_status = _norm_status(item)
            gold_components = item.get("expected_components") or [
                {"id": "c1", "keywords": [], "answerable": expected_status != "not_answerable", "document": primary_doc, "gold_pages": item.get("gold_pages", [])}
            ]

            started = time.perf_counter()
            events: dict[str, Any] = {
                "tokens": [],
                "sources": [],
                "citations": [],
                "grounding": {},
                "components": [],
                "answer_status": "supported",
                "fully_grounded": False,
                "contradictions": [],
                "usage": {},
                "done": {},
            }
            async with client.stream(
                "POST",
                f"{api}/chat",
                headers=headers,
                json={"document_ids": doc_ids, "question": item["question"]},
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
                            events["components"] = payload.get("components", [])
                            events["answer_status"] = payload.get("answer_status", "supported")
                            events["fully_grounded"] = bool(payload.get("fully_grounded", False))
                            events["contradictions"] = payload.get("contradictions", [])
                        elif current_event == "usage":
                            events["usage"] = payload
                        elif current_event == "done":
                            events["done"] = payload

            answer_text = "".join(events["tokens"])
            retrieved_pages: list[int] = []
            ret_doc_pages: set[tuple[str, int]] = set()
            for src in events["sources"]:
                p = int(src.get("page", 0))
                cname = id_to_canonical.get(src.get("document_id", ""), primary_doc)
                if p:
                    ret_doc_pages.add((cname, p))
                    if p not in retrieved_pages:
                        retrieved_pages.append(p)

            all_markers = [int(m) for m in MARKER_RE.findall(answer_text)]
            valid_set = set(parse_markers(answer_text, len(events["sources"])))
            valid_count = sum(1 for m in all_markers if m in valid_set)
            gr = events["grounding"] or {"supported": 0, "total": 0}
            usage = events["usage"] or {}
            abstained = bool(events["done"].get("abstained")) or "NOT FOUND IN THIS DOCUMENT" in answer_text.upper()

            @dataclass
            class _ProxyComp:
                question: str
                source_span: str
                constraints: list[str]
                target_documents: list[str]
                status: str

            api_comps = [
                _ProxyComp(
                    question=c.get("question", ""),
                    source_span=c.get("question", ""),
                    constraints=c.get("constraints", []),
                    target_documents=c.get("target_documents", []),
                    status=c.get("status", "not_answerable"),
                )
                for c in events["components"]
            ]
            d_prec, d_rec, gold_map = _match_components(api_comps, gold_components)
            comp_ret_rec = _component_retrieval_recall(gold_components, ret_doc_pages, primary_doc)
            covered_ok = 0
            for g_idx, g in enumerate(gold_components):
                p_idx = gold_map.get(g_idx)
                if p_idx is None:
                    continue
                st = api_comps[p_idx].status
                if g.get("answerable", True):
                    if st in {"supported", "partial"}:
                        covered_ok += 1
                elif st == "not_answerable":
                    covered_ok += 1
            ans_cov = covered_ok / max(len(gold_components), 1)
            ver = usage.get("verification") or {}
            dec = usage.get("decomposition") or {}
            abst = usage.get("abstention") or {}

            rows.append(EvalRow(
                id=str(item.get("id") or ""),
                baseline=bool(item.get("baseline")),
                question=item["question"],
                document=primary_doc,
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
                expected_answer_status=expected_status,
                predicted_answer_status=str(events["answer_status"]),
                expected_fully_grounded=expected_status == "supported",
                predicted_fully_grounded=bool(events["fully_grounded"]),
                decomp_precision=d_prec,
                decomp_recall=d_rec,
                component_retrieval_recall=comp_ret_rec,
                answer_coverage=ans_cov,
                partial_claims=int(gr.get("partial", 0)),
                unsupported_claims=int(gr.get("unsupported", 0)),
                verification_failures=int(ver.get("failures", 0)),
                verification_cost_usd=float(ver.get("cost_usd") or 0.0),
                decomposition_cost_usd=float(dec.get("cost_usd") or 0.0),
                best_vector_score=float(abst.get("best_vector_score") or 0.0),
                best_rerank_score=abst.get("best_rerank_score"),
                contradiction_count=len(events["contradictions"]),
                retrieved_doc_pages=ret_doc_pages,
            ))
    return rows, f"api ({api})"


async def run_calibration_sweep(items: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Sweep local_min_similarity and rerank_lexical_min_score over the labelled eval set."""
    doc_paths = _ensure_all_eval_docs()
    emb_provider = LocalEmbeddingProvider(dimension=settings.embedding_dim)
    doc_chunks = _load_and_parse_corpus(doc_paths)
    doc_vectors: dict[str, list[list[float]]] = {}
    for doc_name, chunks in doc_chunks.items():
        texts = [f"{doc_name} > {c.section_title or ''}\n{c.text}" for c in chunks]
        doc_vectors[doc_name] = await emb_provider.embed(texts)

    orig_sim = settings.local_min_similarity
    orig_rr = settings.rerank_lexical_min_score
    results: list[dict[str, Any]] = []
    try:
        for sim_floor, rr_floor in itertools.product(
            [0.04, 0.08, 0.12, 0.15, 0.18],
            [0.00, 0.14, 0.18, 0.22, 0.28],
        ):
            settings.local_min_similarity = sim_floor
            settings.rerank_lexical_min_score = rr_floor
            rows, _ = await run_offline_eval(items, _cached_corpus=(doc_chunks, doc_vectors))
            m = summarize_results(rows)
            results.append({
                "local_min_similarity": sim_floor,
                "rerank_lexical_min_score": rr_floor,
                "abstention_accuracy": round(m["abstention_accuracy"], 4),
                "false_answer_rate": round(m["false_answer_rate"], 4),
                "false_abstain_rate": round(m["false_abstain_rate"], 4),
                "hit_at_5": round(m["hit_at_5"], 4),
                "answer_coverage": round(m["answer_coverage"], 4),
                "partial_answer_accuracy": round(m["partial_answer_accuracy"], 4),
            })
    finally:
        settings.local_min_similarity = orig_sim
        settings.rerank_lexical_min_score = orig_rr
    return results


async def run_claim_probe_summary(*, hybrid: bool) -> dict[str, Any]:
    from evals.run_claim_evals import evaluate, load_cases

    cases = load_cases()
    mode = "hybrid" if hybrid else "lexical"
    rep = await evaluate(mode, cases)
    return {
        "mode": mode,
        "cases": len(rep.rows),
        "accuracy": round(rep.accuracy, 4),
        "false_support_rate": round(len(rep.false_support) / max(len(rep.rows), 1), 4),
        "false_reject_rate": round(len(rep.false_reject) / max(len(rep.rows), 1), 4),
        "errors": len(rep.errors),
        "calls": rep.run.calls if rep.run else 0,
        "latency_ms": rep.run.latency_ms if rep.run else round(rep.wall_ms),
        "cost_usd": rep.run.cost_usd if rep.run else 0.0,
        "by_category": rep.by_category(),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run Recto evaluation suite.")
    parser.add_argument("--mode", choices=["offline", "api"], default="offline")
    parser.add_argument("--base-url", default="http://127.0.0.1:8000/api/v1")
    parser.add_argument("--token", default=os.environ.get("RECTO_TOKEN"))
    parser.add_argument("--limit", type=int, default=0, help="Optional cap on number of eval questions.")
    parser.add_argument("--stratified", type=int, default=0, help="Select up to N questions evenly across question types.")
    parser.add_argument("--out-stem", default="report", help="Output filename stem inside evals/ (default: report).")
    parser.add_argument("--with-llm", action="store_true", help="Use configured LLM_PROVIDER in offline mode.")
    parser.add_argument(
        "--with-embeddings",
        action="store_true",
        help="Use configured EMBEDDING_PROVIDER in offline mode.",
    )
    parser.add_argument("--calibrate", action="store_true", help="Run threshold sweep over labelled set.")
    parser.add_argument("--tag", choices=["all", "baseline", "m6"], default="all")
    args = parser.parse_args(argv)

    items = load_dataset()
    if args.tag == "baseline":
        items = [it for it in items if it.get("baseline")]
    elif args.tag == "m6":
        items = [it for it in items if not it.get("baseline")]
    if args.stratified > 0:
        by_type: dict[str, list[dict[str, Any]]] = {}
        for it in items:
            by_type.setdefault(str(it.get("type") or "other"), []).append(it)
        picked: list[dict[str, Any]] = []
        depth = 0
        while len(picked) < args.stratified:
            added = False
            for tname in sorted(by_type):
                bucket = by_type[tname]
                if depth < len(bucket):
                    picked.append(bucket[depth])
                    added = True
                    if len(picked) >= args.stratified:
                        break
            if not added:
                break
            depth += 1
        items = picked
    if args.limit > 0:
        items = items[: args.limit]

    if args.calibrate:
        sweep = asyncio.run(run_calibration_sweep(items))
        print(json.dumps(sweep, indent=2))
        return 0

    if args.mode == "api":
        rows, mode_label = asyncio.run(run_api_eval(items, args.base_url, args.token))
        claim_summary = asyncio.run(run_claim_probe_summary(hybrid=True))
    else:
        rows, mode_label = asyncio.run(
            run_offline_eval(
                items,
                use_configured_llm=args.with_llm,
                use_configured_embeddings=args.with_embeddings,
            )
        )
        claim_summary = asyncio.run(run_claim_probe_summary(hybrid=args.with_llm))

    stem = args.out_stem or "report"
    chart_path = HERE / f"{stem}.png"
    report_path = HERE / f"{stem}.md"
    json_path = HERE / f"{stem}.json"

    metrics = summarize_results(rows, claim_summary=claim_summary)
    render_chart(metrics, chart_path, mode_label)
    report = format_report(metrics, mode_label, chart_name=chart_path.name)
    report_path.write_text(report)
    json_path.write_text(json.dumps({"mode": mode_label, "metrics": metrics}, indent=2))
    print(report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
