# Holdout-2026-12 — independent check set

A corpus the implementation has never been tuned against. It is separate from the
frozen M12 set in `../recto-vs-chatgpt/` so that no answer key informs the code.

## Contents

| Path | What it is |
| --- | --- |
| `corpus/` | 4 synthetic documents: annual report (PDF), trading workbook (XLSX), master services agreement (DOCX), board pack (PPTX) |
| `corpus_manifest.json` | SHA-256 and byte count per document; the harness refuses a run when a hash differs |
| `questions.json` | 19 questions, each with an `id`, question text and protocol note |
| `scripts/generate.py` | Regenerates the corpus, questions and key deterministically (`20261209`) |
| `private/answer_key.json` | Answer key. Never read by the harness or by the app |
| `results/` | Live run attempt (see below) |

Key verification: `{"ok": true, "documents": 4, "questions": 19}` against the
parsed documents.

## Running it

```bash
PYTHONPATH=backend .venv/bin/python benchmarks/recto-vs-chatgpt/scripts/run_benchmark.py \
  --arm fresh \
  --corpus-dir benchmarks/holdout-2026-12/corpus \
  --questions-file benchmarks/holdout-2026-12/questions.json \
  --manifest benchmarks/holdout-2026-12/corpus_manifest.json \
  --dataset-label holdout-2026-12 --tag holdout-2026-12 \
  --out benchmarks/holdout-2026-12/results
```

Grade it with the key, which stays out of the execution path:

```bash
PYTHONPATH=backend .venv/bin/python benchmarks/recto-vs-chatgpt/scripts/grade_m12.py \
  --answers benchmarks/holdout-2026-12/results/answers.json \
  --key benchmarks/holdout-2026-12/private/answer_key.json \
  --out benchmarks/holdout-2026-12/results/analysis
```

## Status of the first attempt (2026-12-09)

**No result.** Ingestion succeeded (4/4 documents ready: 5 pages/1 chunk PDF,
1 page/2 chunks XLSX, 1 page/9 chunks DOCX, 3 pages/3 chunks PPTX), then 15 of 19
questions ended `generation_failed` and 4 ended `not_answerable`, with 0 tokens
spent. The cause is upstream: the provider now answers
`iceman-contributor-free` with HTTP 400 ("Every provider serving this model trains
on request data") and both `deepseek` models with HTTP 429 (monthly usage limit).

The run is kept in `results/` as evidence. It must be re-run once the account
limits are lifted; nothing here supports a claim about holdout accuracy.

Also note that the PDF ingested as a single chunk. That is what the generator
wrote (about 5 KB of text), not a parser fault, but it means the PDF cannot test
multi-page retrieval.
