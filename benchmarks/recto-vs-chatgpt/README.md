# Recto vs ChatGPT \u2014 document intelligence benchmark

A frozen, independently checkable benchmark for comparing document-question answering systems on a
realistic corporate corpus. It was built to test whether a product that insists on citations actually
beats a general assistant at reading business documents \u2014 including the cases where the honest answer
is "the documents do not say".

**Status: dataset delivered and validated. The competitive benchmark has not been run.** No answers
have been collected, no scores entered, and nothing in `results/` is populated. Nothing in this
directory is imported by the Recto application, and no application code, retrieval logic, prompt or
existing M1\u2013M11 evaluation set was modified.

## What is in the corpus

A fictional UK precision-components manufacturer, Kestrelvale Manufacturing Ltd, across a two-year
reporting cycle and a supplier renegotiation. Ten documents, deliberately interconnected:

| Document | Format | Length | Role |
|---|---|---|---|
| `FY2025_Annual_Report.pdf` | PDF | 20 pp | Prior-year baseline, historical statements |
| `FY2026_Annual_Report.pdf` | PDF | 20 pp | Current year, restated comparatives, appendix tables |
| `Financial_Statements_FY2026.xlsx` | XLSX | 6 sheets | Source figures with live formulas |
| `Supplier_Agreement_Original_2023.pdf` | PDF | 8 pp | Superseded terms (90-day notice, \u00a3250k cap) |
| `Supplier_Agreement_Revised_2026.docx` | DOCX | 8 pp | Executed variation (4.0%, \u00a3750k cap, 180 days) |
| `Procurement_and_Compliance_Policy.pdf` | PDF | 8 pp | Version 4.2, effective 1 Jan 2026 |
| `Internal_Audit_Report_2026.pdf` | PDF | 10 pp | Eight findings, sampling, exception register |
| `Product_Technical_Specifications.pdf` | PDF | 8 pp | KV-440 / KV-440X, revision C |
| `Board_Meeting_Minutes_2026.docx` | DOCX | 5 pp | Resolutions, including one that conflicts with the deed |
| `Q3_2026_Business_Review.pptx` | PPTX | 12 slides | Management claims, two of them wrong |

The corpus is adversarial on purpose, in ways that occur in real work rather than in synthetic
question sets:

- two years of similar but distinct figures, and a QBR that misstates growth;
- a board minute recording 4.5% where the executed deed says 4.0%;
- a policy threshold that changed between versions, and a grandfathering clause;
- a rebate that is a whole-value tier, not a marginal one;
- an audit finding that looks like a contradiction until the cut-off date is read;
- supplier spend that reconciles to cost of sales only if a sign is handled correctly;
- tables continued across pages, footnotes, clause numbering, schedule cross-references;
- five questions the corpus cannot answer, and five false premises.

## Questions

35 questions, five in each category: direct factual retrieval; numerical accuracy and calculations;
multi-document reasoning; contradiction detection and version awareness; unanswerable questions;
citation and evidence accuracy; misleading premises and false assumptions. Difficulty is roughly
spread across easy (7), medium (21) and hard (7) and the phrasing follows what an auditor, analyst or
procurement manager would actually ask. No question contains a hint.

`questions.json` is the canonical list; `questions.md` is the same content for human use.

## Answer key

`private/answer_key.json` records, per question: expected answer, required claims, acceptable
alternatives, exact source quotations with page, slide, sheet/cell or clause locations, calculation
steps, expected abstention, known misleading evidence and a six-anchor rubric.

It is verifiable rather than asserted. `scripts/validate_corpus.py` reopens every generated file,
extracts its text and values, and checks each quotation appears at the claimed location. It also
recomputes every numeric answer from the source figures and proves the unanswerable questions' probes
are absent from the entire corpus. Results are written to `private/source_validation.json`.

## Reproduce

```bash
# from this directory, using the project virtualenv (needs pymupdf, python-docx,
# python-pptx, openpyxl, reportlab; LibreOffice is optional and only used for DOCX/PPTX page counts)
python scripts/generate_corpus.py          # writes corpus/ and corpus_manifest.json
python scripts/build_answer_key.py         # writes questions.json/md, private/, score_template.csv
python scripts/validate_corpus.py --freeze # verifies everything; writes private/dataset_freeze.json
```

Generation is deterministic: PDF creation dates and document metadata are pinned, so the same seed
produces the same hashes. Changing any content requires bumping `DATASET_VERSION` in
`scripts/facts.py` and re-freezing.

## Score

Grading is human, against the key, blind to the system. Scores are recorded in the CSV template and
aggregated by script:

```bash
cp score_template.csv results/recto/scores.csv      # fill in as answers are graded
python scripts/score_results.py                     # writes results/comparison.md and .json
```

The scorer computes per-category means, the independent metrics, correct and false abstention rates,
latency percentiles, cost, and paired bootstrap confidence intervals for every system pair. See
`scoring_rubric.md` for definitions and `benchmark_protocol.md` for how to run the test fairly.

## Layout

```
corpus/                     ten documents (the only files either system may see)
questions.json|md           35 questions, no answers
private/                    answer_key.json|md, source_validation.json, dataset_freeze.json
scripts/                    generation, answer-key build, validation, scoring
results/{recto,chatgpt_free,chatgpt_paid}/   one scores.csv per arm per run
scoring_rubric.md           score anchors and metric definitions
benchmark_protocol.md       instruments, access modes, blinding, deviations, limits
corpus_manifest.json        hashes, sizes, page counts, dataset version, seed
score_template.csv          one row per system per question
```

## Fairness rules that are easy to get wrong

- The same ten files and the same questions go to every system, in the same scope.
- Some platforms cannot take ten documents at once. Where that happens, record it and use the
  matched-access split described in the protocol; never give one system a subset the other does not
  have, and never pool matched-access and native-product results.
- A correct abstention scores 5/5 on an unanswerable question.
- Any citation a human can follow counts. Recto's marker IDs and bounding boxes are not a requirement,
  and a competitor is not penalised for lacking them.
- Cost is reported, not scored. So is latency.
- The key is never revised after seeing an answer. If it is wrong, the dataset is versioned, revalidated
  and every arm is re-run.

## Known limitations

- The corpus is fictional. It is internally consistent and professionally formatted, but it is not a
  sample of real client documents.
- Five questions per category cannot support statistical significance for small differences; the
  bootstrap interval will be wide, and the README of the results should say so.
- ChatGPT's free tier may not accept all ten documents. That is itself a finding, and it is recorded
  as an access limitation rather than scored.
- DOCX and PPTX page counts come from a LibreOffice conversion; Microsoft Word may paginate slightly
  differently. Page references are only used for PDFs in the key.
- Per-question marginal cost is not observable for subscription products, so cost comparisons are
  asymmetric by nature and are labelled as such.
- The Recto arm was executed on 2026-12-08 (see `results/recto/`) and again after the
  M12.5 recovery (see `results/recovery/`). Performance statements live with those runs,
  not in this protocol document.

## Running the Recto arm (M12.5 harness)

The execution harness is `scripts/run_benchmark.py`. It verifies every corpus file
against `corpus_manifest.json` before uploading, registers a throwaway account,
ingests the ten documents, runs both arms with the exact protocol note, and writes
`answers.json`, `metrics.csv`, `ingestion_report.json` and `run_manifest.json`.
It never reads `private/`.

```bash
# from the repository root, with the Compose stack running
PYTHONPATH=backend .venv/bin/python benchmarks/recto-vs-chatgpt/scripts/run_benchmark.py \
    --base http://127.0.0.1:8000 --arm both --tag m12-5-live

# grade the frozen answers against the key (separate step; the key stays out of execution)
PYTHONPATH=backend .venv/bin/python benchmarks/recto-vs-chatgpt/scripts/grade_m12.py \
    --answers benchmarks/recto-vs-chatgpt/results/recovery/m12-5-live/answers.json

# compare a run with the original M12 baseline
PYTHONPATH=backend .venv/bin/python benchmarks/recto-vs-chatgpt/scripts/compare_runs.py \
    --before benchmarks/recto-vs-chatgpt/results/recto \
    --after benchmarks/recto-vs-chatgpt/results/recovery/m12-5-live
```

Useful flags: `--limit N` / `--ids Q01,Q04` for a bounded subset, `--chat-model`
and `--fast-model` for a model ablation (the fast model also runs verification),
`--max-tokens` as a hard spending cap, and `--corpus-dir` / `--questions-file` /
`--manifest` to point the same harness at the holdout in
`benchmarks/holdout-2026-12/`.

Stage timings (`rewrite_ms`, `decompose_ms`, `retrieval_ms`, `generation_ms`,
`verification_ms`) are measured client-side from the SSE status events and are
labelled as such in every answer record; the API does not report them.
