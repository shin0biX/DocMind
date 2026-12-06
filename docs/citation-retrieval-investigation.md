# Wrong-chunk citations: investigation and fix

**Date:** 2026-12-06
**Trigger:** a live query against `msa.pdf` returned the correct statement "termination notice is 30 days written notice" but the verifier marked it `unsupported`, reporting "Evidence contains no 30-day written notice term". The suspicion was that retrieval supplied the wrong chunk (the sentence lives in a neighbouring chunk).

**Outcome:** retrieval was not at fault. The cited chunks *did* contain the sentence. The verifier truncated the concatenated evidence to its first 1,800 characters, and the deciding sentence sat at character 2,114 of the first cited chunk, so the model never saw it. Fixed in the evidence builder (`backend/app/services/entailment.py`); retrieval is unchanged.

## 1. Reproduction

```bash
# API running on 127.0.0.1:8000, demo msa.pdf seeded
TOKEN=$(curl -s -X POST http://127.0.0.1:8000/api/v1/auth/guest \
  -H 'Content-Type: application/json' -d '{"name":"repro"}' | jq -r .access_token)
DOC=$(curl -s http://127.0.0.1:8000/api/v1/documents -H "Authorization: Bearer $TOKEN" \
  | jq -r '.[] | select(.name=="msa.pdf") | .id')
curl -sN -X POST http://127.0.0.1:8000/api/v1/chat -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -d "{\"document_ids\":[\"$DOC\"],\"question\":\"What is the termination notice period and what early-termination penalty applies?\"}"
```

Before the fix the citations event contained:

```
grounding: {supported: 1, partial: 0, unsupported: 1, error: 0, total: 2}
claim 1: unsupported  "The termination notice period is 30 days written notice. [1][2]"
         reason: "Evidence contains no 30-day written notice term."
```

After the fix the same request returns `supported: 2` with reason "Evidence states 30 days written notice."

## 2. Pipeline trace

| Stage | What happens for this document | Verdict |
|---|---|---|
| Extraction | PyMuPDF page text with word boxes; page 3 contains the clause | fine |
| Chunking | 21 chunks, ~2,100 chars each because the synthetic agreement repeats filler clauses. Chunk 9 ends with `Termination notice period: 30 days written notice.`; chunk 10 overlaps and contains it again near its start | fine — the sentence is never split |
| Retrieval | Dense + lexical candidates; sources event lists 12 chunks, and the top two (`[1]`, `[2]`) both contain the phrase | fine |
| Rerank / MMR | The two phrase-bearing chunks were ranked first and second | fine |
| Context construction | Both chunks were sent to the model with markers `[1]`, `[2]` | fine |
| Generation | Model wrote the sentence with `[1][2]` | fine |
| Claim extraction | Sentence marker set `{1,2}`, evidence = chunk 1 + chunk 2 concatenated | fine |
| Entailment verification | `_evidence_for_prompt` cut the concatenation to 1,800 chars | **defect** |

## 3. Root cause

`verify_claims` builds `evidence` by joining the text of every cited chunk, and `_evidence_for_prompt` then applied a single head-truncation to that joined string:

```python
def _evidence_for_prompt(text: str) -> str:
    limit = max(200, settings.verify_max_evidence_chars)  # 1800
    if len(text) <= limit:
        return text
    return text[:limit].rsplit(" ", 1)[0] + " …"
```

Measured on the live data:

```
chunk ordinal 9:  phrase at char 2114 of 2136   (cited [1])
chunk ordinal 10: phrase at char  193 of 2110   (cited [2])
```

The first chunk alone exceeded the budget, so the verifier saw only filler from chunk 1 and none of chunk 2. The model's citation was correct, but the evidence it was judged on was not the evidence it cited.

Scale of the blind spot: 46 of 205 chunks in the local database (22%) are longer than 1,800 characters, so any claim supported near the end of a long chunk — or in a later cited chunk behind a long first one — could be judged `unsupported` for the same reason.

This is a verifier-input defect, not a retrieval-recall defect: retrieval returned the right chunks, and reranking ordered them correctly. No retrieval change was made, so retrieval metrics are unchanged (offline suite: Hit@5 90.5%, MRR 0.802, false-abstain 0.0%).

## 4. Fix

Evidence selection is now claim-directed and per-chunk:

1. `ClaimCheck` keeps `evidence_parts`, the text of each cited chunk separately.
2. Each part gets its own budget (`verify_max_evidence_chars // number_of_cited_chunks`, minimum 300 chars) instead of sharing one head window.
3. Within a chunk, sentences are scored against the claim (content-word overlap plus a weight for each numeric atom the claim states). A contiguous window grows outward from the best-scoring sentence, alternating sides, until the budget is reached. Sentences that are skipped are marked with `…` so the model knows text was omitted.

Consequences:

- The deciding sentence is included wherever it sits in the chunk.
- A long first citation can no longer hide a second citation.
- The window is still bounded, so verification cost and prompt size do not grow with document size.
- The verifier only ever sees text from the chunks the claim actually cites. A neighbouring chunk is not added, so citing the wrong chunk still fails.

## 5. Regression tests

`backend/tests/test_entailment.py`:

- `test_support_at_the_end_of_a_long_chunk_reaches_the_verifier` — 2,050 chars of filler then the notice sentence; asserts the verifier's input contains the sentence and the merged verdict is `supported`.
- `test_each_cited_chunk_gets_its_own_evidence_window` — claim citing two long chunks; asserts both windows contain the sentence.
- `test_neighbouring_chunk_is_never_added_to_the_cited_evidence` — claim cites a chunk without the clause while a supplied neighbour has it; asserts the verdict stays `unsupported`.
- `test_evidence_window_keeps_short_chunks_verbatim` — short evidence is unchanged.

`backend/tests/test_chat_verification.py`:

- `test_retrieval_recalls_the_chunk_that_holds_the_clause` — seeds the live shape (2k-char chunk ending in the clause plus an unrelated chunk), calls `retrieve()`, and asserts the clause chunk is returned while the unrelated chunk is not, i.e. recall improved without the precision loss of pulling in neighbours.

## 6. Before / after (live)

| Metric | Before | After |
|---|---|---|
| `30 days written notice` claim status | `unsupported` | `supported` |
| Grounding for the two-part question | 1 supported / 1 unsupported | 2 supported / 0 unsupported |
| Verifier evidence content | chunk 1 chars 0–1800 only | sentence-centred window per cited chunk |
| Retrieval Hit@5 (offline) | 90.5% | 90.5% (unchanged) |
| Retrieval MRR (offline) | 0.803 | 0.802 (unchanged within run noise) |
| Claim-verification accuracy (44 labelled claims) | 93.2% | 93.2% (no regression; see `evals/claims-report.md`) |

## 7. Residuals

- If the model cites a chunk that genuinely lacks the claim while another *supplied* chunk contains it, the claim stays `unsupported`. Re-attributing citations automatically would make the UI claim evidence the model did not choose, so it is deliberately not done.
- Multi-part questions are still not decomposed into sub-questions (R-04b), so retrieval can miss a part the model then never mentions; the verifier cannot flag text that was never written.
- The evidence window is sentence-granular. A claim whose support spans sentences beyond the budget could still be cut, though the window now always includes the best-matching sentence rather than an arbitrary prefix.
