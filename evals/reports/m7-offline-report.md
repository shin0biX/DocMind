# Recto Evaluation Report (M7)

- **Mode**: `offline (local + fake+lexical)`
- **Questions**: 125 (104 answerable/partial, 21 unanswerable, 15 partial-gold)
- **Decomposition precision / recall**: 97.9% / 97.5%
- **Component retrieval recall**: 99.2%
- **Retrieval Hit@5 / Hit@10 / MRR**: 98.1% / 100.0% / 0.890
- **Answer coverage**: 19.3%
- **Abstention accuracy / False answer rate**: 85.7% / 14.3%
- **False-abstain rate**: 0.0%
- **Partial-answer accuracy**: 0.0%
- **Fully grounded response accuracy**: 28.8% (recall 0.0%, false fully grounded: 0)
- **Citation validity / Citation precision**: 100.0% / 88.8%
- **Supported-claim rate / False-support claim rate**: 0.0% / 0.0%
- **Median latency**: 20.9 ms (p95: 148.7 ms, max: 178.0 ms)
- **Mean observed cost per query**: $0.000000 | **Cost statuses**: `{'known_free_tier': 125}`
- **Retries / Stage failures**: 0 / 0
- **Runtime environment**: reranker=`none` (`lexical`, model=`none`, rev=`None`), OCR=`tesseract`, RSS peak=`717.25 MB`, temp=`0.0`
- **Independent Claim Set (`evals/claims.jsonl`, 76 cases, `lexical`)**: accuracy 51.3% | false support 32.9% | false reject 4.0% | cost $0.000000

![Recto Evaluation Chart](m7-offline-report.png)

## Frozen Baseline Subset (M1 30 Questions)

- **Hit@5 / Hit@10**: 90.5% / 100.0% | **MRR**: 0.810
- **Abstention accuracy**: 88.9% | **False answer rate**: 11.1% | **False-abstain rate**: 0.0%

## Frozen M6 80-Question Subset

- **Hit@5 / Hit@10**: 96.9% / 100.0% | **MRR**: 0.890 | **Comp Recall**: 99.2%
- **Abstention accuracy**: 93.3% | **False-abstain**: 0.0% | **Answer coverage**: 22.3%

## Single-Part vs Multi-Part Split

| Slice | Count | Hit@5 | Hit@10 | MRR | Comp Recall | Abstention Acc | False Abstain | Median ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Single-part | 48 | 92.6% | 100.0% | 0.864 | 100.0% | 85.7% | 0.0% | 38.1 |
| Multi-part | 77 | 100.0% | 100.0% | 0.899 | 98.9% | 0.0% | 0.0% | 20.9 |

## Breakdown by Question Type

| Type | Count | Hit@5 | Hit@10 | MRR | Comp Recall | Ans Coverage | Abstention Acc |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `adversarial_boilerplate_trap` | 1 | — | — | — | — | — | 0.0% |
| `adversarial_entity_trap` | 1 | 100.0% | 100.0% | 0.333 | 100.0% | 0.0% | — |
| `adversarial_false_premise` | 3 | — | — | — | — | — | 66.7% |
| `adversarial_false_support` | 4 | 100.0% | 100.0% | 0.875 | 100.0% | 0.0% | — |
| `adversarial_misleading` | 1 | 100.0% | 100.0% | 1.000 | 100.0% | 0.0% | — |
| `combined_clauses` | 1 | 100.0% | 100.0% | 0.500 | 100.0% | 0.0% | — |
| `comparison` | 1 | 100.0% | 100.0% | 1.000 | 100.0% | 0.0% | — |
| `conditional` | 4 | 100.0% | 100.0% | 0.875 | 100.0% | 0.0% | — |
| `contradictory` | 6 | 100.0% | 100.0% | 0.917 | 100.0% | 0.0% | — |
| `cross_boundary` | 5 | 100.0% | 100.0% | 0.900 | 100.0% | 0.0% | — |
| `enumerated` | 1 | 100.0% | 100.0% | 1.000 | 100.0% | 0.0% | — |
| `lookup` | 16 | 87.5% | 100.0% | 0.801 | 100.0% | 0.0% | — |
| `missing_component` | 15 | 100.0% | 100.0% | 0.967 | 100.0% | 43.9% | — |
| `multi-page` | 3 | 100.0% | 100.0% | 0.733 | 100.0% | 0.0% | — |
| `multi_doc` | 9 | 100.0% | 100.0% | 1.000 | 90.7% | 0.0% | — |
| `multi_part` | 11 | 100.0% | 100.0% | 0.909 | 100.0% | 0.0% | — |
| `single_part` | 7 | 100.0% | 100.0% | 1.000 | 100.0% | 0.0% | — |
| `table` | 6 | 100.0% | 100.0% | 0.806 | 100.0% | 0.0% | — |
| `two_part` | 13 | 100.0% | 100.0% | 0.872 | 100.0% | 0.0% | — |
| `unanswerable` | 17 | — | — | — | — | — | 94.1% |

## Breakdown by Document Format

| Format | Count | Hit@5 | Hit@10 | MRR | Comp Recall | Ans Coverage |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `docx` | 5 | 100.0% | 100.0% | 1.000 | 100.0% | 20.0% |
| `multi_format` | 11 | 100.0% | 100.0% | 1.000 | 91.7% | 15.9% |
| `pdf` | 76 | 96.8% | 100.0% | 0.893 | 100.0% | 21.7% |
| `pdf_table` | 10 | 100.0% | 100.0% | 0.521 | 100.0% | 0.0% |
| `pptx` | 5 | 100.0% | 100.0% | 1.000 | 100.0% | 0.0% |
| `scanned_pdf` | 6 | 100.0% | 100.0% | 0.875 | 100.0% | 33.3% |
| `txt` | 6 | 100.0% | 100.0% | 0.900 | 100.0% | 22.2% |
| `xlsx` | 6 | 100.0% | 100.0% | 1.000 | 100.0% | 25.0% |

## Stage Latency & Tokens

| Stage | p50 (ms) | p95 (ms) | Max (ms) | Prompt Tokens | Completion Tokens |
| --- | ---: | ---: | ---: | ---: | ---: |
| `total` | 20.9 | 148.7 | 178.0 | 149143 | 1605 |
| `decompose` | 0.2 | 0.4 | 1.3 | 0 | 0 |
| `retrieval` | 17.3 | 147.2 | 171.7 | 2756 | 0 |
| `rerank` | 8.4 | 138.0 | 151.1 | 0 | 0 |
| `generation` | 0.0 | 0.0 | 0.1 | 146387 | 1605 |
| `verification` | 0.0 | 0.0 | 0.0 | 0 | 0 |

## Commercial Pricing Projections (Estimated from Measured Tokens Only)

| Reference Model (`backend/prices.json`) | Projected Total (USD) | Projected Mean / Query (USD) |
| --- | ---: | ---: |
| `gpt-4o-mini` | $0.022921 | $0.000183 |
| `gemini-4-flash` | $0.022921 | $0.000183 |
| `claude-3-5-haiku-latest` | $0.123530 | $0.000988 |
