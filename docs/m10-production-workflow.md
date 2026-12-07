# M10 — Full production workflow through the deployed stack

Driver: `scripts/m8_api_e2e.py` (now with `--ca`) against the HTTPS endpoint of
the running Compose stack, using the real provider configuration
(`opencode-go` LLM, local embeddings, reranker `none`).

```bash
PYTHONPATH=backend uv run python scripts/m8_api_e2e.py \
  --base https://localhost:58443 \
  --ca "$HOME/.recto-m10-tls/ca.crt" \
  --limit 5 --out /tmp/m10-workflow.json
# exit 0
```

This is a separate run from the frozen M7 evaluation reports; nothing in
`evals/` baselines was modified.

## 1. Ingestion

| Document | Status | Pages | Chunks | Ingest time |
| --- | --- | --- | --- | --- |
| `enterprise_ops_manual.pdf` | ready | 10 | 5 | 8.2 s |
| `security_policy_guide.docx` | ready | 1 | 3 | 1.1 s |
| `quarterly_ops_budget.xlsx` | ready | 1 | 2 | 1.0 s |

Uploads went through nginx over TLS; storage persisted under the
`docmind_appdata` volume; background jobs were created and completed by the arq
worker (no FastAPI background tasks).

## 2. Answer quality (15 questions, 3 documents)

| Metric | Value |
| --- | --- |
| Hit@5 (gold page retrieved) | **0.8462** |
| Hit@10 | 0.8462 |
| MRR | **0.7564** |
| Citation validity (markers resolve to real chunks) | **1.0000** |
| Citations with page verified against source | **1.0000** |
| Citations carrying bounding boxes | 0.3333 |
| Supported claims | **0.7826** |
| Fully grounded questions | 6 / 15 |
| Abstention accuracy (unanswerable) | **1.0000** |
| False answer rate | **0.0000** |
| Median end-to-end latency | **19.1 s** |
| Wall clock for the whole run | 324.2 s |

The run includes single-document, multi-part, unanswerable and partial
questions. Bounding boxes are absent for DOCX virtual pages and for some PDF
chunks assembled from multiple blocks, which is why that ratio is 1/3 while
page-level verification is 100%.

Comparison with the frozen M8 run is not apples-to-apples (different question
subset: 5 per document here), so the numbers are reported as measured rather
than as a regression or improvement. M7 baselines remain untouched.

## 3. Persistence and lifecycle checks

| Check | Result |
| --- | --- |
| Conversation reload after streaming | 2 messages (`user`, `assistant`), assistant message carries citations |
| Grounding metadata preserved on reload | yes (`fully_grounded`, claim list, per-claim verifier reason) |
| Export conversation (Markdown) | 200, non-empty body |
| Delete PDF / DOCX / XLSX | 200 each, subsequent `GET` → 404 |
| Retrieval after delete | deleted chunks absent (0 rows for the deleted document) |
| Storage cleanup | delete queues a `storage_gc` intent; the drainer removes the object |

## 4. Grounding behaviour observed in the UI

A question with an unsupported second part produced:

* `PARTIAL`, `GROUNDED 1/3 CLAIMS`;
* the unsupported sentence kept visible with a `NO SOURCE` tag and the reason
  “Evidence does not mention Gomez on cited page.”;
* citation chips `[1]` resolving to page 2 of the PDF.

The streaming path never turns an incomplete answer into a complete one: the
`done` event is only emitted after verification, and the persisted message and
the streamed message match.

## 5. Bottlenecks

* Generation dominates the 19 s median (LLM + verification call); parsing and
  embedding are ~1–8 s per document.
* Worker queue delay was below one second in every observed case
  (`process_document` starts within the same second as enqueue).
* DOCX/XLSX ingestion is fast; the PDF path is lengthened by page-level text
  extraction plus bbox assembly.

## 6. Not covered here

* OCR of scanned PDFs (Tesseract not installed; `OCR_ENABLED=false`).
* Image and presentation formats beyond the three corpus formats.
* Provider outage mid-stream (covered indirectly by the M8 reliability suite
  with fake providers).
