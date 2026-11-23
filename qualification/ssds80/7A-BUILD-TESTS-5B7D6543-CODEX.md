# 7a bounded D4 test follow-up — stopped on N3 parity finding

**Disposition: BLOCKED at N3; no production repair or readiness claim.** Governing SSDP **7.2.1**.
The handoff explicitly requires stopping if the `/4` prospective-tenure branch changes promotion/restoration
behavior. Two new real-owner differential tests show that it does. They remain ordinary failing tests in the
delivered commit, without skipping, weakening, or `expectedFailure`. The full SSDS suite was **not run** after
this stop condition; it remains an outstanding acceptance obligation. The completed boundary tests pass.

No new SERIOUS CHALLENGE is asserted: the evidence establishes a query-behavior difference requiring disposition,
not that the Manual is false or that `/4` integrates incorrectly. Inherited SC-L9T1-1/SC-G2 remain with their
existing owners. This report neither resolves them nor accepts any gate.

## Identity, scope and delivery

- Implementer: GPT-family Codex, this session. The user requested `gpt-6.1-sol`; this session cannot attest or
  switch its exact runtime model. No claim of that exact model identity or independent Review is made.
- Clone: `/tmp/codex-7a-build`, initially clean on `codex/7a-build` at
  `346207417aefe3c5919f11126312fb15f67e6e0e`. Created `codex/7a-tests` there as authorized.
- One new commit: **`5b7d6543af803f6d4c3c902c2a25ae885136f0f6`**,
  `Pin 7a review boundaries and reproduce native tenure parity gap`.
- Bundle: [codex-7a-tests.bundle](codex-7a-tests.bundle), created immediately after the commit and verified.
  Head is the commit above; prerequisite is `de7ed2e0e8070058e46ffd04331559920f3d4ad8`.
  SHA-256: `a31d093fd79034519179f732dc4544d9177bd6e4dbcc8a14a9aa4271e9a51f0e`.
- Exactly three changed files, all under `orchestrator/tests/ssds/`:
  `test_phase_g_7a_admission.py`, `test_phase_g_7a_frames.py`, and new `test_phase_g_7a_native_parity.py`.
  The clone is clean after commit. Production source and all protected owners are unchanged.
- No push, network, real ledger, subagent, revision-11 file edit, Manual/catalogue/workplan/model/PEM/release-state
  edit or protocol generation. Main-repository writes are confined to this authorized scratch folder.
  Project PEM stayed cold for this bounded new test task. Global agent memory was consulted only for orientation;
  all substantive bindings and expected behavior were resolved from this handoff and the current pinned owners.

The authority is `workplans/active/SSDS-8.0-G2-7A-DETAILING-DRAFT.md` at the pinned baseline
(blob `4f9311630f2839f0a07b8ae8f8bf4e6650194e70`), especially R1/R4/R5/R8 and T8/T10/T15, plus the explicit
follow-up handoff. Manual blob `38f75696a94a3eb8565fccb3f09f2eba6bbc09c9`; catalogue blob
`90bf3eae031966bc7f2324082428ef33c381fd46`. Exact hashes for the handoffs, review/probes and relevant code are in
[source-bindings.json](tests-followup/source-bindings.json). The source repository's release-state owner confirms
accepted-current SSDP 7.2.1; no branch-position inference was used.

## N3 finding: prospective queries differ without a cutover

**Observation.** `NativeParity` creates fresh signed `/3` and `/4` fixtures, using each system's native mode token.
It admits a parent acceptance, an ordinary AUTHOR result promoting `p`, a review and a qualified prospective
acceptance, then integrates through the real Admission/Publisher path. The restoration trajectory additionally
demotes `p` to absence, integrates that change, and restores the identical triple under a new result and acceptance.
Every examined frame has **no cutover record**. Only fixture-specific identities are normalized for comparison.

| Observable before integrating the tenure start | `/3` promotion | `/4` promotion | `/3` restoration | `/4` restoration |
|---|---|---|---|---|
| `Runs.rid(p)` equals the carrier-enactment run | false | true | true | true |
| `Support.acceptances(p)` selects exactly the fresh prospective acceptance | false | true | false | true |
| ACCEPT obligation remains open after that witness | false | false | false | false |
| Enactment preflight waiting components | empty | empty | empty | empty |

Both systems refuse the missing proof with `ENACTMENT_MISSING` before the fresh acceptance, subsequently
integrate successfully, select the fresh acceptance in admitted ACC, and bind it to the new tenure. Restoration
also excludes the former acceptance from the new tenure. Thus **no difference in these integration/binding
verdicts was demonstrated**. The differences are in real prospective query results; the promotion run difference
is also observable independently of the acceptance selection.

**Cause and owner binding.** At baseline `derivation/state.py:726-730`, `State.prospective_tenure` enables the
`/4` branch for every `frame.starts_tenure(subject)`, including promotions/restorations.
`derivation/runs.py:89` and `derivation/support.py:369-372` consume it. R1 says `/4` inherits applicable built
`/3` mechanisms with only 7a's subject-record/frame delta enabled. R5 says to share tenure-start classification
between prospective selection, preflight and run selection. Manual §7.6 and §19.4, and catalogue §7.5/§7.6/§19.4,
own prospective acceptance and single-tenure binding, but do not themselves settle this `/3` versus `/4`
implementation-query difference. The handoff's N3 explicitly supplies the parity-or-stop requirement.

**Interpretation/status.** AI implementer reports a **D4 parity finding**, not an adjudication that `/3` or `/4`
is the correct prospective query behavior. The two comparisons fail at their parity assertions after all real
trajectory prerequisites and integrations pass. No code was narrowed to cutovers and no owner was rewritten.
The same reviewer should disposition this finding against R1/R5 and the cited owners before the follow-up
continues or any intended expansion is accepted. Revisit when that disposition is explicit; retain these
receipts with this 7a-stage implementation identity.

## Tests added by note

| Note | Test and discriminator | Result |
|---|---|---|
| N1 / R5 / T8 | `WitnessControls.test_membership_move_into_cutover_subject_is_not_covered`: demote UNGOVERNED `design` into `s1`, expand scope for its bytes; retain `STRUCT_MODE_MIXED` on `design`, absent/ill-formed frame. Adapted reviewer P2 | PASS; widening coverage to all incoming units is killed |
| N2 / R8 / T15 | `Window.test_undeclared_merge_branch_cutover_integration_is_unsupported_on_readback`: real `IntegrationCommitWriter` merge, no prior rebase declaration, manufactured accepted entry at the semantic readback boundary; cold and checkpoint-resumed both raise `Undecidable("premature cutover integration")`. Adapted P3 | PASS; removing fallback is killed in both subtests |
| N3 | `NativeParity.test_promotion_preserves_three_system_behavior` and `.test_restoration_preserves_three_system_behavior` | **2 FAIL**, finding above; no fixture/import errors |
| N7 freeze | `WitnessControls.test_admitted_blocking_challenge_freezes_mode_only_cutover_frame`: signed, actually admitted blocking challenge after the valid cutover; frame becomes absent with `no_frame="freeze"`, `FREEZE_SOURCE`, admitted mode still legacy and carrier still pending | PASS; no status patch |
| N7 adoption | `Prospective.test_records_only_adoption_cannot_borrow_pending_cutover`: real adoption-frame constructor with a supplied same-kind delta; no enactment, cutover, native mode or tenure start borrowed from the pending carrier | PASS; derivation-only control, no absorption/adoption Admission claim |

Each added test's docstring cites its owner and discriminator. Existing expected values were not changed.
The N2 temporary refusal is explicitly marked for replacement at 7b-i. Freeze coverage here is one admitted
BLOCKED case; overridden PROVISIONAL, REVOKED and resolution/unfreezing are not claimed.

## Required N4–N6 disclosures

- **N4:** the existing `/4` execution-context rows are implementer-chosen D4 rules: historical reuse
  `{/1,/3,/4}`, new observation `{/4}`. They are proposed D4 choices, not owner-derived expected values or
  stakeholder acceptance. This follow-up changes neither those rows nor their tests.
- **N5:** the bounded search found overlapping coverage machinery in `Workflow.plan_acceptances` /
  `Workflow.covered` (`workflow.py:175-197`) and `Plans.tightens_to_current` (`plans.py:749-763`).
  `cutover._accepted_item` (`cutover.py:80-108`) locally recomposes the accepted-item scan and tightening
  relation, using the existing `item_at` and `tightens` primitives. It is **partial duplication**, with no exact
  interchangeable helper found: the cutover query binds the result's immutable item revision at the pre-result
  prefix; `covered(unit)` answers for the then-current item, checks the current Objective and restricts
  provisional coverage. Do not substitute the latter by guess. Predicate equivalence, especially Objective/
  provisional cases, was not qualified here. Reconciliation remains with slice 4's real Workflow consumption;
  this is a disclosure, not a new production repair or demonstrated admission exploit.
- **N6:** unchanged. This test-only follow-up changes no old-system production verdict, schema diagnostic,
  dispatch branch or fold. The review's original N6 shared-code effects remain disclosures about `34620741`.

## Executed evidence and limits

All runtime tests used `/tmp/claude-1000/ssds-runtime-20261115/bin/python -B`, from the clone's `orchestrator/`
with `PYTHONPATH=src`. Load was checked before heavy runs (observed 1-minute values about 7–8); at most two jobs,
never mutants beside a full suite. Mutation cases ran serially in separate fresh copies and inherited
`os.environ`; [run-mutants.py](tests-followup/run-mutants.py) and [mutants.json](tests-followup/mutants.json)
retain exact patches, source hashes, copy paths, commands' test identities, timing and return codes.

| Evidence | Result | Path |
|---|---|---|
| Four existing focused modules: schema, activation, admission, frames | **48 PASS**, 142.540 s | [focused-final.log](tests-followup/focused-final.log) |
| New native parity module | **2 FAIL**, 39.693 s, assertion failures only | [native-parity.log](tests-followup/native-parity.log) |
| No-op copy, four N1/N2/N7 tests | SURVIVED, 4 PASS | [noop.log](tests-followup/noop.log) |
| Incoming-unit coverage mutant, N1 test | KILLED, 1 assertion failure | [coverage-includes-moves-into-subject.log](tests-followup/coverage-includes-moves-into-subject.log) |
| Undeclared-rebase fallback mutant, N2 test | KILLED, cold and checkpoint subtests fail | [readback-drops-rebase-fallback.log](tests-followup/readback-drops-rebase-fallback.log) |
| `git diff --check 34620741 HEAD`, staged check, protected-path diff, bundle verification | PASS; only the three test files changed | [delivery.json](tests-followup/delivery.json) |
| Full SSDS suite once | **NOT RUN: explicit N3 stop condition; outstanding, blocking readiness** | No full-suite receipt from this run |

Earlier instrument error is retained: [focused-initial.log](tests-followup/focused-initial.log) ran 33 tests,
32 passing and one ERROR because my adoption control passed an empty list and then dereferenced the constructor's
`None`. This was my fixture error, not a product defect. I corrected it to a supplied nonempty same-kind delta;
[adoption-control.log](tests-followup/adoption-control.log) passed once and the final focused run passed it again.
An earlier shell redirection targeted the not-yet-created scratch evidence directory, so no tests launched;
the directory was then created at the authorized absolute location. No failed realization is counted as a pass.

Deviation: full regression was stopped under N3 rather than completed. Protocol/model/package suites were not
rerun by this narrower handoff; no protocol source or generated descendant changed. No production fix was
attempted. The commit intentionally preserves two red reproduction tests and is **not a green acceptance
candidate**. Slice 4, 7b cutover integration/fold, D1/D2 counting trajectories and their own gates remain outside
this follow-up. The reviewer and stakeholder retain their separate authority.

## Three required answers

1. **Material findings:** N3's promotion/restoration query parity difference above; N1/N2's test gaps now have
   discriminating tests; N7's admitted challenge and adoption control pass. N5 is partial ownership overlap,
   not a proven exploit. No material scientific finding or new SERIOUS CHALLENGE. Materiality basis: authorized
   mode/membership boundaries, corrupt-history refusal, prospective witness/run selection and challenge freeze.
2. **Realized results / gate evidence and null envelope:** this work produced engineering test/mutation evidence
   that may support later human review, not scientific results, G2 acceptance or production qualification.
   Examined: these pinned owners, the review/probes, four existing focused modules, four new boundary cases,
   two signed-system differential tests and two mutants plus no-op. Materially unexamined: full SSDS regression,
   real shadow history, assembled slice 4, D1/D2 assessment/gate effects of N3, 7b integration/folding/rollback,
   all freeze states, live concurrency/performance and independent review of this result. No accepted D1/D2
   scientific authority is relied on for a scientific judgment; no scientific tension search is claimed.
3. **Variants:** this session used one unchanged production candidate (`34620741`), two deliberately broken
   production copies and one no-op copy; zero production repair alternatives. Test-source lineage has three
   states: four added boundary tests with the invalid empty adoption fixture, that fixture corrected, then the
   two N3 parity tests added. The N3 tests executed four system/trajectory combinations: promotion on `/3` and
   `/4`, and promotion→demotion→restoration on each; repeated promotion phases are not additional independent
   variants. Selection was fixed by N1/N2/N3/N7 and owner discriminators, not by winning outcomes. Data are fresh
   deterministic synthetic signed fixtures; no scientific dataset, training, held-out selection or reuse.
   The three mutation cases reuse the applicable boundary inputs intentionally. No delegates. Known prior
   lineage is the six-commit 7a build and the supplied cross-family review/probes; their earlier exploration is
   not reconstructed or added to this local count. Whole-project historical trial count is unknown; no claim
   of exhaustive search or independent empirical corroboration follows.

No product retention/projection change. The reviewer receives committed tests, the bundle, raw failure and
success logs, source bindings and this agent-authored report; no accepted owner or permanent memory is updated.
