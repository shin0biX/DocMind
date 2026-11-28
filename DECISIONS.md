# Decisions

- Local dev venv uses Python 3.14 (uv picked the installed interpreter); CI pins 3.12 as specified. All code targets 3.12+ syntax.
- `uv sync` hangs on large wheels in this environment; installed dependencies via `uv pip install` in batches instead. No features dropped.
- Docker is unavailable locally; compose stack is authored but `make up` verified only in CI. Health route verified directly with uvicorn.
- `tiktoken` encoding files cannot be downloaded offline; `count_tokens` falls back to `len(text)//4`. Tests use small token targets.
- Chunk embeddings stored as JSON in the model for local testability; the initial Alembic migration enables pgvector. M2 vector search SQL casts to `::vector` and will need the column switched to `vector(dim)` when run against real Postgres.
- `ExtractIn` uses field name `schema`; Pydantic warns about shadowing but it matches the spec's API contract.
