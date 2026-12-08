# Recto — Evaluation Report

> **Historical M1/M2 snapshot:** Superseded by the M7 evaluation rebuild (`125` multi-format questions, `76` labelled claims, real `CrossEncoder` benchmark, `60`-Q live run, and CI regression gate) in [docs/m7-evaluation-hardening.md](m7-evaluation-hardening.md) and `evals/reports/m7-*.md`.

## 1. Current baseline (offline: `local` embeddings + `fake` LLM)

From `evals/report.md` (30 questions, 3 synthetic documents, 9 unanswerable):

| Metric | Value |
|---|---|
| Hit@5 on gold pages | 90.5% |
| MRR | 0.803 |
| False-abstain rate (answerable questions) | 0.0% |
| Abstention accuracy (unanswerable) | 55.6% |
| Median latency | 23 ms |
| Supported-claim rate | computed from marker presence (see §2) |

These numbers describe **retrieval**, not answer quality. The fake provider emits deterministic text, so latency and cost here say nothing about production performance.

## 2. Methodology defects found in the audit

1. **Supported-claim rate is not a quality metric.** `run_evals.py` counts a claim as supported when the sentence carries a marker — the same defect fixed in the product by R-01/M1. A wrong-number answer scored as supported.
2. **No answer-correctness scoring.** Nothing compares the answer to `gold_answer` beyond retrieval pages.
3. **No citation precision/completeness or page-localisation scoring.**
4. **No partial-answer category**, though it is the most common real failure.
5. **Provider modes are not separated** in the output; fake, local and live results can be confused.
6. **Dataset is synthetic only**, 30 questions, no tables, spreadsheets, OCR errors, adversarial wording or embedded prompt injection.

## 3. What the M1 change already gives us

The product now reports `{supported, partial, unsupported, total}` per answer and per-claim `status`. Re-running the offline suite against the verifier produces a **stricter** supported-claim count than the old marker-based number for the same answers; the audit baseline table above is therefore historical and must be regenerated before being quoted again.

Unit-level evidence lives in `backend/tests/test_verify.py` (9 cases): invented number, wrong source for a correct number, currency mismatch, date mismatch, no-marker sentence, multi-source support, aggregation.

## 4. Target metric set (M7)

**Retrieval:** Hit@K (K=1,5,10), MRR, nDCG@10, gold-page recall, evidence recall (does the cited chunk contain the gold span).
**Answer:** correctness (rubric-scored), completeness, claim entailment rate, unsupported claims per 100, contradiction rate.
**Citations:** validity (markers resolve), precision (valid markers per claim), completeness (claims that should carry a citation and do), page localisation, claim→citation support (verified, not marker-based).
**Abstention:** precision, recall, false-abstain, false-answer, partial-answer accuracy.
**Performance/cost:** end-to-end, retrieval, rerank, generation, verification latency; cost per query, split by provider mode.

## 5. Dataset plan

≥200 reviewed questions over realistic documents with synthetic fixtures kept as controlled regression anchors:

- direct factual (40), multi-passage (25), multi-page (20), cross-document (20)
- contradictory evidence (10), partially answerable (15), unanswerable (25), ambiguous (10), false premise (10)
- tables (15), spreadsheets (10), scanned/OCR-degraded (10)
- numeric/date/unit edge cases (15)
- adversarial wording (10), prompt injection embedded in documents (5)

Each row: `question`, `document(s)`, `gold_pages`, `gold_spans`, `gold_answer`, `answerable ∈ {yes,no,partial}`, `type`, `notes`.

## 6. CI policy

- Every PR runs a deterministic subset (fake/local providers) and writes `evals/report.json`.
- Regression gates: Hit@5 ≥ baseline − 2 pts, false-answer rate ≤ baseline + 1 pt, claim-support rate ≥ baseline − 2 pts.
- Live-provider runs are manual/nightly, published separately, never mixed into the CI number.

## 7. Claim-level verification benchmark (M2)

**Why a second harness.** The retrieval suite cannot answer "is the verifier right?": its fake provider emits fixed text, and its claim metric was derived from the verifier under test. `evals/claims.jsonl` is an independent, hand-labelled set — 44 claims, each with the evidence it cites and the correct verdict — across eight categories: paraphrase, negation, entity swap, number mismatch, date mismatch, contradiction, partial and absent. `evals/run_claim_evals.py` scores the deterministic layer alone (`--mode lexical`) and the production path (`--mode hybrid`), separating the two error directions: **false support** (an unsupported claim passed as supported, the product-promise failure) and **false reject**.

**Measured 2026-12-06** on the configured fast model (`evals/claims-report.md`):

| Mode | Accuracy | False support | False reject | Calls | Wall |
|---|---:|---:|---:|---:|---:|
| `lexical` | 54.5% | 31.8% | 2.3% | 0 | 2 ms |
| `hybrid` | 93.2% | 0.0% | 0.0% | 3 | 17.6 s |

Per category, lexical scored 0% on negation and 16.7% on entity swaps — it cannot see polarity or a swapped party — while hybrid scored 100% on negation, 100% on date mismatches, 83.3% on entity swaps and 83.3% on partial claims. All three remaining hybrid mismatches were conservative (`partial` where the label said `unsupported`, or the reverse); none was a false support.

**Cost and latency.** 44 claims needed 3 calls (batched at 12), 2,816 prompt and 938 completion tokens, ~17.6 s wall and ~5.2 s per call. The configured model has no price row, so cost reports `$0.000000`; on a priced fast model the same volume is a fraction of a cent. A normal answer (≤12 claims) costs one extra call. Verification spend is written to `usage_ledger` as kind `verify` and counts toward the daily cap.

**Caveats.** One run, 44 synthetic claims, one model, our own labels; latency depends on the provider's queueing. CI gates the deterministic subset on every run and the model-backed comparison (accuracy ≥ 85%, zero false support, ≤ N/10 calls) only when `RECTO_LIVE_VERIFY_EVAL=1`.
