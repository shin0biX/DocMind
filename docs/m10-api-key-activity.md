# M10 — R-09: API-key `last_used_at` write throttling

## 1. Problem

`api_keys.last_used_at` existed for visibility but the authentication path
updated it on **every** authenticated request, turning a read-only key check
into a write per request (row lock, WAL, autovacuum churn) under any scraping or
monitoring load.

## 2. Implementation

`backend/app/deps.py`:

* The update is a single conditional statement:

  ```sql
  UPDATE api_keys
     SET last_used_at = now()
   WHERE id = :id
     AND (last_used_at IS NULL OR last_used_at < now() - interval '… seconds')
  ```

  Conditional **and** database-clocked, so concurrent requests cannot move the
  timestamp backwards and only one of them writes per interval.
* The interval is `API_KEY_LAST_USED_INTERVAL_SECONDS` (default **60**; `0`
  disables activity tracking entirely). 60 s keeps “last used” accurate to a
  minute for operator questions (“is this key still in use?”) while collapsing a
  burst to one write per minute per key.
* The write happens **after** the key is validated and the user is resolved, and
  is wrapped so any failure (database error, lock timeout) is swallowed: an
  activity-timestamp failure must never fail authentication or, worse, be read
  as a revocation.
* Revoked keys are rejected before the activity write, so a revoked key can
  never refresh its `last_used_at`.
* A per-process lock set prevents piling up connections for the same key in one
  worker process.

## 3. Tests

`backend/tests/test_m10_api_key_activity.py` — **7 passed**:

1. First request sets `last_used_at`.
2. A second request inside the interval does not change it.
3. A request after the interval updates it.
4. Concurrent requests produce at most one write per interval and never move the
   timestamp backwards.
5. A revoked key is rejected (401) and its `last_used_at` is unchanged.
6. An activity-write failure does not fail authentication.
7. Existing key authentication (valid key, wrong key, missing key) is unchanged.

## 4. Operational note

`last_used_at` is now accurate to within the interval, not to the request. If an
operator needs exact last-use time for an incident, set the interval to `0`
temporarily (writes on every request) or consult request logs. Default is
documented in `.env.example` and `README.md`.
