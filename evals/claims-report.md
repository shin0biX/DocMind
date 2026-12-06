# Recto claim-verification report

Per-claim verdicts against the labelled set in `evals/claims.jsonl`.
`false support` counts claims the verifier passed that the labels say are not
fully supported — the failure the product promise cannot tolerate.

| Mode | Cases | Accuracy | False support | False reject | Error | Calls | Wall |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `lexical` | 44 | 54.5% | 31.8% | 2.3% | 0 | 0 | 2 ms |
| `hybrid` | 44 | 93.2% | 0.0% | 0.0% | 0 | 3 | 17598 ms |

## `lexical` by category

| Category | Cases | Accuracy | False support |
| --- | ---: | ---: | ---: |
| `absent` | 4 | 100.0% | 0 |
| `contradiction` | 4 | 25.0% | 3 |
| `date_mismatch` | 4 | 75.0% | 0 |
| `entity_swap` | 6 | 16.7% | 4 |
| `negation` | 6 | 0.0% | 4 |
| `number_mismatch` | 6 | 100.0% | 0 |
| `partial` | 6 | 33.3% | 3 |
| `supported_paraphrase` | 8 | 87.5% | 0 |

<details><summary>Mismatches</summary>

- `p07` (supported_paraphrase): gold `supported`, got `partial` — no reason
- `n01` (negation): gold `unsupported`, got `supported` — no reason
- `n02` (negation): gold `unsupported`, got `supported` — no reason
- `n03` (negation): gold `unsupported`, got `supported` — no reason
- `n04` (negation): gold `unsupported`, got `supported` — no reason
- `n05` (negation): gold `unsupported`, got `partial` — no reason
- `n06` (negation): gold `unsupported`, got `partial` — no reason
- `e01` (entity_swap): gold `unsupported`, got `supported` — no reason
- `e02` (entity_swap): gold `unsupported`, got `supported` — no reason
- `e03` (entity_swap): gold `unsupported`, got `supported` — no reason
- `e04` (entity_swap): gold `unsupported`, got `supported` — no reason
- `e05` (entity_swap): gold `unsupported`, got `partial` — no reason
- `d01` (date_mismatch): gold `unsupported`, got `partial` — no reason
- `c01` (contradiction): gold `unsupported`, got `supported` — no reason
- `c02` (contradiction): gold `unsupported`, got `supported` — no reason
- `c03` (contradiction): gold `unsupported`, got `supported` — no reason
- `x01` (partial): gold `partial`, got `supported` — no reason
- `x03` (partial): gold `partial`, got `supported` — no reason
- `x05` (partial): gold `partial`, got `unsupported` — no reason
- `x06` (partial): gold `partial`, got `supported` — no reason

</details>


## `hybrid` by category

| Category | Cases | Accuracy | False support |
| --- | ---: | ---: | ---: |
| `absent` | 4 | 100.0% | 0 |
| `contradiction` | 4 | 75.0% | 0 |
| `date_mismatch` | 4 | 100.0% | 0 |
| `entity_swap` | 6 | 83.3% | 0 |
| `negation` | 6 | 100.0% | 0 |
| `number_mismatch` | 6 | 100.0% | 0 |
| `partial` | 6 | 83.3% | 0 |
| `supported_paraphrase` | 8 | 100.0% | 0 |

- Verifier model: `iceman-contributor-free` (hybrid)
- Calls: 3, prompt tokens: 2816, completion tokens: 981
- Cost: $0.000000 for 44 claims
- Verifier latency: 17574 ms total (5858 ms per call)
- Failures (timeout/error/malformed): 0

<details><summary>Mismatches</summary>

- `e04` (entity_swap): gold `unsupported`, got `partial` — Cap amount matches, but per contract year not per employee.
- `c02` (contradiction): gold `unsupported`, got `partial` — Auto-renews, but for 12 months not 24 months.
- `x01` (partial): gold `partial`, got `unsupported` — Evidence excludes indirect or consequential loss, contradicting claim.

</details>

