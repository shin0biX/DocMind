# M9 — Additional Security Review

Scope: the M9-adjacent concerns listed in the brief, reviewed against the code. Only demonstrable issues were changed.

## Reviewed, changed

| Area | Finding | Change |
|---|---|---|
| CSRF | `/auth/refresh` and `/auth/logout` trusted an automatically attached cookie | double-submit token + Origin allow-list (`docs/m9-csrf-security.md`) |
| Metrics exposure | token compared with `!=`; whitespace-only token accepted; no proxy block | constant-time compare, boot-time token rules, nginx `404` (`docs/m9-metrics-hardening.md`) |
| API keys | no `rc_` prefix; key creation/revocation unthrottled | `rc_` for new keys, legacy `dm_` accepted, per-account limiter (`docs/m9-api-keys.md` section in `m9-test-report.md`) |
| Guest lifecycle | a queued question bank could call a provider after the guest expired | expiry checked before enqueue work starts and again before each item |
| Configuration | empty/whitespace models, bad URLs and non-positive timeouts reached runtime | boot-time validation (`docs/m9-provider-configuration.md`) |
| Cookie scope | refresh cookie had no explicit `path`, relying on the framework default | explicit `path="/"` on set and delete, so logout actually clears it |

## Reviewed, unchanged (with reasons)

| Area | Assessment |
|---|---|
| Secret exposure in logs | Access tokens, keys, cookies and document text are never logged; unhandled errors log method/path/exception *type* only. `_failure_message` produces user-facing text from exception type, not content. Metrics never carry secrets. No change needed. |
| Debug exception responses | `DEBUG` is validated false in production; the unhandled handler always returns `{"error":{"code":"internal_error"}}` plus a request id, never a traceback or exception string. |
| Password reset / account recovery | Single-use hashed tokens with TTL, constant response shape (no account probing), no token returned in production, session version bumped on reset (invalidates old refreshes), and the reset endpoint itself is not cookie-authenticated. Sound. |
| CORS and trusted hosts | Allow-list from `CORS_ORIGINS`, `*` rejected in production, credentials allowed only for listed origins. No `TrustedHostMiddleware`; the deployment terminates at a known hostname, and a Host-header attack would need to also defeat the Origin check on cookie endpoints. Documented as a deployment concern, not changed. |
| Authentication timing | Login uses argon2 verification only when a user exists; the "user missing" path returns early (`Invalid credentials`) without a hash comparison. This is a theoretical user-enumeration timing signal, but the response bodies are identical and the rate limiter caps attempts per IP and per credential. Fixing it properly means a dummy hash verification; judged out of scope for M9 and recorded here rather than silently ignored. |
| Rate-limit bypass | Identity walks the forwarded chain right-to-left from trusted proxies only; spoofed leading addresses are discarded (M8 tests). Key management uses the authenticated user id, so a forged `X-Forwarded-For` cannot reset the bucket (tested). |
| Unbounded request bodies | Uploads are bounded by `MAX_UPLOAD_MB`, page/archive/XLSX limits and content sniffing; nginx caps at 250 MB. JSON bodies are small and Pydantic-bounded; `KeyIn.name` is now capped at 64 characters. |
| API-key revocation consistency | Deletion cascades with the user, key lookup is by hash per request (no cache), so revocation is immediate. `last_used_at` is written on use. Unchanged. |
| Environment precedence | `.env` < process environment (pydantic-settings default). Compose passes `env_file: .env` plus explicit overrides for `DATABASE_URL`/`REDIS_URL`/storage, so container values win as intended. Not changed. |
| Startup configuration errors | Pydantic raises with the field name; the process exits non-zero before serving. Secrets are not included in the message (tested). |

## Residual risks accepted

1. **`last_used_at` write per API request** — one extra `UPDATE`+commit per authenticated call. It is correct but adds write load; not changed in M9.
2. **Timing distinction on login** — see above; low severity, requires precise measurement against the rate limiter.
3. **No `TrustedHostMiddleware`** — deployment-level; a reverse proxy with a fixed `server_name` covers it.
4. **API-key hash is unsalted SHA-256** — acceptable because the secret is 256 bits of randomness (not guessable, no rainbow table), but a server-side pepper would add defence if the database leaked. Not added to avoid invalidating existing keys.

## Conclusion

No Critical or High security issue found in M9 remains unresolved. The three M8-era gaps that were real (metrics token handling, API-key hygiene/throttling, refresh CSRF) are closed with regression tests, and one new issue found during review (background provider calls for expired guests) is fixed and tested.
