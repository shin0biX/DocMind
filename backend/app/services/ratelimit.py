from __future__ import annotations

import hashlib
import time

from app.config import settings
from redis.asyncio import Redis


def rate_limit_key(scope: str, identifier: str, *, now: float | None = None) -> str:
    bucket = int((now or time.time()) // 60)
    return f"rl:{scope}:{identifier}:{bucket}"


async def check_rate_limit(
    identifier: str,
    *,
    scope: str = "api",
    limit: int | None = None,
    redis_client: Redis | None = None,
) -> tuple[bool, int]:
    """Increment and check per-minute Redis counter. Fails open if Redis is unavailable."""
    cap = settings.rate_limit_per_min if limit is None else limit
    if cap <= 0:
        return True, 0
    key = rate_limit_key(scope, identifier)
    owns_client = redis_client is None
    client = redis_client or Redis.from_url(settings.redis_url)
    try:
        count = int(await client.incr(key))
        if count == 1:
            await client.expire(key, 65)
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
