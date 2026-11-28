# DocMind progress

- [x] M0 Scaffold. Repo, compose stack, CI, config, health route, design tokens and fonts, AGENTS.md. Done when `make up` starts everything and CI is green. (Note: compose not runnable locally — no Docker; health route verified directly.)
- [~] M1 Ingest. Auth (register/login/guest implemented), upload, storage (local), worker state machine, parsing (PDF/DOCX/TXT), chunking, embeddings (fake), models. Remaining: progress SSE, library UI, DB integration tests (no local Postgres).
- [x] M2 Ask. Hybrid retrieval (vector + lexical + RRF + MMR), abstain, streaming chat SSE, citation validation, conversations persistence, viewer/Page Map UI, Ask panel. (e2e Playwright test still pending.)
- [~] M3 Summary and Extract. Backend endpoints (summary with map-reduce, extraction with quote verification, presets, export) and Summary/Extract UI tabs implemented. Remaining: caching.
- [~] M4 Product polish. Case File design system, Page Map, viewer, Ask/Summary/Extract tabs, cost chip, API drawer implemented. Remaining: demo cached replay, ⌘K palette, responsive/a11y pass.
- [x] M5 Proof. Demo doc generator, 30-question eval dataset, eval runner, README case study with Mermaid diagram, 60-second demo video script. (Real-provider eval run still pending.)