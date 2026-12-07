# M10 — TLS and reverse proxy verification

Local TLS termination in front of the real containers. This proves the
browser-to-application path and the proxy security properties; it is **not**
public certificate validation (a local CA was used).

## 1. Setup

* A local CA and leaf certificate for `localhost` were generated under
  `$HOME/.recto-m10-tls` (never committed; keys are outside the repository).
* nginx serves HTTPS on 443 with HTTP→HTTPS redirect on 80
  (`$HOME/.recto-m10-tls/nginx-tls.conf`, mounted by
  `/tmp/m10-tls.override.yml`).
* The override runs the stack with `ENVIRONMENT=production`,
  `COOKIE_SECURE=true`,
  `CORS_ORIGINS=https://localhost:58443,https://127.0.0.1:58443`,
  `APP_BASE_URL=https://localhost:58443`, all published ports bound to
  127.0.0.1, and the same application images as production.
* Verification client trusts the CA explicitly:

```bash
curl -s --cacert "$HOME/.recto-m10-tls/ca.crt" \
     --resolve localhost:58443:127.0.0.1 https://localhost:58443/readyz
```

## 2. Transport results

| Check | Result |
| --- | --- |
| `https://localhost:58443/healthz` with CA verification | 200 `{"status":"ok","app":"Recto"}` |
| `https://localhost:58443/readyz` | 200 `ready`, worker heartbeat fresh |
| `http://…:58080/` | 301 → `https://…:58443/` |
| `http://…:58080/healthz` | 200 (probe exception, no redirect) |
| Public `/metrics` over TLS | **404** (nginx blocks it; scrape the API directly) |
| TLS version/ciphers | TLS 1.2/1.3 only (`ssl_protocols`) |
| HSTS | `Strict-Transport-Security: max-age=300` (local value) |
| Internal services | postgres/redis reachable only on the compose network / loopback |

## 3. Cookie and session behaviour over HTTPS

Login response over TLS:

```
set-cookie: refresh_token=…; HttpOnly; Path=/; SameSite=lax; Secure
set-cookie: csrf_token=…;    Path=/; SameSite=lax; Secure
```

* `refresh_token` is `HttpOnly` (not readable by JavaScript) and `Secure`.
* `csrf_token` is intentionally readable (double-submit pattern) and `Secure`.
* `SameSite=Lax` on both, matching the documented CSRF model: the token, not
  SameSite, is the control.

## 4. CSRF through the proxy

| Request | Result |
| --- | --- |
| `POST /auth/refresh` without `X-CSRF-Token` | **403** |
| `POST /auth/refresh` with wrong token | **403** |
| `POST /auth/refresh` with matching token + allowed `Origin` | **200**, new `csrf_token` issued (rotation) |
| Replay of the previous token after rotation | **403** |
| Matching token + `Origin: https://evil.example` | **403** |
| Matching token + `Origin: http://localhost:58443` (wrong scheme) | **403** |
| `POST /auth/logout` without CSRF | **403** (logout is a cookie-authenticated mutation) |

Bearer-authenticated API calls are not CSRF-protected by design: a bearer token
cannot be attached by a cross-site form and `Authorization` is not sent
automatically by browsers. Cookie-authenticated mutations require both the
origin allow-list and the double-submit token.

## 5. Origin, proxy identity, rate limiting

* `CORS_ORIGINS` is an explicit allow-list in production; `*` is rejected at
  startup (`_check_production_safety`).
* `TRUSTED_PROXY_CIDRS` defaults to loopback. Forwarded headers are only
  honoured from those peers, so a client that sends `X-Forwarded-For` through
  nginx cannot choose its own rate-limit identity; nginx sets
  `X-Real-IP`/`X-Forwarded-For` from the socket address.
* `TRUSTED_HOSTS` validation rejects an unexpected `Host`.
* Requests with a forged `X-Forwarded-For` still return the normal response
  (200 on `/healthz`) — the header is ignored, not trusted.

## 6. Uploads and streaming through the proxy

* All workflow uploads (PDF 8.9 KB, DOCX, XLSX) went through nginx over HTTPS
  with `proxy_buffering off` and `client_max_body_size 250m`.
* Chat SSE streams through nginx over HTTPS with events arriving incrementally
  (`conversation`, `status`, `heat`, `sources`, `token`, `citations`, `usage`,
  `done`); `proxy_read_timeout 3600s` covers long generations.
* Larger upload path: the API enforces `MAX_UPLOAD_MB`; nginx's 250 MB ceiling
  is above every configured limit, so the API decides, not the proxy.

## 7. Authentication flow over TLS

1. Register → 200.
2. Login → 200, cookies as above, access token in the response body.
3. Protected API (`GET /documents`, upload) with bearer token → 200.
4. Refresh with CSRF token → 200, rotated Csrf cookie.
5. Logout with CSRF token → 200, cookies cleared.
6. Refresh after logout → 401.
7. API-key authentication (`X-API-Key`) and revocation are covered by the M9
   suite plus the R-09 activity tests; the TLS path does not change key
   handling.

## 8. Limits of this verification

* Certificates are self-signed; browser trust and public CA chains were not
  validated. Browser testing used a plain-HTTP instance of the same images
  (see `m10-browser-verification.md`) because Chromium in the preview panel
  cannot be given the local CA.
* HTTP/3 and external load balancers are out of scope.
