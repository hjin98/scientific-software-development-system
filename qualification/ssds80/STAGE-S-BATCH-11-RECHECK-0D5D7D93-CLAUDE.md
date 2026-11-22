# Bounded same-family recheck of Stage S batch 11, revision 5, at `0d5d7d93`

Reviewer: Claude (Anthropic family), acting as a D3 reviewer under `source/roles/software-design/SKILL.md`. I checked
revisions 0 to 4 before this one. Governing SSDP 7.2.1.

- **Scope:** `f427d6a7..0d5d7d93`, that is `52545605` (model) and `0d5d7d93` (text).
- **What it answers:** Codex's recheck of `f427d6a7` (`CODEX-BATCH-11-RECHECK.md`: R1, N4, N5) and my own RN8 and
  RN9.
- **Independence:** Codex's second recheck, running in parallel, is not an input to this one.
- **Standing:** AI-asserted review evidence, not stakeholder acceptance. No real ledger, no network, no commits.

## SERIOUS CHALLENGE

There is no new SERIOUS CHALLENGE. SC-SX-1 and SC-SX-2 are unchanged.

## Verdict: PASS

R1, N4, N5, RN8 and RN9 are all closed. One model note follows (RN10). It is the principal-path analogue of R1, but
no question or recommended route depends on it.

## Closure

| Finding | State | Basis |
|---|---|---|
| R1 (a superseded `BLOCKED` review suppressed the live successor's route) | closed | `_waits` now requires `not r.superseded` on top of `qualifies` and `basis_ok`, which is B's short-circuit condition. `supersession_controls_table`, recomputed, gives `REVALIDATE(R2)` for item-level `CLEAR` and `BLOCKED`, item `CLEAR` and `BLOCKED`, and part `BLOCKED`, while the unsuperseded `BLOCKED` control still gives `WAIT(ADJUDICATE)` with no targets. My own run on item, part and item level, with R1 `CLEAR` or `BLOCKED`, gives `REVALIDATE(R2)` then `DISCHARGED`. Invariant (ii) states that a superseded review's challenge is no wait while its `ADJUDICATE(c)` stays its own obligation. Codex's signed history is a member row. |
| N4 (named components and `c_refuses` read the delta only) | closed | `DESIGNS['C']` and `DESIGNS['A2']` now carry `W_full`. `c_refuses` requires `covers and covers_retained`. The delta-only minimum survives only as the refuted `C_delta` and in `built`. `the_named_components_compute_the_minimum_on_w` pins this. |
| N5 (D's no-end sentence lacked restoration) | closed | Design D now says the no-end history needs the revoked review restored before the other goes stale. If it is still `REVOKED`, that state meets the end condition and `X` ends. |
| RN8 (supersession at the transformation level untested) | closed | Item and part pending-candidate versions are listed as inferred members and are in `supersession_controls_table`. My surviving mutant `R4_superseded_counted_in_passing` is now killed by three cases. |
| RN9 (F-W1's fail-closed repair adds a member) | closed | The predicted member is in the table as inferred, in "When rows bind", C69 and the L10 disclosure. It is computed as `built_fw1` (refuted by §10.3) and refused by C on W in `the_predicted_f_w1_twin_is_refused_by_c`. The batch also says F-W1's repair record should carry it. |

## Note

- **RN10 (model, low). The principal branch does not exclude superseded reviews.** This is R1's analogue on the
  principal path.
  - **What diverges.** `route()`'s principal branch (`review_x_gl.py:265-268`) counts every passing, non-independent-
    excluded review, superseded ones included. The built `ContractCandidate` (`items.py:1572`) excludes them
    (`not w.s.superseded(r)`).
  - **Effect.** On a principal `CONTRACT` candidate with R1 superseded (`CLEAR` or `BLOCKED`) and R2 revoked, the
    model returns no route and `complete` reports `stranded`. The code and the batch's settled claim ("the principal
    path closes revocation already") give `X` ending "4 review lost".
  - **Why it is not a blocker.** No case or table reaches that state, and the principal path is unchanged under
    every design. So no C65-C69 value or recommendation depends on it, and the text is correct.
  - **Fix.** Exclude superseded reviews from the model's principal `passing` set, and add the principal holder to
    `supersession_controls_table`.

## Executed evidence

- **The model suite.** `run_models.py --seeds` at `0d5d7d93`: OK. `cases_gl_review_x` has 54 cases (19 settled, 35
  proposed), 0 misses, and 35 refuted readings, all reproduced. Its output differs from `f427d6a7`'s only in that
  module's line.
- **Other checks.**
  - `finding_inventory_check.py`: 0 absent.
  - `git diff --check f427d6a7..0d5d7d93`: clean.
  - The draft copies of the model and the cases are byte-identical to the committed files.
- **The author's 49 mutants.** 46 are killed and 3 survive (no-op, `refused_ignores_answer`,
  `separate_revoked_clause`). The output is identical to `draft/mutants-r5.txt`.
- **My 25 mutants** (`check-54ae4564-work/mutants_check_r4.py`: the 19 re-targeted, plus the six from revision 4).
  All are killed, including `R4_superseded_counted_in_passing`.
- **Supersession states.** Direct model evaluation across holders and R1 statuses gave the RN10 observation.
- **Code read.** `items.py:1565-1580` at `b81769b0`, the same code as at `0d5d7d93`.

## Not examined

- the signed probes, which were not re-run; R1's input was reached by Codex;
- F-W1's repair;
- anything outside `f427d6a7..0d5d7d93`.
