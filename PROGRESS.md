# DocMind progress

- [x] M0 Scaffold. Repo, compose stack, CI, config, health route, design tokens and fonts, AGENTS.md. (Compose not runnable locally — no Docker; health route verified directly.)
- [x] M1 Ingest. Auth (register/login/guest), upload, local storage, worker state machine, parsing (PDF/DOCX/TXT), chunking, embeddings (fake), progress SSE pub/sub, library UI with drag/drop and status stamps. (DB integration tests not run locally — no Postgres; CI covers them.)
- [x] M2 Ask. Hybrid retrieval (vector + lexical + RRF + MMR), abstain, streaming chat SSE, citation validation, conversations persistence, viewer, Page Map, Ask panel, Playwright e2e test.
- [x] M3 Summary and Extract. Backend endpoints (summary with map-reduce + caching, extraction with quote verification, presets, export) and Summary/Extract UI tabs.
- [x] M4 Product polish. Case File design system, Page Map, viewer, Ask/Summary/Extract tabs, cost chip, API drawer, ⌘K command palette, first-visit demo cached replay. (Full responsive/a11y audit still recommended.)
- [x] M5 Proof. Demo doc generator, 30-question eval dataset, eval runner, README case study with Mermaid diagram, 60-second demo video script. (Real-provider eval run pending — requires API keys.)

## Verification
- `ruff check backend`: clean
- `pytest`: 17 passed
- `npm run build`: success
- `/healthz`, `/readyz`: verified live via uvicorn
- Playwright e2e: 6 passed (demo replay, Page Map lit tile, grounded claim chip; stale-token recovery and PDF upload/open; original PDF canvas viewer; delete with confirmation; summary survives tab switches; question bank)
- Live OpenCode Go test: `hy4-flash-free` answered an uploaded-document question with a valid citation.
- Live OCR test: image-only invoice PDF was OCR'd, reached `ready`, and answered total/vendor correctly.
- Live question bank test: uploaded questions and generated questions both produced cited answers.
- Chat, summary and extraction calls now time out at `LLM_TIMEOUT_SECONDS` and emit a client-visible error instead of hanging.
- General-answer fallback verified live: "hey" returned a plain conversational reply with no section stamp; document questions and follow-ups keep citations.

## Known limits
- Docker is unavailable locally; the stack runs with local PostgreSQL 18, Redis, and Ollama. `make up` remains the Compose deployment path.
- Real-provider evals still need OpenAI/Anthropic/Groq keys; Ollama can be used for local functional testing.