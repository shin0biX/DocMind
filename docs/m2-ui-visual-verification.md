# M2 claim-verification UI — visual verification

**Date:** 2026-12-06
**Build inspected:** `main` at `0f1086a` plus the uncommitted fixes described below (Vite dev server, `127.0.0.1:5173`, API `127.0.0.1:8000`, 1440×960 and 390×844).
**Method:** real Chromium session against the running app, driven through the browser panel; every state was produced by a real `/chat` request except where noted. Screenshots are in `docs/assets/m2-ui/`. DOM text was read after each answer to check labels the screenshots cannot show precisely.

Test document: `clauses.txt`, a one-page services-agreement summary uploaded through the real pipeline:

> TERM … 24 months commencing 1 February 2026 · TERMINATION … 30 days written notice · LIABILITY … USD 2,000,000 cap, no indirect loss · CONFIDENTIALITY … five years · GOVERNING LAW … Delaware · PAYMENT … net 30.

Questions were chosen so the verifier could disagree with the model on purpose (computed FX amounts, computed end dates, questions with no source).

## States inspected

| # | State | How produced | What was on screen | Verdict |
|---|---|---|---|---|
| 1 | Fully supported | "What is the liability cap and does it cover indirect losses?" | `GROUNDED 2/2 CLAIMS` in the success pill, two sentences each ending in `[1]`, citation chip `[1] P.1`, one EVIDENCE USED card, page tile HIT | correct — `01-supported-narrow.png` |
| 3 | Unsupported statement | "When does the initial term end?" (model computes 31 January 2028, absent from the text) | notice `1 STATEMENT NOT VERIFIED AGAINST THE CITED SOURCES`, sentence kept verbatim, `GROUNDED 0/1 CLAIMS` | correct after fix; before the fix this said `NO SOURCE` although the sentence cites `[1]` — `02-before-fix-no-source-mislabel.png`, `03-unsupported-not-supported.png` |
| 4 | Verifier failure (UNVERIFIED) | temporary API restart with `VERIFY_TIMEOUT_SECONDS=0.001`, then a confidentiality question | `UNVERIFIED` badge, reason `verification timed out after 0s`, `GROUNDED 0/1 CLAIMS` (amber), separate `1 UNVERIFIED` pill | correct — `04b-verifier-failure-scrolled.png` |
| 5 | Multiple unsupported | "Liability cap in euros at 1.10 and pounds at 1.25" (both computed) | `2 STATEMENTS NOT VERIFIED…`, two `NOT SUPPORTED` rows, `GROUNDED 0/2` | correct — `05-multiple-unsupported.png` |
| 6 | Mixed | cap + euro equivalent + governing law (one computed claim) | `GROUNDED 2/3 CLAIMS`, `NOT SUPPORTED` row for the computed euro amount only | correct — `06-mixed-claims.png`; Evidence Inspector shows `0/2 VERIFIED` with the same two rows — `06c-evidence-inspector-view.png` |
| 7 | No source / abstained | "What was the company's annual revenue in 2024?" | `NOT FOUND IN THIS DOCUMENT`, `0 tokens · $0.0000`, no citations, no claim rows | correct — `07-abstain-no-source.png` |
| 9 | Verification in progress | captured mid-stream during a supported answer | status line `CHECKING CLAIMS AGAINST SOURCES` above the streaming answer, no claim rows yet, composer shows STOP | correct, though see issue 1 — `09-verification-in-progress.png` |
| 10 | Error and retry | a conversation from a previous process was still referenced after an API restart (`POST /chat` → 404) | raw `API 404` box above the composer, no retry affordance | fixed: message is now `CONVERSATION NO LONGER EXISTS · ASK AGAIN TO START A NEW ONE` and the stale conversation is dropped so the next RUN succeeds — `10-error-raw-api-404.png` (before) |
| — | Narrow layout | 390×844 viewport | page map scroller + viewer fill the screen, the Ask/Evidence panel is the next block on the page; tabs wrap to two rows; excerpt and notice wrap without horizontal overflow | usable, see limitation 2 — `11-mobile-evidence.png`, `11b-mobile-sheet.png` |

**2. Partially supported** could not be produced by the live model. Every prompt that tried to make it hedge ("…the sources do not state that the cap is reviewed annually [1]") produced a *supported* negative statement, and every unhedged computed value produced a numeric mismatch, which M2 deliberately classifies as `unsupported`. The partial presentation is therefore verified by the new component test (`separates a partly supported claim from one with no source`) and by the existing verifier tests, not by a screenshot. Recorded as a limitation, not as visually verified.

**8. Invalid markers filtered during streaming** was not reproduced visually: the model refused to emit `[9]` even when instructed to ("never use [1]"), so no invalid marker ever reached the client. The filter itself is covered by existing backend tests and by the M2 telemetry (`invalid_markers`). The live run did expose a *different* marker problem — see issue 2.

## Issues found and fixed

1. **Stale verification status.** `statusLine` was set for every `status` event and never cleared, so `CHECKING CLAIMS AGAINST SOURCES` stayed above a finished answer. It is now cleared on `citations` and `done`; the header returns to `READY`.
2. **A cited claim labelled `NO SOURCE`.** `split_sentences` splits after the full stop, so `…on 30 days written notice. [1] Termination for cause…` put the marker at the *start* of the following sentence. The first, correctly cited sentence was reported with `markers: []` and shown as `NO SOURCE`. The splitter now moves leading markers back onto the preceding sentence (new test `test_marker_opening_the_next_sentence_stays_with_its_own_clause`, plus existing marker-only fragment cases). Badge labels are now: `UNVERIFIED` (verifier error), `NOT SUPPORTED` (cites a source the evidence does not back), `NO SOURCE` (no citation at all).
3. **Partial claims were shown as ordinary supported text.** `Ask` listed only `unsupported`/`error` claims, so a `partial` verdict was invisible while `GROUNDED 1/2` disagreed with the answer. Partial claims now get their own notice block, a `PARTIAL` badge and the verifier's reason, and the Evidence Inspector shows a `N PARTIAL` pill.
4. **Green success pill for a failed answer.** `GROUNDED 0/1 CLAIMS` used the success palette. It is now amber whenever not every claim is supported.
5. **Raw `API 404`.** A deleted/expired conversation produced a bare `API 404`. The app now clears the dead conversation, explains it in one line and lets the next RUN start a new conversation.
6. **Markdown syntax inside claim rows.** Claims arrive with the answer's Markdown (`- **Euro equivalent…**`), which the notice and inspector rendered literally. Emphasis and the leading list dash are stripped for display only; the stored answer is untouched.

## Observations left alone (not M2 regressions, or out of scope)

- Under 1024 px the right panel is a stacked block rather than an overlay bottom sheet with a drag handle (design spec §11). It scrolls into place and is usable; changing it is a layout task, not a verification fix.
- The abstain box uses a dashed border rather than a hatch pattern, and the Page Map legend reads `MATCHED/WARM/VIEWING` rather than the spec's legend text. Existing design choices.
- Long answers simply extend the panel's scroll area; no overflow, clipping or duplicated notices were seen while streaming.

## Checks run

- `npx tsc --noEmit` clean; `npx vitest run` 15 passed (new partial/badge test included).
- `uv run ruff check backend evals` clean; `PYTHONPATH=backend uv run pytest -q` 163 passed, 1 skipped (live verifier gate) — includes the new marker-attribution test.
- Live: the states above were each produced by a real `/chat` request against the local model; the verifier-failure state used a temporary API restart with `VERIFY_TIMEOUT_SECONDS=0.001`, restored to the normal configuration afterwards.
