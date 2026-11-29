from __future__ import annotations

from contextlib import asynccontextmanager

from app.config import settings
from app.routers import (
    api_keys,
    auth,
    chat,
    conversations,
    documents,
    extractions,
    question_bank,
    summaries,
    usage,
)
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: verify config is loadable (already done at import).
    yield
    # Shutdown: nothing yet.


app = FastAPI(title=settings.app_name, lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in settings.cors_origins.split(",") if o.strip()],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api/v1")
app.include_router(documents.router, prefix="/api/v1")
app.include_router(chat.router, prefix="/api/v1")
app.include_router(summaries.router, prefix="/api/v1")
app.include_router(extractions.router, prefix="/api/v1")
app.include_router(conversations.router, prefix="/api/v1")
app.include_router(api_keys.router, prefix="/api/v1")
app.include_router(question_bank.router, prefix="/api/v1")
app.include_router(usage.router, prefix="/api/v1")


@app.get("/healthz")
async def healthz():
    return {"status": "ok", "app": settings.app_name}


@app.get("/readyz")
async def readyz():
    return {"status": "ready"}