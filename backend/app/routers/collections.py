from __future__ import annotations

import uuid

from app.db import get_db
from app.deps import get_current_user
from app.models import Collection, CollectionDocument, Document
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import delete, desc, select
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter(prefix="/collections", tags=["collections"])


class CollectionCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=120)
    description: str | None = Field(default=None, max_length=500)
    document_ids: list[str] = Field(default_factory=list)


class CollectionUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=120)
    description: str | None = Field(default=None, max_length=500)
    document_ids: list[str] | None = None


class CollectionDocIn(BaseModel):
    document_id: str


async def _validate_accessible_docs(
    db: AsyncSession,
    user_id: str,
    document_ids: list[str],
) -> list[str]:
    unique_ids = list(dict.fromkeys(document_ids))
    if not unique_ids:
        return []
    rows = (
        await db.execute(
            select(Document.id).where(
                Document.id.in_(unique_ids),
                (Document.user_id == user_id) | (Document.is_demo.is_(True)),
            )
        )
    ).scalars().all()
    if len(rows) != len(unique_ids):
        raise HTTPException(status_code=404, detail="Document not found")
    return unique_ids


async def _serialize_collection(db: AsyncSession, col: Collection) -> dict:
    doc_ids = (
        await db.execute(
            select(CollectionDocument.document_id)
            .where(CollectionDocument.collection_id == col.id)
            .order_by(CollectionDocument.created_at)
        )
    ).scalars().all()
    ids = [str(d) for d in doc_ids]
    return {
        "id": col.id,
        "name": col.name,
        "description": col.description,
        "document_ids": ids,
        "document_count": len(ids),
        "created_at": col.created_at.isoformat() if col.created_at else "",
    }


async def _get_owned_collection(db: AsyncSession, collection_id: str, user_id: str) -> Collection:
    col = await db.get(Collection, collection_id)
    if not col or col.user_id != user_id:
        raise HTTPException(status_code=404, detail="Collection not found")
    return col


@router.get("")
async def list_collections(
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    collections = (
        await db.execute(
            select(Collection)
            .where(Collection.user_id == user_id)
            .order_by(desc(Collection.created_at))
        )
    ).scalars().all()
    if not collections:
        return []
    links = (
        await db.execute(
            select(CollectionDocument.collection_id, CollectionDocument.document_id)
            .where(CollectionDocument.collection_id.in_([c.id for c in collections]))
            .order_by(CollectionDocument.created_at)
        )
    ).all()
    by_col: dict[str, list[str]] = {}
    for cid, did in links:
        by_col.setdefault(str(cid), []).append(str(did))
    return [
        {
            "id": col.id,
            "name": col.name,
            "description": col.description,
            "document_ids": by_col.get(col.id, []),
            "document_count": len(by_col.get(col.id, [])),
            "created_at": col.created_at.isoformat() if col.created_at else "",
        }
        for col in collections
    ]


@router.post("")
async def create_collection(
    body: CollectionCreate,
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    name = body.name.strip()
    if not name:
        raise HTTPException(status_code=400, detail="Collection name is required")
    doc_ids = await _validate_accessible_docs(db, user_id, body.document_ids)
    col = Collection(
        id=str(uuid.uuid4()),
        user_id=user_id,
        name=name,
        description=body.description.strip() if body.description else None,
    )
    db.add(col)
    for did in doc_ids:
        db.add(CollectionDocument(collection_id=col.id, document_id=did))
    await db.commit()
    await db.refresh(col)
    return await _serialize_collection(db, col)


@router.patch("/{collection_id}")
async def update_collection(
    collection_id: str,
    body: CollectionUpdate,
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    col = await _get_owned_collection(db, collection_id, user_id)
    if body.name is not None:
        cleaned = body.name.strip()
        if not cleaned:
            raise HTTPException(status_code=400, detail="Collection name cannot be empty")
        col.name = cleaned
    if body.description is not None:
        col.description = body.description.strip() or None
    if body.document_ids is not None:
        doc_ids = await _validate_accessible_docs(db, user_id, body.document_ids)
        await db.execute(
            delete(CollectionDocument).where(CollectionDocument.collection_id == col.id)
        )
        for did in doc_ids:
            db.add(CollectionDocument(collection_id=col.id, document_id=did))
    await db.commit()
    return await _serialize_collection(db, col)


@router.post("/{collection_id}/documents")
async def add_document_to_collection(
    collection_id: str,
    body: CollectionDocIn,
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    col = await _get_owned_collection(db, collection_id, user_id)
    await _validate_accessible_docs(db, user_id, [body.document_id])
    existing = await db.get(CollectionDocument, (col.id, body.document_id))
    if not existing:
        db.add(CollectionDocument(collection_id=col.id, document_id=body.document_id))
        await db.commit()
    return await _serialize_collection(db, col)


@router.delete("/{collection_id}/documents/{document_id}")
async def remove_document_from_collection(
    collection_id: str,
    document_id: str,
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    col = await _get_owned_collection(db, collection_id, user_id)
    await db.execute(
        delete(CollectionDocument).where(
            CollectionDocument.collection_id == col.id,
            CollectionDocument.document_id == document_id,
        )
    )
    await db.commit()
    return await _serialize_collection(db, col)


@router.delete("/{collection_id}")
async def delete_collection(
    collection_id: str,
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    col = await _get_owned_collection(db, collection_id, user_id)
    await db.delete(col)
    await db.commit()
    return {"ok": True}
