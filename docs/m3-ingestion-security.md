# M3 — Ingestion resource bounds

**Date:** 2026-12-06
**Findings addressed:** R-06 (decompressed size unchecked), R-07 (parsers cannot be cancelled), R-10 (unbounded preview conversion), R-12 (racy guest quota).
**Scope:** every upload and parse path: PDF, DOC/DOCX, PPT/PPTX, XLSX, RTF, text/markup, images, and the arXiv-free reprocess path.

## 1. Threat model

An uploaded file is attacker-controlled. The dangerous cases are not large uploads — the byte limit already catches those — but small files that are expensive to process:

| Attack | Cheap input | Cost without bounds |
|---|---|---|
| ZIP bomb | 40 KB DOCX | GB of XML in the parser process |
| Entry flood | ZIP with 200,000 empty members | central-directory parsing, file-handle churn |
| Single oversized member | one 5 GB declared part | one unbounded decompression |
| Grid bomb | XLSX declaring 1,000,000 formatted rows | openpyxl row iteration |
| Parser stall | malformed PDF/DOCX | a worker thread that cannot be cancelled, retried 3× |
| Preview flood | many PPTX uploads or cache-busting requests | LibreOffice CPU pinned by the API process |
| Guest quota race | parallel uploads at the limit | cap exceeded |

## 2. Configuration

All limits are explicit, configurable and documented in `.env.example`.

| Variable | Default | Rationale |
|---|---:|---|
| `MAX_ARCHIVE_ENTRIES` | 2,000 | A real DOCX/PPTX/XLSX has tens to low hundreds of parts; 2,000 is far above legitimate use and far below a flood. |
| `MAX_ARCHIVE_UNCOMPRESSED_MB` | 200 | Twice the default 100 MB upload cap: allows image-heavy decks to expand, stops multi-GB bombs. |
| `MAX_ARCHIVE_ENTRY_MB` | 50 | One part larger than this is not text or a normal embedded image; a single 50 MB XML part is already pathological. |
| `MAX_XLSX_SHEETS` | 50 | Reports and exports rarely exceed a few dozen sheets. |
| `MAX_XLSX_ROWS_PER_SHEET` | 20,000 | Covers real reports; a formatted-but-empty grid is stopped. |
| `MAX_XLSX_CELLS` | 200,000 | Total work bound across all sheets (two sheets of 100k cells). |
| `PARSE_TIMEOUT_SECONDS` | 120 | Generous for a 300-page PDF with tables; a parse exceeding it is not making progress. |
| `PREVIEW_TIMEOUT_SECONDS` | 90 | LibreOffice conversion of a normal deck is seconds; a minute and a half is the hard stop. |
| `MAX_PAGES` / `GUEST_MAX_PAGES` | 300 / 100 | Already existed for PDFs; now enforced after any parse, including virtual pages for text and office formats. |

## 3. Implementation

### 3.1 Archive validation (`backend/app/services/sandbox.py`)

`validate_archive_bytes` runs in the upload path *before* the file is stored, and `validate_archive_path` runs again in the worker before python-docx/pptx/openpyxl open the file (a reprocess parses whatever is in storage now).

Validation order:

1. Entry count (`archive_entries`).
2. Sum of declared uncompressed sizes (`archive_uncompressed_size`) — a cheap reject.
3. Per-entry declared size (`archive_entry_size`).
4. Encrypted members (`archive_encrypted`).
5. **Streamed actual expansion**: every member is opened and read in 1 MB blocks, counting bytes produced; entry and total budgets are enforced on the real output, so a forged central directory cannot smuggle a bomb past step 2. Integrity failures become `archive_corrupt`.

Nested archives are not recursively unpacked: our parsers never open `word/embeddings/*.zip`, so the nested payload stays compressed and counts only as its stored bytes. That is pinned by a test so a future parser change cannot silently start expanding them.

### 3.2 Parser isolation (`parse_runner.py` + `ingest.parse_bounded`)

Parsing runs in a child process (`python -m app.services.parse_runner <path> <mime> <out.json>`) with `asyncio.wait_for`. On timeout the process is killed (`proc.kill()`), not merely abandoned, so CPU and memory are reclaimed. The child returns pages as JSON (including word boxes for provenance); a `DocumentRejected` raised inside the parser is returned as a stable code. After parsing, `check_page_limit` and `check_text_size` bound page count and extracted characters.

PDF, DOCX, PPTX and XLSX all go through this path. Image OCR stays in-process because it is an async provider call, not a local parser; it is bounded by page/image count and the existing provider timeouts.

### 3.3 Rejections are permanent

`DocumentRejected` is handled before the generic exception branch in `worker.process_document`: the document is set to `failed` with `message (code: code)`, and the job returns successfully. arq therefore does **not** retry a resource-exhaustion failure; a retry would just repeat the same cost. Transient failures (provider/network) still follow the existing path.

### 3.4 Stable error codes

| Code | Meaning | HTTP |
|---|---|---|
| `archive_entries` | too many ZIP members | 413 |
| `archive_uncompressed_size` | archive expands past the cap | 413 |
| `archive_entry_size` | one member expands past the cap | 413 |
| `archive_corrupt` | malformed archive or unreadable member | 413 |
| `archive_encrypted` | password-protected archive | 413 |
| `xlsx_sheets` / `xlsx_rows` / `xlsx_cells` | spreadsheet grid bounds | ingestion `failed` |
| `page_limit` | too many pages after parsing | ingestion `failed` |
| `extracted_text_size` | extracted text far larger than the upload | ingestion `failed` |
| `parse_timeout` | parser exceeded its deadline | ingestion `failed` |
| `parse_failed` | parser died for another reason | ingestion `failed` |

Upload rejections return the project error shape: `{"error": {"code": "archive_entries", "message": "…"}}` with HTTP 413 and the code in the body, so the UI can distinguish "too many entries" from "unsupported type" without parsing prose.

### 3.5 Preview conversion (R-10)

Presentation previews are generated during ingest (`_cache_presentation_preview`, best-effort, deadline `PREVIEW_TIMEOUT_SECONDS`). The request path still converts on a cache miss, but now behind a 2-way semaphore and the same deadline; on timeout it returns the cached preview or 204 instead of holding the request open. On this host LibreOffice is optional, so a missing binary still yields 204.

### 3.6 Guest quota (R-12)

`upload_documents` takes `pg_advisory_xact_lock(hashtext('guest-upload:<user>'))`, re-counts documents and inserts in the same transaction, so two parallel uploads cannot both observe capacity. The lock is transaction-scoped and released on commit.

### 3.7 Cleanup

`parse_bounded` always unlinks its temporary output file, including on timeout and on child failure. `worker.process_document` already unlinks its temp input in `finally`. A rejected document keeps its stored file (so the user can retry after a fix or a config change) but has no `doc_pages` and no `chunks`; tests assert this.

## 4. Tests (`backend/tests/test_ingestion_limits.py`, 18 cases)

- Normal DOCX-like archive accepted; normal XLSX still parses.
- Entry-count bomb rejected (`archive_entries`), including through the HTTP upload endpoint with a stable body code.
- Declared uncompressed-size bomb rejected.
- Single-entry bomb rejected.
- Forged central directory (declared sizes zeroed) still rejected — corruption or budget.
- Malformed archive rejected before parsing.
- Nested archive is not expanded (pinned behaviour).
- XLSX sheet, row and cell caps each rejected with their code.
- `check_page_limit` unit case; post-parse page cap on a long text file.
- Parser timeout: `parse_timeout_seconds=0.001` → child killed, `parse_timeout` raised, temp file removed.
- Worker integration: a bomb DOCX in storage is set to `failed` with `archive_entries`, writing zero pages and zero chunks, leaving the stored file intact.

Full suite: 162 passed, 1 skipped (live verifier gate). `ruff` clean.

## 5. Residual risks

- **LibreOffice cancellation:** `asyncio.wait_for` around `to_thread` releases the request, but the worker thread keeps running until `soffice` exits. The existing 2-way `_SOFFICE_SEMAPHORE` and the subprocess `timeout=120` bound the damage; true cancellation needs a subprocess-per-conversion refactor.
- **Guest race test:** the advisory lock is exercised in normal uploads but no concurrent-request test asserts the cap under real parallelism. The lock is the standard DB pattern; a load test would be the next proof.
- **Synchronous archive validation cost:** validation decompresses up to the archive budget during upload. A 200 MB expansion costs roughly a second of CPU per upload; this is bounded and happens once, but it is work an unauthenticated guest can request repeatedly.
- **`_sniff_zip_mime`** still reads the central directory before `validate_archive_bytes`. Entry count is capped immediately afterwards; a hostile central directory is bounded by the upload size.
- **DOC/PPT (OLE2) formats** rely on olefile and the LibreOffice conversion path, not ZIP validation. Their size is bounded by the upload cap and the parse deadline.
