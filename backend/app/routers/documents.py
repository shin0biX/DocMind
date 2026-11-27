from __future__ import annotations

from fastapi import APIRouter, HTTPException

router = APIRouter(prefix="/documents", tags=["documents"])


@router.post("")
async def upload_documents():
    raise HTTPException(status_code=501, detail="M1: ingestion not implemented yet")


@router.get("")
async def list_documents():
    raise HTTPException(status_code=501, detail="M1: ingestion not implemented yet")


@router.get("/{document_id}")
async def get_document(document_id: str):
    raise HTTPException(status_code=501, detail="M1: ingestion not implemented yet")


@router.delete("/{document_id}")
async def delete_document(document_id: str):
    raise HTTPException(status_code=501, detail="M1: ingestion not implemented yet")