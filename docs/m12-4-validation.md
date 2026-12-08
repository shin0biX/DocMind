# M12.4 — Validation, latency and acceptance status

_2026-12-08 · implementation frozen for validation_

## What changed

| Area | Change | Files |
| --- | --- | --- |
| Verification | parallel batches (`VERIFY_CONCURRENCY`, default 4), one retry on timeout, deterministic quotation and arithmetic support | `services/entailment.py`, `services/verify.py` |
| Claim segmentation | initials/page refs/numbered labels no longer split; numbered labels merge forward; lower-case fragments rejoin their sentence | `services/citations.py` |
| Answer status | verified claims survive a partial verifier outage as `partial`, never `verification_failed` wholesale | `services/coverage.py` |
| Retrieval | no MMR by default; lexical-weighted RRF; exact-identifier retrieval; literal-only document narrowing; widened retry before abstaining | `services/retrieval.py`, `services/rerank.py`, `services/decomposition.py` |
| Ingestion | XLSX keeps sheet names, A1 references, formulas and values | `services/parsers.py` |
| Generation | instruction text split from the question; rewrite only for real follow-ups; concise answer contract; two truncated history turns | `routers/chat.py`, `services/question_text.py`, `services/rewrite.py` |
| Config | `VERIFY_CONCURRENCY`, `LEXICAL_FUSION_WEIGHT`, `MMR_ENABLED` | `config.py`, `.env.example` |

## Checks actually run

| Check | Result |
| --- | --- |
| `pytest backend/tests -q` | **397 passed, 1 skipped**; one unrelated flake (`test_soffice_timeout_kills_the_process_group`) failed under full-suite load and **passed in isolation** |
| New regressions (`test_m12_intelligence_recovery.py`) | **16 passed** |
| `evals/run_evals.py --mode offline --gate --baseline-json …` | exit `0`, no regressions reported |
| Retrieval ablation | 9 configurations, 35 questions, 329 chunks (`results/analysis/retrieval_ablation.{md,json}`) |
| Claim-segmentation replay | same 70 recorded answers, no model calls (`results/analysis/claim_extraction_replay.{md,json}`) |
| Independent grading | 35 questions × 2 arms (`results/analysis/failure_matrix.{md,json}`) |
| Dataset hashes | original run manifest still reports `ALL_HASHES_OK`; analysis only added files |

Not run, and why:

- **Live before/after benchmark.** The Compose stack on this host is running the frozen
  pre-change image (`f36ac13`). Re-running M12 requires rebuilding the API/worker images
  and restarting the user's live containers; that was not authorized here.
- **Generation/verifier model ablation.** Requires the same rebuilt deployment plus a
  metered provider. No model comparison is claimed.
- **Unseen holdout benchmark.** No holdout was generated. The frozen corpus and key were
  not modified, so a holdout must be a new document set; that was not attempted.

## Acceptance targets

Targets are from the brief. Only pre-change values are measured; post-change values are
**not** measured end-to-end.

| Metric | Target | M12 measured (shared / fresh) | Post-change |
| --- | --- | --- | --- |
| Independently graded factual accuracy | ≥90% | 40.0% / 40.0% | not measured |
| Fully grounded answerable responses | ≥85% | 2.9% / 2.9% | not measured |
| Supported factual claims | ≥95% | 27.5% / 28.4% | improved segmentation/verification; not measured |
| Citation validity | 100% | 100% | unchanged code path; still validated per answer |
| Citation entailment | ≥95% | not measured as a separate metric | not measured |
| Correct abstention | ≥90% | 20% / 40% (prose) | not measured |
| False support rate | ≤2% | 4 false answers / 5 unanswerable | not measured |
| Verification infrastructure failures | ≤2% | 34% / 34% of answers | unit-verified: concurrent batches + retry; not measured live |
| Median end-to-end latency | ≤15 s | 97.9 s / 68.6 s | projected lower; not measured |
| P95 end-to-end latency | ≤35 s | 147.1 s / 132.2 s | projected lower; not measured |
| Ingestion success | 100% | 100% (10/10) | offline re-index of the same corpus: 10/10, 329 chunks |

No target is claimed as met. The one retrieval number that can be compared like-for-like
is the offline ablation: the production hash+lexical configuration moves from MRR 0.252
(MMR) to **0.482** (weighted RRF) and Hit@5 from 37.1% to **77.1%** on the frozen corpus.

## Latency and token analysis

Measured pre-change (shared arm, medians): rewrite 14.6–26.5 s, retrieval 2.9 s,
generation 59.7 s, verification 16.7 s, total 97.9 s. Fresh arm: total 68.6 s.

Where the time is expected to go, with the mechanism:

- **rewrite** — every turn paid a fast-model call, including standalone questions. Now
  only a clear follow-up (`and …`, `what about …`, `its …`, ≤4 words) pays it. All 35
  benchmark questions are standalone, so the projection is the full 15–26 s removed.
  This is a deterministic gate, not a model claim.
- **verification** — up to five 20 s batches ran in series. Four now run at once; the
  measured unit test shows three 150 ms batches completing in <400 ms wall instead of
  ≥450 ms, and with one retry a single timeout costs one extra attempt, not a failed
  answer.
- **generation** — the contract now asks for 1–3 sentences; M12 answers averaged 15.3
  claims. Shorter completions stream faster; the prompt is also smaller (two history
  turns, 600 chars each, instead of eight full turns).
- **tokens** — M12 spent 341,005 generation prompt tokens for 35 shared-arm answers
  (~9.7k each), inflated by padded history and per-source commentary. The same run's
  verification spent 127,278 prompt tokens. Concurrency does not change tokens; the
  concise contract and trimmed history should, but the reduction is **not measured**.
- **cost** — observed $0.00 because the production model is priced at zero. Per-query
  cost remains unobservable for subscription models, as recorded in the benchmark
  protocol.

## Remaining limitations

1. No post-change end-to-end benchmark, so no acceptance target is demonstrated.
2. No unseen holdout; the implementation was not evaluated on data it could not be tuned
   against.
3. Ablations use `all-MiniLM-L6-v2`, a small model. A stronger semantic model or a
   commercial reranker may change the ranking picture; the *direction* (MMR harmful,
   lexical weight helpful, identifier retrieval necessary) is supported by failure
   analysis, not only by the ablation.
4. Unanswerable handling improved only indirectly (retrieval scope, concise answers).
   The abstention gate still fires on topical overlap; 5/5 unanswerables retrieved 30
   chunks. This needs a dedicated calibration pass against the frozen absence probes.
5. Spreadsheet formula *evaluation* is not implemented: a formula without a cached value
   is indexed as `=FORMULA` with no computed result. The model must calculate, as Q27
   did, and the cell reference is now available.
6. Round-trip fidelity of the rewritten question is unchanged; a bad rewrite still
   replaces a good question for follow-ups.
