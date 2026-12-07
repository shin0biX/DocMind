from __future__ import annotations

import asyncio
import json
import logging
import os
import tempfile
import time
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
from app.services import ingest, metrics, sandbox, storage_gc
from app.services.budget import compute_cost
from app.services.chunking import attach_provenance, chunk_pages, count_tokens
from app.services.model_config import apply_llm_config, load_user_llm_config, user_llm_context
from app.services.question_bank import answer_question
from app.services.ratelimit import shared_redis
from app.services.storage import get_storage
from arq import create_pool, cron
from arq.connections import RedisSettings
from sqlalchemy import delete, select, text
from sqlalchemy.ext.asyncio import AsyncSession

logger = logging.getLogger(__name__)

STATUSES = ["uploaded", "parsing", "ocr", "chunking", "embedding", "ready"]
# Worker-side archive validation is CPU-heavy too; bound it like the API path.
_ARCHIVE_SEMAPHORE = asyncio.Semaphore(settings.archive_validation_concurrency)
HEARTBEAT_KEY = "worker:heartbeat"


class LeaseLost(Exception):
    """The document row disappeared or another run took the processing lease."""


async def _guest_session_expired(db: AsyncSession, user_id: str) -> bool:
    """A queued job must not spend money for a guest whose session has ended.

    Request-time checks cover the API; a job that was enqueued before expiry runs
    later, often after the purge job has not yet caught up with the account.
    """
    user = await db.get(User, user_id)
    if user is None:
        return True
    if not user.is_guest or user.expires_at is None:
        return False
    expires_at = user.expires_at
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=UTC)
    return expires_at < datetime.now(UTC)


async def _publish(doc_id: str, status: str, progress: int):
    """Best-effort progress event on the pooled Redis client.

    Progress is advisory: a Redis outage must never fail an ingest, but it is
    logged so a permanently silent progress channel is diagnosable.
    """
    client = shared_redis()
    if client is None:
        return
    try:
        await client.publish(
            f"doc:{doc_id}:events", json.dumps({"status": status, "progress": progress})
        )
    except Exception as exc:
        logger.debug("doc_progress_publish_failed doc=%s error=%s", doc_id, type(exc).__name__)


async def _publish_bank(bank_id: str, status: str, progress: int, answered: int, total: int):
    client = shared_redis()
    if client is None:
        return
    try:
        await client.publish(
            f"bank:{bank_id}:events",
            json.dumps({"status": status, "progress": progress, "answered": answered, "total": total}),
        )
    except Exception as exc:
        logger.debug("bank_progress_publish_failed bank=%s error=%s", bank_id, type(exc).__name__)


async def _acquire_lease(db: AsyncSession, document_id: str) -> str | None:
    """Take the processing lease for one document, or return None.

    A single conditional UPDATE is the whole lock: no advisory locks, no extra
    table, and it is atomic across every worker process. An existing lease wins
    until it goes stale, which makes duplicate arq deliveries a no-op instead of
    two runs deleting and rebuilding the same chunks.
    """
    token = uuid.uuid4().hex
    owner_dead = 0
    client = shared_redis()
    if client is not None:
        try:
            # A run writes this key while it works. A lease that is only seconds
            # old but has no heartbeat belongs to a job that was killed (usually
            # by arq's job_timeout), so its retry may take over immediately
            # instead of waiting the full stale window and stranding the file.
            if not await client.exists(_run_heartbeat_key(document_id)):
                owner_dead = 1
        except Exception:
            owner_dead = 0
    result = await db.execute(
        text(
            "UPDATE documents "
            "SET processing_token = :token, processing_started_at = now(), "
            "    status = 'parsing', error = NULL, updated_at = now() "
            "WHERE id = :id AND (processing_token IS NULL "
            "      OR processing_started_at IS NULL "
            "      OR processing_started_at < now() - (:stale * interval '1 second') "
            "      OR (:owner_dead = 1 AND processing_started_at < now() "
            "          - (:grace * interval '1 second'))) "
            "RETURNING id"
        ),
        {
            "token": token,
            "id": document_id,
            "stale": settings.document_processing_stale_seconds,
            "owner_dead": owner_dead,
            "grace": settings.document_run_heartbeat_grace_seconds,
        },
    )
    acquired = result.first() is not None
    await db.commit()
    return token if acquired else None
def _run_heartbeat_key(document_id: str) -> str:
    return f"doc:run:{document_id}"


async def _run_heartbeat_loop(document_id: str, stop: asyncio.Event) -> None:
    """Keep proving this run is alive while it works.

    The lease alone cannot distinguish a slow run from a killed one: arq stops a
    job at `job_timeout` but the lease stays fresh for much longer, so the job's
    own retry would see a live lease and skip. A missing heartbeat lets the retry
    reclaim immediately; the database lease still decides who may write.
    """
    while not stop.is_set():
        client = shared_redis()
        if client is not None:
            with suppress(Exception):
                await client.set(
                    _run_heartbeat_key(document_id),
                    "1",
                    ex=settings.document_run_heartbeat_ttl_seconds,
                )
        try:
            await asyncio.wait_for(stop.wait(), timeout=settings.document_run_heartbeat_seconds)
        except TimeoutError:
            continue
        except asyncio.CancelledError:
            return


async def _release_lease(db: AsyncSession, document_id: str, token: str) -> None:
    try:
        await db.execute(
            text(
                "UPDATE documents SET processing_token = NULL, processing_started_at = NULL, "
                "updated_at = now() WHERE id = :id AND processing_token = :token"
            ),
            {"id": document_id, "token": token},
        )
        await db.commit()
    except Exception:
        await db.rollback()


async def _lock_owned(db: AsyncSession, document_id: str, token: str) -> None:
    """Lock the document row for this run, or raise if it no longer owns it.

    Everything a run derives (pages, chunks, counts, ledger) is committed under
    this row lock. A takeover is an UPDATE of the same row, so it either happens
    entirely before this critical section (and this run raises `LeaseLost`) or
    entirely after it commits (and the takeover deletes these rows itself).
    Without the lock, a paused run could insert its chunks after a newer run had
    already rebuilt the index, leaving both sets in place.
    """
    current = (
        await db.execute(
            text("SELECT processing_token FROM documents WHERE id = :id FOR UPDATE"),
            {"id": document_id},
        )
    ).scalar_one_or_none()
    if current != token:
        raise LeaseLost(document_id)


async def _commit_pages(db: AsyncSession, document_id: str, token: str, pages: list) -> None:
    await _lock_owned(db, document_id, token)
    await db.execute(delete(DocPage).where(DocPage.document_id == document_id))
    db.add_all(
        [
            DocPage(
                id=str(uuid.uuid4()),
                document_id=document_id,
                page_no=p.page_no,
                width=p.width,
                height=p.height,
                text=p.text,
                char_count=len(p.text),
                is_scanned=p.is_scanned,
                ocr_failed=p.ocr_failed,
            )
            for p in pages
        ]
    )
    await db.execute(
        text(
            "UPDATE documents SET page_count = :pages, updated_at = now() "
            "WHERE id = :id AND processing_token = :token"
        ),
        {"pages": len(pages), "id": document_id, "token": token},
    )
    await db.commit()


async def _commit_chunks(
    db: AsyncSession,
    doc: Document,
    token: str,
    chunks: list,
    vectors: list,
    texts: list[str],
) -> None:
    """Write the index for this run under the document row lock.

    The embedding call is the longest step and cannot hold the lock, so this is
    where a run discovers it was replaced. Nothing it derived is committed.
    """
    await _lock_owned(db, doc.id, token)
    await db.execute(delete(Chunk).where(Chunk.document_id == doc.id))
    for i, (chunk, vec) in enumerate(zip(chunks, vectors)):
        db.add(
            Chunk(
                id=str(uuid.uuid4()),
                document_id=doc.id,
                user_id=doc.user_id,
                ordinal=i,
                text=chunk.text,
                token_count=chunk.token_count,
                section_title=chunk.section_title,
                page_start=chunk.page_start,
                page_end=chunk.page_end,
                char_start=chunk.char_start,
                char_end=chunk.char_end,
                bboxes=chunk.bboxes,
                embedding=vec,
            )
        )
    await db.execute(
        text(
            "UPDATE documents SET chunk_count = :chunks, updated_at = now() "
            "WHERE id = :id AND processing_token = :token"
        ),
        {"chunks": len(chunks), "id": doc.id, "token": token},
    )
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
        db.add(
            UsageLedger(
                id=str(uuid.uuid4()),
                user_id=doc.user_id,
                kind="embed",
                model=emb_model,
                prompt_tokens=emb_tokens,
                completion_tokens=0,
                cost_usd=emb_cost,
            )
        )
    await db.commit()


async def _set_status(
    db: AsyncSession, document_id: str, token: str, status: str, error: str | None = None
) -> None:
    """Advance the state machine, but only while this run still owns the lease."""
    result = await db.execute(
        text(
            "UPDATE documents SET status = :status, error = :error, updated_at = now(), "
            "    processing_started_at = now() "
            "WHERE id = :id AND processing_token = :token"
        ),
        {"status": status, "error": error, "id": document_id, "token": token},
    )
    await db.commit()
    if result.rowcount == 0:
        raise LeaseLost(document_id)
    await _publish(document_id, status, STATUSES.index(status) * 20 if status in STATUSES else 0)


async def process_document(ctx, document_id: str):
    async with SessionLocal() as db:
        result = await db.execute(select(Document).where(Document.id == document_id))
        doc = result.scalar_one_or_none()
        if not doc:
            return
        token = await _acquire_lease(db, document_id)
        if token is None:
            # A retry, a reprocess click, or a second worker replica arrived while
            # this document already has a live run. Rebuilding chunks twice would
            # corrupt the index, so the duplicate is a no-op.
            metrics.inc("recto_jobs_total", job="process_document", outcome="skipped_duplicate")
            logger.info("document_processing_skipped doc=%s", document_id)
            return
        await db.refresh(doc)
        heartbeat_stop = asyncio.Event()
        heartbeat_task = asyncio.create_task(_run_heartbeat_loop(document_id, heartbeat_stop))
        storage = get_storage()
        path = None
        started = time.monotonic()
        try:
            # Idempotent: a retry or reprocess must not duplicate pages or chunks.
            await db.execute(delete(Chunk).where(Chunk.document_id == document_id))
            await db.execute(delete(DocPage).where(DocPage.document_id == document_id))
            await db.commit()
            await _set_status(db, document_id, token, "parsing")
            with suppress(Exception):
                await storage.delete(f"{doc.storage_key}.preview.pdf")
            data = await storage.get(doc.storage_key)
            if doc.mime_type in sandbox.ZIP_MIMES:
                # Defence in depth: the upload path already validated the archive,
                # but a reprocess parses whatever is in storage now.
                async with _ARCHIVE_SEMAPHORE:
                    await asyncio.to_thread(sandbox.validate_archive_bytes, data)
            with tempfile.NamedTemporaryFile(delete=False, suffix=Path(doc.name).suffix) as tmp:
                tmp.write(data)
                path = tmp.name
            if doc.mime_type == "application/pdf":
                pages = await ingest.parse_bounded(path, "application/pdf")
                scanned = [p for p in pages if p.is_scanned]
                if scanned:
                    if settings.vision_ocr:
                        await _set_status(db, document_id, token, "ocr")
                        async with user_llm_context(db, doc.user_id):
                            pages = await ingest.vision_ocr_pdf(path, pages)
                        doc.ocr_pages = sum(1 for p in pages if p.ocr_applied)
                        doc.ocr_failed_pages = sum(1 for p in pages if p.ocr_failed)
                    if settings.ocr_enabled and any(
                        p.is_scanned and len(p.text.strip()) < settings.ocr_min_chars
                        for p in pages
                    ):
                        await _set_status(db, document_id, token, "ocr")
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
                await _set_status(db, document_id, token, "ocr")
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
                    await _set_status(db, document_id, token, "ocr")
                    async with user_llm_context(db, doc.user_id):
                        pages = await ingest.ocr_presentation(path, pages)
                    doc.ocr_pages = sum(1 for p in pages if p.ocr_applied)
                    doc.ocr_failed_pages = sum(1 for p in pages if p.ocr_failed)
            await _commit_pages(db, document_id, token, pages)

            await _set_status(db, document_id, token, "chunking")
            chunks = await asyncio.to_thread(chunk_pages, pages)
            await asyncio.to_thread(attach_provenance, chunks, pages)
            provider = get_embedding_provider()
            await _set_status(db, document_id, token, "embedding")
            texts = [f"{doc.name} > {c.section_title or ''}\n{c.text}" for c in chunks]
            vectors = await provider.embed(texts) if texts else []
            await _commit_chunks(db, doc, token, chunks, vectors, texts)
            await _set_status(db, document_id, token, "ready")
            if doc.mime_type in ingest.PRESENTATION_MIMES:
                # LibreOffice conversion is expensive; do it once during ingest
                # instead of on the first viewer request for every reader.
                await _cache_presentation_preview(storage, doc, data)
        except LeaseLost:
            await db.rollback()
            metrics.inc("recto_jobs_total", job="process_document", outcome="lease_lost")
            logger.info("document_processing_lease_lost doc=%s", document_id)
        except sandbox.DocumentRejected as exc:
            # Permanent: retrying a resource-exhaustion rejection only repeats it.
            await db.rollback()
            await _safe_fail(db, document_id, token, str(exc))
            metrics.inc("recto_jobs_total", job="process_document", outcome="rejected")
        except Exception as exc:
            await db.rollback()
            await _safe_fail(db, document_id, token, str(exc)[:500])
            metrics.inc("recto_jobs_total", job="process_document", outcome="failed")
            logger.warning(
                "document_processing_failed doc=%s error=%s", document_id, type(exc).__name__
            )
        else:
            metrics.inc("recto_jobs_total", job="process_document", outcome="succeeded")
            metrics.observe(
                "recto_job_duration_seconds",
                time.monotonic() - started,
                job="process_document",
            )
        finally:
            heartbeat_stop.set()
            heartbeat_task.cancel()
            with suppress(BaseException):
                await heartbeat_task
            await _release_lease(db, document_id, token)
            if path:
                try:
                    os.unlink(path)
                except Exception:
                    pass


async def _safe_fail(db: AsyncSession, document_id: str, token: str, message: str) -> None:
    """Record a permanent failure only if this run still owns the lease."""
    try:
        await _set_status(db, document_id, token, "failed", message)
    except LeaseLost:
        pass


async def _cache_presentation_preview(storage, doc: Document, data: bytes) -> None:
    """Best-effort PDF preview cached at upload time, bounded by a deadline."""
    from app.services.slides import convert_office_to_pdf_async

    try:
        pdf_bytes = await convert_office_to_pdf_async(
            data,
            Path(doc.name).suffix or ".pptx",
            timeout=settings.preview_timeout_seconds,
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
            metrics.inc("recto_jobs_total", job="process_question_bank", outcome="missing")
            return
        if await _guest_session_expired(db, bank.user_id):
            bank.status = "failed"
            await db.commit()
            metrics.inc("recto_jobs_total", job="process_question_bank", outcome="rejected")
            logger.info("question_bank_skipped_expired_guest bank=%s", bank_id)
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
                    async with SessionLocal() as check_db:
                        if await _guest_session_expired(check_db, user_id):
                            failure = "Guest session expired"
                            break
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
    metrics.inc("recto_jobs_total", job="process_question_bank", outcome="succeeded")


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
        # Queue intents in the same transaction as the row deletions; the files are
        # removed after commit (and by the drainer if this process dies).
        keys: list[str] = []
        for doc in docs:
            keys.extend([doc.storage_key, f"{doc.storage_key}.preview.pdf"])
            await storage_gc.queue_delete(db, doc.storage_key, "guest-purge")
            await storage_gc.queue_delete(db, f"{doc.storage_key}.preview.pdf", "guest-purge")
            await db.delete(doc)

        await db.execute(delete(Extraction).where(Extraction.user_id.in_(expired_ids)))
        await db.execute(delete(Conversation).where(Conversation.user_id.in_(expired_ids)))
        await db.execute(delete(UsageLedger).where(UsageLedger.user_id.in_(expired_ids)))
        await db.execute(delete(ApiKey).where(ApiKey.user_id.in_(expired_ids)))
        await db.execute(delete(User).where(User.id.in_(expired_ids)))
        await db.commit()
        with suppress(Exception):
            await storage_gc.drain_keys(db, storage, keys)
        metrics.inc("recto_guests_purged_total", len(expired_ids))
        return len(expired_ids)


async def drain_storage_gc(ctx=None) -> int:
    """Delete queued storage objects in bounded batches.

    Safe to run while uploads and deletes are in flight: an object is only
    queued after its row is gone (or before it exists), and an object that is
    still referenced was never queued.
    """
    async with SessionLocal() as db:
        result = await storage_gc.drain(db, get_storage())
    if result.failed:
        logger.warning("storage_gc_drain failed=%d remaining=%d", result.failed, result.remaining)
    else:
        logger.info("storage_gc_drain deleted=%d remaining=%d", result.deleted, result.remaining)
    return result.deleted


async def find_stale_ingests(db: AsyncSession, *, after_seconds: int) -> list[str]:
    """Documents that hold a processing lease nothing is refreshing any more.

    A killed worker (SIGKILL, OOM, container stop) leaves the row leased and the
    arq job orphaned: the job never raises, so arq's own retry never fires and
    the document stays in `parsing` forever. The lease timestamp is the evidence
    that a run existed, and its age is how we tell it from a live one.
    """
    rows = await db.execute(
        text(
            "SELECT id FROM documents "
            "WHERE processing_token IS NOT NULL "
            "  AND status IN ('parsing', 'ocr', 'chunking', 'embedding') "
            "  AND processing_started_at IS NOT NULL "
            "  AND processing_started_at < now() - (:after * interval '1 second') "
            "ORDER BY processing_started_at LIMIT 50"
        ),
        {"after": after_seconds},
    )
    return [str(row[0]) for row in rows]


async def reap_stale_ingests(ctx=None) -> int:
    """Re-enqueue ingests whose worker died, so their lease can be reclaimed.

    Re-enqueueing is safe: `_acquire_lease` makes a duplicate delivery a no-op, a
    run that is still alive publishes a heartbeat (and is skipped here), and the
    retry rebuilds pages and chunks under the same row lock as any other run.
    """
    if not settings.ingest_reaper_enabled:
        return 0
    async with SessionLocal() as db:
        candidates = await find_stale_ingests(
            db, after_seconds=settings.ingest_reaper_after_seconds
        )
    if not candidates:
        return 0
    client = shared_redis()
    pending: list[str] = []
    for doc_id in candidates:
        alive = False
        if client is not None:
            with suppress(Exception):
                alive = bool(await client.exists(_run_heartbeat_key(doc_id)))
        if not alive:
            pending.append(doc_id)
    if not pending:
        return 0
    requeued = 0
    pool = await create_pool(WorkerSettings.redis_settings)
    try:
        for doc_id in pending:
            # One job id per minute: a reaper tick that overlaps another cannot
            # stack deliveries, and the following minute gets a fresh id.
            job = await pool.enqueue_job(
                "process_document",
                doc_id,
                _job_id=f"reap:{doc_id}:{int(time.time() // 60)}",
            )
            if job is not None:
                requeued += 1
                logger.warning("stale_ingest_requeued doc=%s", doc_id)
    finally:
        aclose = getattr(pool, "aclose", None)
        if aclose is not None:
            await aclose()
    if requeued:
        metrics.inc("recto_jobs_total", job="reap_stale_ingests", outcome="requeued")
    return requeued


async def worker_heartbeat(ctx=None) -> bool:
    """Publish worker liveness so readiness can tell "API up" from "ingest alive".

    The key expires on its own, so a killed worker stops reporting without any
    cleanup, and a stale key is distinguishable from a missing one by its age.
    """
    client = shared_redis()
    if client is None:
        return False
    try:
        await client.set(
            HEARTBEAT_KEY,
            str(time.time()),
            ex=max(settings.worker_heartbeat_ttl_seconds * 2, 30),
        )
        return True
    except Exception as exc:
        logger.debug("worker_heartbeat_failed error=%s", type(exc).__name__)
        return False


async def worker_startup(ctx=None) -> None:
    await worker_heartbeat(ctx)
    # Recover immediately on a restart instead of waiting for the first tick.
    with suppress(Exception):
        await reap_stale_ingests(ctx)


async def worker_shutdown(ctx=None) -> None:
    client = shared_redis()
    if client is None:
        return
    with suppress(Exception):
        await client.delete(HEARTBEAT_KEY)


class WorkerSettings:
    functions = [process_document, process_question_bank, purge_expired_guests, drain_storage_gc]
    cron_jobs = [
        cron(worker_heartbeat, second={0, 30}),
        cron(purge_expired_guests, minute=0),
        cron(drain_storage_gc, second=15),
        cron(reap_stale_ingests, second={5, 35}),
    ]
    on_startup = worker_startup
    on_shutdown = worker_shutdown
    redis_settings = RedisSettings.from_dsn(settings.redis_url)
    max_jobs = 4
    max_tries = 3
    retry_jobs = True
    job_timeout = 300
