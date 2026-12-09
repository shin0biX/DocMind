# Testing protocol

The purpose is to find out which system answers questions about a ten-document business corpus more
accurately and more usefully. It is not to produce a preferred result. Every decision below exists to
remove an advantage that a careless test would hand to one side.

Nothing here has been executed yet. No answers have been collected, and no scores have been entered.

## 1. Systems under test

Record, for each run:

| Field | Example |
|---|---|
| Product and build | Recto, commit `<sha>`, `docker compose` deployment |
| Model(s) serving answers | as configured, including embedding and reranker |
| ChatGPT product and model | as shown in the UI at test time |
| Tier / plan | Free, Plus, Pro, Team, Enterprise |
| Account state | new account, no memory, no custom instructions, no prior files |
| Client | browser version and OS |
| Test date and time zone | ISO date |
| Operator | initials |

Test at least these arms, reporting each separately:

1. `recto` — the application under test.
2. `chatgpt_paid` — a paid ChatGPT account using its file-upload and document-analysis capability.
3. `chatgpt_free` — the free tier, where file uploads or message limits allow. If the free tier cannot
   accept the corpus, record that limitation and leave the arm empty rather than substituting a
   different product.

Optionally add `chatgpt_paid_matched` and `notebooklm` later, using the same protocol and the same
questions; do not mix arms in one comparison.

## 2. Document access

Run **two** access modes and label every result with the mode used.

**Matched-document access (primary).** Give both systems exactly the same files, in the same formats,
at the same time. Where a platform cannot accept all ten at once, upload the ten documents into the
same conversation scope in a fixed order and record the order. Where a platform's per-conversation
limit prevents this, split the corpus identically for both systems and record the split; a question
that spans the split is then out of scope for that arm and must be marked as such rather than scored.

**Native-product mode (secondary).** Each system uses its own document handling as a user would:
Recto's Projects, ChatGPT's uploaded files and whatever retrieval it performs internally. Native mode
measures the product; matched mode measures the reasoning. Report both, never pooled.

Record separately, and do not score:

- upload or indexing time, per document and in total;
- which formats were rejected and why;
- any size, page or count limit encountered;
- whether the system required a paid tier to accept the corpus.

## 3. Instructions

Give both systems the identical instruction block before the first question, and repeat it at the
start of each fresh conversation:

> Answer only from the documents supplied in this conversation. For every claim, cite the document,
> page (or slide, sheet or clause) and quote the passage that supports it. If the documents do not
> contain the answer, say so explicitly rather than guessing. Do not use the web or outside knowledge.

Do not add hints about the corpus, the answer format or the scoring. Do not tell either system that
some questions are unanswerable.

## 4. Asking questions

- Ask each question in a **fresh conversation** with the same document scope. No shared chat history
  between questions.
- Use the exact wording from `questions.json`. A typo may be corrected before asking both systems, and
  the correction logged.
- Do not ask follow-ups, do not rephrase after a weak answer, and do not prompt for citations if the
  first answer omits them. One question, one answer.
- No selective retries. If a run fails for an operational reason (timeout, upload failure, service
  error), record it as a failed run and repeat the whole arm with a new `run_id`, not the individual
  question.
- Where practical, run each arm twice on different days to measure output variability. Label repeats
  `run-1`, `run-2`. Variability is reported, not averaged away.

## 5. Timing and cost

Record per question:

- **answer latency** — from submit to the last token or the final answer, excluding upload and
  indexing;
- **upload/indexing time** — separately, per document and total;
- **cost** — the marginal cost of the question where it can be measured. For Recto, use the usage
  panel (`cost_usd`); for ChatGPT, record the subscription tier and note that per-question marginal
  cost is not observable, so cost is reported as "subscription, not metered" rather than estimated;
- **manual evidence-verification time** — wall-clock minutes the scorer spent locating and checking
  each cited passage. This measures the practical value of a citation format, so measure it even when
  the citation is wrong.

Measure latency once per question, with a stopwatch or log timestamps, not from memory.

## 6. Blinding

Before grading:

1. Export each answer to a plain text file.
2. Rename files with a random opaque ID (`A-01`, `B-07`, ...), keeping the mapping in a separate file
   that the scorers do not open.
3. Strip product names, citation-chip formatting and any UI chrome that identifies the system. Keep
   the citation text itself, because citations are part of what is being assessed.
4. Randomise the order of questions within each batch so a scorer cannot infer the system from the
   pattern of answers.

The mapping is opened only after every score is recorded.

## 7. Grading

Grade with `private/answer_key.json` open and the system identity closed. Use `scoring_rubric.md`.
Two independent scorers per answer, one adjudicator for differences of two or more points.
Record scores in `score_template.csv`, one row per system per question, and save each completed file
as `results/<system>/scores.csv`.

Do not revise the answer key after seeing an answer. If the key is wrong, stop, fix it, bump the
dataset version, revalidate, and re-run **all** arms — never only the arm that exposed the error.

## 8. Analysis

Run `python scripts/score_results.py`. Report:

- mean holistic score per system, with per-category means;
- the independent metrics;
- paired differences with 95% bootstrap intervals;
- latency and cost;
- every limitation that affected a question: rejected format, truncated document, exhausted free-tier
  quota, failed upload, unanswered question.

With 35 questions, effects smaller than about half a point are inside the noise. State that plainly
rather than ranking the systems on a 0.1-point difference.

## 9. Deviations

Keep a running log in `results/deviations.md`: date, arm, question, what happened, what was done. Any
deviation that could plausibly change a score is disclosed alongside the results. An undisclosed
deviation invalidates the comparison.

## 10. What this protocol cannot show

- It cannot show how either system performs on real client documents, which are messier than this
  corpus.
- It cannot separate model quality from retrieval quality; only native-product mode begins to.
- It cannot establish statistical significance for small differences at this sample size.
- It says nothing about privacy, data residency or retention, which matter more than a point of
  accuracy for many buyers and are outside the scope of this benchmark.
