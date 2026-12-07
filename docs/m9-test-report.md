# M9 — Test Report

**Date:** 2026-12-07 · **Baseline:** `90c670e` · **Environment:** macOS (arm64), Python 3.12, local Postgres 16 + pgvector, local Redis, Node 20.

## Summary

| Suite | Result |
|---|---|
| Backend `pytest` | **354 passed, 1 skipped** |
| Ruff (`backend evals scripts`) | clean |
| Frontend `tsc --noEmit` | clean |
| Frontend `eslint` | clean |
| Vitest | **17 passed** |
| Vite production build | built |
| M7 offline evaluation gate | **exit 0** — Hit@5 98.1%, Hit@10 100.0%, MRR 0.890 (frozen baseline unchanged) |

The single skip is `test_claim_evals.py::test_live_claim_verification` guarded by `RECTO_LIVE_VERIFY_EVAL=1`. It is reported as skipped, never as a pass.

## Tests added in M9 (118)

| File | Count | Covers |
|---|---|---|
| `test_m9_lease_race.py` | 4 | stale-run chunk injection after takeover; retry after a killed run; just-started run not stolen; status write renews the lease |
| `test_m9_metrics.py` | 12 | token matrix (none/missing/invalid/empty/whitespace/wrong scheme/basic), bearer + header, whitespace-tolerant value, boot-time token rules, cache bounds collection, failing collection degrades, cardinality under random ids/paths, no identifier leakage, disabled → 404, no token echo |
| `test_m9_api_keys.py` | 17 | `rc_` format, hash-only storage, new-key auth (header + bearer), legacy `dm_` auth, revocation, 7 malformed/unknown shapes, wrong prefix, prefix collision, per-account throttle, listing unthrottled, Redis failure fails open, spoofed `X-Forwarded-For` cannot reset the bucket |
| `test_m9_provider_config.py` | 69 | valid configs, provider-specific identifiers, empty/whitespace/malformed models, credentials (missing, whitespace, not echoed), fake provider without models, custom endpoint normalisation, invalid URLs, localhost HTTP, non-positive timeouts (7 fields × 2), embedding-dimension bounds, known-model mismatch, unknown model, fallbacks (duplicate/primary/malformed), local reranker, no socket opened |
| `test_m9_csrf.py` | 14 | valid refresh, missing/invalid/empty/whitespace/long token, foreign Origin, no Origin, rotation, guest refresh, expired guest, logout (with/without session), API key unaffected, CORS |
| `test_m9_background.py` | 2 | expired-guest question bank is not answered; live guest still runs |

Two pre-existing tests were updated, not weakened:
- `test_api_security.py::test_auth_refresh_and_api_key_flow` — the refresh call now sends its CSRF header and the key assertion expects `rc_`;
- `test_api_security.py::test_password_reset_flow` — the stale-session request now carries a CSRF pair so it still proves the `401` (session invalidation), rather than being rejected earlier by the new CSRF check.

## Exact commands

```bash
PYTHONPATH=backend uv run pytest -q                                     # 354 passed, 1 skipped
uv run ruff check backend evals scripts                                 # clean
cd frontend && npx tsc --noEmit                                         # clean
cd frontend && npm run lint                                             # clean
cd frontend && npm test -- --run                                        # 17 passed
cd frontend && npm run build                                            # built in ~2s
PYTHONPATH=backend uv run python evals/run_evals.py --mode offline \
  --gate --baseline-json evals/baseline-m7-offline.json \
  --out-dir /tmp --out-stem ci-eval                                     # exit 0
```

## Reproduction of the Critical finding

Before the fix, the takeover test failed with:

```
AssertionError: stale run committed 1 duplicate chunk(s) after takeover
assert 2 == 1
```

After moving derived writes under `SELECT … FOR UPDATE`, the same test passes (`final == healthy`), and the M8 reliability suite (8 tests) still passes unchanged.

## Test taxonomy

| Layer | Files |
|---|---|
| Unit / configuration | `test_m9_provider_config.py`, metric helpers, rate-limit key window |
| Integration (real Postgres + Redis) | `test_m9_lease_race.py`, `test_m9_api_keys.py`, `test_m9_csrf.py`, `test_m9_background.py`, M8 reliability/operations |
| API end-to-end (ASGI) | `test_m9_metrics.py`, `test_m9_csrf.py`, `test_m9_api_keys.py`, `test_api_security.py`, `test_authorization_matrix.py` |
| Browser | existing Vitest component tests only; no Playwright run in M9 |
| Live provider | **not run** — M9 changes no provider integration; the M7/M8 baselines remain the live-provider evidence |
| Deployment (containers/TLS) | **not run** — see limitations |

## Not tested (explicit)

1. **Compose/TLS end to end.** Colima now provides a Docker daemon and all three images build, but the stack was not brought up and exercised; no claim is made about container health, migration ordering, TLS or volume permissions.
2. **Live browser CSRF flow.** The frontend change is typechecked, linted, unit-tested and built, but the refresh-after-expiry path was not driven in a real browser.
3. **Multi-worker limiter contention.** The limiter is Redis-atomic; two API replicas were not run.
4. **Scheduled off-host backups.** Still absent.
5. **Sustained provider outage / circuit breaker.** Unchanged from M8.
