from __future__ import annotations

from app.db import get_db
from app.deps import get_current_user
from app.models import DocPage, Document
from app.providers.llm import get_llm_provider
from app.services.summarize import PROMPT_VERSION, summarize_document
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter(tags=["summaries"])


class SummaryIn(BaseModel):
    refresh: bool = False


@router.post("/documents/{document_id}/summarize")
async def summarize(document_id: str, body: SummaryIn, user_id: str = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Document).where(Document.id == document_id))
    doc = result.scalar_one_or_none()
    if not doc or (doc.user_id != user_id and not doc.is_demo):
        raise HTTPException(status_code=404, detail="Document not found")
    pages = (await db.execute(select(DocPage).where(DocPage.document_id == document_id).order_by(DocPage.page_no))).scalars().all()
    data = await summarize_document(doc.name, [p.text for p in pages])
    return {"document_id": document_id, "model": get_llm_provider().name,
            "prompt_version": PROMPT_VERSION, "result": data}
