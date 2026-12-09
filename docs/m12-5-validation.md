# M12.5 — Harness recovery, live re-validation and remaining fixes

Date: 2026-12-09. Milestone: M12.5. Status: **partially complete**. Two items are
blocked by the inference provider, and no acceptance target moved to "met".

## 1. Harness recovery

`benchmarks/recto-vs-chatgpt/scripts/run_benchmark.py` (committed `9a02309`)
reproduces the M12 execution step, which was not in the repository before:

- verifies every frozen corpus file against `corpus_manifest.json` (SHA-256 and
  byte count) and refuses to run when a hash differs;
- registers an isolated account per run and never reads the answer key;
- uploads the ten documents and waits for `ready`, recording pages/chunks/time;
- runs the shared-conversation and fresh-conversation arms with the exact
  protocol prompt from M12;
- records per-question answers, citations, sources, stage timings, tokens and cost
  in `answers.json`, `metrics.csv` and `run_manifest.json`;
- enforces a token cap and stops before it is crossed;
- re-authenticates every 540 s. The first attempt (run A) lost 50 of 70 questions
  to a 15-minute access-token expiry; that is fixed and run B completed 70/70.

Run A is kept untouched in `results/recovery/m12-5-live/` as evidence of the
failure (52 records with `has_error`, 50 × `{"error":{"code":"unauthorized"}}`,
2 generation timeouts).

## 2. Live before/after

Run B: `results/recovery/m12-5-live-v2/`, 2026-12-08T20:30:57Z, chat and fast model
`iceman-contributor-free`, 70/70 answers, 0 errors, 625,374 of a 1,500,000 token cap,
10/10 documents ready, corpus hashes verified.

Table: `results/analysis/m12_5_comparison.md` (from `scripts/compare_runs.py`).

| Metric | Original M12 | M12.5 live |
| --- | ---: | ---: |
| Factual accuracy (answerable) | 50.0% | 40.0% |
| Supported claim rate | 27.7% | 54.1% |
| Verifier error claim rate | 30.4% | 0.0% |
| Abstention accuracy (graded) | 100% | 100% |
| Median latency | 85.8 s | 28.3 s |
| p95 latency | 146.7 s | 54.6 s |
| Median time to first token | not recorded | 25.6 s |
| Median wall time after first token | not recorded | 2.0 s |
| Generation tokens | 590,337 | 625,374 |
| Cost | $0.00 (free tier) | $0.00 (free tier) |

Both columns are graded with the same corrected grader (§3). The frozen
`results/analysis/failure_matrix.*` from M12.1 is unchanged; the re-grade of the
same frozen answers is in `results/analysis-regrade/`.

What improved: verifier infrastructure failures went from 30.4% to 0% of claims,
the supported-claim rate doubled, and median latency fell by 67%.

What regressed: factual accuracy fell 10 points against the original run. The
claim volume also fell from 833 to 172 segments, so the two runs are not
measuring an identical claim structure; the drop is reported, not explained away.

## 3. Grader corrections

Grading is separate from execution and reads only the key and the recorded
answers. Three defects in `scripts/grade_m12.py` produced false verdicts and were
fixed; the original files are kept for audit.

1. **Numeric truth.** The grader required every number in the key's expected-answer
   prose — clause numbers (`6.4`), slide numbers (`6`), thresholds (`15.0`) and
   intermediate arithmetic (`7,630`) — so correct answers were marked incorrect.
   It now uses `calculation.numeric` when the key defines one, and otherwise the
   figures named in the key's required claims, ignoring years.
2. **Abstention detection.** Only singular "does not state the <noun>" matched, so
   "the documents do not state …" and "HEADLINE: Not stated" were graded as false
   answers. The pattern now covers plural and lexical variants and the headline.
3. **Abstention and latency accounting.** `compare_runs.py` used the system's own
   abstention flag instead of the graded verdict, and labelled the stream window
   (first to last token) as "generation", which hid a 25.6 s wait before the first
   token. Both are corrected; time to first token and the residual after it are
   now reported.

Effect on the frozen run: 40.0% → 50.0% factual accuracy. Effect on the live run:
40.0% (24/60). Neither is a result of tuning against the key; the changes were
made after reading answers, and every claim above is recomputed for both runs.

## 4. Acceptance targets

Measured by `scripts/acceptance_report.py`, output in
`results/analysis/m12_5_acceptance.md`.

| Target | Required | Measured | Verdict |
| --- | --- | ---: | --- |
| Factual accuracy | ≥ 90% | 40.0% | FAIL |
| Supported claims | ≥ 95% | 54.1% | FAIL |
| Citation validity | 100% | 100.0% | PASS |
| Entailment (supported / non-error claims) | ≥ 95% | 54.1% | FAIL |
| Abstention accuracy | ≥ 90% | 100.0% | PASS |
| False support | ≤ 2% | 34.4% | FAIL |
| Verifier failures | ≤ 2% | 0.0% | PASS |
| Median latency | ≤ 15 s | 28.3 s | FAIL |
| p95 latency | ≤ 35 s | 54.6 s | FAIL |
| Ingestion | 10/10 ready | 10/10 | PASS |

False support is measured as claims the verifier passed inside answers that
factual grading called wrong, over all passed claims (32 of 93). Citation validity
is measured as answer markers that resolve to a rendered citation (301 of 301);
invalid markers are dropped server-side before rendering, so this check is
structural, not semantic.

## 5. Blocked items

**Model ablation — not run.** All three configurations are unreachable right now:

- `iceman-contributor-free` → HTTP 400, "Every provider serving this model trains
  on request data. Turn on 'Allow paid endpoints that train on request data'".
  This is the model both arms of run B used, so a re-run with it fails before
  generation.
- `deepseek-v4.1-flash` and `deepseek-v4-pro` → HTTP 429, "OpenCode Go usage limit
  reached (monthly, resets in 7h 56m)".

Both errors were reproduced directly against the provider interface, not inside
the harness. `deepseek-v4-pro` and `deepseek-v4.1-flash` also have no entry in
`backend/prices.json`, so their cost would be recorded as unknown (`null`), not
estimated.

**Independent holdout — executed but invalid.** `benchmarks/holdout-2026-12/` has
4 documents, 19 questions and a key verified against the parsed documents
(`{"ok": true, "documents": 4, "questions": 19}`). The live run ingested 4/4
documents but returned 15 `generation_failed` records and 4 `not_answerable`
records with 0 tokens: the provider refused every generation call. The run is
kept in `benchmarks/holdout-2026-12/results/` and scored as **no result**. It must
be re-run after the account limits are lifted.

## 6. Remaining fixes from the brief

| Item | State | Evidence |
| --- | --- | --- |
| Evidence sufficiency | implemented, not firing live | `backend/app/services/sufficiency.py`; offline calibration 0/30 answerable false positives, detects Q21/Q24/Q32, misses Q22/Q23/Q25 |
| Spreadsheet formulas | implemented | `formula.py` evaluates SUM/AVERAGE/MIN/MAX/COUNT/COUNTA/ROUND/ABS/PRODUCT/IF; IFERROR and cross-sheet references unsupported and reported as unsupported |
| PPTX speaker notes | implemented, verified live | notes appear in ingested chunks ("Notes: Revenue for the nine months…") |
| Rewrite fidelity | implemented | `preserves_constraints` guards identifiers, figures and dates |
| Flake | not reproduced | 15/15 isolated passes earlier; full suite 416 passed, 1 skipped |

The sufficiency gate did not fire in the live run: all five unanswerable questions
were answered, though each answer said in prose that the documents do not state
the fact. That is a product gap (the UI shows a normal answer, not the NOT FOUND
box) and it is the next fix.

## 7. Test and lint state

- `PYTHONPATH=backend .venv/bin/python -m pytest backend/tests -q` → **416 passed,
  1 skipped, 61 s**.
- `ruff check backend evals scripts` → clean (CI scope; four lint errors in the new
  M12.5 test file were fixed).
- `docker compose ps` → 5/5 healthy after 14 h; `/readyz` ready.

## 8. Cost and latency analysis

- Tokens: 625,374 for 70 answers (≈8.9k per answer), 5.9k more than the original run.
- Cost: $0.00 recorded, because `prices.json` lists the free-tier models at zero.
  This is a real zero for this provider plan, not a missing price. A paid model
  would record `null` until the owner fills its price entry.
- Latency is now dominated by the wait before the first token: 25.6 s of a 28.3 s
  median (90%). The stream window (first to last token) is 0.67 s median and the
  median wall time after the first token is 2.0 s. Verification is 15 ms median.
  So the remaining latency budget sits in retrieval, decomposition and the model's
  time to first token, not in generation or verification.
- p95 of 54.6 s is still 1.6× the 35 s target. A 15 s median target cannot be met
  with a 25.6 s first-token wait.

## 9. Production configuration recommendation

Do **not** promote a production model from this evidence.

- Keep `RERANKER=none` and `MMR_ENABLED=false`; the M12 ablation measured Hit@5
  37.1% with MMR against 71.4% without it.
- Keep lexical fusion weighted 2× against local feature-hash vectors.
- Keep free-tier models out of production: this milestone shows the plan can be
  refused mid-run (limit and training-policy gates), which would turn every answer
  into `generation_failed`.
- Re-run the ablation and the holdout before choosing a chat model. Until then the
  only measured configuration is `iceman-contributor-free`, and it fails four of
  the ten acceptance targets.

## 10. Open limitations

1. Accuracy fell from 50% to 40% under a consistent grader; the cause is not
   established. Claim segmentation also changed (172 vs 833), so a claim-level
   comparison is not yet apples to apples.
2. False support is 34.4%: the verifier passes claims inside answers that are
   factually wrong. This is the most serious open defect.
3. Citation recall against the key's gold pages is 26.5% on the live run. The
   original run did not record source pages, so it cannot be compared.
4. No live ablation and no valid holdout result (both blocked by the provider).
5. Stage timings come from client-observed SSE status events; the API reports no
   server-side stage timings, so the split between retrieval, decomposition and
   first-token wait is not exact.
