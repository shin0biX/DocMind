# Recto — Security Audit

Companion to [engineering-audit.md](engineering-audit.md). Covers authorization, tenant isolation, ingestion security, authentication/session lifecycle, and the state of automated security testing.

**Evidence base:** static inspection of all 13 routers and their dependencies, the retrieval SQL, the auth implementation, the ingest pipeline, plus the existing suite (`backend/tests/test_api_security.py`, 103 passing tests at audit time).

## 1. Authorization model as implemented

Every request resolves a `user_id` in `deps.get_current_user` (JWT bearer, `X-API-Key`, or `dm_`-prefixed bearer), then each handler re-derives ownership from the database:

- `documents._get_doc(document_id, user_id)` and all router document lookups delegate to `app/services/visibility.py` (`get_visible_document`, `get_visible_documents`, `document_visibility_filter`) — 404 unless `doc.user_id == user_id` or (`allow_demo` and `doc.is_demo`).
- `reprocess` and `delete` block `doc.is_demo` with 403 for all callers and otherwise enforce `doc.user_id == user_id` (404 for foreign private documents).
- Retrieval scopes every raw SQL chunk query through `visibility.CHUNK_VISIBILITY_SQL` (`(c.user_id = :uid OR d.is_demo)`) paired with document ID filtering (`c.document_id = ANY(:doc_ids)` / `c.document_id = :doc_id`).

**Verdict:** the pattern is correct (404 rather than 403, ownership re-read per request, no trust in client-supplied `user_id`). The weakness is coverage and duplication, not the model — see §5.

## 2. Demo/private boundary

- Demo rows are readable by every authenticated user by design; retrieval, document detail, pages, file, preview and slides all admit them.
- No route can create or update `is_demo`; seeding happens only through `scripts/seed_demo.py` with direct database access.
- Writes are blocked: `DELETE` and `reprocess` return 403 for demo documents.
- Chat citations resolve to retrieved chunks, which obey the same predicate.

**Verdict:** boundary holds and is centralized in `backend/app/services/visibility.py` (M5), enforced by `test_visibility_centralized_and_no_input_exposes_is_demo`.

## 3. Ingestion security

| Control | State |
|---|---|
| Streaming upload cap (`MAX_UPLOAD_MB`, guest variant) | present |
| Extension **and** content sniffing (magic bytes, ZIP, OLE2) | present |
| Encrypted PDF rejection, `MAX_PAGES` | present |
| Random storage keys, sanitised display names | present |
| Inline unsafe types forced to attachment + `nosniff` + sandbox CSP | present |
| No URL fetching (SSRF) | present |
| Decompressed size / entry-count cap for OOXML | done (`M3`: `services/sandbox.py`, see `docs/m3-ingestion-security.md`) |
| Parser wall-clock timeout | done (`M3`: `services/parse_runner.py` child-process kill + `DocumentRejected`) |
| Bounded conversion concurrency (PPTX preview) | done (`M3`/`M4`: ingest preview + 2-way semaphore + process-group `soffice` kill) |
| Malware scanning | not implemented (documented, not required for v1) |

## 4. Authentication and session lifecycle

| Property | State | Evidence |
|---|---|---|
| Argon2 password hashes | yes | `security.hash_password` |
| Access token 15 min, in memory (client) | yes | `create_access_token` |
| Refresh token httpOnly cookie, 7 days | yes | `auth.py` `set_cookie` |
| `Secure` cookie in production | configurable (`COOKIE_SECURE`) | `_cookie_secure()` |
| `SameSite` | `Lax` | `set_cookie` / `delete_cookie` |
| Refresh rotation + reuse detection | `session_version` claim validated on refresh; incremented on logout/password change | `auth.py:274,307` |
| Password reset | single-use token, TTL `PASSWORD_RESET_TTL_MINUTES` | `auth.py` |
| Email verification | TTL `EMAIL_VERIFY_TTL_MINUTES` | `auth.py` |
| Deleted account token invalidation | explicit user existence check per request | `deps.py` |
| Guest access-token expiry | explicit `expires_at` check on the JWT path (M8) | `deps.py`, `test_expired_guest_access_token_is_rejected_everywhere` |
| Guest expiry before background provider calls | worker checks the session before a queued job spends money (M9) | `worker.py`, `test_m9_background.py` |
| CSRF on cookie-authenticated mutations | double-submit `csrf_token` + Origin allow-list on refresh/logout (M9) | `routers/auth.py`, `test_m9_csrf.py` |
| Metrics access control | constant-time token compare, boot-time token rules, proxy 404 (M9) | `main.py`, `config.py`, `test_m9_metrics.py` |
| API keys | `rc_` prefix (legacy `dm_` accepted), SHA-256 at rest, management-throttled (`M9`), 60 s monotonic `last_used_at` (`M10`), revocable | `api_keys.py`, `deps.py` |

**Findings:** M9 closed `POST /auth/refresh` & `/logout` CSRF (`csrf_token` + `Origin` allow-list), `R-13` (`rc_` key prefix + management throttle), and boot-time provider checks; M10 closed `R-09` (60 s interval monotonic `last_used_at` writes). Remaining timing note `T-1` (argon2 short-circuit on unknown login email) is documented/accepted in `docs/m9-security-review.md`.

## 5. Automated security testing — coverage matrix

| Resource | Cross-tenant test present |
|---|---|
| Documents (detail, file, pages, reprocess, delete) | yes |
| Chat / retrieval | yes |
| Conversations, messages | yes |
| Summaries (single, multi, export) | yes (`test_authorization_matrix.py`) |
| Extractions, exports | yes (`test_authorization_matrix.py`) |
| Question banks, items, events, export | yes (`test_authorization_matrix.py`) |
| Collections, membership, project chat | yes (`test_authorization_matrix.py`) |
| Comparison, export | yes (`test_authorization_matrix.py`) |
| Preview, slides | yes (`test_authorization_matrix.py`) |
| API keys, account, model settings, usage | yes (`test_authorization_matrix.py`) |

**Status (M5 + M8):** all 59 routes in `app.openapi()["paths"]` (including the M8 `/metrics` scrape endpoint) are classified in `docs/authorization-matrix.md` and enforced by `backend/tests/test_authorization_matrix.py`; adding an unclassified route fails CI. M8 added indirect-path coverage: tenant-scoped summary cache keys, background-job owner derivation, expired-guest access tokens, and rate-limit identity behind the proxy (`docs/m8-security-report.md`).

## 6. Secrets, logging, and error exposure

- Secrets come only from environment; startup fails on placeholder `JWT_SECRET` and wildcard CORS in production.
- API keys are never logged; document text is not logged; prompts are not logged.
- Provider errors are mapped through `format_llm_error` before reaching the client, so upstream messages (which can contain URLs or key fragments) are not passed through verbatim.
- Ingestion failures store a readable `error` on the document row; raw tracebacks stay in server logs.

## 7. Prioritised security actions

1. **M3** — decompression and parser timeouts (**done**, see [docs/m3-ingestion-security.md](m3-ingestion-security.md)).
2. **M5** — authorization matrix + single visibility predicate (**done**, see [docs/authorization-matrix.md](authorization-matrix.md)); M8 extended it to caches, background jobs, guest expiry and proxy identity (**done**, see [docs/m8-security-report.md](m8-security-report.md)).
3. **M2 / M6** — hybrid claim verification & component-level coverage (`verify.py`, `entailment.py`, `coverage.py`) (**done**).
4. **M9** — CSRF token for refresh, `rc_` key prefix, API-key management throttling and provider-configuration validation (**done**, see `docs/m9-csrf-security.md`, `docs/m9-provider-configuration.md`, `docs/m9-security-review.md`).
