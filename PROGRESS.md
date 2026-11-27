# DocMind progress

- [x] M0 Scaffold. Repo, compose stack, CI, config, health route, design tokens and fonts, AGENTS.md. Done when `make up` starts everything and CI is green. (Note: compose not runnable locally — no Docker; health route verified directly.)
- [~] M1 Ingest. Auth (register/login/guest implemented), upload, storage (local), worker state machine, parsing (PDF/DOCX/TXT), chunking, embeddings (fake), models. Remaining: progress SSE, library UI, DB integration tests (no local Postgres).
- [ ] M2 Ask. Hybrid retrieval, rerank or MMR, abstain, streaming chat, citation validation, conversations. UI: viewer with highlights, Page Map, answer block, evidence cards, command input. Done when the e2e test passes on the demo contract.
- [ ] M3 Summary and Extract. Both endpoints, caching, quote verification, both tabs, exports.
- [ ] M4 Product polish. Demo mode and cached replay, API drawer, cost chip and ledger UI, ⌘K palette, responsive layouts, reduced motion, accessibility pass.
- [ ] M5 Proof. Evals with real providers, README case study, 60-second demo video script, final hardening.