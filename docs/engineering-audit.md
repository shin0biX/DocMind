# Recto — Engineering Audit

**Scope:** the repository at commit `ccc8fea` (post-rename), audited against the running implementation rather than the README.
**Method:** static inspection of every claim-critical path, one full test run (103 backend + 12 frontend), and code-level tracing of the five workflows (ingest, answer, auth, extraction, delete). Every finding below cites the file that produced it.
**Status legend:** `confirmed` = observed in code/tests, `risk` = plausible but not yet reproduced, `fixed` = remediated with a passing regression test in this audit cycle.

Test baseline at audit time: `ruff` clean, `pytest` 103 passed, `vitest` 12 passed, `tsc --noEmit` clean. After M1.1: 112 passed.

---

## R-01 — Grounding counts citation presence, not claim support

- **Severity:** Critical
- **Category:** Evidence integrity
- **Location:** `backend/app/services/citations.py::grounding`, `::claims_breakdown`; consumed at `backend/app/routers/chat.py` (pre-verification) and `evals/run_evals.py` (`supported_claims`)
- **Observed:** `grounding()` returns `(sentences_with_a_valid_marker, sentences)`. `claims_breakdown()` marks a sentence `supported` if any marker in it resolves. Nothing compares the sentence to the chunk text.
- **Why it matters:** the product's promise is "every claim is checked against its source". In practice a model that writes "notice period is 45 days [1]" while source 1 says "30 days" is reported as `GROUNDED 1/1 CLAIMS` and passed to the Evidence Inspector as `SUPPORTED`. The metric that users trust is the metric that cannot fail.
- **Evidence:** `grounding("The termination notice period is 45 days [1].", {1}) == (1, 1)` — asserted in `backend/tests/test_verify.py::test_number_mismatch_is_not_supported`, which also asserts the new verifier rejects it.
- **Fix (implemented):** `backend/app/services/verify.py` verifies each sentence against the text of the chunks its markers actually cite. Numeric/money atoms must appear in the evidence; dates must match; remaining content tokens must clear a coverage floor. Verdicts `supported | partial | unsupported` are emitted alongside a `grounding` payload of `{supported, partial, unsupported, total}`.
- **Dependencies:** none. **Tests:** `backend/tests/test_verify.py` (9 cases: number mismatch, paraphrase, wrong source, currency, no marker, multi-source, date mismatch, aggregation).
- **Complexity:** M (≈1 day). **Residual:** the verifier is lexical; it does not detect negation or entailment. See R-02.

## R-02 — No entailment/contradiction check; verification is lexical

- **Severity:** High
- **Category:** Evidence integrity
- **Location:** `backend/app/services/verify.py`
- **Observed:** after R-01 the verifier compares atoms and content words. "The agreement may **not** be terminated early [1]" against a source saying it may be terminated still overlaps on all content words.
- **Why:** negation, numeric direction ("at least" vs "at most"), and entity swaps ("Northwind" vs "Aster") are the highest-value hallucinations and lexical overlap cannot see them.
- **Evidence:** by construction; no negation test exists yet, and `test_fully_unsupported_overlap_is_unsupported` only covers disjoint topics.
- **Fix:** add a calibrated NLI/entailment step. Options: a small sentence-level verifier prompt using the *fast* model with `temperature=0` and a strict JSON contract, or a local cross-encoder NLI model. Must run per sentence, batched, with a timeout and a fall back to the lexical verdict on failure.
- **Dependencies:** R-01 (done), provider interface. **Tests:** negation, entity swap, unit/direction mismatch, contradictory multi-source pairs.
- **Complexity:** L (2–3 days incl. calibration). **Decision required:** cost/latency budget per answer (see remediation M2).

## R-03 — Invalid citation markers remain visible in the answer text

- **Severity:** High
- **Category:** Evidence integrity
- **Location:** `backend/app/routers/chat.py` (post-generation), `citations.parse_markers`
- **Observed:** `parse_markers()` filters markers to `1..k` for the citations payload, but the stored/streamed `answer` string is untouched. If the model invents `[7]` with 6 sources, the user sees `[7]` in the answer with no corresponding chip, and the sentence counts as unsupported.
- **Why:** a dangling marker looks like a citation and erodes trust; it also renders as plain text in exports.
- **Evidence:** `answer = "".join(answer_parts)` is persisted as-is; `citations` is built from `valid` only.
- **Fix:** strip or neutralise out-of-range markers from the rendered answer before persisting, and record how many were removed in the `usage` payload (`invalid_markers`). Keep raw text out of the UI.
- **Dependencies:** none. **Tests:** answer with `[9]` → text has no `[9]`, citation count unchanged, usage reports 1 invalid marker.
- **Complexity:** S (½ day).

## R-04 — Abstention is binary and computed before generation

- **Status:** fixed in M2 (2026-12-06, claim-level partial verification) and **R-04b fixed in M6** (2026-12-06, multi-part decomposition, component-level retrieval/abstention & 6-state UI/API reporting). See `docs/m6-abstention-calibration.md`.
- **Severity:** High
- **Category:** Answer reliability
- **Location:** `backend/app/services/retrieval.py::should_abstain`, `retrieve`; `chat.py` "NOT FOUND IN THIS DOCUMENT" branch
- **Observed:** `retrieve()` either returns chunks or `[]`. If it returns anything, the full question is answered; if `[]`, a single fixed message is returned. There is no notion of "answered part 1, could not find part 2".
- **Why:** multi-part questions ("what is the term and the liability cap?") silently drop the unanswered half while still showing `GROUNDED`. Partial answers are the most common real failure mode for document Q&A.
- **Evidence:** `if not chunks: ... answer = "NOT FOUND IN THIS DOCUMENT"` is the only abstention state; no per-subquestion structure exists.
- **Fix:** (a) detect multi-part questions in routing; (b) run retrieval per subquestion; (c) let the prompt answer what is supported and emit an explicit "NOT FOUND: <subquestion>" section; (d) verify each subclaim independently.
- **Dependencies:** R-02 for verification of the split claims; routing changes.
- **Tests:** two-part question with evidence for one part only; false-premise question; contradictory evidence pair.
- **Complexity:** L.

## R-05 — Abstention threshold ignores reranker and lexical strength

- **Status:** fixed in M6 (2026-12-06) — `retrieve_bundle()` / `evaluate_abstention()` combine vector cosine, strict lexical hits, `content_coverage`, and `best_rerank_score` (`RERANK_MIN_SCORE`, calibrated `RERANK_LEXICAL_MIN_SCORE=0.22`); validated on the 80-question eval sweep (`evals/calibration.json`) and 24-question live LLM run (`evals/report-live.md`). See `docs/m6-abstention-calibration.md`.
- **Severity:** Medium
- **Category:** Retrieval
- **Location:** `backend/app/services/retrieval.py` (`best_similarity` from vector rows only; `settings.rerank_top_n` path)
- **Observed:** abstention is decided from `max(vector similarity)` and whether any lexical row matched. When `RERANKER=local`, the cross-encoder score that actually orders the top-N is never compared to a floor. A chunk can be promoted into the answer on a weak vector match, or a strong rerank match can be discarded because the vector score was low.
- **Why:** the abstain decision and the ordering decision use different signals, so "the retriever returned something" becomes the real gate — exactly the behaviour the spec forbids.
- **Evidence:** `should_abstain(lexical_ids, best_similarity, provider)` signature; rerank scores are not passed to it.
- **Fix:** return `(chunks, best_rerank_score, best_vector_score)` from retrieval and add `RERANK_MIN_SCORE`, calibrated per reranker model; abstain when all signals are below their floors.
- **Dependencies:** none. **Tests:** synthetic candidate set with low re-rank score → abstain.
- **Complexity:** M.

## R-06 — Compressed upload size is capped; decompressed size is not

- **Status:** fixed in M3 (2026-12-06) — `services/sandbox.py` streams every archive member against configurable entry/size ceilings; declared sizes are only a pre-check. See `docs/m3-ingestion-security.md`.
- **Severity:** High
- **Category:** Ingestion security
- **Location:** `backend/app/services/parsers.py::parse_docx`, `::parse_pptx`, `::parse_xlsx`; `ingest.read_upload_bounded`
- **Observed:** uploads are capped at `MAX_UPLOAD_MB` of *compressed* bytes. DOCX/PPTX/XLSX are ZIP containers read through python-docx / python-pptx / openpyxl. There is no check on total uncompressed size and no entry-count cap. A 1 MB crafted archive can expand to gigabytes of XML and exhaust worker memory.
- **Why:** OOM-killed workers look like random ingestion failures, and a single tenant can starve every other job.
- **Evidence:** no `uncompressed`, `total_size`, or `infolist` guard exists in the parser layer (grep across `parsers.py`, `ingest.py`).
- **Fix:** before each office parse, open the archive read-only, sum `ZipInfo.file_size`, reject over a configurable `MAX_UNCOMPRESSED_MB` and over `MAX_ZIP_ENTRIES`, then parse. Same guard for OOXML image-heavy decks.
- **Dependencies:** none. **Tests:** zip with one 10 MB-declared entry, archive with 50 000 entries, normal docx still parses.
- **Complexity:** S–M.

## R-07 — In-process parsers have no timeout and cannot be cancelled

- **Status:** fixed in M3 (2026-12-06) — parsing runs in a child process (`services/parse_runner.py`) that is killed at `PARSE_TIMEOUT_SECONDS`; rejections are permanent and never retried.
- **Severity:** High
- **Category:** Reliability / DoS
- **Location:** `backend/app/worker.py` (`asyncio.to_thread(ingest.parse_pdf …)`), `parsers.py`
- **Observed:** arq's `job_timeout = 300` bounds the *job*, but parsing runs in a thread with no timeout. A pathological PDF keeps a thread alive after the job is cancelled; repeated uploads accumulate threads (default pool is bounded, so the whole worker stalls).
- **Why:** one hostile or corrupt file degrades ingestion for everyone; the retry policy then re-runs the same poison file three times.
- **Evidence:** `to_thread` calls at `worker.py:103,147,169,170` with no `wait_for`; only subprocess calls carry timeouts (`timeout=60/120/600`).
- **Fix:** run parsing in a `ProcessPoolExecutor` (or a subprocess per document) with `asyncio.wait_for`, and mark the document `failed` with a readable "parsing timed out" error on expiry. Do not retry timeout failures blindly.
- **Dependencies:** R-06, worker refactor. **Tests:** monkeypatched slow parser → job ends `failed`, worker still serves the next job.
- **Complexity:** M–L.

## R-08 — Upload can orphan a stored file; delete can orphan a row

- **Status:** fixed in M4 (2026-12-06) — `storage_gc` intents are committed before the object is written and with the row deletion; a drainer plus reconciliation retries and reports. See `docs/m4-storage-consistency.md`.
- **Severity:** Medium
- **Category:** Storage consistency
- **Location:** `backend/app/routers/documents.py::upload_documents`, `::delete_document`
- **Observed:** upload writes the object to storage *before* the `INSERT` and enqueue. If the commit or enqueue fails, the object is left behind with no row. Delete does the reverse order (file first, then row), so a failed DB delete leaves chunks pointing at a missing file.
- **Why:** orphaned files accumulate cost forever with no way to find them; broken rows produce 404s inside a previously working document.
- **Evidence:** `await storage.put(key, data)` precedes `db.add(doc)`/`commit`; `delete_document` calls `await storage.delete(...)` before `await db.delete(doc)`.
- **Fix:** introduce a `storage_gc` table (or transactional outbox) written in the same transaction as the row change, drained by a worker job; make upload cleanup-on-failure explicit. This also gives account deletion a retry path when a file delete fails.
- **Dependencies:** new migration. **Tests:** forced commit failure → object removed or queued; forced delete failure → row stays consistent with a retry record.
- **Complexity:** M.

## R-09 — API-key authentication writes and commits on every request

- **Severity:** Medium
- **Category:** Performance / availability
- **Location:** `backend/app/deps.py::_user_from_api_key`
- **Observed:** every authenticated call updates `api_keys.last_used_at` and commits. This turns reads into writes, serialises on the row, and can fail the request after authentication if the commit errors (read replica, lock timeout).
- **Why:** a busy integration multiplies write load across the whole database.
- **Evidence:** `key.last_used_at = datetime.now(UTC); await db.commit()` inside the auth dependency.
- **Fix:** throttle updates (write only when older than N minutes) and do them outside the request path (worker/job), or use an `UPDATE … WHERE last_used_at < now() - interval` with `suppress`.
- **Dependencies:** none. **Tests:** two calls within a minute produce a single update.
- **Complexity:** S.

## R-10 — PPTX preview endpoint performs unbounded server-side conversion

- **Status:** fixed in M3/M4 (2026-12-06) — previews are generated during ingest and the request path is bounded by a 2-way semaphore plus `PREVIEW_TIMEOUT_SECONDS`; since M4 the converter runs in its own process group, so a timeout or cancelled request kills `soffice` and its children rather than leaving them running.
- **Severity:** Medium
- **Category:** DoS / resource control
- **Location:** `backend/app/routers/documents.py::get_pdf_preview`, `services/slides.convert_office_to_pdf`
- **Observed:** `GET /documents/{id}/preview` for a `.ppt/.pptx` runs LibreOffice in a thread on first request. The only gate is a per-document lock; there is no global concurrency limit, no input size cap specific to conversion, and the result is cached only after success.
- **Why:** an authenticated user can pin CPU with many documents or repeat after cache eviction.
- **Evidence:** `_PREVIEW_LOCKS` is per doc-id; no semaphore; `convert_office_to_pdf` invoked directly in the request path.
- **Fix:** move conversion to the worker (produce the preview during ingest), or gate it behind a bounded semaphore plus a size/page cap, returning 202 while it is generated.
- **Dependencies:** worker change. **Tests:** concurrent preview requests stay within the configured concurrency.
- **Complexity:** M.

## R-11 — Preview lock registry grows without bound

- **Status:** partly fixed in M4 (2026-12-06) — entries are removed on delete and held only for a conversion, but the dict still keeps one lock per document previewed in a process. A `WeakValueDictionary` remains a cleanup, not a correctness issue.
- **Severity:** Low
- **Category:** Resource leak
- **Location:** `backend/app/routers/documents.py::_PREVIEW_LOCKS`
- **Observed:** locks are inserted per document id and only removed in `delete_document`. Documents that are never deleted keep an entry for the process lifetime.
- **Why:** slow memory growth in long-lived API processes; small but avoidable.
- **Evidence:** `_PREVIEW_LOCKS.setdefault(doc.id, asyncio.Lock())`.
- **Fix:** `weakref.WeakValueDictionary` or an LRU of locks.
- **Complexity:** S.

## R-12 — Guest upload quota is racy

- **Status:** fixed in M4 (2026-12-06) — the count is re-checked under the per-user advisory lock inside the insert transaction (M3's lock was released by the upload-intent commit, which the new concurrency test caught). Two parallel uploads at cap 1 now return 200/429.
- **Severity:** Low
- **Category:** Abuse control
- **Location:** `backend/app/routers/documents.py::upload_documents`
- **Observed:** `doc_count` is read once, incremented in Python, and compared per file. Two concurrent requests can both pass the limit check.
- **Why:** guest caps are an abuse control; a racy cap is a soft cap.
- **Fix:** enforce with a `SELECT count(*)` inside the insert transaction plus a per-user advisory lock, or a DB-level constraint trigger.
- **Complexity:** S.

## R-13 — Legacy `dm_` API-key prefix after the rename

- **Severity:** Low
- **Category:** Consistency / branding
- **Location:** `backend/app/routers/api_keys.py::create_api_key`, `backend/app/deps.py`
- **Observed:** keys are still minted as `dm_<token>` and `deps.py` treats any bearer token starting with `dm_` as an API key.
- **Why:** user-visible prefix contradicts the product name; the prefix check is also the only thing separating key and JWT paths.
- **Fix:** mint `rc_` and accept both prefixes for a deprecation window.
- **Complexity:** S.

## R-14 — Model names remain hardcoded defaults

- **Severity:** Low
- **Category:** Configuration
- **Location:** `backend/app/config.py` (`llm_model_chat`, `llm_model_fast`, `embedding_model`, `rerank_model`)
- **Observed:** defaults are `gpt-4o-mini`, `text-embedding-3-small`, and a specific cross-encoder. A deployment that forgets to set them silently calls a model the operator never chose.
- **Why:** the project rule is "never hardcode model names"; also breaks the fake-provider offline contract if a provider path is misconfigured.
- **Fix:** require explicit model names when the provider is not `fake` (validator), keep defaults only for the fake provider.
- **Complexity:** S.

## R-15 — Demo/private boundary is correct, but only by convention

- **Severity:** Medium (risk)
- **Category:** Multi-tenancy
- **Location:** retrieval SQL (`(c.user_id = :uid OR d.is_demo)`), `documents._get_doc(allow_demo=True)`
- **Observed:** every retrieval query and document read admits demo rows. That is intended. However the same predicate appears in 8 hand-written SQL statements and 3 Python helpers, so a future query that forgets it, or a bug that lets a user mark their own document `is_demo`, would silently expose data.
- **Evidence:** `VECTOR_SQL`, `LEXICAL_SQL`, `FULL_ORDERED_SQL`, `EXACT_ITEM_SQL`, and their `_PER_DOC` variants all repeat the clause; no route can set `is_demo`.
- **Fix:** centralise the visibility predicate in one SQL fragment builder, and add a test asserting no user-writable route sets `is_demo`.
- **Complexity:** S–M.

## R-16 — Cross-tenant API coverage is thin

- **Severity:** High
- **Category:** Security testing
- **Location:** `backend/tests/test_api_security.py`
- **Observed:** tenancy tests exist for the main document/chat paths but there is no systematic IDOR matrix across summaries, extractions, question banks, collections, exports, files, pages, previews and comparison — the endpoints added later.
- **Why:** an authorization gap added with a new router is exactly what a happy-path suite misses.
- **Evidence:** endpoint inventory (13 routers) vs the tests present in `test_api_security.py`.
- **Fix:** table-driven test that, for two real users with their own documents, iterates every resource route by method and asserts 404 (not 403) for foreign ids, plus demo-boundary assertions.
- **Complexity:** M.

## R-17 — Evaluation cannot detect the failures that matter

- **Severity:** High
- **Category:** Evaluation
- **Location:** `evals/run_evals.py`, `evals/dataset.jsonl`
- **Observed:** 30 questions over 3 synthetic documents; "supported claim" is computed from marker presence (the same defect as R-01); no answer-correctness, citation-precision, partial-answer, contradiction, table, OCR or injection cases; provider modes are mixed into one report footer.
- **Why:** the baseline metrics describe a pipeline that cannot fail, so regressions in answer quality are invisible.
- **Fix:** expand to ≥200 reviewed questions across the listed categories, score claim entailment with the verifier (and later NLI), report per-provider, and gate CI on a deterministic subset.
- **Complexity:** L (data-heavy).
- **Status (M7, 2026-12-07 — substantially mitigated; `>=200` delta & commercial-key gaps documented):** Rebuilt the synthetic corpus (`12` docs across PDF/tables, Tesseract OCR PDF, DOCX, XLSX, PPTX, TXT), expanded independent evals to `125` questions (`evals/dataset.jsonl`) + `76` labelled claims (`evals/claims.jsonl`), separated offline `fake`, offline `CrossEncoder` (`ms-marco-MiniLM-L-6-v2` `233902d`), and 60-question stratified live `opencode-go` reports, eliminated zero-coercion on unpriced models, added `test_m7_adversarial_regressions.py` and the `eval-gate` CI check (`evals/baseline-m7-offline.json`). Remaining deltas vs the draft audit target: `125` Q vs `>=200` draft count and commercial `OPENAI_API_KEY` / `GEMINI_API_KEY` cloud embeddings unbenchmarked locally (`docs/m7-evaluation-hardening.md`).

## R-18 — Production path unvalidated; backups manual

- **Status (M8, 2026-12-07 — partially addressed):** the operational surface was audited and hardened; the Compose/TLS path remains **blocked** (no Docker on this host). Added: readiness that separates hard failures from degradation, worker heartbeat + health check, `/metrics`, trusted-proxy rate-limit identity, production config validation, processing leases with stale-job recovery, cancellable-safe ingest, an executed backup → scratch-restore drill with measured counts and RPO/RTO, and Compose restart/limit/log/stop policy. Still open: container execution, TLS, scheduled backups, error tracking, circuit breaker. See `docs/m8-production-audit.md` and the M8 reports.
- **Severity:** High
- **Category:** Operations
- **Location:** `docker-compose.yml`, `Makefile`, `scripts/backup.sh`
- **Observed:** Docker is not installed on the review machine, so `make up`, TLS, healthchecks and migrations have never been exercised end to end. Backups are manual and there is no verified restore drill or RPO/RTO statement. No structured logging/error tracking/metrics are wired.
- **Why:** "works on the author's laptop with local Postgres" is not production readiness.
- **Fix:** validate compose on a Docker host (health checks, migration ordering, TLS via the proxy, secrets), add scheduled backups with a restore test, and add structured logs + basic metrics endpoints.
- **Complexity:** M–L, environment-dependent.

## R-19 — Verified-good areas (checked, no action)

Recorded so future audits do not re-litigate them:

- Extraction confidence is **derived** from quote verification (`extract.py::confidence` forces `low` when `verified` is false) — the "citation that only discusses the topic" failure does not apply there.
- Document deletion cascades in Postgres via `ON DELETE CASCADE` with deferred FKs (migration `0005`), and account deletion removes rows first, then storage, tolerating per-file failure (`account.py`).
- Refresh tokens carry a `session_version` and are rejected when it is stale; the cookie is `httpOnly`, `SameSite=Lax`, and `Secure` when configured.
- Uploads are content-sniffed and bounded while streaming; `/documents/{id}/file` serves active content as a sandboxed attachment with `nosniff`.
- Retrieved text is delimited in the prompt and the model has no tools.
- Worker ingest is idempotent on retry (pages/chunks deleted before re-insert) and the document state machine is monotonic.

---

## Summary

| Severity | Count |
|---|---|
| Critical | 1 |
| High | 6 |
| Medium | 6 |
| Low | 4 |

The single most important defect — grounding by citation presence — is now fixed and covered by regression tests. The next highest-value work is claim entailment (R-02), partial answers (R-04), ingestion resource bounds (R-06/R-07), and the authorization matrix (R-16).

---

## M8 — Production audit findings (2026-12-07)

Full detail, evidence and dispositions: [m8-production-audit.md](m8-production-audit.md).

| ID | Severity | Finding | Status |
|---|---|---|---|
| M8-01 | High | Duplicate/concurrent ingest had no lock; a crashed job stranded a document with no recovery path | fixed — database processing lease, guarded status writes, stale takeover, `make recover-stale` |
| M8-02 | High | Rate-limit identity collapsed to the proxy address in Compose (one global bucket) | fixed — `TRUSTED_PROXY_CIDRS`, right-to-left chain walk, spoofing ignored |
| M8-03 | High | `/readyz` returned 503 for a Redis blip and never checked the worker | fixed — degraded vs failed readiness, worker heartbeat, `?strict=1` |
| M8-04 | High | No operational metrics | fixed — `/metrics` with bounded labels, queue depth, job outcomes, stale/storage gauges |
| M8-05 | Medium | Budget is check-then-spend | accepted limitation — bounded overshoot, documented and tested |
| M8-06 | Medium | Concurrency limits are per process; preview lock registry grew | partly fixed — weak lock registry; per-process bound documented as a deployment invariant |
| M8-07 | Medium | Production accepted `DEBUG=true`, `COOKIE_SECURE=false`, empty CORS | fixed — boot-time validators |
| M8-08 | Medium | Cancelled stream persists nothing but may still record spend | documented behaviour — pinned by test (no partial/completed-looking message) |
| M8-09 | Medium | Backup skips S3 objects; restore never drilled this cycle | drill done locally with exact counts; S3 backup still operator-owned |
| M8-10 | Low | Progress publishing opened a Redis connection per event | fixed — pooled client, debug-level failure |
| M8-11 | Low | Compose lacked restart/limit/log/stop policy | fixed — config only; execution blocked |
| M8-12 | Low | Migrations run on API boot | documented invariant — migrate once before scaling |
| M8-14 | Medium | Expired guest JWT access tokens were still accepted (found in M8) | fixed — JWT path checks `expires_at`; test covers five routes |

---

## M9 — Independent review findings (2026-12-07)

Full detail: [m8-independent-code-review.md](m8-independent-code-review.md), [m9-security-review.md](m9-security-review.md).

| ID | Severity | Finding | Status |
|---|---|---|---|
| L-1 | Critical | A run that lost its lease could still commit pages/chunks after a takeover | fixed — `_lock_owned` row lock around derived writes; reproduced before fixing (2 chunks vs 1) |
| L-2 | High | Lease never renewed; a slow run could be duplicated | fixed — status writes renew `processing_started_at` |
| L-3 | High | A killed job's arq retry was blocked by its own fresh lease | fixed — run heartbeat + 30 s grace takeover |
| M-1 | High | `/metrics` token compared with `!=`; whitespace-only token accepted | fixed — `compare_digest`, boot-time token rules |
| M-2 | Medium | Three aggregate queries + `ZCARD` per scrape, unbounded | fixed — 10 s cache, 2 s deadline |
| K-1 | Medium | No `rc_` prefix; key management unthrottled | fixed — `rc_`, legacy `dm_`, per-account limiter |
| C-1 | Medium | Refresh/logout protected only by `SameSite` + CORS | fixed — double-submit token + Origin allow-list |
| G-1 | Medium | Queued background job could spend a provider call for an expired guest | fixed — expiry checked before and during the job |
| P-1 | Low | Empty/whitespace model names and bad URLs survived until first use | fixed — provider configuration validators |
| T-1 | Low | Login returns before argon2 verification for an unknown email (timing signal) | accepted — identical body, rate-limited; documented in `m9-security-review.md` |

---

## M10 operational findings (2026-12-07)

Found by running the Compose stack, not by reading code.

| ID | Severity | Finding | Status |
|---|---|---|---|
| L-4 | High | nginx resolved `api` once at start; recreating the API container (every upgrade) returned 502 until a manual reload | fixed — Docker resolver `127.0.0.11 valid=10s` + variable `proxy_pass`; verified by rebuild/recreate with no reload |
| L-5 | High | A SIGKILLed worker left the document `parsing` forever: arq never retries an orphaned job and the DB lease stayed held | fixed — `reap_stale_ingests` cron + startup sweep with heartbeat detection and per-minute dedupe; 5 regression tests; live kill test recovered in ≤120 s with no duplicate chunks |
| L-6 | Medium | Backup archived `/data` instead of `/data/storage`, so objects restored one level too deep and `GET /documents/{id}/file` returned 404 on restored data | fixed — archive `-C /data/storage .`; restored file is byte-identical (sha256) to the original |
| L-7 | Medium | Restore failed while an old drill container held a connection (`database is being accessed by other users`) | fixed — terminate sessions of the isolated target only, before DROP/CREATE |
| L-8 | Low | `manifest.json` included its own checksum, so verification always failed against it | fixed — manifest excluded from the artefact list |
| L-9 | Low | Backup preflight aborts exited 1 without writing failure status, leaving only a stale `last-success.json` | fixed — `fail()` writes `last-failure.json` too |
| R-09 | Medium | `api_keys.last_used_at` written on every authenticated request | fixed — conditional, DB-clocked, monotonic UPDATE at most once per `API_KEY_LAST_USED_INTERVAL_SECONDS` (default 60); 7 tests |

R-18 (production readiness) moves from `blocked` to **conditionally closed**:
deployment, TLS, workflow and restore are evidenced; off-host backup remains
open. No Critical or High finding is unresolved without explicit acceptance.
