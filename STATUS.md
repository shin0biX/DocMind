# DocMind — Project Status (What's Done & What's Left)

_Snapshot as of 2026-12-04 · latest commit on `main`_

---

## Current Verification & Runtime Snapshot

- **Backend lint (`ruff check backend evals scripts`):** Clean (`All checks passed!`)
- **Backend tests (`PYTHONPATH=backend .venv/bin/pytest -q`):** **103 passed**
- **Frontend lint (`cd frontend && npm run lint`):** Clean
- **Frontend unit tests (`cd frontend && npm test`):** **12 passed** (`Vitest`)
- **Frontend build (`cd frontend && npm run build`):** Clean (`tsc --noEmit && vite build`)
- **Frontend E2E (`cd frontend && npm run e2e`):** **19 passed** (`Playwright`)
- **Offline eval baseline (`evals/report.md`):** 30 questions (21 answerable, 9 unanswerable) — **90.5% Hit@5**, **0.802 MRR**, **100.0% citation validity**, **100.0% supported-claim rate**, **66.7% abstention accuracy**, **0.0% false abstain**, **3.9 ms** median latency
- **Live API eval (`evals/run_evals.py --mode api`, 2026-12-05, after the harness fix):** **57.1% Hit@5**, **0.536 MRR**, **100.0% citation validity**, **77.3% supported-claim rate**, **88.9% abstention accuracy**, **38.1% false abstain**, **3984 ms** median latency. The earlier 38.1% was not the model: the harness evaluated the seeded demo rows (globally readable, un-ownable) that were ingested days earlier by a chunker that wrote `page_start = 1` for every chunk, so every gold page above 1 was unreachable by construction. Offline stays the canonical committed baseline (`evals/report.md`).
- **Local / Wi-Fi dev stack:** Live on `http://10.191.24.154:5173/` (Vite `0.0.0.0:5173`, proxying `/api`, `/healthz`, `/readyz` to FastAPI `0.0.0.0:8000` + `arq` worker + local Postgres & Redis); new Wi-Fi guests default to the configured server `opencode-go` key and `iceman-contributor-free` (with configured fallback models)

---

## What's Done

### 1. Core Architecture, Auth & Multi-Tenancy
- **FastAPI + Postgres + pgvector + Redis + `arq`:** Async SQLAlchemy 2, Alembic migrations (`0005` deferrable `ON DELETE CASCADE`, `0006` encrypted user model settings, `0007` folder collections), `pgvector` HNSW cosine + Postgres `tsvector` GIN full-text search, pooled Redis rate limiting, and `/healthz` + `/readyz` dependency probes (`postgres`, `redis`, `storage`).
- **Auth & API keys:** Email/password registration/login (`argon2`), in-memory JWT + `httpOnly` `refresh_token` rotation (`POST /api/v1/auth/refresh`), 24-hour guest sessions + purge job, and hashed `X-API-Key` / Bearer `dm_...` API keys. Strict owner-or-demo scoping (`404` across tenants).
- **Providers & Config:** Pluggable `LLMProvider`, `EmbeddingProvider`, and `Reranker` supporting `opencode-go` / OpenAI-compatible (with `json_object` fallback), Anthropic, Gemini (`google-genai`), Ollama, `local` embeddings/reranker, and `fake` offline providers. Config-driven `LLM_FALLBACK_MODELS` failover (`FallbackLLMProvider`) handles upstream 429 limits, and per-user `user_model_settings` stores Fernet-encrypted API keys cleanly.

### 2. Document Ingestion, Parsing & OCR
- **Multi-format parsing (`backend/app/services/parsers.py`, `ingest.py`):** Supports PDF (PyMuPDF + `pdfplumber` bordered grids + `fitz.find_tables` booktabs tables interleaved in visual order while rejecting TOC leader dots), DOCX, PPT/PPTX (nested group shapes, tables, speaker notes, `ExportHiddenSlides: true` LibreOffice visual preview PDF + Slide View), XLSX, CSV/TSV, JSON/JSONL, HTML/XML/YAML, RTF, Markdown, plain text, and images (PNG/JPEG/WebP).
- **OCR & legacy text cleanup (`backend/app/services/font_cleanup.py`):** Vision OCR with `OCR_CONCURRENCY`, per-page DPI retry + `ocr_failed` tracking, and local Tesseract TSV confidence filtering fallback; converts legacy Kruti Dev / DevLys / Wingdings text to clean Unicode across PPTX, PDF, and Slide View.
- **Structure-aware chunking (`backend/app/services/chunking.py`):** Token-bounded chunking with overlap tracking per `(sentence, page_no)`, markdown table preservation, word-box union normalized `bboxes`, page-absolute char offsets, and SSE ingest progress events (`/documents/{id}/events`).

### 3. Hybrid Retrieval, Grounded Chat & Multi-File Workspaces
- **Multi-file & fair per-document retrieval (`backend/app/services/retrieval.py`):** `LocalEmbeddingProvider` indexes surface tokens, morphological stems, and raw/stemmed bigrams. Multi-document queries use `ROW_NUMBER() OVER (PARTITION BY document_id ...)` windowing (`VECTOR_PER_DOC_SQL`, `LEXICAL_PER_DOC_SQL`, `LEXICAL_OR_PER_DOC_SQL`) and two-pass `_balance_multi_doc` so large decks cannot crowd out single-page PDFs, certificates, or images.
- **Study & Overview modes:** Broad multi-file overview prompts (`OVERVIEW_RE`) sample every file in scope (`_sample_all_documents`); comprehensive prompts (`COMPREHENSIVE_RE`, e.g., `"Teach me this document..."`) load ordered chunks across the entire document up to `STUDY_CONTEXT_TOKENS` paired with `TEACH_SYSTEM_PROMPT`.
- **Grounded SSE Chat & Citations (`backend/app/routers/chat.py`, `citations.py`, `EvidenceInspector.tsx`):** Query rewriting for multi-turn follow-ups, intent routing (general chat vs document QA), abstention when evidence is weak, SSE heartbeats (`15s`), validated markers mapped to chunks/pages/bboxes, claim-level grounding counts, and an Evidence Inspector tab with neighbor-chunk context.
- **Projects / Folders & Visual Viewers (`Library.tsx`, `App.tsx`, `Viewer.tsx`, `PageMap.tsx`):** Folder-style Projects hide filed documents from root Library & unfiled sidebars, auto-file uploads inside an open project, and provide a `PageMap` rail, PDF canvas viewer with `pdf.js` shims, PPTX Slide/Preview viewer, text/image viewer, side-by-side Compare split view, Dark/Light theme, `⌘K` command palette, and Settings modal.

### 4. Summary, Outline, Compare & Exports
- **Single & multi-file Summaries (`backend/app/routers/summaries.py`, `Summary.tsx`):** Map-reduce summarization cached per document plus `POST /api/v1/summaries/multi` (balanced token budgets across all selected project files) and `ALL N FILES` / `ACTIVE FILE` UI toggle with jump-to-file/page key points.
- **Outline & Compare (`Outline.tsx`, `Compare.tsx`):** Outline adapts to the currently viewed document and lets users switch across every file in the Project (`WORKSPACE FILES`); Compare defaults to and groups active Project files cleanly.
- **PDF & Markdown Exports (`backend/app/services/pdf_export.py`):** Conversation and Summary exports render Markdown headings, nested lists, bold/italic/code, tables, citation pills, word-bounded titles/snippets, deduplicated headlines, and full Unicode/Devanagari scripts cleanly via `pymupdf.Story`.
- **Additional backend APIs (already implemented):** `POST /documents/{id}/extract` + presets/custom schema quote verification + CSV/JSON exports (`backend/app/routers/extractions.py`), and question-bank extraction/solving (`backend/app/routers/question_bank.py`).

---

## What's Left

### Priority 1 — Evaluation, Pricing & Retrieval Calibration
- **Eval harness staleness (fixed 2026-12-05):** API mode now ingests its own `eval-<sha>-<name>.pdf` copies (never the seeded demo rows), ignores `is_demo` documents, reprocesses anything it reuses and fails loudly if ingestion does not finish. That alone moved API Hit@5 from 38.1% to 57.1%.
- **Remaining API-vs-offline gap (57.1% vs 90.5%):** measured, not guessed. The local embedding provider is a hashed bag-of-words (no neural model in the repo), so cosines on relevant chunks sit at 0.00–0.15 while `LOCAL_MIN_SIMILARITY=0.12`, and the score does not separate answerable from unanswerable questions (`0.153` on an unanswerable vs `0.037` on an answerable). Postgres `websearch_to_tsquery` AND-semantics also yields zero strict lexical rows for most questions, so `_has_strong_lexical_match` (needs 2 of the question's content tokens in one row) rejects the relaxed hits. Next: either add a neural local embedder / real embeddings key, or replace the absolute cosine floor with a rank-margin abstain gate — both must be validated on the 9 unanswerable questions so precision does not regress.
- **Live-provider evaluation (`evals/run_evals.py --mode api`):** API eval harness was exercised end-to-end on the running local stack (2026-12-05 smoke run). **Still left:** run a stable/controlled real-provider pass and refresh committed `evals/report.md` + `evals/report.png` as the canonical live baseline (smoke result was noisy/provider-sensitive).
- **Tune abstention & semantic retrieval:** Unanswerable abstention in offline mode is `66.7%` (false-abstain `0.0%`). A stricter lexical-match gate was prototyped in `evals/run_evals.py` but regressed answerable retrieval on this small synthetic dataset; **not committed**. Next: tune against real/provider evals and/or neural embeddings + `RERANKER=local`.
- **Populate `backend/prices.json`:** **Done (baseline).** Added per-1M-token USD entries (free/local/fake models at `0`, plus common hosted model placeholders/rates). Verify/adjust rates for the exact deployed production models before relying on spend caps/badges.

### Priority 2 — Workspace Parity & UX Polish
- **N-way multi-doc comparison:** Compare is still limited to pairs (with MD/PDF export). Extend to 3+ documents if the workflow needs it.
- **Multi-file Summary + export E2E:** Covered for Summary scope toggling, Outline all-files aggregation and Compare export; Chat/Summary PDF *download bytes* are still only exercised through the backend export tests, not Playwright.

### Priority 3 — Production Deployment & Shared-Access Hardening
- **Backups are manual.** `make backup` works and a restore has been verified, but nothing schedules it; add a cron/systemd timer or a `pg_dump` sidecar with the same retention on the deployment host.
- **Production Compose deployment (`make up`):** Docker is not available in this environment, so Compose runtime could not be validated here. `docker-compose.yml` exists; next step is to validate `make up` end-to-end on a Docker host (Nginx static frontend, multi-worker uvicorn, arq, Postgres, Redis, MinIO S3).
- **HTTPS / TLS & secure cookies:** Terminate TLS via Caddy/Nginx/Cloudflare Tunnel before exposing beyond trusted local Wi-Fi, and enable `COOKIE_SECURE=true` + restricted `CORS_ORIGINS`.
- **Shared-instance quota guardrails:** When guests share the host's configured API key (`OPENCODE_API_KEY`), add an optional access passcode/invite check or tighter global guest spend/request caps to prevent quota exhaustion on public/shared networks.


## Work Log (2026-12-05, local) — account lifecycle, tracing, backups

- **Export**: `GET /auth/me/export` returns one JSON file (account, documents with metadata, conversations with messages, extractions, summaries, collections, usage totals). `EXPORT MY DATA` in the account panel downloads it.
- **Delete**: `DELETE /auth/me` removes rows (messages, conversations, banks, extractions, collections, API keys, model settings, ledger, documents) then the stored files, clears the refresh cookie and returns the count. `DELETE ACCOUNT` asks twice in the panel ("cannot be undone") and lands on a fresh guest session.
- **Revocation bug fixed**: `get_current_user` never checked that the token's user still exists, so a deleted account's access token kept working for its full 15 minutes. It now loads the user and returns 401 when missing — covered by the lifecycle test and verified live (`/usage` and `/documents` return 401 right after deletion).
- **Tracing**: every response carries `X-Request-ID` (inbound id reused), structured logs bind it via `structlog.contextvars`, and a 500 response includes `error.request_id` so a user can quote one id. The unhandled-error log records request id, method, path and exception type only — never bodies or document text.
- **Backups**: `scripts/backup.sh` (also `make backup`) writes `docmind.dump` (custom format, pgvector DDL excluded), `storage.tar.gz` and a `manifest.txt` with sizes and a sha256, then prunes to `BACKUP_KEEP` runs. `scripts/restore.sh` (also `make restore`) refuses to target the configured live database, verifies the pgvector extension before touching anything rather than leaving a half-built schema, and prints row counts afterwards. Verified end to end: backup → restore into a scratch database → identical counts (101 users, 31 documents, 303 chunks, 290 messages), storage archive extracts 41 files.

## Work Log (2026-12-05, local) — email delivery and verification

- `app/services/email.py`: one `send_email` behind three providers — `smtp` (stdlib `smtplib`), `resend` (HTTP, `httpx`), and `console` (development: logs the message and keeps it in an in-memory outbox). No new dependency; nothing raises into a request, a failed send just returns False.
- Email verification: `users.email_verified_at` / `email_verify_hash` / `email_verify_expires_at` (migration `0009`), `POST /auth/verify/request` (60 s cooldown) and `POST /auth/verify` (single use, expires in 24 h), `verification_sent` on register, `email_verified` on `/usage`. Registration still works with no mail account — verification is soft, it only matters for reset delivery.
- Password reset now emails the link whenever a provider is configured and never returns the token then; with no provider it keeps the development inline-token behaviour. `POST /auth/password/forgot` also has a 60 s per-address Redis cooldown so it cannot be used to spray mail.
- UI: the account panel shows `EMAIL VERIFIED` / `EMAIL NOT VERIFIED` with a `VERIFY EMAIL` button, and `/?verify=<token>` confirms the address, strips the query string and opens the panel with a confirmation.
- Verified live against a server started with `EMAIL_PROVIDER=console`: register → link in the log → verify (usage flips to `email_verified: true`, reuse 400) → forgot (`delivered: true`, `reset_token: null`) → reset from the emailed link → old password 401, new password 200.

## Work Log (2026-12-04, local) — password reset

- `POST /auth/password/forgot` mints a single-use reset token (sha256 stored, 30 min TTL, same response for unknown emails) and `POST /auth/password/reset` sets the new password, signs the caller in and bumps `users.session_version` so refresh tokens from before the reset stop working. Migration `0008_password_reset`.
- Account modal: `FORGOT PASSWORD?` on the sign-in tab → email → new password + confirmation, with a mismatch check and an 8 character minimum. A `?reset=<token>` link opens the new-password form directly and cleans the query string once used.
- Development builds return the token because no email provider is configured yet; production returns nothing and logs a warning. Adding an email provider later only fills in that branch (email verification can use the same plumbing).
- Verified live in Chromium: register → forgot → `RESET LINK READY` → new password → dialog closes signed in → old password 401, new password 200, reused/bogus token 400. Tests: `test_password_reset_flow` (claims enumeration safety, single use, stale refresh rejection) and two e2e specs.

## Work Log (2026-12-04, local) — auth pass

- Registration and login were verified working against the API and in a real browser, which exposed the actual defects: the Account modal looked identical before and after signing in (no email, no sign-out), and anything uploaded as a guest was left behind on the guest session when you created an account.
- `POST /auth/register` now claims the caller's guest content (documents, chunks, conversations, extractions, question banks, collections) when the request carries a guest token, and returns the counts; signing in to an existing account never merges. `GET /usage` returns `email`, and the Account modal shows `SIGNED IN AS <email>` with `SIGN OUT` (which drops both tokens and starts a fresh guest) plus a success notice when files were moved.
- Verified live end to end in Chromium: guest upload → register → the file is in the new account, modal shows `SIGNED IN AS … · 1 UPLOADED FILE MOVED TO IT`; sign out returns to a guest without that file; signing back in restores it; a wrong password shows `Invalid credentials`. Added `backend` test for claiming/tenancy/`usage.email` and `e2e/auth.spec.ts` for the signed-in state and sign-out.

## Work Log (2026-12-04, local) — Android phone pass

- Audited the app at **360×740** (Galaxy-class) and **412×915** (Pixel-class) in a live browser and fixed what the measurements showed: header collision at 360px (brand wordmark now hides under 640px, actions compact to 40px), Page Map legend clipping (wraps), page-nav row wrapping (label is `nowrap`, arrows compact), EXTRACT being scrolled out of the mobile tab strip (helpers now a 3×2 grid of 44px tabs), and the layout being cut by Android's URL bar (`dvh` heights with `vh` fallback + `interactive-widget=resizes-content` + safe-area padding on the sheet). Page tiles are 44px wide and the back/theme buttons 40px on phones.
- Verified by measurement at both widths: `document.body.scrollWidth === viewport width` on all six tabs, no element escaping its container, header has no overlapping children, tab targets are 44px, and the workspace root equals the visual viewport height.

## Work Log (2026-12-04, local) — workspace gaps

- **Extract tab shipped:** `features/extract/Extract.tsx` wires the existing extraction API into the workspace: INVOICE / CONTRACT / CUSTOM chips, a custom schema builder (name, type, description rows), RUN, per-field value + confidence squares + verified page chip + quote, a hatched warning for unverified quotes, and CSV/JSON export. Reachable from the tab strip and `⌘K`.
- **Project-wide Outline:** `ALL N FILES` in the Outline tab loads every ready project file's pages on demand, groups sections and detected figures by file, and jumps into the right document/page.
- **E2E coverage:** new `e2e/extract_project.spec.ts` covers the extract flow (incl. request payload + CSV export request), Compare `EXPORT MD`, and Outline `ALL FILES` inside a project — 12 Playwright tests now, up from 9.
- **Mobile audit at 390×844 (live preview):** fixed the PDF page being clipped horizontally (`Viewer.tsx` wrapper `max-w-full`), the EXTRACT tab being pushed out of the visible tab strip (all six tabs now fit with tighter mobile padding), and the Library header's `SETTINGS · model` chip overflowing the bar (truncated). Verified by screenshot at 390px: header, page map, bottom-sheet tabs, Extract panel and library all lay out without overflow.
- **Live-provider eval pass (30 questions, `--mode api`):** completed against the local stack — 38.1% Hit@5, 0.381 MRR, **100% citation validity**, 94.7% supported-claim rate, 88.9% abstention accuracy, 38.1% false-abstain, 3820 ms median, $0.000. Reproduces the earlier smoke exactly, so it is a stable measurement, but it is far below the 90.5% offline Hit@5. Canonical `evals/report.md` / `report.png` were **not** overwritten (offline baseline restored); the live parity gap is the next retrieval investigation.

## Work Log (2026-12-04, local)

- **Multi-file Summary caching:** `POST /api/v1/summaries/multi` now serves repeat requests from Redis (`services/cache.py`) with `cached: true`, keyed by owner + sorted document fingerprints + model + `prompt_version` + title, TTL `SUMMARY_CACHE_TTL_SECONDS` (86400). `refresh: true` regenerates; `POST /documents/{id}/reprocess` and `DELETE` clear the owner's `msum:` keys. Cache failures degrade to a normal generation. Verified live: first call `cached=false`, repeat `cached=true`, reordered ids still a hit, refresh regenerates, 0 `msum:` keys remain after deleting the documents.
- **Compare exports:** new `POST /api/v1/compare/export` (`format=md|pdf`) with `build_compare_markdown` / `build_compare_pdf` in `services/pdf_export.py`, plus `EXPORT MD` / `EXPORT PDF` buttons in `Compare.tsx`. Verified live: Markdown report content and a 68 KB `%PDF` response.
- Re-ran checks after the change: `ruff` clean, `pytest -q` **96 passed** (incl. new cache-hit/refresh and compare-export tests), frontend `lint` clean, Vitest **12 passed**, `npm run build` clean.

## Work Log (2026-12-05, local)

- Re-ran full local verification: `ruff` clean, `pytest -q` **95 passed**, frontend lint clean, Vitest **12 passed**, frontend build clean.
- Populated `backend/prices.json` with per-1M-token USD entries for configured/free models and common hosted model IDs (previously `{}`) so cost accounting has a real lookup table.
- Exercised live API eval harness against the running local stack (`PYTHONPATH=backend .venv/bin/python evals/run_evals.py --mode api`). Run completed end-to-end but results were provider-sensitive/noisy vs offline baseline; did **not** overwrite committed canonical `evals/report.md` / `evals/report.png`.
- Prototyped a stricter offline lexical-abstention guard in `evals/run_evals.py`; it improved some unanswerable cases but regressed answerable retrieval on the small synthetic dataset, so the experiment was reverted (not committed).
- **Not completed in this pass (blocked/remaining):** canonical live-provider eval refresh, multi-file summary caching (partial local attempt reverted), Outline all-files aggregation + Compare export, extraction UI surface, new Playwright E2E cases + mobile audit, Docker Compose/TLS/shared-access hardening validation (no Docker in this environment).
