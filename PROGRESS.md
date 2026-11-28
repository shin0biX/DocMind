# DocMind progress

- [x] M0 Scaffold. Repo, compose stack, CI, config, health route, design tokens and fonts, AGENTS.md. (Compose not runnable locally — no Docker; health route verified directly.)
- [x] M1 Ingest. Auth (register/login/guest), upload, local storage, worker state machine, parsing (PDF/DOCX/TXT), chunking, embeddings (fake), progress SSE pub/sub, library UI with drag/drop and status stamps. (DB integration tests not run locally — no Postgres; CI covers them.)
- [x] M2 Ask. Hybrid retrieval (vector + lexical + RRF + MMR), abstain, streaming chat SSE, citation validation, conversations persistence, viewer, Page Map, Ask panel, Playwright e2e test.
- [x] M3 Summary and Extract. Backend endpoints (summary with map-reduce + caching, extraction with quote verification, presets, export) and Summary/Extract UI tabs.
- [x] M4 Product polish. Case File design system, Page Map, viewer, Ask/Summary/Extract tabs, cost chip, API drawer, ⌘K command palette, first-visit demo cached replay. (Full responsive/a11y audit still recommended.)
- [x] M5 Proof. Demo doc generator, 30-question eval dataset, eval runner, README case study with Mermaid diagram, 60-second demo video script. (Real-provider eval run pending — requires API keys.)

## Verification
- `ruff check backend`: clean
- `pytest`: 9 passed
- `npm run build`: success
- `/healthz`, `/readyz`: verified live via uvicorn
- Playwright e2e: 1 passed (demo replay, Page Map lit tile, grounded claim chip)

## Known limits
- No Docker or Postgres server locally → `make up` and DB integration tests run in CI only.
- Chunk embeddings stored as JSON in the model (pgvector enabled in migration); vector column conversion needed for production Postgres.
- Real-provider evals need OpenAI/Anthropic keys.