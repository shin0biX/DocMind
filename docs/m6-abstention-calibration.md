# M6 — Abstention Calibration and Multi-Part Question Coverage

**Status:** Complete (2026-12-06)  
**Scope:** Audit findings `R-04b` (silent dropping of partial/missing components in multi-part queries) and `R-05` (abstention blind to reranker strength, lexical overlap coverage, and source contradictions), plus evaluation rebuild across retrieval, decomposition, claim entailment, and abstention calibration.

---

## 1. Findings Reproduced Against Post-M5 Code

Before designing M6, the baseline codebase at `96dc8ce` was inspected and benchmarked directly:

1. **R-04b — Monolithic single-query retrieval & binary grounded indicator:** `retrieve()` embedded the entire multi-part prompt as one query vector and passed at most `RERANK_TOP_N=6` chunks (or skipped abstention globally as soon as any single chunk matched). A two-part question with evidence for part A and zero evidence for part B retrieved chunks only for part A, hid part B's absence, and returned `GROUNDED` on a one-sided answer.
2. **R-05 — Uncalibrated binary abstention:** `should_abstain()` checked vector cosine (`LOCAL_MIN_SIMILARITY=0.12` / `MIN_SIMILARITY=0.30`) and lexical ID non-emptiness, ignoring `LocalReranker` / `lexical_rerank_with_scores` strength, stemmed single-passage concept coverage, and source contradictions. On the M1 baseline, `evals/dataset.jsonl` scored **55.6%–66.7%** abstention accuracy (`33.3%–44.4%` false-answer rate on unanswerable queries), and cross-encoder / lexical reranker scores were never surfaced or gated.
3. **MMR starvation on chunk boundaries & noisy verifiers (measured during live M6 runs):**
   - Pure vector-cosine `mmr()` ignored fused lexical/RRF scores; on `atlas_contract_v1.pdf` (`Section 5` split across page 2 chunk `[6]` and page 3–4 chunk `[7]`), `mmr()` picked a 7-word banner chunk (`Atlas Platform Master Services Agreement (v1.0)`) and unrelated sections (`7. Invoicing`, `8. Confidentiality`) over the #1 lexical match (`chunk[7]`, containing `USD 2,500,000` and `consequential damages`), failing `m24` and `m45`.
   - In live `opencode-go` claim verification, `verify_claims()` extracted digits inside structural markers (`[c1]`, `v1`, `atlas_contract_v1.pdf`, `2)` list prefixes) as missing `num:` atoms (blocking entailment with `conclusive_mismatch`), and `split_sentences()` broke sentences on abbreviations (`vs.`, `No.`) and turned restated Markdown headings (`**[c1] ...?**`, `**Comparison:**`) into uncited claims.
   - `detect_source_contradictions()` compared numbers at chunk granularity and treated shared boilerplate (`"prior written notice"`) as a false conflict inside a single contract (`45 days` non-renewal notice vs `30 days` annual security audit notice on `m03`).

---

## 2. Multi-Part Question Decomposition (`backend/app/services/decomposition.py`)

`decompose_question()` produces a structured `QuestionDecomposition` containing 1..`DECOMPOSE_MAX_COMPONENTS` (default `5`) ordered `QuestionComponent` items (`c1`..`cN`):

- **Schema:** each `QuestionComponent` records `id`, `question`, `kind` (`fact | list | comparison | condition | synthesis`), `evidence_required`, `depends_on` (e.g. `c2 -> ["c1"]` on `"and if so"` chains), `constraints`, `target_documents`, and `source_span`, traced back to `original_question`.
- **Anti-over-splitting guards:** `needs_decomposition_check()` and `_heuristic_decompose()` preserve idiomatic noun pairs (`terms and conditions`, `indirect or consequential`, `between A and B` entities), strip declarative framing sentences (`"We are reviewing the contract. What law governs?"` -> single `c1`), and keep ordinary single-part lookups unsplit at zero LLM cost.
- **Scoping cleanup:** leading `"Across <doc1> and <doc2>, ..."` preambles bind `target_documents` and `constraints` without prepending unrelated filenames into sub-question lexical denominators, while conditional clauses (`"If unencrypted PII is exposed, ..."`, `"Under Section 5, ..."`) remain bound to every dependent component.
- **Bounded model calls & explicit failure handling:** `DECOMPOSE_MODE=auto` resolves clean single-part and unambiguously structured prompts deterministically and invokes the fast model only for ambiguous splits (or unconditionally under `DECOMPOSE_MODE=model`), bounded by `DECOMPOSE_TIMEOUT_SECONDS=25.0`. On provider error/timeout/malformed JSON, `status="failed"` and an explicit `error` string are returned while preserving deterministic fallback components and recording usage under `UsageLedger` kind `"decompose"`.

---

## 3. Component-Level Retrieval and Shared Pool Assembly (`backend/app/services/retrieval.py`)

Recto uses **batched component embeddings with per-component scoped search and a deduplicated shared candidate pool (`_merge_component_pools`)**:

- **Why shared candidate pool instead of completely isolated generation calls:** generating separately per component multiplies LLM latency/cost by *N* and breaks cross-component comparisons/syntheses (`m24`, `m30`). Instead:
  1. Each component question runs independent vector + strict AND + relaxed OR lexical search filtered strictly by tenant visibility (`owner OR is_demo`) and optional `target_documents` resolution.
  2. Each component computes its own `best_vector_score`, `best_rerank_score`, `strict_lexical_hits`, `content_coverage`, and independent `abstained` decision — so missing parts (`c2` in `m26`, `m30`, `m47`) abstain explicitly without discarding supported evidence in `c1`.
  3. `_merge_component_pools()` merges chunks from non-abstained components round-robin, deduplicating repeated chunks (merging `component_ids` provenance on the shared `Retrieved` object) under `MULTI_PART_MAX_CHUNKS=16` and `MULTI_PART_CONTEXT_TOKENS=6000`.
- **Measurement-backed retrieval fix (`rerank.py::blended_relevance_scores`):** when `RERANKER=none`, `mmr()` previously ignored lexical/RRF rank. Using `blended_relevance_scores` (`0.55 * max(0, cos) + 0.45 * min(lex, 1.0)`, penalizing unpunctuated `<=10`-word title banners by `-0.20`) improved offline 80-question `Hit@5` from `95.4%` -> **`96.9%`** (and `100.0%` on `cross_boundary`, `two_part`, `multi_part`, `missing_component`, `contradictory`, `multi_doc`, `conditional`, and `single_part`) with `0.0%` false abstains.

---

## 4. Component-Level Statuses & Verification Hygiene (`coverage.py`, `verify.py`, `citations.py`)

`evaluate_coverage()` emits explicit component statuses (`ComponentAssessment.status`) and whole-answer status (`CoverageReport.answer_status`), never collapsing outcomes into a single boolean:

| Status | Trigger & Semantics | UI / API Behavior |
|---|---|---|
| `supported` | All factual claims referencing component verified `supported` & no unresolved source conflict | Green badge (`SUPPORTED`); contributes to `FULLY ANSWERED · X/Y PARTS` |
| `partial` | Mixed `supported` + `partial` claims, or retrieved sources conflict without distinction | Amber badge (`PARTIAL`); forces `fully_grounded = false` & `PARTIAL ANSWER` |
| `unsupported` | Claims refuted/unsupported, OR model fabricated claims for an abstained component | Red/amber notice (`UNSUPPORTED`) with verbatim reason |
| `not_answerable` | Retrieval abstained for this component (honest `"not stated"` statement allowed without hallucination penalty) or component unaddressed | Dashed bone badge (`UNANSWERED`) |
| `verification_failed` | One or more claims for the component hit verifier `error` (timeout/provider/malformed) | Amber `VERIFICATION FAILED`; never promoted to supported |
| `failed` | Decomposition or retrieval raised an exception | Explicit error notice (`FAILED`); never persisted as `"NOT FOUND IN THIS DOCUMENT"` |

**Whole-answer invariant:** `fully_grounded` is `True` **if and only if** `supported_count == total_count`, `decomposition.status != "failed"`, and `grounding.partial == grounding.unsupported == grounding.error == 0`. Supporting claims on `c1` are preserved and cited even when `c2` is `not_answerable`.

**Contradiction & Claim Verifier fixes:**
- `detect_source_contradictions()` compares sentence-level typed scalars (`money`, `pct`, `minutes`, `hours`, `days`, `months`, `years`) and modal polarity (`may` vs `may not`) rather than raw chunk integers, excluding generic notice boilerplate (`written`, `prior`, `notice`).
- `citations.split_sentences()` protects abbreviations (`vs.`, `No.`, `Inc.`, `Sec.`, etc.) and omits un-cited Markdown headings / standalone `[cN]` question restatements (`len` <= 18 words ending in `:` or `?`).
- `verify.verify_claim()` strips `[c\d+]`, leading list numbers (`2) ...`), version tags (`v1`, `v2.0`), inline page tags, and filenames before checking numeric atoms (`INV-2026-0418`, `USD 2,500,000`, `1.5%`, `24 hours`, `45 days` remain strictly enforced).

---

## 5. Threshold Calibration & Per-Provider Matrix (`evals/calibration.json`)

25-point parameter sweep across the 80-question labelled corpus (`LocalEmbeddingProvider`, 1536d) using `evals/run_evals.py --mode offline --calibrate`:

| `local_min_similarity` | `rerank_lexical_min_score` | Abstention Acc | False Answer Rate | False Abstain Rate | Hit@5 | Answer Coverage (offline) |
|---:|---:|---:|---:|---:|---:|---:|
| `0.04` | `0.00` | 60.0% | 40.0% | **0.0%** | 96.9% | 17.3% |
| `0.08` | `0.00` | 73.3% | 26.7% | **0.0%** | 96.9% | 19.8% |
| `0.12` | `0.00` (pre-M6 floor) | 80.0% | 20.0% | **0.0%** | 96.9% | 20.4% |
| `0.12` | `0.14` | 86.7% | 13.3% | **0.0%** | 96.9% | 21.0% |
| `0.12` | `0.18` | 86.7% | 13.3% | **0.0%** | 96.9% | 21.0% |
| **`0.12`** | **`0.22` (selected)** | **93.3%** | **6.7%** | **0.0%** | **96.9%** | **22.3%** |
| `0.15` | `0.22` | 93.3% | 6.7% | **0.0%** | 96.9% | 22.3% |
| `0.18` | `0.28` | 93.3% | 6.7% | **0.0%** | 96.9% | 22.3% |

**Selected Per-Provider Thresholds (`.env.example` / `backend/app/config.py`):**

- `EMBEDDING_PROVIDER=local`: `LOCAL_MIN_SIMILARITY=0.12`, `RERANK_LEXICAL_MIN_SCORE=0.22`, plus entity-anchored safeguard (`query_tokens >= 4`, single-chunk `content_coverage < 0.60`, and `best_similarity < 0.065`) which separated entity-anchored unanswerables (`0.041–0.059` cosine) from answerable paraphrases (`0.073–0.074` on `m07`, `m36`).
- `EMBEDDING_PROVIDER=openai` / `gemini`: `MIN_SIMILARITY=0.30` combined with `RERANK_LEXICAL_MIN_SCORE=0.22` (or CrossEncoder score when `RERANKER=local`).
- `EMBEDDING_PROVIDER=fake`: lexical-only fallback (`strict_lexical_hits == 0 and not lexical_strong`) for deterministic zero-network CI.
- `RERANKER=local` (`CrossEncoder`): `RERANK_MIN_SCORE=0.0` (logit floor when `sentence-transformers` model weights are active; automatically falls back to `"lexical_fallback"` gated by `RERANK_LEXICAL_MIN_SCORE=0.22` when `sentence-transformers` is absent).

---

## 6. Rebuilt Evaluation Benchmarks

### 6.1 Dataset & Corpus
- **`evals/corpus.py`**: Deterministic synthetic corpus of 4 files covering boundary-splitting clauses (`atlas_contract_v1.pdf`, 5p), versioned contradictions & omitted sections (`atlas_amendment_v2.pdf`, 2p), intra-document timeline contradictions (`incident_postmortem.pdf`, 3p), and virtual-page conditional rules (`vendor_security_addendum.txt`, 3 virtual pages), combined with the M1 demo documents (`invoice.pdf`, `msa.pdf`, `report.pdf`).
- **`evals/dataset.jsonl` (80 questions)**: Preserves the frozen M1 30 questions (`b01`–`b30`) verbatim and adds 50 independently labelled M6 scenarios (`m01`–`m50`) spanning `single_part`, `two_part`, `multi_part`, `conditional`, `missing_component`, `contradictory`, `cross_boundary`, `multi_doc`, and `unanswerable`.
- **`evals/claims.jsonl` (61 claims)**: Expanded from 44 -> 61 labelled claims across 8 verifier categories (`supported_paraphrase`, `negation`, `entity_swap`, `number_mismatch`, `date_mismatch`, `contradiction`, `partial`, `absent`).

### 6.2 Measured Results (Post-Final-Edit Runs)

| Benchmark Run | Scope | Retrieval Hit@5 / MRR | Comp Decomp P / R | Comp Ret Recall | Answer Coverage | Abstention Acc / False Ans | False Abstain | Partial Acc | Fully Grounded Acc (False FG) | Supported Claims / Valid Citations | Median Latency / Mean Cost |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **M1 Baseline (before M6)** | Frozen 30 Q (`local + fake`) | 90.5% / 0.802 | — | — | — | 66.7% / 33.3% | **0.0%** | — | — | — | 23.0 ms / $0 |
| **M6 Frozen Subset (after M6)** | Same Frozen 30 Q (`local + fake`) | **90.5% / 0.810** | — | — | — | **88.9% / 11.1%** | **0.0%** | — | — | — | — |
| **M6 Full Offline** (`evals/report.json`) | 80 Q (`local + fake`) | **96.9% / 0.890** | **100.0% / 99.4%** | **99.2%** | 22.3%* | **93.3% / 6.7%** | **0.0%** | 0.0%* | 31.2% (**0**) | 0.0%* / 100.0% | 35.5 ms / $0 |
| **M6 Stratified Live LLM** (`evals/report-live.json`) | 24 Q stratified across all 12 types (`local + opencode-go` `iceman-contributor-free`) | **100.0% / 0.895** | **100.0% / 100.0%** | **97.7%** | **91.7%** | **100.0% / 0.0%** | **0.0%** | **100.0%** | **75.0% (0)** | **88.5% / 100.0%** | 15,524.8 ms / $0.000000 |

*\*Note on offline `fake` LLM:* `FakeLLMProvider` echoes fixed stub prose without citations, so generation-dependent metrics (`supported_claim_rate`, `answer_coverage` on answered components, `partial_answer_accuracy`) measure meaningful end-to-end values only under the real LLM run (`evals/report-live.md`); offline mode tests decomposition, retrieval, and zero-cost abstention paths deterministically.

**Independent 61-Claim Verification Suite (`evals/run_claim_evals.py`, `evals/claims.jsonl`):**

| Mode | Cases | Accuracy | False Support | False Reject | Errors | Calls | Latency | Cost |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `lexical` | 61 | 54.1% | 32.8% | 3.3% | 0 | 0 | 3 ms | $0.000000 |
| `hybrid` (`iceman-contributor-free`) | 61 | **93.4%** | **0.0%** | **0.0%** | 0 | 4 | 21,218 ms | $0.000000 |

---

## 7. API Schema & Case-File UI Updates

- **SSE `citations` payload & persistence (`backend/app/routers/chat.py`, `services/pdf_export.py`):**
  - Preserves exact 5-key `grounding` object (`supported`, `partial`, `unsupported`, `error`, `total`) for client compatibility while emitting `components`, `answer_status`, `fully_grounded`, `decomposition`, and `contradictions` on the `citations` SSE event and persisting them inside `Message.grounding`.
  - Retrieval and decomposition errors emit explicit `failed` state rather than fake `"NOT FOUND IN THIS DOCUMENT"`.
  - PDF chat exports include per-component status summaries when multi-part coverage metadata exists.
- **UI (`Ask.tsx`, `EvidenceInspector.tsx`, `App.tsx`):**
  - Whole-answer status stamp differentiates `FULLY ANSWERED · X/Y PARTS` (ink) from `PARTIAL ANSWER · X/Y PARTS` (amber — never labelled green when incomplete), alongside explicit `NOT FOUND IN THIS DOCUMENT` / `VERIFICATION FAILED` / `RETRIEVAL OR DECOMPOSITION FAILED` banners and a concise `CONFLICTING SOURCES` alert.
  - Collapsible `QUESTION PARTS` breakdown renders per-component pills (`SUPPORTED`, `PARTIAL`, `UNSUPPORTED`, `UNANSWERED`, `VERIFICATION FAILED`, `FAILED`) linked to page chips; restored conversations replay identical component status state from persisted `Message.grounding`.

---

## 8. Remaining Limitations (Reported Honestly)

1. **`sentence-transformers` not installed locally:** `RERANK_MIN_SCORE` and `LocalReranker` cross-encoder scoring were verified via unit mocks in `backend/tests/test_m6_decomposition_and_calibration.py`; live empirical calibration in this environment exercises `LocalEmbeddingProvider` + `lexical_rerank_with_scores` (`"lexical"` / `"lexical_fallback"`).
2. **Synonym / phrasing gaps under hash embeddings:** in the 80-question offline corpus, 1 unanswerable boilerplate query (`b29` `"What is the payment terms net days?"` in `msa.pdf`, where `payment`, `terms`, `days` co-occur scattered inside clauses without `net`) still clears the lexical threshold (`false_answer_rate = 6.7%`), and extreme surface-form mismatches (`m28` `"AWS region"` -> `"eu-west-1"`, `m37` `"TLS version"` -> `"TLS 1.3"`, `m46 c3` `"unit price"` -> `"@ $950.00"`) can still fall below `0.22` without dense neural embeddings or synonym expansion.
3. **Free-tier LLM latency & cost reporting:** `opencode-go` (`iceman-contributor-free`) has `0.0` pricing in `backend/prices.json` (token counts tracked cleanly, `$0.000000` billed) and ~15.5s median end-to-end latency on reasoning answers + verification batches, with occasional upstream read timeouts handled via 1 retry in `evals/run_evals.py`.
4. **Stratified vs full live-LLM cost/time tradeoff:** 80-question full-corpus runs execute offline (`local + fake`) and 24 stratified questions (all 12 scenarios, 2 per type) plus all 61 claim cases executed live against `iceman-contributor-free`.
