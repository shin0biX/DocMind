# M12.1 — Recto intelligence engine: root-cause analysis

_2026-12-08 · graded from the frozen M12 artifacts, pre-change_

## Preservation

The M12 run is untouched. This analysis only reads:

- `benchmarks/recto-vs-chatgpt/results/recto/answers.json` (5,076,175 B, 2026-12-08 19:21)
- `benchmarks/recto-vs-chatgpt/results/recto/metrics.csv`
- `benchmarks/recto-vs-chatgpt/results/recto/{run_manifest.json,execution_report.md,ingestion_report.json}`
- `benchmarks/recto-vs-chatgpt/private/answer_key.json` (frozen; SHA-256 verified in the run manifest)

New output goes to `benchmarks/recto-vs-chatgpt/results/analysis/`; no original file is
rewritten. Hashing the frozen dataset before and after the investigation is a no-op
(`ALL_HASHES_OK = true` in the original run manifest).

## Method

`benchmarks/recto-vs-chatgpt/scripts/grade_m12.py` grades each raw answer against the
frozen key independently of Recto's own verdicts:

- numeric answers must state the key's figures (0.011 absolute tolerance, with
  rounding-tolerant comparison);
- prose answers must cover the key's required claims by content-token overlap;
- abstention is graded twice: the system's own `NOT FOUND` signal, and plain-language
  abstention ("not stated in the sources", "cannot be calculated").

Recto's claim verdicts are ignored for grading and used only to attribute failures.

## Headline result

| | Shared conversation | Fresh conversation |
| --- | ---: | ---: |
| Correct on answerable (of 30) | **12 (40.0%)** | **12 (40.0%)** |
| Partially correct | 8 | 4 |
| Incorrect | 9 | 9 |
| False abstention | 1 | 4 |
| Error | 0 | 1 |
| Unanswerable: correct abstention | 1 | 2 |
| Unanswerable: false answer | 4 | 3 |

This is materially better than the run's own headline (1/35 fully grounded) but still
far from competitive: 40% factual accuracy, and the system answered 3–4 of the 5
questions the corpus cannot answer.

## Per-question matrix

Full evidence, per question, in
`benchmarks/recto-vs-chatgpt/results/analysis/failure_matrix.md` (and `.json`).
Attributed stages, shared arm:

| Stage | Questions |
| --- | ---: |
| none (correct) | 13 |
| generation error | 7 |
| verification infrastructure | 5 |
| verifier false negative / padding | 2 |
| incomplete answer | 3 |
| retrieval narrowed to wrong document | 1 |
| incorrect abstention avoidance | 4 |

## Causes, each with evidence

### 1. Verification was serial and timed out, then failed the whole answer

12/35 answers were labelled `verification_failed` in **both** arms, with 137 (shared) and
116 (fresh) claims marked `error`. The verifier ran batches of 12 claims **sequentially**
with a 20 s deadline per call and no retry. Q03 (18 claims → two batches) and Q04 (12
claims) both timed out on every batch. Q04's nine `error` claims are verbatim quotations
from the annual reports (`Priya Raghunathan Non-executive, Audit Committee Chair 2022`)
— the verifier never returned a verdict, yet the answer was reported as unverified.

Measured: verification p50 16.7 s / p95 31.5 s (shared), 15.4 s / 36.4 s (fresh).

Fix: bounded-concurrency batches, one retry per batch, deterministic checks before the
model, and a truthful `partial` state instead of `verification_failed` when some claims
were verified.

### 2. Sentence segmentation invented unsupported claims

The splitter broke on initials, page references and numbered list labels, turning one
cited claim into a cited fragment plus a marker-less one:

- `P. Raghunathan reported ... [1].` → `P.` + `Raghunathan reported …` (no marker);
- `The FY2026 Annual Report (p. 18) states: ...` → `… (p.` + `18) states …`;
- `3. Dividend. The board approved it [3].` → `3.` + `Dividend.` + the claim.

Those fragments were counted as unsupported claims, deflating "supported claims" and
"fully grounded" without any factual error.

Measured by replaying the same 70 answers (`replay_claim_extraction.py`):

| Arm | Legacy sentences | New sentences | Legacy fragments | New fragments |
| --- | ---: | ---: | ---: | ---: |
| shared | 546 | 478 | 19 | **10** |
| fresh | 308 | 287 | 18 | **9** |

68 phantom claims disappear from the shared arm before any model call.

### 3. Correct derived calculations were rejected

Q06's growth calculation and Q08's inventory days were marked `unsupported` because the
**result** (5.1%, 67.2) does not appear verbatim on the page it cites. The verifier
tested every number in the sentence against the evidence, so arithmetic the documents
fully support was scored as fabrication.

Fix: evaluate the equation, require every non-constant operand to appear in the cited
text, and accept the result when the arithmetic holds. An invented operand still fails
(test: `50,000 / 102,880 × 365 = 177.4` stays unsupported).

### 4. Answer padding inflated the claim count

35 questions produced **534** shared claims (15.3 per answer) and 243 unsupported ones.
Q02 (a two-fact lookup) produced 21 claims, including:

> "Q3 2026 Business Review (slide 8) reports inventory and working capital figures and
> does not state the KV-440X MAWP. [5]" …

The multi-document system prompt instructed the model to "address EVERY relevant
document", and the model responded by commenting on every retrieved source, including
those that do not answer the question. Each comment is a claim that cannot be entailed
by a source that does not state it.

Fix: concise answer contract (1–3 sentences, one bullet per asked part, no source
commentary), and a multi-document instruction to cite only documents that answer part of
the question.

### 5. Retrieval was narrowed to the wrong file

Q01 — a plain factual question whose answer is on `FY2026_Annual_Report.pdf` p1 and p14 —
abstained. Decomposition extracted document hints by requiring every word of a filename
stem to appear anywhere in the question:

```
"financial", "statements", "fy2026"  ⊂  "Which audit firm signed the FY2026 financial statements…"
→ target_documents = ["Financial_Statements_FY2026.xlsx"]
```

Retrieval then searched only the workbook (best cosine 0.16) and abstained. The same
mechanism caused 2 further false abstentions in the fresh arm.

Fix: only an explicit filename/phrase may narrow scope; a narrowed search that abstains
is retried across every attached document before the user is told the answer is absent.

### 6. Exact identifiers and tabular facts were lost by ranking

- Q13: the deed's liability cap (`clause 5.1`, £750,000) was not retrieved; the answer
  said the cap was "not stated".
- Q18: the deed's 4.0% (vs the QBR's 4.5%) was not retrieved, so the reconciliation
  stopped at "deed silent".
- Q27: no cell reference was produced.

Part numbers and clause references (`KV-440X`, `F-01`, `EX-2026-03`, `clause 6.4`) are
rare strings that a bag-of-words ranker buries under topical prose.

Fix: exact-identifier retrieval (case-insensitive substring match on part numbers,
finding IDs, clause references) prepended to the fused candidate pool.

### 7. Spreadsheet formulas were read as empty cells

`parse_xlsx` used `data_only=True` only. A workbook written programmatically has no
cached formula results, so the Income Statement chunk read:

```
| Operating profit |  |  |  |  |
```

Q27 could not give `B11` because neither the cell reference nor the value existed in the
index. Sheet names survived; cell references did not.

Fix: dual-pass parsing (values + formulas), A1 references in every cell, and
`=FORMULA → value` for formula cells.

### 8. Unanswerable questions were answered

0/5 unanswerable questions declared abstention in the shared arm (1 prose abstention).
Retrieval returned 30 topically related chunks for every one of them, so the
abstention gate never fired: the questions share topic words with the corpus but lack
their target concept (engagement partner name, Leeds headcount, stock-variance recovery,
SONIA margin, Aalton price/tonne). Generation then wrote a "not disclosed" answer with
citations — often factually correct prose, but labelled `partial` rather than an
abstention, and in Q21/Q22/Q23/Q25 it asserted adjacent facts as support.

### 9. Latency came from three avoidable stages

Shared-arm p50 97.9 s: rewrite 14.6–26.5 s per turn (run for **every** follow-up turn
even when the question was standalone), generation 59.7 s (long padded answers),
verification 16.7 s (serial batches). The 25 s decomposition model call timed out on Q18,
producing `answer_status=failed` after the fallback still answered.

Fix: rewrite only for real follow-ups, instruction text split out before retrieval, a
concise answer contract, concurrent verification.

## What was *not* broken

- **Ingestion:** 10/10 documents ready, 100 pages, 329 chunks. (Spreadsheet *structure*
  was incomplete — see cause 7 — but no document failed.)
- **Citation validity:** 0 invalid markers removed; every marker pointed at a supplied
  source.
- **Tenancy, quotas, budgets:** no deviation observed; verification stayed fail-closed
  (an unverified claim was never marked supported).
- **Cost accounting:** observed $0.00 on a model priced at zero; no unknown-pricing gap
  except the one timed-out question in the fresh arm.

## Conclusion

The dominant losses were **not** hallucination. They were:

1. verifier infrastructure failures on correct, quoted claims (5–12 questions per arm);
2. claim segmentation producing marker-less fragments (68 in the shared arm);
3. answer padding multiplying claims that no single source can entail (243 unsupported);
4. retrieval scope and identifier misses (Q01, Q13, Q18, Q27);
5. unanswerable handling (0/5 declared abstentions).

The generation model did hallucinate in a minority of cases (7 questions, e.g. Q09's
rebate base, Q13's "cap not stated", Q18's "deed silent"), but most measured
"unsupported" claims were padding or verifier failure, not false facts.
