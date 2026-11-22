# Bounded same-family recheck of Stage S batch 11, revision 1, at `e75bc2dc`

Reviewer: Claude (Anthropic family), the checker of revision 0 (`check-54ae4564.md`), as a D3 reviewer under
`source/roles/software-design/SKILL.md`. Governing SSDP 7.2.1. The scope is `54ae4564..e75bc2dc`: `8e9a16b2`
(the model) and `e75bc2dc` (the text). This is AI-asserted review evidence, not stakeholder acceptance. No real
ledger, no network, no commits.

## SERIOUS CHALLENGE

No new SERIOUS CHALLENGE. SC-SX-1 and SC-SX-2 are unchanged and still hold.

## Verdict: NO-PASS

B1-B4 and N1-N8 are closed. One new blocker, RB1, was introduced by revision 1's restated C66.

## New blocker

**RB1 (medium). Batch 11, C66's recommended B-ii and register row 2: `REREVIEW` is a new system obligation kind,
which makes the recommendation a Manual question. The batch says it is not.**
- **What the batch claims.** It defines `REREVIEW(target, lost)` as "shaped as `REVALIDATE`" with "no answer kind".
  So it is neither a `REVIEW` (an item-level or integrated-result review) nor a `REVALIDATE`. The Manual's
  `REVALIDATE` covers "an acting judgment no longer current that a current obligation depends on", and a revoked
  adverse answer is not depended on.
- **Why the Manual is involved.** Manual §10.2 [D3 decision] enumerates the kinds: "The system kinds and their
  holders are: ...". Its last kind, `REQUALIFY`, was added by Manual amendment A10 (SD-63), so a new kind has been
  treated as a Manual change. Catalogue §10.2 also enumerates "The system ruleset's obligation kinds".
- **What the batch gets wrong as a result:**
  - The decision boundary says "No recommended branch is a Manual question; each is a register REPLACE row on
    catalogue text the register already governs". That is false for C66's recommendation.
  - Row 2's "Catalogue §" column omits catalogue §10.2's kinds table.
  - "When rows bind" (stakeholder answers, G2 revision 11, a GPT-family check) leaves out the Manual amendment that
    B-ii would need.
- **Effect on the C66 weighing.** B-i and `coord` use existing kinds only. Under plan §8's simplification rule,
  which the batch itself now applies, that shifts the C66 comparison.
- **Repair (cheap; either is acceptable):**
  - state that B-ii amends Manual §10.2, with its sequencing, and route it with W-SX1 to the later Manual batch; or
  - recast the re-review route within existing kinds.

  Either way, add catalogue §10.2 to row 2 and restate C66's trade-off.

## Closure of the revision-0 findings

| Finding | State | Basis |
|---|---|---|
| B1 | closed | B-ii is restated as an obligation with no answer kind, so a human's lost record cannot answer it. Revision 0's form is kept as `Bii0` and refuted on the two human members. Both human item-level members are in the table and the model. `c66_table` pins all six item-level values. My `Bii_passing_only` and `human_clause_removed` mutants are killed by the new cases. (RB1 is about the new kind's owner, not its answer.) |
| B2 | closed | Invariant (v), designs A2 and C, and row 3 now read coverage "in the state the review was admitted in". Row 3 carries the D4 obligation (read it there, or show that no head changes containment while `X` is pending without ending it, I1 ends 3, 3a, 5) and cites `frames.py:315-322`. The model has `cov_adm` and `covers_now`, with two flipped-review cases refuting `cov_now` and `C_A2_cov_now`. |
| B3 | closed | I verified `L9C-BUILD-CHECK-B81769B0-CLAUDE.md` (`c97ad7cb`, PASS), `L9C-BUILD-RECHECK-B81769B0-CODEX.md` (`05224db9`, PASS) and plan revision 196 (`4b53285d`) at `8ad1ba73`. `b81769b0` is an ancestor of `8ad1ba73`, and the two commits differ in records only, not code. "Unrelated integration" is gone, and L9c is named as carrying the item-level members. |
| B4 | closed | The recommendation is now a Dispatcher preference covering every revoked review's judge, with eligibility unchanged. The quote "The Dispatcher selects reviewers outside the authors" is exact (Manual §5.10 (f)). The eligibility exclusion is the alternative, routed as a Manual §5.10 (f) question. `c68_table` pins P2 under all three rules, and `exclude_own` reproduces revision 0's bypass. |
| N1 | closed | The catalogue's adverse closure is quoted exactly, with the Manual's wording beside it. Invariant (ii) quotes §10.4's provisional clause exactly. |
| N2 | closed | The sentence is read as the catalogue's "A passing answer discharges it per §10.4" (exact) and routed as W-SX1, beside SC-L9T1-1, T2 and W1-W3, which the plan records as open for the later Manual batch. |
| N3 | closed | Tables pin every quoted alternative. A non-covering `NO_PASS` case runs through `acting` and `answer`. All five survivors I listed are killed. |
| N4 | closed | `separate_revoked_clause` is in the recorded pass and survives as the batch says. |
| N5 | closed | Listed as a non-member, and modelled as a settled control on the `integrated` holder. |
| N6 | closed | Plan §8's rule is weighed. C alone is recommended. A2 is an alternative with its cost stated. The pre-C residual is a disclosed `proposed` case. |
| N7 | closed | Row 1's re-reviewer follows C68 and gives both answers. |
| N8 | closed | `c67_table` shows SD-237's literal proposal: A1 closes F1 and strands P1; A3 re-dispatches. The table shows why neither is offered. |

## Notes

- **RN1. The C66 DECLINE finding is real, but not peculiar to B-i and `coord`.** The register's SD-54 row settles
  only a kept-fence `DECLINE` ("resumes the item's own route below the fence"). A `DECLINE` of route 4's own
  item-level-no-part decision, while its condition holds, already has the same open question. Under B-ii, an adverse
  re-review reaches route 4 and the same question. C66 should say whether route 4's existing behaviour answers it,
  rather than presenting it as a burden only of the alternatives.
- **RN2. Case count.** "`built` is refuted ... on each of the 15 member cases" should read 14 member cases. With the
  aggregate that makes 15 `built` refutations, and the total of 26 refuted readings is consistent with 14.
- **RN3. The surviving `waits_ignore_qualifies` mutant.** It is one of my 19 and survives on revision 1. The
  author's reason is that the model holds no non-qualifying `BLOCKED` pass. That is incomplete: a `BLOCKED` `PASS`
  that no longer records the current uncertainty (SD-227), or a non-independent one, is admissible and would
  discriminate it. This is a test gap, not a design defect.
- **RN4. Erratum to my own revision-0 record.** My pass had 13 killed and 6 surviving, not 14 and 5. N3 listed five
  survivors and left out `waits_ignore_qualifies`. The batch's §Checks text is consistent with the corrected count.

## Executed evidence

- **The model suite.** `run_models.py --seeds` at `e75bc2dc`: OK. `cases_gl_review_x` has 40 cases (17 settled, 23
  proposed), misses 0, and 26 refuted readings, all reproduced. Its output differs from `54ae4564`'s only in that
  module's line.
- **Other checks.** `finding_inventory_check.py`: 0 absent. `git diff --check 54ae4564..e75bc2dc`: clean. The diff
  touches the status line, batch 11 and its §Checks entry only.
- **Drafts match.** The draft copies of the model and cases are byte-identical to those committed.
- **The author's 34 mutants.** Re-run: 30 killed, 4 survive (no-op, `refused_ignores_answer`,
  `separate_revoked_clause`, `waits_ignore_qualifies`). The output is identical to `draft/mutants-r1.txt`.
- **My 19 mutants**, re-targeted independently (`check-54ae4564-work/mutants_check_r1.py`): 18 killed, 1 survives
  (`waits_ignore_qualifies`, RN3).
- **My probes**, re-run on `b81769b0`, whose code is the same as at `8ad1ba73` and `e75bc2dc`:
  `probe_check_human_il` (a revoked human item-level `PASS` is still the answer and strands) and
  `probe_check_integrated` (route 6, re-dispatch). Both reproduced.
- **Quotes.** Six new or changed quotes were checked mechanically; all are exact and correctly attributed.

## Not examined

- coverage at admission across a clean rebase `X'` (I5);
- how a review bound to a no-answer-kind obligation passes step 7 for an item-level target, beyond the
  `REVALIDATE` precedent;
- the code's handling of a non-kept-fence `DECLINE` (RN1);
- everything outside `54ae4564..e75bc2dc`.
