from __future__ import annotations

from uuid import uuid4

from app.config import settings
from app.db import get_db
from app.deps import get_current_user
from app.models import DocPage, Document, Summary, UsageLedger
from app.providers.llm import get_llm_provider
from app.services.budget import compute_cost, enforce_cap
from app.services.summarize import PROMPT_VERSION, summarize_document_with_usage
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter(tags=["summaries"])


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

    provider = get_llm_provider()
    model = "fake" if provider.name == "fake" else settings.llm_model_chat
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
    data, prompt_tokens, completion_tokens = await summarize_document_with_usage(
        doc.name, [p.text for p in pages]
    )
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
