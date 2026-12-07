# M9 — CSRF Protection for Refresh and Logout

## What relied on an automatically attached cookie

`POST /api/v1/auth/refresh` and `POST /api/v1/auth/logout` were authenticated by the `refresh_token` cookie alone. With `SameSite=Lax`, a cross-site `POST` should not carry the cookie, but the protection was implicit: it depends on the browser honouring `SameSite`, and it does not help against a same-site attacker (a subdomain, or another app on the same registrable domain). M8's security review listed a CSRF token as an M9 item; this is it.

Everything else authenticates with an `Authorization` header or `X-API-Key`, which a cross-origin page cannot set on a victim's browser without a CORS preflight that the allow-list rejects. Those paths are unchanged.

## Mechanism: double-submit token plus Origin check

1. Session issuance (`login`, `guest`, `password reset`, `refresh`) now sets a second cookie, `csrf_token`: 32 random bytes, **not** httpOnly (JavaScript must read it), `SameSite=Lax`, `Secure` when the deployment requires it, `Path=/`. It is rotated on every issuance, so a token captured from an earlier response is useless after the next refresh.
2. Both state-changing cookie endpoints require `X-CSRF-Token` to equal the cookie, compared with `hmac.compare_digest`. Missing, empty, mismatched or absent-cookie requests are `403 csrf_failed`.
3. `Origin`, when present, must match `CORS_ORIGINS` (`403 forbidden_origin`). A browser always sends `Origin` on a cross-site POST and cannot be made to omit it, so this is the primary check; the token is what protects requests that arrive without an `Origin` header (non-browser clients and some older browsers).
4. `logout` only enforces this when a refresh cookie exists, so an idempotent "sign out on a device that is already signed out" still returns `200`.
5. Rotation is per-issuance and there is no grace window: the previous token is invalid immediately. If a refresh response is lost in transit, the client retries with the new page state (the frontend re-reads the cookie on every call).

## Frontend

`frontend/src/lib/api.ts` reads the cookie and sends the header:

- `refreshGuestToken()` adds `X-CSRF-Token` to the refresh call before falling back to creating a new guest;
- `api()` adds it to every same-origin call, so `api('/auth/logout')` works unchanged.

Because both cookies are same-origin and the Vite dev server proxies `/api`, no CORS changes were needed, and `CORS_ORIGINS` was not widened.

## Deliberate limits

- **No synchronizer token stored server-side.** That would require per-session server state (Redis or a column) for a benefit over a 256-bit random double-submit value bound to the same `SameSite` cookie.
- **No double-submit "signed" token.** The cookie is httpOnly-adjacent only in the sense that it is not a credential on its own: an attacker who can set cookies on the domain can already set the refresh cookie and forge a session, so signing adds no protection at this threat level.
- **`SameSite=Lax` is kept.** CSRF is enforced independently, so a browser that ignores `SameSite` is still covered.
- **`Referer` is not used.** It is stripped by privacy settings often enough that accepting it as an alternative would weaken the check; `Origin` plus the token covers the same ground.

## Tests

`backend/tests/test_m9_csrf.py` — 14 tests:

| Case | Result |
|---|---|
| Valid same-origin refresh | `200`, token returned |
| Missing header | `403 csrf_failed`, session retained |
| Invalid / empty / whitespace / long header | `403 csrf_failed` |
| Foreign `Origin` with a valid token | `403 forbidden_origin` |
| No `Origin` header, no token | `403`; with token `200` |
| Token rotation | new value differs; old value rejected |
| Guest refresh | `403` without token, `200` with |
| Expired guest | `401` even with a valid token |
| Logout with a live session | `403` without token, `200` with, cookies cleared |
| Logout with no session | `200` (idempotent) |
| API-key request | unaffected |
| CORS preflight from a foreign origin | origin not echoed |

```
PYTHONPATH=backend uv run pytest -q backend/tests/test_m9_csrf.py   → 14 passed
```

## Remaining risk

- A page on the **same origin** can read the CSRF cookie (it is not httpOnly) and refresh; that is not CSRF — same-origin script execution is XSS, which is addressed by the CSP and the "model output is text only" rule.
- The token is not bound to the refresh token value. An attacker who can set a `csrf_token` cookie on the victim's browser (cookie tossing from a subdomain) could pair it with their own header, but they would still need the victim's refresh cookie, which a subdomain attacker can also overwrite — this is the general subdomain-trust limitation of cookie-based sessions and is documented rather than solved here.
- Deployment behind an additional proxy that rewrites or strips `Origin` would fall back to the token-only check; the token is still required.
