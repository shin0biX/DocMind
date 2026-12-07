from __future__ import annotations

import asyncio
import hashlib
import time
import weakref

from app.config import settings
from redis.asyncio import Redis

_REDIS_POOLS: weakref.WeakKeyDictionary[asyncio.AbstractEventLoop, dict[str, tuple[object, Redis]]] = (
    weakref.WeakKeyDictionary()
)


def _shared_redis(dsn: str) -> Redis | None:
    try:
        loop = asyncio.get_running_loop()
    except RuntimeError:
        return None
    by_dsn = _REDIS_POOLS.setdefault(loop, {})
    factory = Redis.from_url
    cached = by_dsn.get(dsn)
    if cached is not None and cached[0] is factory:
        return cached[1]
    client = factory(dsn)
    by_dsn[dsn] = (factory, client)
    return client


def shared_redis() -> Redis | None:
    """A pooled Redis client for the running event loop, or None outside a loop."""
    return _shared_redis(settings.redis_url)


def rate_limit_key(
    scope: str, identifier: str, *, now: float | None = None, window_seconds: int = 60
) -> str:
    """A bucket key. The window is part of the key so different windows never share
    a counter, and the bucket number makes old keys expire on their own."""
    window = max(int(window_seconds), 1)
    bucket = int((now or time.time()) // window)
    return f"rl:{scope}:{identifier}:{window}:{bucket}"


async def check_rate_limit(
    identifier: str,
    *,
    scope: str = "api",
    limit: int | None = None,
    window_seconds: int = 60,
    redis_client: Redis | None = None,
) -> tuple[bool, int]:
    """Increment and check per-minute Redis counter. Fails open if Redis is unavailable."""
    cap = settings.rate_limit_per_min if limit is None else limit
    if cap <= 0:
        return True, 0
    key = rate_limit_key(scope, identifier, window_seconds=window_seconds)
    owns_client = False
    client = redis_client or _shared_redis(settings.redis_url)
    if client is None:
        client = Redis.from_url(settings.redis_url)
        owns_client = True
    try:
        if hasattr(client, "pipeline"):
            async with client.pipeline(transaction=False) as pipe:
                pipe.incr(key)
                pipe.expire(key, window_seconds + 5, nx=True)
                results = await pipe.execute()
            count = int(results[0])
        else:
            count = int(await client.incr(key))
            if count == 1:
                await client.expire(key, window_seconds + 5)
        return count <= cap, count
    except Exception:
        return True, 0
    finally:
        if owns_client:
            try:
                await client.aclose()
            except Exception:
                pass


def client_identifiers(client_host: str | None, auth_header: str | None, api_key: str | None) -> list[str]:
    ids = [f"ip:{client_host or 'unknown'}"]
    secret = api_key or auth_header
    if secret:
        digest = hashlib.sha256(secret.encode()).hexdigest()[:16]
        ids.append(f"tok:{digest}")
    return ids
