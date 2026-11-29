# Decisions

- Local dev venv uses Python 3.12 through uv, matching the project requirement.
- Docker is unavailable locally; the stack runs with local PostgreSQL 18, Redis, and Ollama services. Compose remains the deployment path.
- `tiktoken` encoding files cannot be downloaded offline; `count_tokens` falls back to `len(text)//4`. Tests use small token targets.
- Migration `0002` converts chunk embeddings to `vector(1536)` and adds a generated `tsvector` column with GIN/HNSW indexes so retrieval works against real Postgres.
- Groq and Ollama use the OpenAI-compatible provider; Ollama is the default local live-test provider in `.env`, while fake providers remain available for offline tests.
- OpenCode Go uses the OpenAI-compatible Chat Completions endpoint with a `docmind/0.1` user agent and `x-opencode-session` header; the session env var is `OPENCODE_GO_SESSION_ID` to avoid colliding with OpenCode's own `OPENCODE_SESSION_ID`.
- Chat/summary/extract LLM calls are bounded by `LLM_TIMEOUT_SECONDS`; chat emits an SSE error event so the UI can stop instead of spinning forever.
- Ask routes by intent before retrieval: greetings, identity questions and general knowledge go straight to the model; document questions use retrieval and validated citations. Ambiguous questions are classified by the model using conversation history.
- Chat persists messages and sends the last eight turns as context so follow-up questions behave like a normal LLM conversation.
- Question banks are stored in `question_banks`/`question_bank_items` and answered by an arq job, so tab switches and panel unmounts cannot stop the work.
- Ask/Summary/Extract/Bank panels stay mounted and are hidden with CSS when inactive so in-flight requests are not cancelled by tab switches.
- Progress bars are indeterminate because summarize/extract endpoints return JSON without stage events; they show an active state without claiming a fake percentage.
- Scanned PDFs are detected by near-empty text layers and OCR'd with `ocrmypdf --force-ocr` before chunking; `OCR_ENABLED=true` locally, default false in `.env.example`.
- The viewer renders the original PDF through pdf.js canvas; DOCX/TXT keep the text fallback because they have no original page raster.
- `ExtractIn` uses field name `schema`; Pydantic warns about shadowing but it matches the spec's API contract.
