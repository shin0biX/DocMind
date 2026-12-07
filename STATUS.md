# Recto — Project Status (What's Done & What's Left)

_Snapshot as of 2026-12-07 · synced through M10 (`docs/m10-deployment-preflight.md`, `docs/m10-compose-verification.md`, `docs/m10-restore-drill.md`) on `main`_

**M10 verdict: Conditionally Ready.** The Compose stack was executed (5 services healthy, migrations `0011`, worker heartbeat), TLS/cookies/CSRF were verified through nginx with a local CA, the full workflow ran (15 questions, citation validity 100%, abstention 100%, median 19.1 s), a killed-worker ingest recovers automatically, and a backup was restored into an isolated instance with byte-identical files and working citations. Backup scheduling is installed and a scheduled run is evidenced. **Off-host copy is not installed** (no destination/credentials) and the browser file-picker upload / OCR / public CA chain remain untested. Backend suite: **366 passed, 1 skipped**; frontend `tsc`/`eslint`/**17 Vitest**/`vite build` clean; `make eval-gate` exit 0.

---

## Current Verification & Runtime Snapshot

- **Backend lint (`ruff check backend evals scripts`):** Clean (`All checks passed!`)
- **Backend tests (`PYTHONPATH=backend uv run pytest -q`):** **236 passed, 1 skipped** (`test_claim_evals.py:59` skipped unless `RECTO_LIVE_VERIFY_EVAL=1`; zero Postgres/Redis skips). M8 added 35 tests across operations, reliability, security, budget and API-mode E2E.
- **M8 live API-mode run (`scripts/m8_api_e2e.py`, real `uvicorn` + `arq` + `opencode-go`):** 3/3 documents ingested; **Hit@5 100%**, **MRR 0.870**, **citation validity 100%**, **page-quote verification 100%**, **abstention 100%** (0 false answers), **75.8% supported claims**, 13.5 s median; conversation reload and delete (200→404) verified (`docs/m8-api-e2e-report.md`).
- **M8 backup → scratch restore:** identical counts (126 users / 70 documents / 164 pages / 222 chunks / 258 messages / 128 conversations), 71 storage files, vector query and authenticated API request succeeded (`docs/m8-backup-restore.md`).
- **M8 operations:** `/readyz` reports `ready|degraded` with worker heartbeat, `/metrics` live, `recover_stale_jobs.py` dry run found 8 genuinely stranded documents. Docker now runs locally (Colima) and all three images build; the Compose stack itself is still **not verified** end to end.
- **M9 (security hardening):** independent M8 review reproduced and fixed a Critical lease-takeover race (stale run committing chunks after a rebuild); derived writes are row-locked, leases renew, and a killed job's retry is no longer starved. `/metrics` uses a constant-time token gate with cached, deadline-bounded collection and a 404 on the public proxy; API keys are `rc_` (legacy `dm_` accepted) with per-account management throttling; provider configuration fails at boot without network calls; refresh/logout require a rotated CSRF token plus Origin allow-list. New tests: **118** (lease 4, metrics 12, API keys 17, provider config 69, CSRF 14, background 2). Total backend suite: **354 passed, 1 skipped**; frontend **17 Vitest**, tsc/eslint/build clean; M7 offline gate exit 0.
- **CI eval regression gate (`evals/run_evals.py --mode offline --gate --baseline-json evals/baseline-m7-offline.json`):** Passed (`0` regressions across 125 questions)
- **Frontend checks (`cd frontend && npm exec tsc -- --noEmit && npm run lint && npm test -- --run && npm run build`):** Clean (`tsc`, `eslint`, **17 passed** Vitest, `vite build`)
- **Playwright E2E (`frontend/e2e`):** 19 specs verified earlier on 2026-12-05 (pre-remediation; not yet re-run after M6/M7 UI updates)
- **Offline eval baseline (`evals/reports/m7-offline-report.md`, `local + fake + lexical`, 125 Q across 12 synthetic docs / 8 formats):** **98.1% Hit@5**, **100.0% Hit@10**, **0.890 MRR**, **99.2% component retrieval recall**, **85.7% abstention accuracy**, **0.0% false abstain**, **88.8% citation precision**, **20.9 ms** median latency
- **Offline CrossEncoder (`evals/reports/m7-offline-crossencoder.md`, `local + fake + cross-encoder/ms-marco-MiniLM-L-6-v2` rev `233902d`, 125 Q):** **95.2% abstention accuracy** (100% boilerplate-trap detection), **96.2% citation precision**, **74.0% Hit@5 / 26.0% false abstain** (negative logits `-9.67..-0.15` on short key-value/XLSX tables at `RERANK_MIN_SCORE=0.0`), **115.1 ms** median latency
- **Stratified live eval (`evals/reports/m7-live-report.md`, `local + opencode-go` `iceman-contributor-free`, 60 Q):** **100.0% Hit@5**, **0.914 MRR**, **99.0% component retrieval recall**, **93.3% answer coverage**, **100.0% partial-answer accuracy**, **76.7% fully grounded accuracy** (**0** false fully grounded), **91.8% supported claims**, **100.0% citation validity**, **15.3 s** median latency, **`$0.000000`** observed cost (`known_free_tier`; projected `$0.000391`/query on `gpt-4o-mini`)
- **Independent claim verifier (`evals/claims.jsonl`, 76 cases):** `hybrid` (`opencode-go`) **93.4% accuracy**, **0.0% false support**, **1.3% false reject** vs `lexical` **51.3% accuracy**, **32.9% false support**, **4.0% false reject**
- **Local / Wi-Fi dev stack:** Configured to bind `0.0.0.0:5173` / `0.0.0.0:8000` cleanly with `X-Forwarded-For` unwrapping so Wi-Fi clients share the configured host `OPENCODE_API_KEY` (`iceman-contributor-free`) while preserving per-client rate limits

---

## What's Done (Core App + Remediation M1–M7)

### 1. Core Architecture, Auth & Multi-Tenancy (`M5` done)
- **FastAPI + Postgres + pgvector + Redis + `arq`:** Async SQLAlchemy 2, 10 Alembic migrations (`0001`–`0010` incl. deferrable `ON DELETE CASCADE`, encrypted user model settings, collections, password reset, email verification, and `storage_gc`), `pgvector` HNSW cosine + Postgres `tsvector` GIN search, pooled Redis rate limiting, and `/healthz` + `/readyz` (`postgres`, `redis`, `storage`).
- **Auth, Email & Lifecycle:** Argon2 passwords, in-memory JWT + `httpOnly` refresh rotation (`session_version`), 24h guest sessions with registration claiming & purge job, password reset (`POST /auth/password/forgot` + `/reset`), soft email verification (`smtp`/`resend`/`console`), hashed `X-API-Key` / `dm_` bearer keys, `GET /auth/me/export`, and `DELETE /auth/me` (immediate token rejection on deleted accounts).
- **Authorization Matrix (`M5`, `docs/authorization-matrix.md`):** Centralized tenant visibility (`owner OR is_demo`) in `backend/app/services/visibility.py`, enforced demo read-only `403` on delete/reprocess vs foreign `404`, hardened API-key guest expiry and upload bounds, and pinned all 58 OpenAPI routes in CI via `backend/tests/test_authorization_matrix.py`.
- **Providers & Cost Accounting:** Pluggable `LLMProvider`, `EmbeddingProvider`, and `Reranker` interfaces (`opencode-go` / OpenAI-compatible with `json_object` fallback, Anthropic, Gemini `google-genai`, Ollama, `local` embeddings/CrossEncoder, `fake`). `LLM_FALLBACK_MODELS` handles 429 failover; unknown models return `None` in `compute_cost()` (`cost_usd=NULL`, rendered as `—`) instead of `$0.00`.

### 2. Bounded Ingestion & Storage Consistency (`M3` + `M4` done)
- **Multi-format parsing & OCR (`parsers.py`, `ingest.py`, `font_cleanup.py`):** PDF (`PyMuPDF` + `pdfplumber` + `fitz.find_tables` interleaved while skipping TOC leader dots), DOCX, PPT/PPTX (nested group shapes, speaker notes, `ExportHiddenSlides: true` LibreOffice previews), XLSX, CSV/TSV, JSON/JSONL, HTML/XML/YAML, RTF, Markdown, TXT, and images; vision OCR + Tesseract TSV confidence filtering + Kruti Dev/DevLys/Wingdings Unicode normalization.
- **Ingestion resource bounds (`M3`, `docs/m3-ingestion-security.md`):** `services/sandbox.py` enforces streamed decompressed member byte/entry caps on OOXML ZIPs; `services/parse_runner.py` isolates parsing inside a killed child process (`PARSE_TIMEOUT_SECONDS`); XLSX grid/text limits, `soffice` process-group killing (`BoundedSemaphore`), per-user advisory-locked guest quotas, permanent `DocumentRejected` non-retry states (`HTTP 413`).
- **Crash-consistent storage (`M4`, `docs/m4-storage-consistency.md`, `0010_storage_gc`):** Upload and delete operations write `storage_gc` pending intents cleanly alongside DB transactions with an `arq` drainer and dry-run reconciler so failed uploads or deletes cannot orphan rows or stored objects.

### 3. Evidence Verification, Multi-Part Coverage & Calibration (`M1` + `M2` + `M6` done)
- **Claim verification & per-chunk evidence windows (`M1` + `M2`, `verify.py`, `entailment.py`):** Numeric/currency/date/entity deterministic checks run before batched fast-model entailment (`<= 6` claims/batch) with per-citation sentence windows; verifier failures surface honestly as `UNVERIFIED`, invalid streaming `[N]` markers are stripped before display (`StreamingMarkerFilter`), and unsupported/partial claims remain visible verbatim with reasons (`docs/m2-ui-visual-verification.md`, `docs/citation-retrieval-investigation.md`).
- **Multi-part decomposition & component coverage (`M6`, `decomposition.py`, `coverage.py`):** `DECOMPOSE_MODE=auto` breaks multi-part/comparison/conditional questions into traceable components (`c1..c5`) without paying LLM cost on simple queries (`0` tokens in 60-Q live eval), retrieves per-component under deduplicated pool caps (`MULTI_PART_MAX_CHUNKS=16`, `MULTI_PART_CONTEXT_TOKENS=6000`), preserves supported components when another part has no evidence, detects sentence-level typed scalar/polarity contradictions, and exposes 6 component states (`supported | partial | unsupported | not_answerable | verification_failed | failed`) + `fully_grounded` invariant in API & UI.
- **Calibrated abstention (`M6`, `retrieval.py`, `rerank.py`):** `blended_relevance_scores` in `mmr()`, calibrated `RERANK_LEXICAL_MIN_SCORE=0.22` + `LOCAL_MIN_SIMILARITY=0.12` + `0.065` entity safeguard (`docs/m6-abstention-calibration.md`).

### 4. Evaluation Hardening & Production Benchmarking (`M7` done)
- **Expanded multi-format evals (`docs/m7-evaluation-hardening.md`):** Rebuilt `evals/corpus.py` (12 synthetic docs incl. scanned OCR PDF, DOCX, XLSX, PPTX, multi-table PDF), expanded `evals/dataset.jsonl` (`125` Q) and `evals/claims.jsonl` (`76` claims), separated offline lexical, real `CrossEncoder`, and `60`-Q stratified live benchmarks, produced `evals/reports/m7-cost-latency.md`, added `backend/tests/test_m7_adversarial_regressions.py`, and enforced `make eval-gate` (`evals/baseline-m7-offline.json`) in CI.

### 5. Production Readiness & Operations (`M8` done locally; container path blocked)
- **Ingestion idempotency (`M8`, migration `0011`):** per-document processing lease with token-guarded status writes, duplicate-delivery no-op, stale-lease takeover, `409` on reprocess during ingest, and `make recover-stale` (dry run by default) for stranded documents.
- **Health & observability:** `/healthz` is liveness only; `/readyz` reports Postgres/Redis/storage/worker/providers and returns `ready|degraded|503`; `/metrics` exposes bounded request/latency, job, queue, document-status, stale-ingest, storage-intent and worker-heartbeat series.
- **Security edges:** trusted-proxy rate-limit identity (`TRUSTED_PROXY_CIDRS`, spoof-resistant), expired guest **access tokens** rejected, production config validators (`DEBUG`, `COOKIE_SECURE`, CORS), starvation-free preview lock registry.
- **Recovery & deploy policy:** executed backup→scratch-restore drill with RPO 24 h / RTO 1 h; Compose restart/init/no-new-privileges/limits/log-rotation/330 s worker grace/AOF Redis; migration-once invariant documented in `docs/m8-operations-runbook.md`.

### 6. Workspace, Exports & Mobile UI
- Single/multi-file Projects & folders, `PageMap`, PDF canvas viewer (`pdf.js` shims), PPTX Slide/Preview viewer, `Ask`, `EvidenceInspector`, `Summary` (single + Redis-cached multi-file), `Outline` (`ALL N FILES`), `Extract` (presets + custom schema + CSV/JSON), `Compare` (side-by-side + MD/PDF export), question banks, `pymupdf.Story` Unicode PDF exports, Light/Dark theme, `⌘K` palette, API drawer, and mobile responsive sheet layout.

---

## What's Left

### Priority 1 — Remaining operations (M8 local scope complete)
- **Compose end-to-end validation (`R-18`, `blocked`):** no Docker daemon locally, so `make up`, container health checks, migration ordering in containers, nginx TLS, volume permissions, resource limits and worker `SIGTERM` behaviour are unexercised. Configuration is hardened and reviewed; it is not verified.
- **Scheduled backups & off-host copy:** `make backup` / `make restore` work and the drill passed; a cron/systemd timer, off-host destination, and S3 bucket snapshot policy are still missing.
- **Error tracking, alerting and load tests:** no Sentry-equivalent, no deployed Prometheus/alert rules (suggested rules in `docs/m8-operations-runbook.md`), no SSE client-disconnect load test, and no distributed circuit breaker.
- **Provider error metric series:** job/request outcomes are counted; per-provider error/retry counters are not separate series.

### Priority 2 — M9 Configuration Hardening (`planned`)
- **API-key write throttling (`R-09`):** Throttle `api_keys.last_used_at` updates instead of writing/committing on every authenticated request.
- **Key prefix migration (`R-13`):** Transition API keys from `dm_` to `rc_` with a deprecation compatibility window; optionally add CSRF token protection on `POST /auth/refresh`.
- **Fail-fast model config (`R-14`):** Require explicit chat/fast/embedding model names at startup whenever running outside `fake` providers.

### Priority 3 — Post-M7 Eval & UX Follow-ups
- **Commercial cloud embedding & paid-tier run:** Configure `OPENAI_API_KEY` / `GEMINI_API_KEY` to benchmark dense semantic embeddings (`MIN_SIMILARITY=0.30`) and live billed provider invocations (`prices.json` dollar estimates in M7 are token projections).
- **Format-aware CrossEncoder gating:** Add lexical/tabular fallback or hybrid thresholding if enabling `RERANKER=local` (`ms-marco-MiniLM-L-6-v2`) in production so short key-value/XLSX tables with negative logits do not suffer the `26.0%` false-abstain rate seen at `RERANK_MIN_SCORE=0.0`.
- **Dataset expansion (`125 -> >=200` Q) & parallel claim batching:** Top up remaining ~75 adversarial cases toward the original `R-17` target, and consider parallelizing `>6`-claim entailment batches (`~8.0 s` p50 latency).
- **Browser E2E & workspace polish:** Re-run Playwright E2E against M6/M7 component status UI and M7 multi-format viewers; optionally add N-way (`3+` doc) compare and shared-instance guest access passcodes.
