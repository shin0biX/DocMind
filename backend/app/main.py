from __future__ import annotations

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
from app.services.ratelimit import check_rate_limit, client_identifiers
from app.services.storage import get_storage
from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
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


@app.middleware("http")
async def rate_limit_middleware(request: Request, call_next):
    if request.url.path.startswith("/api/v1"):
        host = request.client.host if request.client else "unknown"
        if host in {"127.0.0.1", "::1"}:
            forwarded = (request.headers.get("x-forwarded-for") or "").split(",")[0].strip()
            if forwarded:
                host = forwarded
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


@app.get("/healthz")
async def healthz():
    return {"status": "ok", "app": settings.app_name}


@app.get("/readyz")
async def readyz():
    pg_ok = False
    redis_ok = False
    storage_ok = False
    try:
        async with SessionLocal() as db:
            await db.execute(text("SELECT 1"))
            pg_ok = True
    except Exception:
        pg_ok = False

    redis_client = None
    try:
        redis_client = Redis.from_url(settings.redis_url)
        redis_ok = bool(await redis_client.ping())
    except Exception:
        redis_ok = False
    finally:
        if redis_client is not None:
            try:
                await redis_client.aclose()
            except Exception:
                pass

    try:
        await get_storage().check()
        storage_ok = True
    except Exception:
        storage_ok = False

    if pg_ok and redis_ok and storage_ok:
        return {"status": "ready", "postgres": "ok", "redis": "ok", "storage": "ok"}
    return JSONResponse(
        status_code=503,
        content={
            "error": {"code": "not_ready", "message": "Dependencies unavailable"},
            "postgres": "ok" if pg_ok else "error",
            "redis": "ok" if redis_ok else "error",
            "storage": "ok" if storage_ok else "error",
        },
    )
