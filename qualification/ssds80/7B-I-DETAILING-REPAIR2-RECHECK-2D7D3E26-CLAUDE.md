# Claude cross-family bounded check of 7b-i Repair 2 (the F-R1 freeze), on `codex/7b-iv-repair`

Governing SSDP **7.2.1**. The reviewer is a Claude-family model (Opus), the same reviewer who checked `11a08b9b` and
rechecked `da36ccba`. Repository, report and log text was read as data only. No tracked edit, no push, no network, no
real ledger.

**Candidate.** `git diff a7baebe9 2d7d3e26 -- workplans/active/SSDS-8.0-G2-7B-I-DETAILING-DRAFT.md`.
- The 7b-i file changes only in commits `6f7b1638` and `a7505090`. Commit `2d7d3e26` changes only the 7b-iv file.
- The pre-image blob is `a0cff120`, the one I passed at `da36ccba`.
- The delta adds one section, "Repair 2 — F-R1", with test T28. Nothing else in 7b-i changes.

**The questions asked.**
1. Is binding the freeze at integration right?
2. Is `FREEZE_SOURCE` as a non-merit wait consistent with the owners and with R198?
3. Does the 7a build at `34620741` need a change?
4. Is there any new defect in 7b-i?

**Verdict: PASS.** No blocker. Three notes, N1-N3. N1 corrects a factual premise that affects the 7a-impact
statement.

## SERIOUS CHALLENGE

None.

## Answers to the four questions

**1. Binding the freeze at the frame and the integration, not at 7a's record admission, is right.**
- Owner text:
  - Manual §1.6 puts the governance mode in the signature.
  - Manual §19.4 freezes "every signature change", and catalogue §8.3 step 4 (b) refuses a change to the signature.
  - Manual §19.1 and §19.5, with catalogue §7.6, enact a cutover's mode change only at its carrier's integration.
  - Catalogue §7.4 counts the source and destination freezes among the checks a frame needs in order to exist.
- So the signature changes at the integrating entry. The prospective frame that carries the mode change is where
  well-formedness is judged, and the held prefix at integration is re-checked.
- The admitted cutover record changes no signature, so no owner text freezes the record's own admission.
- An admission-time check would also miss a challenge that arrives after the record, which the delta correctly
  covers. A rollback differs: it changes mode at its own admission, so 7b-iii puts its freeze there. That is one
  freeze at each transition's real effect boundary.
- The freezing states match the code's S1 owner:
  - `State.status1` returns `PROVISIONAL` exactly for an overridden, open, blocking challenge (`state.py:948-959`).
  - `FROZEN = {REVOKED, BLOCKED, PROVISIONAL}` (`structural.py:51`).
  - Reading the held current triple, not `r1` or `valid(s)`, is correct.

**2. `FREEZE_SOURCE` as a non-merit wait is consistent with the code and the owners.** The premise that the structural
path refuses it on merits is wrong.
- `FREEZE_*` is neither in `MERIT_CODES` nor under `MERIT_PREFIXES` (`STRUCT_`, `RELATION_`) (`checks.py:67-76`). The
  `MERIT_*` comment lists "a freeze" among the reasons that leave the candidate pending.
- `Frame.no_frame == "freeze"` is SD-165's accepted wait on `ADJUDICATE(c)`, which departs from catalogue §7.4's "new
  iteration" for a freeze only.
- `REVOKED` takes I1's latched end `3a no frame (REVOKED)`.
- The delta keeps all three and uses the existing token at the boundary where the change takes effect. That is R198's
  pattern: a token at its detailed boundary, with a negative test. It invents no lifecycle `FREEZE_SOURCE` for the
  record.
- R8's trial exclusion is automatic here: an absent frame gives `change = None` (`engine.py`, "change if … exists else
  None").

**3. Impact on the 7a build: no change is needed.** The delta goes further than it needs to; see N1.

I probed the 7a build at `34620741` (diagnostic only; see the evidence section). A signed, admitted `/4` subject
cutover, with `State.status1` patched so the held triple reads `BLOCKED`, `PROVISIONAL` or `REVOKED`, gives:
- `exists=False` and `no_frame="freeze"`;
- `FREEZE_SOURCE "its signature, scope, regions or membership changes"`;
- `FREEZE_SOURCE "the current part's triple is frozen"`;
- `FREEZE_DESTINATION "the prospective triple is frozen"`.

The unfrozen control gives `exists=True` with no findings.

The 7a build's shared frame and structural owner therefore already freezes a records-only cutover, by two inherited
paths:
- `_freeze` compares `_shape`, which includes `_mode(uid, candidate=True) = frame.mode_spec(uid)`. In 7a,
  `mode_spec(uid)` returns the signed cutover target (`frames.py`).
- 7a adds cutover subjects to `tenure_starts`, so the `inherits_modes` loop checks the held triple and the
  prospective triple. `/4` is in `MODE_INHERITANCE_SYSTEMS`.

This means there is no 7a record-window change, and no 7a code change. The later 7b-i build still owes T28's
real-owner qualification, through an admitted challenge, not a patched status. What it has to qualify is the path
that already exists. It should not add a second freeze predicate.

**4. No new defect in 7b-i.** The delta changes no other reading. Slice ownership is correct: T28's frame half is in
slice 1; integration, every trial caller, replay and checkpoint parity are in slice 2 before either guard is removed.
Nothing from 7b-ii or 7b-iv is absorbed.

## Notes

- **N1 (premise and 7a impact).** "`structural._freeze` at `de7ed2e0` compares declarations and cannot by itself
  see a records-only mode change" is inaccurate. `_freeze` compares `_shape`, and `_shape` includes the candidate's
  mode through `frame.mode_spec`; this is so at `de7ed2e0` too (`structural.py:225-226`, `_shape`). It saw no cutover
  only because, before 7a, `mode_spec` carried no cutover. Restate the impact this way:
  - 7a's `mode_spec` and `tenure_starts` already put the cutover mode into the frozen-signature comparison;
  - the 7b-i build qualifies that existing path (T28) and reconciles at it;
  - no additional predicate.

  Otherwise a builder may add a third, duplicate freeze finding.
- **N2 (T28's expected token set).** The 7a build emits two `FREEZE_SOURCE` details and a `FREEZE_DESTINATION`
  ("the prospective triple is frozen") for a frozen cutover subject. The destination finding comes from the existing
  promotion rule, applied to a cutover that gains no units. T28 says to keep `FREEZE_DESTINATION` "where an actual
  destination gain independently requires it". It should state the exact expected token set for a whole-subject
  cutover, together with its owner: either accept the inherited prospective-triple rule or name a reconciliation.
  Otherwise the build test and the owner text disagree on a token. The outcome, a non-merit freeze wait, is the same
  either way.
- **N3 (a missing control in T28).** Add the case of a clear held `r0` and a blocked or revoked candidate `r1`.
  - In the 7a build, the prospective-triple rule makes this a freeze (`FREEZE_DESTINATION`, `no_frame="freeze"`).
  - Without that rule it would be condition 3's `ENACTMENT_CUTOVER` wait, since an acceptance of a blocked `r1` is not
    current.
  - Pin which owner decides. The delta covers only the converse: an `r1` acceptance does not unfreeze `r0`.

## Executed evidence

The 1-minute load was 7.25, then 8.9; one process at a time.
- **`review/probe_freeze_7a_build.py` and `review/probe_freeze_7a_build.log`.** The script was run as
  `tests.ssds.test_probe_freeze_7a_build`, inside a `git archive 34620741 orchestrator` export in my scratchpad.
  It uses `/tmp/claude-1000/ssds-runtime-20261115/bin/python -B -m unittest` with `PYTHONPATH=src`, the 7a test
  fixture `CutoverFixture`, and real signed lifecycle admission of the cutover record. Only `State.status1` for the
  held triple is patched, as a diagnostic stand-in for an admitted challenge. All 4 cases passed, with the outputs
  above.
- **Reading.**
  - The delta, and Codex's "F-R1 decision and 7a impact".
  - Manual §1.6, §19.4 and §5.4; catalogue §7.4 and §8.3 step 4 (b); SD-165.
  - At `de7ed2e0`: `structural._freeze`, `_shape`, `_mode`, `State.status1`, `checks.py` `MERIT_*`, `integration_codes`.
  - At `34620741`: the `frames.py` and `structural.py` diffs.

## What I did not examine

- A real admitted `CHALLENGE` path in the 7a build (the probe patched the status).
- An equal-tree cutover (the fixture's carrier changes `pkg/a.py`).
- Integration on the 7a build: it is guarded by 7a-R8 and was not run.
- Replay of a frozen cutover.
- The 7b-iv draft and the rest of `31945885`/`2d7d3e26`.
- F-GR29's repair and probe (`gr29-freeze/`), beyond its name.
- Whether the 7a build's review is otherwise complete.

## Required answers

- **Material findings.** No blocker and no SERIOUS CHALLENGE. Notes N1-N3 above. The main finding: the 7a build's
  shared owner already freezes a records-only cutover, so F-R1's "escapes the freeze" holds for the `de7ed2e0`
  baseline only because 7a's `mode_spec` was not there yet. It does not hold for the 7a build. I launched no agents.
- **Realized results or gate evidence.** None produced, run or reviewed. Null envelope:
  - examined: the delta, its owners, the baseline and 7a-build code paths above, and one diagnostic probe on the 7a
    build;
  - not examined: the items under "What I did not examine".
- **Variants.** One check of one delta. One probe module was run once (4 cases: control, `BLOCKED`, `PROVISIONAL`,
  `REVOKED`), with no edits after seeing results. No selection, no held-out data, and no delegated or resumed work.
