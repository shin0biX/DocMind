# M12 acceptance targets — live run

Run: `benchmarks/recto-vs-chatgpt/results/recovery/m12-5-live-v2`

| Target | Required | Measured | Verdict |
| --- | --- | ---: | --- |
| Factual accuracy on answerable questions | >= 90% | 40.0% | FAIL |
| Supported claim rate | >= 95% | 54.1% | FAIL |
| Citation validity | >= 100% | 100.0% | PASS |
| Entailment (supported / non-error claims) | >= 95% | 54.1% | FAIL |
| Abstention accuracy | >= 90% | 100.0% | PASS |
| False support | <= 2% | 34.4% | FAIL |
| Verifier failures | <= 2% | 0.0% | PASS |
| Median latency (s) | <= 15 | 28.3 | FAIL |
| p95 latency (s) | <= 35 | 54.6 | FAIL |
| Ingestion | 10/10 ready | 10/10 | PASS |

- Graded rows: 70 (70 answers recorded)
- Claims: 172 total, 93 supported, 73 unsupported, 0 error
- Citation markers: 301 in answers, 100.0% matched a rendered citation
- Supported claims inside answers that factual grading marked wrong: 32
- Unanswerable questions: 10

Not measured means the run did not record the data. It is not a pass.
