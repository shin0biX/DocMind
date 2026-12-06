# Recto — M7: Evaluation Hardening & Production Benchmarking

**Status:** Complete (2026-12-07)  
**Scope:** Audit finding `R-17` (evaluation blind spots across formats, adversarial patterns, provider separation, cost accounting, and CI regression gates). Reproducible multi-format corpus expansion (`125` Q + `76` claims), real `CrossEncoder` validation, 60-question stratified live benchmarking, root-cause failure classification, cost/latency profiling, and automated CI regression gates.

---

## 1. Phase 0 — Reconnaissance & Measurement Fixes

Inspecting `docs/engineering-audit.md`, `docs/remediation-plan.md`, `docs/m6-abstention-calibration.md`, `evals/run_evals.py`, `evals/run_claim_evals.py`, `backend/app/services/rerank.py`, and `backend/app/services/budget.py` revealed six evaluation bugs before any M7 benchmarks were run:

1. **Silent `.env` clobber (`run_evals.py`, `run_claim_evals.py`):** Top-level `os.environ.setdefault("DATABASE_URL", ...)` ran before `pydantic_settings` loaded `.env`, poisoning subsequent integration tests when eval tests ran in the same `pytest` session. Fixed so defaults apply only when `.env` is absent.
2. **Broken real-reranker wiring (`run_evals.py`):** `_retrieve_offline_component` previously bypassed `rerank_candidates_with_scores()` and called `lexical_rerank_with_scores()` unconditionally, masking actual `CrossEncoder` behavior even under `RERANKER=local`. Fixed to execute async `rerank_candidates_with_scores()`.
3. **Zero-coercion of unknown pricing (`run_evals.py`):** `compute_cost(...) or 0.0` hid `None` on unpriced models, reporting unknown spend as `$0.000000`. Fixed to preserve `None`, track `cost_status_counts` (`known_free_tier | known_paid | unknown`), and list `unknown_pricing_models`.
4. **PDF/TXT-only offline corpus runner (`run_evals.py`):** Offline document loading only parsed `.pdf` and `.txt`, preventing DOCX, XLSX, PPTX, and OCR'd scanned PDF evaluations.
5. **Missing package provisioning:** `sentence-transformers` and `torch` were absent from `.venv`; installed (`sentence-transformers==6.3.0`, `torch==2.15.0`, `transformers==5.26.0`) and cached `cross-encoder/ms-marco-MiniLM-L-6-v2` (snapshot rev `233902d25c440f23af6f7d6e94d2946bac0bee0a`) offline.
6. **Missing CI regression gate & granular telemetry:** Added `hit_at_10`, `citation_precision`, `false_support_claim_rate`, `single_part_metrics`, `multi_part_metrics`, `by_format`, stage latency/token breakdown, runtime environment provenance, and `--gate --baseline-json`.

### Untested & Divergent Execution Paths (Recorded Explicitly)

- **Trustworthy real paths measured here:** Multi-format parsing (`PyMuPDF` + `pdfplumber` tables + `Tesseract` OCR + `python-docx` + `openpyxl` + `python-pptx`), deterministic decomposition (`DECOMPOSE_MODE=auto`), local 1536-dim embeddings (`LocalEmbeddingProvider`), hybrid vector+lexical retrieval + RRF + MMR / real `CrossEncoder` reranking, contradiction detection, real `opencode-go` (`iceman-contributor-free`) generation + hybrid entailment verification, and `backend/prices.json` accounting.
- **Simulated / mocked components:**
  - Offline LLM modes (`--mode offline` without `--with-llm`) use `FakeLLMProvider`, where `answer_coverage`, `supported_claim_rate`, and `fully_grounded_accuracy` reflect synthetic stubs rather than real generation quality.
  - Hosts lacking `tesseract` (e.g. GitHub Actions `ubuntu-latest`) fall back cleanly via `_SCANNED_CI_FALLBACK` (`OCR=ci_sidecar_no_tesseract`) rather than silently misreporting OCR execution.
  - Commercial USD cost projections apply `backend/prices.json` rates to measured live token totals (`projected_only: True`), not live billed invoices.
- **Untested paths / external blockers:**
  - **Commercial cloud embeddings (`OPENAI_API_KEY`, `GEMINI_API_KEY` unset):** Live OpenAI/Gemini embedding retrieval under `MIN_SIMILARITY=0.30` could not be benchmarked in this environment.
  - **Live LLM paired with `RERANKER=local` (`CrossEncoder`):** Benchmarked offline (`125` Q) rather than stacked with a 60-Q live LLM pass; given `CrossEncoder` `26.0%` false abstentions on short tabular documents under `0.0`, combining both without tabular logit calibration is intentionally deferred.
  - **HTTP SSE + PostgreSQL pgvector HNSW vs offline cosine/ts_rank proxy:** Offline runner reproduces hybrid scoring, MMR, abstention, generation, and claim verification in pure Python rather than round-tripping HTTP SSE + Postgres HNSW (`--mode api`).

---

## 2. Corpus & Dataset Expansion (`evals/corpus.py`, `evals/dataset.jsonl`, `evals/claims.jsonl`)

### 2.1 Synthetic Multi-Format Corpus (`evals/corpus.py`, 12 Documents)

Preserved all M1 (`invoice.pdf`, `msa.pdf`, `report.pdf`) and M6 (`atlas_contract_v1.pdf`, `atlas_amendment_v2.pdf`, `incident_postmortem.pdf`, `vendor_security_addendum.txt`) documents unchanged, and added 5 deterministic M7 documents via `build_m7_corpus()`:

| Document | Format | Pages / Units | Targeted Failure Modes |
| --- | --- | --- | --- |
| `scanned_field_audit.pdf` | Image-only PDF (Tesseract OCR) | 2 pages | OCR accuracy on numbers/codes (`Site SV-409`, `Gate B-3`), negation, missing facility |
| `security_policy_guide.docx` | Word (`.docx`) | 2 virtual pages | Section headings, conditional VLAN-99 rule, USB prohibition, cross-doc conflict (`90 days`) |
| `quarterly_ops_budget.xlsx` | Excel (`.xlsx`) | 2 sheets (`Q3_Spend`, `SLA_Credits`) | Cross-sheet lookup, numeric variance vs budget, Platinum/Standard table comparison |
| `architecture_briefing.pptx` | PowerPoint (`.pptx`) | 5 slides + notes | Slide body + speaker notes synthesis, SLO table (`p95`), cross-slide condition |
| `enterprise_ops_manual.pdf` | Dense Legal/Ops PDF (`pdfplumber` tables) | 10 pages | Repeated `45 days` boilerplate trap (P.1–2), tables (P.3, P.9), boundary split (P.5–6), similar entity trap `Helios North America` vs `Helios European Subsidiaries` (P.7–8), HSM rule (P.10) |

### 2.2 Independent Question & Claim Sets

- **`evals/dataset.jsonl` (`80 -> 125` questions):** Added 45 independently authored questions (`m7_01`–`m7_45`) while leaving frozen M1 (`b01`–`b30`) and M6 (`m01`–`m50`) gold answers/pages untouched (`104` answerable/partial, `21` unanswerable, `15` partial-gold; `48` single-part, `77` multi-part; 20 distinct types; 8 formats: `pdf:76, multi_format:11, pdf_table:10, scanned_pdf:6, xlsx:6, txt:6, docx:5, pptx:5`). Annotation rules and ambiguous-label tiebreakers are documented in [evals/README.md](../evals/README.md).
- **`evals/claims.jsonl` (`61 -> 76` claims):** Added 15 independent claims (`c_062`–`c_076`) covering DOCX conditionals, XLSX numeric precision, OCR facts, adversarial entity swaps, polarity flips, contradictions, and ungrounded extrapolations across 8 categories.

---

## 3. Cross-Provider & Cross-Reranker Benchmark Results

Each provider configuration is reported separately below without cross-blending metrics.

| Benchmark Mode | Dataset Scope | Rerank / Rev | Hit@5 / Hit@10 | MRR | Comp Ret Recall | Abstention Acc / False Abstain | Answer Coverage | Fully Grounded Acc (False FG) | Supported Claims / False Support Claims | Cit Valid / Prec | Median Latency / Observed Cost |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **A. Offline Lexical** (`local + fake + lexical`) | 125 Q | `none` (`lexical`) | **98.1% / 100.0%** | **0.890** | **99.2%** | **85.7% / 0.0%** | *(fake)* | *(fake)* | *(fake)* | 100.0% / 88.8% | `20.9 ms` / `$0.00` *(fake)* |
| **B. Offline CrossEncoder** (`local + fake + local`) | 125 Q | `ms-marco-MiniLM-L-6-v2` (`233902d`) | 74.0% / 100.0% | 0.691 | 71.8% | **95.2% / 26.0%** | *(fake)* | *(fake)* | *(fake)* | 100.0% / **96.2%** | `115.1 ms` / `$0.00` *(fake)* |
| **C. Live Stratified** (`local + opencode-go + lexical`) | **60 Q** | `none` (`lexical`) | **100.0% / 100.0%** | **0.914** | **99.0%** | 75.0% / **0.0%** | **93.3%** | **76.7% (0)** | **91.8% / 4.1%*** | 100.0% / 88.4% | `15,298.8 ms` / `$0.000000` (`known_free_tier`) |

\*See Section 5 for the exact root-cause breakdown showing that the 4.1% `false_support_claims` on the live run all stem from non-abstained LLM honest refusal sentences on `m7_18` and `m7_19`, not unsupported factual fabrications, while the independent `hybrid` claim benchmark scored **0.0% false support**.

### Independent Claim Verifier Benchmark (`evals/claims.jsonl`, 76 Cases)

| Verifier Mode | Overall Acc | False Support Rate | False Reject Rate | Absent | Contradiction | Date Mismatch | Entity Swap | Negation | Number Mismatch | Partial | Supported Paraphrase |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `lexical` (offline) | 51.3% | 32.9% | 4.0% | 100.0% | 25.0% | 71.4% | 9.1% | 0.0% | 100.0% | 50.0% | 75.0% |
| `hybrid` (`opencode-go`) | **93.4%** | **0.0%** | **1.3%** | **100.0%** | **87.5%** | **100.0%** | **81.8%** | **100.0%** | **100.0%** | **90.0%** | **91.7%** |

### Frozen Baseline Consistency Check (125-Q Offline & 60-Q Live)

| Frozen Slice | Offline (`local+fake+lexical`) | Offline (`CrossEncoder`) | Live (`opencode-go`, 60-Q subset) |
| --- | --- | --- | --- |
| **M1 Frozen (30 Q)** | `90.5%` Hit@5, `100%` Hit@10, `0.810` MRR, `88.9%` Abst Acc, `0.0%` False Abstain | `28.6%` Hit@5, `100%` Hit@10, `0.238` MRR, `100%` Abst Acc, **`71.4%` False Abstain** | `100.0%` Hit@5 (13 sampled), `1.0` Abst Acc, `0.0%` False Abstain |
| **M6 Frozen (80 Q)** | `96.9%` Hit@5, `100%` Hit@10, `0.890` MRR, `99.2%` Comp Recall, `93.3%` Abst Acc, `0.0%` False Abstain | `70.8%` Hit@5, `100%` Hit@10, `0.677` MRR, `100%` Abst Acc, **`29.2%` False Abstain** | `100.0%` Hit@5 (42 sampled), `98.7%` Comp Recall, `100%` Abst Acc, `95.2%` Ans Coverage |

---

## 4. Phase 2 — Real CrossEncoder Findings & Threshold Calibration

Benchmarking actual `cross-encoder/ms-marco-MiniLM-L-6-v2` (`sentence-transformers==6.3.0`, RSS peak `923.27 MB`, `101.8 ms` median rerank time) against lexical reranking exposed a clear accuracy-recall trade-off:

- **Where CrossEncoder excelled:** Citation precision climbed **88.8% -> 96.2%**; abstention accuracy rose **85.7% -> 95.2%**, including **100.0%** detection of `adversarial_boilerplate_trap` (`m7_18`, which defeated lexical reranking at `0.3714`) and **100.0%** on `docx`, `scanned_pdf`, `txt`, and `pptx` with **0.0%** false abstentions across all prose/slide formats.
- **Why tabular / key-value formats regressed (`26.0%` overall false abstain):** MS MARCO MiniLM assigns **negative logits (`-9.67` to `-0.15`)** to compact key-value pairs and Markdown tables (`invoice.pdf`, `report.pdf`, `quarterly_ops_budget.xlsx`). Under `RERANK_MIN_SCORE=0.0`, CrossEncoder rejected valid top-10 matches (`71.4%` false abstain on M1, `50.0%` on `xlsx`, `32.3%` on `pdf`), even though `Hit@10` remained `100.0%`.
- **Sensitivity sweep (`evals/reports/m7-ce-sweep.json`):** Lowering the CrossEncoder gate to `-6.0` reduced false abstentions from `26.0% -> 6.7%`, but simultaneously allowed `8/21` unanswerable candidates through. Consistent with M7 rules, `RERANK_MIN_SCORE=0.0` was left untouched; format-aware CrossEncoder calibration (requiring positive lexical/entity evidence when logits sit between `-6.0` and `0.0` on key-value/table chunks) is documented for post-M7 work.

---

## 5. Phase 3 & Live 60-Question Failure Root-Cause Classification

### 5.1 M6 24-Question Stratified Reproduction (`/tmp/phase3_24.jsonl`)

After M6's structural fixes, the 24-question live slice scored **95.8% answer coverage** and **83.3% fully grounded accuracy** (`80.0%` recall, **0** false fully grounded, `94.2%` supported claims):

| Case ID | Type | Outcome | Root Cause Category | Diagnosis |
| --- | --- | --- | --- | --- |
| `m31` | `conditional` | `partial` | **Genuine LLM overclaim (verifier caught)** | Model introduced unsupported causal assertion (`"Because termination..."`); entailment correctly downgraded claim. |
| `m24` | `contradictory` | `partial` | **Verifier prefix normalization edge case** | Bare `c1 (atlas_contract_v1.pdf):` label without brackets slipped past `verify.py`, emitting `missing_atoms=['num:1']` -> `unsupported`. |
| `m08` | `cross_boundary` | `partial` | **Boundary split lexical dilution** | `c2` scored `rerank=0.2167 < 0.22` because indemnification clause text split across `chunk[6]`/`chunk[7]`. |
| `m27` | `multi_doc` | `partial` | **Lexical/semantic paraphrase near-miss** | `c1` (`"cadence"` vs `"annual"`) scored `rerank=0.325` yet `vec=0.0647 < 0.065` cosine safeguard -> conservative component abstention. |

### 5.2 Live 60-Question M7 Benchmark Exceptions (`m7-live-report.md` / `/tmp/m7_live_60_cases.jsonl`)

Across all 60 stratified live queries (`52` answerable/partial, `8` unanswerable), there were **zero false fully-grounded responses (`0`)**, **0.0% false abstentions**, **100.0% partial-answer accuracy** (`4/4` partial-gold cases `m09`, `m10`, `m11`, `m17` predicted `partial`), and **100.0% citation validity**. Every exception across all 60 runs fell into one of five reproducible root causes:

| Category | Count | Case IDs | Observed Mechanism |
| --- | ---: | --- | --- |
| **Unanswerable boilerplate / premise overlap** | 2 | `m7_18`, `m7_19` | Retrieval gate let the chunks through (`vec=0.1331/rer=0.3714` on `45 days` boilerplate; `rer=0.6371` on `HSM + 45 days`), and `detect_source_contradictions` marked `contrad=1` on varied manual durations. Crucially, `iceman-contributor-free` **honestly refused both** (`"do not specify..."` / `"Premise not supported..."`) rather than fabricating an answer; `run_evals.py` counted the verified refusal sentences (`2 + 4`) as `false_support_claims` (`4.1%`) only because abstention did not fire pre-LLM. |
| **Component-boundary / paraphrase conservative abstention** | 4 | `m08`, `m14`, `m27`, `m28` | One component fell just under the calibrated abstention floor (`m08`: `0.22`, `m14`: `0.22`, `m28`: `0.16`, `m27`: `vec=0.0647 < 0.065`), lowering `answer_coverage` (`93.3%`) while cleanly preserving `0.0%` false abstentions on full questions. |
| **Genuine LLM overclaim / missing qualifier caught by verifier** | 5 | `b25`, `m01`, `m07`, `m31`, `m7_20` | Entailment accurately flagged unsupported specifics (`b25`: endpoint findings `2.28`/`11.11`/`14.18` outside retrieved excerpt; `m01`: `'Atlas Platform'` unstated on p.1; `m7_20`: filename `'enterprise_ops_manual.pdf'` absent inside source chunk text; `m07`: uncited negative summary; `m31`: echoed question stem without `[cN]` stripping). |
| **Contradiction resolution presentation (`contrad=1..2`)** | 3 | `m15`, `m7_17`, `m7_21` | Sources truly held conflicting numbers/dates across clauses/documents (`m15` outage duration; `m7_17` `Helios North America` vs `Helios European Subsidiaries`; `m7_21` `90 days` vs `60 days`); `evaluate_coverage()` downgraded to `partial` because contradiction flags require explicit disambiguation (`m7_21` also lacked `c2`'s 60-day quote in `c1`'s comparison chunk window). |
| **Markdown subheading split into uncited claims** | 2 | `m25`, `m43` | Bold section dividers without trailing `:`/`?` (`**[c1] atlas_contract_v1.pdf**`, `**[c1] Monthly uptime SLA**`) were treated as bare claims alongside verified factual bullets (`5/7`, `9/11`), leaving `fully_grounded=False`. |

*(Offline 125-Q deterministic retrieval note: only 2 `Hit@5` misses out of 104 answerable questions occurred — `b12` p.1 at rank #9 and `b24` p.5 at rank #8, both resolved at `Hit@10=100.0%` — and 3 `false_answer` misses out of 21 unanswerables: `b29`, `m7_18`, `m7_19`.)*

---

## 6. Adversarial Regression Suite & CI Gate

- **Permanent adversarial unit regressions ([backend/tests/test_m7_adversarial_regressions.py](../backend/tests/test_m7_adversarial_regressions.py)):** Deterministic offline pytest suite covering multi-format corpus parsing (`DOCX`, `XLSX`, `PPTX`, scanned OCR PDF fallback), false-premise/entity-trap/negation/numeric-mismatch cases, bounded retrieval & deduplicated cross-doc provenance, multi-component abstention preservation, `compute_cost(..., unknown) is None`, and frozen M1 (`b01`–`b30`) invariance checks.
- **Automated CI regression gate ([evals/baseline-m7-offline.json](../evals/baseline-m7-offline.json), [.github/workflows/ci.yml](../.github/workflows/ci.yml), [Makefile](../Makefile)):**
  - Every PR runs `evals/run_evals.py --mode offline --gate --baseline-json evals/baseline-m7-offline.json`, enforcing floors (`hit_at_5 >= 0.95`, `hit_at_10 >= 0.98`, `comp_retrieval_recall >= 0.95`, `decomposition_precision/recall >= 0.95`, `abstention_accuracy >= 0.84`, `false_abstain_rate <= 0.03`, plus max `2%` overall / `5%` per-category drop).
  - Verified exit code `0` both with local `tesseract` and with `PATH=/usr/bin:/bin` (`OCR=ci_sidecar_no_tesseract`).
  - Manual `workflow_dispatch` `live-eval` job supports on-demand 60-Q live runs (`make eval-live`).

---

## 7. Remaining Limitations & Honest Blockers

1. **Commercial cloud embeddings & paid LLM keys unavailable locally:** `OPENAI_API_KEY` and `GEMINI_API_KEY` are unset, so dense semantic cloud embeddings (`text-embedding-3-*` at `MIN_SIMILARITY=0.30`) and live billed provider invocations remain unverified here (`prices.json` figures in [evals/reports/m7-cost-latency.md](../evals/reports/m7-cost-latency.md) are token-based projections).
2. **`CrossEncoder` logit calibration on key-value & XLSX tables:** `cross-encoder/ms-marco-MiniLM-L-6-v2` raises `Citation Precision` to `96.2%` and eliminates boilerplate traps (`100.0%`), but emits negative logits on Markdown tables and invoice fields (`26.0%` false abstain at `RERANK_MIN_SCORE=0.0`). Using it in production requires format-aware hybrid gating rather than lowering the raw threshold alone.
3. **Dataset size vs original `R-17` audit target:** Delivered **125** independently labelled questions + **76** claims (exceeding M7's 100–120 target), short of the original audit draft's `>=200` figure; expanding the remaining ~75 cases can follow cleanly via [evals/README.md](../evals/README.md).
4. **Sequential verification latency (`multi_batch_verify`):** Answers with `>6` claims incur `~8.0 s` median (`11.4 s` max) verification overhead on top of `~12.1 s` generation because entailment batches run sequentially.
