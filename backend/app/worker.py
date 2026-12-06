from __future__ import annotations

import asyncio
import json
import os
import tempfile
import uuid
from contextlib import suppress
from datetime import UTC, datetime
from pathlib import Path

from app.config import settings
from app.db import SessionLocal
from app.models import (
    ApiKey,
    Chunk,
    Conversation,
    DocPage,
    Document,
    Extraction,
    QuestionBank,
    QuestionBankItem,
    UsageLedger,
    User,
)
from app.providers.embeddings import get_embedding_provider
from app.services import ingest, sandbox
from app.services.budget import compute_cost
from app.services.chunking import attach_provenance, chunk_pages, count_tokens
from app.services.model_config import apply_llm_config, load_user_llm_config, user_llm_context
from app.services.question_bank import answer_question
from app.services.storage import get_storage
from arq import cron
from arq.connections import RedisSettings
from redis.asyncio import Redis
from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

STATUSES = ["uploaded", "parsing", "ocr", "chunking", "embedding", "ready"]


async def _publish(doc_id: str, status: str, progress: int):
    redis = None
    try:
        redis = Redis.from_url(settings.redis_url)
        await redis.publish(f"doc:{doc_id}:events", json.dumps({"status": status, "progress": progress}))
    except Exception:
        pass
    finally:
        if redis is not None:
            try:
                await redis.aclose()
            except Exception:
                pass


async def _publish_bank(bank_id: str, status: str, progress: int, answered: int, total: int):
    redis = None
    try:
        redis = Redis.from_url(settings.redis_url)
        await redis.publish(
            f"bank:{bank_id}:events",
            json.dumps({"status": status, "progress": progress, "answered": answered, "total": total}),
        )
    except Exception:
        pass
    finally:
        if redis is not None:
            try:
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
            with suppress(Exception):
                await storage.delete(f"{doc.storage_key}.preview.pdf")
            data = await storage.get(doc.storage_key)
            if doc.mime_type in sandbox.ZIP_MIMES:
                # Defence in depth: the upload path already validated the archive,
                # but a reprocess parses whatever is in storage now.
                await asyncio.to_thread(sandbox.validate_archive_bytes, data)
            with tempfile.NamedTemporaryFile(delete=False, suffix=Path(doc.name).suffix) as tmp:
                tmp.write(data)
                path = tmp.name
            if doc.mime_type == "application/pdf":
                pages = await ingest.parse_bounded(path, "application/pdf")
                scanned = [p for p in pages if p.is_scanned]
                if scanned:
                    if settings.vision_ocr:
                        await _set_status(db, doc, "ocr")
                        async with user_llm_context(db, doc.user_id):
                            pages = await ingest.vision_ocr_pdf(path, pages)
                        doc.ocr_pages = sum(1 for p in pages if p.ocr_applied)
                        doc.ocr_failed_pages = sum(1 for p in pages if p.ocr_failed)
                    if settings.ocr_enabled and any(
                        p.is_scanned and len(p.text.strip()) < settings.ocr_min_chars
                        for p in pages
                    ):
                        await _set_status(db, doc, "ocr")
                        ocr_path = await asyncio.to_thread(ingest.ocr_pdf, path)
                        try:
                            ocr_pages = await asyncio.to_thread(ingest.parse_pdf, ocr_path)
                            merged = []
                            for i, page in enumerate(pages):
                                replacement = ocr_pages[i] if i < len(ocr_pages) else None
                                if (
                                    page.is_scanned
                                    and len(page.text.strip()) < settings.ocr_min_chars
                                    and replacement is not None
                                    and len(replacement.text.strip()) >= settings.ocr_min_chars
                                ):
                                    replacement.is_scanned = True
                                    replacement.ocr_applied = True
                                    replacement.ocr_failed = False
                                    merged.append(replacement)
                                else:
                                    merged.append(page)
                            pages = merged
                            doc.ocr_pages = sum(1 for p in pages if p.ocr_applied)
                            doc.ocr_failed_pages = sum(1 for p in pages if p.ocr_failed)
                        finally:
                            os.unlink(ocr_path)
            elif doc.mime_type in ingest.IMAGE_MIMES:
                await _set_status(db, doc, "ocr")
                async with user_llm_context(db, doc.user_id):
                    pages = await ingest.vision_ocr_image(path)
                doc.ocr_pages = sum(1 for p in pages if p.ocr_applied)
                doc.ocr_failed_pages = sum(1 for p in pages if p.ocr_failed)
            else:
                pages = await ingest.parse_bounded(path, doc.mime_type)
                if (
                    doc.mime_type in ingest.PRESENTATION_MIMES
                    and any(p.is_scanned for p in pages)
                    and (settings.vision_ocr or settings.ocr_enabled)
                ):
                    await _set_status(db, doc, "ocr")
                    async with user_llm_context(db, doc.user_id):
                        pages = await ingest.ocr_presentation(path, pages)
                    doc.ocr_pages = sum(1 for p in pages if p.ocr_applied)
                    doc.ocr_failed_pages = sum(1 for p in pages if p.ocr_failed)
            doc.page_count = len(pages)
            await db.commit()

            for p in pages:
                db.add(DocPage(id=str(uuid.uuid4()), document_id=doc.id, page_no=p.page_no,
                               width=p.width, height=p.height, text=p.text,
                               char_count=len(p.text), is_scanned=p.is_scanned,
                               ocr_failed=p.ocr_failed))
            await db.commit()

            await _set_status(db, doc, "chunking")
            chunks = await asyncio.to_thread(chunk_pages, pages)
            await asyncio.to_thread(attach_provenance, chunks, pages)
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
            if texts:
                emb_tokens = sum(count_tokens(t) for t in texts)
                emb_model = (
                    settings.embedding_model
                    if settings.embedding_provider in {"openai", "gemini"}
                    else settings.embedding_provider
                )
                emb_cost = (
                    compute_cost(emb_model, emb_tokens, 0)
                    if settings.embedding_provider in {"openai", "gemini"}
                    else 0.0
                )
                db.add(UsageLedger(
                    id=str(uuid.uuid4()),
                    user_id=doc.user_id,
                    kind="embed",
                    model=emb_model,
                    prompt_tokens=emb_tokens,
                    completion_tokens=0,
                    cost_usd=emb_cost,
                ))
            await db.commit()
            await _set_status(db, doc, "ready")
            if doc.mime_type in ingest.PRESENTATION_MIMES:
                # LibreOffice conversion is expensive; do it once during ingest
                # instead of on the first viewer request for every reader.
                await _cache_presentation_preview(storage, doc, data)
        except sandbox.DocumentRejected as exc:
            # Permanent: retrying a resource-exhaustion rejection only repeats it.
            await db.rollback()
            current = await db.get(Document, document_id)
            if current:
                await _set_status(db, current, "failed", str(exc))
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


async def _cache_presentation_preview(storage, doc: Document, data: bytes) -> None:
    """Best-effort PDF preview cached at upload time, bounded by a deadline."""
    from app.services.slides import convert_office_to_pdf

    try:
        pdf_bytes = await asyncio.wait_for(
            asyncio.to_thread(convert_office_to_pdf, data, Path(doc.name).suffix or ".pptx"),
            settings.preview_timeout_seconds,
        )
    except Exception:
        return
    if pdf_bytes:
        with suppress(Exception):
            await storage.put(f"{doc.storage_key}.preview.pdf", pdf_bytes)


def _failure_message(exc: Exception) -> str:
    """Turn provider errors into something an end user can act on."""
    text = str(exc).lower()
    if "model" in text and any(
        marker in text
        for marker in ("isn't included", "not found", "does not exist", "unavailable", "no such")
    ):
        return (
            "The configured model is not available for this API key. "
            "Set LLM_MODEL_CHAT to a model the provider serves, then retry."
        )
    if isinstance(exc, TimeoutError):
        return "Generation timed out. Retry, or switch LLM_MODEL_CHAT to a faster model."
    return f"Generation failed: {type(exc).__name__}"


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
        document_id = bank.document_id
        user_id = bank.user_id
        user_cfg = await load_user_llm_config(db, user_id)

    # Answer a few questions at once: a 20-question bank used to be 20 serial
    # model calls, so one slow call stalled everything after it. Each item gets
    # its own session (one session cannot be shared concurrently) and one retry.
    semaphore = asyncio.Semaphore(max(settings.question_bank_concurrency, 1))
    lock = asyncio.Lock()
    answered = 0

    async def answer_item(item_id: str, question: str) -> None:
        nonlocal answered
        async with semaphore, apply_llm_config(user_cfg):
            failure: str | None = None
            for attempt in range(settings.question_bank_retries + 1):
                try:
                    async with SessionLocal() as db:
                        result = await answer_question(db, user_id, [document_id], question)
                    async with SessionLocal() as db:
                        item = await db.get(QuestionBankItem, item_id)
                        if item is None:
                            return
                        item.answer = result["answer"]
                        item.headline = result["headline"]
                        item.citations = result["citations"]
                        item.grounding = result["grounding"]
                        item.status = "done"
                        await db.commit()
                    failure = None
                    break
                except Exception as exc:
                    failure = _failure_message(exc)
                    if attempt < settings.question_bank_retries:
                        await asyncio.sleep(1.5 * (attempt + 1))
            if failure is not None:
                async with SessionLocal() as db:
                    item = await db.get(QuestionBankItem, item_id)
                    if item is not None:
                        item.status = "failed"
                        item.answer = failure
                        await db.commit()
            async with lock:
                answered += 1
                current = answered
            await _publish_bank(
                bank_id, "running", int(current / max(total, 1) * 100), current, total
            )

    await asyncio.gather(*(answer_item(item.id, item.question) for item in items))

    async with SessionLocal() as db:
        bank = await db.get(QuestionBank, bank_id)
        if bank is not None:
            bank.status = "ready"
            await db.commit()
    await _publish_bank(bank_id, "ready", 100, total, total)


async def purge_expired_guests(ctx=None) -> int:
    """Remove expired guest sessions and their documents, files, conversations, and ledger rows."""
    storage = get_storage()
    now = datetime.now(UTC)
    async with SessionLocal() as db:
        expired_ids = (
            await db.execute(
                select(User.id).where(
                    User.is_guest.is_(True),
                    User.expires_at.is_not(None),
                    User.expires_at < now,
                )
            )
        ).scalars().all()
        if not expired_ids:
            return 0

        docs = (
            await db.execute(
                select(Document).where(Document.user_id.in_(expired_ids), Document.is_demo.is_(False))
            )
        ).scalars().all()
        for doc in docs:
            try:
                await storage.delete(doc.storage_key)
            except Exception:
                pass
            await db.delete(doc)

        await db.execute(delete(Extraction).where(Extraction.user_id.in_(expired_ids)))
        await db.execute(delete(Conversation).where(Conversation.user_id.in_(expired_ids)))
        await db.execute(delete(UsageLedger).where(UsageLedger.user_id.in_(expired_ids)))
        await db.execute(delete(ApiKey).where(ApiKey.user_id.in_(expired_ids)))
        await db.execute(delete(User).where(User.id.in_(expired_ids)))
        await db.commit()
        return len(expired_ids)


class WorkerSettings:
    functions = [process_document, process_question_bank, purge_expired_guests]
    cron_jobs = [cron(purge_expired_guests, minute=0)]
    redis_settings = RedisSettings.from_dsn(settings.redis_url)
    max_jobs = 4
    max_tries = 3
    retry_jobs = True
    job_timeout = 300
