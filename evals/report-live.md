# Recto Evaluation Report (M6)

- **Mode**: `offline (local + opencode-go)`
- **Questions**: 24 (22 answerable/partial, 2 unanswerable, 2 partial-gold)
- **Decomposition precision / recall**: 100.0% / 100.0%
- **Component retrieval recall**: 97.7%
- **Retrieval Hit@5 / MRR**: 100.0% / 0.895
- **Answer coverage**: 91.7%
- **Abstention accuracy / False answer rate**: 100.0% / 0.0%
- **False-abstain rate**: 0.0%
- **Partial-answer accuracy**: 100.0%
- **Fully grounded response accuracy**: 75.0% (false fully grounded: 0)
- **Citation validity rate**: 100.0%
- **Supported-claim rate**: 88.5%
- **Median latency**: 15524.8 ms
- **Mean cost per query**: $0.000000 (verify: $0.000000, decompose: $0.000000)
- **Independent Claim Set (`evals/claims.jsonl`, 61 cases, `hybrid`)**: accuracy 93.4% | false support 0.0% | false reject 0.0%

![Recto Evaluation Chart](report-live.png)

## Frozen Baseline Subset (M1 30 Questions)

- **Hit@5**: 100.0% | **MRR**: 0.867
- **Abstention accuracy**: 100.0% | **False answer rate**: 0.0% | **False-abstain rate**: 0.0%

## Breakdown by Question Type

| Type | Count | Hit@5 | MRR | Comp Recall | Ans Coverage | Abstention Acc |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `conditional` | 2 | 100.0% | 0.750 | 100.0% | 100.0% | — |
| `contradictory` | 2 | 100.0% | 0.750 | 100.0% | 100.0% | — |
| `cross_boundary` | 2 | 100.0% | 1.000 | 100.0% | 75.0% | — |
| `lookup` | 2 | 100.0% | 1.000 | 100.0% | 100.0% | — |
| `missing_component` | 2 | 100.0% | 1.000 | 100.0% | 100.0% | — |
| `multi-page` | 2 | 100.0% | 0.600 | 100.0% | 100.0% | — |
| `multi_doc` | 2 | 100.0% | 1.000 | 75.0% | 75.0% | — |
| `multi_part` | 2 | 100.0% | 0.750 | 100.0% | 50.0% | — |
| `single_part` | 2 | 100.0% | 1.000 | 100.0% | 100.0% | — |
| `table` | 2 | 100.0% | 1.000 | 100.0% | 100.0% | — |
| `two_part` | 2 | 100.0% | 1.000 | 100.0% | 100.0% | — |
| `unanswerable` | 2 | — | — | — | — | 100.0% |
