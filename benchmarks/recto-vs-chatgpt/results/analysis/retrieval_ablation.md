# M12.2 — Retrieval ablations (frozen corpus, 35 questions)

- chunks indexed: `329`
- questions with gold evidence: `35`
- questions without a locatable gold chunk: `[]`

| Config | Hit@5 | Hit@12 | MRR@12 | median ms | p95 ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| hybrid_semantic_rerank | 74.3% | 80.0% | 0.600 | 171.25 | 181.01 |
| lexical | 65.7% | 88.6% | 0.567 | 3.54 | 4.53 |
| hybrid_semantic_lex2 | 71.4% | 82.9% | 0.529 | 0.01 | 0.01 |
| hybrid_semantic | 71.4% | 82.9% | 0.504 | 0.02 | 0.02 |
| hybrid_hash_lex2 | 77.1% | 77.1% | 0.482 | 0.01 | 0.01 |
| hybrid_hash | 71.4% | 77.1% | 0.421 | 0.02 | 0.02 |
| semantic_vector | 60.0% | 77.1% | 0.421 | 5.78 | 6.88 |
| hash_vector | 54.3% | 65.7% | 0.314 | 0.57 | 0.86 |
| hybrid_hash_mmr | 37.1% | 65.7% | 0.252 | 0.72 | 0.76 |
