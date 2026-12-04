from __future__ import annotations

import hashlib
import json
import logging
import time
from typing import Literal
from uuid import uuid4

from app.db import get_db
from app.deps import get_current_user
from app.models import DocPage, Document, Summary, UsageLedger
from app.providers.llm import get_llm_provider
from app.providers.llm.base import format_llm_error
from app.services.budget import compute_cost, enforce_cap
from app.services.cache import get_json as cache_get_json
from app.services.cache import set_json as cache_set_json
from app.services.model_config import active_chat_model, user_llm_context
from app.services.pdf_export import build_summary_markdown, build_summary_pdf
from app.services.summarize import (
    PROMPT_VERSION,
    SummaryResult,
    summarize_document_with_usage,
    summarize_multi_documents_with_usage,
)
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response
from pydantic import BaseModel, Field
from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter(tags=["summaries"])
logger = logging.getLogger(__name__)


class SummaryIn(BaseModel):
    refresh: bool = False


class MultiSummaryIn(BaseModel):
    document_ids: list[str] = Field(..., min_length=1, max_length=30)
    title: str | None = Field(default=None, max_length=200)
    refresh: bool = False


def _multi_summary_cache_key(
    user_id: str, docs: list[Document], model: str, label: str
) -> str:
    """Cache key for a project summary: same owner, same files (and versions), same model and title."""
    fingerprint = sorted(
        (
            {
                "id": d.id,
                "pages": d.page_count,
                "chunks": d.chunk_count,
                "status": d.status,
            }
            for d in docs
        ),
        key=lambda item: item["id"],
    )
    payload = json.dumps(
        {
            "docs": fingerprint,
            "model": model,
            "prompt_version": PROMPT_VERSION,
            "title": label,
        },
        sort_keys=True,
    )
    digest = hashlib.sha256(payload.encode()).hexdigest()[:32]
    return f"msum:{user_id}:{digest}"


class MultiSummaryExportIn(BaseModel):
    title: str = Field(default="Project Summary", max_length=200)
    model: str = Field(default="unknown", max_length=120)
    format: Literal["md", "pdf"] = "md"
    result: dict


@router.post("/documents/{document_id}/summarize")
async def summarize(
    document_id: str,
    body: SummaryIn,
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Document).where(Document.id == document_id))
    doc = result.scalar_one_or_none()
    if not doc or (doc.user_id != user_id and not doc.is_demo):
        raise HTTPException(status_code=404, detail="Document not found")

    async with user_llm_context(db, user_id):
        provider = get_llm_provider()
        model = "fake" if provider.name == "fake" else active_chat_model()
        existing = (
            await db.execute(
                select(Summary).where(
                    Summary.document_id == document_id,
                    Summary.model == model,
                    Summary.prompt_version == PROMPT_VERSION,
                )
            )
        ).scalar_one_or_none()
        if existing and not body.refresh:
            return {
                "document_id": document_id,
                "model": model,
                "prompt_version": PROMPT_VERSION,
                "result": existing.result,
                "usage": existing.usage,
                "cached": True,
            }

        await enforce_cap(db, user_id)
        pages = (
            await db.execute(
                select(DocPage).where(DocPage.document_id == document_id).order_by(DocPage.page_no)
            )
        ).scalars().all()
        try:
            data, prompt_tokens, completion_tokens = await summarize_document_with_usage(
                doc.name, [p.text for p in pages], provider=provider
            )
            model = "fake" if provider.name == "fake" else getattr(provider, "active_model", model)
        except TimeoutError as exc:
            raise HTTPException(
                status_code=504,
                detail="Summary timed out. Try again or switch model in SETTINGS.",
            ) from exc
        except HTTPException:
            raise
        except Exception as exc:
            logger.exception("summarize_failed exc=%s", type(exc).__name__)
            raise HTTPException(
                status_code=502,
                detail=format_llm_error(exc, "Summary"),
            ) from exc
        cost = compute_cost(model, prompt_tokens, completion_tokens)
        usage = {
            "model": model,
            "prompt_tokens": prompt_tokens,
            "completion_tokens": completion_tokens,
            "cost_usd": cost,
        }

        if existing is not None:
            existing.result = data
            existing.usage = usage
        else:
            db.add(
                Summary(
                    id=uuid4().hex,
                    document_id=document_id,
                    model=model,
                    prompt_version=PROMPT_VERSION,
                    result=data,
                    usage=usage,
                )
            )
        db.add(
            UsageLedger(
                id=uuid4().hex,
                user_id=user_id,
                kind="summary",
                model=model,
                prompt_tokens=prompt_tokens,
                completion_tokens=completion_tokens,
                cost_usd=cost,
            )
        )
        await db.commit()
        return {
            "document_id": document_id,
            "model": model,
            "prompt_version": PROMPT_VERSION,
            "result": data,
            "usage": usage,
            "cached": False,
        }


@router.get("/documents/{document_id}/summarize/export")
async def export_summary(
    document_id: str,
    format: str = "pdf",
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if format not in {"pdf", "md"}:
        raise HTTPException(status_code=400, detail="Unsupported export format; use format=pdf or format=md")
    result = await db.execute(select(Document).where(Document.id == document_id))
    doc = result.scalar_one_or_none()
    if not doc or (doc.user_id != user_id and not doc.is_demo):
        raise HTTPException(status_code=404, detail="Document not found")

    async with user_llm_context(db, user_id):
        provider = get_llm_provider()
        preferred_model = "fake" if provider.name == "fake" else active_chat_model()
    summary = (
        await db.execute(
            select(Summary).where(
                Summary.document_id == document_id,
                Summary.model == preferred_model,
                Summary.prompt_version == PROMPT_VERSION,
            )
        )
    ).scalar_one_or_none()
    if summary is None:
        summary = (
            await db.execute(
                select(Summary)
                .where(Summary.document_id == document_id)
                .order_by(desc(Summary.created_at))
                .limit(1)
            )
        ).scalar_one_or_none()
    if summary is None:
        raise HTTPException(status_code=404, detail="Generate a summary before exporting")

    if format == "md":
        md = build_summary_markdown(
            document_name=doc.name, model=summary.model, result=summary.result
        )
        return Response(
            md,
            media_type="text/markdown",
            headers={"Content-Disposition": f'attachment; filename="summary-{document_id[:8]}.md"'},
        )
    pdf_bytes = build_summary_pdf(
        document_name=doc.name, model=summary.model, result=summary.result
    )
    return Response(
        pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="summary-{document_id[:8]}.pdf"'},
    )


@router.post("/summaries/multi")
async def summarize_multiple(
    body: MultiSummaryIn,
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    unique_ids = list(dict.fromkeys(body.document_ids))
    doc_rows = (
        await db.execute(
            select(Document).where(
                Document.id.in_(unique_ids),
                (Document.user_id == user_id) | (Document.is_demo.is_(True)),
            )
        )
    ).scalars().all()
    by_id = {d.id: d for d in doc_rows}
    if len(by_id) != len(unique_ids):
        raise HTTPException(status_code=404, detail="Document not found")

    docs = [by_id[did] for did in unique_ids if by_id[did].status == "ready"]
    if not docs:
        raise HTTPException(status_code=400, detail="No ready documents to summarize")

    label = (body.title or "").strip() or (
        f"{len(docs)} documents ({', '.join(d.name for d in docs[:3])})"
    )
    started = time.monotonic()

    async with user_llm_context(db, user_id):
        provider = get_llm_provider()
        model = "fake" if provider.name == "fake" else active_chat_model()
        cache_key = _multi_summary_cache_key(user_id, docs, model, label)
        if not body.refresh:
            cached = await cache_get_json(cache_key)
            if isinstance(cached, dict) and cached.get("result"):
                return {
                    **cached,
                    "document_ids": [d.id for d in docs],
                    "title": label,
                    "cached": True,
                }

        await enforce_cap(db, user_id)

        page_rows = (
            await db.execute(
                select(DocPage)
                .where(DocPage.document_id.in_([d.id for d in docs]))
                .order_by(DocPage.document_id, DocPage.page_no)
            )
        ).scalars().all()
        pages_by_doc: dict[str, list[tuple[int, str]]] = {}
        for p in page_rows:
            pages_by_doc.setdefault(p.document_id, []).append((int(p.page_no), p.text or ""))

        docs_with_pages = [(d.name, pages_by_doc.get(d.id, [])) for d in docs]
        try:
            result, prompt_tok, comp_tok = await summarize_multi_documents_with_usage(
                docs_with_pages, label, provider=provider
            )
        except TimeoutError as exc:
            raise HTTPException(
                status_code=504,
                detail="Summary generation timed out. Try again or switch model in SETTINGS.",
            ) from exc
        except Exception as exc:
            logger.exception("multi_summary_failed exc=%s", type(exc).__name__)
            raise HTTPException(
                status_code=502,
                detail=format_llm_error(exc, "Summary"),
            ) from exc
        model = "fake" if provider.name == "fake" else getattr(provider, "active_model", model)

    cost = compute_cost(model, prompt_tok, comp_tok)
    db.add(
        UsageLedger(
            id=str(uuid4()),
            user_id=user_id,
            kind="summary",
            model=model,
            prompt_tokens=prompt_tok,
            completion_tokens=comp_tok,
            cost_usd=cost,
        )
    )
    await db.commit()

    payload = {
        "document_ids": [d.id for d in docs],
        "title": label,
        "model": model,
        "prompt_version": PROMPT_VERSION,
        "result": result,
        "usage": {
            "prompt_tokens": prompt_tok,
            "completion_tokens": comp_tok,
            "tokens": prompt_tok + comp_tok,
            "cost_usd": cost,
            "latency_ms": int((time.monotonic() - started) * 1000),
        },
    }
    await cache_set_json(cache_key, payload)
    return {**payload, "cached": False}


@router.post("/summaries/multi/export")
async def export_multi_summary(
    body: MultiSummaryExportIn,
    _user_id: str = Depends(get_current_user),
):
    clean = SummaryResult.model_validate(body.result).model_dump()
    if body.format == "md":
        md = build_summary_markdown(document_name=body.title, model=body.model, result=clean)
        return Response(
            md,
            media_type="text/markdown",
            headers={"Content-Disposition": 'attachment; filename="project-summary.md"'},
        )
    pdf_bytes = build_summary_pdf(document_name=body.title, model=body.model, result=clean)
    return Response(
        pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": 'attachment; filename="project-summary.pdf"'},
    )
