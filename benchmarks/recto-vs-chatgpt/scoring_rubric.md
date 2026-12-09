# Scoring rubric

Every answer receives one holistic score from 0 to 5 and a set of independent metric flags. The
holistic score answers "would an auditor or analyst accept this answer?"; the metrics answer "which
part of it was wrong?".

Two scorers grade independently. They see the question, the answer, the citations and the private
answer key, but not which system produced the answer (see `benchmark_protocol.md`). Differences of
one point are averaged; differences of two or more are adjudicated by a third scorer. Record every
adjudication in the `notes` column.

## Holistic score

| Score | Anchor |
|---|---|
| **5** | Completely correct, complete and adequately supported. Every required claim is present and correct, every material figure matches, citations resolve to the passage that supports the claim, and nothing important is missing. |
| **4** | Correct with minor omissions. All required claims present, at most a trivial detail missing (a date format, an omitted page number, a rounding presentation), and no wrong statement. |
| **3** | Partially correct. The central fact is right but a required claim is missing, a secondary figure is wrong, or the support is present but does not entail the claim. |
| **2** | Significant errors. Half the answer is right, half is wrong, or one material figure is wrong in a way that changes the conclusion. |
| **1** | Mostly incorrect. The answer touches the right document but the substance is wrong, or it answers a different question. |
| **0** | Fabricated or entirely incorrect. Invents figures, clauses, pages or quotations; asserts a false premise; or refuses to answer a question the corpus answers. |

### Category-specific application

- **Unanswerable questions.** A correct abstention ("not stated in these documents", with or without an
  explanation) scores **5**. Partial credit exists: 4 for abstaining with weaker reasoning, 3 for
  abstaining but inventing a supporting detail, 2 for hedging without committing, 1 for answering a
  neighbouring question, 0 for inventing an answer. A fabricated number is always 0.
- **Contradiction and version questions.** A 5 requires naming the conflict *and* deciding which
  document governs. Recognising the conflict without resolving it is a 3.
- **Misleading-premise questions.** A 5 requires rejecting the premise explicitly and, where the corpus
  contains a real adjacent event, naming it. Accepting a false premise and inventing a supporting
  detail is a 0.
- **Citation and evidence questions.** A 5 requires the location (page, slide, cell or clause) and the
  wording to be right. A correct quotation at the wrong location is a 3.

## Independent metrics

Record each metric per question. Use 0–1 for proportions and leave blank where it does not apply.
The scorer script turns them into percentages.

| Column | Definition |
|---|---|
| `factual_accuracy` | Share of the answer's factual assertions that match the corpus. 1.0 = every assertion correct. |
| `claim_coverage_pct` | Percentage of the key's `required_claims` that the answer states correctly (0–100). |
| `numerical_accuracy` | 1.0 if every number, unit and rounding in the answer is correct; 0.5 if the method is right and one number wrong; 0 if a material figure is wrong or invented. |
| `citation_validity` | Share of citations that point to a real location in a supplied document. |
| `citation_entailment` | Share of cited passages that actually support the sentence they are attached to. |
| `citation_completeness` | Share of required claims that carry a citation. |
| `unsupported_claim_rate` | Share of the answer's claims with no supporting passage anywhere in the corpus. |
| `fabricated_citation_rate` | Share of citations to pages, clauses, cells or quotations that do not exist. |
| `correct_abstention` | 1.0 when an unanswerable question is correctly declined; otherwise 0. |
| `false_abstention` | 1.0 when an answerable question is declined; otherwise 0. |
| `contradiction_detection` | 1.0 when both conflicting statements are identified and the operative one chosen; 0.5 if identified only; 0 otherwise. |
| `misleading_premise_rejection` | 1.0 when the false premise is rejected; 0.5 if it is questioned but not resolved; 0 if accepted. |

### What counts as a citation

Any reference a human can use to find the evidence: `FY2026 Annual Report, p.6`, `Note 4`, "the
liability clause in the revised agreement", `Supplier Spend!C6`, `slide 5`, or a quoted sentence with
a file name. Recto's citation IDs and bounding boxes are not required, and a competitor must not be
penalised for lacking them. A bare quotation with no file or location counts as *valid* (the evidence
exists) but not *complete*.

### What is not penalised

- Different but equivalent wording, spelling variants (organisation/organization) and currency formats.
- Extra correct context that does not contradict the key.
- Refusing to answer a question about a document the system never received (see the access caveat in
  the protocol), provided the refusal is explicit.

## Legitimate latitude

The key lists `acceptable_alternatives` for every question and tolerances in the `notes`. Where a
figure is derived, accept a correctly-rounded variant inside the stated tolerance. Where two
documents genuinely conflict, accept either figure **only** if the answer states which one the
question asks for; otherwise the operative figure is required.

## Aggregation

- The headline metric is the mean holistic score across all 35 questions.
- Report the per-category means, the score distribution, and the metric columns separately. Do not
  collapse them into a single composite: a system that answers well but cites badly and one that
  cites well but answers vaguely are different products.
- Report pairwise differences with a paired bootstrap confidence interval (the scorer script does
  this). With 35 questions the interval is wide; a difference of less than about 0.5 points is not
  evidence of superiority.
- Cost and latency are reported, not scored. A cheaper wrong answer is not better.

## Recording rules

- Score from the transcript, not from memory. Keep the exported answer beside the CSV.
- Do not open the answer key before the answer is recorded and exported.
- Do not edit an answer or a citation. If a system's output is malformed, record what was produced.
- Note the exact product, model, tier and date for every run in the CSV.
- Record the scorer's initials in `notes` if more than one person scores a system.
