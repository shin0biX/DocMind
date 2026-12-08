# M12.2 — Controlled ablations and configuration selection

_2026-12-08 · frozen M12 corpus (10 documents, 329 chunks) and 35 frozen questions_

## Harness

`benchmarks/recto-vs-chatgpt/scripts/ablate_retrieval.py`

- parses and chunks the frozen corpus with **the application's own** parsers and
  chunker, so chunks match what Recto indexed;
- gold relevance comes from the frozen key: a chunk is relevant when it is from the
  named file and contains the key's quoted evidence (all 35 questions located; no
  question was dropped);
- one variable changes per configuration; latency is the per-query retrieval time only.

Models loaded from the local cache: `sentence-transformers/all-MiniLM-L6-v2` (384-d,
semantic) and `cross-encoder/ms-marco-MiniLM-L-6-v2` (rerank). Both were fetched for
this measurement and are not bundled in the repository.

## Results

| Config | Hit@5 | Hit@12 | MRR@12 | median ms | p95 ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| hybrid semantic + cross-encoder rerank | **74.3%** | 80.0% | **0.600** | 171.3 | 181.0 |
| lexical only (BM25) | 65.7% | **88.6%** | 0.567 | 3.5 | 4.5 |
| hybrid semantic, lexical×2 | 71.4% | 82.9% | 0.529 | 0.02 | 0.02 |
| hybrid semantic (equal weight) | 71.4% | 82.9% | 0.504 | 0.02 | 0.02 |
| hybrid hash, lexical×2 | **77.1%** | 77.1% | 0.482 | 0.02 | 0.02 |
| hybrid hash (equal weight) | 71.4% | 77.1% | 0.421 | 0.02 | 0.02 |
| semantic vectors only | 60.0% | 77.1% | 0.421 | 5.8 | 6.9 |
| hash vectors only | 54.3% | 65.7% | 0.314 | 0.6 | 0.9 |
| hybrid hash + MMR (λ 0.7) | **37.1%** | 65.7% | 0.252 | 0.7 | 0.8 |

Retrieval-only timings; embedding generation is a one-off ingest cost per chunk.

## What the measurements say

1. **MMR was the single largest retrieval regression.** The production setting
   (`reranker=none`) re-ordered the fused pool with MMR λ 0.7 to `rerank_top_n`. On this
   corpus that dropped Hit@5 from 71.4% to **37.1%** and MRR from 0.421 to 0.252: a
   question's evidence usually spans near-duplicate chunks (an income statement table
   and its narrative restatement), and the diversity penalty pushed the second one out
   of the top five.
2. **Lexical retrieval is strong here, and hash "semantic" vectors are a weak duplicate
   of it.** Lexical alone beats every hash-vector configuration on MRR. Fusing hash
   vectors with equal weight *lowered* MRR (0.421 vs 0.567); weighting lexical 2×
   recovered Hit@5 (77.1%) but still trailed lexical on MRR.
3. **Genuine semantic embeddings add recall, not necessarily rank.** Semantic vectors
   alone (MRR 0.421) beat hash vectors (0.314). Fused with lexical they reach 82.9%
   Hit@12, the same as lexical×2 — the gain is in candidates, not ordering.
4. **A cross-encoder earns its latency when it is used.** Semantic hybrid + rerank has
   the best MRR (0.600) and best Hit@5 (74.3%) at ~171 ms per query. It did not improve
   Hit@12 because it only re-orders a 20-candidate pool; retrieval breadth must stay
   wider than the rerank window.
5. **Identifier and tabular questions are the residual gap.** Even the best configuration
   misses ~20–26% of questions at 5. That is why exact-identifier retrieval was added
   independently of ranking choice.

## Selection

Applied to production (default configuration):

| Decision | Setting | Evidence |
| --- | --- | --- |
| Stop MMR re-ordering by default | `MMR_ENABLED=false` | Hit@5 37.1% → 71.4% (hash hybrid) |
| Weight lexical above local hash vectors | `LEXICAL_FUSION_WEIGHT=2.0` | Hit@5 71.4% → 77.1%, MRR 0.421 → 0.482 |
| Keep hybrid retrieval | unchanged | lexical alone has better MRR but 8.6 pts lower Hit@5 than semantic hybrid |
| Add exact-identifier retrieval | new, additive | Q01/Q13/Q18/Q27 failure analysis |
| Keep `RERANKER=none` as the safe default | unchanged | rerank wins on quality but needs a cached model and changes abstention calibration; enabling it is now a documented option, not a default |

Deliberately **not** applied:

- **Semantic embeddings as the default.** They are better, but require a hosted provider
  or a packaged model. The local provider must stay usable offline; when
  `OPENAI_API_KEY`/`GEMINI_API_KEY` is configured, `EMBEDDING_PROVIDER=openai|gemini`
  now has measured evidence behind it (MRR +0.08 over hash on hybrid).
- **Cross-encoder as the default.** It is the best-ranked configuration, but the M7
  evaluation found `RERANK_MIN_SCORE=0.0` causing 26% false abstention on short tabular
  chunks. Enabling it without re-tuning that floor would trade one failure for another.
  The M7 caveat is recorded in `STATUS.md` and unchanged here.
- **A generation-model change.** No controlled generation ablation was run (see
  `docs/m12-4-validation.md`): running one requires a rebuilt live deployment and a
  metered provider, and reporting a model comparison without that harness would be a
  guess. The pipeline fixes do not depend on the model choice.
