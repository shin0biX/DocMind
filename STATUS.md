# Recto — Project Status (What's Done & What's Left)

_Snapshot as of 2026-12-11 · synced through M12.6 on `main`_

**M12.6 verdict: Offline-hardened, live measurement pending.** Production mechanics stand (M8–M11: Compose/TLS, verified off-host backup *transport*, alerting). M12 recovered the intelligence engine after a measured regression: the M12.5 prompt had cut answers 40–70% and dropped required claims (accuracy 50% → 40%), and 23 of 32 false-support claims came from the quotation shortcut. M12.6 fixed the prompt (completeness over brevity), hardened the verifier (decisive numeric checks before shortcuts, entity attribution, absence claims never `supported`), and made abstention follow the answer text. Offline: 434 backend tests pass, labelled claim set at 53.7% accuracy (lexical layer). **Not yet measured live:** post-change accuracy, the model ablation, and the frozen holdout — the provider block that stopped Dec 9's runs has cleared (`make smoke`: `deepseek-v4.1-flash` answered in <2 s on 2026-12-12), but the stack still needs rebuilding on current code before a live run. The two `ablation-m12-6` runs graded 2026-12-11 are pre-hardening baselines (37.5% accuracy), not an M12.6 verdict (`docs/m12-6-validation.md` §9). Off-host backup still needs a real bucket on different hardware; browser file-picker upload, container OCR and public CA validation also remain open.

---

## Current Verification & Runtime Snapshot

- **Backend lint (`ruff check backend evals scripts`):** Clean (`All checks passed!`, verified in M10 `e08ff28` & M7)
- **Backend tests (`PYTHONPATH=backend uv run pytest -q`):** **382 passed, 1 skipped** (`test_claim_evals.py:59` skipped unless `RECTO_LIVE_VERIFY_EVAL=1`; zero Postgres/Redis skips — includes M8 `+35`, M9 `+118`, and M10 `+12` stale-ingest/API-key tests)
- **CI eval regression gate (`evals/run_evals.py --mode offline --gate --baseline-json evals/baseline-m7-offline.json`):** Passed (exit `0`, `0` regressions across 125 questions)
- **Frontend checks (`cd frontend && npm exec tsc -- --noEmit && npm run lint && npm test -- --run && npm run build`):** Clean (`tsc`, `eslint`, **17 passed** Vitest, `vite build`)
- **Compose & TLS smoke (`M10`, `docs/m10-compose-verification.md`, `docs/m10-tls-proxy-verification.md`):** 5 services healthy under Colima Docker 29.5.2 + Compose 5.8.1; nginx variable-resolved `api` proxy, HTTP→HTTPS 301, local CA HTTPS 200, CSRF rotation, and TLS SSE verified
- **M10 TLS workflow E2E (`scripts/m8_api_e2e.py --ca`, `docs/m10-production-workflow.md`):** 3/3 documents ready (PDF 10 pp, DOCX, XLSX), 15 questions — **Hit@5 84.6%**, **MRR 0.756**, **citation validity 100%**, **page verification 100%**, **supported claims 78.3%**, **abstention 100%**, `0` false answers, `19.1 s` median; conversation reload & cascade delete verified
- **M10 backup schedule & restore drill (`docs/m10-backup-automation.md`, `docs/m10-restore-drill.md`):** daily `launchd` backup ran (`launchctl kickstart`), AES-256-CBC decrypt + SHA-256 manifest verified, isolated restore served byte-identical document downloads, `10` pages, `3/3` citation chunks with bboxes, and clean delete
- **Playwright E2E (`frontend/e2e`):** 19 specs verified earlier on 2026-12-05 (pre-remediation; M10 ran a live HTTP Chromium browser pass in `docs/m10-browser-verification.md` covering login, 5-file library, streaming answer, citation jump, reload persistence, and history; automated Playwright E2E has not been re-run post-M6/M10)
- **M7 offline eval baseline (`evals/reports/m7-offline-report.md`, `local + fake + lexical`, 125 Q across 12 synthetic docs / 8 formats):** **98.1% Hit@5**, **100.0% Hit@10**, **0.890 MRR**, **99.2% component retrieval recall**, **85.7% abstention accuracy**, **0.0% false abstain**, **88.8% citation precision**, **20.9 ms** median latency
- **M7 offline CrossEncoder (`evals/reports/m7-offline-crossencoder.md`, `ms-marco-MiniLM-L-6-v2` rev `233902d`, 125 Q):** **95.2% abstention accuracy** (100% boilerplate trap), **96.2% citation precision**, **74.0% Hit@5 / 26.0% false abstain** (negative logits `-9.67..-0.15` on short key-value/XLSX tables at `RERANK_MIN_SCORE=0.0`), **115.1 ms** median latency
- **M7 stratified live eval (`evals/reports/m7-live-report.md`, `local + opencode-go` `iceman-contributor-free`, 60 Q):** **100.0% Hit@5**, **0.914 MRR**, **99.0% component retrieval recall**, **93.3% answer coverage**, **100.0% partial-answer accuracy**, **76.7% fully grounded accuracy** (`0` false fully grounded), **91.8% supported claims**, **100.0% citation validity**, **15.3 s** median latency, `$0.000000` observed (`known_free_tier`)
- **M7 independent claim verifier (`evals/claims.jsonl`, 76 cases):** `hybrid` (`opencode-go`) **93.4% accuracy**, **0.0% false support**, **1.3% false reject** vs `lexical` **51.3% accuracy**, **32.9% false support**, **4.0% false reject**

---

## What's Done (Core App + Remediation M1–M11)

### 1. Core Architecture, Auth & Multi-Tenancy (`M5` + `M9` + `M10`)
- **FastAPI + Postgres + pgvector + Redis + `arq`:** Async SQLAlchemy 2, 11 Alembic migrations (`0001`–`0011`, incl. deferrable cascades, encrypted user model settings, collections, password reset, email verification, `storage_gc`, and document processing leases), `pgvector` HNSW cosine + Postgres `tsvector` GIN search, and trusted-proxy CIDR-aware Redis rate limiting.
- **Auth, CSRF, API Keys & Lifecycle:** Argon2 passwords, in-memory JWT + `httpOnly` `Secure` refresh rotation (`session_version`), double-submit `csrf_token` + `Origin` allow-list on refresh/logout (`M9`), 24h guest sessions with expired JWT access-token & background spend rejection (`M8`/`M9`), `rc_` API keys (legacy `dm_` accepted) with per-account creation/revocation throttling (`M9`) and 60s-interval monotonic `last_used_at` updates (`R-09` closed in `M10`).
- **Authorization Matrix (`M5` + `M8`):** Centralized tenant visibility (`owner OR is_demo`) in `backend/app/services/visibility.py`, demo read-only `403`, cross-tenant `404`, tenant-scoped caches and worker ownership checks, enforced across all 59 OpenAPI routes by `backend/tests/test_authorization_matrix.py`.
- **Providers & Config Validation (`M9`):** Pluggable LLM/embedding/reranker providers (`opencode-go`, Gemini, OpenAI-compatible, Anthropic, Ollama, `local`, `fake`), `LLM_FALLBACK_MODELS` 429 failover, explicit `None` unknown pricing (`cost_usd=NULL`, UI `—`), and boot-time syntax/credential/URL/timeout/dimension validation without startup network calls (`R-14`).

### 2. Bounded Ingestion & Storage Consistency (`M3` + `M4` + `M8` + `M10`)
- **Multi-format parsing & OCR (`parsers.py`, `ingest.py`, `font_cleanup.py`):** PDF (`PyMuPDF` + `pdfplumber` + `fitz.find_tables`), DOCX, PPT/PPTX (group shapes, notes, LibreOffice previews), XLSX, CSV/TSV, JSON/JSONL, HTML/XML/YAML, RTF, Markdown, TXT, and images; vision OCR + Tesseract fallback + legacy Indic/symbolic font Unicode cleanup.
- **Resource bounds & crash-consistent recovery:** Streamed OOXML member caps (`sandbox.py`), killed child-process parser isolation (`parse_runner.py`), XLSX limits, `storage_gc` intent queue + reconciler (`scripts/storage_reconcile.py`), per-doc DB processing leases (`0011`) with `_lock_owned` row locking (`M9`), Redis run heartbeats, `409 document_processing`, and `reap_stale_ingests` cron + startup sweep recovering SIGKILLed workers (`M10`).

### 3. Evidence Verification, Multi-Part Coverage & Calibration (`M1` + `M2` + `M6`)
- **Claim verification:** Deterministic scalar/date/currency checks + batched entailment (`<= 6` claims/batch) with per-citation sentence windows; streaming `[N]` filter removes invalid markers before display; `UNVERIFIED` / `NOT SUPPORTED` / `PARTIAL` / `NO SOURCE` statements stay visible verbatim.
- **Decomposition & calibration:** `DECOMPOSE_MODE=auto` traces multi-part components (`c1..c5`) with zero tokens spent on simple lookups, merges per-component pools (`MULTI_PART_MAX_CHUNKS=16`), preserves supported parts when another component is missing, detects sentence-level contradictions, and calibrates `RERANK_LEXICAL_MIN_SCORE=0.22` + `LOCAL_MIN_SIMILARITY=0.12`.

### 4. Evaluation Hardening (`M7`)
- 12-document multi-format corpus (`evals/corpus.py`), `125` Q (`evals/dataset.jsonl`), `76` claims (`evals/claims.jsonl`), `m7-cost-latency.md`, `test_m7_adversarial_regressions.py`, real `CrossEncoder` validation, 60-Q live benchmark, and CI `make eval-gate`.

### 5. Production Deployment, TLS, Observability & Backups (`M8` + `M9` + `M10`)
- **Compose & TLS:** Verified 5-service Compose stack, nginx DNS re-resolution (`127.0.0.11 valid=10s`), TLS/HSTS/cookies/CSRF, `/healthz`, `/readyz` (Postgres/storage hard fail `503` vs Redis/worker `degraded`), and token-gated cached `/metrics` (`404` on public web proxy).
- **Backup & Restore:** `scripts/backup_deploy.sh` (encrypted `pg_dump` + `/data/storage` tar + SHA-256 `manifest.json`), `scripts/install_backup_schedule.sh` (`launchd` / `systemd`), and `scripts/restore_deploy.sh` verified by a live isolated restore drill.

---

## M11 — Off-host transport, verified restores and alerting

Detail: [off-host backup and restore](docs/m11-backup-offsite.md) · [alerting](docs/m11-alerting.md).

- **Off-host transport (`scripts/backup_s3.py`, `boto3`):** `upload | verify | download | list | prune | status` against any S3-compatible endpoint; versioning requested and object-lock support reported (`BACKUP_S3_OBJECT_LOCK=1` fails when absent); exit `3` for unavailable remote or missing credentials, `1` for integrity failure. `BACKUP_REQUIRE_OFFSITE=1` makes a run without a copy fail instead of warning.
- **Read-back on every run:** artefacts are downloaded again and compared to the manifest; the run only succeeds when the copy is readable. Bucket versioning was enabled and the copy verified (`OFFSITE_PROTECTION` recorded in `last-success.json`).
- **Per-object integrity:** `manifest.objects` / `objects.json` record a SHA-256 for every file in the storage volume — 309 objects in the measured run — so a restore proves byte identity, not row counts.
- **Remote restore verification (`scripts/restore_verify.sh`):** downloads the stamp from the bucket, verifies checksums, restores into an isolated network/volumes (`recto-restore-*`, port `58011`), waits for `ready` with a live worker, compares each extracted object, fetches a document through the API and hashes it, asks a question and resolves its citations, checks conversation persistence/export, then uploads and ingests a new file. Result: `ok: true`, 71 s including a 55.6 s answer, 8 s to ready.
- **Measured RPO/RTO:** 1.2 GiB / 309 objects → 44 s backup, 15 s restore, 23 s to service-ready. RPO remains the 24 h schedule interval.
- **Failure modes executed:** missing credentials, unreachable endpoint, offsite required without a destination, corrupted remote artefact, missing artefact — each exits non-zero and refuses to report success; no traceback dumps.
- **Alerting (`scripts/monitor_alerts.py`):** 18 checks (backup fresh/failed/offsite, restore status, API reachability/readiness/worker, stuck leases, GC backlog, disk-free, 5xx deltas, DB reachability), `alerts.json`, non-zero exit on critical, optional webhook and Prometheus textfile; installed as a 900 s launchd agent and systemd timer; `deploy/monitoring/recto.rules.yml` for Prometheus hosts. Induced `api_unreachable`, `ingest_stuck`, `storage_gc_backlog`, `backup_stale`, `backup_offsite_missing`, `backup_failed`, `restore_failed` all fired.
- **Tests:** `backend/tests/test_backup_tooling.py` (16 tests) pins URI parsing, checksums, alert decisions, counter deltas and disk thresholds; full backend suite **382 passed, 1 skipped**.

---

## What's Left

1. **Live M12.6 measurement (the current blocker):** the provider block has cleared (see verdict above; gate future runs with `make smoke`), so rebuild the Compose stack on current code, then run the 70-question re-run, the 10-question model ablation on post-hardening code, and the frozen holdout once. Until then, accuracy/false-support numbers are the pre-hardening baseline only.
2. **Genuinely off-host destination (the remaining readiness blocker):** point `BACKUP_S3_URI` + credentials at a bucket on different hardware (object lock a bonus) and let the scheduled job run; the transport, verification and restore path are already exercised, so this is configuration plus one observed scheduled success, not new code.
3. **Container S3/MinIO, container OCR & public CA validation:** Exercise `STORAGE_BACKEND=s3` in Compose, OCR inside containers, and production CA certificates + hosted error tracking/dashboard scraping.
4. **Evaluation & browser E2E items:** Benchmark paid cloud embeddings (`OPENAI_API_KEY` / `GEMINI_API_KEY`, unset locally), add format-aware gating if enabling `CrossEncoder` (`RERANKER=local`) on tabular files, expand `125 -> >=200` eval Q if completing the draft `R-17` target, and re-run automated Playwright E2E incl. file-picker upload and mobile viewports.
