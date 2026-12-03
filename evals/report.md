# DocMind Evaluation Report

- **Mode**: `offline (local + fake)`
- **Questions**: 30 (21 answerable, 9 unanswerable)
- **Retrieval Hit@5**: 90.5%
- **Retrieval MRR**: 0.803
- **Citation validity rate**: 100.0%
- **Supported-claim rate**: 100.0%
- **Abstention accuracy**: 55.6%
- **False-abstain rate**: 0.0%
- **Median latency**: 23.4 ms
- **Mean cost per query**: $0.000000

![DocMind Evaluation Chart](report.png)

## Breakdown by Question Type

| Type | Count | Hit@5 | MRR | Abstention Acc |
| --- | ---: | ---: | ---: | ---: |
| `lookup` | 16 | 87.5% | 0.773 | — |
| `multi-page` | 3 | 100.0% | 0.833 | — |
| `table` | 2 | 100.0% | 1.000 | — |
| `unanswerable` | 9 | — | — | 55.6% |
