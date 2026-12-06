# Recto — M7 Stage Cost & Latency Analysis

**Date:** 2026-12-07  
**Primary Dataset:** 60 stratified live end-to-end queries (`evals/reports/m7-live-report.md` / `.json`), paired with 125-question offline lexical (`evals/reports/m7-offline-report.json`) and 125-question offline CrossEncoder (`evals/reports/m7-offline-crossencoder.json`) benchmarks, plus the 76-case claim verifier suite (`evals/claims.jsonl`).  
**Live Stack:** `LLM_PROVIDER=opencode-go` (`iceman-contributor-free`, `temperature=0.0`), `EMBEDDING_PROVIDER=local` (`1536d`), `RERANKER=none` (`lexical`), `OCR=tesseract`.

---

## 1. Per-Stage Latency & Token Summary (60 Live Stratified Queries)

All timings were captured cleanly with zero retries and zero stage failures (`retries=0`, `failures=0`, peak RSS `714.61 MB`):

| Stage | p50 (ms) | p95 (ms) | Max (ms) | Prompt Tokens | Completion Tokens | Notes |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| `total` | 15,257.9 | 26,813.6 | 46,670.5 | 119,541 | 9,499 | All-60 raw `median_latency_ms`: 15,298.8 ms; 6 abstentions take <= 113.7 ms |
| `decompose` | 0.8 | 1.3 | 1.4 | 0 | 0 | `DECOMPOSE_MODE=auto` resolved all 60 queries deterministically |
| `retrieval` | 27.3 | 137.6 | 193.5 | 1,275 | 0 | Batched component local embeddings + hybrid RRF scoring |
| `rerank` (`lexical`) | 11.5 | 115.8 | 155.6 | 0 | 0 | Lexical + MMR (`blended_relevance_scores`, lambda `0.7`) |
| `generation` | 12,071.3 | 22,463.9 | 38,527.9 | 67,009 | 4,958 | Dominant bottleneck (~79% of median end-to-end latency) |
| `verification` | 2,310.8 | 8,649.8 | 11,372.7 | 51,257 | 4,541 | Hybrid gate + batched entailment (`<= 6` claims per fast-model call) |

### Local Reranker vs Lexical Timing (125 Offline Questions)

| Configuration | Rerank Model / Rev | Peak RSS (MB) | `retrieval` p50 / p95 (ms) | `rerank` p50 / p95 / Max (ms) | Total p50 / p95 (ms) |
| --- | --- | ---: | ---: | ---: | ---: |
| `local + fake + lexical` | `none` (`lexical`) | 717.25 | 17.3 / 147.2 | 8.4 / 138.0 / 151.1 | 20.9 / 148.7 |
| `local + fake + CrossEncoder` | `cross-encoder/ms-marco-MiniLM-L-6-v2` (`233902d`) | 923.27 | 110.8 / 389.9 | 101.8 / 363.2 / 9,902.6 | 115.1 / 394.8 |

Cross-encoder inference adds **~93 ms median** (+`262 ms` at p95) and **+206 MB RSS** compared to lexical reranking, with a one-time **9.9 s** cold model load on the first scored query. In a live pipeline, generation (`12.1 s` p50) and entailment verification (`2.3 s` p50) dominate CrossEncoder CPU scoring by two orders of magnitude.

### Claim Verifier Batch Cost (`evals/claims.jsonl`, 76 Independent Claims)

| Verifier Mode | Accuracy | False Support | False Reject | Model Calls | Total Latency | Observed Cost |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `lexical` (offline deterministic) | 51.3% | 32.9% | 4.0% | 0 | 4 ms | `$0.000000` |
| `hybrid` (`opencode-go` fast model) | 93.4% | 0.0% | 1.3% | 5 | 23,752 ms | `$0.000000` (`known_free_tier`) |

---

## 2. Measured Query Profiles (54 Non-Abstained + 6 Abstained Live Runs)

Across the 54 answered live runs (`+6` pre-LLM abstained fast-path queries), cost and latency scale cleanly by structural profile:

| Profile | n | Claims Med / Max | Total p50 / p95 / Max (ms) | `ret` / `rer` / `gen` / `ver` p50 (ms) | Mean Tokens (`embed` / `LLM prompt` / `LLM comp`) |
| --- | ---: | ---: | ---: | ---: | ---: |
| **Abstained fast-path** | 6 | 0 / 0 | 102.5 / 113.7 / 113.7 | `~` / `~` / 0.0 / 0.0 | `11.5` / `0.0` / `0.0` |
| **`simple`** (single-part, compact docs) | 12 | 1.0 / 3 | 9,546.8 / 15,980.3 / 16,511.3 | 2.3 / 0.7 / 6,979.3 / 2,204.1 | `10.5` / `929.2` / `70.2` |
| **`multi_part`** (2–5 components, <=6 claims) | 34 | 2.5 / 6 | 16,332.6 / 25,524.8 / 33,918.4 | 34.6 / 12.5 / 13,101.5 / 2,344.8 | `27.6` / `2,120.6` / `182.5` |
| **`long_context`** (single-part, dense manual/MSA) | 4 | 2.0 / 3 | 15,701.4 / 17,137.4 / 17,219.4 | 53.5 / 41.2 / 13,083.1 / 2,463.8 | `13.5` / `4,075.5` / `142.2` |
| **`multi_batch_verify`** (`>6` claims or dense multi-clause) | 4 | 9.0 / 11 | 26,372.8 / 44,382.4 / 46,670.5 | 92.8 / 72.0 / 17,821.4 / 8,310.9 | `22.2` / `4,678.8` / `470.5` |

### Key Bottlenecks Observed

1. **Sequential generation + verification dominates wall time:** For single-batch queries (`1–6` claims, `n=51`), `verification` has p50 `2,359.7 ms` (p95 `7,896.6 ms`). Once answers exceed the 6-claim batch size (`claims=[7, 11, 11]`, `n=3`), verification jumps to **7,972.0 ms** p50 (**11,372.7 ms** max) because entailment runs batches sequentially and sends large per-citation windows (`verification_prompt` reached `5,892` tokens, max `tot` `9,004` prompt / `695` completion).
2. **Pre-LLM abstention eliminates 99%+ of latency and spend:** All 6 retrieval-gate abstentions returned `NOT FOUND IN THIS DOCUMENT` in **6.3–113.7 ms** (p50 `102.5 ms`) with **zero** generation or verification tokens.
3. **`DECOMPOSE_MODE=auto` avoids decomposition tax:** Zero `decompose_prompt`/`decompose_completion` tokens were spent across all 60 live queries (p95 `1.3 ms`), while preserving `98.3% / 100.0%` decomposition precision / recall.
4. **Verification rivals generation on prompt tokens:** Across all 60 queries, verification consumed **51,257 prompt + 4,541 completion tokens** (`43.4%` of all LLM prompt tokens and `47.8%` of all completion tokens vs generation's `67,009 / 4,958`). High-coverage answers pay nearly **1.8×** base generation prompt volume once verification is included.

---

## 3. Cost Accounting: Observed Free Tier vs Unknown Pricing vs Commercial Projections

### Pricing Status Distinction (`backend/app/services/budget.py`, `evals/run_evals.py`)

Recto separates free-tier rates (`0.0` explicitly configured in `backend/prices.json`), priced commercial models, and unpriced/unknown models (`None`):

- **Configured free tier (`iceman-contributor-free`):** Verified probe returned `price_for('iceman-contributor-free') == {'input': 0.0, 'output': 0.0}`, `compute_cost(..., 4000, 500) == 0.0`, `_pricing_status(...) == 'known_free_tier'`. All 60 live benchmark runs reported `cost_statuses = {'known_free_tier': 60}` and **$0.000000** observed spend.
- **Unknown-model probe (`gpt-5.4-unpriced-probe`):** Verified probe returned `price_for(...) == None`, `compute_cost(..., 4000, 500) == None`, `_pricing_status(...) == 'unknown'`. Unknown pricing is **never coerced to `$0.00`**: production renders `—` in the UI and leaves `cost_usd=NULL` in `usage_ledger`, while eval reports count such queries in `cost_status_counts["unknown"]` and `unknown_pricing_models`.
- **Paid-model probe (`gpt-4o-mini`):** Returned `compute_cost('gpt-4o-mini', 4000, 500) == 0.0009` USD and `_pricing_status('gpt-4o-mini') == 'known_paid'`.

### Projected Commercial Costs (Calculated from Measured 60-Query Token Totals)

All values below are **projected estimates** derived by applying `backend/prices.json` rates to exact observed token counts (`118,266` LLM prompt tokens, `9,499` LLM completion tokens; adding `1,275` query embedding tokens under `text-embedding-3-small` at `$0.02 / 1M` adds `$0.000025` across all 60 queries):

| Reference Model (`backend/prices.json`) | Input / Output ($ per 1M) | `simple` / Query | `multi_part` / Query | `long_context` / Query | `multi_batch_verify` / Query | 60-Q Mean / Query | 60-Q Total (LLM Only) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `iceman-contributor-free` (observed) | `$0.00 / $0.00` | `$0.000000` | `$0.000000` | `$0.000000` | `$0.000000` | `$0.000000` | `$0.000000` |
| `gpt-4o-mini` (projected) | `$0.15 / $0.60` | `$0.000182` | `$0.000428` | `$0.000697` | `$0.000984` | `$0.000391` | `$0.023439` |
| `gemini-4-flash` (projected) | `$0.15 / $0.60` | `$0.000182` | `$0.000428` | `$0.000697` | `$0.000984` | `$0.000391` | `$0.023439` |
| `claude-3-5-haiku-latest` (projected) | `$0.80 / $4.00` | `$0.001024` | `$0.002426` | `$0.003829` | `$0.005625` | `$0.002210` | `$0.132609` |
| `gpt-4o` (projected) | `$2.50 / $10.00` | `$0.003025` | `$0.007126` | `$0.011611` | `$0.016402` | `$0.006511` | `$0.390655` |
| `claude-sonnet-4-20250514` (projected) | `$3.00 / $15.00` | — | — | — | — | `$0.008288` | `$0.497283` |

### Budget Cap Headroom Implications

At the configured default daily spend caps (`GUEST_DAILY_COST_CAP_USD = $0.25`, `USER_DAILY_COST_CAP_USD = $2.00`):
- Under a Flash/Mini tier (`$0.15 / $0.60`), a guest cap (`$0.25`) funds roughly **~640 mean queries** (or `~254` heavy `multi_batch_verify` queries) before hitting `429 budget_exceeded`.
- Under a flagship model (`claude-sonnet-4-20250514` / `gpt-4o`), mean verified query cost rises to **`$0.0065–$0.0083`**, so a `$0.25` guest cap allows roughly **30–38 verified queries/day** unless `LLM_MODEL_FAST` (for entailment/decomposition) stays on a cheaper tier than `LLM_MODEL_CHAT`.
