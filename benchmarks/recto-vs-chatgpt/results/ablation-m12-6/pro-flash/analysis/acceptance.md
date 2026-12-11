# M12 acceptance targets — live run

Run: `benchmarks/recto-vs-chatgpt/results/ablation-m12-6/pro-flash`

| Target | Required | Measured | Verdict |
| --- | --- | ---: | --- |
| Factual accuracy on answerable questions | >= 90% | 37.5% | FAIL |
| Supported claim rate | >= 95% | 38.6% | FAIL |
| Citation validity | >= 100% | 100.0% | PASS |
| Entailment (supported / non-error claims) | >= 95% | 38.6% | FAIL |
| Abstention accuracy | >= 90% | 100.0% | PASS |
| False support | <= 2% | 29.4% | FAIL |
| Verifier failures | <= 2% | 0.0% | PASS |
| Median latency (s) | <= 15 | 22.2 | FAIL |
| p95 latency (s) | <= 35 | 51.2 | FAIL |
| Ingestion | 10/10 ready | 10/10 | PASS |

- Graded rows: 10 (10 answers recorded)
- Claims: 44 total, 17 supported, 24 unsupported, 0 error
- Citation markers: 51 in answers, 100.0% matched a rendered citation
- Supported claims inside answers that factual grading marked wrong: 5
- Unanswerable questions: 2

Not measured means the run did not record the data. It is not a pass.
