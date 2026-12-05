"""Repair chunk page ranges from their word boxes.

An earlier ingestion version stored every chunk with ``page_start = 1`` while the word
boxes and ``page_end`` were correct. Citations, the Page Map and the viewer jump all read
``page_start``, so those documents highlight page 1 no matter where the answer is.

Re-processing each document fixes it, but this repairs existing rows in place (no
re-parse, no re-embed):

    PYTHONPATH=backend uv run python scripts/repair_chunk_pages.py --dry-run
    PYTHONPATH=backend uv run python scripts/repair_chunk_pages.py
"""

from __future__ import annotations

import argparse
import asyncio

from app.db import SessionLocal
from sqlalchemy import text

LO = "(SELECT min((b->>'page')::int) FROM json_array_elements(c.bboxes) b)"
HI = "(SELECT max((b->>'page')::int) FROM json_array_elements(c.bboxes) b)"
STALE = f"c.page_start <> {LO} OR c.page_end <> {HI}"

COUNT_SQL = text(f"SELECT count(*) FROM chunks c WHERE json_array_length(c.bboxes) > 0 AND ({STALE})")
FIX_SQL = text(
    f"UPDATE chunks c SET page_start = {LO}, page_end = {HI} "
    f"WHERE json_array_length(c.bboxes) > 0 AND ({STALE})"
)


async def main() -> None:
    parser = argparse.ArgumentParser(description="Backfill chunk page ranges from word boxes.")
    parser.add_argument("--dry-run", action="store_true", help="Report affected rows only.")
    args = parser.parse_args()

    async with SessionLocal() as db:
        stale = (await db.execute(COUNT_SQL)).scalar_one()
        print(f"chunks with mismatched page ranges: {stale}")
        if args.dry_run or not stale:
            return
        await db.execute(FIX_SQL)
        await db.commit()
        print(f"repaired {stale} chunks")


if __name__ == "__main__":
    asyncio.run(main())
