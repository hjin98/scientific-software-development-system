# Same-family bounded check: application of Stage S batch 11 at `f8c2f819`

Reviewer: Claude (Anthropic family), acting as a D3 reviewer under `source/roles/software-design/SKILL.md`. I checked
batch 11 at every revision before this one. Governing SSDP 7.2.1.

- **Scope:** `adb820c2..f8c2f819`.
  - `f3eee003` merges batch 11 at `7771d483` onto the integrated `adb820c2`.
  - `3886ee73` adds record item 143, batch 11's Decided note and gate-lift plan revision 199.
  - `f8c2f819` is G2 workplan revision 11.
- **Standing:** AI-asserted review evidence, not stakeholder acceptance. Codex's parallel check is not an input. No
  real ledger, no network, no commits.

## SERIOUS CHALLENGE

There is no new SERIOUS CHALLENGE. SC-SX-1 and SC-SX-2 are answered at the register when revision 11 binds, except
row 2's adverse leg, which waits on the Manual §10.2 amendment. The workplan's front matter and status box say so.

## Verdict: PASS

Each row realizes its SDs, and the unchosen alternatives are gone from binding text. Item 143 matches the batch and
the batched questions. The rows cohere with the SD-227 row, I4, the §4.3 rows and O1.

There are five notes. A1 and A2 should be applied at or before acceptance. A1 is the mislabel the coordinator asked
about.

## Row by row

**Row 1 (SD-241 + SD-245): faithful.**
- **What it carries:**
  - B's loss rule: "any cause but an open challenge alone or a veto", with basis or context (I4), SD-227 and
    `REVOKED`;
  - the revision-4/5 guards: unsuperseded reviews, challenge-only waits, a `BLOCKED` review that is also drifted being
    lost, and a superseded review's challenge suppressing nothing;
  - the Dispatcher preference as SD-245 words it, with eligibility unchanged;
  - O1 unchanged.
- **Alternatives gone:** option D and the eligibility exclusion are absent.
- **Nothing beyond the batch:** everything else in it is batch 11's row 1 at revision 5.

**Row 2 (SD-242 + SD-243): faithful.**
- **(a)** is B-i, with N1's live-successor rule.
- **(b)** is `REREVIEW`, marked "binding only after a Manual §10.2 amendment and a catalogue §10.2 kinds-table row",
  with the interim "a disclosed fail-closed strand (SD-243)".
- **Alternatives gone:** `COORDINATE(plan)` for the adverse leg is absent.
- **Columns:** the catalogue column names §10.2's kinds table "after the Manual §10.2 amendment".

**Row 3 (SD-244, with SD-247): faithful.**
- **What it says:** C alone on `W`, retained work included. Coverage is read at admission. Adverse reviews are
  exempt, and subject-triple `REVIEW`/`ACCEPTANCE` are untouched.
- **A2 is gone:** "Answering is unchanged (Manual §10.3): no answer-side exclusion, and no Manual §10.3 amendment",
  and §10.3 is gone from both columns.
- **The one new statement.** The row now states F-W1's integrated helper. I checked it at `adb820c2`
  (`workflow.py:1090-1130`): `covers_outputs` reads `W` and I2's containment in `X`'s fixed base frame through
  `_base_position`, and `covers_judged_content` reads the target's `at` state. The row's statement is accurate.
- **The F-W2 link:** "Built with SD-247's repair". For the wording, see A3.

**Coherence with neighbouring rows: holds.**
- **SD-227's row:** its item branch becomes one cause of row 1, and its principal branch is unchanged. Integration
  refusals are untouched.
- **I4:** its pending-candidate review routes are replaced. Its "after X ends" and "after integration (SD-40)" clauses
  survive, since row 1 is for pending candidates only.
- **The §4.3 rows:** the register's §4.3 row (SD-46) keeps its minimum, and row 3 makes the `W` part of it an Admission
  refusal.
- **O1:** unchanged.
- **RR-6:** route 4 and §13.7's waits are unchanged.

**Record item 143.**
- **Against the batched questions.** The listed recommendations match
  `scratch-l9-2026-11-20/QUESTIONS-2026-11-22.md` for the integration question, C65 to C69, F-W2 ("none", by Manual
  §5.10's literal rule) and SD-234. Three things are session answers that the file does not contain, and I cannot
  verify them:
  - C69's "already done by the integration";
  - F-W2's "not sent to Stage S" and its "no scope derived" distinction;
  - the SD-234 script.
- **Quoted words.** The quotes "Give me recommendations to all the answers." and "Accept all" are chat words I cannot
  see.
- **Each SD against its batch decision:**
  - SD-241 to SD-245 restate the batch's recommended branches without widening them.
  - SD-244's "transformation or an `ITEM` target" equals the batch's "transformation or item-level target".
  - SD-246 records C69 and RN9, but its "stopped tests extended" commitment is not carried (A2).

**The merge.** `f3eee003` leaves the round file and the models byte-identical to `7771d483`. `7771d483` adds only the
records, RN10's principal-branch fix and Codex's partial-label comment.

## Notes

- **A1 (the mislabel; correct it at acceptance). The case
  `the_recommended_design_strands_no_member_and_no_component_closes_them` is labelled `settled`, but it computes on
  `proposed`.** `proposed` includes `Bii_adv` (`REREVIEW`). The design that binds at acceptance is `interim`, under
  which P8, P8_part and human_il_adverse strand: these are the disclosed members.
  - **Why it is a mislabel.** The workplan discloses "holds after the Manual amendment only", so nothing is hidden. But
    a `settled` label asserts an owner-decided value for the binding state, and the case's value rests on the `REREVIEW`
    cases that the workplan itself keeps `proposed` until the amendment.
  - **What to do at acceptance.**
    - Relabel the case `provisional`. The harness already defines it as "settled on baseline text but open under a
      SERIOUS CHALLENGE", which fits SC-SX-2's open adverse leg exactly.
    - Add a `settled` companion on `interim` that pins exactly the three disclosed strands.
    - Add one sentence about this to revision 11's Evidence paragraph and batch 11's Decided note. The Decided note
      today says only "the chosen branches' `proposed` cases are relabelled `settled`".
- **A2 (dropped closure item). SD-246's "with the stopped tests extended to them" is not carried.**
  - At `adb820c2`, `test_gate_lift_l9_review_family.py` holds only the two transformation-level cells.
  - Revision 11's L10 bullet discloses the item-level members but does not say tests are owed. Plan revision 199's
    "Next" lists only the existing cells "replaced by completing routes".
  - Add the owed stopped tests to the plan's Next and to the workplan's disclosure bullet. They are for P7, P8, the
    twin, the human members and the RN9 member, which is now reachable at `adb820c2`.
- **A3 (row 3 wording).** "Built with SD-247's repair (F-W2), on which `W`'s authorship depends" is narrower than
  F-W2.
  - The batched question describes `_transformation_work` reading an empty task scope as unbounded, so `W` itself is
    wrong: a part that writes nothing gets its sibling's content.
  - C refusing on that `W` would refuse a correct review of the empty part.
  - Say "on which `W` itself (the empty-scope reading) and its authorship depend". The workplan's "Where they are
    built" bullet ("since C depends on `W` being right") already has it right.
- **A4 (row 3, the rebase case).** "No later head flips a review's coverage" should name the rebase case. The build
  confirms it there.
  - `covers_outputs` first maps the transformation through `self.s.h.rebased(transformation, self.s.n)`, so after a
    clean rebase a later head reads `X'`'s base frame.
  - The rebased frame should give the same `W`, or the review is re-read per I5.
- **A5 (record).** The C69, F-W2 and SD-234 content that is not in the batched-questions file, and the two quotes,
  rest on the session alone; I cannot check them. The operator script promised under SD-234 is not in this delta.

## Executed evidence

- **The model suite.** `run_models.py --seeds` at `f8c2f819` is OK. `cases_gl_review_x` has 54 cases (19 settled, 35
  proposed), 0 misses, and 0 refuted readings not reproduced.
- **The relabel arithmetic.** I listed every `proposed` case. The 24 to relabel plus the 11 to keep (three `REREVIEW`
  members, `c66b_table`, and seven diagnostics) equal the 35 `proposed`, as the workplan says.
- **The interim.** Strands are exactly P8, P8_part and human_il_adverse.
- **Other checks.**
  - `finding_inventory_check.py`: 0 absent.
  - `git diff --check adb820c2..f8c2f819`: clean.
  - The merge is content-preserving.
- **Code read at `adb820c2`.** F-W1's coverage helpers (`workflow.py:1090-1130`) and the stopped family test file.

## Not examined

- F-W2's repair;
- the SD-234 script;
- the chat that item 143 quotes;
- the gate-lift plan beyond revision 199's entry;
- anything outside `adb820c2..f8c2f819`.

Process note: during setup, one command's first `cd` into a wiped `$TMPDIR` failed. The read-only `git log` and
`git diff` that followed ran in the main repository. Nothing there was changed: it is still on its branch at
`adb820c2`.
