from __future__ import annotations

from arq import create_pool
from arq.connections import RedisSettings

from app.config import settings


async def process_document(ctx, document_id: str):
    """M1: ingestion state machine will live here."""
    raise NotImplementedError("M1: ingestion not implemented")


class WorkerSettings:
    functions = [process_document]
    redis_settings = RedisSettings.from_dsn(settings.redis_url)
    max_jobs = 4
