# M9 — Phase 0 Baseline Audit

**Date:** 2026-12-07 · **Baseline commit:** `90c670e` (M8) · **Working tree at start:** one modified file (`backend/Dockerfile`, lockfile pin from the interrupted deployment attempt) and three untracked `brag-output*/` directories unrelated to Recto.

## Repository state

| Check | Result |
|---|---|
| `git log --oneline -5` | `90c670e` (M8), `4238348` (M7 docs), `4e048f7` (M7), `9c56fbe` (M6), `96dc8ce` (M5) |
| M8 commit is HEAD | yes |
| Unrelated modifications | `backend/Dockerfile` (`COPY uv.lock` + `uv export --frozen`), untracked `brag-output*/` |
| Migrations on disk | `0001` … `0011_document_processing_lease` |
| Applied revision (live DB) | `0011 (head)` |
| Test DB revision | `head` — `backend/tests/conftest.py` upgrades before tests; M8 tests also upgrade defensively |

## Pre-change verification (unmodified tree)

```
PYTHONPATH=backend uv run pytest -q      → 236 passed, 1 skipped in 49.71s
uv run ruff check backend evals scripts  → All checks passed!
cd backend && alembic current            → 0011 (head)
```

The single skip is `test_claim_evals.py::…` guarded by `RECTO_LIVE_VERIFY_EVAL=1`; it is not counted as a pass.

Frontend checks were re-run in Phase 7 after changes, not here, because no frontend file was touched yet at this point.

## Documented M8 limitations (unchanged)

| Limitation | Still true? | Notes |
|---|---|---|
| Compose/TLS never executed | **no longer blocked** | Docker CLI existed but no daemon; Colima 0.10.3 installed and started during this run, Compose 5.8.1 installed. Images build; the stack itself is **not yet verified** end to end and is not claimed as verified. |
| Scheduled off-host backups | yes | Drill passed in M8; no timer, no off-host copy. |
| Budget check-then-spend | yes | Accepted limitation, bounded overshoot. |
| Per-process concurrency semaphores | yes | Documented deployment invariant. |
| No circuit breaker / error tracking | yes | Unchanged. |
| S3 object backup | yes | Operator responsibility. |

## New observations from this baseline pass

1. **`/metrics` token comparison is not constant-time** (`supplied != settings.metrics_token`), and a whitespace-only configured token is accepted as a "set" token — both are Phase 2 items.
2. **`/metrics` runs three aggregate SQL queries plus a Redis `ZCARD` per scrape** with no caching or bound; it swallows failures but repeats the work on every request.
3. **API keys are minted with a `dm_` prefix**, which is also the older brand prefix; M9 requires `rc_` with legacy acceptance.
4. **No CSRF token exists for `/auth/refresh`**; protection is `SameSite=Lax` plus CORS only.
5. **The processing lease is never renewed** and the worker's chunk/page writes are not token-guarded: a run that loses its lease can still commit derived rows after a takeover (see Phase 1).

## Baseline verdict

The tree is coherent, tests are green, and the M8 commit is a clean starting point. No frozen evaluation label, baseline JSON, or M7 gate file was modified in M8 or since.
