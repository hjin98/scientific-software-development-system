(Saved by the coordinator from the building subagent's final message; content as reported.)

# PG12-Q step 2, slice 2a: build report (Claude-family D4 builder, governing SSDP 7.2.1)

Branch `claude/pg12q-build` is in my own clone at `/tmp/claude-1000/-home-samjin-agent-skills-scientific-software-development-system/b40e5782-cd76-4a02-a1d4-96922b498644/scratchpad/pg12q-s2a`. I confirmed it started at `370453e2` and added four commits:
- `58196b0c`: LIMITED strengthenings in the existing modules.
- `25e77e0d`: Q11 and Q15.
- `a90288b5`: Q12, plus two labelled finding cells.
- `7183008a`: test-side fix so `DifferingPin` failures report as failures.

Each commit is authored `hjin98 <86921078+hjin98@users.noreply.github.com>` with the Claude trailer. Each was bundled straight away to `/home/samjin/agent-skills/scientific-software-development-system/scratch-l9-2026-11-20/l9g-account/claude-pg12q-build.bundle` (range `594cb7db..claude/pg12q-build`, head `7183008a`, sha256 `25142e12…d8f0`; it verifies).

Boundaries kept:
- Nothing under `orchestrator/src/` changed: the src tree is `bff77a6a` at both ends.
- Slice 1's tests are untouched; the only lines deleted are six import lines that were widened.
- No commit to the main repository, no push, no network, no real ledger, no full suite. At most 3 jobs; load stayed below 2.2.
- Outside the clone I wrote only the bundle, the evidence directory, and throwaway copies under `$TMPDIR`.

## Findings (first)

**No SERIOUS CHALLENGE and no confirmed product defect.** No new test fails outside the labelled cells.

1. **O-Q09-STUCK: the carrier can end, but it can never integrate. This is a candidate defect, not a liveness dead end.**
   - Owners: integration design I1 ends; SD-244 (G2 revision 11 row 3, `engine.review_minimum_codes` → `Workflow.covers_outputs`); and the step-2 `REF_REVISION` check in `engine.Admission.validate`.
   - History: slice 1's history rebuilt exactly. Carrier X writes `pkg/a.py` in s1. An ordinary admitted change rescopes s1, and X is cleanly rebased. Afterwards: `missing (1,2,3)`, `due.unmet ('review','enactment')`, no end.
   - **R1:** re-proposal, re-equivalence and re-acceptance give `missing ()` and `due.unmet ('review',)`.
     - The fixed work set of X is `W = {(s1, bc30…)}`, X's original s1 revision. `_transformation_work`'s docstring says "A rebase X' judges X's content".
     - A PASS review citing exactly W, or W plus the item, is refused `REF_REVISION`.
     - Citing the current rebased frame's revisions (`cdea…`) is refused `REVIEW_BASIS_MINIMUM` (slice 1).
     - Integration is then refused `(OBLIGATION_PREDICATE_UNMET, STALE_RETAINED)`.
   - **R2:** the old basis alone gives `(REF_DUPLICATE, REF_REVISION)`.
   - **Ends exist:**
     - **R3:** a `NO_PASS` review on the renewed basis is admitted, and the item ends `"4 adverse review"`.
     - **R4:** an adverse prospective `ACCEPTANCE FAIL` of s1 in X's frame is admitted, and the item ends `"4 adverse prospective acceptance"`.
     - No ABANDON-type item end exists. `ABANDONED` occurs only in the Dispatcher journal.
   - **Conclusion:** no route integrates the carrier. The SD-244 minimum (which reads X's fixed W) and `REF_REVISION` (which refuses that revision in the rebased frame) cannot both be met by one PASS review. The only exit is an adverse human judgment of work the human might want to pass.
   - Not fixed. Probe: `pg12q-evidence/s2a/tools/probe_q09_stuck_routes.py`; log `pg12q-evidence/s2a/probes/probe_q09_stuck_routes.log` (two identical runs).
2. **F-Q12-2B12: the Account's literal value is wrong.**
   - Owner: the content owner, `ssds.content.manifest._manifest`, which is the table's own return clause.
   - Row 2b-12 expects the quarantined keys `{(extra,kind),(extra,scope)}`, on the premise that "a declaration holds only the fields written".
   - Observed: `{(extra,kind),(extra,role),(extra,scope),(extra,subject)}`. The parser always writes `role`, `subject` and `scope`.
   - The strengthening of `test_s3` was reverted. It is held as the `expectedFailure` cell `test_gate_lift_l9g_group7::Section18Findings::test_2b_12_quarantined_keys_are_the_fields_written`, and I confirmed it fails for exactly this reason.
3. **F-Q12-4A12: the Account's expectation is inconsistent for one case.**
   - Owner: the L9g.2Q detail owner for row 4a-12, with `structural.adoption_codes` to confirm.
   - Row 4a-12 says no blocked case may carry `SCHEMA_UNSUPPORTED`. In `superseded_by_another_absorb`, `absorb_a` passes and names the element, so the adoption is judged on it and meets the kind change (F16).
   - Observed: `REJECT`, reasons `("SCHEMA_UNSUPPORTED",)`, `absorb_b: ("REF_DELTA",)`, and its attestation `("REF_RECORD",)`.
   - The governed claim, `absorb_b` refused `REF_DELTA`, holds and is asserted.
   - The reason-set clause is held as `Section18Findings::test_4a_12_superseded_by_another_absorb_never_reaches_schema_unsupported` (`expectedFailure`).
4. **These two cells raise the repository's expected-failure count from 16 to 18.** The coordinator should account for this.
5. **Q15-48 observed reasons (the subtest is optional; the full set was not pinned).** The integrating request is `REJECT` with `(CONFORMANCE_FAILED, OBLIGATION_PREDICATE_UNMET, STRUCT_MODE_MIXED)`. Only `STRUCT_MODE_MIXED ∈ reasons` is asserted. The full set goes to the integration owner if it is ever required.
6. **Test-hygiene, not a product defect.** `test_phase_f_step9d_iii.AdmittedRuns.fail` (it records a FAIL assessment) shadows `TestCase.fail`. Any assertion failure in an `AdmittedRuns` subclass therefore surfaces as a TypeError. Owner: the Phase F 9d-iii fixture owner. My `DifferingPin` works around it locally (`7183008a`).
7. **Not executed:**
   - R8's shadow-boundary record, as in slice 1.
   - Q15-05, which is routed to Q13 A-2 and is outside this slice.

## What was built, per row

New code is in `orchestrator/tests/ssds/test_gate_lift_l9g_group7.py`, written as `::Class::method[subtest]` below. The module now has 34 tests, all OK except the 2 expected failures.

**Q11**
- `DifferingPin(AdmittedRuns, signed)::test_differing_pin_receipt_applicability` covers Q11-04/05/06:
  - `differed`: the reproduction is in `reproduced`, and `differed == [D]`;
  - `still_adverse`: `adverse == [failing]`;
  - `adjudication`: `[({"obligation": OBL}, "REVIEWER")]`.
- `DifferingPin::test_genuine_fix_control` is Q11-07.
- `DifferingPinScenario` (both methods, on `test_assessment.Runs`) is Q11-01's strengthening.
- Q11-08 is a RECEIPT and needs no code. Q11-09 is BLOCKED and stays as the Account says.

**Q15: LIMITED rows strengthened in place**

| Row | Test |
|---|---|
| Q15-02 | `test_phase_g_step6::TheModeObject::test_every_other_form_is_refused` |
| Q15-04 | `test_phase_g_step6::AtRead::test_an_open_mode_halts_and_a_closed_one_reads` |
| Q15-08 | `test_phase_g_7a_schema::ClosedObjects::test_identity_and_locator_bounds` |
| Q15-09 | `test_phase_g_7a_schema::ClosedObjects::test_nested_objects_are_closed` |
| Q15-10 | `test_phase_g_7a_schema::ClosedObjects::test_staged_unit_and_rollback_forms` |
| Q15-15 | `test_phase_g_step8b::Forms::test_each_mutation_is_refused` (16 exact messages plus `reason=[]`) |
| Q15-16 | `test_phase_g_step8b::Forms::test_the_old_external_target_is_gone` |
| Q15-17 | `test_phase_g_step8b::Forms::test_an_import_has_no_fields` |

**Q15: new tests**
- `Section15::test_cutover_source_mode_finding[prospective, prospective/integration_codes, conditions, matching_source]` covers Q15-43..48. It asserts the literal triple `("STRUCT_MODE_MIXED","s1","cutover source differs from the admitted mode")` together with `no_frame == "ill-formed"`. The control has findings `()` and `exists`.
- `Section15::test_external_acceptance_triple_is_closed[extra_member, missing_rev, rev_not_digest, closed, at_admission]` covers Q15-49..52. At Admission the result is `(False, ("SCHEMA_RECORD",))` and validity is unchanged.
- `Section15::test_neutral_auto_off_and_machinery_absorb_refused[policy_refuses_intake_table, dispatcher_absorb, machinery_actor_under_human_binding]` covers Q15-53..55, with `AUTH_ACTOR` on both machinery cases.
- `Section15::test_intake_execution_basis_halts_reading[classification, disposition, no_basis]` covers Q15-58..60.

**Q12: LIMITED rows strengthened in place**

| Row | Test |
|---|---|
| 2a-1 | `test_phase_g_step2a::Grammar::test_each_form` (`PATH_BYTES == 4096`) |
| 2a-4 | `test_phase_g_step2a::AtAdmission::test_an_accepted_path_is_not_a_schema_refusal` (`("REF_TARGET",)` for both kinds) |
| 2b-11 | `test_phase_g_step2b::DeltaKeying::test_an_unparsed_manifest_keys_its_deltas_without_an_absorption` (the keys equal Σ at position 0) |
| 2b-13c | `test_phase_g_step2b::ForeignChanges::test_an_admitted_entry_is_no_foreign_change` (`intake == []`) |
| 2c-7 | `test_phase_g_step2c::ADeltaAtAdmission::test_the_current_delta_is_admitted` (`(absorption, "D2")`) |
| 3-3 | `test_phase_g_step3::ContentClass::test_the_bound` (`BOUND == 64*1024`) |
| 4a-3 | `test_phase_g_step4::AtAdmission::test_paths_belong_to_quarantine_alone` (`SCHEMA_RECORD` for both ABSORB subtests and for the empty QUARANTINE) |
| 4b-10 | `test_phase_g_step4::AtAdmission::test_a_quarantine_names_paths_of_its_delta` (precondition `((), False)`) |

2b-12 is held as finding 2.

**Q12: new tests**
- `Section18` (signed, second human key):
  - `test_2a_widened_path_admitted` (2a-5);
  - `test_2c_classification_at_an_intake_object` (2c-4): the only new obligation is `INTAKE({"change":d}, {"step":"dispose"}, HUMAN)`, the investigator step goes OPEN → DISCHARGED, and valid/ok are unchanged;
  - `test_2c_execution_basis[disposition_at_admission, read_classification, read_disposition]` (2c-6);
  - `test_2c_delta_existence_through_admission` (2c-17): all eight targets pass as tabled, including `a5_unparsed`/`a6_after_unparsed`, so no conditional return was needed;
  - `test_4a_objections_at_admission` (4a-12): nine cases;
  - `test_4a_reassessing_absorb_admitted[scope_delta]` (4a-13): admitted, `stands_adverse` False, the key no longer quarantined;
  - `test_4b_quarantine_takes_ok_at_admission` (4b-12): the precondition holds; the result goes `((),True)` → `((q,),False)`.
- `Dispositions::test_section18_receipt_coverage[8 outcomes]` (4a-14): for every outcome the ids are unchanged, the step is DISCHARGED, and a later ABSORB is refused `REF_DELTA`; RECONCILE included.
- `Section18Derived`:
  - `test_2b_admitted_integration_is_no_foreign_change` (2b-5s);
  - `test_s24_an_integrations_uncovered_paths_are_not_intake[integration_adding_unowned_file, absorbed_same_content, fence_with_uncovered_path]` (2b-13a/b/d);
  - `test_4c_no_owner_kinds[UNCLASSIFIED, EVIDENCE_SPEC]` (4c-5).
- `Section18Boundary::test_f1_intake_kinds_on_every_route` (2c-12): 19 refused cases on 3 routes, each with literal reasons, 3 `boundary.jsonl` lines and the matching `request_id`; plus the `sd69_adoption` control.
- `Classifier::test_no_git_process_runs[in_memory, real_repository, spy_control]` (3-19): nothing recorded; the proposals are D3 and D4 with "exact rename from src/tool.py, owned by code"; the control sees exactly one `git` argv.
- 2b-13e stays owed at L10, as the Account says.

## Mutants

Run serially, each in its own `orchestrator/` copy inheriting `os.environ`, no-op first. Logs and summary are in `pg12q-evidence/s2a/mutants/` (`SUMMARY.tsv` plus a diff and a log per run).

| Mutant | Change | Result |
|---|---|---|
| M0 no-op | a comment | survives |
| MS | the `structural.py` source-mode finding mis-coded as `STRUCT_MEMBERSHIP` (still ill-formed) | **killed** by `Section15` (prospective and conditions). The old Q15-43 and Q15-44 receipts **survive** |
| MA | `Workflow._disagreement_obligations` no longer derives the obligation-keyed `ADJUDICATE_DISAGREEMENT` | **killed** by `DifferingPin` and `DifferingPinScenario` (the adjudication leg). The control, both existing `test_differing_pin_goes_to_owner` receipts and the Q11-08 Rerun receipt all **survive** |

A first run is kept at `mutants-run1-superseded/`. Its verdicts were identical; I reran only because MA surfaced through the `fail` shadowing (finding 6).

## Checks

- **Affected regression**: 23 modules, all OK, 3 jobs. That is every module I touched, `test_phase_g_step2a`–`2d`, `test_phase_f_step9d_iii`, `test_phase_f_step9c_ii_iv`, `test_phase_f_step9g_iii`, `test_phase_f_step10b`, `test_phase_f_step4c`, the fixture and receipt modules (`test_assessment`, `test_s3`, `test_phase_g_7a_frames`, `test_phase_g_7bi_conditions`, `test_phase_g_step8a`, `test_phase_g_step8c_ii`, `test_phase_g_step9`, `test_phase_g_step5`) and group 7. The only skip is the one `test_phase_f_step9g_iii` reports. Results are in `pg12q-evidence/s2a/regression/`.
- `git diff --check 594cb7db..HEAD` is clean.
- No file under `orchestrator/src/` changed.

## Evidence

Everything is under `/home/samjin/agent-skills/scientific-software-development-system/scratch-l9-2026-11-20/l9g-account/pg12q-evidence/s2a/`:
- `tools/`: the mutant runner, the regression script, the Q09 probe and the small probes;
- `mutants/`;
- `mutants-run1-superseded/`;
- `regression/`;
- `probes/`: the Q09 routes, Q15-48's codes and the check of the finding cells.

## Deviations

- Q11-07 is its own method, because each case needs a fresh `setUp`; the Account had it as a subtest.
- Fixtures that need fresh state per subtest, or that have their own tests (`AtAdmission`, `Contrary`, `External`, `LedgerFixture`), are used through an uncollected `holder()`. `Section18` extends a test-free `Section18Ledger`.
- 4a-12 `same_request_other_delta` uses the table's fallback, `[finding]`, because the fixture has no `(guide, scope)` delta. In `two_objections`, B's ARCHIVE is attested.
- In 2c-6, `read_disposition` uses the ABSORB-on-GHOST disposition; the QUARANTINE form is covered by Q15-59.
- The 2c-12 SD-69 control runs on the `admit` route only.
- The handoff's `test_phase_g_step9d_iii` does not exist, so I ran `test_phase_f_step9d_iii`.

## Not done

- Q13, Q14, Q16 and the RP replay.
- Q15-05 (routed to Q13 A-2).
- 2b-13e (owed at L10).
- Q11-09, Q15-38 and step 11 (blocked).
- The full suite.
- The shadow-boundary record.
- No change to the 2d test names or the stale 2a-4 comment; those belong to their owners.

## Required answers

1. **Material findings:**
   - O-Q09-STUCK, the candidate integration-unreachability defect (finding 1);
   - F-Q12-2B12 and F-Q12-4A12, the Account's expected values against observed owner behaviour (findings 2 and 3);
   - the expected-failure count moving to 18;
   - the `AdmittedRuns.fail` shadowing;
   - the old Q15-43/44 and Q11 receipts not discriminating MS or MA;
   - Q15-48's observed code set;
   - the shadow boundary not executed.

   I launched no agents. The tools were my own probes, the mutation runs and the regression runs.

2. **Realized results / gate evidence: yes.** I produced and ran engineering qualification tests and prepared PG12-Q step-2 evidence. None of it is a scientific result.
   - Examined: the rows listed above, at fixture level on signed scratch ledgers and Scenario chains, at their real owners; plus the O-Q09 routes.
   - Not examined:
     - Q13, Q14, Q16 and the RP / replay equality;
     - the full suite;
     - real ledgers and G2/G3/G4;
     - whether the REVIEWER adjudication is §6.7/§6.9's "owner";
     - the N8 disposition half;
     - the D1/D2 gate cells;
     - security and performance;
     - mutation coverage beyond three mutants;
     - the full integration refusal set for Q15-48.

3. **Variants: yes, test-construction, probe and mutant variants only (no analysis or model variants).** Counted without overlap:
   - **Changes made after seeing results: 5**, all on scratch fixtures, none touching held-out data. The selection criterion was to realize the Account's case at the real owner without changing any expected owner value.
     - the 2b-12 strengthening reverted and moved into a finding cell;
     - the 4a-12 reason-set clause narrowed to single-ABSORB cases, with a finding cell for the other;
     - the classifier evidence assertion corrected to a list membership check;
     - the change selection tightened (no fallback);
     - `DifferingPin`'s `fail` unshadowed after the first mutant run.
   - **Probes: 7 kinds** (schema messages, 8b messages, the 2b-11 key set, Q15-48, 4a-12, the finding-cell check, and the Q09 routes R0–R4, run twice).
   - **Mutants: 3** (M0, MS, MA), each run twice with identical verdicts.
   - **Lineage**: this single session, building on slice 1's branch and patterns. No delegated or resumed work beyond reading slice 1's report.
