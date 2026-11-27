from __future__ import annotations

import uuid
from pathlib import Path

from app.db import get_db
from app.deps import get_current_user
from app.models import Document
from app.services.ingest import sha256, validate_upload
from app.services.storage import get_storage
from app.worker import WorkerSettings
from arq import create_pool
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter(prefix="/documents", tags=["documents"])


@router.post("")
async def upload_documents(
    files: list[UploadFile] = File(...),
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    storage = get_storage()
    created = []
    for upload in files:
        data = await upload.read()
        try:
            mime = validate_upload(data, upload.filename or "file")
        except ValueError as exc:
            raise HTTPException(status_code=415, detail=str(exc))
        digest = sha256(data)
        existing = await db.execute(
            select(Document).where(Document.user_id == user_id, Document.file_hash == digest)
        )
        doc = existing.scalar_one_or_none()
        if doc:
            created.append({"id": doc.id, "name": doc.name, "status": doc.status})
            continue
        key = f"{user_id}/{uuid.uuid4()}{Path(upload.filename or 'file').suffix}"
        await storage.put(key, data)
        doc = Document(
            id=str(uuid.uuid4()), user_id=user_id, name=Path(upload.filename or "file").name,
            mime_type=mime, size_bytes=len(data), file_hash=digest, storage_key=key,
            status="uploaded",
        )
        db.add(doc)
        await db.commit()
        redis = await create_pool(WorkerSettings.redis_settings)
        await redis.enqueue_job("process_document", doc.id)
        created.append({"id": doc.id, "name": doc.name, "status": doc.status})
    return created


@router.get("")
async def list_documents(user_id: str = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Document).where(Document.user_id == user_id))
    docs = result.scalars().all()
    return [
        {"id": d.id, "name": d.name, "status": d.status, "page_count": d.page_count,
         "chunk_count": d.chunk_count, "is_demo": d.is_demo}
        for d in docs
    ]


@router.get("/{document_id}")
async def get_document(document_id: str, user_id: str = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Document).where(Document.id == document_id, Document.user_id == user_id)
    )
    doc = result.scalar_one_or_none()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    return {"id": doc.id, "name": doc.name, "status": doc.status, "error": doc.error,
            "page_count": doc.page_count, "chunk_count": doc.chunk_count}


@router.delete("/{document_id}")
async def delete_document(document_id: str, user_id: str = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Document).where(Document.id == document_id, Document.user_id == user_id)
    )
    doc = result.scalar_one_or_none()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    if doc.is_demo:
        raise HTTPException(status_code=403, detail="Demo documents cannot be deleted")
    await get_storage().delete(doc.storage_key)
    await db.delete(doc)
    await db.commit()
    return {"ok": True}
