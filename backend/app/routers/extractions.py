from __future__ import annotations

import json
from asyncio import wait_for
from uuid import uuid4

from app.config import settings
from app.db import get_db
from app.deps import get_current_user
from app.models import Chunk, DocPage, Document, Extraction, UsageLedger
from app.providers.llm import get_llm_provider
from app.providers.llm.base import format_llm_error
from app.services.budget import compute_cost, enforce_cap
from app.services.chunking import count_tokens
from app.services.extract import (
    extraction_to_csv,
    normalize_extraction_result,
    preset_fields,
    preset_schema,
)
from app.services.model_config import active_chat_model, user_llm_context
from app.services.retrieval import retrieve
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response
from pydantic import BaseModel
from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter(tags=["extractions"])

EXTRACT_SYSTEM_PROMPT = (
    "Extract requested fields from the provided document pages as JSON. "
    "For each field, return {\"value\": <value or null>, \"quote\": <verbatim short quote from the "
    "document or \"\">, \"page\": <1-based integer page number>, \"confidence\": \"high\"|\"medium\"|\"low\"}. "
    "Use ISO 8601 (YYYY-MM-DD) for dates. Never invent values not present in the document."
)


class ExtractIn(BaseModel):
    preset: str | None = None
    schema: dict | None = None
    name: str | None = None


async def _owned_document(document_id: str, user_id: str, db: AsyncSession) -> Document:
    result = await db.execute(select(Document).where(Document.id == document_id))
    doc = result.scalar_one_or_none()
    if not doc or (doc.user_id != user_id and not doc.is_demo):
        raise HTTPException(status_code=404, detail="Document not found")
    return doc


def _build_extract_schema(fields: list[str], raw_schema: dict | None) -> dict:
    props = (raw_schema or {}).get("properties") or {}
    return {
        "type": "object",
        "properties": {
            field: {
                "type": "object",
                "description": str((props.get(field) or {}).get("description") or field.replace("_", " ")),
                "properties": {
                    "value": {},
                    "quote": {"type": "string"},
                    "page": {"type": "integer"},
                    "confidence": {"type": "string", "enum": ["high", "medium", "low"]},
                },
            }
            for field in fields
        },
    }


@router.post("/documents/{document_id}/extract")
async def extract(
    document_id: str,
    body: ExtractIn,
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    doc = await _owned_document(document_id, user_id, db)
    await enforce_cap(db, user_id)

    pages = (
        await db.execute(
            select(DocPage).where(DocPage.document_id == document_id).order_by(DocPage.page_no)
        )
    ).scalars().all()
    chunks = (
        await db.execute(
            select(Chunk).where(Chunk.document_id == document_id).order_by(Chunk.ordinal)
        )
    ).scalars().all()

    schema_obj = body.schema if body.schema and body.schema.get("properties") else None
    fields = (
        preset_fields(body.preset or "")
        or list((schema_obj or {}).get("properties", {}).keys())
        or preset_fields("invoice")
    )
    saved_schema = schema_obj or preset_schema(body.preset or "invoice")
    schema_props = saved_schema.get("properties", {})
    extract_name = body.name or body.preset or "custom"

    full_text = "\n\n".join(f"[p.{p.page_no}] {p.text}" for p in pages)
    if count_tokens(full_text) <= settings.summary_context_tokens:
        context_text = full_text
    else:
        seen_chunks: dict[str, object] = {}
        for field in fields:
            desc_text = str((schema_props.get(field) or {}).get("description") or field.replace("_", " "))
            hits = await retrieve(db, user_id, [document_id], f"{field} {desc_text}")
            for hit in hits[:4]:
                seen_chunks.setdefault(hit.id, hit)
        context_text = "\n\n".join(
            f"[p.{c.page_start}] {c.text}" for c in seen_chunks.values()
        ) or full_text[: settings.summary_context_tokens * 4]

    async with user_llm_context(db, user_id):
        provider = get_llm_provider()
        chat_model = active_chat_model()
        llm_schema = _build_extract_schema(fields, saved_schema)
        messages = [
            {"role": "system", "content": EXTRACT_SYSTEM_PROMPT},
            {"role": "user", "content": f"DOCUMENT: {doc.name}\n\n{context_text}"},
        ]

        raw: dict = {}
        prompt_tokens = sum(count_tokens(m["content"]) for m in messages)
        completion_tokens = 0
        for attempt in range(2):
            try:
                raw = await wait_for(
                    provider.complete_json(messages, schema=llm_schema),
                    settings.llm_timeout_seconds,
                )
                completion_tokens += count_tokens(json.dumps(raw))
                if isinstance(raw, dict) and (raw or attempt == 1):
                    break
            except TimeoutError:
                if attempt == 1:
                    raise HTTPException(
                        status_code=504,
                        detail="Extraction timed out waiting for the upstream model. Try again or switch model in SETTINGS.",
                    )
            except Exception as exc:
                if attempt == 1:
                    raise HTTPException(status_code=502, detail=format_llm_error(exc, "Extraction"))
            messages.append({
                "role": "user",
                "content": f"Return a JSON object containing keys: {', '.join(fields)}.",
            })

        result = normalize_extraction_result(raw, fields, pages, chunks, schema_props=schema_props)
        used_model = getattr(provider, "active_model", chat_model)
        cost = compute_cost(used_model, prompt_tokens, completion_tokens)
        usage = {
            "model": used_model,
            "prompt_tokens": prompt_tokens,
            "completion_tokens": completion_tokens,
            "cost_usd": cost,
        }
        row = Extraction(
            id=str(uuid4()),
            document_id=document_id,
            user_id=user_id,
            name=extract_name,
            schema=saved_schema,
            result=result,
            status="ready",
            usage=usage,
        )
        db.add(row)
        db.add(UsageLedger(
            id=str(uuid4()),
            user_id=user_id,
            kind="extract",
            model=used_model,
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
            cost_usd=cost,
        ))
        await db.commit()
        return {
            "id": row.id,
            "document_id": document_id,
            "name": row.name,
            "schema": row.schema,
            "result": result,
            "usage": usage,
        }


@router.get("/documents/{document_id}/extractions")
async def list_extractions(
    document_id: str,
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    await _owned_document(document_id, user_id, db)
    rows = (
        await db.execute(
            select(Extraction)
            .where(Extraction.document_id == document_id, Extraction.user_id == user_id)
            .order_by(desc(Extraction.created_at))
        )
    ).scalars().all()
    return [
        {
            "id": r.id,
            "document_id": r.document_id,
            "name": r.name,
            "schema": r.schema,
            "result": r.result,
            "status": r.status,
            "usage": r.usage,
            "created_at": r.created_at.isoformat(),
        }
        for r in rows
    ]


@router.get("/extractions/{extraction_id}/export")
async def export_extraction(
    extraction_id: str,
    format: str = "json",
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    row = await db.get(Extraction, extraction_id)
    if not row or row.user_id != user_id:
        raise HTTPException(status_code=404, detail="Extraction not found")

    if format == "csv":
        return Response(
            extraction_to_csv(row.result),
            media_type="text/csv",
            headers={"Content-Disposition": f'attachment; filename="extraction-{row.id}.csv"'},
        )
    payload = {
        "id": row.id,
        "document_id": row.document_id,
        "name": row.name,
        "result": row.result,
        "usage": row.usage,
    }
    return Response(
        json.dumps(payload, indent=2),
        media_type="application/json",
        headers={"Content-Disposition": f'attachment; filename="extraction-{row.id}.json"'},
    )
