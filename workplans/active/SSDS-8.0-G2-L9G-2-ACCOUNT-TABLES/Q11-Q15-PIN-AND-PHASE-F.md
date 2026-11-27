<!-- Supporting table of workplans/active/SSDS-8.0-G2-L9G-2-ACCOUNT-DRAFT.md (repair of the cross-family check of dfbe28a9, B1). Governing SSDP 7.2.1. Proposed detail; nothing built or executed. Drafted by a delegated read-only Claude-family analysis at tree b1c522a5, then normalized and spot-checked by the author; its locators were checked mechanically against the loaded test ids. A locator in module test_gate_lift_l9g_group7 is proposed; `…[k]` means the proposed method named earlier in the same block, subtest k. -->

# Q15 (Phase-F carries) and Q11 (S5 §6 differing_pin_goes_to_owner): per-case expansion

Governing owner rows. Q15: PG §4 final paragraph (the carried list), §6 (fail-closed: "`intake.neutral_auto` stays
off and unbuilt through G2 (SD-106); a machinery `ABSORB` is refused"), §10 (D-C7-OBJECTS); catalogue §7.4 (cutover
source mode); Manual §19.1, §20.1-§20.2. Q11: `qualification/ssds80/models/cases_s5_6.py` case
`differing_pin_goes_to_owner` (expected `False`), Manual §6.3-§6.9 (§6.7 disposition owner, §6.9 RERUN).

Boundary key: **SIGNED** (real `Admission.admit` / `admit_lifecycle` with a key binding); **DERIV** (`derive` /
`Workflow` / `Frame.structural` on an admitted or Scenario ledger); **HELPER** (a production function called
directly: `record_violations`, `parse_scope_term`, `verify_chain`, `Policy.parse`, `environment_attributes`);
**PRED** (a predicate object). Every existing locator below was grepped verbatim in `loader-ids-a0788afb.txt`.
Proposed locators are in `test_gate_lift_l9g_group7` (does not exist). Messages quoted are the exact strings in
`orchestrator/src/ssds/ledger/schema.py::record_violations` / `_mode_transition_form_problems` /
`_consultation_problems` unless another file is cited.

## A. Q15: one row per method of each wildcard class

### A1. D-C7-OBJECTS step 6: `test_phase_g_step6::TheModeObject` (fixture: module-level `transition(mode)` = `with_id(record("MODE_TRANSITION", target=None, fields={"subject": "doc", "mode": mode}))`)

| ID | Case / subcase | Locator | Fixture and material parameters | Expected value (what the test asserts) | Expected-value owner | Real owner / boundary | Status |
|---|---|---|---|---|---|---|---|
| Q15-01 | 6a: four closed modes accepted | `test_phase_g_step6::TheModeObject::test_the_four_modes_in_their_forms` | `ACCEPTED`: `{"mode":"NATIVE","ruleset":"ssds-rules/1"}`, `{"mode":"LEGACY","protocol":"7.2.1"}`, `{"mode":"UNGOVERNED"}`, `{"mode":"UNCLASSIFIED"}` (4 subtests) | `record_violations(...) == []` each | Manual §19.1; PG §3.6 6a, GR28 | `ssds.ledger.schema.record_violations` (`is_mode`); HELPER | RECEIPT |
| Q15-02 | 6a: every other form refused (9 subtests: extra member `{"mode":"UNGOVERNED","protocol":"7.2.1"}`; LEGACY without protocol; NATIVE without ruleset; LEGACY with ruleset; `OPAQUE`; `{}`; `"LEGACY"` not an object; protocol `"7.2.1\n"`; ruleset `"x\n"`) | `test_phase_g_step6::TheModeObject::test_every_other_form_is_refused` | `REFUSED` dict | `any("mode" in p for p in violations)` only | Manual §19.1; GR28; PG §10 D1 | `record_violations`; HELPER | LIMITED. Strengthen: per subtest `assertIn("kind field mode outside its grammar", record_violations(transition(mode)))` (all 9 reach `is_mode` false; `{subject, mode}` is a closed form, so no form message is added). Real-owner refusal: row Q13:test_an_open_mode_is_refused_at_admit_lifecycle (below) |
| Q15-03 | 6a: a `RECONSTRUCTION_PROPOSAL` carries no execution basis; plain proposal control | `test_phase_g_step6::TheModeObject::test_a_reconstruction_proposal_carries_no_execution_basis` | `RECONSTRUCTION_PROPOSAL`, target `{"units":["doc"]}`, outcome `PROPOSED`, basis `[{"mode":"execution","target":{},"class":"CONSUMER:REALIZATION"}]` vs none | `assertIn("a reconstruction proposal carries no execution basis", ...)`; control `assertNotIn` | catalogue §4.1; GR15 closure; PG §3.6 6a | `record_violations`; HELPER | RECEIPT |
| Q15-04 | 6a read halt | `test_phase_g_step6::AtRead::test_an_open_mode_halts_and_a_closed_one_reads` | `test_ledger.LedgerFixture`; lifecycle entry at position 1 with mode `{"mode":"LEGACY","protocol":"7.2.1","note":"x"}` vs closed | `(chain.halt, chain.readable_through) == (1, 0)` / `(None, 1)` | PG §10 D1 (2); F125 rule | `ssds.ledger.read.verify_chain`; HELPER | LIMITED. Strengthen: `assertIn("record: kind field mode outside its grammar", chain.halt_reasons)` on the open subtest |
| Q15-05 | 6a signed lifecycle refusal | row Q13:test_an_open_mode_is_refused_at_admit_lifecycle (proposed `test_gate_lift_l9g_group7::Section19::test_an_open_mode_is_refused_at_admit_lifecycle`) | `test_phase_g_step6::ModeTransition` fixture (`Guard` + `RequestFixture`), `admission = self.opted()`, `self.transition(admission, "code", {"mode":"LEGACY","protocol":"7.2.1","note":"x"})`; control `LEGACY` closed | `assertRaisesRegex(EntryInvalid, r"SCHEMA_RECORD: kind field mode outside its grammar")`; `len(self.entries())` unchanged; control admitted (as `test_phase_g_step6::ModeTransition::test_it_acts_at_its_admission_and_ends_the_tenure`) | Manual §19.1; PG §3.6 6a | `Admission.admit_lifecycle` (`engine.py` MODE_TRANSITION branch: `[f"SCHEMA_RECORD: {p}" for p in record_violations(record)]`, raised `"the lifecycle record cannot be admitted: {problems}"`); SIGNED | OWED (cross-reference to Q13) |

### A2. D-C7-OBJECTS step 7a: `test_phase_g_7a_schema::ClosedObjects` (fixture: `fields(**delta)` = `{"subject":"doc","from":LEGACY,"to":NATIVE,"quiescence":[]}`; `transition(value)` = `record("MODE_TRANSITION", target=None, fields=value)`; `NATIVE` ruleset `CUTOVER_RULESET`)

| ID | Case / subcase | Locator | Fixture and material parameters | Expected value (what the test asserts) | Expected-value owner | Real owner / boundary | Status |
|---|---|---|---|---|---|---|---|
| Q15-06 | T1: every closed side pair is a shape, not a permission | `test_phase_g_7a_schema::ClosedObjects::test_modes_are_shapes_not_transition_permissions` | 4x4 `product(MODES, repeat=2)` (16 subtests) | `is_mode(source)` True; `record_violations(...) == []` | GR28; 7a-R2 | `record_violations`, `is_mode`; HELPER | RECEIPT |
| Q15-07 | T1: 3x3 run kinds x dispositions and empty quiescence | `test_phase_g_7a_schema::ClosedObjects::test_all_run_kinds_and_dispositions_and_empty_list` | kinds `WORKPLAN BRANCH TASK` x `DRAINED PINNED MIGRATED`, locator `"literal path with spaces/../$(inert)"`; and `[]` | `== []` (10 checks) | SD-228 | `record_violations` (`is_quiescence`); HELPER | RECEIPT |
| Q15-08 | T1: locator bounds 0/1/4096/4097; duplicate identity; kind-distinct; unnormalized `./a` | `test_phase_g_7a_schema::ClosedObjects::test_identity_and_locator_bounds` | `run("TASK", "x"*n)`; `[TASK a PINNED, TASK a DRAINED]`; `[TASK a, BRANCH a]`; `[TASK a, TASK ./a]` | `not violations == valid` (1, 4096 valid; 0, 4097 invalid); duplicate `assertTrue(violations)`; the two distinct pairs `== []` | SD-228; 7a-R2 | `record_violations`; HELPER | LIMITED. Strengthen: for 0, 4097 and the duplicate, `assertEqual(record_violations(...), ["kind field quiescence outside its grammar"])` (the cutover form check returns `[]` for `{subject, from, to, quiescence}`, `with_id` makes the id match) |
| Q15-09 | T1: nested objects closed (10 quiescence values; each of 4 keys missing; 4 malformed sides x 2; extra `unit`) | `test_phase_g_7a_schema::ClosedObjects::test_nested_objects_are_closed` | quiescence `None, {}, [None], ["x"]`, extra `note`, missing `disposition`, `UNKNOWN`, `kind "task"`, locator `3`, extra `path`; delete `subject`/`from`/`to`/`quiescence`; sides `{"mode":"LEGACY"}`, `{**LEGACY,"note":"x"}`, `"LEGACY"`, `None`; `fields(unit="doc")` | `assertTrue(record_violations(...))` only | D-C7-OBJECTS; SD-228 | `record_violations`; HELPER | LIMITED. Strengthen: quiescence subtests `assertIn("kind field quiescence outside its grammar", v)`; each deleted key and `unit="doc"` `assertIn("a MODE_TRANSITION is {subject, mode}, {unit, from, to}, {subject\|unit, from, to, quiescence} or {subject\|unit, from, to, baseline}, exactly one form", v)`; each malformed side `assertIn(f"kind field {side} outside its grammar", v)` |
| Q15-10 | T2: staged unit form and closed baseline rollback forms; RN9 missing-baseline envelopes unpersistable | `test_phase_g_7a_schema::ClosedObjects::test_staged_unit_and_rollback_forms` | `{"unit":"doc","from":LEGACY,"to":NATIVE,"quiescence":[]}`; subject/unit NATIVE->LEGACY with baseline `{"protocol":"7.2.1","public_source":"NONE","recovery":"a"*40}`; `{"unit","from":LEGACY,"to":NATIVE}`; `{"subject","from":NATIVE,"to":LEGACY}` | three `== []`; two `assertTrue(violations)` | 7b-ii-R2; 7b-iii-R1; SD-228 | `record_violations`; HELPER | LIMITED. Strengthen: `{"unit","from":LEGACY,"to":NATIVE}` -> `assertIn("a unit MODE_TRANSITION to or from NATIVE waits for the cutover (L9)", v)`; `{"subject","from":NATIVE,"to":LEGACY}` -> `assertIn("a MODE_TRANSITION is {subject, mode}, … exactly one form", v)` (full string as Q15-09) |

### A3. D-C7-OBJECTS step 8: `test_phase_g_step8a::Grammar` (HELPER `ssds.content.parse_scope_term`; `GIT = {"git":"https://example.org/lab/model.git","commit":"a"*40,"path":"src/model.py"}`)

| ID | Case / subcase | Locator | Fixture and material parameters | Expected value | Expected-value owner | Real owner / boundary | Status |
|---|---|---|---|---|---|---|---|
| Q15-11 | four pin forms parse, round-trip, order-free; SHA-256 commit | `test_phase_g_step8a::Grammar::test_each_form_parses_and_round_trips` | `FORMS`: GIT; `{"package":"pypi:numpy","version":"1.26.4","digest":"sha256:"+"b"*64}`; `{"dataset":DIGEST,"locator":"https://doi.org/10.5281/zenodo.1"}`; `{"doi":"10.1000/xyz123","variant":"2nd edition","locator":"table 3"}`; commit `"c"*64` | `term.is_pin` True; `to_json() == pin`; re-parse equal; reversed order equal | Manual §20.1; PG §3.7 8a | `parse_scope_term`; HELPER | RECEIPT |
| Q15-12 | 39 refused forms (extra member; missing path; commit 39/41/63/65, upper, non-hex; absolute/parent/empty path; userinfo/token/empty/513-char/newline git; unprefixed package; 8 range versions; md5 digest; unprefixed dataset; empty locator; bad DOI x2; empty/int variant; C0/C1 control chars; 4,098-byte path x2) | `test_phase_g_step8a::Grammar::test_refused_forms` | `bad` list (39 subtests) | `assertRaises(_Grammar)` each | Manual §20.1; 2a paths grammar; check of 8a B2 | `parse_scope_term`; HELPER | RECEIPT (exception class is the discriminating oracle) |
| Q15-13 | execution bases keep the tree grammar (a pin is not an execution term) | `test_phase_g_step8a::Grammar::test_execution_bases_keep_the_tree_grammar` | `parse_term(GIT)`; `recorded_identity(tree(FILES, MANIFEST), GIT, ())` | `assertRaises(_Grammar)` both | PG §3.7 8a B3 | `ssds.content.parse_term`, `recorded_identity`; HELPER | RECEIPT |

### A4. D-C7-OBJECTS step 8: `test_phase_g_step8b::Forms` (HELPER `record_violations`; `consultation(outcome, fields)` machinery-dispatcher `EXTERNAL_CONSULTATION` on `TRIPLE`, reason `["COMMIT_NOT_HELD"]` only on NOT_ACCEPTED without `of`; `imported(basis)` = `EXTERNAL_ACCEPTANCE` on `TRIPLE`, `IMPORTED`)

| ID | Case / subcase | Locator | Fixture and material parameters | Expected value | Expected-value owner | Real owner / boundary | Status |
|---|---|---|---|---|---|---|---|
| Q15-14 | each outcome's form; NOT_ACCEPTED naming `of`; an import with a `record` basis | `test_phase_g_step8b::Forms::test_each_outcomes_form` | `FORMS` 6 outcomes; `{**READ,"of":OF}`; `imported([{"mode":"record","target":{"record":D},"class":"EXACT"}])` | `== []` (8 checks) | PG §3.7 8b; R159/R170 | `record_violations`; HELPER | RECEIPT |
| Q15-15 | 16 named mutations refused + NOT_ACCEPTED reason `[]` + basis on a consultation | `test_phase_g_step8b::Forms::test_each_mutation_is_refused` | `bad` dict; `reason=[]`; validity basis | `assertTrue(violations)` (17); `assertIn("a consultation carries no basis", ...)` | PG §3.7 8b; R170 | `record_violations` (`_consultation_problems`); HELPER | LIMITED. Strengthen per subtest `assertIn(msg, v)`: ACCEPTED without of / ACCEPTED without head / NOT_ACCEPTED without head -> `"a consultation of a qualified head names it, and an ACCEPTED one the triple read"`; the 3 without-repository cases -> `"a consultation of a qualified head names the repository it read (L8g)"`; FORK with a head / RETIRED with of / UNQUALIFIED with a head -> `"only a consultation of a qualified head names a head or a triple read"`; without ledger -> `"missing kind fields ['ledger']"`; without checkpoints -> `"missing kind fields ['checkpoints']"`; extra member -> `"unknown kind fields ['state']"`; ledger id -> `"kind field ledger outside its grammar"`; open of -> `"kind field of outside its grammar"`; checkpoint -> `"kind field checkpoints outside its grammar"`; head not a digest -> `"kind field head outside its grammar"`; `reason=[]` -> `"a NOT_ACCEPTED naming no triple carries its one reason (L8g)"` |
| Q15-16 | the old `{external}` target is gone (both kinds) | `test_phase_g_step8b::Forms::test_the_old_external_target_is_gone` | target `{"external":"some-body"}` | `assertTrue(violations)` | PG §3.7 8b | `record_violations`; HELPER | LIMITED. Strengthen: `assertIn("target outside the EXTERNAL_ACCEPTANCE target types ['triple']", v)` / `"…EXTERNAL_CONSULTATION target types ['triple']"` |
| Q15-17 | an import has no fields | `test_phase_g_step8b::Forms::test_an_import_has_no_fields` | `fields={"legacy":["x"]}` | `assertTrue(violations)` | PG 8b row "no fields" | `record_violations`; HELPER | LIMITED. Strengthen: `assertIn("unknown kind fields ['legacy']", v)` |
| Q15-18 | an import carries no execution basis | `test_phase_g_step8b::Forms::test_an_import_carries_no_execution_basis` | execution basis entry `CONSUMER:REALIZATION` | `assertIn("an import carries no execution basis", ...)` | PG §3.7 8b; GR15 closure | `record_violations`; HELPER | RECEIPT |
| Q15-19 | `EXTERNAL_ACCEPTANCE` triple extra-member negative | OWED: see C1 | | | | | OWED |

### A5. INTAKE keyed by intake object: `test_phase_g_step2b::DeltaKeying` (DERIV: `_scenario.Scenario(DOC, FILES)`, `test_s3.view`)

| ID | Case / subcase | Locator | Fixture and material parameters | Expected value | Expected-value owner | Real owner / boundary | Status |
|---|---|---|---|---|---|---|---|
| Q15-20 | F21: a delta keyed by the absorption that began its run; an unchanged-value absorption does not re-key; a new value starts a new run | `test_phase_g_step2b::DeltaKeying::test_a_delta_is_keyed_by_the_absorption_that_began_its_run` | manifest `doc.a` scope `[A]`->`[A, C]`, `absorb({})`, `absorb({"impl.md":"i2\n"})`; then scope `[B]`, `absorb({})` | INTAKE delta keys `== {digest(sc, 1)}`, then `== {digest(sc, 3)}` | F21; Manual §18.2 | `derive` -> S3 view obligations (`INTAKE`, `about[0]=="delta"`); DERIV | RECEIPT |
| Q15-21 | F21: an unparsed manifest keys its deltas with an empty absorption | `test_phase_g_step2b::DeltaKeying::test_an_unparsed_manifest_keys_its_deltas_without_an_absorption` | manifest text `"schema = [\n"`, `absorb({})` | deltas non-empty; `{d[1]} == {""}` | F21 | DERIV | RECEIPT |

### A6. `STRUCT_MODE_MIXED` for a cutover: `test_phase_g_7bii_geometry::Geometry` (`_unit_cutover_fixture.NativeUnit`, ruleset `/4` `CUTOVER_RULESET`, `s1` LEGACY, `s2` NATIVE)

| ID | Case / subcase | Locator | Fixture and material parameters | Expected value | Expected-value owner | Real owner / boundary | Status |
|---|---|---|---|---|---|---|---|
| Q15-22 | T5 positive control: leaf demotion (root `p`) and subject demotion (root `s1`) move as one native unit | `test_phase_g_7bii_geometry::Geometry::test_t5_leaf_and_subject_demotion` | `leaf_initial/leaf_moved`; `demoted` manifests (2 subtests) | `frame.structural.mode_moves[0] == (root,)`; `frame.exists`; after `f.cutover(f.cutover_record(unit=root))`, `structure.subj(root) == "s1"` | 7b-ii-R2; catalogue §19.5 | `Frame.structural` (DERIV) + `Admission.admit_lifecycle` (SIGNED) | RECEIPT (positive control, not a `STRUCT_MODE_MIXED` negative) |
| Q15-23 | T5: a replacement ID, a narrowed extent, a kind change, a missing parent cannot impersonate the root | `test_phase_g_7bii_geometry::Geometry::test_t5_replacements_extent_and_domain_cannot_impersonate_root` | 4 `MOVED` variants | `prepare()` raises AssertionError matching code; `frame.no_frame == "ill-formed"`; code in `{f.code for f in frame.structural.findings}`; `'p' not in mode_moves[0]`; codes in order `STRUCT_MODE_MIXED`, `STRUCT_MODE_MIXED`, `SCHEMA_UNSUPPORTED`, `STRUCT_MEMBERSHIP` | 7b-ii-R2; F16 | `StructuralCheck.findings` via `Frame.structural` (DERIV); candidate admission (SIGNED) | RECEIPT |
| Q15-24 | T28: only an existing native destination; a non-native destination refused; a destination introduced with the import is mixed | `test_phase_g_7bii_geometry::Geometry::test_t28_existing_native_destination_only` | `NonNative` (`s2` = `s1`'s LEGACY); `NewDestination` (no `s2` row) | `mode_moves[0]` empty and `assert_refused("REF_TARGET", cutover_record())`; `prepare()` raises matching `STRUCT_MODE_MIXED`, `no_frame == "ill-formed"`, `STRUCT_MODE_MIXED` in finding codes | 7b-ii-R2 | `admit_lifecycle` (SIGNED); `Frame.structural` (DERIV) | RECEIPT |

### A7. SD-82 binding health, built parts: `test_phase_g_step9::CompromisedRestorer` (SIGNED: `test_phase_f_step9d_iii.AdmittedRuns` + realization `self.real` on `T0` with RUNNER ref `LOG`; `report()` = machinery `AVAILABILITY` signed by `custodian` by default; `standing()` = `derive().a.standing(real)`)

| ID | Case / subcase | Locator | Fixture and material parameters | Expected value | Expected-value owner | Real owner / boundary | Status |
|---|---|---|---|---|---|---|---|
| Q15-25 | SD-129 (i): a compromised key's `AVAILABLE` does not restore | `test_phase_g_step9::CompromisedRestorer::test_a_compromised_keys_available_does_not_restore` | `UNAVAILABLE` then `AVAILABLE` by custodian; `KEY_LIFECYCLE COMPROMISED` from the AVAILABLE's position | codes `()` twice; standing False -> True -> False; `a.unavailable_needed(real)` True | SD-129 (i); F89 (e); §17.4 | `Admission.admit` (SIGNED) + `Assessments.standing` (DERIV) | RECEIPT |
| Q15-26 | compromise from after the AVAILABLE leaves it read | `test_phase_g_step9::CompromisedRestorer::test_a_compromise_after_it_leaves_it_read` | compromise `position_of(AVAILABLE) + 1` | standing True | SD-129 (i) | SIGNED + DERIV | RECEIPT |
| Q15-27 | an adverse `UNAVAILABLE` is read whoever signed it; a human's later AVAILABLE restores | `test_phase_g_step9::CompromisedRestorer::test_a_compromised_keys_unavailable_is_still_read` | compromise at the UNAVAILABLE's position; `human_report("AVAILABLE")` | standing False, then True | SD-129 (i); F92 | SIGNED + DERIV | RECEIPT |
| Q15-28 | only the compromised key's record drops: another key's AVAILABLE restores | `test_phase_g_step9::CompromisedRestorer::test_another_keys_available_still_restores` | `report("AVAILABLE", key=self.runner)` | standing False; codes `()`; standing True | SD-129 (i) | SIGNED + DERIV | RECEIPT |

### A8. SD-82 binding health, built parts: `test_phase_g_step9::LedgerStored` (same fixture)

| ID | Case / subcase | Locator | Fixture and material parameters | Expected value | Expected-value owner | Real owner / boundary | Status |
|---|---|---|---|---|---|---|---|
| Q15-29 | SD-129 (ii): a runner's report on the ledger-stored evaluated outcome refused | `test_phase_g_step9::LedgerStored::test_a_runners_report_on_the_evaluated_outcome_is_refused` | digest `real["fields"]["evaluated"]`; `UNAVAILABLE`/`AVAILABLE` x runner/custodian (4) | `("AUTH_ACTOR",)` each; standing True | SD-129 (ii); Manual §21.4 | `Admission.admit` (`authorize.py`); SIGNED | RECEIPT |
| Q15-30 | a runner's report on a RUNNER-store artifact admitted; on an unnamed digest admitted | `test_phase_g_step9::LedgerStored::test_a_runners_report_on_a_runner_artifact_is_admitted` | `LOG`; `"sha256:"+"8"*64`, `n=1` | `()` both | SD-129 (ii) | SIGNED | RECEIPT |
| Q15-31 | a human's report unchanged | `test_phase_g_step9::LedgerStored::test_a_humans_report_is_unchanged` | human `UNAVAILABLE` on evaluated digest | standing False | F92 | SIGNED + DERIV | RECEIPT |
| Q15-32 | co-submitted with its realization counts as stored | `test_phase_g_step9::LedgerStored::test_co_submitted_with_its_realization` | runner request `[realization, AVAILABILITY UNAVAILABLE on its outcome digest]` | `refused[rec] == ("AUTH_ACTOR",)` | SD-129 (ii) | SIGNED | RECEIPT |

### A9. SD-129 (iii) built part: `test_phase_f_step9g_iii::Recorded` (HELPER `ssds.dispatcher.runner.environment_attributes` via `attributes(PROVIDER)`, `PROVIDER = RunnerProvider(argv=("/bin/true",), components=(("/usr","host-usr"),))`; host-dependent values read from `os`)

| ID | Case / subcase | Locator | Fixture and material parameters | Expected value | Expected-value owner | Real owner / boundary | Status |
|---|---|---|---|---|---|---|---|
| Q15-33 | each recorded attribute | `test_phase_f_step9g_iii::Recorded::test_each_attribute` | sandbox version `"0.6.1-test"` | keys `== NAMES` (12, in order); `env:/usr == "host-usr"`; `(dev, sandbox) == ("bwrap-minimal","0.6.1-test")`; kernel `"{release} {version}"`; machine; cpus; cpu `sha256:`/`unknown`; environment `== ENVIRONMENT`; identity `(RUNNER_UID, RUNNER_GID, HOSTNAME, "%04o"%UMASK)`, capabilities `[]`, personality `0`, `groups == len(os.getgroups())`, `group_ids == sorted(os.getgroups())`, `len(groups_seen) == groups` | catalogue §6.3, §17.5; F118; SD-129 (iii) | `environment_attributes`; HELPER | RECEIPT |
| Q15-34 | another group list is another identity | `test_phase_f_step9g_iii::Recorded::test_another_group_list_is_another_attribute` | `os.getgroups` -> `[4,27]` vs `[4,28]` | identities differ; counts `(2, 2)` | F118; SD-129 (iii) | HELPER | RECEIPT |
| Q15-35 | another executor gid maps differently; unreadable overflow partition | `test_phase_f_step9g_iii::Recorded::test_another_executor_gid_is_another_attribute` | gid 4 vs 1000, overflow `"99"`; `read_text` OSError | equal `group_ids`; `groups_seen` `([99, RUNNER_GID], [99, 99])`; `seen_groups()` `"unknown:1"` / `"unknown:0"` | step 9 review B1; re-check N1 | `environment_attributes`, `seen_groups`; HELPER | RECEIPT |
| Q15-36 | the provider identity distinguishes providers | `test_phase_f_step9g_iii::Recorded::test_the_provider_identity_distinguishes_providers` | argv `/bin/false`; component id `host-usr-2`; identical provider | two `assertNotEqual`, one `assertEqual` on `provider` | F118 | HELPER | RECEIPT |
| Q15-37 | the sandbox records the environment, then the provider's own | `test_phase_f_step9g_iii::Recorded::test_the_sandbox_records_the_environment_then_the_providers_own` | `Sandbox(Workspaces(DispatcherHome(tmp)), (), version=lambda: "v1")`; provider attribute `("regime","default")` | keys `[*NAMES, "regime"]`; `sandbox == "v1"` | F118 | `ssds.dispatcher.runner.Sandbox.attributes`; HELPER | RECEIPT |
| Q15-38 | SD-82 periodic binding-health check | none | — | — | SD-82, SD-129 | `ssds.dispatcher.realize` `report_availability` (realize.py:360) has no production caller (grep: one definition, no call site in `orchestrator/src/ssds`) | BLOCKED/UNEXECUTED at SD-82/SD-129 (disclosed; not built in G2) |

### A10. Cross-references for "Intake beyond ABSORB" (Q15 row "Intake beyond ABSORB | Q12")

Each is a row of Q12 under the ID shown; Q15 adds nothing beyond the reconciliation below.

| ID | Q12 row |
|---|---|
| Q15-39 | row Q12:test_a_target_that_does_not_exist_is_refused, Q12:test_an_execution_basis_is_refused, Q12:test_an_existing_path_set_is_admitted, Q12:test_it_enacts_nothing (the four methods of `test_phase_g_step2c::ByAHuman`) |
| Q15-40 | row Q12:test_the_current_delta_is_admitted, Q12:test_a_role_whose_template_lacks_the_kind, Q12:test_machinery_is_refused |
| Q15-41 | row Q12:test_each_outcome_on_a_delta_is_admitted, Q12:test_a_delta_that_never_existed, Q12:test_paths_belong_to_quarantine_alone, Q12:test_an_earlier_runs_delta_can_be_disposed_of, Q12:test_a_quarantine_names_paths_of_its_delta, Q12:test_a_quarantine_of_the_governed_key, Q12:test_the_authors_attested_reassessment_passes_step_three, Q12:test_a_reassessment_by_another_actor_or_unattested_is_refused (`test_phase_g_step4::AtAdmission`) |
| Q15-42 | row Q12:test_section18_receipt_coverage (proposed per-outcome effect), Q12:test_sd70s_gate_refuses_any_offer, Q12:test_the_offered_candidate_never_reaches_the_ref |

## B. Cutover source-mode finding (catalogue §7.4)

Owner read: `orchestrator/src/ssds/derivation/structural.py`, `StructuralCheck._release_and_modes`: for each
`subject, fact in self.frame.cutovers.items()`, if `dict(fact.record["fields"]["from"]) != dict(self.h.mode(self.frame.n,
subject))` it appends `Finding("STRUCT_MODE_MIXED", subject, "cutover source differs from the admitted mode")`
(line 187). `Frame.cutovers` (frames.py) holds the admitted, not-yet-integrated cutover facts of the frame's
enactment on `/4` only. How it surfaces: (1) `Frame.structural.findings` (the owner); (2) `Frame.exists` False and
`Frame.no_frame == "ill-formed"` (any non-FREEZE finding); (3) `Items` end `"3a no frame (ill-formed)"`
(items.py); (4) Admission's `integration_codes` (engine.py:2661, `codes = {f.code for f in frame.structural.findings}`)
for an integrating request, and `derivation/cutover.py` replay raising `Undecidable("… structural STRUCT_MODE_MIXED")`.
The unit form's sibling is line 197, detail `"unit cutover source differs from admitted mode"` (unit = the source subject).

| ID | Case / subcase | Locator | Fixture and material parameters | Expected value | Expected-value owner | Real owner / boundary | Status |
|---|---|---|---|---|---|---|---|
| Q15-43 | existing: source change kills existence and currency | `test_phase_g_7a_frames::Prospective::test_source_mode_change_kills_existence_and_currency_consistently` | `CutoverFixture` (`/4`, `s1` LEGACY 7.2.1); `prepare(); cutover()`; acceptance of `s1` in frame; `LegacyReleaseCarrier.release(self,"s1")`; `WholeSubjectTransition.transition(self,"s1",{"mode":"LEGACY","protocol":"other"},released)` | `frame.exists` False; `no_frame == "ill-formed"`; `frame_state(...)` None; acceptance current `F`; `mode_spec("s1") == {"mode":"LEGACY","protocol":"other"}` | catalogue §7.4; 7a T11 | `Frame` (DERIV) | LIMITED. Strengthen: as B subtest `prospective` |
| Q15-44 | existing: source mismatch is no frame, not permission | `test_phase_g_7bi_conditions::ConditionPredicates::test_t15_source_mismatch_is_no_frame_not_permission` | `fixture()` (`Premises`, `s1` LEGACY); `prepare(); cutover(); release("s1"); transition("s1", LEGACY "other", released)` | `exists` False; `no_frame == "ill-formed"`; `q.conditions[4:] == (False, False)`; 5, 6 in `q.missing` | 7a-R4; §7.4 | `Frame` + `ssds.derivation.cutover.conditions` (DERIV, PRED) | LIMITED. Strengthen: as B subtest `conditions` |
| Q15-45 | the finding itself, at the owner | PROPOSED `test_gate_lift_l9g_group7::Section15::test_cutover_source_mode_finding[case=prospective]` | the exact sequence of Q15-43 on `CutoverFixture` (subclass `Prospective`'s `extra_policy` adding `[legacy_owners] "7.2.1" = <human>`; `lifecycle_kinds={"MODE_TRANSITION","LEGACY_RELEASE"}` before the release) | `found = {(f.code, f.unit, f.detail) for f in self.frame().structural.findings}`; `assertIn(("STRUCT_MODE_MIXED", "s1", "cutover source differs from the admitted mode"), found)`; and `self.frame().no_frame == "ill-formed"` | catalogue §7.4; structural.py:187 | `ssds.derivation.structural.StructuralCheck.findings` via `Frame.structural`; DERIV over SIGNED inputs | OWED |
| Q15-46 | same, on the 7b-i fixture | PROPOSED `test_gate_lift_l9g_group7::Section15::test_cutover_source_mode_finding[case=conditions]` | Q15-44's sequence on `test_phase_g_7bi_conditions.fixture()` | same `assertIn` triple on `f.frame().structural.findings` | as above | DERIV | OWED |
| Q15-47 | discriminating control: matching source, finding absent | PROPOSED `test_gate_lift_l9g_group7::Section15::test_cutover_source_mode_finding[case=matching_source]` | `CutoverFixture`; `prepare(); cutover()` only (the cutover's `from` = admitted `LEGACY 7.2.1`), as in `test_phase_g_7a_frames::Prospective::test_mode_only_frame_is_native_with_missing_proof_but_admitted_mode_stays` | `assertNotIn(("STRUCT_MODE_MIXED","s1","cutover source differs from the admitted mode"), found)`; `assertEqual(self.frame().structural.findings, ())`; `frame.exists` True | §7.4 | DERIV | OWED (control) |
| Q15-48 | optional consumer surface: Admission's integrating request | PROPOSED `test_gate_lift_l9g_group7::Section15::test_cutover_source_mode_finding[case=integration_codes]` | Q15-45 state, then the producing-task integrating request (`SignedCarrier.integrating_request()`) through `self.composed()` | `assertIn("STRUCT_MODE_MIXED", refusal codes)`; full code set **undetermined** (other step-7 codes such as `OBLIGATION_PREDICATE_UNMET` may join, since the item has ended at `"3a no frame (ill-formed)"`): returns to the integration owner (`engine.py::integration_codes`) if required | engine.py:2661 | `Admission.admit`; SIGNED | OWED, optional; not required for the §7.4 closure |

## C. Other Q15 OWED rows

### C1. `EXTERNAL_ACCEPTANCE` triple extra-member negative (D-C7-OBJECTS step 8)

Owner: schema `"EXTERNAL_ACCEPTANCE": _k("support", "triple", "IMPORTED")`, `TRIPLE = shape({"subject","scope_id","rev"})`
closed (`shape` refuses extra members); message `f"target outside the {kind} target types {list(spec.targets)}"`;
Admission maps any violation to `SCHEMA_RECORD` (`admission/checks.py::record_problems`), which ends the record at
step 1 (engine.py: `own = record_problems(...)`; later steps run only `if not own`).

| ID | Case / subcase | Locator | Fixture and material parameters | Expected value | Expected-value owner | Real owner / boundary | Status |
|---|---|---|---|---|---|---|---|
| Q15-49 | extra member on the triple | PROPOSED `test_gate_lift_l9g_group7::Section15::test_external_acceptance_triple_is_closed[case=extra_member]` | `test_phase_g_step8b.imported()` with `target={**TRIPLE, "note": "x"}` (re-`with_id`) | `assertIn("target outside the EXTERNAL_ACCEPTANCE target types ['triple']", record_violations(rec))` | PG §3.7 8b; Manual §20.2; D-C7-OBJECTS | `record_violations`; HELPER | OWED |
| Q15-50 | missing member; mistyped member | PROPOSED `…[case=missing_rev]`, `…[case=rev_not_digest]` | target without `rev`; `rev="main"` | same message | as above | HELPER | OWED |
| Q15-51 | control | PROPOSED `…[case=closed]` | `imported()` | `record_violations(rec) == []` | as above | HELPER | OWED (control) |
| Q15-52 | at the real owner | PROPOSED `…[case=at_admission]` | `test_phase_g_step8c_ii.External` (fixture class) (`PINNED` genesis, EXTERNAL `model` with git pin): `c = self.consultation(); self.dispatch(c)`; `i = with_id({**self.importing(c["id"]), "target": {**self.triple(), "note": "x"}})`; `self.admitted(self.as_human(i), i["id"])` | `(False, ("SCHEMA_RECORD",))`; `state().valid("model") == F` unchanged | checks.py `record_problems`; Phase G step 8b | `Admission.admit`; SIGNED | OWED |

### C2. `intake.neutral_auto` (SD-106) off, and a machinery `ABSORB` refused

Findings: `neutral_auto` occurs nowhere in `orchestrator/src` or `orchestrator/tests` (grep, 0 hits). "Off" is
structural: `ssds.derivation.state.Policy.parse` refuses any top-level policy table outside
`{schema, domains, workflow, runners, pem_root, pem, publication, identity, external, legacy_owners}` with
`ValueError("policy schema 1 has only schema, [domains.<D>], …")`. No machinery binding authenticates an
`INTAKE_DISPOSITION`: `admission/authenticate.py::_dispatcher` refuses kinds outside `DISPATCHER_KINDS =
{"EXTERNAL_CONSULTATION"}` with `("AUTH_ACTOR",)`; `_runner` refuses outside `RUNNER_KINDS`; `_human` refuses a
non-HUMAN `actor_class`. PG §6 says only "refused"; the token is the code's (authenticate.py), not the plan's.

| ID | Case / subcase | Locator | Fixture and material parameters | Expected value | Expected-value owner | Real owner / boundary | Status |
|---|---|---|---|---|---|---|---|
| Q15-53 | the setting cannot be declared | PROPOSED `test_gate_lift_l9g_group7::Section15::test_neutral_auto_off_and_machinery_absorb_refused[case=policy_refuses_intake_table]` | `Policy.parse(b'schema = 1\n[intake]\nneutral_auto = true\n')` | `assertRaisesRegex(ValueError, "policy schema 1 has only schema")`; and `assertFalse(hasattr(Policy.parse(b"schema = 1\n"), "neutral_auto"))` | SD-106; PG §6; catalogue default `false` | `ssds.derivation.state.Policy.parse`; HELPER | OWED |
| Q15-54 | the Dispatcher's `ABSORB` of a real quarantined delta | PROPOSED `…[case=dispatcher_absorb]` | `test_phase_g_step4::AtAdmission` setUp (foreign `guide` kind `D3`->`D2`, `self.target` the current delta); `rec = with_id({**record("INTAKE_DISPOSITION", target=self.target, outcome="ABSORB"), "actor": f"machinery:dispatcher@{self.issuer.key_id}", "actor_class": "MACHINERY"})`; `req = self.request([rec], base_position=len(self.entries())-1, base_commit=self.observed, adopted_deltas=[{**self.target, "value": "D2"}])`; `decision = self.real.admit(self.issuer.sign(req), self.observed)` | `dict(decision.refused).get(rec["id"]) == ("AUTH_ACTOR",)`; `rec["id"] not in decision.admitted`; `decision.reasons` not asserted (a request-level `SCHEMA_UNSUPPORTED`/`REF_ADOPTION` may appear) | SD-106; PG §6; authenticate.py `_dispatcher` (GR39) | `Admission.admit`; SIGNED | OWED |
| Q15-55 | a machinery-actor `ABSORB` under a human binding | PROPOSED `…[case=machinery_actor_under_human_binding]` | same record, submitted through `AtAdmission.submit([rec], adopted=[{**self.target,"value":"D2"}])` | `dict(decision.refused).get(rec["id"]) == ("AUTH_ACTOR",)` | SD-106; authenticate.py `_human` | SIGNED | OWED |
| Q15-56 | control: the human's ABSORB reaches past step 3 | existing `test_phase_g_step4::AtAdmission::test_the_authors_attested_reassessment_passes_step_three` | attested human ABSORB | `refused.get(absorb) is None`; `reasons == ("SCHEMA_UNSUPPORTED",)` | GR25; F16 | SIGNED | RECEIPT (control) |

### C3. D-C7-OBJECTS step 2 read halt (no execution basis on intake records)

Owner: `record_violations` -> `"an intake record carries no execution basis"` for any `INTAKE_*` kind with an
`execution` basis entry; `verify_chain` (read.py:262) halts with `f"record: {p}"`.

| ID | Case / subcase | Locator | Fixture and material parameters | Expected value | Expected-value owner | Real owner / boundary | Status |
|---|---|---|---|---|---|---|---|
| Q15-57 | existing admission half | `test_phase_g_step2c::ByAHuman::test_an_execution_basis_is_refused` | classification `{"paths":["guide.md"]}` with basis `{"mode":"execution","target":{},"class":"EXACT"}`; ABSORB on `GHOST`; FINDING control | message `assertIn` x2, control `assertNotIn`; `"SCHEMA_RECORD"` in admission refusal | GR15; catalogue §4.1 | `record_violations` (HELPER) + `Admission.admit` (SIGNED) | RECEIPT (disposition half HELPER only) |
| Q15-58 | read halt, classification | PROPOSED `test_gate_lift_l9g_group7::Section15::test_intake_execution_basis_halts_reading[case=classification]` | `test_phase_g_step2a::AtRead` pattern (`LedgerFixture`, `raws`, `resigned`, ADMISSION `body`): record `with_id({**test_phase_g_step2a.classification(["guide.md"]), "basis": [EXEC]})`, `EXEC = {"mode":"execution","target":{},"class":"EXACT"}` | `(chain.halt, chain.readable_through) == (1, 0)`; `assertIn("record: an intake record carries no execution basis", chain.halt_reasons)` | GR15; F125 | `verify_chain`; HELPER | OWED |
| Q15-59 | read halt, disposition | PROPOSED `…[case=disposition]` | `with_id({**test_phase_g_step2a.disposition(["guide.md"]), "basis": [EXEC]})` (QUARANTINE with paths) | same pair and reason | GR15; F125 | HELPER | OWED |
| Q15-60 | control | PROPOSED `…[case=no_basis]` | the two records without `basis` | `chain.halt is None` | as above | HELPER | OWED (control) |

## D. Q11: S5 §6 `differing_pin_goes_to_owner`

Model: `cases_s5_6.py` runs `[F, R, D_pin, H]` (F, R on T0 pin p1 bad; D on T0 pin p2 good; H on T1 pin p1 good),
expected `False`: condition c2 (every run linked on⁻ to the failing content has the failing outcome) fails because D
differs. Product owner: `orchestrator/src/ssds/derivation/assessment.py::Assessments.stale` returns False at the
branch commented `# it differed: nondeterministic in fact, the owner's` (line 658), and `Assessments.explain` exposes
that branch as `"differed"` (and the earlier exit as an empty `"reproduced"`). The consequence of "not stale" has real
owner queries: `Assessments.adverse(subject, obligation, base)` (the failure keeps counting, line 744) and
`Workflow._disagreement_obligations` (workflow.py:906-911: a failing, admissible, started, unstale, undisposed
assessment derives `make("ADJUDICATE_DISAGREEMENT", {"record": a}, {"obligation": obligation}, holder=REVIEWER)`),
plus `Workflow._evidence_routes` (workflow.py:683-684: `if real is None or found["differed"]: continue  # (2) failed:
nondeterministic in fact, the owner's (§6.9)`, so no `RERUN`). There is **no** query routing the failure to "the
owner of the differing pin": grep of `owner` in assessment.py finds only §6.7's disposition owner ("the owner disposes
of it", line 190) and the line-658 comment. So "goes to owner" is realized as: not stale, still adverse, adjudication
derived, no mechanical RERUN. Whether `ADJUDICATE_DISAGREEMENT` (holder `REVIEWER`) is the Manual §6.7/§6.9 "owner"
is the assessment owner's mapping to confirm; the queries and values below are the product's.

| ID | Case / subcase | Locator | Fixture and material parameters | Expected value | Expected-value owner | Real owner / boundary | Status |
|---|---|---|---|---|---|---|---|
| Q11-01 | model, Scenario inputs | `test_assessment::Staleness::test_differing_pin_goes_to_owner` | `Runs()` (Scenario, `ssds-rules/1`, policy `[domains.D4] evidence = true` + RUNNERS); F=`fail(run(T0,BAD))`, `run(T0,BAD)`, `run(T0,GOOD,pins=("p2",))`, `run(T1,GOOD)`; T1 `a.py = "v = 2\n"` | `assertFalse(r.stale(failing, "T1"))` | cases_s5_6 `differing_pin_goes_to_owner` False | `Assessments.stale`; DERIV | LIMITED (several early exits also give False). Strengthen as Q11-04..06 on this fixture too (`r.sc.derive()`) |
| Q11-02 | same, inputs through Admission | `test_phase_f_step9d_iii::Staleness::test_differing_pin_goes_to_owner` | `AdmittedRuns` (genesis, runner `ci` DISPATCHER key, `realize` signed by the runner, `fail` by the human, `tree()` absorbs); same four runs | `assertFalse(self.stale(failing, "T1"))` | as Q11-01 | SIGNED inputs; `Assessments.stale` DERIV | LIMITED; strengthened by Q11-04..06 |
| Q11-03 | discriminating control (no D) | `test_assessment::Staleness::test_genuine_fix_is_stale`, `test_phase_f_step9d_iii::Staleness::test_genuine_fix_is_stale` | F, R on T0, H on T1 (no p2 run) | `assertTrue(stale)` | cases_s5_6 `genuine_fix_is_stale` True | as above | RECEIPT (pair with Q11-01/02) |
| Q11-04 | which branch: reproduced, then differed | PROPOSED `test_gate_lift_l9g_group7::DifferingPin::test_differing_pin_receipt_applicability[case=differed]` | Q11-02's sequence, keeping `reproduction = self.realize(t0, BAD)`, `differing = self.realize(t0, GOOD, pins=("p2",))`, `fix = self.realize(t1, GOOD)`; after `self.stale(failing, "T1")` (head at T1), `d = self.derive(); e = d.a.explain(failing["id"], d.base)` | `assertIn(reproduction["id"], e["reproduced"])`; `assertEqual(e["differed"], [differing["id"]])` (`fix` is not linked on⁻ to T0, as the genuine-fix control proves) | cases_s5_6 (c1 true, c2 false); Manual §6.6 | `Assessments.explain` (the query `test_phase_f_step9d_iii::Group2Discriminators::test_each_link_traversed_is_recorded` reads); DERIV | OWED |
| Q11-05 | consequence: the failure still counts adverse | PROPOSED `…[case=still_adverse]` | same state | `assertEqual(d.a.adverse("code", OBL, d.base), [failing["id"]])` | Manual §6.6-§6.7 ("never dropped … the owner disposes of it") | `Assessments.adverse` (as read by `test_phase_f_step9d_iii::Group2Discriminators::test_an_upheld_challenge_of_the_realization_disposes`); DERIV | OWED |
| Q11-06 | consequence: adjudication derived for the failure | PROPOSED `…[case=adjudication]` | same state; `w = Workflow(d)` | `found = [o for o in w.of_kind("ADJUDICATE_DISAGREEMENT") if o.target == {"record": failing["id"]}]`; `assertEqual([(o.params, o.holder) for o in found], [({"obligation": OBL}, "REVIEWER")])` | Manual §6.7 | `Workflow._disagreement_obligations` (workflow.py:906-911); DERIV | OWED |
| Q11-07 | control for Q11-04..06 | PROPOSED `…[case=genuine_fix_control]` | Q11-03's 9d-iii sequence (no p2 run) | `e["differed"] == []`; `d.a.adverse("code", OBL, d.base) == []`; no `ADJUDICATE_DISAGREEMENT` with target `{"record": failing["id"]}` | cases_s5_6 `genuine_fix_is_stale` | DERIV | OWED (control) |
| Q11-08 | consequence: no mechanical RERUN, the owner's | `test_phase_f_step9c_ii_iv::Rerun::test_never_when_it_differed_or_the_closure_is_unbounded` (control `test_phase_f_step9c_ii_iv::Rerun::test_both_conditions_lacking`: a lone failure derives RERUN `["FAILING"]`) | `Runs()`; F on T0, `run(T0, GOOD, pins=("p2",))` | `kinds(r, "RERUN") == []` ("nondeterministic in fact: the owner's") | Manual §6.9 | `Workflow._evidence_routes` (workflow.py:683-684); DERIV | RECEIPT (Scenario inputs). Not repeated on 9d-iii: with R and H present RERUN is `[]` with or without D, so it would not discriminate there |
| Q11-09 | §20.1 EXTERNAL pin feeding `ext` | none | The case's pins are §17.2 execution pins `[["dataset:input", "p1"\|"p2"]]` in the realization's execution basis, not §20.1 scope pins. A §20.1 pin as a recorded execution term is refused: `test_phase_g_step8b::RecordedTermsAtAdmission::test_refused_not_raised` (6 subtests: `{"git":…,"commit":"a"*40,"path":"src/x.py"}` and `{"foo":1}` x `units`/`reads`/`widened`, `assertIn("SCHEMA_RECORD", codes)`), and `test_phase_g_step8a::Grammar::test_execution_bases_keep_the_tree_grammar` (`parse_term(GIT)` raises) | — | Manual §20.1; register §20 re-citation | none executable | BLOCKED/UNEXECUTED at the §20 owner (GR35; L10): no executed path lets an EXTERNAL scope pin feed `ext`; refusal only |

## Blocked/unexecuted at owners

- Q15-38 SD-82 periodic binding-health check: SD-82/SD-129; `report_availability` has no production caller.
- Step 11 genesis `approval` grammar and `revisions` folding/checkpoint resume (unchanged from §5.15): Q-G3 (SD-107/SD-122), authorization-gated.
- D5 object-member registry (§10): never built; disclosure.
- Q11-09 §20.1 pin into `ext`: GR35 / L10; refusal-only.
- Q15-48 full integration-refusal code set: integration owner (`engine.py::integration_codes`), only if the author makes that subtest required.

## Notes for the author

1. The source-mode finding is the owner's literal triple `("STRUCT_MODE_MIXED", "s1", "cutover source differs from the admitted mode")` at `Frame.structural.findings`. It is not an Admission reason on its own; Admission only sees it when an integration is requested (Q15-48). Assert it at the structural owner, with Q15-47 as the control.
2. `test_phase_g_7bii_geometry::Geometry::test_t5_leaf_and_subject_demotion` is a positive control. It is cited under "`STRUCT_MODE_MIXED` for a cutover" but asserts no `STRUCT_MODE_MIXED`; the negatives are Q15-23/24.
3. Every `ClosedObjects` and `Forms` negative asserts only that some violation exists. The strengthen lines give the exact message per case, derived from `schema.py`. A case that fails on an earlier member would still pass the current oracle.
4. Q11: `ADJUDICATE_DISAGREEMENT` holder is `REVIEWER`, not a human "owner". If §6.7/§6.9 "the owner's" means something else (for example the subject's `owner` policy key), the mapping goes back to the assessment owner. Q11-04/05 hold either way.
5. `intake.neutral_auto` has no code at all. Q15-53 proves "off" through the closed policy schema. The `AUTH_ACTOR` token in Q15-54/55 comes from authenticate.py, because PG §6 names no token.
6. `test_phase_f_step9g_iii::Recorded` values depend on the host (`os.uname`, `os.getgroups`, CPU affinity). They are deterministic per host but not literal across hosts.
