# M12.2 — Claim segmentation replay (no model calls)

Same recorded answers, old vs new sentence rules. A *fragment* is a sentence
with no citation marker that cannot stand as a claim (1-3 words or no terminal
punctuation); those were previously counted as unsupported claims.

## shared_conversation

- recorded claims: `537`
- legacy splitter: `546` sentences, `19` fragments
- new splitter: `478` sentences, `10` fragments

- Q01: fragments `1` -> `1`, sentences `1` -> `1`
- Q05: fragments `1` -> `1`, sentences `6` -> `6`
- Q09: fragments `1` -> `0`, sentences `30` -> `26`
- Q10: fragments `4` -> `4`, sentences `44` -> `26`
- Q11: fragments `3` -> `3`, sentences `43` -> `27`
- Q13: fragments `2` -> `0`, sentences `24` -> `18`
- Q15: fragments `2` -> `0`, sentences `20` -> `18`
- Q19: fragments `2` -> `0`, sentences `28` -> `26`
- Q26: fragments `1` -> `0`, sentences `9` -> `8`
- Q33: fragments `1` -> `0`, sentences `36` -> `35`
- Q35: fragments `1` -> `1`, sentences `12` -> `12`

## fresh_conversation

- recorded claims: `296`
- legacy splitter: `308` sentences, `18` fragments
- new splitter: `287` sentences, `9` fragments

- Q01: fragments `1` -> `1`, sentences `1` -> `1`
- Q05: fragments `2` -> `2`, sentences `17` -> `17`
- Q06: fragments `1` -> `0`, sentences `22` -> `10`
- Q07: fragments `2` -> `0`, sentences `13` -> `11`
- Q11: fragments `2` -> `1`, sentences `20` -> `19`
- Q12: fragments `1` -> `1`, sentences `1` -> `1`
- Q13: fragments `2` -> `2`, sentences `18` -> `18`
- Q16: fragments `2` -> `0`, sentences `14` -> `12`
- Q18: fragments `1` -> `1`, sentences `1` -> `1`
- Q19: fragments `2` -> `0`, sentences `25` -> `23`
- Q20: fragments `1` -> `0`, sentences `9` -> `8`
- Q30: fragments `1` -> `1`, sentences `1` -> `1`

