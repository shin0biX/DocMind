# M9 — `/metrics` Security and Reliability Hardening

## Intended policy

`/metrics` is an **internal** interface. The public web container does not expose it at all (`frontend/nginx.conf` now returns `404` for `= /metrics`), so scraping is done against the API container on the internal network. When even that network is not fully trusted, set `METRICS_TOKEN` (≥ 16 characters, no whitespace) and present it as `X-Metrics-Token` or `Authorization: Bearer`. Both controls are recommended: application authentication fails closed, and the proxy restriction means the endpoint is not reachable at all if the token leaks.

The token is not a JWT, API key or guest session. It is compared with `hmac.compare_digest` against the configured value, and neither the configured value nor a supplied value appears in a response or a log line.

## What changed

| Before | After |
|---|---|
| `supplied != settings.metrics_token` (early-exit string compare) | `hmac.compare_digest` on stripped values |
| `METRICS_TOKEN="   "` counted as "configured", matched by the same whitespace | rejected at boot: `METRICS_TOKEN must not be empty or whitespace` |
| No minimum length | shorter than 16 characters is a boot error |
| Three aggregate SQL queries + `ZCARD` on every scrape, unbounded | cached snapshot (`METRICS_CACHE_SECONDS`, default 10) under a hard timeout (`METRICS_COLLECTION_TIMEOUT_SECONDS`, default 2 s) |
| A failing query logged nothing and repeated every scrape | one `recto_metrics_collection_errors_total` increment per failed *collection*, empty gauges, HTTP 200 |
| Worker heartbeat logic duplicated in the scrape handler | shared `app/services/ops_snapshot.py` |
| `/metrics` was not explicitly blocked on the web container | `location = /metrics { return 404; }` |

The cache is deliberately lock-free. Two scrapes arriving in the same instant may both collect; that is bounded by the timeout and is preferable to serialising scrapes behind a lock held by a slow query. Per-process by design: with more than one API replica, scrape each one.

## Cardinality

Only bounded labels are emitted:

- `route` — the Starlette/APIRouter *template* (`/documents/{document_id}`), or the literal `unmatched` for a path that resolved no route;
- `method` — the HTTP method;
- `status` — the status *class* (`2xx`…`5xx`), never the raw code;
- `job`, `outcome`, `status` (document lifecycle) — fixed enums.

No user id, document id, conversation id, request id, API key, email, arbitrary path or exception text can become a label. `test_labels_do_not_grow_with_arbitrary_paths` requests 40 random unmatched paths and 40 random document ids and asserts the series count grows by at most a small constant; `test_no_request_identifiers_reach_the_body` asserts a request's identifiers do not appear in the response.

## Semantics

- Counters only increase (`recto_http_requests_total`, `recto_auth_failures_total`, `recto_rate_limited_total`, `recto_jobs_total`, `recto_guests_purged_total`, `recto_metrics_collection_errors_total`).
- Gauges reflect the last collection: `recto_documents_by_status`, `recto_documents_stale_processing`, `recto_storage_gc_pending`, `recto_ingest_queue_depth`, `recto_worker_heartbeat{state}`, `recto_worker_heartbeat_age_seconds`.
- `recto_http_requests_in_flight` is process-local and includes the scrape itself.
- Queue depth (a gauge) is distinct from job outcomes (a counter); a growing depth with zero `succeeded` outcomes is the signal for a stalled worker.
- Histograms use 13 fixed buckets from 10 ms to 120 s, plus `+Inf`, `_count` and `_sum`, in Prometheus text format (`text/plain; version=0.0.4`).

## Scrape configuration

```yaml
scrape_configs:
  - job_name: recto-api
    metrics_path: /metrics
    authorization:
      credentials_file: /etc/prometheus/recto-metrics-token
    static_configs:
      - targets: ["10.0.0.12:8000"]   # the API container/network address, not the web site
```

Rotate by writing the new value to `METRICS_TOKEN`, restarting the API, and then updating the scraper. The old token stops working at restart; there is no overlap window, so rotate during a quiet period or accept one scrape gap.

## Failure behaviour

- Wrong/missing token → `401 {"error":{"code":"unauthorized",...}}`; the body never contains the token.
- `METRICS_ENABLED=false` → `404`, indistinguishable from a route that does not exist.
- Postgres or Redis unavailable → `200` with process counters only, plus one collection-error increment; normal API traffic is unaffected.
- The scrape cannot hang: `asyncio.wait_for` cancels collection at the deadline, and cancellation closes the session before returning.

## Tests

`backend/tests/test_m9_metrics.py` — 12 tests: no token configured, token configured with missing/invalid/empty/whitespace/wrong-scheme/basic credentials, bearer and header acceptance, whitespace-tolerant valid token, whitespace-only and short token as boot errors, snapshot normalisation, repeated-scrape single collection, failing collection degrades, bounded cardinality under random ids/paths, no identifier leakage, disabled → 404, no token echo on rejection.

```
PYTHONPATH=backend uv run pytest -q backend/tests/test_m9_metrics.py   → 12 passed
```

## Remaining risk

- Metrics remain **per process**; the runbook says to scrape each replica. A global view requires a Prometheus aggregation, not an in-app one.
- `recto_documents_by_status` is a `GROUP BY` over `documents`. It is bounded by the documents table size and now runs at most every 10 s per process; on a multi-million-row deployment it should become an incrementally maintained count.
- No alert rules are deployed. Suggested thresholds are in `docs/m8-operations-runbook.md`.
