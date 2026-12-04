from __future__ import annotations

import json
import logging
from typing import Any

from app.config import settings
from app.services.ratelimit import shared_redis

logger = logging.getLogger(__name__)


async def get_json(key: str) -> Any | None:
    """Read a JSON value from Redis. Returns None when Redis is unavailable or the value is missing."""
    client = shared_redis()
    if client is None:
        return None
    try:
        raw = await client.get(key)
    except Exception:
        logger.debug("cache_read_failed key=%s", key, exc_info=True)
        return None
    if raw is None:
        return None
    try:
        return json.loads(raw)
    except (TypeError, ValueError):
        return None


async def set_json(key: str, value: Any, ttl_seconds: int | None = None) -> bool:
    """Store a JSON value in Redis with a TTL. Best-effort: a Redis outage never fails the request."""
    client = shared_redis()
    if client is None:
        return False
    ttl = settings.summary_cache_ttl_seconds if ttl_seconds is None else ttl_seconds
    try:
        await client.set(key, json.dumps(value), ex=ttl if ttl > 0 else None)
    except Exception:
        logger.debug("cache_write_failed key=%s", key, exc_info=True)
        return False
    return True


async def delete_prefix(prefix: str) -> int:
    """Drop every cached value under a prefix (used when a document is reprocessed or deleted)."""
    client = shared_redis()
    if client is None:
        return 0
    removed = 0
    try:
        async for key in client.scan_iter(match=f"{prefix}*", count=200):
            removed += int(await client.delete(key))
    except Exception:
        logger.debug("cache_delete_prefix_failed prefix=%s", prefix, exc_info=True)
    return removed


async def delete(key: str) -> None:
    client = shared_redis()
    if client is None:
        return
    try:
        await client.delete(key)
    except Exception:
        logger.debug("cache_delete_failed key=%s", key, exc_info=True)
