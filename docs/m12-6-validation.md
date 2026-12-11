# M12.6 — Accuracy recovery and verification integrity

Date: 2026-12-09. Status: **offline work complete; live experiments blocked**. No
acceptance target is claimed as met.

## 1. Accuracy regression (P0)

Method: `scripts/analyze_regression.py` re-grades both runs with the corrected
grader and diffs every question. Output: `results/analysis/m12_6_regression.md`.

70 graded records: **5 gained** a correct verdict and **11 lost** one
(9 correct → incorrect, 2 correct → partially correct). Losing 11 against gaining
5 is the measured 50% → 40% drop.

### What changed, per question

| ID | Arm | Lost because | Evidence |
| --- | --- | --- | --- |
| Q02 | fresh | The answer says the temperature range "is not stated", although the specification page contains it | answer cites three documents that are not the spec for that part |
| Q07 | shared | Answer is right (34.2%, 90 bp implied and the chair's 93 bp), the grader rejected 34.2 against 34.15 | grader rounding, fixed |
| Q11 | shared+fresh | Answer drops the "£250,000 threshold belonged to superseded v3.1" claim | 4 claims required, 2–3 covered |
| Q19 | shared+fresh | Answer drops the superseded-threshold claim and half of clause 4.6 | claim coverage 0.67 / 0.75 |
| Q32 | shared+fresh | Answer stops at "no fire is disclosed" and never gives the storm-damage facts | 1 of 3 claims covered |

The common cause is answer shape, not retrieval: retrieved chunks per question did
not fall (16–36 in both runs), but answers shrank by 40–70%
(Q11 5,540 → 1,647 chars, Q19 3,753 → 1,355, Q32 867 → 128) and claim counts fell
with them (43 → 5, 23 → 3). The M12.5 system prompt asked for "one to three short
sentences", "one short bullet per part", and "cite the smallest set of sources;
one is enough". The model obeyed: it answered the first part, dropped the rest of a
multi-part question, and said a fact was missing because the two sources it chose
did not carry it.

### Fix

`SYSTEM_PROMPT` in `backend/app/routers/chat.py` now:

1. requires every part of a multi-part question and every requested figure, date,
   name or clause, with one bullet per part;
2. tells the model to read the rest of SOURCES before saying a value is missing;
3. requires the nearest supported fact when the question assumes something the
   documents do not contain or contradict, instead of stopping at "not stated";
4. keeps the citation rule but drops the artificial "one is enough" cap.

The prompt is guidance only. Verification still runs on the produced text.

### Manual audit of the grader

Q07 was checked by hand against FY2026 p. 8 ("Gross margin 34.2%") and the chair's
statement ("declined 93 basis points to 34.2%"): the answer is correct and the
grader was wrong because 34.15 rounded to one decimal is 34.2. The grader now
accepts the rounded form. Q11, Q19 and Q32 were checked against the source pages:
the required claims are genuinely absent from those answers, so those verdicts
stand. This audit changed one verdict, not the direction of the result.

**Not measured:** the effect of the prompt change on live accuracy. The provider
refuses every generation call (§5).

## 2. False support (P0)

M12.5 recorded 32 supported claims inside answers that factual grading called
wrong, 34.4% of all supported claims. Sources: **23 from the quotation shortcut**,
**9 from the entailment model**.

### What the quotation shortcut accepted

- A sentence with one verbatim quote and an invented figure
  ("…and the payout was GBP 9,400,000").
- A sentence that quotes an outdated term and asserts it governs now.
- Negative sentences: "The documents do not state X, namely [quote]" — a passage
  cannot prove absence, yet the quote made the claim "supported".
- Correct figures attached to another entity or contract name (Q18's 4.5% and
  £841k reconciliation).

### Changes in `app/services/verify.py`

1. **Decisive checks run before any shortcut.** A missing number or money amount is
   `unsupported` and the model cannot overrule it; a quotation elsewhere in the
   sentence no longer vouches for it.
2. **Entity attribution.** When a claim names an identifier (`KV-440X`,
   `EX-2026-03`, `FY2026`) or, for money claims, a proper noun, the sentence that
   holds the figure must name it too. Whole-token matching, so `KV-440X` never
   satisfies `KV-440`. Failures are `partial`, never `supported`.
3. **Absence claims are never supported by a passage.** "The documents do not
   state X" is `partial` with an explicit reason, and `candidates()` in
   `entailment.py` no longer sends it to the model, which used to answer
   "supported" because the passage looked consistent.
4. **Arithmetic proves only what it grounds.** A derived figure is accepted when
   every operand is in the cited text and the rest of the sentence is grounded;
   correct maths over an operand that is not cited (18.7m × 4.5% = 841k) is
   `unsupported`.
5. **Quotation counts only inside a grounded sentence.** The part of the sentence
   outside the quote must be covered by the evidence; a citation frame
   ("The report states:") is ignored, an unrelated assertion is not.

Fail-closed behaviour is unchanged: errors and malformed replies are still `error`,
and `error` is never counted as support.

### Measured effect (offline, labelled set)

`evals/claims.jsonl` grew by six adversarial cases (two entity swaps, a quote with
an invented figure, maths over absent operands, an absence claim, a genuine quote).
Lexical layer, 44 cases:

| | Before | After |
| --- | ---: | ---: |
| Accuracy | 50.0% | 53.7% |
| False support | 28 | 25 |

All three new adversarial cases that were falsely supported are now refused. The
remaining lexical false support sits in `negation` (9), `entity_swap` (7) and
`contradiction` (5), which is why the entailment model exists in hybrid mode; those
categories are not decidable by word and number checks. **The live false-support
number cannot be re-measured while the provider is blocked.**

## 3. Structured abstention (P1)

`scripts/analyze_sufficiency_live.py` replays the gate against text parsed from the
frozen corpus (82 passages, 35 questions):

- unanswerable questions flagged: **0 of 5**
- answerable questions wrongly blocked: 0 of 30

So the gate cannot separate these questions: every word of "engagement partner" or
"price per tonne" appears somewhere in the corpus, just never attached to the asked
entity. A relation-proximity check (`relation_gaps`, entity within 10 tokens of an
attribute) was wired in and measured: it flagged none of the five either, because
the entity names sit near topical words such as "audit". That branch was removed
rather than shipped as unproven behaviour.

What did change: **abstention now follows the answer text.** If the first line of
an answer says the documents do not state the fact, the response reports
`abstained: true` (SSE `citations` and `done` events, stored grounding, usage), and
the Ask panel shows the NOT FOUND state instead of a normal answer. This makes
fully answerable, partially answerable and unanswerable distinguishable in the
product for the first time: partial answers keep their citations, abstentions are
marked, and the three are counted separately by the benchmark.

Test: `TestAbstentionFlag` (3 cases) plus the 44-case labelled set.

## 4. Latency (P1)

From the 70 recorded answers in `results/recovery/m12-5-live-v2`
(`results/analysis/m12_6_latency.json`):

| Measure | Median | p95 |
| --- | ---: | ---: |
| Total wall time | 28,279 ms | 50,888 ms |
| Time to first token | 25,626 ms | 44,260 ms |
| Pre-generation (routing, retrieval, as observed) | 98 ms | 129 ms |
| First token minus pre-generation | 25,542 ms | 44,147 ms |
| Stream window (first → last token) | 669 ms | 3,853 ms |
| Verification | 15 ms | 10,162 ms |

Application overhead before the model is called is **0.3%** of the wall time. The
25.5 s sits inside the provider call: queue plus prompt processing of a median
7,234-token prompt on a free model. No application change can meet a 15 s median
while that first-token wait remains; shortening the prompt and choosing a faster
model are the only two levers, and both need live measurement.

## 5. Blocked experiments

Both are blocked by the provider account, reproduced directly through the
provider interface (not through the harness):

- `iceman-contributor-free`: HTTP 400, "Every provider serving this model trains on
  request data. Turn on 'Allow paid endpoints that train on request data'".
- `deepseek-v4.1-flash`, `deepseek-v4-pro`: HTTP 429, "OpenCode Go usage limit
  reached (monthly, resets in 7h 26m)".

**Model ablation: not run.** Nothing was measured, so nothing is reported. The
harness is ready: identical retrieval evidence per question for the generation
comparison, identical claims for the verifier comparison, a 10-question fixed
subset (`Q01,Q02,Q06,Q08,Q12,Q18,Q21,Q24,Q27,Q32`), and `--max-tokens 250000` as
the spending cap. `deepseek-v4-pro` and `deepseek-v4.1-flash` have no entry in
`backend/prices.json`, so their cost would be recorded as unknown, not estimated.

**Re-run of M12: not run** for the same reason. The independent holdout stays
frozen and untouched; it will only be run after a configuration is selected.

## 6. Validation

| Check | Result |
| --- | --- |
| Backend suite | 434 passed, 1 skipped, 1 failed (`test_soffice_timeout_kills_the_process_group`, passes alone in 9 s) |
| `ruff check backend evals scripts` | clean |
| Frontend `tsc --noEmit`, `eslint`, 17 Vitest, `vite build` | clean |
| Compose rebuild (api, worker, web) | built, 5/5 healthy, `/readyz` 200 |
| Labelled claim set | 44 cases, accuracy 53.7%, false support 25 (lexical layer) |
| Sufficiency probe | 0/5 unanswerable flagged, 0/30 answerable blocked |
| Live accuracy / false support / entailment | **not measured** (provider blocked) |

The one failure is the known `soffice` timeout test; it passed alone before and
after the change and is unrelated to verification.

## 7. What the next run must measure

1. Re-grade a fresh 70-answer run with the corrected grader and this prompt.
2. Record false support as claims passed by the verifier inside answers graded
   wrong (`scripts/acceptance_report.py` already computes it).
3. Run the 10-question ablation with the documented caps, then the M12 re-run, then
   freeze and run the holdout once.

## 8. Open limitations

1. The prompt fix is untested live; accuracy could still be below 50%.
2. Entity attribution works at sentence granularity. A compound sentence that names
   two models and two pressures can still pair them wrongly (found while writing
   the tests).
3. Absence claims are `partial`, not `supported`. Anything that needs absence
   proven must check the whole corpus; the verifier does not, and the sufficiency
   gate cannot yet tell these questions apart.
4. Table-only evidence still degrades: a row without headers can satisfy word and
   number checks while proving nothing (case `m10` in the labelled set).
5. Latency target is out of reach with the current provider; a faster model or a
   smaller prompt has to be measured first.

## 9. Model ablation — partial live runs (recorded 2026-12-11)

Two runs sit untracked under `results/ablation-m12-6/` (`flash-flash` at
2026-12-09T21:32Z, `pro-flash` at 21:39Z; tags `m126-abl-*`), each with 10
recorded answers over the fixed 10-question subset and zero request errors
and zero verifier errors. **Timing caveat:** both runs started before the
M12.6 hardening commit (`9165572`, 22:22 IST), i.e. they measured the
pre-hardening stack (old prompt, old verifier), not the code described
above. They are a baseline for the post-change re-run, not a verdict on it.
Graded with the corrected grader (`grade_m12.py`) and the acceptance
script; outputs under each run's `analysis/`.

| Metric (10-Q subset, shared arm) | flash-flash | pro-flash |
| --- | ---: | ---: |
| Factual accuracy (answerable) | 37.5% | 37.5% |
| Supported claims | 16/43 (37.2%) | 17/44 (38.6%) |
| Citation validity | 100% | 100% |
| Abstention accuracy | 100% (2/2) | 100% (2/2) |
| False support | 6.2% (1 claim) | 29.4% (5 claims) |
| Verifier failures | 0% | 0% |
| Median wall / p95 | 26.2 s / 56.6 s | 22.2 s / 51.2 s |
| Ingestion | 10/10 | 10/10 |

Notes:

- `failure_stage=generation_error` on Q18/Q32 in both arms is the grader's
  "answer does not contain the key's facts" label, not a request failure;
  both answers are substantive and retrieved 16–30 chunks.
- The pro generation model produced longer, more confident answers and
  more false support (5 claims) than flash (1 claim) on this subset.
- Neither run meets the acceptance targets (accuracy 90%, supported 95%,
  latency 15 s median) — expected: they predate the M12.6 fixes and run on
  the free-tier provider whose first-token wait dominates latency (§4).

**Still not measured:** the same ablation on the post-M12.6 code, the full
70-question re-run, and the frozen holdout. Those need the provider limits
cleared and the stack rebuilt; no numbers are claimed for them.
