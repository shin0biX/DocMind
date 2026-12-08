# Recto — what this project does

Recto (formerly DocMind) is a **document workbench**: you upload documents, and every answer it gives you is tied to the page and sentence it came from. It is deliberately built as a document tool, not an AI chat app — no chat bubbles, no "trust me" answers, no answer without a source.

The core promise: **ask a document, get the page.**

---

## 1. The problem it solves

Asking an LLM about a 40-page contract or a 200-page report gives you plausible text with no way to check it. Recto is built around the opposite workflow:

1. Retrieval is **visible** — every page of every document is a tile, and the pages that actually hold the answer light up.
2. Every claim carries a **citation the server validated** against the retrieved sources, and clicking it jumps to the exact passage.
3. If the documents do not contain the answer, it says **NOT FOUND IN THIS DOCUMENT** instead of inventing one.
4. Each query shows **what it cost**, and spend is capped per user and per guest.

---

## 2. What a user can do

### Bring documents in
- **Upload** PDF, DOC/DOCX, PPT/PPTX, XLSX, RTF, Markdown, CSV/TSV, JSON/JSONL, HTML, XML, YAML, TXT/LOG, and images (PNG/JPEG/WEBP). Multi-file upload, drag-and-drop, per-file progress and status stamps.
- **Scanned and handwritten pages** are detected by their near-empty text layer and transcribed either by a vision model (`VISION_OCR`) or by Tesseract via `ocrmypdf` (`OCR_ENABLED`). Pages that yield nothing are stamped `SCANNED PAGE · NO TEXT LAYER`.
- **Projects / research folders**: group files into folders, upload straight into one, rename, add or remove files, and open a whole folder as one Q&A scope.
- Each document is parsed into **real page rows** (PDF) or **virtual ~2,500-character pages** (everything else), so page-level citation works for every format, not just PDF.

### Ask questions
- Ask across **one document or many**, with follow-ups kept in context (the last eight turns).
- The **Page Map** shows every page as a tile: `MATCHED` (used in the answer), `WARM` (retrieved but unused), `VIEWING` (open in the viewer), with a legend and keyboard navigation.
- The **viewer** renders the original PDF through pdf.js with highlight overlays at the cited bounding boxes; clicking a citation chip scrolls the page and flashes the exact passage. Non-PDF files get a text viewer with the cited character range marked.
- **Evidence Used** cards list the retrieved passages with page numbers; the **Evidence Inspector** shows the verified source, the before/after context, and per-sentence claim support.
- A **grounding pill** (`GROUNDED 2/3 CLAIMS` + 6 explicit component statuses: `supported | partial | unsupported | not_answerable | verification_failed | failed`), dashed underlines with `NO SOURCE` / `NOT SUPPORTED` / `UNVERIFIED` tags, and hybrid claim entailment mark unsupported or partly supported statements cleanly instead of hiding them.
- **Multi-part decomposition & abstention**: complex questions decompose into traceable components (`c1..c5`) merged into a bounded shared candidate pool so supported parts survive even when missing components abstain (`NOT FOUND IN THIS DOCUMENT` when nothing clears calibration).
- **General questions still work**: greetings, "who are you", or general knowledge go straight to the model with no citations and no document restriction (`CHAT_ALLOW_GENERAL=false` forces document-only answers). Routing is deterministic for obvious greetings and identity questions, then classified by the fast model using conversation history.

### Summarize and extract
- **Summary**: TL;DR, key points with page chips, and action items with owner/due. Works per document *and* across a whole project. Cached per (document, model, prompt version); one call for documents that fit in `SUMMARY_CONTEXT_TOKENS`, map-reduce above that.
- **Extraction**: invoice and contract presets, or a custom JSON-Schema field builder. Every field returns a value, a confidence (three squares), a page chip, and a **quote that the server fuzzy-matches against the page text**. An unmatched quote sets `verified=false` and drops confidence, so unverified fields are visibly hatched. Export to CSV or JSON.
- **Comparison**: pick two documents, get aligned points and contradictions side by side, with both passages shown in two viewers, exportable to Markdown or PDF.
- **Question banks**: upload a question paper, or generate/extract questions from a document, and let a background job answer the whole bank (max concurrency and retries configurable) with progress streamed to the UI.

### Work with the output
- Export a conversation or summary as **PDF or Markdown**; extraction as **CSV/JSON**; comparison as **Markdown/PDF**.
- **⌘K command palette**: switch document, new conversation, summarize, run an extraction, export.
- **History drawer** for past conversations (no permanent sidebar).
- **API drawer** with ready-to-copy `curl` commands for upload, streaming chat and extraction.
- **Settings** panel: light/dark/system theme, provider and model choice (open a per-user encrypted API key), live model discovery, separate chat / fast / vision-OCR models.
- **Accounts**: email + password (argon2), JWT access token in memory plus an httpOnly refresh cookie protected by double-submit CSRF + Origin checks on refresh/logout, guest sessions that expire in 24 hours (with access-token & background job expiry checks), email verification, password reset, and full account export / deletion. **API keys** (`rc_…`, legacy `dm_…` accepted) are SHA-256 hashed at rest, management-throttled, and shown once.

---

## 3. How an answer is produced

```
Question
  → intent routing (greeting / general / document)
  → standalone-question rewrite (fast model, last 4 turns)
  → hybrid retrieval
        vector search (pgvector HNSW, cosine)  ─┐
        lexical search (tsvector, ts_rank_cd)  ─┴→ Reciprocal Rank Fusion (k=60)
  → rerank (cross-encoder) or MMR (λ=0.7)
  → abstain if evidence is too weak (no LLM call, no charge)
  → prompt with numbered SOURCES, rules against inventing markers
  → stream tokens over SSE
  → validate markers → citations (chunk, page, bboxes, snippet)
  → grounding (supported / total sentences)
  → persist message, price the call, write the usage ledger
```

Retrieval is always owner-scoped: `(chunks.user_id = :me OR documents.is_demo) AND document_id = ANY(:ids)`. Document text is treated as hostile input: sources are delimited, the model gets no tools, and output is rendered as text.

Streaming uses SSE over POST with events for status, page heat, sources, tokens, citations, usage, done and error, plus a heartbeat every 15 seconds; aborting the client cancels generation.

---

## 4. Architecture

| Layer | Choice |
|---|---|
| API | Python 3.12, FastAPI, Pydantic v2, SQLAlchemy 2 async, Alembic |
| Database | Postgres + pgvector (HNSW cosine) + full-text search (tsvector/GIN) — one database, no separate vector store |
| Jobs | Redis + arq worker (ingest state machine, question banks, guest purge) — never FastAPI background tasks |
| Parsing | PyMuPDF, pdfplumber, python-docx, python-pptx, openpyxl, olefile, tiktoken, optional vision/Tesseract OCR |
| Providers | Thin `LLMProvider` / `EmbeddingProvider` / `Reranker` interfaces: Gemini, OpenAI-compatible (OpenAI, Groq, Ollama, OpenCode Go), Anthropic, local embeddings, and deterministic fakes |
| Web | React 18, Vite, TypeScript strict, Tailwind 3, TanStack Query, Zustand, pdf.js, cmdk |
| Storage | Interface with local filesystem and S3-compatible backends |
| Ops | Docker Compose, Makefile, GitHub Actions CI |

**Ingestion state machine:** `uploaded → parsing → (ocr) → chunking → embedding → ready`, with `failed` and a readable error. Jobs are idempotent, retried three times with backoff, restartable via reprocess, and progress is published to the UI over SSE.

**Chunking** is structure-aware: ~500 tokens with 50 overlap, split on paragraph then sentence boundaries (never mid-sentence), tables kept whole, headings promoted to section titles, and every chunk stores page range, character offsets and normalised bounding boxes. Embedding input carries a contextual header (`document name > section title`).

**Data model:** users, api_keys, documents, doc_pages, chunks, conversations, conversation_documents, messages, extractions, summaries, collections, question_banks, question_bank_items, user_model_settings, storage_gc, usage_ledger — all UUID-keyed, all cascading on delete, one Alembic migration per milestone (eleven so far, including `0011` per-document processing leases).

### Cost control
Every LLM and embedding call is metered into `usage_ledger` and priced from `prices.json`; unknown models show a dash instead of a fake number. Daily caps (`USER_DAILY_COST_CAP_USD`, `GUEST_DAILY_COST_CAP_USD`) are checked before spending, and a breach returns `429 budget_exceeded`.

---

## 5. Security and multi-tenancy

- Every query is scoped by owner; cross-user access returns **404**, never 403.
- Uploads are bounded during streaming, extension- **and** content-sniffed, checked for encrypted or over-limit PDFs, stored under random keys, and served as sandboxed attachments when HTML/XML. No URL fetching anywhere, so no SSRF.
- Guests get lower file/size/page limits and expire after 24 hours; a worker job purges them.
- Redis fixed-window rate limiting per IP and per credential; CORS allow-list; security headers and CSP on the web container; logs never contain document text or prompts.
- JWT secret is required at startup, placeholder secrets are rejected in production, passwords are argon2 hashes, API keys are stored hashed.

---

## 6. Evals

`evals/dataset.jsonl` holds **125** independently labelled questions across 12 synthetic corpus documents covering 20 question types and 8 formats (PDF, table PDF, Tesseract OCR PDF, DOCX, XLSX, PPTX, TXT, multi-format), alongside **76** labelled claims in `evals/claims.jsonl`. `make eval-gate` runs the deterministic CI regression gate, and `make eval-live` runs a 60-question stratified live benchmark.

Latest M7 baselines:
- **Offline Lexical (125 Q, `local` + `fake`)**: **98.1% Hit@5**, **100.0% Hit@10**, **0.890 MRR**, **0.0% false abstain**, **85.7% abstention accuracy**, **20.9 ms** median latency.
- **Live (`local` + `opencode-go`, 60 Q)**: **100.0% Hit@5**, **0.914 MRR**, **93.3% answer coverage**, **100.0% partial-answer accuracy**, **76.7% fully grounded accuracy** (`0` false fully grounded), **91.8% supported claims**, **100.0% citation validity**, **15.3 s** median latency; **93.4%** hybrid claim verifier accuracy (`0.0%` false support).

---

## 7. Operations

```bash
make up          # docker compose: api, worker, web, postgres, redis, minio
make down
make test        # pytest + vitest
make lint        # ruff + eslint
make eval        # retrieval / citation / faithfulness report
make backup      # database dump + storage archive + manifest with sha256
make restore DIR=backups/recto-<stamp> TARGET=postgresql://...
```

Local development without Docker runs the API, the arq worker and the Vite dev server separately (see README). Configuration is entirely environment-driven through `.env` (`DATABASE_URL`, `REDIS_URL`, provider keys, retrieval sizes, upload limits, OCR, caps, email provider, JWT/CORS), with `.env.example` documenting every variable.

**Demo mode** ships three synthetic documents (an invoice, a master services agreement, a technical report) with a cached replay, so a first visit shows the Page Map light up and the highlight draw in without spending a token.

---

## 8. What it deliberately is not

- Not a chatbot UI: no chat bubbles, no pill input, no sparkles.
- Not a vector database product: one Postgres does retrieval, storage and jobs.
- Out of scope: social login, billing, sharing documents between users, mobile apps, DOCX-to-PDF rendering, real-time collaboration.

---

## 9. Known gaps

- **Off-host destination & S3 runtime path:** the Docker Compose stack, TLS termination, worker crash recovery (`reap_stale_ingests`), scheduled backups (`launchd`/`systemd`), isolated remote restore verification (`scripts/restore_verify.sh`), S3 backup transport (`scripts/backup_s3.py`), and health/backup alerting (`scripts/monitor_alerts.py`) were all exercised through M11 (`docs/m10-*.md`, `docs/m11-*.md`) — **but** the S3 endpoint ran locally (`127.0.0.1:59111`), so pointing `BACKUP_S3_URI` at a genuinely remote bucket on separate hardware, plus `STORAGE_BACKEND=s3` and container OCR, still await target-environment validation.
- **Commercial cloud embeddings & CrossEncoder tabular calibration:** `OPENAI_API_KEY` and `GEMINI_API_KEY` remain unset locally (`MIN_SIMILARITY=0.30` cloud dense retrieval is unbenchmarked), and `RERANKER=local` (`ms-marco-MiniLM-L-6-v2`) exhibits negative logits on short key-value/XLSX tables (`docs/m7-evaluation-hardening.md`).
- **Browser file-picker upload & Playwright E2E:** M10 ran a live browser pass and API-mode TLS suite, while full Playwright E2E (`frontend/e2e`) has not yet been re-run post-M6/M10.
