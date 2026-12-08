# Recto

**Ask your documents. Get answers with validated citations.**

Recto is a document workbench: upload PDF, DOC/DOCX, PPT/PPTX, XLSX, RTF, Markdown, CSV/TSV, JSON/JSONL, HTML, XML, YAML, TXT/LOG files, or scanned images (PNG/JPEG/WEBP), organize files into **Projects / Research Folders** (uploading straight into folders, adding/removing files, renaming, or opening a whole folder together), ask grounded questions across one or multiple documents (with page-level evidence, a dedicated **Evidence Inspector**, and **Cross-Document Side-by-Side Comparison**), inspect structured outlines & key metrics, generate summaries, export reports to PDF/Markdown, and switch AI providers/models + API keys straight from Settings. It is deliberately built as a *document tool*, not an AI chat app — the Page Map makes retrieval visible and every claim is checked against its source. Questions are routed by intent: "who are you", greetings, small talk and general knowledge are answered normally; questions about the document rewrite follow-ups into standalone search queries and use hybrid retrieval with validated citations. Conversations keep the last eight turns as context, so follow-up questions work without repeating the whole question.

## Why it's different

1. **Page Map & Evidence-Linked Answers** — every page is a tile; the pages that hold the answer light up, and clicking `[n]` jumps straight to that document + page and highlights the bounding boxes.
2. **Evidence Inspector** — dedicated inspector showing verified source status, surrounding before/after context, and per-sentence claim grounding.
3. **Cross-Document Comparison** — compares claims between two documents, surfaces contradictions vs aligned points, and displays both passages in side-by-side PDF viewers.
4. **Projects & Folders** — create project folders in Library, upload or move files straight inside any folder, rename/edit descriptions, and open an entire project into multi-document Q&A.
5. **Cost per query & Evals** — shown in the UI with daily spend caps; retrieval and faithfulness are measured, not guessed.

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

- **API**: FastAPI, Pydantic v2, SQLAlchemy 2 async, Alembic (`0001`–`0011` incl. `storage_gc` and processing leases), token-gated `/metrics` + `/readyz` worker heartbeat.
- **Database**: Postgres 16 + pgvector (HNSW cosine) + full-text search (tsvector/GIN).
- **Jobs**: Redis + arq worker (state machine, retries, idempotent).
- **Parsing**: PyMuPDF, pdfplumber, python-docx, python-pptx, openpyxl, olefile, tiktoken, optional vision/Tesseract OCR.
- **Providers**: thin interfaces for LLM/embedding/reranker — native Google Gemini (`google-genai` Interactions + `embed_content`), OpenAI-compatible, Anthropic, local, and deterministic **fake** providers (the whole suite runs offline with `LLM_PROVIDER=fake EMBEDDING_PROVIDER=fake`).
- **Web**: React 18, Vite, TypeScript strict, Tailwind 3, TanStack Query, Zustand.

## Quick start

```bash
cp .env.example .env
make up        # docker compose up -d --build
```

- API: http://localhost:8000 (`/healthz`, `/readyz`)
- Web: http://localhost:5173

### Deploying the stack

M10 ran this path end to end on Docker 29.5 + Compose 5.8 and recorded the evidence in [docs/m10-compose-verification.md](docs/m10-compose-verification.md).

```bash
cp .env.example .env            # set JWT_SECRET, provider keys, COOKIE_SECURE=true in production
make up                         # docker compose up -d --build
docker compose ps               # all services healthy
curl -fsS localhost:8000/readyz # status ready, worker ok
```

**TLS**: terminate at the bundled nginx (`frontend/nginx.conf`) or your own proxy. Cookies are `Secure` when `COOKIE_SECURE=true`; refresh/logout require a CSRF token from the `csrf_token` cookie in `X-CSRF-Token`. Set `CORS_ORIGINS` to the exact public origin(s) — production refuses a wildcard. Verified locally with a self-signed CA: [docs/m10-tls-proxy-verification.md](docs/m10-tls-proxy-verification.md).

**Backups** (nightly, encrypted, verified by a real restore):

```bash
BACKUP_DIR=/srv/recto/backups BACKUP_KEY_FILE=/etc/recto/backup.key \
BACKUP_S3_URI=s3://<bucket>/<prefix> BACKUP_S3_ENDPOINT_URL=https://… \
BACKUP_S3_ACCESS_KEY=… BACKUP_S3_SECRET_KEY=… BACKUP_REQUIRE_OFFSITE=1 \
  scripts/backup_deploy.sh                       # pg_dump + object volume + per-object sha256 + encrypted copy

BACKUP_DIR=... BACKUP_KEY_FILE=... MONITOR=1 \
  scripts/install_backup_schedule.sh             # daily backup + 15-min alerts (launchd / systemd)

# prove the copy is restorable, from the copy itself
BACKUP_DIR=... BACKUP_KEY_FILE=... STAMP=recto-YYYYMMDD-HHMMSS \
BACKUP_S3_URI=s3://<bucket>/<prefix> scripts/restore_verify.sh
```

Every run re-downloads the uploaded artefacts and compares SHA-256 before it reports success, and `BACKUP_REQUIRE_OFFSITE=1` makes a missing copy fail the run (exit `3`). Set `BACKUP_S3_OBJECT_LOCK=1` to require a bucket that can enforce immutability. `scripts/monitor_alerts.py` watches backup age, off-site coverage, restore verification, readiness, worker heartbeat, stuck leases and disk, writing `alerts.json` and exiting non-zero on a critical alert. The transport and restore path are verified (`docs/m11-backup-offsite.md`); a genuinely remote bucket is still required before the 24 h RPO is met.

**Operations**: [docs/m10-operations-runbook.md](docs/m10-operations-runbook.md) covers startup/shutdown, upgrade, migration, worker recovery, storage reconciliation, secret rotation and incident response. Scrape `/metrics` on the API port (nginx returns 404 for it on the public site).

### Scanned and handwritten pages

Pages with almost no text layer are rendered to images and transcribed by the configured vision model, so handwriting, stamps and photographed notes become searchable text. Only the pages that need it are sent, so digital PDFs cost nothing extra.

```dotenv
VISION_OCR=true
VISION_MODEL=            # empty = use LLM_MODEL_CHAT
```

`ocrmypdf`/Tesseract remains available as a second pass for pages the vision model leaves empty:

```bash
brew install ocrmypdf        # macOS: includes Tesseract and Ghostscript
```

```dotenv
OCR_ENABLED=true
```

Pages where both produce no usable text are stamped in the viewer as `SCANNED PAGE · NO TEXT LAYER`.

### Supported formats

Recto validates uploads by both extension and file content (magic bytes / ZIP / OLE2 headers) and creates real or virtual (~2,500 char) pages for:

- **PDF** (`.pdf`): PyMuPDF word/bbox reading-order extraction, pdfplumber Markdown tables, plus vision + Tesseract OCR fallback for scanned or image-heavy pages.
- **Word & Rich Text** (`.docx`, `.doc`, `.rtf`): body-order paragraphs, headings, and Markdown tables (`.doc` prefers `soffice`/`textutil`/`antiword` with a pure-Python `olefile` fallback).
- **Presentations & Spreadsheets** (`.pptx`, `.ppt`, `.xlsx`): slide-per-page text + speaker notes, positioned 16:9 slide previews (with optional LibreOffice `soffice` exact-layout PDF preview or structured slide-card fallback), and sheet-by-sheet Markdown tables.
- **Structured & Plain Text** (`.md`, `.markdown`, `.txt`, `.log`, `.csv`, `.tsv`, `.json`, `.jsonl`, `.html`, `.htm`, `.xml`, `.yaml`, `.yml`).
- **Images** (`.png`, `.jpg`, `.jpeg`, `.webp`): transcribed via vision OCR / Tesseract and previewed inline beside extracted text.

### Structure-aware parsing

PDF text layers are usually a stream of visual lines, which used to merge a whole page into one chunk. The parser now recognises section headings (`Answers (Short Questions)`, `Q. No. Long Answer Questions`, `Unit 3: …`) even when the PDF splits them over several lines (`Q.` / `No.` / `Short Answer Questions`), and gives every numbered item its own paragraph and chunk. Asked for "the answer to short question 8", retrieval pulls the exact `8.` item from the short-answers section instead of a nearby blob.

### Test with Google Gemini

Recto includes native Google Gemini LLM (`google-genai` Interactions API) and embedding (`gemini-embedding-2`) providers:

```dotenv
LLM_PROVIDER=gemini
EMBEDDING_PROVIDER=gemini
GEMINI_API_KEY=your_gemini_api_key
LLM_MODEL_CHAT=gemini-4-hydrogen
LLM_MODEL_FAST=gemini-4-hydrogen
EMBEDDING_MODEL=gemini-embedding-2
EMBEDDING_DIM=1536
```

Restart the API and worker (and run `scripts/reembed.py` if switching embeddings on existing documents).

### Test with OpenCode Go

Use your Go API key with any Go text model, including free models. Recto sends the required `x-opencode-session` header and a `recto/0.1` user agent.

```dotenv
LLM_PROVIDER=opencode-go
OPENCODE_API_KEY=your_go_api_key
OPENCODE_BASE_URL=https://opencode.ai/inference/go/openai/v1
LLM_MODEL_CHAT=hy4-flash-free
LLM_MODEL_FAST=hy4-flash-free
EMBEDDING_PROVIDER=fake
```

Restart the API and worker. Model IDs come from `https://opencode.ai/inference/go/v1/models`.

### Test with local Ollama

Start Ollama and pull a model, then set `.env`:

```dotenv
LLM_PROVIDER=ollama
OLLAMA_BASE_URL=http://127.0.0.1:11434/v1
LLM_MODEL_CHAT=gemma4:12b
LLM_MODEL_FAST=gemma4:12b
EMBEDDING_PROVIDER=fake
```

Restart the API and worker. No API key is required.

### Test with Groq

Groq's OpenAI-compatible API is supported. In `.env`, set:

```dotenv
LLM_PROVIDER=groq
GROQ_API_KEY=your_groq_key
GROQ_BASE_URL=https://api.groq.com/openai/v1
LLM_MODEL_CHAT=llama-3.3-70b-versatile
LLM_MODEL_FAST=llama-3.1-8b-instant
EMBEDDING_PROVIDER=fake
```

Restart the API and worker. Embeddings can remain fake for a quick LLM test. Model availability can change; check the [Groq model list](https://console.groq.com/docs/models).

For local development without Docker, set `DATABASE_URL`, `REDIS_URL`, and `JWT_SECRET` (see `.env.example`), then run the API, worker and web separately:

```bash
PYTHONPATH=backend uv run uvicorn app.main:app --host 127.0.0.1 --port 8000
PYTHONPATH=backend uv run arq app.worker.WorkerSettings
cd frontend && npm run dev -- --host 127.0.0.1
```

The Vite dev server proxies `/api` and `/healthz` to `127.0.0.1:8000`.

## Answers beyond the document

Not every question is about a file. Each message is routed before retrieval:

- **Document questions** ("what is the invoice total", "who is the vendor") use hybrid retrieval and return claim-verified citations: each sentence is checked against the text of the chunks it cites (numbers, currency and dates first, then one batched entailment call), invented markers are stripped from the stream, and statements the evidence does not support stay visible under a "not verified against the cited sources" notice instead of being silently removed.
- **General questions** ("what is the capital of Japan", "explain what an API is", greetings, "who are you") stream straight from the model with the last four turns as context. They carry no citations and are not limited to the upload.

Routing is deterministic for obvious greetings and identity questions, then classified by the fast model with conversation history, so follow-ups stay on topic. Set `CHAT_ALLOW_GENERAL=false` to force every answer to come from documents.

## Embeddings

The default `EMBEDDING_PROVIDER=local` is a real, offline vector-space model (signed feature hashing over words and bigrams, L2-normalised to `EMBEDDING_DIM`). It needs no key and no download, and it makes semantic-ish vector search work out of the box next to Postgres full-text search. `fake` remains available for deterministic tests; `openai` uses any OpenAI-compatible `/embeddings` endpoint.

After switching the provider, re-embed stored chunks so old vectors do not pollute retrieval:

```bash
PYTHONPATH=backend uv run python scripts/reembed.py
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

Summarize & Export (PDF / Markdown):
```bash
curl -X POST http://localhost:8000/api/v1/documents/<ID>/summarize \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{}'

curl -L http://localhost:8000/api/v1/documents/<ID>/summarize/export?format=pdf \
  -H "Authorization: Bearer $TOKEN" -o summary.pdf

curl -L http://localhost:8000/api/v1/conversations/<CONV_ID>/export?format=pdf \
  -H "Authorization: Bearer $TOKEN" -o chat-report.pdf
```

### Settings, Appearance & AI Models UI

Open **SETTINGS** from the Library or Workbench header (or `⌘K`) to choose **Light / Dark / System** theme (stored in `dm_theme`, or use the quick header toggle), switch between **OpenCode Go**, **Google Gemini**, **OpenAI**, **Anthropic Claude**, **Groq**, **Ollama**, or **Fake**, supply or change a per-user encrypted API key, fetch live models (`POST /api/v1/models/discover`), and configure separate **Chat**, **Fast**, and **Vision OCR** models cleanly (`GET/PUT/DELETE /api/v1/models/settings`).

All routes are under `/api/v1`; errors use `{"error": {"code", "message"}}`. Auth uses a JWT access token (15 min, in memory) + refresh httpOnly cookie (CSRF-protected on refresh/logout); API keys (`rc_…`, legacy `dm_…` accepted) use `X-API-Key` and are SHA-256 hashed at rest.

## Security notes

- Every query is scoped by owner (`POST /conversations` also verifies `document_ids` ownership); cross-user access returns **404**, never 403.
- Deleting documents or conversations cascades across Postgres tables (`0005_cascade_fks`) and deletes stored files together.
- Document text is untrusted: sources are delimited, the model has no tools, output is rendered as text only, and `GET /documents/{id}/file` serves active HTML/XML uploads as sandboxed attachments with `X-Content-Type-Options: nosniff`.
- Uploads are bounded during streaming (`MAX_UPLOAD_MB=100` for accounts, `GUEST_MAX_UPLOAD_MB=50` for guests, nginx `client_max_body_size 250m`), extension/content sniffed, checked for encrypted or over-limit PDFs, and assigned random storage keys; no URL fetching anywhere (no SSRF).
- Spend caps and guest quotas (`GUEST_MAX_FILES`, `GUEST_MAX_UPLOAD_MB`, `GUEST_MAX_PAGES`) are enforced before expensive operations; guests expire after 24h and are purged by the worker cron job.
- Redis fixed-window rate limiting (`RATE_LIMIT_PER_MIN`) guards `/api/v1` per IP and per auth credential.
- Production mode rejects placeholder `JWT_SECRET` or wildcard `CORS_ORIGINS`; Nginx sets `nosniff`, `DENY`, `Referrer-Policy`, `Permissions-Policy`, and strict CSP headers on the web container.

## Evals

`evals/dataset.jsonl` contains **125** independently labelled questions across 12 synthetic corpus documents in [evals/corpus.py](evals/corpus.py) covering 20 question types and 8 format slices (`pdf`, `pdf_table`, `scanned_pdf` OCR, `docx`, `xlsx`, `pptx`, `txt`, `multi_format`), preserving the frozen M1 (`30` Q) and M6 (`80` Q) baselines untouched ([evals/README.md](evals/README.md)). Claim verification is measured separately against **76** labelled claims (`evals/claims.jsonl`) across 8 entailment categories.

Commands:
- `make eval` / `make eval-gate`: deterministic offline benchmark and CI regression gate against [evals/baseline-m7-offline.json](evals/baseline-m7-offline.json).
- `make eval-live`: stratified 60-question live LLM + `hybrid` claim benchmark.
- `uv run python evals/run_evals.py --mode offline --reranker local --out-dir evals/reports --out-stem m7-offline-crossencoder`: local `CrossEncoder` (`ms-marco-MiniLM-L-6-v2`) comparison run.

Latest M7 benchmarks ([docs/m7-evaluation-hardening.md](docs/m7-evaluation-hardening.md), [evals/reports/m7-cost-latency.md](evals/reports/m7-cost-latency.md)):
- **Offline Lexical 125-Q (`local` + `fake` + `lexical`)** ([m7-offline-report.md](evals/reports/m7-offline-report.md)): **98.1% Hit@5**, **100.0% Hit@10**, **0.890 MRR**, **99.2% component retrieval recall**, **85.7% abstention accuracy**, **0.0% false-abstain rate**, **88.8% citation precision**, **20.9 ms** median latency.
- **Offline CrossEncoder 125-Q (`local` + `fake` + `ms-marco-MiniLM-L-6-v2` rev `233902d`)** ([m7-offline-crossencoder.md](evals/reports/m7-offline-crossencoder.md)): **96.2% citation precision**, **95.2% abstention accuracy** (100% boilerplate trap detection), **74.0% Hit@5 / 26.0% false-abstain** due to negative MS-MARCO logits on short key-value/tabular files (`115.1 ms` median).
- **Live Stratified 60-Q (`local` + `opencode-go` `iceman-contributor-free`)** ([m7-live-report.md](evals/reports/m7-live-report.md)): **100.0% Hit@5**, **0.914 MRR**, **99.0% component retrieval recall**, **93.3% answer coverage**, **100.0% partial-answer accuracy**, **76.7% fully grounded accuracy** (**0** false fully grounded), **91.8% supported claims**, **100.0% citation validity**, **15.3 s** median latency, **$0.000000** observed free-tier cost (`$0.000391`/query projected on `gpt-4o-mini`).
- **Independent Claim Verifier (76 cases, `hybrid`)**: **93.4% accuracy**, **0.0% false support**, **1.3% false reject** (vs `51.3%` accuracy / `32.9%` false support for `lexical`).

![Recto M7 Live Evaluation Chart](evals/reports/m7-live-report.png)

## Status

See [PROGRESS.md](PROGRESS.md) for milestone status, [STATUS.md](STATUS.md) for the consolidated M1–M10 done/left snapshot, [docs/m10-operations-runbook.md](docs/m10-operations-runbook.md) for production operations, and [DECISIONS.md](DECISIONS.md) for recorded implementation choices.
