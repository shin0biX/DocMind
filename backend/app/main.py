from __future__ import annotations

import ipaddress
import time
from contextlib import asynccontextmanager
from uuid import uuid4

import structlog
from app.config import settings
from app.db import SessionLocal, engine
from app.routers import (
    account,
    api_keys,
    auth,
    chat,
    collections,
    compare,
    conversations,
    documents,
    extractions,
    models,
    question_bank,
    summaries,
    usage,
)
from app.services import metrics
from app.services.ratelimit import check_rate_limit, client_identifiers, shared_redis
from app.services.storage import get_storage
from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, PlainTextResponse
from redis.asyncio import Redis
from sqlalchemy import text

logger = structlog.get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        yield
    finally:
        await engine.dispose()


app = FastAPI(title=settings.app_name, lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in settings.cors_origins.split(",") if o.strip()],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def _error_payload(code: str, message: str) -> dict:
    return {"error": {"code": code, "message": message}}


def _trusted_proxies() -> list[ipaddress.IPv4Network | ipaddress.IPv6Network]:
    networks = []
    for item in settings.trusted_proxy_cidrs.split(","):
        item = item.strip()
        if not item:
            continue
        try:
            networks.append(ipaddress.ip_network(item, strict=False))
        except ValueError:
            continue
    return networks


def client_ip(request: Request) -> str:
    """The caller's address, unwrapping proxy headers only from trusted peers.

    nginx appends the address it saw to X-Forwarded-For, so walking the chain
    from right to left and stopping at the first untrusted hop cannot be spoofed
    by a client that sends its own X-Forwarded-For. Without a trusted peer the
    header is ignored entirely.
    """
    peer = request.client.host if request.client else "unknown"
    networks = _trusted_proxies()
    if not networks:
        return peer

    def is_trusted(value: str) -> bool:
        try:
            address = ipaddress.ip_address(value)
        except ValueError:
            return False
        return any(address in network for network in networks)

    if not is_trusted(peer):
        return peer

    chain = [p.strip() for p in (request.headers.get("x-forwarded-for") or "").split(",") if p.strip()]
    chain.append(peer)
    for candidate in reversed(chain):
        if not is_trusted(candidate):
            return candidate
    return chain[0]


@app.middleware("http")
async def rate_limit_middleware(request: Request, call_next):
    if request.url.path.startswith("/api/v1"):
        host = client_ip(request)
        identifiers = client_identifiers(
            host,
            request.headers.get("authorization"),
            request.headers.get("x-api-key"),
        )
        for ident in identifiers:
            allowed, _ = await check_rate_limit(ident, scope="api")
            if not allowed:
                return JSONResponse(
                    status_code=429,
                    content=_error_payload("rate_limited", "Rate limit exceeded. Try again shortly."),
                    headers={"Retry-After": "60"},
                )
    return await call_next(request)


@app.exception_handler(HTTPException)
async def http_exception_handler(_request: Request, exc: HTTPException):
    if isinstance(exc.detail, dict) and isinstance(exc.detail.get("error"), dict):
        payload = exc.detail
    else:
        code = f"http_{exc.status_code}"
        if exc.status_code == 401:
            code = "unauthorized"
        elif exc.status_code == 404:
            code = "not_found"
        elif exc.status_code == 409:
            code = "conflict"
        elif exc.status_code == 415:
            code = "unsupported_media_type"
        elif exc.status_code == 429:
            code = "rate_limited"
        payload = _error_payload(code, str(exc.detail))
    return JSONResponse(status_code=exc.status_code, content=payload, headers=exc.headers)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(_request: Request, exc: RequestValidationError):
    msg = "; ".join(f"{'.'.join(str(x) for x in e['loc'])}: {e['msg']}" for e in exc.errors())
    return JSONResponse(status_code=422, content=_error_payload("validation_error", msg))


@app.middleware("http")
async def request_context(request: Request, call_next):
    """Tag every request with an id so a 500 in the logs can be traced to one call."""
    request_id = request.headers.get("x-request-id") or uuid4().hex[:12]
    request.state.request_id = request_id
    structlog.contextvars.bind_contextvars(request_id=request_id)
    try:
        response = await call_next(request)
    finally:
        structlog.contextvars.clear_contextvars()
    response.headers["X-Request-ID"] = request_id
    return response


@app.middleware("http")
async def metrics_middleware(request: Request, call_next):
    """Record count, status class and latency keyed by the route template."""
    started = time.monotonic()
    metrics.inflight(1)
    try:
        response = await call_next(request)
    finally:
        metrics.inflight(-1)
    route = request.scope.get("route")
    template = getattr(route, "path", None) or "unmatched"
    metrics.inc(
        "recto_http_requests_total",
        method=request.method,
        route=template,
        status=f"{response.status_code // 100}xx",
    )
    metrics.observe(
        "recto_http_request_duration_seconds",
        time.monotonic() - started,
        method=request.method,
        route=template,
    )
    if response.status_code == 401:
        metrics.inc("recto_auth_failures_total", route=template)
    elif response.status_code == 429:
        metrics.inc("recto_rate_limited_total", route=template)
    return response


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    request_id = getattr(request.state, "request_id", None)
    # Path/method/type only: never the body, the prompt or any document text.
    logger.exception(
        "unhandled_error",
        request_id=request_id,
        method=request.method,
        path=request.url.path,
        exc_type=type(exc).__name__,
    )
    payload = _error_payload("internal_error", "Internal server error")
    if request_id:
        payload["error"]["request_id"] = request_id
    return JSONResponse(status_code=500, content=payload)


app.include_router(account.router, prefix="/api/v1")
app.include_router(auth.router, prefix="/api/v1")
app.include_router(documents.router, prefix="/api/v1")
app.include_router(chat.router, prefix="/api/v1")
app.include_router(summaries.router, prefix="/api/v1")
app.include_router(extractions.router, prefix="/api/v1")
app.include_router(conversations.router, prefix="/api/v1")
app.include_router(api_keys.router, prefix="/api/v1")
app.include_router(question_bank.router, prefix="/api/v1")
app.include_router(usage.router, prefix="/api/v1")
app.include_router(models.router, prefix="/api/v1")
app.include_router(collections.router, prefix="/api/v1")
app.include_router(compare.router, prefix="/api/v1")


WORKER_HEARTBEAT_KEY = "worker:heartbeat"


@app.get("/healthz")
async def healthz():
    """Liveness only: the process accepted a request. No dependency is consulted."""
    return {"status": "ok", "app": settings.app_name}


async def _worker_status(redis_client) -> tuple[str, float | None]:
    """Age of the worker heartbeat, or (status, None) when unreadable."""
    if redis_client is None:
        return "unknown", None
    try:
        raw = await redis_client.get(WORKER_HEARTBEAT_KEY)
    except Exception:
        return "error", None
    if raw is None:
        return "stale", None
    try:
        value = raw.decode() if isinstance(raw, bytes) else str(raw)
        age = max(0.0, time.time() - float(value))
    except (TypeError, ValueError):
        return "stale", None
    if age > settings.worker_heartbeat_ttl_seconds:
        return "stale", age
    return "ok", age


@app.get("/readyz")
async def readyz(strict: int = 0):
    """Dependency readiness, distinguishing hard and degraded dependencies.

    Postgres and storage are required to serve any request. Redis and the worker
    are not: rate limiting and the summary cache fail open, and reads/answers do
    not need Redis. They are reported as `degraded` rather than turning a working
    API into a 503. `?strict=1` keeps the all-or-nothing behaviour for callers
    that want it.
    """
    pg_ok = False
    try:
        async with SessionLocal() as db:
            await db.execute(text("SELECT 1"))
            pg_ok = True
    except Exception:
        pg_ok = False

    redis_client = None
    redis_ok = False
    worker_state = "unknown"
    worker_age: float | None = None
    try:
        redis_client = shared_redis() or Redis.from_url(settings.redis_url)
        redis_ok = bool(await redis_client.ping())
        if redis_ok:
            worker_state, worker_age = await _worker_status(redis_client)
    except Exception:
        redis_ok = False
    finally:
        # Pooled clients are reused across requests and must not be closed here.
        pass

    try:
        await get_storage().check()
        storage_ok = True
    except Exception:
        storage_ok = False

    body = {
        "postgres": "ok" if pg_ok else "error",
        "redis": "ok" if redis_ok else "error",
        "storage": "ok" if storage_ok else "error",
        "worker": worker_state,
        "providers": {
            "llm": settings.llm_provider,
            "embeddings": settings.embedding_provider,
            "reranker": settings.reranker,
        },
    }
    if worker_age is not None:
        body["worker_heartbeat_age_seconds"] = round(worker_age, 1)

    degraded = not redis_ok or worker_state in {"stale", "error", "unknown"}
    hard_failure = not pg_ok or not storage_ok
    if strict:
        hard_failure = hard_failure or degraded

    if hard_failure:
        return JSONResponse(
            status_code=503,
            content={
                "error": {"code": "not_ready", "message": "Dependencies unavailable"},
                **{k: v for k, v in body.items() if k != "providers"},
            },
        )
    return {"status": "degraded" if degraded else "ready", **body}


@app.get("/metrics")
async def scrape_metrics(request: Request):
    """Prometheus text exposition. Optional bearer/X-Metrics-Token gate."""
    if not settings.metrics_enabled:
        raise HTTPException(status_code=404, detail="Not found")
    if settings.metrics_token:
        supplied = request.headers.get("x-metrics-token") or ""
        auth = request.headers.get("authorization") or ""
        if auth.lower().startswith("bearer "):
            supplied = supplied or auth.split(" ", 1)[1].strip()
        if supplied != settings.metrics_token:
            raise HTTPException(status_code=401, detail="Invalid metrics token")

    extra: list[str] = []
    try:
        async with SessionLocal() as db:
            rows = (await db.execute(
                text("SELECT status, count(*) FROM documents GROUP BY status")
            )).all()
            for status_name, count in rows:
                extra.append(f'recto_documents_by_status{{status="{status_name}"}} {int(count)}')
            pending = await db.scalar(text("SELECT count(*) FROM storage_gc"))
            extra.append(f"recto_storage_gc_pending {int(pending or 0)}")
            stale = await db.scalar(
                text(
                    "SELECT count(*) FROM documents WHERE processing_token IS NOT NULL "
                    "AND processing_started_at < now() - (:stale * interval '1 second')"
                ),
                {"stale": settings.document_processing_stale_seconds},
            )
            extra.append(f"recto_documents_stale_processing {int(stale or 0)}")
    except Exception:
        metrics.inc("recto_metrics_collection_errors_total")

    redis_client = shared_redis()
    if redis_client is not None:
        try:
            depth = await redis_client.zcard("arq:queue")
            extra.append(f"recto_ingest_queue_depth {int(depth)}")
        except Exception:
            pass
        state, age = await _worker_status(redis_client)
        extra.append(
            f'recto_worker_heartbeat{{state="{state}"}} {1 if state == "ok" else 0}'
        )
        if age is not None:
            extra.append(f"recto_worker_heartbeat_age_seconds {age:g}")

    return PlainTextResponse(metrics.render(extra), media_type="text/plain; version=0.0.4")
