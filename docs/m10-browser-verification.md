# M10 — Browser-level verification

Browser: the packaged Chromium in the Freebuff preview panel, driving the real
frontend build against the deployed API.

## 1. Why HTTP for this pass

The TLS deployment uses a local self-signed CA. Chromium in the preview panel
cannot be given that CA, and the HTTP listener redirects to HTTPS, so the
browser would stop at a certificate interstitial and nothing past it could be
tested.

To keep the browser test real, a second web container was started from the
same built image with
* the same `frontend/nginx.conf` (upstream host changed to a dedicated API
  container),
* an API container using `ENVIRONMENT=development`, `COOKIE_SECURE=false`,
  `CORS_ORIGINS=http://127.0.0.1:58081`, the same database, Redis db 1 and the
  same `docmind_appdata` volume.

The TLS path itself was verified with curl/httpx against the CA (see
`m10-tls-proxy-verification.md`). This document covers UI behaviour only.
Temporary containers were removed afterwards.

## 2. What was exercised

| Step | Result |
| --- | --- |
| Guest landing | guest session created (`POST /auth/guest` 200), empty library shown |
| Account modal | opens with EMAIL / PASSWORD, SIGN IN / REGISTER, guest notice |
| Sign in with an existing account | `POST /auth/login` 200; library reloads to **5 files**; header upload limit changes from `50 MB` to `100 MB` |
| Library rendering | each document shows status `READY`, page count and OPEN / DELETE |
| Open PDF | viewer with page map (10 tiles), canvas page 1/10, tabs ASK / COMPARE / EVIDENCE / SUMMARY / OUTLINE / EXTRACT |
| Ask question | streamed answer rendered: `HEADLINE: Tier-1 Production Ack and Lead`, per-claim markers `[c1]`/`[c2]`, citation chip `[1]`, page chip `P.2` |
| Grounding presentation | `GROUNDED 1/3 CLAIMS`, `PARTIAL`, unsupported sentence marked `NO SOURCE` with the verifier reason, explicitly kept visible |
| Cost line | `2514 tokens · $0.0000` under the composer |
| Citation navigation | clicking chip `[1]` moved the viewer to **Page 2 / 10** |
| Reload page | session survived; library repopulated without re-login; document reopened cleanly |
| Conversation history | HISTORY drawer lists the conversation; opening it restores the streamed answer with the same grounding metadata and citations |
| Account panel (signed in) | VERIFY EMAIL / EXPORT MY DATA / DELETE ACCOUNT / SIGN OUT present |
| Sign out | requested through the account panel; the API logout path (with CSRF) is verified in `m10-tls-proxy-verification.md` |

## 3. Network observations

* All requests same-origin (`/api/v1/...` through nginx); no CORS preflights.
* Auth bootstrap used `POST /auth/guest`; after login the app refetched
  `documents`, `usage`, `collections`, `models/settings`.
* Static assets served with long-lived cache headers; API responses not cached.
* No console errors during the session (`preview_logs` empty).

## 4. Limitations

* **Upload through the file picker was not automated** — the preview tooling
  cannot attach a file to `<input type=file>`. Upload was exercised end to end
  over the API and through the proxy, and the library/processing UI was
  observed with already-ingested documents. A manual drag-and-drop upload at a
  desktop is still the one interaction not covered by automation.
* Mobile viewport breakpoints were not driven; responsive layout is covered by
  the Vitest suite and CSS breakpoints, not by a device emulation pass here.
* Browser refresh **during** an active stream, and user cancellation with Esc,
  were not reproduced in the browser. Cancellation persistence is covered by
  the M8 reliability test (`cancelled stream persists no partial assistant
  message`).
* Clipboard/`⌘K` palette and export downloads were not inspected at the OS
  level; the export endpoint was verified over HTTP.

## 5. Conclusion

The browser path works against the deployed stack: sign-in, library, viewer,
grounded answer with citations and explicit unsupported-claim marking,
citation navigation, reload-free session and conversation restoration. Upload
via the picker and mid-stream refresh remain manual checks.
