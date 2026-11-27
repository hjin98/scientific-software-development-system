(Saved by the coordinator from the repairing subagent's final message; content as reported.)

## Report: L9g account draft Repair 4 (notes N1-N6 of the same-family recheck of 4040d015, which was PASS)

All six notes are cleared in one document-only commit, `8ce9fab5` on `claude/l9g-account-repair` (parent `4040d015`). The branch tip had not moved before I edited.

**Delivery**
- **Bundle:** `/home/samjin/agent-skills/scientific-software-development-system/scratch-l9-2026-11-20/l9g-account/claude-l9g-account-repair.bundle`, range `a0788afb..claude/l9g-account-repair`. It verifies okay; its head is `8ce9fab5`.
- **Commit:** author hjin98 <86921078+hjin98@users.noreply.github.com>, with the Co-Authored-By trailer.
- **Boundaries kept:** no test job, no main-repository commit, no push, no network, no real ledger.

### Changed rows
- **N1, Q12 2b-13c and 2b-13d.** Both are now LIMITED, each with a strengthening.
  - 2b-13c: the oracle checks only `foreign_changes`. Strengthen by adding `self.assertEqual(intake(c), [])`.
  - 2b-13d: 2b-7 changes only the covered `impl.md`. It does not exercise the model's uncovered-path input. Today's outcome is the same only because `State._foreign_change` checks for a fence before it computes paths.
  - Added subtest for 2b-13d: `test_gate_lift_l9g_group7::Section18Derived::test_s24_an_integrations_uncovered_paths_are_not_intake[case=fence_with_uncovered_path]`. It uses 2b-7's hand-built fence with `notes/a.txt` added beside `impl.md`, and expects `((), [])`.
- **Q12 counts** (from each row's status cell): 133 rows. 93 RECEIPT, 24 LIMITED, 14 OWED, 1 SETTLED NEGATIVE, 0 BLOCKED, 1 mapped. These are updated in the table footer, the Account's §4.2 §18 row and the §5.12 lead.
- **N2.** Removed the duplicated "Prior receipts." from the Account's §5.12 2b row.
- **N3.** Q15-02 now cites Q13 row A-2's `test_gate_lift_l9g_group7::Section19ModeObject::test_open_mode_refused_at_admit_lifecycle`, through Q15-05.
- **N4.** The human `NEWER_EXTERNAL` AMEND positive case is out of Q14's blocked list. It now sits under a new "Settled dispositions (not blocked)" heading as settled empty, under SD-238 and L9g D30 (SD-189). Its refusal controls, 14.143 and 14.153, stay RECEIPT.
- **N5, Q12 5a-4.** The per-test boundary text is moved into the boundary column.
  - The fixture cell now says `SignedOffer` and `NamedOffer` run only with `fixture_offers=True` on a joint fixture ruleset.
  - That is the only configuration in which `admission/engine.py` accepts an `INTAKE_OFFER` (the `fixture_offers and … in JOINT_FIXTURE_SYSTEMS` checks in admit and validate). Otherwise an offer is `SCHEMA_UNSUPPORTED`.
- **N6, Q13 A-2.** Added the control subtest `[case=closed_legacy]`.
  - On the same fixture, the closed `LEGACY` 7.2.1 mode is admitted.
  - Expected: `("UNGOVERNED", "LEGACY")` before and after, and the tenure equals that position.
  - It cites the existing receipt `test_phase_g_step6::ModeTransition::test_it_acts_at_its_admission_and_ends_the_tenure`.
- **Account §8** gains a "Repair 4" map of these notes to their changed rows.

### Checks at 8ce9fab5
- **Locators:** 0 problems in all 7 files. 864 existing locators were found in the 4,486 loaded test ids; 92 proposed locators were confirmed absent.
- **Links:** every relative link resolves.
- **Non-ancestor commits:** only the expected ones appear: this branch's earlier states (`4040d015`, `bb0dff31`, `4b056db5`, `dfbe28a9`), main's tip `af02a1ac`, and L8f's pre-merge build commit `a5a62393`.
- **Diff:** `git diff --check a0788afb..HEAD` is clean. Since `4040d015` the change is:
  - the Account;
  - `Q11-Q15-PIN-AND-PHASE-F.md`, `Q12-SECTION18.md`, `Q13-SECTION19-OWED.md` and `Q14-SECTION20.md`.
  - The orchestrator tree `b1c522a5` is unchanged.
- **Evidence:** `locator-check-r4.txt`, `link-check-r4.txt` and `diff-check-r4.txt`, plus an updated `README.md`, in `/home/samjin/agent-skills/scientific-software-development-system/scratch-l9-2026-11-20/l9g-account/repair-evidence/`.

### Required answers
1. **Material findings:** none new. These are editorial and precision corrections. Two Q12 receipts move from RECEIPT to LIMITED, each with its strengthening. No SERIOUS CHALLENGE. No agents launched.
2. **Realized results / gate evidence:** this is PG12-Q step-1 engineering detail, not a scientific result or a gate decision. No test ran in this round.
   - Null envelope, examined: the recheck's notes; the two `fixture_offers` checks in `engine.py`; the body of the cited 6b receipt `test_it_acts_at_its_admission_and_ends_the_tenure`; the rows edited.
   - Null envelope, not examined: everything outside these rows. Their earlier envelopes stand.
3. **Variants:** zero analysis, pipeline, preprocessing, model or parameter variants, and no held-out data. This was one document edit round, made after reading the recheck. Earlier document states are prior lineage and are not counted again.
