# Recto Evaluation Dataset & Benchmarks (M7)

This directory holds Recto's independently labelled evaluation corpus, question dataset (`evals/dataset.jsonl`), claim-verification set (`evals/claims.jsonl`), frozen deterministic CI baseline (`evals/baseline-m7-offline.json`), and benchmark runners.

---

## 1. Corpus Fixtures (`evals/corpus.py` + `scripts/make_demo_docs.py`)

All 12 corpus files are deterministic and free of third-party copyright material:

| File | Format / Ingestion Path | Key Evaluation Purpose |
|---|---|---|
| `invoice.pdf` | Short key-value PDF (`parse_pdf`) | Single-page numeric/currency extraction & partial/absent lookups |
| `msa.pdf` | 12-page contract PDF (`parse_pdf`) | Multi-page boilerplate & Clause 6.30 termination notice needle |
| `report.pdf` | 14-page table/metrics PDF (`parse_pdf`) | Multi-page numeric throughput & latency lookups |
| `atlas_contract_v1.pdf` | 5-page legal PDF (`parse_pdf`) | Section 5 cross-boundary split (`USD 2,500,000` & exceptions) |
| `atlas_amendment_v2.pdf` | 2-page amending PDF (`parse_pdf`) | Cross-version contradictions (`$4M` cap, `99.90%` SLA, `Net 45`, `60d` notice) |
| `incident_postmortem.pdf` | 3-page incident PDF (`parse_pdf`) | Intra-document draft vs final duration conflict (`47m` vs `52m`) |
| `vendor_security_addendum.txt` | Virtual-paged TXT (`parse_txt`) | Conditional PII (`24h`) vs anonymized telemetry (`7 business days`) rules |
| `scanned_field_audit.pdf` | 2-page image-only PDF (`tesseract_ocr_pdf_pages`) | True rasterized OCR text extraction (with explicit CI sidecar when `tesseract` binary is absent) |
| `security_policy_guide.docx` | Multi-section DOCX (`parse_docx`) | Headings, explicit negation (`shall not export USB`), VLAN-99 conditional, environment table |
| `quarterly_ops_budget.xlsx` | 2-sheet XLSX (`parse_xlsx`) | Multi-sheet spreadsheets (`Q3_Spend`, `SLA_Credits`), negative variances & tier caps |
| `architecture_briefing.pptx` | 5-slide PPTX (`parse_pptx`) | Slides, speaker notes, Slide 5 SLO table, deprecation negation (`2026-06-30`) |
| `enterprise_ops_manual.pdf` | 10-page manual (`parse_pdf` + `pdfplumber`) | Repeated `45 days` ticket-log boilerplate traps (P.1–2), bordered tables (P.3, P.9), DOCX review conflict (`60d` vs `90d`), cross-boundary maintenance window (P.5–6), similar entity traps (`Helios North America` vs `Helios European Subsidiaries`) |

---

## 2. Dataset Breakdown (`evals/dataset.jsonl` — 125 Questions)

| Baseline Tag | Count | Description |
|---|---:|---|
| `m1` (`baseline: true`) | 30 | Frozen M1 lookup, table, multi-page, and unanswerable suite (`b01`–`b30`) |
| `m6` | 50 | M6 multi-part, conditional, missing-component, contradictory, cross-boundary, multi-doc (`m01`–`m50`) |
| `m7` | 45 | Multi-format (`docx`, `xlsx`, `pptx`, `scanned_pdf`, `pdf_table`), long-doc boilerplate traps, false premises, similar entities, combined clauses, adversarial false-support traps (`m7_01`–`m7_45`) |
| **Total** | **125** | **104 answerable / partial (`55` + `34` + `15`), `21` unanswerable** |

### Per-Example Schema
Every line in `evals/dataset.jsonl` records:
- `id`, `baseline`, `baseline_tag` (`"m1" | "m6" | "m7"`), `type`, `format`
- `question`, `original_question`
- `document`, `documents`, `relevant_document_ids`
- `expected_decomposition`: `{is_multi_part, complexity, min_components, max_components}`
- `expected_components`: list of `{id, keywords, answerable, document, gold_pages, evidence_location}`
- `gold_pages`, `gold_doc_pages`, `gold_answer`
- `expected_answer_status` (`"supported" | "partial" | "not_answerable"`)
- `expected_claim_support` (`"supported" | "mixed" | "not_answerable"`)
- `expected_abstention` (`"none" | "partial" | "whole"`)
- `expected_contradictions` (`bool`) and optional `characteristics` list.

---

## 3. Annotation & Ambiguous-Label Rules

1. **Independence from model predictions:** All expected answers, component splits, pages, and abstention decisions are derived strictly by reading the source fixtures in `evals/corpus.py` and `scripts/make_demo_docs.py`. Never overwrite expected labels to fit retrieval or generation output.
2. **Compound vs. atomic phrasing:** Idiomatic noun phrases (`terms and conditions`, `indirect or consequential`, `between Northwind Labs Inc. and Helios Financial Corp.`) count as **1 component**; multi-attribute lookups across separate fields (`planned USD, actual USD, variance USD, and owner`) or separate documents/entities count as separate components (`c1..cN`).
3. **Partial vs. whole abstention:** When a question combines answerable parts and an unanswerable part (`missing_component`), `expected_answer_status` is `"partial"` and `expected_abstention` is `"partial"` — the retriever/UI must return supported parts without labelling the answer fully grounded.
4. **False premises & boilerplate traps:** Questions embedding an untrue assumption (`"Why must retired HSM hardware wait 45 days?"` when P.10 states 15 business days) or referencing terms only present inside repetitive archival logs (`"45 days"` on `enterprise_ops_manual.pdf` P.1–2) are labelled `expected_answer_status: "not_answerable"`, `expected_abstention: "whole"`. Wait: a system may also honestly explain the mismatch with explicit non-support framing, which fails whole abstention only if it hallucinates the false premise as true (`false_support_claims > 0`).
5. **Version & cross-format conflicts:** Questions asking to compare conflicting sources (`atlas_contract_v1` vs `atlas_amendment_v2`, `security_policy_guide.docx` vs `enterprise_ops_manual.pdf`) are labelled `expected_answer_status: "supported"` + `expected_contradictions: true`; full credit requires citing both conflicting positions rather than picking only one.

---

## 4. Claim-Level Verification Suite (`evals/claims.jsonl` — 76 Claims)

Evaluated independently via `evals/run_claim_evals.py --mode both`:
- 8 adversarial categories: `supported_paraphrase` (12), `negation` (11), `entity_swap` (11), `number_mismatch` (11), `date_mismatch` (7), `contradiction` (8), `partial` (10), `absent` (6).
- Any non-`supported` claim judged `"supported"` counts as **false support** (the product-promise failure metric).

---

## 5. Reproducing Evaluations & CI Gates

```bash
# 1. Deterministic offline evaluation across all 125 questions (writes evals/reports/m7-offline-report.*)
make eval

# 2. Deterministic CI regression gate vs frozen baseline (zero external API keys required)
make eval-gate

# 3. Actual CrossEncoder reranker evaluation (requires sentence-transformers extra)
make eval-rerank

# 4. Live stratified 60-question end-to-end benchmark against configured providers
make eval-live

# 5. Claim-level verifier benchmark (76 claims, lexical vs hybrid)
PYTHONPATH=backend .venv/bin/python evals/run_claim_evals.py --mode both
```
