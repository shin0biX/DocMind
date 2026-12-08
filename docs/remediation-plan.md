# Recto — Remediation Plan

Derived from [the engineering audit](engineering-audit.md). Ordered by risk to the product promise, not by ease. Each milestone is independently shippable, keeps the existing API contracts, and ships with tests.

**Ordering principle:** a user must never be told a claim is grounded when it is not (M1, M2), must never lose data to a failed upload or delete (M4), and the deployment must survive hostile input (M3) before new capabilities are considered (M6+).

| # | Milestone | Findings | Status | Depends on | Complexity |
|---|---|---|---|---|---|
| M1 | Claim verification foundation | R-01 | **done** | — | M |
| M2 | Entailment, invalid-marker cleanup, partial answers | R-02, R-03, R-04 | **done** | M1 | L |
| M3 | Ingestion resource bounds | R-06, R-07, R-10, R-12 | **done** | — | L |
| M4 | Storage consistency and cleanup | R-08, R-11 | **done** | migration | M |
| M5 | Authorization test matrix | R-15, R-16 | **done** | — | M |
| M6 | Retrieval/abstention calibration & multi-part coverage | R-04b, R-05 | **done** | M2 (for scoring), eval set | M |
| M7 | Evaluation rebuild | R-17 | **done** | M1, M2 | L |
| M8 | Production readiness, reliability and operations | R-18, M8-01…M8-14 | **done locally; container path blocked** | infra | L |
| M9 | Security and configuration hardening | R-09, R-13, R-14, L-1…G-1 | **done** (`R-09` closed in M10) | — | S |
| M10 | Deployment verification and operational closure | R-18, R-09, L-4…L-9 | **done** (off-host destination open) | M8, M9 | M |
| M11 | Off-host backup transport, verified restores and alerting | R-18 off-host/alerting | **done against local S3** (genuine remote bucket pending) | M10 | M |

---

## M1 — Claim verification foundation ✅ done

Replaces "sentence has a marker" with "sentence is supported by the text of the chunks it cites".

- New `backend/app/services/verify.py`: numeric, monetary and date atoms must appear in the cited evidence; content-token coverage thresholds decide `supported` / `partial` / `unsupported`.
- `chat.py` emits `grounding = {supported, partial, unsupported, total}` and per-claim `status`, keeping `supported` as a backwards-compatible boolean that is true for `partial` so partial claims are not mislabelled "NO SOURCE".
- Evidence Inspector shows a distinct `PARTIAL` badge.
- **Acceptance:** `ruff`, `pytest` (112), `tsc`, `vitest` pass; a sentence citing source 1 with an invented number is `unsupported` and the grounding pill drops accordingly.
- **Residual risk:** lexical verification cannot see negation or entity swaps → M2.

## M2 — Entailment and honest partial answers ✅ done

1. **Invalid markers removed from the visible answer** (R-03): `StreamingMarkerFilter` in `services/citations.py` drops out-of-range markers token by token, including markers split across provider chunks, so the reader never sees a citation that does not exist. `usage.invalid_markers` reports how many were removed and the persisted answer is the filtered text.
2. **Entailment step** (R-02): `services/entailment.py` asks the fast model at `temperature=0` for `supported|partial|unsupported` with a one-line reason, batching every claim of an answer into one request (`VERIFY_MAX_CLAIMS_PER_CALL=12`), deduplicating repeated sentences, and capping each evidence excerpt at `VERIFY_MAX_EVIDENCE_CHARS`. The prompt names the checks the model must make explicit: negation and polarity, entity/party swaps, numbers, dates, currency, contradictions between cited passages.
3. **Explicit failure** (R-02): a timeout (`VERIFY_TIMEOUT_SECONDS`), provider error, malformed reply, unknown verdict or claim the verifier omitted yields `status="error"` with a reason. Errors are never counted as supported and are shown as `UNVERIFIED`.
4. **Partial answers** (R-04): claims the evidence does not support are kept in the answer and listed verbatim — with the verifier's reason — under "N statements not verified against the cited sources" in the answer pane, and in the Evidence Inspector. Nothing is silently removed.
5. **Cost control:** deterministic number/money contradictions short-circuit before the model call; marker-less sentences never reach it; greetings and general-answer routes skip verification entirely (`verification.mode="skipped"`). Verification spend is recorded in `usage_ledger` as kind `verify`, so it counts toward the daily cap, and `usage.verification` carries calls, tokens, cost, latency, failures and per-status outcomes.

**Verified (2026-12-06):** `evals/claims.jsonl` (44 labelled claims, 8 categories) scores lexical at 54.5% accuracy / 31.8% false support versus hybrid at 93.2% / 0.0% false support, 3 batched calls and ~5.2 s per call on the configured fast model (`evals/claims-report.md`). Unit and integration coverage: negation, entity swap, contradictory passages, partial entailment, timeout, provider error, malformed reply, omitted claim, multi-claim batching, deduplication, marker filtering and a chat-level failure case.

**UI verified (2026-12-06):** supported, unsupported, verifier-failure, multiple-unsupported, mixed, abstain, in-progress and error states were inspected in the browser; see `docs/m2-ui-visual-verification.md`. That pass fixed a stale verification status line, a cited claim mislabelled `NO SOURCE`, invisible `partial` claims, a success-coloured `0/N` pill, a raw `API 404`, and Markdown syntax leaking into claim rows.

**Residual (R-04b):** multi-part questions are not decomposed into sub-questions, so retrieval can still miss half of a two-part question. The answer is now explicit about which of its statements the evidence does not support, but an unsupported half that the model never mentions is not detectable. Tracked for M6/M7 (retrieval calibration and the rebuilt evaluation set).

## M3 — Ingestion resource bounds ✅ done

Full detail in `docs/m3-ingestion-security.md`.

- **Archives** (R-06): `services/sandbox.py` validates ZIP-based OOXML at upload and again before parsing. Entry count, declared total, per-entry size and encryption are rejected first; every member is then streamed and counted against the real budget, so a forged central directory cannot pass. Configurable: `MAX_ARCHIVE_ENTRIES=2000`, `MAX_ARCHIVE_UNCOMPRESSED_MB=200`, `MAX_ARCHIVE_ENTRY_MB=50`.
- **Parser isolation** (R-07): parsing runs in a child process (`services/parse_runner.py`) with `asyncio.wait_for`; a timeout kills the process and becomes `parse_timeout`. `DocumentRejected` is handled before the generic branch, so the job returns successfully and arq does not retry a permanent resource failure.
- **Previews** (R-10): generated during ingest, best-effort, and the on-demand path is behind a 2-way semaphore plus `PREVIEW_TIMEOUT_SECONDS`.
- **Guest quota** (R-12): count + insert inside a transaction holding `pg_advisory_xact_lock(hashtext('guest-upload:<user>'))`.
- **Grid and page bounds:** `MAX_XLSX_SHEETS=50`, `MAX_XLSX_ROWS_PER_SHEET=20000`, `MAX_XLSX_CELLS=200000`; `MAX_PAGES` enforced after any parse (including virtual pages); extracted text capped against the archive budget.
- **Stable codes:** `archive_entries`, `archive_uncompressed_size`, `archive_entry_size`, `archive_corrupt`, `archive_encrypted`, `xlsx_sheets|rows|cells`, `page_limit`, `extracted_text_size`, `parse_timeout`, `parse_failed`. Upload rejections return `{"error": {"code", "message"}}` with HTTP 413.

**Verified (2026-12-06):** 18 focused tests covering each bound, forged sizes, malformed archives, nested archives, timeout kill, normal DOCX/XLSX parses, and a worker run that leaves a rejected document `failed` with no pages or chunks; full suite 162 passed. Not verified: concurrent guest uploads under load, and true cancellation of an in-flight LibreOffice thread.

## M4 — Storage consistency ✅ done

Full detail in `docs/m4-storage-consistency.md`.

- **Upload** (R-08): a pending `storage_gc` intent commits before the object is written; the document insert and the intent removal share one transaction, so the object is either referenced or queued. Failures roll back, delete the object immediately and return `upload_failed` with nothing kept. Concurrent identical uploads are settled by a unique `(user_id, file_hash)` index; the loser deletes its object and returns the winner.
- **Delete** (R-08): a row lock serialises concurrent deletes; deletion intents and the row removal commit together; objects are deleted after commit and retried by the drainer. A failed commit leaves both row and file; a failed object delete leaves a retry record. Second delete is a 404 with no residue.
- **Drainer:** `services/storage_gc.py`, bounded `FOR UPDATE SKIP LOCKED` batches with backoff, run by an arq cron every minute and inline after deletes/account deletion/guest purge.
- **Reconciliation:** `scripts/storage_reconcile.py` / `make storage-reconcile` — dry-run by default, bounded, JSON logs and a summary; deletes only unreferenced objects older than the retention window, queues stale previews, marks missing files failed (never deletes the row).
- **LibreOffice:** conversions run in their own process group; timeout and cancellation signal every group member (macOS refuses cross-session `killpg`, so members are signalled by pid) and reap the process.
- **Concurrency:** archive validation is capped by `ARCHIVE_VALIDATION_CONCURRENCY`; the guest quota is re-checked under the advisory lock inside the insert transaction, and a concurrent-request test proves the cap holds.

**Verified (2026-12-06):** 14 focused failure/concurrency tests plus the full suite (177 passed, 1 skipped). Live: upload → delete removed row, object and intent; reconciliation dry run reported 11 orphans, 16 missing files and 1 due intent without deleting anything.

## M5 — Authorization matrix

- Table-driven test: two users, every resource route, every method; foreign ids must return 404, demo ids read-only, mixed multi-document requests rejected wholesale.
- Centralise the visibility predicate (`owner OR is_demo`) in one builder used by every query (R-15).
- Assert no user-reachable route can set `is_demo`.

**Acceptance:** the matrix runs in CI; adding a router without an entry fails the test.

**Verified (2026-12-06):** Implemented `backend/app/services/visibility.py`, `docs/authorization-matrix.md`, and `backend/tests/test_authorization_matrix.py` (`test_all_routes_classified_and_documented`, `test_visibility_centralized_and_no_input_exposes_is_demo`, `test_cross_tenant_idor_and_actor_matrix`, `test_confirmed_m5_hardening_fixes`); fixed confirmed gaps in `deps.py`, `documents.py`, `compare.py`, `question_bank.py`, `retrieval.py`, and `auth.py`. All 58 routes in `app.openapi()["paths"]` are covered (`backend/tests/test_authorization_matrix.py` `4 passed`, full backend `pytest` passing and `ruff` clean).

## M6 — Retrieval and abstention calibration ✅ done

Full detail in `docs/m6-abstention-calibration.md`.

- **Multi-part decomposition & shared component pool (`R-04b`):** `services/decomposition.py` produces traceable `QuestionComponent` items (`c1..c5`) with `DECOMPOSE_MODE=auto` and explicit failure reporting; `services/retrieval.py` (`retrieve_bundle`, `_merge_component_pools`) runs per-component retrieval and abstention under shared chunk/token budgets (`MULTI_PART_MAX_CHUNKS=16`, `MULTI_PART_CONTEXT_TOKENS=6000`) and uses `blended_relevance_scores` in `mmr()` so split clauses are not evicted by short title chunks.
- **Component-level evidence statuses & UI:** `services/coverage.py` emits `supported | partial | unsupported | not_answerable | verification_failed | failed`, preserves the 5-key `grounding` summary alongside `components`, `answer_status`, `fully_grounded`, and `contradictions` on SSE and `Message.grounding`, and updates `Ask.tsx` / `EvidenceInspector.tsx` so partial or unverified responses are never labelled fully grounded.
- **Calibrated abstention & verification fixes (`R-05`):** added `RERANK_MIN_SCORE=0.0` (`CrossEncoder` logit floor) and calibrated `RERANK_LEXICAL_MIN_SCORE=0.22` (`LOCAL_MIN_SIMILARITY=0.12` + `0.065` entity-anchored floor) over a 25-point sweep (`evals/calibration.json`); fixed structural heading/abbreviation splitting (`citations.py`), non-claim digit stripping for `[cN]`/`v1`/list prefixes (`verify.py`), and sentence-level typed contradiction detection (`retrieval.py`).

**Verified (2026-12-06):** on the frozen M1 30-question subset, abstention accuracy improved `66.7% -> 88.9%` (`false-answer 33.3% -> 11.1%`, `false-abstain 0.0%`, `Hit@5 90.5%`, `MRR 0.810`). Across the rebuilt 80-question corpus: offline `Hit@5 96.9% / MRR 0.890 / abstention 93.3%`; stratified 24-question live `opencode-go` eval reached `100.0%` Hit@5, `91.7%` answer coverage, `100.0%` partial accuracy, `0` false fully grounded, `88.5%` supported claims, `100.0%` citation validity (`15.5 s` median latency); 61-claim `hybrid` verifier scored `93.4%` accuracy / `0.0%` false support.

## M7 — Evaluation rebuild ✅ done

Full detail in `docs/m7-evaluation-hardening.md` and `evals/reports/m7-cost-latency.md`.

- **Multi-format corpus & independent eval sets (`evals/corpus.py`, `evals/dataset.jsonl`, `evals/claims.jsonl`, `evals/README.md`):** preserved frozen M1 (`30` Q) and M6 (`80` Q) baselines and expanded to `125` independently labelled questions (20 types, 8 document formats including `scanned_pdf` Tesseract OCR, `.docx`, `.xlsx`, `.pptx`, and multi-table PDFs) plus `76` labelled claims across 8 verifier categories.
- **Provider-separated execution & real `CrossEncoder` validation (`evals/run_evals.py`, `backend/app/services/rerank.py`):** fixed `.env` loading order, wired async `rerank_candidates_with_scores()` into offline evals, added `_get_reranker_revision()` provenance, added `hit_at_10`, `citation_precision`, single-part vs multi-part and format slices, per-stage latency/token tracking, and strict `None` unknown-model pricing tracking.
- **Regressions & automated CI gate (`backend/tests/test_m7_adversarial_regressions.py`, `evals/baseline-m7-offline.json`, `.github/workflows/ci.yml`, `Makefile`):** added offline adversarial regression suite and enforced deterministic `make eval-gate` checks on every CI run (including honest `ci_sidecar_no_tesseract` reporting when Tesseract is absent) plus manual `workflow_dispatch` live benchmarks.

**Verified (2026-12-07):** Offline 125-Q (`local + fake + lexical`): `Hit@5 98.1%`, `Hit@10 100.0%`, `MRR 0.890`, `Comp Recall 99.2%`, `Abstention Acc 85.7%`, `False Abstain 0.0%`, `Citation Precision 88.8%` (`20.9 ms` median). Offline 125-Q real `CrossEncoder` (`ms-marco-MiniLM-L-6-v2` rev `233902d`, `RERANK_MIN_SCORE=0.0`): `Citation Precision 96.2%`, `Abstention Acc 95.2%` (`100%` on boilerplate trap), `False Abstain 26.0%` (`71.4%` on M1 short key-value/tables due to negative MS-MARCO logits, documented in `m7-evaluation-hardening.md`). Stratified 60-Q live (`local + opencode-go`): `Hit@5 100.0%`, `MRR 0.914`, `Comp Recall 99.0%`, `Answer Coverage 93.3%`, `Partial Acc 100.0%`, `Fully Grounded Acc 76.7%` (`0` false fully grounded), `Supported Claims 91.8%`, `Citation Validity 100.0%`, `15.3 s` median latency (`$0.000000` free-tier; `$0.0234` projected `gpt-4o-mini`); `76`-case `hybrid` claims `93.4%` acc / `0.0%` false support / `1.3%` false reject. Remaining gap: paid cloud embeddings unbenchmarked locally (`OPENAI_API_KEY`/`GEMINI_API_KEY` unset) and dataset stands at `125` Q vs original `>=200` draft note.

## M8 — Production readiness, reliability and operations ✅ done locally (container path blocked)

Full detail: [m8-production-audit.md](m8-production-audit.md), [m8-reliability-report.md](m8-reliability-report.md), [m8-security-report.md](m8-security-report.md), [m8-api-e2e-report.md](m8-api-e2e-report.md), [m8-operations-runbook.md](m8-operations-runbook.md), [m8-backup-restore.md](m8-backup-restore.md), [m8-cost-and-provider-resilience.md](m8-cost-and-provider-resilience.md).

- **Ingestion idempotency (M8-01):** `0011_document_processing_lease` adds a per-document lease; every status write is token-guarded, duplicate deliveries are no-ops, stale leases are taken over, `POST /reprocess` returns `409` while a run is live, and `make recover-stale` reports/recovers stranded documents (dry run by default).
- **Proxy-aware limits (M8-02):** `TRUSTED_PROXY_CIDRS` + right-to-left `X-Forwarded-For` walk; Compose sets the Docker ranges. Previously every client shared the nginx address as one bucket.
- **Readiness and liveness (M8-03):** `/healthz` is liveness only; `/readyz` reports per-dependency state, degrades on Redis/worker and fails only on Postgres/storage, with `?strict=1` for all-or-nothing. The worker publishes a heartbeat from startup and a 30 s cron.
- **Observability (M8-04, M8-10):** dependency-free `/metrics` (bounded route templates, latency histogram, job outcomes, queue depth, document status, stale processing, storage intents, worker heartbeat, auth/rate-limit counters); progress publishing uses the pooled Redis client.
- **Configuration safety (M8-07):** production boot rejects `DEBUG=true`, `COOKIE_SECURE=false`, empty CORS and wildcard origins.
- **Guest lifecycle (M8-14):** expired guest **access tokens** are rejected, not only refreshes and API keys.
- **Recovery (M8-09):** backup → scratch-database restore executed; row counts identical (126 users / 70 documents / 222 chunks / 258 messages), vector query and an authenticated API request succeeded against the restored database; RPO 24 h / RTO 1 h documented.
- **Deployment policy (M8-11, M8-12):** Compose restart policies, `init`, `no-new-privileges`, mem/cpu limits, json-file log rotation, 330 s worker grace, heartbeat health check, AOF Redis; migration-once invariant documented.

**Verified (2026-12-07):** live API-mode run against real `uvicorn` + `arq` + `opencode-go`: 3/3 documents ready, 9 answerable questions Hit@5 100% / MRR 0.870, citation validity 100%, page-quote verification 100%, abstention 100% (0 false answers), reload parity, delete 200→404 (`docs/m8-api-e2e-report.md`). `recover_stale_jobs.py` dry run found 8 genuinely stranded documents. New tests: operations 18, reliability 8, security 3, budget 4, API E2E 2.

**Blocked:** Compose/TLS execution (no Docker host). **Not implemented:** scheduled backups, hosted error tracking, circuit breaker, provider error metric series, SSE load test.

## M9 — Security and configuration hardening ✅ done (R-09 deferred)

- **Independent M8 review:** found and fixed a Critical lease-takeover race (a stale run could commit chunks after a newer run rebuilt the index), missing lease renewal, and a retry that its own fresh lease starved. See `docs/m8-independent-code-review.md`.
- **`rc_` prefix (R-13):** new keys are `rc_…`; `dm_` keys keep authenticating; prefix is a routing hint, the hash is the credential. Key creation/revocation throttled per account, failing open if Redis is down.
- **Explicit model names (R-14):** empty/whitespace models, malformed identifiers, missing credentials, bad URLs, non-positive timeouts and known embedding-dimension mismatches now fail at boot; no network call.
- **`/metrics`:** constant-time token compare, whitespace/short token rejected at boot, cached and deadline-bounded collection, public web container returns 404.
- **CSRF:** refreshed/logout require a rotated double-submit token plus an Origin allow-list.
- **Guest background spend:** a queued job no longer calls a provider after the guest session expired.

**Acceptance:** met except R-09. A production boot without model names fails with a clear message; the `last_used_at` write is still one `UPDATE` per authenticated API call (documented residual risk, not silently claimed as fixed).

---

## Independent vs. coupled work

- **Fully independent:** M3, M5, M9, and the storage-drainer half of M4 — can proceed in parallel with M2.
- **Coupled:** M2 depends on M1; M6 scoring depends on the M7 dataset and M2 verdicts; M8 needs infrastructure the repository cannot provide.
- **Requires an owner decision:** M2 verification budget (cost/latency), whether guests get LLM verification, and any public API additions for partial answers.

## Estimated effort

M2 ≈ 3–4 days; M3 ≈ 3 days; M4 ≈ 2 days; M5 ≈ 1–2 days; M6 ≈ 2 days; M7 ≈ 4–5 days (mostly dataset authoring); M8 ≈ 2–3 days once a Docker host exists; M9 ≈ 1 day.

---

## M10 — Deployment verification and operational closure ✅ done (conditionally)

| Finding | Work | Status |
|---|---|---|
| R-18 | Execute the Compose stack, TLS, full workflow, browser path | **done** — all evidenced in `docs/m10-*.md` |
| R-09 | Throttle API-key `last_used_at` writes | **done** — 60 s interval, DB-clocked conditional update, 7 tests |
| L-4 | nginx stale upstream after API recreate | **done** — Docker resolver + variable proxy_pass |
| L-5 | Orphaned ingest after worker SIGKILL | **done** — stale-ingest reaper + startup sweep, 5 tests, live recovery verified |
| L-6…L-9 | Backup/restore defects found by the drill | **done** — archive root, session termination, manifest self-hash, failure status |

Remaining: genuinely remote off-host bucket credentials (`BACKUP_S3_URI` on separate hardware), `STORAGE_BACKEND=s3` runtime path, OCR in containers, browser file-picker upload, and hosted error tracking.

## M11 — Off-host backup transport, verified restores and alerting ✅ done locally (remote bucket pending)

Full detail: [m11-backup-offsite.md](m11-backup-offsite.md), [m11-alerting.md](m11-alerting.md).

- **S3-compatible transport & read-back (`scripts/backup_s3.py`):** `upload | verify | download | list | prune | status` over `boto3`; requests versioning, inspects object lock (`BACKUP_S3_OBJECT_LOCK=1` fails when absent), re-downloads and verifies SHA-256 on every run, and fails with exit `3` on missing destination/credentials while keeping the local copy.
- **Per-object integrity & remote restore drill (`scripts/restore_verify.sh`):** `manifest.objects` / `objects.json` record SHA-256 for every file (`309` objects in the `1.2 GiB` run); restores from the bucket download into isolated containers (`pg`, `redis`, `api`, live `worker`), verify every extracted object hash, check an API download hash, resolve grounded citations (`71 s` end-to-end; `44 s` backup, `15 s` restore, `23 s` to service-ready), and ingest a new file.
- **Alerting (`scripts/monitor_alerts.py`):** 18 checks across backup age/failures/offsite, restore status, `/readyz`, `/metrics`, stuck leases, GC backlog, APFS free-bytes disk, and delta 5xx rate, scheduled every 15 min (`launchd` / `systemd`) with optional webhook/textfile output and Prometheus rules (`deploy/monitoring/recto.rules.yml`); `16` new tests (`test_backup_tooling.py`; full suite `382 passed, 1 skipped`).
- **Remaining:** configure a genuinely off-host bucket on separate hardware (all checks ran against `127.0.0.1:59111`).
