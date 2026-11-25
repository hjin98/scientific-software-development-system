# Phase G part 7b-iii (version rollback): Claude-family D4 build record

(Saved by the coordinator from the building subagent's final message; the subagent's own Write was refused by the
harness. Content as reported.)

**Status.** All three slices built. Full SSDS suite on the final commit: **238/238 modules OK, 0 failed**. No new
SERIOUS CHALLENGE. The two gate-bound cells are **BLOCKING, not accepted**. Governing protocol SSDP 7.2.1. One
Claude-family author context, no subagents. Not the Codex cross-family review, integration, stakeholder acceptance or
G2/G3/G4.

**Final commit and bundle.** `cf56e0a68bd35f153706332ab3c8d7267f2c51ba` on `claude/7b-iii-build` (base `b2a48409`, plan
revision 212). Bundle `scratch-l9-2026-11-20/7b-iii-build/claude-7b-iii-build.bundle`, range `b2a48409..claude/7b-iii-build`,
verified. Clone `/tmp/claude-1000/-home-samjin-agent-skills-scientific-software-development-system/b40e5782-cd76-4a02-a1d4-96922b498644/scratchpad/7b-iii-build`.
Evidence `scratch-l9-2026-11-20/7b-iii-build/evidence/`.

## Serious Challenges, blockers and decision state

**Gate-bound cells: BLOCKING, not accepted** (they wait on 7b-0 slice 2 after Stage S batch 13; SC-GP-R1, C75/Q11,
C76/Q12 open; SD-257's route not extended):

| Cell | expectedFailure test | Ordinary companion |
|---|---|---|
| T9/T17/T18 D1 leg | `test_phase_g_7biii_unit.GateBound.test_t9_t17_t18_d1_exit_through_a_passing_gate_blocking` | `GateBound.test_gate_companion_pins_todays_refusal` (D1 subTest) |
| T9/T17/T18 D2 leg | `GateBound.test_t9_t17_t18_d2_exit_through_a_passing_gate_blocking` | same companion (D2 subTest) |

Each needs a D1/D2 native S exiting p into LEGACY T, then S's ordinary ACCEPT standing on its revision assessment, the
gate, and integration. The companion pins today: the GATE_DECISION producer refuses `SCHEMA_UNSUPPORTED`,
`integration_due` reports `gates` unmet, the integration is rejected and nothing moves. Both expected failures were run
once as ordinary tests and fail where intended (the gate record is not admitted). T22 needed no gate leg.

**PLAN stays refused, "decision pending"** (Q10, SC-7BI-S23-PLAN-WRITE-1): a native-genesis PLAN subject's rollback
refuses `ENACTMENT_ROLLBACK` (no enacted cutover), isolated with a designated plan-domain holder in
`test_phase_g_7biii_subject.Immediate.test_t5_target_protocol_source_token_and_native_genesis`. The PLAN unit-exit F2
analogue was **not constructed**.

**Still open:** SC-L9T1-1's G4 part; SC-G2; SC-7BI-S23-PLAN-WRITE-1; SD-111; revision-11 row 2(b); 7b-iv's composed
trajectory (rollback then re-cutover, fence/OVERTAKEN, SD-252 to SD-254); T15's composed closure is blocked on it.

## Commits

| Commit | Slice |
|---|---|
| `f413bb4b` | 1: closed grammar and immediate subject rollback |
| `671fa6d9` | 2: unit origin, window, approval and atomic exit |
| `cf56e0a6` | 3: prior-stage compatibility accounting |

21 files, +2506/-33; `git diff --check b2a48409..HEAD` clean. Manual, catalogue, register, workplans, models, PEM,
protocol source and `PROTOCOL-RELEASE-STATE.yaml` untouched. No real ledger, network or push.

**Merge note:** Codex's 7b-0 slice 1 also edits `admission/engine.py`. 7b-iii's edits there: the `admit_lifecycle`
MODE_TRANSITION branch, one block in `integration_codes`, the trial-suppression and wait lines in `validate`,
`unread_target`, and imports. `legality.py`, Support and Workflow untouched. A textual conflict near `validate`'s
trial-suppression lines is possible.

## What was built

**Slice 1.** `ledger/schema.py` (exported through `read.py`): `is_baseline` (the exact form
`{protocol, public_source: commit|"NONE", recovery: commit}`, 40/64-char lowercase hex, nothing coerced),
`is_subject_rollback`, `is_unit_rollback`; MODE_TRANSITION may carry `baseline`; a rollback form persists only as
NATIVE→LEGACY. `rollback_form_refusal`, R1's shared classifier in S-25/7a order: equal modes → SCHEMA_RECORD; an
UNCLASSIFIED side → REF_MODE; two NATIVE sides → SCHEMA_RECORD; from NATIVE an UNGOVERNED target or a missing baseline
→ ENACTMENT_ROLLBACK whatever else is present; then an extra member or malformed baseline → SCHEMA_RECORD; then a
protocol mismatch → ENACTMENT_ROLLBACK; a non-native pair carrying a baseline → SCHEMA_RECORD. New
`derivation/rollback.py`, the one owner shared by Admission and replay: `native_stay` (SD-250), `origin`, `coverage`,
`mixed_origin` (R4, SD-251), `subject_problems`, `transition_problems`, `citations`. `cutover.form_problems`: a NATIVE
source goes to the classifier (RN9 → ENACTMENT_ROLLBACK). Engine: on /4 the classifier runs before the schema mapping;
rollback forms go to the shared owner; the old `{subject, mode}` native-source spelling gets SCHEMA_RECORD on /4;
`unread_target` keeps rollback forms out of ordinary trials. History: the rollback validated on k-1 with the human
signature; `mode[s] = to` folded at k only; `_entry_system_problem` refuses the form on /1-/3; cache
`ssds-derivation/10`. `ENACTMENT_ROLLBACK` added to REASONS, outside the merit sets. Inspector `rollbacks` projection
(signed citation, signer, exact baseline, status "not resolved, fetched, checked out or verified, and no recovery is
demonstrated (G4)"), shown only when a rollback record exists. Unit rollback `SCHEMA_UNSUPPORTED` in this commit.

**Slice 2.** `mode_moves.py`: a native-exit geometry edge (/4, NATIVE source, existing LEGACY T held at its frame
mode); NATIVE→UNGOVERNED still has no legal root; L8k's `move_approval_code` and `_matching_approvals` exclude native
entries and exits and rollback records. `rollback.py` at record admission p_c (checked on p_c-1), in order: classifier;
a pending admitted carrier in its transformation frame; one approval per root per enactment; the pending window; a
legal exit; exact signed modes; the source-domain cutover holder (SD-231); R4's origin for every covered member. At
integration (`UnitApproval`, `approvals`, `integration_codes`): no record → `STRUCT_MODE_MIXED`; a record failing the
retained `_current_approval` controls → `ENACTMENT_MISSING`; identity drift → `REF_TARGET` (merit); a failed recheck →
`ENACTMENT_ROLLBACK`; `integration_effect` is the R8 fold validation. Engine wiring; on the one-request path an exit
with no held frame gives STRUCT_MODE_MIXED; a refused exit suppresses the trial; an exit wait skips the
post-integration discharge trial. Dispatcher: an exit's ENACTMENT_MISSING or ENACTMENT_ROLLBACK counts as unmet
`enactment` (non-merit); no predicate trial on a REF_TARGET or STRUCT_MODE_MIXED exit. History: any /4 ACCEPT moving a
retained unit out of NATIVE is checked on k-1 and the exact final Y before membership folds, else Undecidable; cache
`ssds-derivation/11`.

**Slice 3.** `test_phase_g_7biii_compatibility.py`; receipts replayed and produced as out-of-tree evidence; no
briefing/schedule/workflow reconciliation needed (routing reads `State.mode_spec`).

## D4 choices

1. One cohesive new owner (R8); the classifier in the ledger parser (R1's common parser).
2. Strict persistable forms; every refusal envelope stays schema-invalid; RN9's quiescence shape refused by the shared
   classifier.
3. The classifier reads only `fields`, runs before the schema mapping on /4, never on /1-/3.
4. Subject refusal order: classifier; schema; system; REF_TARGET (subject); ENACTMENT_FRAME; AUTH_ACTOR (domain cutover
   holder); REF_TARGET (full held source); FREEZE_SOURCE; stay; LEGACY source and exact target; SD-251 bar.
5. The freeze is in the shared validator, so replay checks it on k-1 (R3), reusing `status1` and `FROZEN` (PROVISIONAL
   frozen). Differs from F-GR29, which checks only in the writer for old /3 forms.
6. The stay query does not use `tenure(s)`: it walks the held sigma/mode tables backward; the break must be "effective
   and non-NATIVE", and the next position an integration whose enactment has exactly one admitted own cutover record;
   the stay starts at the integration position.
7. Origin follows retained unit identity: native origins are `GENESIS` and `CREATED`; an uncovered unit or a returning
   identity is undecidable and refuses. Reading for review and L10: bytes re-declared under a new identity inside
   NATIVE count as native-created; byte provenance not tracked.
8. The rollback record's basis is unconstrained (§19.6: no release needed when leaving NATIVE).
9. "No record" is emitted at integration by the rollback owner, not as a structural finding (frame inspectable before
   the record exists; no proof/record cycle, R5).
10. Approval identity: the exact move with members and modes, S's tenure, effect declarations and regions, S's stay
    start and every member's origin; the permission recheck runs after it.
11. The residual native S gets no prospective binding: a D3 residual S needs its own ordinary acceptance (T18); D1/D2
    also need the assessment-standing ACCEPT and the gate (blocked).
12. Two cache bumps, /10 then /11 (slice 1 is a real stage).
13. No staging for non-D1-D4 unit kinds, following 7b-ii; not tested.

## Tests by row

62 new test methods in 5 modules (2 expectedFailure). Fixtures `_rollback_fixture.py`, `_unit_rollback_fixture.py`:
real signed Admission, Git publisher and History; nothing seeded. Each docstring cites its owner.

| Row | Tested and expected |
|---|---|
| T1 | ClosedBaseline, AuthenticatedBaseline: valid 40/64/NONE/equal-identity forms accepted; 19 malformed baselines schema-invalid; a stored malformed baseline halts the reader at its position |
| T2 | classifier order and persistability; 13 envelopes on a real NATIVE subject, nothing appended |
| T3 | undesignated, acceptor-only, legacy-owner-only humans and a domain with no holders → AUTH_ACTOR; outer auth unchanged; the approval survives a later holder-only policy change (recorded-policy suffix diagnostic) |
| T4 | k changes only mode and tenure; a byte edit keeps the stay; ENACTMENT_FRAME; FREEZE_SOURCE for BLOCKED, overridden and REVOKED; withdrawn or dismissed admitted |
| T5 | wrong p, wrong token, genesis, promotion-only, identity-broken and renewal refuse; scope changes inside the stay admitted (the changed expected value), incoming-only and incoming plus outgoing |
| T6 | UNGOVERNED-cutover subject refused; nested-subject positive; demotion barred in isolation with the stay query passing; UNGOVERNED unit import barred then released by a move-out; legacy-origin import from another protocol returns with the subject (RQ-2) |
| T7 | old import and native witness leave ACC; historical bind unchanged; identical resubmission REF_DUPLICATE; wrong revision refused; a fresh record citing the same evidence counts |
| T8 | no global halt; plan.work obligations unchanged; pending native work rederived under LEGACY, integrates with no re-cutover, its native acceptance counts for nothing |
| T9-T11 | native-genesis exit integrates; prior unit-cutover history exits into LEGACY(other); ex-UNGOVERNED origin persists through a native move; containing-subject origin inherited; a returning identity undecidable; the later entry decides in a multi-stay history |
| T12 | bad frames, signer, modes, UNGOVERNED target, duplicate and late record refuse; no effect at p_c |
| T13 | changed destination mode → REF_TARGET (merit); a real clean rebase reuses the approval |
| T14 | no record → STRUCT_MODE_MIXED only; nothing moves |
| T15 | a compromised signer → ENACTMENT_MISSING (non-merit), the Dispatcher waits, X pending; S rolling back while X pending → REF_TARGET |
| T16 | trial suppressed; effect-dependent T import refused; independent note admitted; no leak |
| T17 | demoted subject root; two roots all-or-none |
| T18 | old T and old S acceptances excluded; unrelated acceptance kept; a fresh import and S's own new acceptance count |
| T19-T21 | cold/warm parity at every boundary; /9 and /10 keys refused; re-evaluation after append; manufactured histories Undecidable at the offending position; /1-/3 refuse SCHEMA_UNSUPPORTED (the missing-baseline envelope stays SCHEMA_RECORD there); default, guarded, observe-only and smuggling paths append nothing |
| T22/T23 | journals inert; held-mode routing; inspector citation; no release-state file or commit resolution |
| T24 | compatibility test and the receipt evidence |
| T25 | retained cutover, loss, rollback: a labelled synthetic continuity diagnostic cannot revive the old-tenure import; a cutover lost inside the abandoned interval leaves LEGACY with the import withheld (base F), rollback → REF_TARGET |

## Changed existing expected values

| Test | Change | Owner |
|---|---|---|
| `test_phase_g_7a_schema.ClosedObjects.test_staged_unit_and_rollback_forms` | baseline rollback forms schema-invalid → valid; missing-baseline forms stay invalid | SD-228, register row 1, R1 |
| `test_phase_g_7a_admission.Window.test_source_target_and_form_refusals` | `{from NATIVE, to LEGACY, quiescence}` SCHEMA_RECORD → ENACTMENT_ROLLBACK | 7a RN9, R1/R7 |
| `test_gate_lift_l7b ... test_the_checkpoint_resume` | cache literal `/9` → `/11` | R8 |

## Mutants

33 mutants and 2 no-ops (passed), each in its own copy of `orchestrator/` inheriting `os.environ`, never beside the
full suite. **31 killed, 2 survived** (the report's tally first said "30 killed, 3 survived", counting a no-op twice).
Every kill showing as an error was checked to be a semantic refusal, an Undecidable from the second guard, or a
history that should have stopped and did not.
- Killed: stay query (tenure-finder; any tenure break counted; genesis allowed; target unchecked; UNGOVERNED-source
  guard removed, caught by reason text only, so that guard is redundant on reachable histories); mixed-origin bar
  (removed; own-origin only; ever-covered); freeze (removed; override counted as resolved); subject path (signer
  unchecked; fold removed; replay validation removed; old-system guard removed; classifier on old systems); classifier
  codes (missing baseline as SCHEMA_RECORD; UNGOVERNED target as SCHEMA_RECORD; malformed baseline before UNGOVERNED);
  unit path (origin unchecked at p_c; no record as ENACTMENT_MISSING; eligibility removed; identity check removed;
  duplicate allowed; fold validation removed; trial unsuppressed; integration codes unwired; Dispatcher wait removed,
  caught by History's second guard; L8k counting exits; exit geometry removed; unit signer unchecked).
- Survived: the stay query's "no enacted own cutover" branch (defensive; the identity-gain guard refuses first); the
  integration-time permission recheck (no natural isolated ENACTMENT_ROLLBACK at integration exists, as R7 anticipates).
- Not run: a permanent "ever-ungoverned" unit flag (no reachable history); a destination-domain signer (moot under
  SD-111). Specs, driver and logs in `evidence/mutants/`.

## Evidence (under `evidence/`)

| Check | Result | Path |
|---|---|---|
| Full SSDS suite on `cf56e0a6`, `SSDS_JOBS=3` | 238/238 OK, 0 failed; max 1-min load 5.64 | `full-suite-cf56e0a6.txt`, `full-suite-load-samples.txt` |
| Slice-1 affected regression | 39 modules OK, 519 tests | `slice1-affected/` |
| Slice-2 affected regression | 48 modules OK, 707 tests | `slice2-affected/` |
| Protocol suite | 435 OK, 3 skips (remote-bootstrap predicates, not enabled, not passed) | `protocol-cf56e0a6.log` |
| Models `run_models.py --seeds` | OK | `models-cf56e0a6.log` |
| 18 retained upstream receipts replayed (baseline and 7b-iii code) | identical observations at every prefix; old checkpoints refused, rebuilt, warm = cold | `replay_retained.py`, `retained-*.json` |
| 2 fresh 7b-iii-stage signed fixtures | cold and warm agree | `fixtures-7biii/`, `new-stage-replay-cf56e0a6.json` |

## Deviations

- T5's unintegrated cutover record: the draft expects ENACTMENT_ROLLBACK, but R2's full-held-source check refuses
  REF_TARGET first (an unintegrated record never makes s NATIVE); both observed values pinned.
- T10's own-subject cutover then demotion: qualified through the derived origin on the real T6 history.
- Narrower than the draft: T12 (journal-only and duplicate-across-rebase windows not exercised); T13 (extent,
  replacement and domain-change cases covered by existing structural regression only); T15 (approval loss not
  exercised; compromise is); T17 ("one bad approval" realised as a missing approval); T22 (no `issue`/`brief_for` run
  for the rolled-back scope).
- Not constructed: the PLAN unit F2 analogue. Not changed: the brief text for a signed baseline.
- Process: one background mutant batch died with its parent shell (13 rerun); full-suite attempt 1 stopped after a
  misread `ps`; attempt 2 may briefly have overlapped attempt 3 (possibly above 3 test jobs for a few minutes; sampled
  load 3.6-6.3); attempt 3 is the qualifying run.

## Not done

7b-iv; any gate producer; Manual, register, L9g and L10 edits; real ledgers, G4, recovery demonstration; package or
Core snapshot checks (no protocol-source or Core change).

## The three required answers

1. **Material findings:** no scientific findings and no new SERIOUS CHALLENGE. Engineering findings for the reviewer
   and L10: T5's unintegrated-record cell cannot be isolated at the real owner; origin follows unit identity, so
   re-declaration under a new identity counts as native-created; two defensive guards cannot be isolated on reachable
   histories (the survivors); a fresh LEGACY_ACCEPTANCE identical to the old record is REF_DUPLICATE, so a fresh import
   needs a distinct record even when citing the same evidence; after a unit exit a D3 residual native S has an
   acceptance gap until its own ordinary acceptance, and D1/D2 also need the gate (blocked).
2. **Realized results or gate evidence:** synthetic engineering build results only; no gate evidence (gate cells
   blocking). Examined: the 21-file delta and its owners, T1-T25 as mapped, the 18 retained and 2 new histories, the
   mutants, the full, protocol and model suites. Not examined: real ledgers and production activation; 7b-iv
   composition; the PLAN unit exit; the T12/T13/T15 sub-cells above; the D1/D2 gate-bound positives. Materiality:
   whether a missing check could change rollback permission, membership, mode, tenure, ACC, evidence currency or F1.
3. **Variants:** no analysis, model or parameter variants, no data or held-out sets. One implementation lineage in 3
   commits with uncommitted iterations driven by fixture and test failures; one test expectation changed after seeing
   results (T18: the residual S's prospective acceptance was expected to bind; changed to the observed ordinary gap,
   following §19.4 and 7b-ii's precedent); 33 mutants and 2 no-ops; selection by conformity to the cited owners;
   upstream history bound only through the retained receipts.
