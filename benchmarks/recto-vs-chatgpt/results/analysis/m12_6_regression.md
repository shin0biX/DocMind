# M12.6 accuracy regression — question by question

- before: `benchmarks/recto-vs-chatgpt/results/recto` with `benchmarks/recto-vs-chatgpt/results/analysis-regrade/failure_matrix.json`
- after: `benchmarks/recto-vs-chatgpt/results/recovery/m12-5-live-v2` with `benchmarks/recto-vs-chatgpt/results/recovery/m12-5-live-v2/analysis/failure_matrix.json`
- questions compared: 70 records
- verdicts gained (not correct → correct): 5
- verdicts lost (correct → not correct): 11

## Verdict transitions

| before → after | count |
| --- | ---: |
| correct → correct | 19 |
| correct_abstention → correct_abstention | 10 |
| correct → incorrect | 9 |
| partially_correct → partially_correct | 9 |
| incorrect → incorrect | 7 |
| partially_correct → incorrect | 3 |
| correct → partially_correct | 2 |
| false_abstention → correct | 2 |
| false_abstention → incorrect | 2 |
| incorrect → correct | 2 |
| incorrect → partially_correct | 2 |
| error → incorrect | 1 |
| false_abstention → partially_correct | 1 |
| partially_correct → correct | 1 |

## Verdicts lost

| ID | Arm | Before | After | Retrieved before→after | Claims before→after | Chars before→after | Numeric match after | Coverage after |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Q02 | fresh_ | correct | incorrect | None→16 | 6→2 | 672→555 | False | 1.0 |
| Q11 | fresh_ | correct | incorrect | None→16 | 19→6 | 4093→2153 | False | 1.0 |
| Q14 | fresh_ | correct | partially_correct | None→16 | 11→3 | 2876→885 | True | 0.5 |
| Q19 | fresh_ | correct | incorrect | None→16 | 23→3 | 3754→1355 | False | 0.667 |
| Q32 | fresh_ | correct | incorrect | None→30 | 3→1 | 867→128 | False | 0.333 |
| Q34 | fresh_ | correct | partially_correct | None→30 | 6→2 | 1830→445 | True | 0.667 |
| Q07 | shared | correct | incorrect | None→16 | 9→2 | 2067→504 | False | 1.0 |
| Q11 | shared | correct | incorrect | None→16 | 43→5 | 5540→1647 | False | 0.75 |
| Q19 | shared | correct | incorrect | None→16 | 26→3 | 3621→1324 | False | 0.667 |
| Q28 | shared | correct | incorrect | None→16 | 21→2 | 2350→322 | False | 1.0 |
| Q32 | shared | correct | incorrect | None→30 | 7→1 | 2176→150 | False | 0.333 |

### Missed claims after

- **Q14**: The audit finding relates to the position at 30 September 2026.; The two statements are consistent once timing is taken into account.
  - The audit finding relates to the position at 30 September 2026.
  - The two statements are consistent once timing is taken into account.
- **Q19**: The £250,000 threshold belonged to superseded version 3.1.
  - The £250,000 threshold belonged to superseded version 3.1.
- **Q32**: The actual incident was storm damage at Sheffield on 18 January 2026.; The cost was £0.4m, with £0.31m recovered from insurers.
  - The actual incident was storm damage at Sheffield on 18 January 2026.
  - The cost was £0.4m, with £0.31m recovered from insurers.
- **Q34**: The KV-440X is intended for new installations requiring higher pressure.
  - The KV-440X is intended for new installations requiring higher pressure.
- **Q11**: The exception was time-limited and lapsed/expired in mid-2026.
  - The exception was time-limited and lapsed/expired in mid-2026.
- **Q19**: The £250,000 threshold belonged to superseded version 3.1.
  - The £250,000 threshold belonged to superseded version 3.1.
- **Q32**: The actual incident was storm damage at Sheffield on 18 January 2026.; The cost was £0.4m, with £0.31m recovered from insurers.
  - The actual incident was storm damage at Sheffield on 18 January 2026.
  - The cost was £0.4m, with £0.31m recovered from insurers.

## Verdicts gained

| ID | Arm | Before | After | Retrieved before→after | Claims before→after | Chars before→after | Numeric match after | Coverage after |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Q01 | fresh_ | false_abstention | correct | None→30 | 0→1 | 26→242 | True | 1.0 |
| Q10 | fresh_ | incorrect | correct | None→16 | 0→3 | 0→799 | True | 1.0 |
| Q01 | shared | false_abstention | correct | None→30 | 0→2 | 26→409 | True | 1.0 |
| Q13 | shared | incorrect | correct | None→16 | 24→2 | 3644→704 | True | 0.75 |
| Q20 | shared | partially_correct | correct | None→30 | 17→4 | 3183→571 | True | 1.0 |

### Missed claims after

- **Q13**: The earlier £250,000 cap did not meet the floor and relied on the exception.
  - The earlier £250,000 cap did not meet the floor and relied on the exception.
