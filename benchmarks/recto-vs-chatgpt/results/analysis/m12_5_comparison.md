# Live before/after comparison

| Metric | Original M12 run | M12.5 live run |
| --- | ---: | ---: |
| Answerable questions | 60 | 60 |
| Factual accuracy | 50.0% | 40.0% |
| Correct answers | 30 | 24 |
| System-flagged abstentions | 5 | 0 |
| Correct abstentions (graded) | 10 | 10 |
| False abstentions | 5 | 0 |
| False answers on unanswerable | 0 | 0 |
| Abstention accuracy | 100.0% | 100.0% |
| Supported claim rate | 27.7% | 54.1% |
| Verifier error claim rate | 30.4% | 0.0% |
| Citation recall (gold sources) | n/a | 26.5% |
| Total claims | 833 | 172 |
| Median latency (ms) | 85779.6 | 28278.9 |
| p95 latency (ms) | 146724.1 | 54583.5 |
| Median time to first token (ms) | None | 25625.9 |
| Median wall time after first token (ms) | None | 2021.7 |
| Median stream window, first to last token (ms) | 58101.0 | 668.5 |
| Median verification (ms) | 18521.0 | 14.6 |
| Generation tokens | 590337 | 625374 |
| Cost (USD) | 0.0 | 0.0 |

- Original M12 run verdicts: `{"false_abstention": 5, "correct": 30, "partially_correct": 13, "incorrect": 11, "correct_abstention": 10, "error": 1}`
- M12.5 live run verdicts: `{"correct": 24, "partially_correct": 14, "incorrect": 22, "correct_abstention": 10}`

Retrieval/citation recall compares the cited (document, page) pairs against the
answer key's sources. Runs recorded before the harness stored source pages report
`n/a` rather than an estimate.
