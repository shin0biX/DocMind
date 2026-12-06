# Recto Evaluation Report (M6)

- **Mode**: `offline (local + fake)`
- **Questions**: 80 (65 answerable/partial, 15 unanswerable, 10 partial-gold)
- **Decomposition precision / recall**: 100.0% / 99.4%
- **Component retrieval recall**: 99.2%
- **Retrieval Hit@5 / MRR**: 96.9% / 0.890
- **Answer coverage**: 22.3%
- **Abstention accuracy / False answer rate**: 93.3% / 6.7%
- **False-abstain rate**: 0.0%
- **Partial-answer accuracy**: 0.0%
- **Fully grounded response accuracy**: 31.2% (false fully grounded: 0)
- **Citation validity rate**: 100.0%
- **Supported-claim rate**: 0.0%
- **Median latency**: 35.5 ms
- **Mean cost per query**: $0.000000 (verify: $0.000000, decompose: $0.000000)
- **Independent Claim Set (`evals/claims.jsonl`, 61 cases, `lexical`)**: accuracy 54.1% | false support 32.8% | false reject 3.3%

![Recto Evaluation Chart](report.png)

## Frozen Baseline Subset (M1 30 Questions)

- **Hit@5**: 90.5% | **MRR**: 0.810
- **Abstention accuracy**: 88.9% | **False answer rate**: 11.1% | **False-abstain rate**: 0.0%

## Breakdown by Question Type

| Type | Count | Hit@5 | MRR | Comp Recall | Ans Coverage | Abstention Acc |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `conditional` | 2 | 100.0% | 0.750 | 100.0% | 0.0% | — |
| `contradictory` | 3 | 100.0% | 0.833 | 100.0% | 0.0% | — |
| `cross_boundary` | 4 | 100.0% | 0.875 | 100.0% | 0.0% | — |
| `lookup` | 16 | 87.5% | 0.801 | 100.0% | 0.0% | — |
| `missing_component` | 10 | 100.0% | 0.950 | 100.0% | 43.3% | — |
| `multi-page` | 3 | 100.0% | 0.733 | 100.0% | 0.0% | — |
| `multi_doc` | 6 | 100.0% | 1.000 | 91.7% | 0.0% | — |
| `multi_part` | 5 | 100.0% | 0.900 | 100.0% | 0.0% | — |
| `single_part` | 6 | 100.0% | 1.000 | 100.0% | 0.0% | — |
| `table` | 2 | 100.0% | 1.000 | 100.0% | 0.0% | — |
| `two_part` | 8 | 100.0% | 0.917 | 100.0% | 0.0% | — |
| `unanswerable` | 15 | — | — | — | — | 93.3% |
