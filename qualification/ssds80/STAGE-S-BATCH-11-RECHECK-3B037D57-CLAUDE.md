# Bounded same-family recheck of Stage S batch 11, revision 2, at `3b037d57`

Reviewer: Claude (Anthropic family), the checker of revisions 0 and 1 (`check-54ae4564.md`, `recheck-e75bc2dc.md`),
acting as a D3 reviewer under `source/roles/software-design/SKILL.md`. Governing SSDP 7.2.1.
- **Scope:** `e75bc2dc..3b037d57`, that is `de02f3d1` (model), `f1ba318e` (text) and `3b037d57` (rewrap). The rewrap
  is word-for-word identical to `f1ba318e`.
- **Standing:** AI-asserted review evidence, not stakeholder acceptance. No real ledger, no network, no commits.

## SERIOUS CHALLENGE

No new SERIOUS CHALLENGE. SC-SX-1 and SC-SX-2 are unchanged.

## Verdict: NO-PASS

RB1 is closed, and RN1-RN3 are applied. One new blocker, RB2, sits in the recommended adverse leg. It is a
misdescribed consequence, not a defect in accepted authority.

## New blocker

**RB2 (medium). Batch 11, C66's recommended B-i adverse leg, register row 2 and the settled aggregate case: the leg
is not realizable as described.**
- **What the batch says.** A lost adverse item-level answer "derives `COORDINATE(plan)` ... answered under route 4's
  existing settlement".
- **Why route 4's settlement does not carry over.** Route 4's condition is a standing objection. It clears when the
  objection is reassessed or relieved, or when the item changes. The new condition, "a lost adverse answer", holds
  as long as that lost record answers the item-level `REVIEW`. The item-level target is keyed on the item's work key
  and the parts' latest integrations (`items.py:1020-1035`: `{"integrated": "ITEM", "of": key, "at", "changes"}`).
  So the condition never clears while the item and its parts' integrations are unchanged.
- **What each answer of SD-54's chain then does:**
  - An `AMEND` elsewhere waits, and then "a condition that still holds derives the chain's next decision". That
    loops until the recurrence hold.
  - A `DECLINE` is open (route 4's own point, as the batch says).
  - An `AMEND` that only tightens (R1) keeps the obligation and the parts' integrations, and so, as far as the code
    shows, keeps the same answered target.
  - The only answers that complete re-execute the work: an R2 amendment or withdrawal (a new obligation), or a
    `PARTITION` on the item-level-no-part chain (new parts).
- **What the stakeholder is not told.** The principal can escape a revoked objection only by redoing an item whose
  work no one found wrong. That is the cost the batch holds against D: "the candidate, whose review and not whose
  work was found wrong, is discarded". C66 says only that the adverse members "go to the principal". The tests owed
  name "an `AMEND` of the item" without its cost.
- **The model overstates closure.** `complete` stops at the decision. The `settled` aggregate,
  `every_offered_design_closes_every_member_and_no_component_does`, therefore counts P8, P8_part and the human
  adverse member as closed under `proposed`, `Bi` and `coord`, although none of them has an established completing
  answer short of re-execution.
- **The trade-off this hides.** B-i adds no kind, but its adverse leg completes only by redoing the item. B-ii needs
  a Manual §10.2 amendment, but completes with a review. That trade-off is exactly what C66 asks the stakeholder to
  weigh.
- **Repair (any one of these):**
  - state that cost in C66 and in row 2, and label the aggregate's adverse members "reach a decision" rather than
    "closed";
  - give the leg's decision a completing answer that does not redo the work, and check its owner;
  - reweigh C66.

## Closure

| Finding | State | Basis |
|---|---|---|
| RB1 | closed | C66 recommends existing kinds only. B-ii is an alternative marked as a Manual §10.2 amendment plus a catalogue §10.2 kinds-table row, routed with W-SX1, with its sequencing ("its row binds only after that amendment is accepted"). Row 2 cites catalogue §10.2. "When rows bind" names the Manual wait for both Manual alternatives (B-ii, and C68's exclusion). |
| "No recommended branch is a Manual question" | true | C is catalogue §4.3/§8.3 under Manual §4.2. B uses `REVALIDATE` through catalogue §10.4, which Manual §10.2 and §10.4 defer to ("stated once in catalogue §10.4"). B-i uses `REVALIDATE`: Manual §10.4's "No revalidation is derived for an integrated enactment's review" names an enactment's review, and the Manual §10.2 restriction carries the same wording the batch reads. `COORDINATE(plan)` is listed in the Manual without its conditions, so a new condition belongs to the catalogue's row. C68's preference is Dispatcher selection. This holds unless RB2's repair introduces a new decision answer. |
| RN1 | applied | The `DECLINE` point is stated as route 4's own. It is reached by every option, and it is noted for the row's owner. RB2 is a different point: the new condition never clears on its own. |
| RN2 | applied | The fifteenth member, a part's pending candidate with P2's history, brings the member cases with `built` refuted to 15. The count of 27 refuted readings is consistent. |
| RN3 | applied | A `BLOCKED` pass that misses the current uncertainty now takes SD-227's `REVALIDATE` (`settled`), which kills `waits_ignore_qualifies`. |
| COORDINATE leg, as asked | partly | Its new condition is stated (lost adverse, naming no part or a part). Its holder is the plan's principal, per the existing row. What answers it is SD-54's chain. The inherited `DECLINE` gap is disclosed. The leg fails on RB2: no answer short of re-execution completes it. |
| Pinned values | correct | `c66_table`, recomputed: under `proposed`, P7, P7_stale and human_il take `REVALIDATE` and are `DISCHARGED`; P8, P8_part and human_il_adverse go to `COORDINATE`. Under `Bii`, all six take `REREVIEW` and are `DISCHARGED`. Under `coord`, all six go to `COORDINATE`. `Bii0` strands the two human members. This matches the text, subject to RB2's reading of `COORDINATE`. |

## Notes

- **RN5.** Under B-i, the `REVALIDATE` of a human's lost item-level review is "held by a human". C68's preference
  ("a judge other than any revoked review's") then means another human. Row 1 and row 2 should say so, or say what
  the preference does for a human-held `REVALIDATE`.

## Executed evidence

- **Model suite.** `run_models.py --seeds` at `3b037d57`: OK. `cases_gl_review_x` has 42 cases (18 settled, 24
  proposed), no misses, and 27 refuted readings, all reproduced. Its output differs from `e75bc2dc`'s only in that
  module's line.
- **Other checks:**
  - `finding_inventory_check.py`: 0 absent.
  - `git diff --check e75bc2dc..3b037d57`: clean.
  - The rewrap is word-identical to `f1ba318e`.
  - The draft copies of the model and the cases are byte-identical to the committed files.
- **Author's mutants.** All 36 re-run: 33 killed, 3 survive (the no-op, `refused_ignores_answer`,
  `separate_revoked_clause`). The output is identical to `draft/mutants-r2.txt`.
- **My mutants.** All 19 of mine (`check-54ae4564-work/mutants_check_r1.py`) are killed.
- **Code read at `b81769b0`, equal to `8ad1ba73`:**
  - `items.py:1020-1035`: the item-level target's keying.
  - The register's SD-54 row (`§10.2 COORDINATE`) and RR-6 row.
  - Manual §10.2 and §10.4.

## Not examined

- the code's handling of an R1 tightening of a partitioned item, and whether it can yield a fresh item-level target
  (RB2 rests on a code reading; I ran no probe);
- what a `DECLINE` on the item-level-no-part chain derives;
- everything outside `e75bc2dc..3b037d57`.
