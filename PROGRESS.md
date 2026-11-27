# DocMind progress

- [x] M0 Scaffold. Repo, compose stack, CI, config, health route, design tokens and fonts, AGENTS.md. Done when `make up` starts everything and CI is green. (Note: compose not runnable locally — no Docker; health route verified directly.)
- [~] M1 Ingest. Auth (register/login/guest implemented), upload, storage (local), worker state machine, parsing (PDF/DOCX/TXT), chunking, embeddings (fake), models. Remaining: progress SSE, library UI, DB integration tests (no local Postgres).
- [~] M2 Ask. Hybrid retrieval (vector + lexical + RRF + MMR), abstain, streaming chat SSE, citation validation implemented. Remaining: conversations persistence, viewer/Page Map UI, e2e test.
- [~] M3 Summary and Extract. Backend endpoints implemented (summary with map-reduce path, extraction with quote verification, presets, export). Remaining: caching, Summary/Extract UI tabs.
- [ ] M4 Product polish. Demo mode and cached replay, API drawer, cost chip and ledger UI, ⌘K palette, responsive layouts, reduced motion, accessibility pass.
- [ ] M5 Proof. Evals with real providers, README case study, 60-second demo video script, final hardening.