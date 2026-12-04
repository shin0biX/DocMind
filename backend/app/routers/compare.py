from __future__ import annotations

import logging
import time
from typing import Literal
from uuid import uuid4

from app.db import get_db
from app.deps import get_current_user
from app.models import Chunk, DocPage, Document, UsageLedger
from app.providers.llm import get_llm_provider
from app.providers.llm.base import format_llm_error
from app.services.budget import compute_cost, enforce_cap
from app.services.compare import run_cross_doc_compare
from app.services.model_config import active_chat_model, user_llm_context
from app.services.pdf_export import build_compare_markdown, build_compare_pdf
from app.services.retrieval import Retrieved, retrieve
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter(tags=["compare"])
logger = logging.getLogger(__name__)


class CompareIn(BaseModel):
    document_ids: list[str] = Field(..., min_length=2, max_length=10)
    topic: str = Field(default="", max_length=400)


class CompareExportIn(BaseModel):
    doc_a: dict = Field(default_factory=dict)
    doc_b: dict = Field(default_factory=dict)
    topic: str = Field(default="", max_length=400)
    summary: str = ""
    counts: dict[str, int] = Field(default_factory=dict)
    comparisons: list[dict] = Field(default_factory=list)
    format: Literal["md", "pdf"] = "md"


async def _load_excerpts(
    db: AsyncSession,
    user_id: str,
    doc: Document,
    query: str,
    chunks: list[Chunk],
) -> list[Retrieved | Chunk]:
    found = await retrieve(db, user_id, [doc.id], query)
    if found:
        return list(found)
    return list(chunks[:6])


@router.post("/compare")
async def compare_documents(
    body: CompareIn,
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    unique_ids = list(dict.fromkeys(body.document_ids))
    if len(unique_ids) < 2:
        raise HTTPException(status_code=400, detail="Select at least two distinct documents to compare")

    doc_rows = (
        await db.execute(
            select(Document).where(
                Document.id.in_(unique_ids[:2]),
                (Document.user_id == user_id) | (Document.is_demo.is_(True)),
            )
        )
    ).scalars().all()
    by_id = {d.id: d for d in doc_rows}
    if unique_ids[0] not in by_id or unique_ids[1] not in by_id:
        raise HTTPException(status_code=404, detail="Document not found")

    doc_a = by_id[unique_ids[0]]
    doc_b = by_id[unique_ids[1]]
    if doc_a.status != "ready" or doc_b.status != "ready":
        raise HTTPException(status_code=400, detail="Both documents must be ready before comparing")

    await enforce_cap(db, user_id)

    pages_a = (
        await db.execute(select(DocPage).where(DocPage.document_id == doc_a.id).order_by(DocPage.page_no))
    ).scalars().all()
    pages_b = (
        await db.execute(select(DocPage).where(DocPage.document_id == doc_b.id).order_by(DocPage.page_no))
    ).scalars().all()
    chunks_a = (
        await db.execute(select(Chunk).where(Chunk.document_id == doc_a.id).order_by(Chunk.ordinal))
    ).scalars().all()
    chunks_b = (
        await db.execute(select(Chunk).where(Chunk.document_id == doc_b.id).order_by(Chunk.ordinal))
    ).scalars().all()

    started = time.monotonic()
    query = body.topic.strip() or "key terms obligations metrics dates pricing limits"

    async with user_llm_context(db, user_id):
        provider = get_llm_provider()
        model = "fake" if provider.name == "fake" else active_chat_model()
        excerpts_a = await _load_excerpts(db, user_id, doc_a, query, chunks_a)
        excerpts_b = await _load_excerpts(db, user_id, doc_b, query, chunks_b)
        try:
            result = await run_cross_doc_compare(
                provider,
                doc_a_id=doc_a.id,
                doc_a_name=doc_a.name,
                pages_a=pages_a,
                chunks_a=chunks_a,
                excerpts_a=excerpts_a,
                doc_b_id=doc_b.id,
                doc_b_name=doc_b.name,
                pages_b=pages_b,
                chunks_b=chunks_b,
                excerpts_b=excerpts_b,
                topic=body.topic,
            )
        except TimeoutError as exc:
            raise HTTPException(
                status_code=504,
                detail="Comparison timed out. Try again or switch model in SETTINGS.",
            ) from exc
        except HTTPException:
            raise
        except Exception as exc:
            logger.exception("compare_failed exc=%s", type(exc).__name__)
            raise HTTPException(
                status_code=502,
                detail=format_llm_error(exc, "Comparison"),
            ) from exc
        model = "fake" if provider.name == "fake" else getattr(provider, "active_model", model)

    prompt_tokens = int(result["prompt_tokens"])
    completion_tokens = int(result["completion_tokens"])
    cost = compute_cost(model, prompt_tokens, completion_tokens)
    db.add(
        UsageLedger(
            id=str(uuid4()),
            user_id=user_id,
            kind="compare",
            model=model,
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
            cost_usd=cost,
        )
    )
    await db.commit()

    return {
        "doc_a": {"id": doc_a.id, "name": doc_a.name, "page_count": doc_a.page_count},
        "doc_b": {"id": doc_b.id, "name": doc_b.name, "page_count": doc_b.page_count},
        "topic": body.topic.strip(),
        "summary": result["summary"],
        "counts": result["counts"],
        "comparisons": result["comparisons"],
        "usage": {
            "model": model,
            "tokens": prompt_tokens + completion_tokens,
            "cost_usd": cost,
            "latency_ms": int((time.monotonic() - started) * 1000),
        },
    }


@router.post("/compare/export")
async def export_compare(body: CompareExportIn, _user_id: str = Depends(get_current_user)):
    """Export an already-generated comparison report as Markdown or PDF."""
    payload = {
        "doc_a": body.doc_a,
        "doc_b": body.doc_b,
        "topic": body.topic,
        "summary": body.summary,
        "counts": body.counts,
        "comparisons": body.comparisons,
    }
    if body.format == "md":
        md = build_compare_markdown(**payload)
        return Response(
            md,
            media_type="text/markdown",
            headers={"Content-Disposition": 'attachment; filename="docmind-comparison.md"'},
        )
    pdf_bytes = build_compare_pdf(**payload)
    return Response(
        pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": 'attachment; filename="docmind-comparison.pdf"'},
    )
