from __future__ import annotations

import asyncio
import json
import re
import uuid
import weakref
from contextlib import suppress
from pathlib import Path

from app.config import settings
from app.db import get_db
from app.deps import get_current_user
from app.models import DocPage, Document, User
from app.services import storage_gc
from app.services.cache import delete_prefix as cache_delete_prefix
from app.services.ingest import read_upload_bounded, sha256, validate_upload
from app.services.sandbox import DocumentRejected
from app.services.slides import PPT_MIME, PPTX_MIME, convert_office_to_pdf_async, extract_slide_deck
from app.services.storage import get_storage
from app.services.text_structure import display_text
from app.services.visibility import document_visibility_filter, get_visible_document
from app.worker import STATUSES, WorkerSettings
from arq import create_pool
from fastapi import APIRouter, Depends, File, HTTPException, Request, UploadFile
from fastapi.responses import Response, StreamingResponse
from redis.asyncio import Redis
from sqlalchemy import func, select, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter(prefix="/documents", tags=["documents"])
# A lock per document, held only while a conversion is running. Weak references
# keep the registry bounded in a long-lived process (R-11).
_PREVIEW_LOCKS: weakref.WeakValueDictionary[str, asyncio.Lock] = weakref.WeakValueDictionary()
# LibreOffice conversions are CPU-heavy; two at a time keeps the API responsive.
_PREVIEW_SEMAPHORE = asyncio.Semaphore(2)
# Archive validation expands the whole container, so it is bounded like a parser.
_ARCHIVE_SEMAPHORE = asyncio.Semaphore(settings.archive_validation_concurrency)

_INLINE_SAFE_MIMES = {
    "application/pdf",
    "image/png",
    "image/jpeg",
    "image/webp",
    "text/plain",
    "text/markdown",
    "text/csv",
    "text/tab-separated-values",
    "application/json",
    "application/x-ndjson",
}


async def _redis() -> Redis:
    return Redis.from_url(WorkerSettings.redis_settings.dsn)


async def _get_doc(
    document_id: str,
    user_id: str,
    db: AsyncSession,
    *,
    allow_demo: bool = True,
) -> Document:
    return await get_visible_document(db, document_id, user_id, allow_demo=allow_demo)


async def _enqueue(job_name: str, arg: str) -> None:
    pool = await create_pool(WorkerSettings.redis_settings)
    try:
        await pool.enqueue_job(job_name, arg)
    finally:
        aclose = getattr(pool, "aclose", None)
        if aclose is not None:
            await aclose()


@router.post("")
async def upload_documents(
    files: list[UploadFile] = File(...),
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    user = await db.get(User, user_id)
    is_guest = bool(user and user.is_guest)
    max_mb = settings.guest_max_upload_mb if is_guest else settings.max_upload_mb
    max_pages = settings.guest_max_pages if is_guest else settings.max_pages
    doc_count = (
        await db.scalar(select(func.count()).select_from(Document).where(Document.user_id == user_id))
        if is_guest
        else 0
    ) or 0

    storage = get_storage()
    created = []
    for upload in files:
        try:
            data = await read_upload_bounded(upload, max_mb)
        except ValueError as exc:
            msg = (
                f"File exceeds {max_mb} MB guest limit (sign in for up to {settings.max_upload_mb} MB)"
                if is_guest and settings.max_upload_mb > max_mb
                else str(exc)
            )
            raise HTTPException(status_code=413, detail=msg)
        try:
            async with _ARCHIVE_SEMAPHORE:
                mime = await asyncio.to_thread(
                    validate_upload,
                    data,
                    upload.filename or "file",
                    max_mb=max_mb,
                    max_pages=max_pages,
                )
        except DocumentRejected as exc:
            raise HTTPException(
                status_code=413,
                detail={"error": {"code": exc.code, "message": exc.message}},
            ) from None
        except ValueError as exc:
            raise HTTPException(status_code=415, detail=str(exc)) from None
        digest = sha256(data)
        existing = await db.execute(
            select(Document).where(Document.user_id == user_id, Document.file_hash == digest)
        )
        doc = existing.scalar_one_or_none()
        if doc:
            created.append({"id": doc.id, "name": doc.name, "status": doc.status})
            continue
        if is_guest:
            # Serialise concurrent uploads from the same guest. Counting and
            # inserting in one locked transaction closes the race that let a
            # burst of parallel requests exceed the file cap.
            await db.execute(
                text("SELECT pg_advisory_xact_lock(hashtext(:key))"),
                {"key": f"guest-upload:{user_id}"},
            )
            doc_count = (
                await db.scalar(
                    select(func.count()).select_from(Document).where(Document.user_id == user_id)
                )
            ) or 0
        if is_guest and doc_count >= settings.guest_max_files:
            raise HTTPException(
                status_code=429,
                detail={
                    "error": {
                        "code": "guest_file_limit",
                        "message": (
                            f"Guest sessions are limited to {settings.guest_max_files} files. "
                            "Create an account to upload more."
                        ),
                    }
                },
            )
        key = f"{user_id}/{uuid.uuid4()}{Path(upload.filename or 'file').suffix}"
        # Object storage cannot join the database transaction, so the intent is
        # committed first: if this process dies after the PUT and before the row
        # commits, the drainer still knows the key is disposable.
        await storage_gc.queue_delete(
            db,
            key,
            "upload-pending",
            delay_seconds=settings.storage_gc_upload_pending_seconds,
        )
        await db.commit()
        try:
            await storage.put(key, data)
            doc = Document(
                id=str(uuid.uuid4()), user_id=user_id, name=Path(upload.filename or "file").name,
                mime_type=mime, size_bytes=len(data), file_hash=digest, storage_key=key,
                status="uploaded",
            )
            if is_guest:
                # Re-check under the lock inside the insert transaction. The lock
                # taken before the object was written is released by that commit,
                # so this is the only point where the cap is actually serialised.
                await db.execute(
                    text("SELECT pg_advisory_xact_lock(hashtext(:key))"),
                    {"key": f"guest-upload:{user_id}"},
                )
                current = (
                    await db.scalar(
                        select(func.count())
                        .select_from(Document)
                        .where(Document.user_id == user_id)
                    )
                ) or 0
                if current >= settings.guest_max_files:
                    await db.rollback()
                    with suppress(Exception):
                        await storage_gc.drain_keys(db, storage, [key])
                    raise HTTPException(
                        status_code=429,
                        detail={
                            "error": {
                                "code": "guest_file_limit",
                                "message": (
                                    f"Guest sessions are limited to {settings.guest_max_files} files. "
                                    "Create an account to upload more."
                                ),
                            }
                        },
                    )
            # Claiming the object in the same commit as the document row is what
            # makes "stored" and "referenced" atomic.
            await storage_gc.claim_object(db, key)
            db.add(doc)
            try:
                await db.commit()
            except IntegrityError:
                # Another request inserted the same bytes first (unique per user
                # and hash). Its row now owns the file; drop ours.
                await db.rollback()
                with suppress(Exception):
                    await storage_gc.drain_keys(db, storage, [key])
                winner = (
                    await db.execute(
                        select(Document).where(
                            Document.user_id == user_id, Document.file_hash == digest
                        )
                    )
                ).scalar_one_or_none()
                if winner is not None:
                    created.append(
                        {"id": winner.id, "name": winner.name, "status": winner.status}
                    )
                    continue
                raise
        except HTTPException:
            raise
        except Exception:
            await db.rollback()
            with suppress(Exception):
                await storage_gc.drain_keys(db, storage, [key])
            raise HTTPException(
                status_code=500,
                detail={
                    "error": {
                        "code": "upload_failed",
                        "message": "The file could not be saved. Nothing was kept; try again.",
                    }
                },
            ) from None
        doc_count += 1
        await _enqueue("process_document", doc.id)
        created.append({"id": doc.id, "name": doc.name, "status": doc.status})
    return created


@router.get("")
async def list_documents(user_id: str = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Document)
        .where(document_visibility_filter(user_id, allow_demo=True))
        .order_by(Document.created_at.desc())
    )
    docs = result.scalars().all()
    return [
        {"id": d.id, "name": d.name, "mime_type": d.mime_type, "status": d.status, "error": d.error,
         "page_count": d.page_count, "chunk_count": d.chunk_count, "is_demo": d.is_demo}
        for d in docs
    ]


@router.get("/{document_id}")
async def get_document(document_id: str, user_id: str = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    doc = await _get_doc(document_id, user_id, db, allow_demo=True)
    return {"id": doc.id, "name": doc.name, "status": doc.status, "error": doc.error,
            "page_count": doc.page_count, "chunk_count": doc.chunk_count,
            "ocr_pages": doc.ocr_pages, "ocr_failed_pages": doc.ocr_failed_pages}


@router.get("/{document_id}/file")
async def get_file(document_id: str, user_id: str = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    doc = await _get_doc(document_id, user_id, db, allow_demo=True)
    try:
        data = await get_storage().get(doc.storage_key)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Document file not found")
    disposition = "inline" if doc.mime_type in _INLINE_SAFE_MIMES else "attachment"
    safe_name = re.sub(r"[^A-Za-z0-9._-]", "_", Path(doc.name).name) or "document"
    return Response(
        content=data,
        media_type=doc.mime_type,
        headers={
            "X-Content-Type-Options": "nosniff",
            "Content-Security-Policy": "default-src 'none'; sandbox",
            "Cache-Control": "private, no-store",
            "Content-Disposition": f'{disposition}; filename="{safe_name}"',
        },
    )


@router.get("/{document_id}/pages")
async def get_pages(document_id: str, user_id: str = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    await _get_doc(document_id, user_id, db, allow_demo=True)
    result = await db.execute(
        select(DocPage).where(DocPage.document_id == document_id).order_by(DocPage.page_no)
    )
    pages = result.scalars().all()
    return [{"page_no": p.page_no, "width": p.width, "height": p.height,
             "text": display_text(p.text), "char_count": p.char_count,
             "is_scanned": p.is_scanned, "ocr_failed": p.ocr_failed}
            for p in pages]


@router.get("/{document_id}/preview")
async def get_pdf_preview(
    document_id: str,
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    doc = await _get_doc(document_id, user_id, db, allow_demo=True)
    storage = get_storage()
    if doc.mime_type == "application/pdf":
        try:
            data = await storage.get(doc.storage_key)
        except FileNotFoundError:
            raise HTTPException(status_code=404, detail="Document file not found")
        return Response(content=data, media_type="application/pdf")
    if doc.mime_type not in {PPT_MIME, PPTX_MIME}:
        return Response(status_code=204)

    preview_key = f"{doc.storage_key}.preview.pdf"
    lock = _PREVIEW_LOCKS.setdefault(doc.id, asyncio.Lock())
    async with lock:
        try:
            cached = await storage.get(preview_key)
            stale = False
            if doc.page_count:
                import fitz

                with fitz.open(stream=cached, filetype="pdf") as preview_doc:
                    stale = len(preview_doc) != doc.page_count
            if not stale:
                return Response(content=cached, media_type="application/pdf")
        except Exception:
            cached = None
        try:
            raw = await storage.get(doc.storage_key)
        except FileNotFoundError:
            raise HTTPException(status_code=404, detail="Document file not found")
        try:
            async with _PREVIEW_SEMAPHORE:
                # The converter runs in its own process group, so the timeout (and
                # a cancelled request) kills the real process, not just the await.
                pdf_bytes = await convert_office_to_pdf_async(
                    raw,
                    Path(doc.name).suffix or ".pptx",
                    timeout=settings.preview_timeout_seconds,
                )
        except TimeoutError:
            pdf_bytes = None
        if not pdf_bytes:
            if cached:
                return Response(content=cached, media_type="application/pdf")
            return Response(status_code=204)
        await storage.put(preview_key, pdf_bytes)
        return Response(content=pdf_bytes, media_type="application/pdf")


@router.get("/{document_id}/slides")
async def get_slides(
    document_id: str,
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    doc = await _get_doc(document_id, user_id, db, allow_demo=True)
    if doc.mime_type not in {PPT_MIME, PPTX_MIME}:
        raise HTTPException(status_code=400, detail="Document is not a presentation")
    try:
        raw = await get_storage().get(doc.storage_key)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Document file not found")
    pages = (
        await db.execute(
            select(DocPage).where(DocPage.document_id == document_id).order_by(DocPage.page_no)
        )
    ).scalars().all()
    return await asyncio.to_thread(extract_slide_deck, raw, doc.mime_type, list(pages))


@router.get("/{document_id}/events")
async def document_events(
    document_id: str,
    request: Request,
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    doc = await _get_doc(document_id, user_id, db, allow_demo=True)
    status = doc.status
    # Release DB connection immediately before entering long-lived Redis pubsub SSE loop.
    await db.close()

    async def stream():
        progress = STATUSES.index(status) * 20 if status in STATUSES else 0
        yield f"data: {json.dumps({'status': status, 'progress': progress})}\n\n"
        if status in {"ready", "failed"}:
            return
        redis = await _redis()
        channel = f"doc:{document_id}:events"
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


@router.post("/{document_id}/reprocess")
async def reprocess(document_id: str, user_id: str = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    doc = await get_visible_document(db, document_id, user_id, allow_demo=True)
    if doc.is_demo:
        raise HTTPException(status_code=403, detail="Demo documents cannot be reprocessed")
    # Starting a second run while one holds the lease would leave the document
    # reporting `uploaded` after the newer job declines to run.
    busy = await db.scalar(
        text(
            "SELECT processing_token IS NOT NULL AND processing_started_at "
            "> now() - (:stale * interval '1 second') FROM documents WHERE id = :id"
        ),
        {"stale": settings.document_processing_stale_seconds, "id": document_id},
    )
    if busy:
        raise HTTPException(
            status_code=409,
            detail={
                "error": {
                    "code": "document_processing",
                    "message": "This document is already being processed. Try again shortly.",
                }
            },
        )
    doc.status, doc.error = "uploaded", None
    doc.ocr_pages, doc.ocr_failed_pages = 0, 0
    await db.commit()
    with suppress(Exception):
        await get_storage().delete(f"{doc.storage_key}.preview.pdf")
    # A reprocessed document can produce different text, so cached project summaries go stale.
    with suppress(Exception):
        await cache_delete_prefix(f"msum:{user_id}:")
    await _enqueue("process_document", doc.id)
    return {"ok": True}


@router.delete("/{document_id}")
async def delete_document(document_id: str, user_id: str = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    # Lock the row so two deletes cannot both queue intents for the same object
    # and a delete cannot interleave with a reprocess that flips the status.
    result = await db.execute(
        select(Document)
        .where(Document.id == document_id, document_visibility_filter(user_id, allow_demo=True))
        .with_for_update()
    )
    doc = result.scalar_one_or_none()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    if doc.is_demo:
        raise HTTPException(status_code=403, detail="Demo documents cannot be deleted")
    storage = get_storage()
    _PREVIEW_LOCKS.pop(document_id, None)
    # Intents and the row removal commit together. If the commit fails, nothing
    # is lost: the row and the object are both still there.
    keys = [doc.storage_key, f"{doc.storage_key}.preview.pdf"]
    for key in keys:
        await storage_gc.queue_delete(db, key, "document-delete")
    await db.delete(doc)
    await db.commit()
    # The delete succeeds once the row is gone. A storage failure is retried by
    # the drainer, so the request does not fail on a transient backend error.
    with suppress(Exception):
        await storage_gc.drain_keys(db, storage, keys)
    with suppress(Exception):
        await cache_delete_prefix(f"msum:{user_id}:")
    return {"ok": True}
