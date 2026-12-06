# Recto — Security Audit

Companion to [engineering-audit.md](engineering-audit.md). Covers authorization, tenant isolation, ingestion security, authentication/session lifecycle, and the state of automated security testing.

**Evidence base:** static inspection of all 13 routers and their dependencies, the retrieval SQL, the auth implementation, the ingest pipeline, plus the existing suite (`backend/tests/test_api_security.py`, 103 passing tests at audit time).

## 1. Authorization model as implemented

Every request resolves a `user_id` in `deps.get_current_user` (JWT bearer, `X-API-Key`, or `dm_`-prefixed bearer), then each handler re-derives ownership from the database:

- `documents._get_doc(document_id, user_id)` — 404 unless `doc.user_id == user_id` or (`allow_demo` and `is_demo`).
- `reprocess` / `delete` use an implicit `WHERE id = :id AND user_id = :me` (a stronger form: ownership is part of the query).
- Retrieval scopes every query to `(chunks.user_id = :uid OR documents.is_demo) AND document_id IN :ids`.

**Verdict:** the pattern is correct (404 rather than 403, ownership re-read per request, no trust in client-supplied `user_id`). The weakness is coverage and duplication, not the model — see §5.

## 2. Demo/private boundary

- Demo rows are readable by every authenticated user by design; retrieval, document detail, pages, file, preview and slides all admit them.
- No route can create or update `is_demo`; seeding happens only through `scripts/seed_demo.py` with direct database access.
- Writes are blocked: `DELETE` returns 403 for demo documents.
- Chat citations resolve to retrieved chunks, which obey the same predicate.

**Verdict:** boundary holds. **Risk:** the predicate is hand-written in eight SQL statements and three helpers; a new query that forgets it fails open. Fix in M5 (single visibility fragment + test).

## 3. Ingestion security

| Control | State |
|---|---|
| Streaming upload cap (`MAX_UPLOAD_MB`, guest variant) | present |
| Extension **and** content sniffing (magic bytes, ZIP, OLE2) | present |
| Encrypted PDF rejection, `MAX_PAGES` | present |
| Random storage keys, sanitised display names | present |
| Inline unsafe types forced to attachment + `nosniff` + sandbox CSP | present |
| No URL fetching (SSRF) | present |
| Decompressed size / entry-count cap for OOXML | **missing** (R-06) |
| Parser wall-clock timeout | **missing** for in-process parsers (R-07) |
| Bounded conversion concurrency (PPTX preview) | **missing** (R-10) |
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
| CSRF | no token; `SameSite=Lax` + CORS allow-list + JSON-only bodies | mitigates, not eliminated |
| Password reset | single-use token, TTL `PASSWORD_RESET_TTL_MINUTES` | `auth.py` |
| Email verification | TTL `EMAIL_VERIFY_TTL_MINUTES` | `auth.py` |
| Deleted account token invalidation | explicit user existence check per request | `deps.py` |
| API keys | SHA-256 at rest, shown once, revocable | `api_keys.py` |

**Findings:** no CSRF token on `POST /auth/refresh` (low, mitigated by Lax + CORS); API keys still use the legacy `dm_` prefix (R-13); `last_used_at` write-per-request (R-09).

## 5. Automated security testing — coverage matrix

| Resource | Cross-tenant test present |
|---|---|
| Documents (detail, file, pages, delete) | yes |
| Chat / retrieval | yes |
| Conversations, messages | yes |
| Summaries | partial |
| Extractions, exports | partial |
| Question banks, items, events, export | **no** |
| Collections, membership, project chat | **no** |
| Comparison, export | **no** |
| Preview, slides | **no** |
| API keys | yes |

**Gap:** the routers added after the M2 security pass are the least covered. M5 replaces this with a table-driven matrix over all resource routes.

## 6. Secrets, logging, and error exposure

- Secrets come only from environment; startup fails on placeholder `JWT_SECRET` and wildcard CORS in production.
- API keys are never logged; document text is not logged; prompts are not logged.
- Provider errors are mapped through `format_llm_error` before reaching the client, so upstream messages (which can contain URLs or key fragments) are not passed through verbatim.
- Ingestion failures store a readable `error` on the document row; raw tracebacks stay in server logs.

## 7. Prioritised security actions

1. **M3** — decompression and parser timeouts (availability of the whole tenant pool).
2. **M5** — authorization matrix + single visibility predicate.
3. **M2** — never present unverified claims as grounded (integrity, not access).
4. **M9** — CSRF token for refresh, key prefix, metadata write throttling.
