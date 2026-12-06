# Recto Evaluation Report (M7)

- **Mode**: `offline (local + fake+local)`
- **Questions**: 125 (104 answerable/partial, 21 unanswerable, 15 partial-gold)
- **Decomposition precision / recall**: 97.9% / 97.5%
- **Component retrieval recall**: 71.8%
- **Retrieval Hit@5 / Hit@10 / MRR**: 74.0% / 100.0% / 0.691
- **Answer coverage**: 20.9%
- **Abstention accuracy / False answer rate**: 95.2% / 4.8%
- **False-abstain rate**: 26.0%
- **Partial-answer accuracy**: 0.0%
- **Fully grounded response accuracy**: 28.8% (recall 0.0%, false fully grounded: 0)
- **Citation validity / Citation precision**: 100.0% / 96.2%
- **Supported-claim rate / False-support claim rate**: 0.0% / 0.0%
- **Median latency**: 115.1 ms (p95: 394.8 ms, max: 9904.9 ms)
- **Mean observed cost per query**: $0.000000 | **Cost statuses**: `{'known_free_tier': 125}`
- **Retries / Stage failures**: 0 / 0
- **Runtime environment**: reranker=`local` (`cross_encoder`, model=`cross-encoder/ms-marco-MiniLM-L-6-v2`, rev=`233902d25c440f23af6f7d6e94d2946bac0bee0a`), OCR=`tesseract`, RSS peak=`923.27 MB`, temp=`0.0`
- **Independent Claim Set (`evals/claims.jsonl`, 76 cases, `lexical`)**: accuracy 51.3% | false support 32.9% | false reject 4.0% | cost $0.000000

![Recto Evaluation Chart](m7-offline-crossencoder.png)

## Frozen Baseline Subset (M1 30 Questions)

- **Hit@5 / Hit@10**: 28.6% / 100.0% | **MRR**: 0.238
- **Abstention accuracy**: 100.0% | **False answer rate**: 0.0% | **False-abstain rate**: 71.4%

## Frozen M6 80-Question Subset

- **Hit@5 / Hit@10**: 70.8% / 100.0% | **MRR**: 0.677 | **Comp Recall**: 67.7%
- **Abstention accuracy**: 100.0% | **False-abstain**: 29.2% | **Answer coverage**: 23.5%

## Single-Part vs Multi-Part Split

| Slice | Count | Hit@5 | Hit@10 | MRR | Comp Recall | Abstention Acc | False Abstain | Median ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Single-part | 48 | 55.6% | 100.0% | 0.519 | 55.6% | 95.2% | 44.4% | 123.4 |
| Multi-part | 77 | 80.5% | 100.0% | 0.751 | 77.5% | 0.0% | 19.5% | 112.3 |

## Breakdown by Question Type

| Type | Count | Hit@5 | Hit@10 | MRR | Comp Recall | Ans Coverage | Abstention Acc |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `adversarial_boilerplate_trap` | 1 | — | — | — | — | — | 100.0% |
| `adversarial_entity_trap` | 1 | 100.0% | 100.0% | 1.000 | 100.0% | 0.0% | — |
| `adversarial_false_premise` | 3 | — | — | — | — | — | 66.7% |
| `adversarial_false_support` | 4 | 100.0% | 100.0% | 0.875 | 100.0% | 0.0% | — |
| `adversarial_misleading` | 1 | 100.0% | 100.0% | 1.000 | 100.0% | 0.0% | — |
| `combined_clauses` | 1 | 100.0% | 100.0% | 0.500 | 100.0% | 0.0% | — |
| `comparison` | 1 | 100.0% | 100.0% | 1.000 | 100.0% | 0.0% | — |
| `conditional` | 4 | 100.0% | 100.0% | 0.875 | 100.0% | 0.0% | — |
| `contradictory` | 6 | 100.0% | 100.0% | 1.000 | 94.4% | 0.0% | — |
| `cross_boundary` | 5 | 80.0% | 100.0% | 0.800 | 80.0% | 0.0% | — |
| `enumerated` | 1 | 0.0% | 100.0% | 0.000 | 0.0% | 0.0% | — |
| `lookup` | 16 | 31.2% | 100.0% | 0.281 | 31.2% | 0.0% | — |
| `missing_component` | 15 | 73.3% | 100.0% | 0.733 | 70.0% | 43.9% | — |
| `multi-page` | 3 | 33.3% | 100.0% | 0.167 | 33.3% | 0.0% | — |
| `multi_doc` | 9 | 88.9% | 100.0% | 0.889 | 72.2% | 0.0% | — |
| `multi_part` | 11 | 81.8% | 100.0% | 0.727 | 81.8% | 0.0% | — |
| `single_part` | 7 | 85.7% | 100.0% | 0.857 | 85.7% | 0.0% | — |
| `table` | 6 | 50.0% | 100.0% | 0.389 | 50.0% | 0.0% | — |
| `two_part` | 13 | 92.3% | 100.0% | 0.846 | 92.3% | 0.0% | — |
| `unanswerable` | 17 | — | — | — | — | — | 100.0% |

## Breakdown by Document Format

| Format | Count | Hit@5 | Hit@10 | MRR | Comp Recall | Ans Coverage |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `docx` | 5 | 100.0% | 100.0% | 1.000 | 100.0% | 20.0% |
| `multi_format` | 11 | 70.0% | 100.0% | 0.700 | 56.7% | 15.9% |
| `pdf` | 76 | 67.7% | 100.0% | 0.653 | 66.1% | 23.0% |
| `pdf_table` | 10 | 87.5% | 100.0% | 0.542 | 87.5% | 10.0% |
| `pptx` | 5 | 100.0% | 100.0% | 1.000 | 100.0% | 0.0% |
| `scanned_pdf` | 6 | 100.0% | 100.0% | 0.875 | 100.0% | 33.3% |
| `txt` | 6 | 100.0% | 100.0% | 0.900 | 100.0% | 22.2% |
| `xlsx` | 6 | 50.0% | 100.0% | 0.500 | 50.0% | 25.0% |

## Stage Latency & Tokens

| Stage | p50 (ms) | p95 (ms) | Max (ms) | Prompt Tokens | Completion Tokens |
| --- | ---: | ---: | ---: | ---: | ---: |
| `total` | 115.1 | 394.8 | 9904.9 | 118991 | 1170 |
| `decompose` | 0.3 | 0.5 | 1.4 | 0 | 0 |
| `retrieval` | 110.8 | 389.9 | 9903.3 | 2756 | 0 |
| `rerank` | 101.8 | 363.2 | 9902.6 | 0 | 0 |
| `generation` | 0.0 | 0.0 | 0.1 | 116235 | 1170 |
| `verification` | 0.0 | 0.0 | 0.0 | 0 | 0 |

## Commercial Pricing Projections (Estimated from Measured Tokens Only)

| Reference Model (`backend/prices.json`) | Projected Total (USD) | Projected Mean / Query (USD) |
| --- | ---: | ---: |
| `gpt-4o-mini` | $0.018137 | $0.000145 |
| `gemini-4-flash` | $0.018137 | $0.000145 |
| `claude-3-5-haiku-latest` | $0.097668 | $0.000781 |
