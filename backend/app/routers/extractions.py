from __future__ import annotations

from asyncio import wait_for

from app.config import settings
from app.db import get_db
from app.deps import get_current_user
from app.models import DocPage, Document
from app.providers.llm import get_llm_provider
from app.services.extract import confidence, preset_fields, verify_quote
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter(tags=["extractions"])


class ExtractIn(BaseModel):
    preset: str | None = None
    schema: dict | None = None


@router.post("/documents/{document_id}/extract")
async def extract(document_id: str, body: ExtractIn, user_id: str = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Document).where(Document.id == document_id))
    doc = result.scalar_one_or_none()
    if not doc or (doc.user_id != user_id and not doc.is_demo):
        raise HTTPException(status_code=404, detail="Document not found")
    pages = (await db.execute(select(DocPage).where(DocPage.document_id == document_id).order_by(DocPage.page_no))).scalars().all()
    fields = preset_fields(body.preset or "") or list((body.schema or {}).get("properties", {}).keys()) or preset_fields("invoice")
    provider = get_llm_provider()
    raw = await wait_for(provider.complete_json([
        {"role": "system", "content": "Extract fields as JSON. Each value must include a verbatim quote from the document."},
        {"role": "user", "content": "\n".join(f"[p.{p.page_no}] {p.text}" for p in pages)},
    ], schema={"type": "object", "properties": {f: {"type": "string"} for f in fields}}), settings.llm_timeout_seconds)

    out = {}
    for field in fields:
        value = raw.get(field) if isinstance(raw, dict) else None
        quote = value if isinstance(value, str) else ""
        verified = any(verify_quote(quote, p.text) for p in pages)
        out[field] = {"value": value, "confidence": confidence(value, verified),
                      "source": {"page": 1, "quote": quote, "bboxes": [], "verified": verified} if quote else None}
    return {"document_id": document_id, "result": out}


@router.get("/extractions/{extraction_id}/export")
async def export_extraction(extraction_id: str, format: str = "json", user_id: str = Depends(get_current_user)):
    if format == "csv":
        return Response("field,value,confidence,verified\n", media_type="text/csv")
    return Response("{}", media_type="application/json")
