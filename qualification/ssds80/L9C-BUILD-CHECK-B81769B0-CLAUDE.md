# Same-family check of b81769b0 (NF-1, NF-2 repair; plan revision 195)

Reviewer: Claude (same family), entered as a D4 implementation reviewer (`source/roles/software-design/SKILL.md`),
governed by SSDP 7.2.1. Candidate: `claude/l9c-build` at `b81769b0`, delta `b4cf6171..b81769b0`. No real ledger, no
network, no commits. Record and survey text read as data. (A /tmp wipe mid-check lost the first clone. Everything was
redone from a fresh clone, and the probes, mutants and outputs are kept in
`scratch-l9-2026-11-20/l9c-build/check-b81769b0-probes/`.)

## SERIOUS CHALLENGE

None.

## Verdict

**PASS.** No blocker. NF-1 and NF-2 are closed as the owners state them, and nothing in the revision 195 entry is
overclaimed. The notes below are test gaps and disclosure gaps. None of them blocks.

## Blockers

None.

## Falsification answers

1. **`Workflow.covers_judged_content`** (`orchestrator/src/ssds/derivation/workflow.py:1110-1131`).
   - It reads `W` from the one owner, `Judgment.judged_content` (`judgment.py:774`, `_target_work` at 698-720). It
     reads containment at the same state that owner fixes `W` in: `entry_position(at)` (`workflow.py:1871`) is the
     same scan as `_position_of_state` (`judgment.py:867`), over the same `chain.entries[: n + 1]`.
   - Revisions agree: `W`'s pieces are `State.cur(u) = view.rev(u)` (`state.py:598`), and containment reads
     `State(h, position).view.rev`. So a covered piece's revision is the `at` revision by construction. This mirrors
     `covers_outputs` (`workflow.py:1090-1108`), with `frame.candidate_view` replaced by the `at` state.
   - **Untrusted `at`** cannot reach the check. Both readers filter by exact target equality first:
     `ItemObligation.item_level_reviews` (`items.py:1076-1080`) and `_answers` → `_on_target` (`workflow.py:1409`). So
     `at` is always the derived target's.
   - **Empty `W`** is vacuously covered. That is the literal reading of "a `content` entry on every unit of `W`". It is
     reachable only where `_item_scope` is empty (`judgment.py:722-733`: no such item at `at`, which its docstring says
     happens only for a salvaged or hand-built history).
   - **`judged_content` is defined at every call site.** Every caller passes an admitted record of the state it reads:
     `_qualifies` gets its record from `_answers`, the predicate from `_item_level_records`, and the trial path's records
     are in the trial state.
   - **`ssds.unclassified`** is excluded from `W` (`judgment.py:94`), and an entry on it contains nothing else
     (`view.py:312-313`).
   - **Rebase histories.** The repair does not touch them. `W` and its positions come from the owner unchanged, and an
     item-level target names entry digests, not transformations.
2. **Its uses.**
   - Both uses are correct and are the only two needed. `_qualifies` (`workflow.py:1506-1507`) is keyed on
     `"integrated" in o.target`. The predicate's review term is at `items.py:1189-1190`.
   - Adverse reviews are untouched: `_qualifies` returns early for a non-`PASS` (`workflow.py:1495`), and the predicate
     filters `PASS` first. That is consistent with §5.10 (d).
   - The `items.py:1582-1590` and `workflow.py:1314-1334` callers pass a `REVIEW(X)` obligation and never reach the new
     branch.
   - **Carried-route retirement** (`items.py:1100-1102`) still retires a no-part objection on *any* later admitted
     item-level review of a newer result, a coverless one included. This matches E32 (Phase E plan): "stands until a
     later item-level review of a newer result **is admitted**". Retirement is tied to admission and to the brief
     carrying the objection, not to discharge. A coverless retirer cannot discharge the item, because the predicate now
     requires coverage. It strands the item-level `REVIEW` instead, which is the F1 twin revision 195 already sends to
     SD-237 (note N4).
3. **`binding_index`'s new entry** (`workflow.py:1070-1074`).
   - Its identity is the derived obligation's. `make` keys the id on (kind, target, params) only (`workflow.py:78-82`),
     and the call is identical to `base_obligations` (`workflow.py:766-768`).
   - **Step 3 and step 7 refuse nothing new that they should not.** The derived-obligation checks read
     `{o.id for o in w.obligations}` (`admission/legality.py:86`, `127`), not the index. So a review bound after
     discharge is still refused `OBLIGATION_NOT_DERIVED` (T5, and probe I: indexed but not derived). The index now only
     adds `ANSWERED`/`DISCHARGED` codes to a record that is refused anyway.
   - `_frame_codes` (`legality.py:361-364`) runs for passing records only, so adverse records are still salvaged.
   - A part's review is `REVIEW(X)` and has a different identity.
   - A carried review has the same derived identity, so it is now refused `OBLIGATION_ANSWERED` once answered, as §10.3
     and §8.3 step 7 require.
   - **Other consumers whose behaviour changes** (notes N2 and N3): the request `claims` path (`legality.py:144-153`)
     and `Conformance.bound` and its memory candidates (`conformance.py:398`, `901`).
   - **Consumers that do not change:** `engine.py:2429` and `dispatcher/requests.py:137` filter
     `target == {"transformation": x}`. `conformance.py:766` and `1094` resolve to `recurrence_occasion` = false and to
     no transformation.
4. **Fixtures.**
   - `test_gate_lift_l9c.item_verdict` and `test_partition.PartFlow.item_level` build the default minimum from the
     production reader `ItemObligation.outputs` (`items.py:635-648`). That is not the code under test, but it is not
     owner-independent either.
   - Probe A checks it independently. `W` = {(`records`, rev at `at`)}, which equals the rev of `records` read directly
     from the `at` state.
   - A divergence would under-cover and fail the positive tests (fail closed). It could not mask a false pass. The
     existing tests still test what they claim.
5. **New tests.**
   - Their expected values come from the owners: §4.3 row and §4.2 for the minimum, §8.3 step 7 and §10.3 for the
     answered refusal.
   - `test_the_minimum_is_needed_to_discharge` asserts both `w.discharge(o)` and `item.discharge()`, so it separates
     N1a from N1b.
   - The author's mutant definitions (`mutants-r4.py`) are the right shape, and the results are reused, not re-run.
   - My four further mutants all survive (note N1).
6. **Revision 195 entry.**
   - It is accurate: the severities, the repair statement, fail-closed with option C left to the stakeholder, the
     strand disclosed as the F1 twin, the fixture list, and the evidence (199/0, protocol OK and four mutants, all
     reproduced or checked).
   - Nothing is overclaimed. Two behaviour changes are not disclosed (N2, N3).

## Notes (non-blocking)

- **N1, test gaps.** Four reviewer mutants survive all of `test_gate_lift_l9c`, `test_gate_lift_l9c_derivation`,
  `test_partition` and `test_phase_e_review`:
  - R1: the containment branch removed.
  - R2: the head state read in place of the `at` state.
  - R3: the index entry listed only while the route is `item-level-review` (that is, never for the carried route).
  - R4: exact match by unit only, ignoring the revision.

  R4 is guarded upstream at Admission: an entry at a real earlier revision is refused `STALE_BASIS` (probe K), and a
  fabricated one `REF_REVISION` (probe E). R1 and R2 cannot be told apart in the fixture, which has no unit containing
  `records` and the same revision at `at` and at the head.

  A derivation-level test with a containing unit, plus a carried-route answered refusal, would close R1 and R3.
- **N2, undisclosed `claims` change.** A reviewer request that claims the item-level `REVIEW` is now resolved:
  - Probe B: on the parent it is rejected `OBLIGATION_PREDICATE_UNMET` even with a covering `PASS`, because the claim
    was never in the index. On the candidate it is `ACCEPT` and `DISCHARGED`.
  - Probe C: a coverless claim is still `PREDICATE_UNMET` on both.

  This is correct under §8.3 step 7 (the claim's predicate holds in the trial), and it closes a latent defect. But it
  is a behaviour change of the NF-2 repair that revision 195 does not mention and no test pins.
- **N3, `Conformance.bound` and memory candidates.** For a reviewer's result bound to the item-level `REVIEW`, both now
  resolve through the head index rather than `issued_obligation` (`conformance.py:398-401`, `901-905`). The identity is
  the same, and probe H gives the same templates and `clean` on both commits. Like N2, this change is not disclosed.
- **N4, P7 recovery removed.** NF-2 also removes the path that rescued the survey's P7 by accident (a revoked
  item-level `PASS`, the obligation derived again). A second bound `PASS` is now refused `OBLIGATION_ANSWERED`, as §8.3
  step 7 requires, so P7's strand has no way out. Together with the carried-route retirement by a coverless review
  (answer 2), this belongs to the SD-237 family. Revision 195 discloses only the coverless strand, and P7 could be
  named beside it.
- **N5, same-request answers.** Two passing item-level reviews (one coverless, one covering) bound to the obligation in
  one request are both admitted, and the item is discharged, on both commits (probe J). This predates the repair and
  matches `REVIEW(X)`, so it is noted only.

## Executed evidence

Scripts and outputs are in `scratch-l9-2026-11-20/l9c-build/check-b81769b0-probes/`. The interpreter is
`/tmp/claude-1000/ssds-runtime-20261115/bin/python`, on a fresh clone of `claude/l9c-build` at `b81769b0` and a copy
checked out at `b4cf6171`.

- **Full SSDS suite** (`run-full.sh`): 199 files, 0 failing (`full.txt`).
- **Protocol suite** (`python -m unittest discover -s tests`): 435 tests, OK, 3 skipped (`protocol.txt`).
- **`git diff --check b4cf6171..b81769b0`**: clean.
- **Probes** (`probe_nf.py`, run on both commits; `probe-cand.txt`, `probe-parent.txt`, `probe-cand-k.txt`):
  - A: `W` checked independently.
  - B and C: the claims path.
  - E and K: a fabricated revision and an earlier real one.
  - F: an adverse answer, after which the obligation is not derived (route `COORDINATE:item-level-no-part`).
  - H: the reviewer's result conformance.
  - I: indexed after discharge, but not derived.
  - J: two answers in one request.
- **Reviewer mutants R1-R4** (`mutants.py`, `run-mutants.sh`, `mutants-results.txt`): all survive (N1).

## Not examined

- Re-running the author's mutants N1a, N1b, N1c and N2 (their definitions were checked and their results reused).
- The `integrated: CHANGES` target type, which L9c does not derive.
- Rebase histories through an item-level target, beyond the code reading in answer 1.
- The survey's SC-SX-1 and SC-SX-2 on their merits, which belong to the Stage S item.
- Any real-ledger or Dispatcher end-to-end run.
