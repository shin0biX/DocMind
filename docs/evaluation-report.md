# Recto — Evaluation Report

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
