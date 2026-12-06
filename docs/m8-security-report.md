# Recto — M8 Security Report

**Scope:** tenant isolation and authorization beyond the M5 route matrix — indirect paths, lifecycle edges, caches and background jobs.

**Baseline preserved:** the M5 authorization matrix (`backend/tests/test_authorization_matrix.py`, 4 tests) still passes unchanged, covering all 59 HTTP routes, cross-tenant ID substitution for JWT/API-key/bearer-key/guest actors, demo read-only semantics, and mixed multi-document rejection.

---

## 1. Finding fixed in M8: expired guest access tokens were still accepted

- **Severity:** Medium (lifecycle isolation; 15-minute exposure window).
- **Evidence:** `deps.get_current_user` checked that the user row exists but did not check `expires_at` on the JWT path. Expiry was enforced on refresh and on API keys only (M5).
- **Impact:** a guest whose 24-hour session ended could keep calling every authenticated route until the current 15-minute access token expired; the M5 matrix claim "expired guest sessions fail with 401" was true for refresh/API-key paths, not for access tokens.
- **Fix:** the JWT path loads the `User` it already needed and rejects an expired guest with `401 Guest session expired`.
- **Test:** `test_expired_guest_access_token_is_rejected_everywhere` covers `/usage`, `/documents`, `/chat`, `/auth/me/export` and `/api-keys`, and first asserts the same token works while the session is valid (so the test measures expiry, not guest status).

## 2. Indirect access paths tested

| Path | Result | Test |
|---|---|---|
| Multi-summary cache (`msum:{user_id}:{digest}`) | Tenant-scoped; identical documents under two users produce different keys; deterministic per tenant; a document version change produces a new key | `test_multi_summary_cache_key_is_tenant_scoped` |
| Background question-bank job | Owner derived from `bank.user_id`; a job for tenant A leaves tenant B's bank and items untouched | `test_question_bank_job_only_writes_its_own_tenant` |
| Streaming chat tenant scope | Retrieval SQL is the centralized `CHUNK_VISIBILITY_SQL`; cross-tenant document ids 404 before a conversation is created (M5, re-run) | `test_cross_tenant_idor_and_actor_matrix` |
| Export endpoints | Conversation/summary/extraction exports resolve ownership from the row (404 foreign); stateless export routes read no tenant data (M5) | M5 matrix |
| Download/file/pages/preview/slides | `get_visible_document` on every route; demo readable, private foreign 404 (M5) | M5 matrix |
| API key vs JWT parity | `X-API-Key` and `Bearer dm_…` produce identical tenant decisions; expired guest API keys 401 | M5 matrix + M8 guest test |
| Deleted account | Access token and API key stop working immediately (user existence check) | M5 matrix |
| Demo documents | Read-only for every actor, including reprocess/delete 403 | M5 matrix |
| Metrics endpoint | Counters/gauges only; no document text, tenant ids or emails; optional token gate; `404` when disabled | `test_metrics_reports_requests_latency_and_bounded_labels`, `test_metrics_token_gate` |

## 3. Rate limiting identity (M8-02)

- Trusted-proxy CIDR parsing with `ipaddress`: `X-Forwarded-For` is only read from a trusted peer, and the chain is walked right-to-left so a client-supplied leading entry cannot mint a fresh bucket.
- Compose sets `TRUSTED_PROXY_CIDRS` to loopback plus the Docker private ranges.
- Tests: untrusted peer ignored, trusted peer unwrapped, spoofed leading entry ignored, chained proxies skipped. Without this, the per-IP limit was one global bucket keyed by the nginx container address.

## 4. Secret and log hygiene

- `/metrics` labels are route templates and status classes — no raw paths, query strings, tenant ids or emails.
- Progress-publish failures log `doc=<id>` and the exception type only; no document text.
- Worker job failures log the document id and exception type; the stored `documents.error` is the same text already shown to the owner.
- Provider errors still pass through `format_llm_error`; no upstream URL or key fragment is returned.
- No secrets were added to the repository; new settings are documented in `.env.example` with empty values.

## 5. Authorization coverage that was not added

- **Signed URLs:** none exist — files are streamed through authenticated routes, so there is no URL signature scope/lifetime to test. If a signed-URL feature is added, it needs its own expiry and tenant test.
- **Chunk/message ID endpoints:** none exist today; chunks and messages are only reachable through a conversation or document the caller already owns, which the M5 matrix covers by document/conversation id.
- **Foreign-origin mutation rejection:** CSRF is mitigated by `SameSite=Lax`, the CORS allow-list and JSON-only bodies; there is no CSRF token, and no test asserts a foreign `Origin` is rejected on state-changing routes. This remains a documented gap (M9), not a new finding.

## 6. Verdict

No new Critical or High security finding remains open after M8. The only new issue found (expired guest access tokens) is fixed and tested. Caches and background jobs are tenant-scoped by construction and by test. The remaining items — CSRF token on refresh, key-prefix migration, API-key metadata write throttling — stay in M9 as previously recorded.
