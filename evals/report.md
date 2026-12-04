# DocMind Evaluation Report

- **Mode**: `offline (local + fake)`
- **Questions**: 30 (21 answerable, 9 unanswerable)
- **Retrieval Hit@5**: 81.0%
- **Retrieval MRR**: 0.783
- **Citation validity rate**: 100.0%
- **Supported-claim rate**: 100.0%
- **Abstention accuracy**: 66.7%
- **False-abstain rate**: 0.0%
- **Median latency**: 4.7 ms
- **Mean cost per query**: $0.000000

![DocMind Evaluation Chart](report.png)

## Breakdown by Question Type

| Type | Count | Hit@5 | MRR | Abstention Acc |
| --- | ---: | ---: | ---: | ---: |
| `lookup` | 16 | 81.2% | 0.778 | — |
| `multi-page` | 3 | 66.7% | 0.667 | — |
| `table` | 2 | 100.0% | 1.000 | — |
| `unanswerable` | 9 | — | — | 66.7% |
