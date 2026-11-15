# Same-family check: SD-208 delta on 326305b3

Governing SSDP 7.2.1. The reviewer is a Claude subagent from the same family as the author, launched with a neutral brief on 2026-11-15. It reviewed the uncommitted delta on `326305b3` read-only, in its own copies. This record is the author's transcription of the subagent's report. The subagent's full report is in this session's transcript.

## Verdict: PASS

There is no SERIOUS CHALLENGE and no blocker.

## Checked against the code

- **The brief text is true of the code.** `judgment_bases` anchors at the record's admission position minus one (`offer_basis.py`), so the brief's admission-time anchor is accurate.
- **The judgment-window section appears exactly when the context section does.** Both are emitted under the same condition in `render.py`.
- **No brief consumer or golden file breaks.** No golden file pins the REVIEW brief's section list.
- **The new control discriminates.**
  - The bound holds before the challenge, and the premise is current in X's frame.
  - After the challenge, only `context_lost` is true; `stale_entries` is empty.
  - In a control without the premise link, X stays pending and integrates.
  - A mutant that makes every failed bound a wait fails the new test, while the sibling wait test still passes.
  - X stays ended after the challenge is withdrawn.
- **SD-208 (2) is consistent with the existing route.** A review whose own basis carries a BLOCKED or PROVISIONAL premise also ends X, and so does a PROVISIONAL premise of the bounding certificate.
- **SD-208 (3) matches `_compute`.** The record's account of `outputs`, `edited` and `untaken` is what the code computes.

## Non-blocking findings (all repaired by the author before commit)

1. SD-208 (4) stated as present fact that the work was integrated, before it was. It is reworded to say the record, the reports and the code are committed together and `codex/l8-next` is fast-forwarded to that commit.
2. SD-208 (2) said the premise challenge made the certificate non-current. In X's frame the certificate was already non-current; what fails is `bounds_on`'s requirement that the bound's record premises be current. The wording is corrected.
3. Two places were incomplete or open to misreading. Both are corrected.
   - The brief text could be read as describing the JSON shown above it, which is computed at rendering. It now says the context shown was read when the brief was rendered and is re-derived just before admission, and that a changed bound also counts as judged.
   - The draft's list of signed controls now includes the new control.

## What the subagent ran

- The L8l module with the delta: 31 tests OK.
- Two one-off controls and probes in its own copies.
- One source mutant (M1) in a separate copy.

After the repairs, the author reran the L8l module and `test_briefs`: 58 tests OK, and `git diff --check` was clean. The full suites ran before the wording repairs: SSDS 3,401 OK and Core 395 OK (`full-sd208.log`, `core-sd208.log`). Those repairs changed only one brief string constant and record text.

## Not examined

- the full suite;
- replay agreement for the new scenario;
- the historical issue-anchor divergence;
- other brief kinds;
- the Manual beyond a keyword search.

## Scientific-check answers

- **Material findings:** none beyond the above.
- **Realized results:** none. These are review-scoped fixture tests, not gate evidence. The null envelope is the one module plus the listed controls, probes and mutant.
- **Variants:** one mutant, two controls and three probes, all review probes. No selection was made among them, there is no held-out data, and nothing was changed after seeing results. None of the work was delegated or resumed.
