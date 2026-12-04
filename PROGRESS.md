# DocMind progress

- [x] M0 Scaffold. Repo, compose stack, CI, config, health route, design tokens and fonts, AGENTS.md. (Compose not runnable locally — no Docker; health route verified directly.)
- [x] M1 Ingest. Auth (register/login/guest), upload, local storage, worker state machine, parsing (PDF/DOCX/TXT), chunking, embeddings (fake), progress SSE pub/sub, library UI with drag/drop and status stamps. (DB integration tests not run locally — no Postgres; CI covers them.)
- [x] M2 Ask. Hybrid retrieval (vector + lexical + RRF + MMR), abstain, streaming chat SSE, citation validation, conversations persistence, viewer, Page Map, Ask panel, Playwright e2e test.
- [x] M3 Summary and Extract. Backend endpoints (summary with map-reduce + caching, extraction with quote verification, presets, export) and Summary/Extract UI tabs.
- [x] M4 Product polish. Case File design system, Page Map, viewer, Ask/Summary/Extract tabs, cost chip, API drawer, ⌘K command palette, first-visit demo cached replay. (Full responsive/a11y audit still recommended.)
- [x] M5 Proof. Demo doc generator, 30-question eval dataset, eval runner, README case study with Mermaid diagram, 60-second demo video script. (Real-provider eval run pending — requires API keys.)

## Verification
- `ruff check backend evals scripts`: clean
- `pytest`: 71 passed (unit, multi-format parsers, providers, streaming keepalives, model config encryption/discovery, PDF report generation, query rewriting, evals, extraction/summary repair, local reranker, SSE heartbeats, S3 storage mock, DB cascade deletes, and Postgres API auth/tenancy/models/upload/quota/budget/rate-limit/purge tests)
- `frontend`: `npm run lint` clean, `npm test` (Vitest 6 passed), `npm run build` success, `npm run e2e` (Playwright 7 passed)
- `make eval` (offline baseline): 90.5% Hit@5, 0.803 MRR, 0.0% false-abstain rate, 23.0 ms median latency across 30 questions (`evals/report.md` + `evals/report.png`)
- `/healthz`, `/readyz`: verified live (Postgres + Redis + storage dependency checks in `/readyz`)
- Playwright e2e: 6 passed (demo replay, Page Map lit tile, grounded claim chip; stale-token recovery and PDF upload/open; original PDF canvas viewer; delete with confirmation; summary survives tab switches; question bank)
- Live OpenCode Go test: `hy4-flash-free` answered an uploaded-document question with a valid citation.
- Live OCR test: image-only invoice PDF was OCR'd, reached `ready`, and answered total/vendor correctly.
- Live question bank test: uploaded questions and generated questions both produced cited answers.
- Chat, summary and extraction calls now time out at `LLM_TIMEOUT_SECONDS` and emit a client-visible error instead of hanging.
- Intent routing verified live: "who are you" answered normally with no PDF text; "what is the invoice total" still returned a cited PDF answer.
- Live DOCX round trip: upload → `ready` with 6 section-aligned chunks → "What is the total budget for Project Atlas?" returned `$48,500` with a citation on the **Budget** section and grounding 1/1.
- Live general-knowledge answer with the same document selected: "What is the capital of Japan?" answered "Tokyo" with no citation and no document text in the prompt.
- Live abstention behaviour: an unanswerable question returned "Not stated" instead of inventing a value.
- Tenancy verified live: a second guest received 404 for another guest's document and for chat against it.
- Retrieval now joins documents so demo documents are readable, and `MIN_SIMILARITY`/lexical abstention is enforced.
- `EMBEDDING_PROVIDER=local` (offline feature hashing) is the default; existing chunks were re-embedded with `scripts/reembed.py`.
- PDF viewer fixed live: the browser previously showed `PDF UNAVAILABLE` because pdf.js 6 calls ES2025 builtins missing in Chromium 130. A wrapper worker with shims now renders page 1 (`Canvas "PDF page 1"`) with no console errors.
- Ask timeouts hardened: first-token/idle deadlines with one retry replaced the hard 90s total timeout, and the browser abort moved to 300s. A live question answered in ~5-7s.
- Beyond-document behaviour verified live: with a document selected, "What is the capital of France?" answered "Paris" without citations, while "What is the total budget for Project Atlas?" returned `$48,500` with a Budget citation and 1/1 grounding.
- Abstention tested live: unrelated questions against a 7-page PDF now return no chunks instead of six weak matches.
- `POST /auth/refresh` keeps the same guest identity across access-token expiry; verified same `sub`, and 401 without a refresh cookie.

## Known limits
- Docker is unavailable locally; the stack runs with local PostgreSQL 18, Redis, and Ollama. `make up` remains the Compose deployment path.
- Real-provider evals still need OpenAI/Anthropic/Groq keys; Ollama can be used for local functional testing.
## Robustness pass (OCR trust + citation provenance)
- A page is scanned when it has almost no text **or** an image covers most of it and the text layer is only a header/stamp; verified on a PDF whose second page is an image with a printed header (was silently skipped before, now OCR'd).
- OCR retries once at `OCR_RETRY_DPI` when a pass returns almost nothing; per-page `ocr_failed` and `documents.ocr_failed_pages` are stored and shown in the viewer.
- `is_scanned` records that a page needed OCR, so a successfully transcribed page no longer claims "no text layer".
- Chunks now carry real `bboxes` (union of page word boxes, normalised) and page-absolute `char_start`/`char_end`; verified 75/75 chunks with boxes on the Unit 3 question bank and 6/6 on the test PDF.
- Heading-only chunks are dropped (they held retrieval slots with nothing to cite) and numbered items still start at their number, so exact-item lookup keeps working.
- Question banks answer `QUESTION_BANK_CONCURRENCY` items at once with a per-item retry; `.md`/`.csv`/`.json` exports come from the server with correct escaping.
- Anthropic provider and S3/MinIO storage are implemented; the empty `services/generation.py` placeholder is removed.

## Robustness pass (OCR trust + citation provenance)
- A page is scanned when it has almost no text or an image covers most of it and the text layer is only a header/stamp; verified on a PDF whose second page is an image with a printed header (was silently skipped before, now OCR'd).
- OCR retries once at OCR_RETRY_DPI when a pass returns almost nothing; per-page ocr_failed and documents.ocr_failed_pages are stored and shown in the viewer.
- is_scanned records that a page needed OCR, so a successfully transcribed page no longer claims "no text layer".
- Chunks carry real bboxes (union of page word boxes, normalised) and page-absolute char_start/char_end; verified 75/75 chunks with boxes on the Unit 3 question bank and 6/6 on the test PDF.
- Heading-only chunks are dropped (they held retrieval slots with nothing to cite) and numbered items still start at their number, so exact-item lookup keeps working.
- Question banks answer QUESTION_BANK_CONCURRENCY items at once with a per-item retry; .md/.csv/.json exports come from the server with correct escaping.
- Anthropic provider and S3/MinIO storage are implemented; the empty services/generation.py placeholder is removed.
- Ambiguous questions on an attached document now try document evidence before general knowledge. "What percentage is 1/4?" against a scanned page used to be routed straight to the model and answered with no citation; it now cites the OCR'd page (verified live: 25%, page 2, grounding 1/1).
- A heading-only chunk is folded into the previous chunk instead of dropped, because the structurer reads a line like "Answer: 25%" as a heading and dropping it lost the answer.
- Headline markers are stripped in question-bank answers; provider model errors read "The configured model is not available for this API key..." instead of a raw exception.
- Handwriting verified end to end on a cursive "test paper" PDF: image-only page transcribed (grayscale/autocontrast/upscale preprocessing), 4 questions extracted from the scan, all 4 answered with page-1 citations.
- General chat verified live with a document attached: "hi" -> "Hi! How can I help you today?", "who are you?" -> DocMind introduction, "what is the capital of Japan?" -> Tokyo; none of them carried citations. Same works with no document selected.
- Scanned pages are transcribed `OCR_CONCURRENCY` at a time (default 3), so multi-page handwritten uploads do not wait one page at a time.
- Multi-format ingest verified (60 pytest + 4 Vitest + 7 Playwright): added parsers and MIME sniffing for `.doc`, `.ppt`, `.pptx`, `.xlsx`, `.rtf`, `.md`, `.csv`/`.tsv`, `.json`/`.jsonl`, `.html`, `.xml`, `.yaml`, `.txt`/`.log`, and image vision OCR (`.png`/`.jpg`/`.webp`), plus UI Retry button, OCR status stage, and image preview.
- Production hardening pass verified (68 pytest + 5 Vitest + 7 Playwright): fixed thinking/reasoning model stream timeouts, added Alembic `0005` deferrable `ON DELETE CASCADE` FKs + conversation ownership checks, enforced bounded upload reads and guest quotas, added `get_file` sandbox headers, closed Redis/arq pool leaks + added SSE heartbeats across `/documents/{id}/events` and `/question-banks/{id}/events`, checked storage in `/readyz`, added Nginx reverse proxy + security headers + Docker healthchecks/shared storage volumes, and polished Library/ApiDrawer/Document-switch state resets.
- PDF export, Outline & UI model switcher verified (71 pytest + 6 Vitest + 7 Playwright): added `reportlab` PDF exports for Chat (`/conversations/{id}/export?format=pdf`, with summary overview + citations) and Summary (`/documents/{id}/summarize/export?format=pdf|md`), removed Extract/Bank UI tabs in favor of `OUTLINE` (headings/telemetry/detected facts) + multi-doc `ASK` + starter prompts, and added `0006_user_model_settings` + `MODELS` UI switcher with Fernet-encrypted keys and live model discovery.
- Linear/Notion Studio UI + Dark Mode + Settings + 100 MB upload pass verified (72 pytest + 7 Vitest + 7 Playwright): raised upload limits to `100 MB` (`50 MB` guest, `250m` nginx), rebuilt UI with collapsible left `Pages`/`Sources` rail, zoomable PDF stage keeping pure white PDF pages in dark mode, resizable AI panel, XSS-safe Markdown + inline clickable `[n]` citations (`MarkdownAnswer`), and unified Settings (`Light`/`Dark`/`System` theme + encrypted provider API key change + live model discovery).
- Research Collections, Evidence Inspector & Side-by-Side Cross-Document Comparison verified (75 pytest + 10 Vitest + 8 Playwright): added `0007_collections` + `/collections` API + Library/Sidebar collections UI, enriched `/chat` citations with neighbor-chunk context/verification + sentence `claims_breakdown` inside dedicated `EvidenceInspector`, added `POST /api/v1/compare` contradiction detector + dual side-by-side `Viewer` split panes, and separated `viewerDocId` so multi-doc citation clicks switch source PDFs without resetting chat state.
- Visual PPT / PPTX Slide Viewer verified (76 pytest + 10 Vitest + 9 Playwright): added `services/slides.py`, `GET /documents/{id}/slides`, and optional LibreOffice `GET /documents/{id}/preview` so PowerPoint decks render positioned 16:9 slides with embedded images, tables, speaker notes, zoom, and evidence highlights (`SLIDE VIEW | RAW TEXT`).
- Library Projects & Folders + LibreOffice PPT slide rendering hardened (77 pytest + 11 Vitest + 9 Playwright): upgraded Library Collections into folder-style Projects (create, rename/description edit, folder cards & breadcrumb, add existing files, auto-file newly uploaded files into open project folders, remove without deleting docs); added always-visible `PROJECT` files list (with background doc polling + non-destructive viewer switching) in the left Workspace sidebar; hardened `soffice` macOS path discovery (`_find_soffice`), isolated LibreOffice user profiles for concurrent conversion, per-doc preview locks, missing-file `404` guards, and installed `LibreOffice` so legacy `.ppt` files render authentic original slide visuals.
- OpenCode Go `json_object` fallback + SSE `ContextVar` fix verified (79 pytest + 11 Vitest + 9 Playwright): `OpenAICompatibleProvider.complete_json` now falls back cleanly when endpoints reject `response_format={"type": "json_object"}` (fixing 500s on Compare and Summary), `decode_json` extracts prose-wrapped JSON blocks, `with_sse_heartbeats` executes generators inside a single task preserving `ACTIVE_LLM_CONFIG` across the whole stream, and `compare`/`summarize` map upstream LLM failures cleanly to 502/504 errors.
- Concurrency & overload hardening verified (79 pytest + 11 Vitest + 9 Playwright): pooled async Redis rate-limiter connections (`WeakKeyDictionary` per event loop + pipeline), sized Postgres pool (`pool_size=20`, `max_overflow=30`), released DB connections before long-lived SSE pubsub loops, bounded `soffice` concurrency (`BoundedSemaphore(2)`), offloaded blocking upload validation / slide deck parsing / worker ingestion via `asyncio.to_thread`, and added deduplicated LRU payload caching + direct `.ppt`/`.pptx` `/preview` fetching in `Viewer.tsx` to eliminate duplicate multi-MB downloads.
- Comprehensive "Teach me / Full deck" retrieval mode verified (80 pytest + 11 Vitest + 9 Playwright): added `COMPREHENSIVE_RE` (`is_comprehensive_query`), `STUDY_CONTEXT_TOKENS=16000` full ordered chunk retrieval / evenly-spaced sampling across all files in scope (`FULL_ORDERED_SQL`), `TEACH_SYSTEM_PROMPT` for structured step-by-step teaching answers without 6-chunk truncation, and starter prompt `"Teach me this document step by step in detail."` in `Ask.tsx`.
