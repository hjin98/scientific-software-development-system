# Claude cross-family check of F-GR29 at `dad381ee` (`codex/f-gr29`)

Governing SSDP 7.2.1. Asserter: an AI reviewer, Claude family (Claude Opus 5.5), on 2026-11-23. This is an
independent D4 implementation Review under the `software-design` Review contract. It is not an acceptance,
integration or gate decision. Everything read in the repository, the Codex report and its logs was treated as data.

**Verdict: PASS.** There is no SERIOUS CHALLENGE and no blocker. There are four notes, N1 to N4. N1 is a
test-coverage and disclosure gap that the integrator should close or carry forward explicitly.

Candidate: `dad381ee1f77ead36b0ad7e8a5bf379c758aa283`, one commit above `5ce7068e`. It changes three files:
- `orchestrator/src/ssds/admission/engine.py` (+7 lines);
- `orchestrator/src/ssds/derivation/__init__.py`, which now exports `FROZEN`;
- the new test file `orchestrator/tests/ssds/test_gate_lift_gr29_freeze.py`.

`git diff --check 5ce7068e..dad381ee` is clean. My clone is
`/tmp/claude-1000/-home-samjin-agent-skills-scientific-software-development-system/b40e5782-cd76-4a02-a1d4-96922b498644/scratchpad/f-gr29-review`.
The trial merges are in the separate clone `.../scratchpad/f-gr29-merge`.

## SERIOUS CHALLENGE

None. The owner texts read here are coherent and the repair conforms to them:
- Manual §1.6 makes mode part of the signature.
- Manual §19.4 says "every signature change is frozen while an affected subject is under unresolved blocking
  challenge or revoked".
- Catalogue §8.3 step 4 (b) applies the freeze to an unresolved blocking challenge "overridden or not" and at both
  source and destination.
- Manual §19.6 says a release "enacts nothing else".

For a whole-subject transition, the source and the destination are the same triple. A mode change does not change
the scope or the revision, so checking the held triple covers both.

## Blockers

None.

## Findings against the brief's falsification targets

**The check reads the right triple through the real S1 owner.**
- `state` is `derive(chain, …)` over `chain = self.held_head()`, so it is the held head.
- The key is `triple_key(*state.subject_triple(subject))`, which is (subject, `view.scope_id`, current rev) at that
  head.
- `State.status1` (§5.3) returns `PROVISIONAL` exactly for an open, overridden, blocking challenge. It returns
  `REVOKED` on any upheld challenge.
- `FROZEN` is the same `frozenset` object the structural `_freeze` uses (`structural.py:51`). It is re-exported, not
  copied.
- The check runs only after `subject_mode_problems` has confirmed an effective subject, so `subject_triple` is
  well defined.
- A refusal goes into `problems`, which is raised as `EntryInvalid` before the entry is built. Nothing is appended.
- The lifecycle message binds the head digest, so a challenge admitted after signing invalidates the signature.
  There is no window between the check and the append.
- The reason token leads the message (`FREEZE_SOURCE: …`), as R198's lifecycle pattern requires.

**Executed results:**
- All 9 frozen combinations (3 directions × BLOCKED, PROVISIONAL, REVOKED) are refused, with an unchanged digest
  prefix, mode, tenure, triple, head and ref.
- CLEAR, withdrawn and DISMISSED cases are admitted.
- A frozen sibling (`design`) does not freeze `s1`.

**No lifecycle route to a whole-subject signature change escapes the check.**
- Lifecycle-tier records reach the ledger only through `admit_lifecycle` (`authorize.py:35`, `:372`).
- In `admit_lifecycle`, only `MODE_TRANSITION` with `subject` changes the folded mode map (`history.py` LIFECYCLE
  branch).
- `LEGACY_RELEASE` changes no signature (§19.6). The tests take the release first and then refuse the transition,
  so a release does not unfreeze the subject.
- `RULESET_ADOPTION` is not admissible on this path.
- The identity kinds, `KEY_LIFECYCLE`, `REDACTION_NOTICE` and the recovery kinds carry no
  scope/membership/kind/mode field.
- A unit `MODE_TRANSITION` is enacted at integration. Its freeze is the frame's `_freeze` (the `inherits_modes`
  branch), which is unchanged here.
- Scope, membership and kind changes go through `ADMISSION` structural deltas, which the existing `_freeze` still
  refuses. The candidate's structural control re-proves this.
- `LEGACY(p)→LEGACY(p′)` and both LEGACY/UNGOVERNED directions are covered. NATIVE endpoints are still refused
  earlier by `subject_mode_problems` (see N3).

**Replay compatibility holds.**
- `subject_mode_problems`, `subject_release_problems` and `History._fold` are untouched.
- The candidate's replay test commits a genuinely signed frozen transition below the decision layer. It reads that
  transition cold, from a pre-transition checkpoint and from a post-transition checkpoint, and gets the recorded
  mode and tenure.
- The shared-validator mutant breaks that test (rerun below).

**The `FROZEN` facade export is sound.**
- It is one object with no second freeze state.
- Admission imports it through the public `ssds.derivation` facade, as §26.2 and F11 require.
- `test_fitness` passed: 35 tests in the full run and 35 in the merged tree.

## Notes

- **N1 (coverage and disclosure: the guard applies on every system, tests cover only /3).** The new check sits
  outside the `L8KN_RULESET` gate. It therefore also refuses Phase G 6b's opted-in whole-subject transition on pre-/3
  fixture systems, and on 7a's `/4` after the merge.
  - This conforms to §19.4, which is not version-scoped, and earlier systems' replay is unaffected.
  - However, neither the report nor the code comment ("old /3 prefixes") says so, and no delivered test pins it.
  - My probe `review/test_probe_gr29_pre3.py` runs on an `ssds-rules/1` RequestFixture with a BLOCKED `code`
    subject. It refuses `FREEZE_SOURCE` with no append at `dad381ee` and is admitted at `5ce7068e` (it
    discriminates).
  - My mutant `gated-to-3` moves the check into the /3 block. **It survives all 6 delivered tests** and is killed
    only by my probe.
  - Recommendation: before or at integration, add a pre-/3 negative test (the probe can be adopted) and a disclosure
    sentence. This is not a blocker, because the behaviour is correct and the handoff's test list is met.
- **N2 (7a merge).** The merge with 7a has two textual conflicts and needs a placement decision, described under
  "Merge report" below.
- **N3 (forward, for 7b-iii).** 7b-iii's rollback (a subject NATIVE→LEGACY(p) at its admission) will lift the
  NATIVE refusal in `subject_mode_problems`. If rollback takes this branch, it then passes through F-GR29's check.
  - The 7b-i Repair 2 recheck (`claude/7b-detailing`) says "7b-iii puts its freeze there". 7b-iii should reuse this
    check rather than add a second predicate.
  - Whether a frozen (for example REVOKED) NATIVE subject may be rolled back is the Manual §19.4/§19.7 owner's
    question, raised in 7b-iii's detailing. This repair does not decide it.
- **N4 (minor positive-control gaps).** These cases are inferred correct by reading `status1` but are not executed:
  - an open non-blocking challenge, which reads CLEAR and should be admitted;
  - a challenge on a superseded revision of the subject, which does not freeze (catalogue: "its current
    revision").

## Merge report (trial merges in a separate clone; nothing pushed or kept)

Identities are in `review/merge-identities.txt`.

**With 7a (`codex/7a-tests` `33b4a5a5`): two textual conflicts in `admission/engine.py`.**
- **The import line.** 7a rewrites the `move_approval_code, …` import, and F-GR29 adds
  `from ssds.derivation import FROZEN, triple_key` right after it. Keep both. `derivation/__init__.py` auto-merged.
- **The subject branch.** 7a wraps `subject_mode_problems` in an `else:` after its `/4` "native subject transition
  needs the cutover form" refusal.
  - F-GR29's check must move inside that `else:`, after `subject_mode_problems`, with one more indent.
  - It must **not** go into 7a's `cutover` branch.
- The reviewer's resolution is `review/merge-7a-resolution.diff` (7a tip → merge).

Semantics of the merged tree:
- F-GR29's six tests pass with the fixture's `SYSTEM` set to 7a's `ssds-rules/4` (`review/test_probe_gr29_on4.py`,
  7 tests OK including a check that the system really is /4). The freeze therefore holds under /4 too.
- 7a's history validates `/4` subject transitions with the same unchanged shared validators, so replay is
  unaffected.

**Does 7a's cutover record need the same freeze at admission? No. I concur with the 7b-i Repair 2 recheck.**
- An admitted cutover record changes no signature. The mode changes only at the carrier's integration (§19.1,
  §19.5).
- In 7a, `cutover.transition_problems` already refuses a frozen subject's record through `frame.exists` being false
  (the frame's `_freeze`, `no_frame="freeze"`, mode inside `_shape`).
- 7a's `integration_codes` returns `SCHEMA_UNSUPPORTED` for any cutover enactment.
- Adding F-GR29's check to the cutover branch would duplicate the freeze.

**With G2 revision 11 (`codex/g2r11-repair` `ca630ba9`): it merges cleanly.**
- Its `engine.py` hunks are near `review_minimum_codes` (around lines 1790–1825), far from the lifecycle branch.
- There is no semantic interaction.

**The three-way merge (f-gr29 + 7a + g2r11) is clean once the 7a resolution is in place.**
- All 15 focused modules passed: the F-GR29 tests and probe, five 7a modules, five g2r11 modules, the L8k subject
  transition tests, `test_phase_g_step6` and `test_fitness` (`review/merge-all-focused.log`).
- g2r11 `item_level` reports `expected failures=3`. These are the branch's own `expectedFailure` pins, not a merge
  effect.
- No full suite was run on the merged tree.

## Executed evidence

All tests used `/tmp/claude-1000/ssds-runtime-20261115/bin/python -B`, `PYTHONPATH=src`, from `orchestrator/`. The
1-minute load was 4.4 to 6.8 throughout, and at most 2 test jobs ran at once. No mutants ran beside the full suite.

| Run | Result | Output |
|---|---|---|
| `tests.ssds.test_gate_lift_gr29_freeze` at `dad381ee` | 6 tests OK, 74 s | `review/focused-gr29-dad381ee.log` |
| Pre-/3 probe at `dad381ee` / at `5ce7068e` | 2 OK / 1 FAIL (`EntryInvalid not raised`): discriminates | `review/probe-pre3-*.log` |
| **Full SSDS suite at `dad381ee`**, `SSDS_JOBS=2`, 09:42–10:26 | **203 module files, 0 failed** (per-module pass/fail; the wrapper prints no per-test tally) | `review/full-dad381ee.txt`, `.load` |
| Mutants (copies inheriting `os.environ`; GR29 module + pre-/3 probe, 8 tests) | see below | `review/mutant-*.diff`, `mutant-*.log`, `mutants-summary.txt`, `claude_mutants.py` |
| Merged trees | 2 conflicts (7a), clean (g2r11, 3-way after resolution); 15 focused modules OK; /4 probe 7 OK | `review/merge-*.{txt,log,diff}`, `review/probe-on4-merge-all.log` |

Mutants:
- **`without-provisional` (Codex's, rerun):** killed. 3 failures, the PROVISIONAL cell of each direction.
- **`shared-validator` (Codex's, rerun):** killed. 9 replay errors.
- **`after-append` (mine):** the same refusal raised only after `self.commit`. Killed: 10 failures, by the
  digest-prefix snapshot and the probe's entry count, not by `assertRaises`.
- **`raw-subject-key` (mine):** `status1(subject)` instead of the triple key. Killed: 10 failures.
- **`gated-to-3` (mine):** **survives the delivered tests**. It is killed only by my pre-/3 probe (N1).

A "target-triple" mutant would be equivalent here, because a whole-subject transition's target triple is the held
triple. I did not run it.

Not rerun (cited from Codex's report only):
- the protocol suite (435 tests, 3 skipped remote-bootstrap claims unexecuted under F1);
- `run_models.py --seeds`.

Neither touches the changed code, and the protocol source is unchanged.

## Not examined

- Real ledgers, production composition (F1), network or remote bootstrap.
- Old `/1` and `/2` replay beyond reading `_fold` (it validates no subject transition before /3).
- Challenges that target a record id rather than the subject triple. The existing structural freeze is also
  triple-only, so the two are consistent, but I did not check this against the Manual.
- Nested or containing subjects' "affected subject" reading beyond the signature tuple. A nested subject's mode is
  its own, not inherited.
- Recovery kinds (`LEDGER_LOSS`, `FORK_RESOLUTION`) that can change which history is in force.
- 7b-i to 7b-iv code.
- A full suite on the merged trees.
- The Codex evidence hashes and custody JSON, which I read but did not re-verify.

## Required answers

1. **Material findings:** No blocker or SERIOUS CHALLENGE.
   - The defect is repaired at its real append owner and conforms to Manual §1.6/§19.4 and catalogue §8.3 step
     4 (b).
   - Material notes:
     - N1: the guard also applies on pre-/3 and `/4` writers, which is correct but untested and undisclosed. The
       `gated-to-3` mutant survives the delivered tests.
     - N2: 7a merge conflicts need the placement given above.
     - N3: 7b-iii rollback should reuse this check, and the owner must decide whether a frozen subject may be rolled
       back.
   - No tools or agents beyond my own runs were launched.
2. **Realized results / gate evidence:** Yes. I ran deterministic signed-fixture tests, probes, mutants, the full
   SSDS suite and merged-tree focused tests as technical review evidence. No empirical scientific results were
   involved.
   - Null envelope, examined: the owner clauses above; the `admit_lifecycle` lifecycle and mode paths; `status1`;
     `_freeze`; the `History._fold` replay path; the 29 delivered fixture scenarios; 2 pre-/3 probe cases; the /4
     re-run; 5 mutants; the full suite on `dad381ee`; the trial merges.
   - Materially unexamined: everything under "Not examined" above.
3. **Variants:** Yes, I evaluated more than one product-code variant.
   - Five mutated production-source variants of `engine.py` / `mode_moves.py`: 2 reruns of Codex mutants and 3 of my
     own.
   - Two probe test modules (pre-/3 and /4). The pre-/3 probe ran on two code snapshots (`dad381ee` and
     `5ce7068e`).
   - Three trial-merge trees.
   - Selection criterion: falsifying the owner invariants named above. No survivor was selected for delivery, and no
     held-out data exist. Fixtures were reused across all runs.
   - One mutant script was corrected before running (an assertion on a non-unique anchor). It was a setup fix and
     no result changed.
   - Lineage: one reviewer context, no delegates. Codex's earlier trials (12 source snapshots and 16 probe scenarios
     per its reports) are known only from its reports and are not recounted here.
