# Recto claim-verification report

Per-claim verdicts against the labelled set in `evals/claims.jsonl`.
`false support` counts claims the verifier passed that the labels say are not
fully supported — the failure the product promise cannot tolerate.

| Mode | Cases | Accuracy | False support | False reject | Error | Calls | Wall |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `lexical` | 61 | 54.1% | 32.8% | 3.3% | 0 | 0 | 3 ms |
| `hybrid` | 61 | 93.4% | 0.0% | 0.0% | 0 | 4 | 21568 ms |

## `lexical` by category

| Category | Cases | Accuracy | False support |
| --- | ---: | ---: | ---: |
| `absent` | 6 | 100.0% | 0 |
| `contradiction` | 7 | 28.6% | 4 |
| `date_mismatch` | 6 | 66.7% | 1 |
| `entity_swap` | 8 | 12.5% | 6 |
| `negation` | 8 | 0.0% | 6 |
| `number_mismatch` | 8 | 100.0% | 0 |
| `partial` | 8 | 50.0% | 3 |
| `supported_paraphrase` | 10 | 80.0% | 0 |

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
- `p09` (supported_paraphrase): gold `supported`, got `partial` — no reason
- `n07` (negation): gold `unsupported`, got `supported` — no reason
- `n08` (negation): gold `unsupported`, got `supported` — no reason
- `e07` (entity_swap): gold `unsupported`, got `supported` — no reason
- `e08` (entity_swap): gold `unsupported`, got `supported` — no reason
- `d06` (date_mismatch): gold `unsupported`, got `supported` — no reason
- `c05` (contradiction): gold `unsupported`, got `supported` — no reason
- `c06` (contradiction): gold `unsupported`, got `partial` — no reason

</details>


## `hybrid` by category

| Category | Cases | Accuracy | False support |
| --- | ---: | ---: | ---: |
| `absent` | 6 | 100.0% | 0 |
| `contradiction` | 7 | 85.7% | 0 |
| `date_mismatch` | 6 | 100.0% | 0 |
| `entity_swap` | 8 | 75.0% | 0 |
| `negation` | 8 | 100.0% | 0 |
| `number_mismatch` | 8 | 100.0% | 0 |
| `partial` | 8 | 87.5% | 0 |
| `supported_paraphrase` | 10 | 100.0% | 0 |

- Verifier model: `iceman-contributor-free` (hybrid)
- Calls: 4, prompt tokens: 3987, completion tokens: 1342
- Cost: $0.000000 for 61 claims
- Verifier latency: 21531 ms total (5383 ms per call)
- Failures (timeout/error/malformed): 0

<details><summary>Mismatches</summary>

- `e04` (entity_swap): gold `unsupported`, got `partial` — Cap amount supported; 'per employee' not stated.
- `c02` (contradiction): gold `unsupported`, got `partial` — Automatic renewal supported; term is 12 months, not 24.
- `x01` (partial): gold `partial`, got `unsupported` — Cap supported, but evidence excludes indirect loss.
- `e07` (entity_swap): gold `unsupported`, got `partial` — Uptime/acknowledgement supported; notifying party is swapped.

</details>

