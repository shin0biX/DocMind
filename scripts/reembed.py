"""Re-embed every stored chunk with the configured embedding provider.

Run after changing EMBEDDING_PROVIDER so old vectors do not pollute retrieval:

    PYTHONPATH=backend uv run python scripts/reembed.py
"""

from __future__ import annotations

import asyncio

from app.db import SessionLocal
from app.models import Chunk
from app.providers.embeddings import get_embedding_provider
from sqlalchemy import select


async def main() -> None:
    provider = get_embedding_provider()
    async with SessionLocal() as db:
        chunks = (await db.execute(select(Chunk))).scalars().all()
        for chunk in chunks:
            chunks_vec = await provider.embed([chunk.text])
            chunk.embedding = chunks_vec[0]
        await db.commit()
        print(f"re-embedded {len(chunks)} chunks with {type(provider).__name__}")


if __name__ == "__main__":
    asyncio.run(main())
