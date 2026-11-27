(Saved by the coordinator from the analyzing subagent's final message; content as reported.)

# F-REBASE-REVIEW-1: Claude D4 analysis (governing SSDP 7.2.1)

I reproduced the finding on 594cb7db. **The owners conflict, so I did not patch, as the handoff requires.** No source changed, nothing was committed, there is no bundle (there are no commits), no push, no network, no real ledger, 1 job, no full suite.

## SERIOUS CHALLENGE SC-F-REBASE-REVIEW-1

**The predicate.**
- Setting: a pending carrier `X` at an admitted head `n`, with `D_n[X]` existing and no own-unit move (I2).
- Let `W0` be `W` fixed by `id(X)` in its base frame (`Judgment._transformation_work(X, None)`), and `Wn` be `W` recomputed over `M_n(X)` (`_transformation_work(X, n)`).
- If `Wn ≠ W0`, then `Judgment.supports_integration(r, n)` is false for **every** review `r` of `X`. Judged content is a fact of the target, not of the basis.
- So `engine.review_codes` returns `STALE_RETAINED` for every integration at `n`, and no basis can change that.

**Why the rescope case strands.**
- s1's terms change, so its revision changes: `bc30…` becomes `cdea…`, because `TreeView.content` hashes per term.
- No PASS review is admissible:
  - one citing `W0` is refused `REF_REVISION`;
  - one citing the frame's revision is refused `REVIEW_BASIS_MINIMUM`;
  - with `REF_REVISION` lifted (variant V2 below), it is refused `STALE_BASIS`.
- So `REVIEW(X)` stays unmet.
- `OBLIGATION_PREDICATE_UNMET` comes from `legality.request_codes` (the claimed item predicate), not from `pending_codes` (shown by D2).
- That makes the refusal non-merit under F35. No I1 end fires, so `X` strands; only an adverse human judgment ends it.

**Candidates 1 and 2 cannot make X integrate.** I tested both as throwaway in-process monkeypatches; no file changed.
- **V1 (candidate 1):** `covers_outputs` forced true, so the minimum reads the renewed frame.
  - The renewed PASS review is admitted, but its judged `W` is still `W0`.
  - The integration is refused `('STALE_RETAINED',)` alone, which is a merit refusal, so `X` ends (end 2).
  - So candidate 1 spends a human PASS and then ends `X`.
- **V2 (candidate 2):** step 2's revision check bypassed for `REVIEW`.
  - The `W0` review is refused `STALE_BASIS`: the output entry is satisfied only at the merged revision (§7.3).
  - The integration is still refused `(OBLIGATION_PREDICATE_UNMET, STALE_RETAINED)`.

**Byte-preserving refinement control.**
- The concurrent change adds a part `pa` of s1 over `pkg/a.py`. s1's triple is unchanged and there is no own-unit move.
- `Wn = {pa, s1}` and `W0 = {s1}`.
- The first integration is refused `STALE_RETAINED`, a merit refusal, so `X` ends.
- A renewed PASS review is admitted afterwards but cannot support an integration.
- So any head structural change that relabels `X`'s work makes `X` unintegrable. That contradicts the integration design I2's bullets.

**Owners in conflict.**

1. Owners that say X cannot integrate and the item takes a new iteration:
   - Manual §5.10 (b): "`W(j)` is fixed by `j`'s target … the judgment does not support that integration, and the item takes a new iteration".
   - Catalogue §10.4, pending-candidate routes: "a rebase over a change to one of the candidate's own changed units, or an integration refused for stale retained units (§8.3 step 7), is a new iteration".
   - Catalogue §8.3 step 7 (`STALE_RETAINED`).
   - G2 revision 11 row 3 / SD-244: coverage is read "in `X`'s fixed base frame … so no later head flips a review's coverage".
   - L4b's "A rebase X' judges X's content" (`_transformation_work`).
2. Owners that say X stays pending and a re-review lets it integrate:
   - Integration design I2: "One structure, the frame's".
     - Bullet 1: a byte-preserving refinement is no move, and coverage and currency are unchanged (R6).
     - Bullet 2: "the review takes REVALIDATE (I4), which a re-review can answer".
     - I2 also narrows an own-unit move to a byte change under `F`.
   - I4: "re-review in frame X, or in frame X'_n".
   - SD-241 / G2 revision 11 row 1: `REVALIDATE(review)` for a basis or context move.
   - I6: "Every wait has a bound … a wait on a review has its REVALIDATE or REVIEW(X)".
3. **No D4-local repair exists:**
   - I1's ends are a closed list, and none covers `Wn ≠ W0` without a byte move.
   - I6 keeps F35's "every reason" merit rule "as built".
   - The other direction would reread `W` in the rebased frame, against row 3 and L4b.
   - Manual §1.5 does not settle whether §5.10 (b)'s "content … differs" compares unit revisions (as built) or Git tree bytes ("the one representation for every comparison of owned content").

**Alternatives.**
- **(A) New iteration, fail-closed.**
  - Add a new I1 latched end: "judged content moved", meaning at some admitted head `k` from `x`'s admission on, with `D_k[X]` existing, `W over M_k(X) ≠ W(id(X))`.
  - Derivation then stops `REVIEW(X)` and `REVALIDATE` for `X` and routes §10.4's next iteration.
  - I2's bullets 1-2 and I6's bound list would be amended, and the churn disclosed.
  - It is consistent with the Manual, catalogue §10.4 and row 3, and it is the smallest change.
- **(B) Re-review against the rebase.**
  - Read the review minimum and `supports_integration` over `M_n(X)`.
  - This amends row 3's helper statement and L4b, and needs a Manual §5.10 (b) clarification.
  - "One judged content" for reach, relief and independence (A5, A9) would then have to be re-derived per frame. It is larger.
- **(C) Compare by bytes under one structure.**
  - `supports_integration` would compare by content and containment rather than unit-revision labels.
  - That fixes the refinement and new-unit cases, but not the rescope strand: the old review stays non-current and the minimum still blocks a new one.
  - So it needs (A) or (B) as well.

**Recommendation.**
- Take (A) now, at the earliest affected owner: the G2 integration design I1/I2 (D3), with the stakeholder choosing.
- Carry (C) as a later churn optimization.
- Interim: the strand is fail-closed. Nothing integrates wrongly, and `X` ends only by an adverse judgment. Disclose it at L10.
- Note that slice 2a's "a good rebased carrier can never integrate" is, by the Manual's own rule, intended under fixed `W`. The defect is the unbounded wait.

## Repair, tests, cache version
- None, by the stop rule. `DERIVATION_VERSION` stays `"ssds-derivation/15"` (`history.py:72`).

## Evidence
All under `/home/samjin/agent-skills/scientific-software-development-system/scratch-l9-2026-11-20/f-rebase-review-1/evidence/`, with hashes in `SHA256SUMS`:

| File | What it holds |
|---|---|
| `tools/probe_q09_stuck_routes.py` (copy) | Slice 2a's probe |
| `probes/repro_594cb7db.log` | Its run on 594cb7db: R0-R4 reproduce exactly (`REF_REVISION`; `(OBLIGATION_PREDICATE_UNMET, STALE_RETAINED)`; ends only through NO_PASS or ACCEPTANCE FAIL) |
| `tools/probe_f_rebase_review_routes.py` | The D0/D1/D2 readings and variants V1/V2 |
| `probes/probe_f_rebase_review_routes.log` and `.run2.log` | Two runs, identical after normalising record ids |
| `tools/probe_refinement_control.py` and `probes/probe_refinement_control.log` | The refinement control |

Clone: `/tmp/claude-1000/-home-samjin-agent-skills-scientific-software-development-system/b40e5782-cd76-4a02-a1d4-96922b498644/scratchpad/f-rebase-review`, branch `claude/f-rebase-review-1` at 594cb7db, clean. `git diff --check 594cb7db..HEAD` is clean.

## Deviations and not done
- No repair, tests, mutants, regression or replay: none applies without a change.
- Not probed: the I2 new-unit-over-created-file case. From reading the code it is the same `Wn ≠ W0` mechanism, but that is unexecuted.
- No Dispatcher-level run, so whether the Dispatcher would submit after a refinement is not shown.

## Required answers
1. **Material findings:** SC-F-REBASE-REVIEW-1 above, including the refinement-control finding that I2's bullets 1-2 are not realized. I launched no agents.
2. **Realized results or gate evidence:** No gate evidence was prepared. I ran diagnostic probes on test fixtures only.
   - Null envelope, examined: the slice-2a history; the three candidates; the source of each integration code; one refinement control.
   - Not examined: the new-unit case; other head structural changes (renames, splits); the principal `CONTRACT` and partition-part paths; item-level reviews; the Dispatcher; the real ledger.
3. **Variants:** 2, both throwaway monkeypatches:
   - V1: `covers_outputs` forced true (candidate 1);
   - V2: step 2's referenced revisions emptied for `REVIEW` (candidate 2).
   - Selection criterion: whether either lets a PASS review make `X` integrable, read against the owners. Neither does, so neither was selected.
   - Data: the fixture-built history only, with no held-out data.
   - Lineage: the history comes from PG12-Q slice 2a's probe, not resumed work.
   - Besides the two variants I ran one control scenario (the refinement), which is not a variant.
   - No changes were made after seeing results, other than the repeat run.
