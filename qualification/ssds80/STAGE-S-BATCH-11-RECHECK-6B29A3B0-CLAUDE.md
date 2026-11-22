# Bounded same-family recheck of Stage S batch 11, revision 3, at `6b29a3b0`

Reviewer: Claude (Anthropic family), the checker of revisions 0 to 2 (`check-54ae4564.md`, `recheck-e75bc2dc.md`,
`recheck-3b037d57.md`), acting as a D3 reviewer under `source/roles/software-design/SKILL.md`. Governing SSDP 7.2.1.
- **Scope:** `3b037d57..6b29a3b0`, that is `f25ce2f2` (the model) and `6b29a3b0` (the text).
- **Standing:** AI-asserted review evidence, not stakeholder acceptance. No real ledger, no network, no commits.

## SERIOUS CHALLENGE

There is no new SERIOUS CHALLENGE. SC-SX-1 and SC-SX-2 are unchanged.

## Verdict: PASS

RB2 and RN5 are closed. **There is no further blocker on the adverse-leg mechanism, or anywhere else in scope.** Two
notes follow, both on wording and labels, none on design.

## Closure

| Finding | State | Basis |
|---|---|---|
| RB2 | closed | C66 is split. (a), the passing leg, is B-i, unchanged. (b), the adverse leg, recommends B-ii's `REREVIEW` and says plainly that it needs a Manual §10.2 amendment and a catalogue kinds-table row, routed with W-SX1. Until then the leg is a disclosed fail-closed strand. `COORDINATE(plan)` now is (b)'s alternative, and RB2's cost is stated in full: R2, withdrawal or `PARTITION` re-executes the work; an `AMEND` elsewhere loops; a `DECLINE` is route 4's open point; the R1 reading rests on code, not a probe. The model no longer counts those members as closed. `unclosed_members_table` labels them "reaches a decision" under `Bi_coord`, `coord` and `D_route`, and "stranded, fail-closed, until the amendment" under `interim`. The settled §10.3 case holds for the recommended design "after the amendment only", as the text says. |
| RN5 | closed | Rows 1 and 2, B-i and `c68_table` say that for a human-held `REVALIDATE` the preference means another authenticated human. |
| Decision boundary | true | "One recommended branch is a Manual question" is accurate. "When rows bind" says (b)'s part of row 2 binds only after the amendment, and C68's alternative waits the same way. Row 2's column cites §10.2's kinds table "for (b), after the Manual §10.2 amendment". No stale "no recommended branch" or "existing kinds only" claim remains; the one surviving mention is a historical correction note. |
| Neutrality | faithful | No alternative is refuted. `interim`, `Bi_coord`, `coord`, `Bii` and `D_route` are computed and pinned. "Not available: B-i's `REVALIDATE`" is a fact, not a refutation, since `REVALIDATE` cannot take an adverse answer. The costs are stated on both sides: (b)-recommended carries a Manual amendment and a longer strand (C69: "longer than the rest"); `COORDINATE` now re-executes the work. |
| Interim fail-closed | true, with RN6 | My probe at `b81769b0` (`check-54ae4564-work/probe_check_interim_exit.py`) follows P8's history. After revocation the item and the item-level `REVIEW` are `OPEN`. A bound reviewer `PASS` is refused `OBLIGATION_ANSWERED`. Nothing discharges wrongly. |
| Pinned values | correct | `c66a_table`: under `proposed`, P7, P7_stale and human_il take `REVALIDATE` and are `DISCHARGED`; under `Bii`, `REREVIEW` and `DISCHARGED`; under `coord`, a decision only. `c66b_table`: under `proposed`, the three adverse members take `REREVIEW` and are `DISCHARGED`; under `interim` they are stranded with the item `OPEN`; under `Bi_coord` and `coord`, a decision only; `Bii0` strands the human member. This matches the text. |

## Notes

- **RN6. The interim is not "cannot pass".** The batch says the item "stays `OPEN` and cannot pass" (C66 (b)) and
  "leaves the item unable to pass" (the recommendation). In the same probe, after the revoked `NO_PASS`, an
  authenticated human's unbound covering item-level `PASS` is admitted (`ACCEPT`) and discharges the item, while the
  revoked record stays the answer. This is P12's exit at item level: a legitimate human judgment outside
  derivation, not a wrong discharge, so the fail-closed claim stands.
  - **Fix:** say "cannot pass by any derived route; an authenticated human's unbound covering review remains an exit
    outside derivation (P12)".
  - **Why it is only a note:** the overstatement makes the recommended interim look harsher than it is, not easier.
    It manufactures no closure and changes no mechanism.
- **RN7. The model's "decision only" label is too broad.** `complete` returns "decision only" for any item-level
  `COORDINATE`. That includes route 4's decision on a standing adverse review, where an `AMEND` that fixes the
  findings, reassessment or relief can clear the condition. No case completes that state, so no value is affected.
  - **Fix:** restrict the label to the lost-answer conditions.

## Executed evidence

- **Model suite.** `run_models.py --seeds` at `6b29a3b0` passes. `cases_gl_review_x` has 44 cases (18 settled, 26
  proposed), misses 0, and 27 refuted readings, all reproduced. Its output differs from `3b037d57`'s only in that
  module's line.
- **Other checks.** `finding_inventory_check.py` finds none absent, `git diff --check 3b037d57..6b29a3b0` is clean,
  and the diff touches the status line, batch 11 and its §Checks entry only.
- **Drafts match.** The draft copies of the model and the cases are byte-identical to the committed files.
- **The author's 39 mutants.** 36 are killed and 3 survive: the no-op, `refused_ignores_answer` and
  `separate_revoked_clause`. The output is identical to `draft/mutants-r3.txt`.
- **My 19 mutants.** All 19 are killed (`check-54ae4564-work/mutants_check_r3.py`), with the two B-i mutants
  re-targeted to the split branch.
- **The probe.** `probe_check_interim_exit.py` ran on `b81769b0`, whose code is identical at `8ad1ba73` and
  `6b29a3b0`.

## Not examined

- the code path of an R1 tightening of a partitioned item (still a code reading);
- what a `DECLINE` on the item-level-no-part chain derives;
- the later Manual batch's amendment text;
- everything outside `3b037d57..6b29a3b0`.
