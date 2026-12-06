# Recto — Remediation Plan

Derived from [the engineering audit](engineering-audit.md). Ordered by risk to the product promise, not by ease. Each milestone is independently shippable, keeps the existing API contracts, and ships with tests.

**Ordering principle:** a user must never be told a claim is grounded when it is not (M1, M2), must never lose data to a failed upload or delete (M4), and the deployment must survive hostile input (M3) before new capabilities are considered (M6+).

| # | Milestone | Findings | Status | Depends on | Complexity |
|---|---|---|---|---|---|
| M1 | Claim verification foundation | R-01 | **done** | — | M |
| M2 | Entailment, invalid-marker cleanup, partial answers | R-02, R-03, R-04 | next | M1 | L |
| M3 | Ingestion resource bounds | R-06, R-07, R-10, R-12 | planned | — | L |
| M4 | Storage consistency and cleanup | R-08, R-11 | planned | migration | M |
| M5 | Authorization test matrix | R-15, R-16 | planned | — | M |
| M6 | Retrieval/abstention calibration | R-05 | planned | M2 (for scoring), eval set | M |
| M7 | Evaluation rebuild | R-17 | planned | M1, M2 | L |
| M8 | Operations: deployment, backups, monitoring | R-18 | blocked (no Docker host) | infra | L–M |
| M9 | Configuration hardening | R-09, R-13, R-14 | planned | — | S |

---

## M1 — Claim verification foundation ✅ done

Replaces "sentence has a marker" with "sentence is supported by the text of the chunks it cites".

- New `backend/app/services/verify.py`: numeric, monetary and date atoms must appear in the cited evidence; content-token coverage thresholds decide `supported` / `partial` / `unsupported`.
- `chat.py` emits `grounding = {supported, partial, unsupported, total}` and per-claim `status`, keeping `supported` as a backwards-compatible boolean that is true for `partial` so partial claims are not mislabelled "NO SOURCE".
- Evidence Inspector shows a distinct `PARTIAL` badge.
- **Acceptance:** `ruff`, `pytest` (112), `tsc`, `vitest` pass; a sentence citing source 1 with an invented number is `unsupported` and the grounding pill drops accordingly.
- **Residual risk:** lexical verification cannot see negation or entity swaps → M2.

## M2 — Entailment and honest partial answers

1. **Invalid markers removed from the visible answer** (R-03): strip out-of-range markers before persisting; report `invalid_markers` in `usage`.
2. **Entailment step** (R-02): verify each sentence with the fast model at `temperature=0`, strict JSON `{status, reason}`, batched, timeout-bounded, falling back to the lexical verdict on error/timeout. Gated behind `VERIFY_MODE=lexical|llm|hybrid` so cost can be measured before defaulting on.
3. **Partial answers** (R-04): detect multi-part questions, retrieve per subquestion, require the prompt to answer what is supported and emit an explicit `NOT FOUND: …` line for the rest, and verify each subclaim independently.

**Acceptance:** negation and entity-swap fixtures are `unsupported`; a two-part question with one supported half returns the answer plus an explicit not-found line; latency added by verification is measured and reported; `VERIFY_MODE=lexical` reproduces today's behaviour exactly.

**Decision needed from the owner:** whether to enable the LLM verifier by default (adds one fast-model call per answer, roughly +15–40% query cost). Default proposal: `hybrid` with batching, off for guests.

## M3 — Ingestion resource bounds

- Reject archives whose declared uncompressed size or entry count exceeds `MAX_UNCOMPRESSED_MB` / `MAX_ZIP_ENTRIES` (R-06).
- Move parsing into a process pool with `wait_for(parse_timeout)`; timeout → `failed` with a readable error, no blind retry (R-07).
- Generate PPTX previews during ingest or behind a bounded semaphore (R-10).
- Make the guest file cap transactional (R-12).
- Sheet/cell and page caps for XLSX/PDF where missing.

**Acceptance:** crafted zip bomb, 200 k-entry archive, 20-minute parse, and 12 concurrent preview requests each produce a bounded, readable failure while the worker keeps serving other jobs.

## M4 — Storage consistency

- `storage_gc` table + worker drainer; upload writes the intent in the same transaction as the document row; delete writes the intent before removing rows and deletes files after commit (R-08).
- Bounded lock registry (R-11).
- Account deletion reuses the same drainer instead of best-effort deletes.

**Acceptance:** fault-injection tests (fail commit, fail file delete, kill worker mid-delete) leave no permanent orphans and no rows pointing at missing files; a dry-run CLI lists and cleans existing orphans.

## M5 — Authorization matrix

- Table-driven test: two users, every resource route, every method; foreign ids must return 404, demo ids read-only, mixed multi-document requests rejected wholesale.
- Centralise the visibility predicate (`owner OR is_demo`) in one builder used by every query (R-15).
- Assert no user-reachable route can set `is_demo`.

**Acceptance:** the matrix runs in CI; adding a router without an entry fails the test.

## M6 — Retrieval and abstention calibration

- Return rerank/vector scores from retrieval; add `RERANK_MIN_SCORE`; abstain on the combined signal (R-05).
- Calibrate thresholds against the expanded eval set, per embedding provider.
- Keep the existing zero-cost abstention path for clearly weak evidence.

**Acceptance:** false-answer rate and false-abstain rate both improve versus the M1 baseline on the same frozen dataset; thresholds documented per provider.

## M7 — Evaluation rebuild

- ≥200 reviewed questions: multi-passage, multi-page, cross-document, contradictory, unanswerable, partially answerable, ambiguous, false-premise, table, spreadsheet, scanned/OCR, numeric, date/unit, adversarial, prompt-injection.
- Metrics: retrieval (Hit@K, MRR, nDCG, gold-page and evidence recall), answer (correctness, completeness, claim entailment, unsupported per 100), citations (validity, precision, completeness, page-localisation, claim-citation support), abstention (precision, recall, false abstain, false answer, partial accuracy), performance (latency by stage, cost).
- Provider-separated reports; machine-readable JSON + Markdown + chart; CI runs a deterministic subset and fails on regression beyond a documented tolerance.

**Acceptance:** `make eval` produces `evals/report.json` and `report.md` with per-provider sections; the CI subset is stable across three consecutive runs.

## M8 — Operations

- Validate compose on a Docker host: healthchecks, migration ordering, TLS, secrets, graceful shutdown (R-18).
- Scheduled backups (systemd timer or compose sidecar) + documented restore drill with measured RPO/RTO.
- Structured JSON logs with request ids, error tracking, and `/metrics` (latency, queue depth, failed jobs, provider errors, storage bytes).
- SSE disconnect propagation and generation cancellation verified under load.

**Acceptance:** a scripted restore from last night's backup into a scratch database succeeds and is diffed against source counts; a kill -9 on the worker during ingest leaves a retryable document and no duplicate chunks.

## M9 — Configuration hardening

- Throttle `last_used_at` writes (R-09), `rc_` key prefix with a compatibility window (R-13), require explicit model names outside the fake provider (R-14).

**Acceptance:** API-key traffic produces at most one metadata write per key per interval; a production boot without model names fails with a clear message.

---

## Independent vs. coupled work

- **Fully independent:** M3, M5, M9, and the storage-drainer half of M4 — can proceed in parallel with M2.
- **Coupled:** M2 depends on M1; M6 scoring depends on the M7 dataset and M2 verdicts; M8 needs infrastructure the repository cannot provide.
- **Requires an owner decision:** M2 verification budget (cost/latency), whether guests get LLM verification, and any public API additions for partial answers.

## Estimated effort

M2 ≈ 3–4 days; M3 ≈ 3 days; M4 ≈ 2 days; M5 ≈ 1–2 days; M6 ≈ 2 days; M7 ≈ 4–5 days (mostly dataset authoring); M8 ≈ 2–3 days once a Docker host exists; M9 ≈ 1 day.
