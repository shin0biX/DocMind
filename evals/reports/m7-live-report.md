# Recto Evaluation Report (M7)

- **Mode**: `offline (local + opencode-go+lexical)`
- **Questions**: 60 (52 answerable/partial, 8 unanswerable, 4 partial-gold)
- **Decomposition precision / recall**: 98.3% / 100.0%
- **Component retrieval recall**: 99.0%
- **Retrieval Hit@5 / Hit@10 / MRR**: 100.0% / 100.0% / 0.914
- **Answer coverage**: 93.3%
- **Abstention accuracy / False answer rate**: 75.0% / 25.0%
- **False-abstain rate**: 0.0%
- **Partial-answer accuracy**: 100.0%
- **Fully grounded response accuracy**: 76.7% (recall 70.8%, false fully grounded: 0)
- **Citation validity / Citation precision**: 100.0% / 88.4%
- **Supported-claim rate / False-support claim rate**: 91.8% / 4.1%
- **Median latency**: 15298.8 ms (p95: 26813.6 ms, max: 46670.5 ms)
- **Mean observed cost per query**: $0.000000 | **Cost statuses**: `{'known_free_tier': 60}`
- **Retries / Stage failures**: 0 / 0
- **Runtime environment**: reranker=`none` (`lexical`, model=`none`, rev=`None`), OCR=`tesseract`, RSS peak=`714.61 MB`, temp=`0.0`
- **Independent Claim Set (`evals/claims.jsonl`, 76 cases, `hybrid`)**: accuracy 93.4% | false support 0.0% | false reject 1.3% | cost $0.000000

![Recto Evaluation Chart](m7-live-report.png)

## Frozen Baseline Subset (M1 30 Questions)

- **Hit@5 / Hit@10**: 100.0% / 100.0% | **MRR**: 0.911
- **Abstention accuracy**: 100.0% | **False answer rate**: 0.0% | **False-abstain rate**: 0.0%

## Frozen M6 80-Question Subset

- **Hit@5 / Hit@10**: 100.0% / 100.0% | **MRR**: 0.926 | **Comp Recall**: 98.7%
- **Abstention accuracy**: 100.0% | **False-abstain**: 0.0% | **Answer coverage**: 95.2%

## Single-Part vs Multi-Part Split

| Slice | Count | Hit@5 | Hit@10 | MRR | Comp Recall | Abstention Acc | False Abstain | Median ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Single-part | 20 | 100.0% | 100.0% | 0.958 | 100.0% | 75.0% | 0.0% | 9038.6 |
| Multi-part | 40 | 100.0% | 100.0% | 0.901 | 98.8% | 0.0% | 0.0% | 16332.6 |

## Breakdown by Question Type

| Type | Count | Hit@5 | Hit@10 | MRR | Comp Recall | Ans Coverage | Abstention Acc |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `adversarial_boilerplate_trap` | 1 | — | — | — | — | — | 0.0% |
| `adversarial_entity_trap` | 1 | 100.0% | 100.0% | 0.333 | 100.0% | 100.0% | — |
| `adversarial_false_premise` | 3 | — | — | — | — | — | 66.7% |
| `adversarial_false_support` | 4 | 100.0% | 100.0% | 0.875 | 100.0% | 100.0% | — |
| `adversarial_misleading` | 1 | 100.0% | 100.0% | 1.000 | 100.0% | 100.0% | — |
| `combined_clauses` | 1 | 100.0% | 100.0% | 0.500 | 100.0% | 100.0% | — |
| `comparison` | 1 | 100.0% | 100.0% | 1.000 | 100.0% | 100.0% | — |
| `conditional` | 4 | 100.0% | 100.0% | 0.875 | 100.0% | 100.0% | — |
| `contradictory` | 4 | 100.0% | 100.0% | 0.875 | 100.0% | 100.0% | — |
| `cross_boundary` | 4 | 100.0% | 100.0% | 0.875 | 100.0% | 87.5% | — |
| `enumerated` | 1 | 100.0% | 100.0% | 1.000 | 100.0% | 100.0% | — |
| `lookup` | 4 | 100.0% | 100.0% | 1.000 | 100.0% | 100.0% | — |
| `missing_component` | 4 | 100.0% | 100.0% | 1.000 | 100.0% | 100.0% | — |
| `multi-page` | 3 | 100.0% | 100.0% | 0.733 | 100.0% | 100.0% | — |
| `multi_doc` | 4 | 100.0% | 100.0% | 1.000 | 87.5% | 75.0% | — |
| `multi_part` | 4 | 100.0% | 100.0% | 0.875 | 100.0% | 100.0% | — |
| `single_part` | 4 | 100.0% | 100.0% | 1.000 | 100.0% | 100.0% | — |
| `table` | 4 | 100.0% | 100.0% | 1.000 | 100.0% | 100.0% | — |
| `two_part` | 4 | 100.0% | 100.0% | 1.000 | 100.0% | 87.5% | — |
| `unanswerable` | 4 | — | — | — | — | — | 100.0% |

## Breakdown by Document Format

| Format | Count | Hit@5 | Hit@10 | MRR | Comp Recall | Ans Coverage |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `docx` | 5 | 100.0% | 100.0% | 1.000 | 100.0% | 100.0% |
| `multi_format` | 3 | 100.0% | 100.0% | 1.000 | 83.3% | 83.3% |
| `pdf` | 39 | 100.0% | 100.0% | 0.932 | 100.0% | 96.2% |
| `pdf_table` | 5 | 100.0% | 100.0% | 0.444 | 100.0% | 60.0% |
| `pptx` | 2 | 100.0% | 100.0% | 1.000 | 100.0% | 100.0% |
| `scanned_pdf` | 1 | 100.0% | 100.0% | 1.000 | 100.0% | 100.0% |
| `txt` | 4 | 100.0% | 100.0% | 0.875 | 100.0% | 100.0% |
| `xlsx` | 1 | 100.0% | 100.0% | 1.000 | 100.0% | 100.0% |

## Stage Latency & Tokens

| Stage | p50 (ms) | p95 (ms) | Max (ms) | Prompt Tokens | Completion Tokens |
| --- | ---: | ---: | ---: | ---: | ---: |
| `total` | 15257.9 | 26813.6 | 46670.5 | 119541 | 9499 |
| `decompose` | 0.8 | 1.3 | 1.4 | 0 | 0 |
| `retrieval` | 27.3 | 137.6 | 193.5 | 1275 | 0 |
| `rerank` | 11.5 | 115.8 | 155.6 | 0 | 0 |
| `generation` | 12071.3 | 22463.9 | 38527.9 | 67009 | 4958 |
| `verification` | 2310.8 | 8649.8 | 11372.7 | 51257 | 4541 |

## Commercial Pricing Projections (Estimated from Measured Tokens Only)

| Reference Model (`backend/prices.json`) | Projected Total (USD) | Projected Mean / Query (USD) |
| --- | ---: | ---: |
| `gpt-4o-mini` | $0.023439 | $0.000391 |
| `gemini-4-flash` | $0.023439 | $0.000391 |
| `claude-3-5-haiku-latest` | $0.132609 | $0.002210 |
