# Claude cross-family bounded recheck of the 7b-i detailing repair at `da36ccba`

Governing SSDP **7.2.1**. The reviewer is a Claude-family model (Opus), the same reviewer as the check of
`11a08b9b`.

**Candidate.** `codex/7b-i-repair` at `da36ccba`, parent `11a08b9b`.
- The only changed file is `workplans/active/SSDS-8.0-G2-7B-I-DETAILING-DRAFT.md`.
- Its blob is `a0cff120`, recomputed with `git hash-object` and matching the repair report.
- `git diff --check 11a08b9b da36ccba` is clean.

**Scope.** This is a bounded recheck of B1, B2 and N1-N7 and of the whole diff (161 lines added, 73 removed). The
semantic and code baseline is still `de7ed2e0`. Repository, report and log text was read as data only. No tracked
edit, no push, no network, no real ledger.

**Verdict: PASS.** B1 and B2 are closed at their owners, and N1-N7 are each closed or disclosed. The repair introduces
no new blocker and absorbs nothing from 7b-ii..iv. One new note, RN1, is a token-attribution detail that the build
must reconcile. It does not change any outcome.

## SERIOUS CHALLENGE

None. SC-L9T1-1 and SC-G2 remain with their Manual owners, unchanged.

## Closure of the earlier findings

**B1 (conditions 5 and 6): closed.**
- What R2's rows 5-6, R7 and T15 now require: the one own-enactment record, admitted at `p_c <= n`, acting in an
  existing `F`, with its signature, designation, source and window verified at its own pre-entry prefix (7a's query
  and 7a-R4).
- What was removed: the invented S2 currency, the "basis/standing/continuity" checks and the later key-compromise
  effect. The draft now explicitly forbids calling `Support.current` on the record or adding the kind to `EVALUATED`.
- Owners, checked:
  - Manual §5.4 says "lifecycle records are S0 constants" (I read this at `de7ed2e0`).
  - The register's S-26 row reads "current only in its own enactment" as the enactment binding.
  - The settled model `cutover_integration` gives own enactment `ENACT`, other `PENDING`.
- T15's expected values are now owned: own acting record integrates; a foreign or not-yet-admitted record gives no
  permission; a carrier without its own record stays ordinary; a source mismatch means no frame. Conditions 3 and 4
  keep their own evaluated-record controls.

**B2 (condition 2's exemption): closed.**
- R4 now reads (d) on the subject's own revision: no equivalence when `rev(s, B_Y) == rev(s, M_n(Y))`, including when
  an allowed change elsewhere alters the carrier tree. It explicitly does not require an `(s, r, r)` self-equivalence.
- The whole unchanged tree is stated as a sufficient case of that reading, not the only one. That matches every
  owner:
  - item 141's "All as recommended" answer to C57;
  - S-27 (d)'s question "An unchanged revision", with its proposal "holds with none, since no revision changed";
  - the register's W3 label "unchanged-revision exemption";
  - the settled case `an_unchanged_revision_holds_condition_2`.
- SD-232 (d)'s "unchanged tree" wording is consistent with this reading: every whole unchanged tree has an unchanged
  subject revision.
- Nothing is selected from the rejected alternative. The model-limit claim is gone. Conditions 3, ordinary gates,
  the §13.3 verifier minimum and (c)'s fail-closed rule are kept.
- T25 adds the mutant "exemption narrowed to whole tree", which T7 must kill.
- No question is needed, because the reading is the answered recommendation, not a new choice.

**N1 (the empty integration branch): closed.**
- R4 now separates `merged == head_tree` (how the commit is built) from an unchanged carrier.
- A changed carrier whose change is already at the head, even identically, ends at "3 own-unit move" under S-16. S-16
  says "an identical change by the head counts too". The code agrees: `frames.py:156-162` and `items.py:296-297`.
- T7 tests this with no mode or tenure effect. The repair's probe, which I reran, confirms that `icommit_spec` picks
  the empty branch even though `tree(C) != tree(B)`.

**N2 (slice ownership): closed.** Slice 2 now owns all T2-T23 and T25-T27 integration and replay trajectories,
including full T16/T21, T22's checkpoint boundaries and T23 (the replacement for the readback guard). T22/T23 are only
rerun as regression in slice 3. No integration or replay acceptance is deferred past the slice that removes the
guards.

**N3 (policy parsing on old systems): closed as a disclosed D4 choice.**
- R3 and R12 state the choice, the system-gated alternative, and the cost: the baseline refuses the key as
  `unknown policy key in domain D4` (rechecked).
- The "SD-228 entails it" claim is withdrawn.
- T24 adds old-system cold and checkpoint replay with and without the key, plus a malformed-key control, and forbids
  rewriting an old recorded refusal as an acceptance.
- L10 lists the cost.

**N4 (same-request premises): closed.**
- R2 now names all four kinds: `RECONSTRUCTION_PROPOSAL`, `EQUIVALENCE`, prospective `ACCEPTANCE`, `LEGACY_RELEASE`.
- T27 tests each one separately, keeps any earlier refusal, and pairs each with a later valid request.
- Owner: catalogue §11.5 (3), "carrying no new judgment" (read).

**N5 (the token for condition 3): closed.** The `ENACTMENT_CUTOVER`-only mapping for condition 3 is stated as a D4
choice, with `ENACTMENT_MISSING` named as the available alternative. Both stay non-merit, and L10 discloses it.

**N6 (permanent waits): closed.** R8 and L10 disclose that a non-merit wait can be permanent and that the wait alone
opens no route to a new iteration. No retry or decline mechanism is added.

**N7 (`_carried` on a cutover frame): closed as an owed obligation.** R6, T11 and slice 1 require the real
`eligible_releases(..., carried=True)` to go through `_carried` on the mode-only cutover frame, with no direct approval
that could mask it. Drift removes the release (T12). The draft correctly says this check is owed and not executed.

## New findings

No new blocker.

**RN1 (note, T7 and R4): which refusal code the S-16 case produces.** The draft now says the already-at-head own-unit
case is "refused on merits". That is owned by S-16 ("Admission refuses such an integration on its merits, so F35
names `X`"). However, R98, as built in `pending_codes`, refuses a request for an `X` that derivation has already ended
with `OBLIGATION_PREDICATE_UNMET`, which is non-merit, "since `X` has already ended in derivation". `STALE_RETAINED`
does not fire on an identical change. So the real Admission may return R98's code here.

The outcomes the draft relies on are the same either way: `X` ended, the item takes a new iteration, and there is no
mode, tenure or publication effect. The build should therefore assert those, and take the exact token from whichever
of S-16 or R98 the existing L4 integration owner realizes. A pre-existing difference between S-16 and R98 should be
recorded at that owner, not settled by 7b-i.

**Boundary.** The repair adds nothing from 7b-ii..iv. The S-16 route belongs to the existing integration owner. R7
explicitly claims no new recovery qualification. The deferral table is unchanged except for L10's added disclosures.

## Executed evidence

The 1-minute load was 8.09, then 13.42 before the rerun; one process at a time.
- **`review/probe-repair-rerun.py` and `.log`.** This is Codex's `repair-1/probe-repair.py`, with only `ROOT` changed
  to my `git archive de7ed2e0` export at `/tmp/claude-1000/src` (shown by `diff`). It was run from that export's
  `orchestrator/` with `PYTHONPATH=src` and `/tmp/claude-1000/ssds-runtime-20261115/bin/python -B`. Exit 0; the same
  10 fixed checks passed:
  - lifecycle tier, and no lifecycle kind in `EVALUATED`;
  - the settled S-26 and S-27 cases;
  - an unchanged subject with an unrelated change gives True; a changed subject with no equivalence gives False;
  - the already-at-head changed candidate gets the empty branch, with `tree(C) != tree(B)`;
  - the baseline rejects the typed policy key.
- **Reading.** The full diff, `frames.py` `own_units`/`own_unit_moved`, `items.py` end 3, S-16 in the Stage S round,
  GL R98, catalogue §11.5, and Manual §5.4.
- **Reused from my check of `11a08b9b`.** `review/probe-review.log` and `review/run-models-seeds.log`. The model inputs
  are unchanged and the repair touches no model.

## What I did not examine

- The 7a and revision-11 builds, and any built 7b-i behavior.
- Which code the real Admission returns for the S-16 case (RN1).
- `legacy_release._carried` on a cutover frame (owed, N7).
- Codex's bindings and bundle beyond the blob and diff checks.
- The parts of the draft the diff did not touch, beyond my earlier check.
- Real ledgers and publisher trajectories.

## Required answers

- **Material findings.** B1, B2 and N1-N7 are closed or disclosed. There is one new note, RN1. No new blocker and no
  SERIOUS CHALLENGE. I launched no agents.
- **Realized results or gate evidence.** None produced, run or reviewed. Null envelope:
  - examined: the repaired draft and its diff, the owners listed above, the baseline code paths, and Codex's repair
    probe, rerun once;
  - not examined: the items under "What I did not examine".
- **Variants.** One recheck of one repaired candidate. One probe rerun once, unmodified except for its root path, with
  no edits after seeing results. No selection, no held-out data, and no delegated or resumed work. Probes from my
  earlier check are reused, not rerun.
