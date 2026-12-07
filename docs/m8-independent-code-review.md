# M8 — Independent Code Review (performed during M9)

**Scope:** the code at `90c670e`, reviewed against its own claims. Reproduction used the live Postgres/Redis on this machine. Findings are ordered by severity; each names the exact function and the test that now pins it.

| ID | Severity | Finding | Status |
|---|---|---|---|
| L-1 | **Critical** | A run that lost its lease could still commit pages/chunks | fixed in M9 |
| L-2 | **High** | The lease was never renewed, so a slow run could be duplicated | fixed in M9 |
| L-3 | **High** | A killed job's arq retry was blocked by its own fresh lease (stranded document) | fixed in M9 |
| M-1 | **High** | `/metrics` compared the configured token with `!=` and accepted a whitespace-only token as valid | fixed in Phase 2 |
| M-2 | Medium | `/metrics` ran three aggregate SQL queries plus `ZCARD` on every scrape, with no cache or timeout | fixed in Phase 2 |
| M-3 | Medium | Metrics label set is bounded, but no test asserted it under adversarial input | fixed in Phase 2 |
| K-1 | Medium | API keys use the legacy `dm_` prefix; no `rc_` format, no management throttling | fixed in Phase 3 |
| C-1 | Medium | `/auth/refresh` relied on `SameSite=Lax` + CORS only; no CSRF token | fixed in Phase 5 |
| G-1 | Medium | Guest expiry was enforced per request but not before a queued background job's provider call | fixed in M9 |
| P-1 | Low | Provider/model configuration accepted empty strings until the first call | fixed in Phase 4 |
| R-1 | Low | Readiness reports `degraded` when no worker has ever run, which is correct for a combined deployment but surprising for API-only ones | documented |

---

## L-1 (Critical) — stale run commits derived rows after takeover

**Where:** `app/worker.py::process_document`, the page and chunk inserts, and `app/worker.py::_set_status`.

**Mechanism.** Only the *status* write was token-guarded. The page commit, the chunk commit and the embedding-ledger insert were unconditional ORM writes followed by `await db.commit()`. A run pauses at its longest step (embedding). Its lease expires; a second worker reclaims, deletes the partial rows and rebuilds a correct index; the first run resumes, inserts its chunks, commits, and only then discovers the loss when `_set_status` raises `LeaseLost`. Its rows stay behind.

**Reproduction (before the fix):**
`backend/tests/test_m9_lease_race.py::test_stale_worker_cannot_commit_chunks_after_takeover`
ran the real `process_document` twice with a pausing embedding provider:

```
AssertionError: stale run committed 1 duplicate chunk(s) after takeover
assert 2 == 1
```

**Impact.** Duplicate/mixed chunks in the index for the affected document: repeated evidence, inflated citation counts, and a document whose `chunk_count` disagrees with its rows. Not remotely exploitable (it needs a race with a real takeover), but it silently corrupts the evidence surface the product is built on.

**Fix.** Derived writes now happen in guarded critical sections. `_lock_owned` takes `SELECT processing_token ... FOR UPDATE`; pages, chunks, counts and the embedding ledger are committed inside it. A takeover is an UPDATE of the same row, so it serialises against the critical section: either it happens first (this run raises `LeaseLost` and commits nothing) or after (the takeover deletes these rows in its own rebuild). The lock is never held across parsing or embedding.

**Regression test:** the test above now asserts `final == healthy` and `status == "ready"`.

## L-2 (High) — lease not renewed

**Where:** `_set_status`.

A 300-page ingest with OCR and a slow embedding provider can legitimately run longer than `DOCUMENT_PROCESSING_STALE_SECONDS` (900 s). The lease timestamp only moved at acquisition, so a second delivery could take over a *live* run. Combined with L-1 that was corruption; alone it is duplicated provider spend.

**Fix:** every token-guarded status write also sets `processing_started_at = now()`, so the lease follows the run's actual progress while keeping database time authoritative.

## L-3 (High) — killed job's retry blocked by its own lease

**Where:** `_acquire_lease`.

arq kills a job at `job_timeout=300`. The lease stays fresh for up to 900 s. With `max_tries=3` and a short backoff, every retry saw a live lease and returned `skipped_duplicate` — the job "succeeded", the document stayed `parsing` until an operator ran `make recover-stale`.

**Fix:** a live run refreshes `doc:run:{id}` in Redis every `DOCUMENT_RUN_HEARTBEAT_SECONDS` (15 s, TTL 45 s). Acquisition may reclaim when the lease is older than `DOCUMENT_RUN_HEARTBEAT_GRACE_SECONDS` (30 s) *and* no heartbeat exists. A just-started run (< 30 s) is never stolen; if Redis is unreachable, the code falls back to age-only acquisition so the queue is already dead anyway.

**Tests:** `test_retry_after_a_killed_run_takes_over_before_the_stale_window`, `test_a_just_started_run_is_not_stolen`, `test_status_writes_renew_the_lease`.

## M-1 / M-2 (High / Medium) — `/metrics` access control and scrape cost

See `docs/m9-metrics-hardening.md`. In short: token comparison was `supplied != settings.metrics_token` (not constant-time), an all-whitespace `METRICS_TOKEN` was treated as configured and matched by the same whitespace, and every scrape issued three aggregate queries and a Redis call with no cache or bound.

## Reviewed and found sound

- **Proxy identity:** `client_ip` ignores `X-Forwarded-For` unless the peer is trusted, walks the chain right-to-left, and returns the first untrusted hop. A forged leading address is discarded because the appended peer is the last trusted hop; malformed values fail the `ip_address` parse and stay as a literal (never trusted). Trusted ranges are configuration, not assumptions — Compose lists RFC1918, and a deployment behind a different proxy must set them.
- **Readiness:** Postgres/storage failures are 503; Redis/worker failures are `degraded`; `?strict=1` restores all-or-nothing. A worker that stops refreshing its heartbeat becomes `stale` within `WORKER_HEARTBEAT_TTL_SECONDS`.
- **Guest expiry:** enforced on JWT access, refresh and API keys from the database row (not token claims), so a cached token cannot outlive the session.
- **Tenant scoping:** the M5 matrix still passes; the summary cache key includes the user id; background jobs derive the owner from the row.
- **Rate-limit identity** hashes the credential rather than storing it, and keys on bucket/minute so keys expire.
