from __future__ import annotations

import logging
from uuid import uuid4

from app.db import get_db
from app.deps import get_current_user
from app.models import DocPage, Document, Summary, UsageLedger
from app.providers.llm import get_llm_provider
from app.providers.llm.base import format_llm_error
from app.services.budget import compute_cost, enforce_cap
from app.services.model_config import active_chat_model, user_llm_context
from app.services.pdf_export import build_summary_markdown, build_summary_pdf
from app.services.summarize import PROMPT_VERSION, summarize_document_with_usage
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response
from pydantic import BaseModel
from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter(tags=["summaries"])
logger = logging.getLogger(__name__)


class SummaryIn(BaseModel):
    refresh: bool = False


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
