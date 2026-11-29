from __future__ import annotations

import json
import os
import uuid
from pathlib import Path

from app.config import settings
from app.db import SessionLocal
from app.models import Chunk, DocPage, Document, QuestionBank, QuestionBankItem
from app.providers.embeddings import get_embedding_provider
from app.services import ingest
from app.services.chunking import chunk_pages
from app.services.question_bank import answer_question
from app.services.storage import get_storage
from arq.connections import RedisSettings
from redis.asyncio import Redis
from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

STATUSES = ["uploaded", "parsing", "ocr", "chunking", "embedding", "ready"]


async def _publish(doc_id: str, status: str, progress: int):
    try:
        redis = Redis.from_url(settings.redis_url)
        await redis.publish(f"doc:{doc_id}:events", json.dumps({"status": status, "progress": progress}))
        await redis.aclose()
    except Exception:
        pass


async def _publish_bank(bank_id: str, status: str, progress: int, answered: int, total: int):
    try:
        redis = Redis.from_url(settings.redis_url)
        await redis.publish(
            f"bank:{bank_id}:events",
            json.dumps({"status": status, "progress": progress, "answered": answered, "total": total}),
        )
        await redis.aclose()
    except Exception:
        pass


async def _set_status(db: AsyncSession, doc: Document, status: str, error: str | None = None):
    doc.status = status
    doc.error = error
    await db.commit()
    await _publish(doc.id, status, STATUSES.index(status) * 20 if status in STATUSES else 0)


async def process_document(ctx, document_id: str):
    async with SessionLocal() as db:
        result = await db.execute(select(Document).where(Document.id == document_id))
        doc = result.scalar_one_or_none()
        if not doc:
            return
        storage = get_storage()
        path = None
        try:
            # Idempotent: a retry or reprocess must not duplicate pages or chunks.
            await db.execute(delete(Chunk).where(Chunk.document_id == document_id))
            await db.execute(delete(DocPage).where(DocPage.document_id == document_id))
            await db.commit()
            await _set_status(db, doc, "parsing")
            data = await storage.get(doc.storage_key)
            path = f"/tmp/{uuid.uuid4()}{Path(doc.name).suffix}"
            open(path, "wb").write(data)
            if doc.mime_type == "application/pdf":
                if settings.ocr_enabled and ingest.needs_ocr(path):
                    await _set_status(db, doc, "ocr")
                    ocr_path = ingest.ocr_pdf(path)
                    try:
                        pages = ingest.parse_pdf(ocr_path)
                    finally:
                        os.unlink(ocr_path)
                else:
                    pages = ingest.parse_pdf(path)
            elif doc.mime_type == "application/vnd.openxmlformats-officedocument.wordprocessingml.document":
                pages = ingest.parse_docx(path)
            else:
                pages = ingest.parse_txt(path)
            doc.page_count = len(pages)
            await db.commit()

            for p in pages:
                db.add(DocPage(id=str(uuid.uuid4()), document_id=doc.id, page_no=p.page_no,
                               width=p.width, height=p.height, text=p.text,
                               char_count=len(p.text), is_scanned=len(p.text.strip()) < 20))
            await db.commit()

            await _set_status(db, doc, "chunking")
            chunks = chunk_pages(pages)
            provider = get_embedding_provider()
            await _set_status(db, doc, "embedding")
            texts = [f"{doc.name} > {c.section_title or ''}\n{c.text}" for c in chunks]
            vectors = await provider.embed(texts) if texts else []
            for i, (chunk, vec) in enumerate(zip(chunks, vectors)):
                db.add(Chunk(id=str(uuid.uuid4()), document_id=doc.id, user_id=doc.user_id,
                             ordinal=i, text=chunk.text, token_count=chunk.token_count,
                             section_title=chunk.section_title, page_start=chunk.page_start,
                             page_end=chunk.page_end, char_start=chunk.char_start,
                             char_end=chunk.char_end, bboxes=chunk.bboxes, embedding=vec))
            doc.chunk_count = len(chunks)
            await db.commit()
            await _set_status(db, doc, "ready")
        except Exception as exc:
            await db.rollback()
            current = await db.get(Document, document_id)
            if current:
                await _set_status(db, current, "failed", str(exc)[:500])
        finally:
            if path:
                try:
                    os.unlink(path)
                except Exception:
                    pass


async def process_question_bank(ctx, bank_id: str):
    async with SessionLocal() as db:
        bank = await db.get(QuestionBank, bank_id)
        if not bank:
            return
        bank.status = "processing"
        await db.commit()
        items = (await db.execute(
            select(QuestionBankItem).where(QuestionBankItem.bank_id == bank_id).order_by(QuestionBankItem.ordinal)
        )).scalars().all()
        total = len(items)
        for index, item in enumerate(items, start=1):
            item.status = "running"
            await db.commit()
            await _publish_bank(bank_id, "running", int(index / max(total, 1) * 100), index - 1, total)
            try:
                result = await answer_question(db, bank.user_id, [bank.document_id], item.question)
                item.answer = result["answer"]
                item.headline = result["headline"]
                item.citations = result["citations"]
                item.grounding = result["grounding"]
                item.status = "done"
            except Exception as exc:
                await db.rollback()
                item = await db.get(QuestionBankItem, item.id)
                if item:
                    item.status = "failed"
                    item.answer = f"Generation failed: {type(exc).__name__}"
            await db.commit()
        bank.status = "ready"
        await db.commit()
        await _publish_bank(bank_id, "ready", 100, total, total)


class WorkerSettings:
    functions = [process_document, process_question_bank]
    redis_settings = RedisSettings.from_dsn(settings.redis_url)
    max_jobs = 4
