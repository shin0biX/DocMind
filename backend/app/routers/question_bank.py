from __future__ import annotations

import csv
import io
import json
from pathlib import Path
from typing import Literal
from uuid import uuid4

from app.config import settings
from app.db import get_db
from app.deps import get_current_user
from app.models import DocPage, Document, QuestionBank, QuestionBankItem
from app.services.ingest import read_upload_bounded
from app.services.model_config import user_llm_context
from app.services.question_bank import (
    extract_document_questions,
    generate_questions,
    parse_questions,
)
from app.services.visibility import get_visible_document
from app.worker import WorkerSettings
from arq import create_pool
from fastapi import APIRouter, Depends, File, HTTPException, Request, UploadFile
from fastapi.responses import Response, StreamingResponse
from pydantic import BaseModel
from redis.asyncio import Redis
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter(tags=["question-bank"])


class GenerateIn(BaseModel):
    count: int = 10


def _bank_payload(bank: QuestionBank, items: list[QuestionBankItem]) -> dict:
    return {
        "id": bank.id,
        "name": bank.name,
        "source": bank.source,
        "status": bank.status,
        "item_count": bank.item_count,
        "items": [
            {
                "question": item.question,
                "answer": item.answer,
                "headline": item.headline,
                "citations": item.citations,
                "grounding": item.grounding,
                "status": item.status,
            }
            for item in items
        ],
    }


async def _owned_document(document_id: str, user_id: str, db: AsyncSession) -> Document:
    return await get_visible_document(db, document_id, user_id, allow_demo=True)


async def _create_bank(
    db: AsyncSession, document_id: str, user_id: str, name: str, source: str, questions: list[str]
) -> QuestionBank:
    bank = QuestionBank(
        id=str(uuid4()), document_id=document_id, user_id=user_id, name=name,
        source=source, status="processing", item_count=len(questions),
    )
    db.add(bank)
    await db.flush()
    for ordinal, question in enumerate(questions, start=1):
        db.add(QuestionBankItem(
            id=str(uuid4()), bank_id=bank.id, ordinal=ordinal, question=question,
            status="pending",
        ))
    await db.commit()
    pool = await create_pool(WorkerSettings.redis_settings)
    try:
        await pool.enqueue_job("process_question_bank", bank.id)
    finally:
        aclose = getattr(pool, "aclose", None)
        if aclose is not None:
            await aclose()
    return bank


@router.post("/documents/{document_id}/question-bank/upload")
async def upload_questions(
    document_id: str,
    files: list[UploadFile] = File(...),
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    await _owned_document(document_id, user_id, db)
    questions: list[str] = []
    names: list[str] = []
    max_mb = min(settings.max_upload_mb, 5)
    for upload in files:
        try:
            data = await read_upload_bounded(upload, max_mb)
        except ValueError as exc:
            raise HTTPException(status_code=413, detail=str(exc)) from None
        try:
            text = data.decode("utf-8")
        except UnicodeDecodeError:
            raise HTTPException(status_code=415, detail="Question files must be UTF-8 text or CSV")
        names.append(Path(upload.filename or "questions.txt").name)
        questions.extend(parse_questions(text))
        if len(questions) >= 200:
            break
    questions = questions[:200]
    if not questions:
        raise HTTPException(status_code=400, detail="No questions found in uploaded files")
    bank = await _create_bank(db, document_id, user_id, ", ".join(names), "uploaded", questions)
    return {"id": bank.id, "status": bank.status, "count": bank.item_count}


@router.post("/documents/{document_id}/question-bank/generate")
async def generate_bank(
    document_id: str,
    body: GenerateIn,
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    await _owned_document(document_id, user_id, db)
    if body.count < 1 or body.count > 50:
        raise HTTPException(status_code=400, detail="count must be between 1 and 50")
    pages = (await db.execute(
        select(DocPage).where(DocPage.document_id == document_id).order_by(DocPage.page_no)
    )).scalars().all()
    if not pages:
        raise HTTPException(status_code=400, detail="Document has no parsed pages")
    async with user_llm_context(db, user_id):
        questions = await generate_questions([p.text for p in pages], body.count)
    if not questions:
        raise HTTPException(status_code=502, detail="Could not generate questions")
    bank = await _create_bank(db, document_id, user_id, "Generated questions", "generated", questions)
    return {"id": bank.id, "status": bank.status, "count": bank.item_count}


@router.post("/documents/{document_id}/question-bank/extract")
async def extract_bank(
    document_id: str,
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Build a bank from the questions already written in the document, then answer them."""
    doc = await _owned_document(document_id, user_id, db)
    pages = (await db.execute(
        select(DocPage).where(DocPage.document_id == document_id).order_by(DocPage.page_no)
    )).scalars().all()
    if not pages:
        raise HTTPException(status_code=400, detail="Document has no parsed pages")
    async with user_llm_context(db, user_id):
        questions = await extract_document_questions([p.text for p in pages])
    if not questions:
        raise HTTPException(
            status_code=400,
            detail="No numbered questions found. Upload or paste the questions instead.",
        )
    bank = await _create_bank(
        db, document_id, user_id, f"Questions from {doc.name}", "extracted", questions
    )
    return {"id": bank.id, "status": bank.status, "count": bank.item_count}


@router.get("/question-banks/{bank_id}/export")
async def export_bank(
    bank_id: str,
    format: Literal["csv", "md", "json"] = "csv",
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Download a solved bank without copying answers out one by one."""
    bank = await db.get(QuestionBank, bank_id)
    if not bank or bank.user_id != user_id:
        raise HTTPException(status_code=404, detail="Question bank not found")
    items = (await db.execute(
        select(QuestionBankItem).where(QuestionBankItem.bank_id == bank_id)
        .order_by(QuestionBankItem.ordinal)
    )).scalars().all()
    payload = _bank_payload(bank, items)

    if format == "json":
        body = json.dumps(payload, indent=2)
        media, suffix = "application/json", "json"
    elif format == "md":
        lines = [f"# {bank.name}", ""]
        for item in payload["items"]:
            pages = ", ".join(f"p.{c['page_start']}" for c in item["citations"] or [])
            lines.append(f"## {item['question']}")
            lines.append("")
            lines.append(item["headline"] or "")
            lines.append("")
            lines.append(item["answer"] or "_Not answered yet._")
            if pages:
                lines.append("")
                lines.append(f"Sources: {pages}")
            lines.append("")
        body = "\n".join(lines).strip() + "\n"
        media, suffix = "text/markdown", "md"
    else:
        buffer = io.StringIO()
        writer = csv.writer(buffer)
        writer.writerow(["question", "headline", "answer", "status", "pages"])
        for item in payload["items"]:
            pages = ";".join(
                str(c["page_start"]) for c in item["citations"] or []
            )
            writer.writerow([
                item["question"], item["headline"] or "", item["answer"] or "",
                item["status"], pages,
            ])
        body = buffer.getvalue()
        media, suffix = "text/csv", "csv"

    return Response(
        content=body,
        media_type=media,
        headers={"Content-Disposition": f'attachment; filename="question-bank.{suffix}"'},
    )


@router.get("/documents/{document_id}/question-bank")
async def list_banks(
    document_id: str,
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    await _owned_document(document_id, user_id, db)
    banks = (await db.execute(
        select(QuestionBank).where(
            QuestionBank.document_id == document_id, QuestionBank.user_id == user_id
        ).order_by(QuestionBank.created_at.desc())
    )).scalars().all()
    output = []
    for bank in banks:
        items = (await db.execute(
            select(QuestionBankItem).where(QuestionBankItem.bank_id == bank.id).order_by(QuestionBankItem.ordinal)
        )).scalars().all()
        output.append(_bank_payload(bank, items))
    return output


@router.get("/question-banks/{bank_id}/events")
async def bank_events(
    bank_id: str,
    request: Request,
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    bank = await db.get(QuestionBank, bank_id)
    if not bank or bank.user_id != user_id:
        raise HTTPException(status_code=404, detail="Question bank not found")
    status = bank.status
    item_count = bank.item_count
    # Release DB connection before entering the Redis pubsub SSE loop.
    await db.close()

    async def stream():
        yield f"data: {json.dumps({'status': status, 'total': item_count})}\n\n"
        if status in {"ready", "failed"}:
            return
        redis = Redis.from_url(WorkerSettings.redis_settings.dsn)
        channel = f"bank:{bank_id}:events"
        pubsub = redis.pubsub()
        await pubsub.subscribe(channel)
        try:
            while not await request.is_disconnected():
                message = await pubsub.get_message(ignore_subscribe_messages=True, timeout=15.0)
                if message is None:
                    yield ": heartbeat\n\n"
                    continue
                if message["type"] == "message":
                    raw = message["data"]
                    payload = raw.decode() if isinstance(raw, bytes) else str(raw)
                    yield f"data: {payload}\n\n"
                    try:
                        if json.loads(payload).get("status") in {"ready", "failed"}:
                            break
                    except Exception:
                        pass
        finally:
            try:
                await pubsub.unsubscribe(channel)
                await pubsub.aclose()
            finally:
                await redis.aclose()

    return StreamingResponse(stream(), media_type="text/event-stream")
