# M12 — Recto Competitive Benchmark Execution Report

- **Commit:** `f36ac13` (`f36ac13082f3a1e9391fb935cda9fe36728bd4b2`)
- **Execution Window (UTC):** `2026-12-08T12:09:47.279490+00:00` -> `2026-12-08T13:51:26.649091+00:00`
- **Endpoint:** `https://localhost:58443` (Docker Compose + nginx TLS, `environment=production`)
- **Models / Pipeline:** `opencode-go` `iceman-contributor-free` (fallbacks: `glm-5.3-flash,deepseek-v4.1-flash`), fast/verify `iceman-contributor-free` (`verify_mode=hybrid`), embeddings `local` (`1536d`), reranker `none`
- **Frozen Dataset Verification:** `ALL_HASHES_OK = True` (10 corpus docs + 8 frozen artefacts; private answer key & ChatGPT outputs never accessed)

## 1. Ingestion Summary

- **Documents Uploaded / Ready / Failed:** `10` / `10` / `0`
- **Total Wall Time:** `25620.79 ms` | **Total Pages:** `100` | **Total Chunks:** `329` | **Total Extracted Chars:** `167185`

| # | Document | Format | Status | Pages | Chunks | Chars | Ingest Wall (ms) |
| ---: | --- | --- | --- | ---: | ---: | ---: | ---: |
| 1 | `FY2025_Annual_Report.pdf` | `pdf` | `ready` | 20 | 52 | 29518 | 17164.89 |
| 2 | `FY2026_Annual_Report.pdf` | `pdf` | `ready` | 20 | 50 | 23974 | 16080.42 |
| 3 | `Supplier_Agreement_Original_2023.pdf` | `pdf` | `ready` | 8 | 27 | 17333 | 9656.28 |
| 4 | `Supplier_Agreement_Revised_2026.docx` | `docx` | `ready` | 6 | 31 | 13849 | 6452.55 |
| 5 | `Procurement_and_Compliance_Policy.pdf` | `pdf` | `ready` | 8 | 29 | 17902 | 18305.49 |
| 6 | `Internal_Audit_Report_2026.pdf` | `pdf` | `ready` | 10 | 38 | 27609 | 24491.83 |
| 7 | `Product_Technical_Specifications.pdf` | `pdf` | `ready` | 8 | 40 | 16596 | 25524.56 |
| 8 | `Board_Meeting_Minutes_2026.docx` | `docx` | `ready` | 5 | 44 | 10767 | 19345.83 |
| 9 | `Q3_2026_Business_Review.pptx` | `pptx` | `ready` | 12 | 12 | 4341 | 20384.29 |
| 10 | `Financial_Statements_FY2026.xlsx` | `xlsx` | `ready` | 3 | 6 | 5296 | 21407.99 |

## 2. Arm 1 Summary — Shared Conversation (Primary)

- **Questions Completed:** `35 / 35` (`errors=0`, `timeouts=0`)
- **Answer Statuses (mutually exclusive, sum=35):** `supported (fully_grounded)=1`, `partial=20`, `unsupported=0`, `verification_failed=12`, `failed (decomposition timeout)=1`, `not_answerable=1` (`retrieval_abstained=1`), `error=0`
- **Claim-Level Verification Totals:** `total=534` (`supported=147`, `partial=7`, `unsupported=243`, `error=137`)
- **Wall Latency (ms):** Median (p50) `97884.2` | p95 `147130.59` | Max `174624.14` (Server median `97714.0` / p95 `147101.6`)
- **Stage Latency p50 / p95 (ms):** retrieval `2904.16 / 5775.02`, generation `59729.71 / 92098.07`, verification `16731.0 / 31494.9`
- **Tokens:** generation `341005 prompt / 24489 completion`, verification `127278 prompt / 5107 completion`, UsageLedger total delta (incl. rewrite/decompose) `583491`
- **Observed Cost (USD):** `0.0` (`unknown_pricing_questions=0`, models=`['iceman-contributor-free']`)

## 3. Arm 2 Summary — Fresh Conversation (Secondary)

- **Questions Completed:** `34 / 35` (`errors=1`, `timeouts=1`)
- **Answer Statuses (mutually exclusive, sum=35):** `supported (fully_grounded)=1`, `partial=15`, `unsupported=1`, `verification_failed=12`, `failed (decomposition timeout)=0`, `not_answerable=5` (`retrieval_abstained=4`), `error=1`
- **Claim-Level Verification Totals:** `total=296` (`supported=84`, `partial=8`, `unsupported=88`, `error=116`)
- **Wall Latency (ms):** Median (p50) `68578.01` | p95 `132239.09` | Max `171502.94` (Server median `67550.5` / p95 `122368.1`)
- **Stage Latency p50 / p95 (ms):** retrieval `3473.38 / 5384.11`, generation `52964.8 / 100290.46`, verification `15408.5 / 36391.85`
- **Tokens:** generation `210766 prompt / 14077 completion`, verification `102702 prompt / 2995 completion`, UsageLedger total delta (incl. rewrite/decompose) `330540`
- **Observed Cost (USD):** `partial_unknown` (`unknown_pricing_questions=1`, models=`['iceman-contributor-free']`)

## 4. Notable Runtime Observations (Factual, Non-Scoring)

- **Arm 1 (`shared_conversation`):** `35/35` SSE calls finished without HTTP/generation errors (`0` generation timeouts). `12/35` hit `VERIFY_TIMEOUT_SECONDS=20` or partial entailment failure (`verification_failed`, `137` claim `error` verdicts), and `Q18` hit the `25s` decomposition model timeout (`answer_status='failed'`, though fallback generation still emitted 13 supported / 4 unsupported claims).
- **Arm 2 (`fresh_conversation`):** `34/35` completed; `Q15` failed with `generation_timeout` after retry (`30s` first-token deadline, marked `unknown` for tokens/cost). `12/35` hit `verification_failed` (`116` claim `error` verdicts). Skipping multi-turn rewrite reduced median wall latency by ~30% (`97.9 s -> 68.6 s`) and `UsageLedger` token consumption by ~43% (`583,491 -> 330,540`).

## 5. Protocol Notes & Differences vs ChatGPT Plus

- Shared conversation matching: To match the completed ChatGPT Plus arm (all 35 questions in one shared conversation), Arm 1 submitted all 35 questions sequentially into a single Recto conversation_id.
- Sliding conversation memory window: Recto loads at most 8 prior messages (4 turns) per chat turn (app/routers/chat.py::MAX_HISTORY_MESSAGES / limit(8)) and calls rewrite_question() on subsequent turns; therefore the benchmark instruction + non-reliance notice was appended consistently to each prompt after a blank line ('Note: ...') rather than sent once at turn 0 where it would expire after Q04.
- Instruction wrapping compatibility: Because Recto has no separate API instructions field on ChatIn, appending the instruction after 'Note: ' avoided Recto's _REQUEST_START_RE decomposition splitting on imperative verbs for 30/35 questions while keeping 100% of raw question wording unmodified; on 5 imperative questions (Q12, Q18, Q26, Q29, Q30), c1 retained the trailing Note sentence as part of its component string.
- Free-tier provider deployment: Recto's current production configuration uses opencode-go/iceman-contributor-free (and fallback models glm-5.3-flash, deepseek-v4.1-flash) priced explicitly at $0.00 in backend/prices.json alongside local 1536d feature-hash embeddings and reranker=none, whereas ChatGPT Plus ran GPT-6.2 Medium under an unmetered subscription.
- HTTP API harness: Executed sequentially against live nginx+TLS Docker Compose endpoints (https://localhost:58443/api/v1) using an isolated account rather than manual UI clicks or direct service-layer imports; fresh-conversation Arm 2 was also executed separately per benchmark_protocol.md.

_Raw responses and telemetry are preserved untouched without blind grading, answer-key inspection, or selective retries._
