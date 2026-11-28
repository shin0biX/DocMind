# DocMind

**Ask your documents. Get answers with validated citations.**

DocMind is a document workbench: upload PDF, DOCX or TXT files, then ask questions (with page-level evidence), get structured summaries, and extract structured fields with provenance. It is deliberately built as a *document tool*, not an AI chat app — the Page Map makes retrieval visible and every claim is checked against its source.

## Why it's different

1. **Page Map** — every page is a tile; the pages that hold the answer light up.
2. **Validated citations** — the server checks every `[n]` marker against retrieved chunks; unsupported sentences are flagged.
3. **Extraction with provenance** — each field has a value, confidence, and a verified source quote.
4. **Cost per query** — shown in the UI with daily spend caps.
5. **Evals** — retrieval and faithfulness are measured, not guessed.

## Architecture

```mermaid
flowchart LR
  U[User] --> W[Web / React]
  W --> API[FastAPI API]
  API --> PG[(Postgres + pgvector)]
  API --> R[(Redis)]
  API --> S[Storage: local / S3]
  API --> P[LLM / Embedding providers]
  R --> WK[arq Worker]
  WK --> PG
  WK --> S
  WK --> P
```

- **API**: FastAPI, Pydantic v2, SQLAlchemy 2 async, Alembic.
- **Database**: Postgres 16 + pgvector (HNSW cosine) + full-text search (tsvector/GIN).
- **Jobs**: Redis + arq worker (state machine, retries, idempotent).
- **Parsing**: PyMuPDF, pdfplumber, python-docx, tiktoken, optional OCR.
- **Providers**: thin interfaces for LLM/embedding/reranker — OpenAI-compatible, Anthropic, local, and deterministic **fake** providers (the whole suite runs offline with `LLM_PROVIDER=fake EMBEDDING_PROVIDER=fake`).
- **Web**: React 18, Vite, TypeScript strict, Tailwind 3, TanStack Query, Zustand.

## Quick start

```bash
cp .env.example .env
make up        # docker compose up -d --build
```

- API: http://localhost:8000 (`/healthz`, `/readyz`)
- Web: http://localhost:5173

For local development without Docker, set `DATABASE_URL`, `REDIS_URL`, and `JWT_SECRET` (see `.env.example`), then:

```bash
cd backend && uv run uvicorn app.main:app --reload
cd frontend && npm run dev
```

## API examples

Upload (multi-file):
```bash
curl -X POST http://localhost:8000/api/v1/documents \
  -H "Authorization: Bearer $TOKEN" \
  -F "files=@invoice.pdf" -F "files=@contract.pdf"
```

Ask (SSE stream):
```bash
curl -N -X POST http://localhost:8000/api/v1/chat \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"document_ids":["<ID>"],"question":"What is the total?"}'
```

Extract:
```bash
curl -X POST http://localhost:8000/api/v1/documents/<ID>/extract \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"preset":"invoice"}'
```

All routes are under `/api/v1`; errors use `{"error": {"code", "message"}}`. Auth uses a JWT access token (15 min, in memory) + refresh httpOnly cookie; API keys use `X-API-Key` and are hashed at rest.

## Security notes

- Every query is scoped by owner; cross-user access returns **404**, never 403.
- Document text is untrusted: sources are delimited, the model has no tools, and output is rendered as text only.
- Uploads are size/extension/MIME sniffed; storage keys are random; no URL fetching anywhere (no SSRF).
- Spend caps are enforced per user and per guest before any LLM/embedding call. Guests expire after 24h.
- Secrets come only from env; JWT secret is required at startup.

## Evals

`evals/dataset.jsonl` contains 30 questions over the three demo documents (including 5+ unanswerable). `make eval` runs them and writes `evals/report.md` plus a chart. CI runs a small fake-provider subset. See `evals/report.md` for the latest results.

## Status

See [PROGRESS.md](PROGRESS.md) for milestone status and [DECISIONS.md](DECISIONS.md) for recorded implementation choices.
