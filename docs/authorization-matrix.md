# Recto — M5 Authorization Matrix & Tenancy Audit

**Scope:** All 56 route handlers across the 13 FastAPI `/api/v1` routers plus 2 root health probes and the `/metrics` scrape endpoint (`59` HTTP routes total), `deps.get_current_user`, raw retrieval SQL, multi-document endpoints, guest claiming, and demo-document isolation.

**Enforcement in CI:** [test_authorization_matrix.py](file:///Users/shin0bix/Documents/faltu/DocMind/backend/tests/test_authorization_matrix.py) introspects `app.routes` against `ROUTE_AUTH_MATRIX` and `docs/authorization-matrix.md` — adding any new route without classifying and testing it fails CI immediately.

---

## 1. Security Invariants

1. **Zero trust in client-supplied identity:** Protected routes derive `user_id` exclusively from `deps.get_current_user` (Bearer JWT, `X-API-Key`, or `dm_`-prefixed Bearer API key).
2. **Active session check:** Both JWT bearer tokens and API keys verify the underlying `User` exists in Postgres (`401` immediately if deleted), and expired guest sessions (`user.is_guest and expires_at < now`) fail with `401` for JWT refreshes, access checks via API keys, and expired cookies. A queued background job also refuses to call a provider once the guest has expired (M9).
2b. **CSRF (M9):** `POST /api/v1/auth/refresh` and `POST /api/v1/auth/logout` are cookie-authenticated, so they additionally require `X-CSRF-Token` to match the rotated `csrf_token` cookie and an `Origin` in `CORS_ORIGINS` when one is sent. Header-authenticated routes need no token.
3. **404 on foreign resources (never 403):** Cross-tenant reads, mutations, exports, and mixed-ownership multi-document requests return `404` so resource existence cannot be probed across tenants.
4. **Demo boundary (`is_demo=True`) is read-only & centralized:**
   - All document lookups and 9 retrieval SQL queries import `(owner OR is_demo)` from [visibility.py](file:///Users/shin0bix/Documents/faltu/DocMind/backend/app/services/visibility.py) (`document_visibility_filter`, `get_visible_document`, `get_visible_documents`, `CHUNK_VISIBILITY_SQL`).
   - No HTTP request schema exposes or sets `is_demo`.
   - Demo documents are readable across authenticated sessions (`200`) and usable as source inputs for private user-owned conversations, summaries, extractions, collections, and question banks; destructive/mutating operations on demo documents (`DELETE`, `reprocess`) return `403` for all callers.

---

## 2. Actors Verified in the Matrix

| Actor | Auth Mechanism | Privilege Scope |
|---|---|---|
| `anon` | None | Public auth flows + `/healthz` + `/readyz` only; `401` on all protected routes |
| `owner` (`User A`) | JWT Bearer | Full CRUD on own resources; read-only on `is_demo` docs (`403` on demo delete/reprocess) |
| `other_user` (`User B`) | JWT Bearer | `404` on any resource owned by `User A`, including mixed `[User B, User A]` multi-doc calls |
| `api_key_user` (`User B`) | `X-API-Key` & `Bearer dm_...` | Identical tenant isolation as `User B` JWT; `404` on `User A` resources |
| `guest` | Guest JWT (`/auth/guest`) | Same tenant boundary; tighter upload limits; resources claimed cleanly on `/auth/register` |
| `expired_guest_api_key` | Expired guest API key | `401 Guest session expired` on every authenticated endpoint |
| `deleted_user` | Valid JWT / API key after `DELETE /auth/me` | `401 Session no longer valid` immediately |

---

## 3. Complete Endpoint Authorization Matrix (58 Routes)

### System (`main.py` — 2 routes)
| Method | Path | Auth | Rule & Cross-Tenant Expectation |
|---|---|---|---|
| `GET` | `/healthz` | Public | Liveness check (`200`), zero tenant data |
| `GET` | `/readyz` | Public | Dependency probe (`200` ready/degraded, `503` only when Postgres or storage fail), zero tenant data |
| `GET` | `/metrics` | Public, token-gated | Prometheus counters/gauges only; requires `METRICS_TOKEN` when set, `404` when disabled; never returns document text or tenant identifiers |

### Authentication (`/api/v1/auth` — `auth.py` — 9 routes)
| Method | Path | Auth | Rule & Cross-Tenant Expectation |
|---|---|---|---|
| `POST` | `/api/v1/auth/register` | Public (+ optional guest Bearer) | Creates account (`409` duplicate email); if guest Bearer present, transfers guest's docs, chunks, conversations, extractions, question banks, collections, API keys, and model settings |
| `POST` | `/api/v1/auth/login` | Public | Verifies argon2 hash (`401` invalid), sets `httpOnly` refresh cookie + returns JWT |
| `POST` | `/api/v1/auth/password/forgot` | Public | Constant `200` response shape (`ok: true`) preventing email enumeration |
| `POST` | `/api/v1/auth/verify/request` | `get_current_user` | Sends verification link only for `user_id`'s own email (`401` anon) |
| `POST` | `/api/v1/auth/verify` | Single-use hashed token | Confirms email for token holder only (`400` invalid/expired) |
| `POST` | `/api/v1/auth/password/reset` | Single-use hashed token | Updates password & bumps `session_version`, revoking prior refresh tokens |
| `POST` | `/api/v1/auth/guest` | Public | Creates 24h guest `User` + cookie + JWT |
| `POST` | `/api/v1/auth/refresh` | `refresh_token` cookie | Checks user exists, `session_version`, and guest expiry (`401` otherwise) |
| `POST` | `/api/v1/auth/logout` | Public | Clears caller's `refresh_token` cookie |

### Account Lifecycle (`/api/v1/auth` — `account.py` — 2 routes)
| Method | Path | Auth | Rule & Cross-Tenant Expectation |
|---|---|---|---|
| `GET` | `/api/v1/auth/me/export` | `get_current_user` | Exports only rows where `user_id == caller` (`Document`, `Conversation`, `Extraction`, `Summary`, `Collection`, `UsageLedger`) |
| `DELETE` | `/api/v1/auth/me` | `get_current_user` | Deletes only caller's rows + queues/drains caller's storage keys; prior JWTs/API keys return `401` immediately |

### API Keys (`/api/v1/api-keys` — `api_keys.py` — 3 routes)
| Method | Path | Auth | Rule & Cross-Tenant Expectation |
|---|---|---|---|
| `POST` | `/api/v1/api-keys` | `get_current_user` | Creates hashed key scoped to `user_id` |
| `GET` | `/api/v1/api-keys` | `get_current_user` | Lists only caller's key metadata (never `key_hash`) |
| `DELETE` | `/api/v1/api-keys/{key_id}` | `get_current_user` | `key.user_id == user_id`, else `404` |

### Usage & Models (`/api/v1/usage`, `/api/v1/models` — 5 routes)
| Method | Path | Auth | Rule & Cross-Tenant Expectation |
|---|---|---|---|
| `GET` | `/api/v1/usage` | `get_current_user` | Reads only caller's `UsageLedger` and `User` profile |
| `GET` | `/api/v1/models/settings` | `get_current_user` | Reads only caller's `UserModelSettings` (no secret returned) |
| `POST` | `/api/v1/models/discover` | `get_current_user` | Strict allowlisted provider URLs only (zero SSRF); uses caller's decrypted key or env default |
| `PUT` | `/api/v1/models/settings` | `get_current_user` | Upserts encrypted config scoped strictly to `user_id` |
| `DELETE` | `/api/v1/models/settings` | `get_current_user` | Deletes only caller's `UserModelSettings` |

### Documents (`/api/v1/documents` — `documents.py` — 10 routes)
| Method | Path | Auth | Rule & Cross-Tenant Expectation |
|---|---|---|---|
| `POST` | `/api/v1/documents` | `get_current_user` | Bounded upload; sets `user_id = caller`, never accepts `is_demo`; guest quota serialized via advisory lock |
| `GET` | `/api/v1/documents` | `get_current_user` | Filtered by `document_visibility_filter(user_id, allow_demo=True)` |
| `GET` | `/api/v1/documents/{document_id}` | `get_current_user` | `get_visible_document(..., allow_demo=True)` — `404` on foreign doc |
| `GET` | `/api/v1/documents/{document_id}/file` | `get_current_user` | `get_visible_document(..., allow_demo=True)` + sandbox CSP/`nosniff` — `404` on foreign doc |
| `GET` | `/api/v1/documents/{document_id}/pages` | `get_current_user` | `get_visible_document(..., allow_demo=True)` — `404` on foreign doc |
| `GET` | `/api/v1/documents/{document_id}/preview` | `get_current_user` | `get_visible_document(..., allow_demo=True)` — `404` on foreign doc |
| `GET` | `/api/v1/documents/{document_id}/slides` | `get_current_user` | `get_visible_document(..., allow_demo=True)` — `404` on foreign doc |
| `GET` | `/api/v1/documents/{document_id}/events` | `get_current_user` | `get_visible_document(..., allow_demo=True)` — `404` on foreign doc |
| `POST` | `/api/v1/documents/{document_id}/reprocess` | `get_current_user` | Visible doc required (`404` foreign); **`403` on demo doc**; owner-only (`doc.user_id == user_id`) |
| `DELETE` | `/api/v1/documents/{document_id}` | `get_current_user` | Row lock + visible check (`404` foreign); **`403` on demo doc**; deletes owner row + queues GC |

### Collections / Projects (`/api/v1/collections` — `collections.py` — 6 routes)
| Method | Path | Auth | Rule & Cross-Tenant Expectation |
|---|---|---|---|
| `GET` | `/api/v1/collections` | `get_current_user` | Filtered by `Collection.user_id == user_id` |
| `POST` | `/api/v1/collections` | `get_current_user` | Validates `document_ids` via `get_visible_documents` wholesale (`404` if any foreign ID); allows visible demo docs cleanly inside user's own project |
| `PATCH` | `/api/v1/collections/{collection_id}` | `get_current_user` | Owner check (`404` foreign) + `get_visible_documents` on `document_ids` (`404` if any foreign doc) |
| `POST` | `/api/v1/collections/{collection_id}/documents` | `get_current_user` | Owner check (`404` foreign) + `get_visible_documents([doc_id])` (`404` foreign doc) |
| `DELETE` | `/api/v1/collections/{collection_id}/documents/{document_id}` | `get_current_user` | Owner check on collection (`404` foreign); only deletes membership link for caller's collection |
| `DELETE` | `/api/v1/collections/{collection_id}` | `get_current_user` | Owner check (`404` foreign); deletes collection row only |

### Chat & Conversations (`/api/v1/chat`, `/api/v1/conversations` — 6 routes)
| Method | Path | Auth | Rule & Cross-Tenant Expectation |
|---|---|---|---|
| `POST` | `/api/v1/chat` | `get_current_user` | `get_visible_documents` rejects mixed/foreign IDs (`404` before creating conversation); `conversation_id` owner check (`404` foreign); retrieval SQL enforces `CHUNK_VISIBILITY_SQL` |
| `GET` | `/api/v1/conversations` | `get_current_user` | Filtered by `Conversation.user_id == user_id` |
| `POST` | `/api/v1/conversations` | `get_current_user` | `get_visible_documents` (`404` on any foreign `document_ids`) |
| `GET` | `/api/v1/conversations/{conversation_id}/messages` | `get_current_user` | `conv.user_id == user_id`, else `404` |
| `GET` | `/api/v1/conversations/{conversation_id}/export` | `get_current_user` | `conv.user_id == user_id`, else `404` |
| `DELETE` | `/api/v1/conversations/{conversation_id}` | `get_current_user` | `conv.user_id == user_id`, else `404` |

### Summaries & Comparison (`/api/v1/documents/{id}/summarize`, `/summaries/multi`, `/compare` — 6 routes)
| Method | Path | Auth | Rule & Cross-Tenant Expectation |
|---|---|---|---|
| `POST` | `/api/v1/documents/{document_id}/summarize` | `get_current_user` | `get_visible_document(..., allow_demo=True)` — `404` foreign |
| `GET` | `/api/v1/documents/{document_id}/summarize/export` | `get_current_user` | `get_visible_document(..., allow_demo=True)` — `404` foreign |
| `POST` | `/api/v1/summaries/multi` | `get_current_user` | `get_visible_documents` (`404` wholesale on mixed IDs); Redis cache scoped by `user_id` (`msum:{user_id}:...`) |
| `POST` | `/api/v1/summaries/multi/export` | `get_current_user` | Authenticated stateless formatter over validated caller JSON (`401` anon; no DB tenant read) |
| `POST` | `/api/v1/compare` | `get_current_user` | `get_visible_documents(db, unique_ids, user_id)` validates **all** submitted IDs (`404` on mixed `[owned_a, owned_b, foreign_c]`) |
| `POST` | `/api/v1/compare/export` | `get_current_user` | Authenticated stateless formatter over validated caller JSON (`401` anon; no DB tenant read) |

### Extractions (`/api/v1/documents/{id}/extract*`, `/extractions` — `extractions.py` — 3 routes)
| Method | Path | Auth | Rule & Cross-Tenant Expectation |
|---|---|---|---|
| `POST` | `/api/v1/documents/{document_id}/extract` | `get_current_user` | `get_visible_document(..., allow_demo=True)` — `404` foreign; creates `Extraction` owned by `user_id` |
| `GET` | `/api/v1/documents/{document_id}/extractions` | `get_current_user` | `get_visible_document` + `Extraction.user_id == user_id` (own extractions even on shared demo docs) |
| `GET` | `/api/v1/extractions/{extraction_id}/export` | `get_current_user` | `extraction.user_id == user_id`, else `404` |

### Question Banks (`/api/v1/documents/{id}/question-bank*`, `/question-banks` — `question_bank.py` — 6 routes)
| Method | Path | Auth | Rule & Cross-Tenant Expectation |
|---|---|---|---|
| `POST` | `/api/v1/documents/{document_id}/question-bank/upload` | `get_current_user` | `get_visible_document` + bounded read (`read_upload_bounded`, `413` over limit); creates `QuestionBank` owned by `user_id` |
| `POST` | `/api/v1/documents/{document_id}/question-bank/generate` | `get_current_user` | `get_visible_document` — `404` foreign; bank owned by `user_id` |
| `POST` | `/api/v1/documents/{document_id}/question-bank/extract` | `get_current_user` | `get_visible_document` — `404` foreign; bank owned by `user_id` |
| `GET` | `/api/v1/documents/{document_id}/question-bank` | `get_current_user` | `get_visible_document` + `QuestionBank.user_id == user_id` |
| `GET` | `/api/v1/question-banks/{bank_id}/export` | `get_current_user` | `bank.user_id == user_id`, else `404` |
| `GET` | `/api/v1/question-banks/{bank_id}/events` | `get_current_user` | `bank.user_id == user_id`, else `404` |

---

## 4. Audit Findings & Resolution Summary

| Finding / Candidate Gap | Verification Result | Disposition |
|---|---|---|
| Duplicated `(user_id == :me OR is_demo)` across 8+ SQL & Python helpers (`R-15`) | Confirmed across `retrieval.py` & 7 routers | Consolidated into [visibility.py](file:///Users/shin0bix/Documents/faltu/DocMind/backend/app/services/visibility.py) (`CHUNK_VISIBILITY_SQL`, `document_visibility_filter`, `get_visible_document`, `get_visible_documents`) |
| `get_current_user` via API key skips deleted-user & expired-guest checks | **Confirmed vulnerability** in `deps._user_from_api_key` | Fixed: loads `User`, rejects missing user & expired guest (`401 Guest session expired`) before recording `last_used_at` |
| `upload_questions` in `question_bank.py` uses unbounded `upload.read()` | **Confirmed OOM risk** | Fixed: uses `read_upload_bounded(..., min(settings.max_upload_mb, 5))` returning HTTP `413` on oversize upload |
| `POST /compare` only checked `unique_ids[:2]` instead of all `document_ids` | **Confirmed validation gap** for >2-element payloads | Fixed: `get_visible_documents(db, unique_ids, user_id)` validates every submitted ID wholesale (`404` on mixed payloads) |
| `DELETE` / `reprocess` on `is_demo` doc owned by seed user returned `404` instead of `403` | Confirmed in `documents.py` | Fixed: checks visible doc first (`404` foreign private), then blocks `doc.is_demo` with `403` (demo read-only) |
| Guest→account claim omitted guest API keys & model settings | Confirmed in `auth._claim_guest_content` | Fixed: transfers `ApiKey`, `UserModelSettings` (and clears `msum:{guest_id}:` cache) alongside documents, chunks, conversations, extractions, question banks & collections (`Summary` & `CollectionDocument` follow via parent FK) |
| Demo docs addable to user collections / question banks | Intentional read-only demo design | Verified: demo rows remain immutable; resulting `Collection` / `QuestionBank` rows are strictly `user_id`-scoped (`404` to User B) |
| `/compare/export` & `/summaries/multi/export` accept client JSON payloads | Confirmed non-issue (no tenant DB read) | Require `get_current_user` (`401` anon); sanitized via Pydantic & `html.escape` |
| Any user-reachable route setting `is_demo` (`R-15`) | Checked all schemas & handlers; none accept `is_demo` | Pinned in [test_authorization_matrix.py](file:///Users/shin0bix/Documents/faltu/DocMind/backend/tests/test_authorization_matrix.py) |
