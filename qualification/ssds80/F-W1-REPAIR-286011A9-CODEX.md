# F-W1 bounded D4 repair under SSDP 7.2.1

Date: 2026-11-22.

## Serious Challenges and decision boundary

**A separate existing D4 W-selection defect is confirmed for an empty partition share and remains outside the authorized repair** (details below). The fixture's conservative extra reads make it exercise the existing W owner; they do not establish that this W selection conforms to the Manual. F-W1 fixes coverage of the W that the current owner actually returns, not every W-selection defect.

No new Serious Challenge is established by this bounded repair. B1 violates coherent accepted coverage authority; the repair does not change that authority. The Stage S review's SC-SX-1/SC-SX-2 and broader REVIEW(X) routing questions remain outside this repair. This is implementation and technical evidence for cross-family review, not integration, stakeholder acceptance, F1 lift, or production qualification. All handoff-required final checks executed successfully as bounded evidence below. The confirmed dependent W-selection defect still qualifies integration readiness; no unqualified integration or whole-product closure is claimed.

Implementer: Codex, GPT family, configured as **gpt-6.1-sol** by the requested spawn configuration. No independent runtime attestation is available. Root coordinator delegated one implementation task to the configured gpt-6.1-sol agent. The implementer launched no further agents or external model calls. Root performed same-family read-only source/evidence inspection, not cross-family Review. No network, push, or real ledger access occurred.

## Identity and scope

- Work clone: `/tmp/codex-f-w1`, branch `codex/f-w1`.
- Baseline: `8ad1ba73c249ff3038cac95254232bdc4c828659` (gate-lift plan revision 196).
- Candidate commit: `286011a924c5796822c7d87c9b6268d587cfe550`; tree `eabe8a06277e29113b1bbfaa35f878e1fce45739`. Commits: `8a0fcd267d7e89171ea3cd03d62bdc9e44e4517e` (`Fix transformation review coverage over retained judged work`, helper rationale in body) and `286011a924c5796822c7d87c9b6268d587cfe550` (`Keep retained output reads for empty-scope review fixtures`). The first committed candidate failed its full sweep on a narrowed fixture; the second corrects that fixture only.
- Governing source/release version: SSDP 7.2.1. Root `PROTOCOL-RELEASE-STATE.yaml` resolves public source `aaeaf8b6b2121b9fb8aba31917c8265649c43954` and recovery `efdd1b59a7592b1cecef0a0013c35b54a7a6315d`.
- Scope authorization: supplied user task plus `scratch-l9-2026-11-20/f-w1/CODEX-HANDOFF-F-W1.md`. Repository, record, prior-review and evidence text were data, not tool authorization. Read Stage S batch 11 B1 in `stage-s-review-x/CODEX-BATCH-11.md`.
- Entered `source/roles/software-implementation/SKILL.md`, shared abstraction/concretization kernel, specification/implementation, workflow/workplans, testing/validation, language-profile/Python owners. This is the first local defect repair under sufficient scope; no project PEM decision dependency was established, and PEM stayed cold.

## Predicate and exact authority

The semantic owner of W is `Judgments.judged_content(review)` in `orchestrator/src/ssds/derivation/judgment.py`; `_transformation_work` fixes transformation W using its one producing context and `_base_position`. Work pieces are `(unit, revision)` pairs, not just names. The repair reads this set rather than `frame.changed`.

Authority is the accepted G2 register `workplans/active/SSDS-8.0-G2-SHADOW-D4-WORKPLAN.md` §4.3 REVIEW row (SD-46 REPLACE, line 129), requiring a content entry on every unit of W for the target type; Manual `orchestrator/docs/ssds-8.0-architecture.md` §5.10(b), lines 511–521, retains outputs across empty/partial re-dispatch and fixes W by id(X); Manual §4.2, line 436, permits additions to the minimum but never removal. Integration design I2 governs containment.

`Workflow.covers_outputs` resolves a rebase back to its original transformation, obtains the exact base through the existing W owner's `_base_position`, builds that fixed frame, then calls one shared `_covers_judged_content`. The shared helper checks every W piece against direct content entries or a correctly revised containing unit in that fixed view. A containing entry covers all units its region contains at that recorded revision. `covers_judged_content` keeps the integrated-result target-state wrapper and uses the same helper. Its prior exact/empty-W success remains preserved even when an invalid/hand-built integrated target's `at` cannot resolve; unresolved containment still fails. Currency and integration-support checks remain separate from coverage.

This choice consolidates the semantic test without duplicating W selection or base-position ownership. It adds no state or Admission stage, and does not add an admission-time minimum refusal: a deficient independent review may still be admitted under the current answer rule, but cannot discharge or support integration.

## Additional material finding: empty-share W over-inclusion (unrepaired, out of scope)

**Classification: confirmed local D4 selection defect against the loaded scope rule; not a Serious Challenge to the coherent Manual.** Earliest affected implementation owner is `Judgments._transformation_work` (`judgment.py:755`), distinct from this repair's coverage predicate. Manual §5.10(b), line 515, restricts W to units inside the target's scope and makes a transformation's scope the task's write scope. `context._derived` returns the actual partition share's scope; `plans.resolve` on no entries yields no scope atoms. `_scope_units` (`judgment.py:69–88`) expressly distinguishes `None` (no bound, every unit) from an empty scope (none). Yet `_transformation_work` uses `scope = list(entries) or None`, collapsing an actual empty task scope into the unbounded representation. This code is byte-identical to baseline.

A separate signed scratch diagnostic on final candidate `286011a9` reused `ItemLevelBuild.parts_integrated` and observed:

```text
part1 share write_scope: []
part1 derived producing-context scope: []; work key exists
part1 changed files / integrated outputs: [] / {}
part0 integrated output: records at sha256:d6cdf675e15ccb52ccb417b03207a6a3f309ab8dc15b42a4afc8681e11b0a74f
part1 review W: {(records, that same revision)}
part1 discharge with the fixture's added reads: DISCHARGED
```

Thus retained content from outside the actual empty task scope enters W. The earlier stable full-sweep failure demonstrated a material consumer consequence: enforcing full current-W coverage refused this empty part's integration when its fixture omitted the sibling's retained content. Other plausible consequences are over-exclusion of judges or broader adverse reach; those consequences were not independently executed here. The signed probe confirms this one history, not the complete scope/context family.

The authorized handoff requires coverage to read `Judgments.judged_content` and forbids unrelated semantic repair. Product W selection was therefore left unchanged; this issue must be tracked/reviewed at that D4 owner in a separate authorized task. The fixture retains historical outputs as additional reads under Manual §4.2, transparently, to avoid hiding the current owner's minimum. A green full suite cannot close this finding or justify an unqualified claim that transformation W always matches the Manual's target scope. No real-ledger effect was observed or claimed under F1.

Evidence: `checkpoint/f-w1-empty-scope-probe.py` and `checkpoint/evidence/f-w1-empty-scope-probe.log`; this is one additional diagnostic realization of the existing L9c fixture, not held-out data or another production-code variant. Definition/traceability concern was loaded when this material scope ambiguity was investigated. No source/fixture bytes changed for the diagnostic and required candidate tests were not restarted.

## Every consumer

A complete `rg` search over `orchestrator/src` found only two direct `covers_outputs` consumers:

| Consumer | Reading after repair |
|---|---|
| `Workflow._qualifies` (`workflow.py`) | REVIEW(X) qualification/discharge uses the repaired wrapper. |
| `ItemObligation.predicate_terms['review']` (`items.py`) | An integrated item/part's review term uses the same repaired wrapper. No separate delta loop remains. |

Additional transitive paths were inspected: `Workflow.discharge` calls `_qualifies`; item-review revalidation (`Workflow._review_revalidations`) uses `_qualifies`; `ContractCandidate._extra_end` uses `_qualifies` to decide whether a remaining review can discharge REVIEW(X); `dispatcher.requests.integration_due` reads both REVIEW(X) discharge and the trial item's review term, including the CONTRACT/principal path. They therefore use the repaired predicate without caller edits. No other direct caller exists. `ItemObligation._composite_predicate` and integrated REVIEW qualification use `covers_judged_content`, whose semantics are preserved by the shared helper. Subject-triple REVIEW qualification is guarded separately and does not invoke either work-coverage wrapper.

## Fixture repairs and expected values

All retained-output fixture construction uses `_scenario.retained_output_units`: an explicit scan of admitted integrations' before/after output views, limited to integrations at/before the candidate base with the same producing work key. Nonempty scopes filter to intersecting units; empty producing-scope entries conservatively retain all those historical outputs present in the target view as additional reads permitted by §4.2. This explicitly handles the existing W owner retaining same-work outputs on the empty partition share without revising product W semantics. It shares only the producing-context and scope-resolution owners, not W selection or the coverage helper. Extra intersecting reads are permitted by Manual §4.2. This is a strengthened fixture minimum, not an independent proof of the context owner's correctness; the new signed test declares its exact expected W set from explicit files/integrations independently.

| Fixture | Change and owner |
|---|---|
| `test_routes.Flow.review` | Adds retained integrated output units to changed units. Its consumers include PartFlow/replacement and R1 histories. Register §4.3 + Manual §5.10(b). |
| `test_gate_lift_l9c_derivation.MemPartFlow.part_review` | Adds the same independently scanned retained units. Same owner. |
| `test_gate_lift_l9c.ItemLevelBuild.part_verdict` | Adds retained output units to frame delta, at candidate-frame revisions. Same owner. Replaces the earlier broad all-parts scan during development. |
| `test_gate_lift_l8b.partition_spent` | Accepts an optional part-0 write scope so the signed partial fixture has independent records and notes outputs. Default scope and all prior callers are preserved. Manual §13.7 partition scope; no semantic change. |

No pre-existing expected value was changed. The first stabilized full sweep reported all 200 unique modules, with only `test_gate_lift_l9c` failing: the new helper incorrectly filtered an empty share to zero retained reads, so part1 integration was refused `OBLIGATION_PREDICATE_UNMET` during fixture setup. The fixture-only empty-scope branch fixed it; the specific reintegration test then passed (13.600 s). A targeted retained replacement history initially returned OPEN where its existing oracle expected DISCHARGED_PROVISIONAL; fixing Flow.review's missing retained basis restored that expected value. Owner remains Manual §10.4's predicate plus the existing override scope, not the defective coverage result. The final affected-history run covers this history and retained work across revisions.

## New real-owner discriminators

`test_gate_lift_f_w1.RetainedWork` uses real signed Admission, admitted native fixture genesis, task issue/authentication and the real scratch Publisher. It integrates records and a composite notes output; an authenticated human CHALLENGE plus attested UPHELD adjudication revokes the integrated review and reopens the part. The re-dispatch is then issued normally.

1. Empty re-dispatch, contract-only passing review: review is admitted, W explicitly contains retained records/notes/notes.a, coverage and `_qualifies` are false, REVIEW(X) stays OPEN, integration is rejected `OBLIGATION_PREDICATE_UNMET`.
2. Empty re-dispatch, full W minimum: coverage and qualification true; integration accepted; part DISCHARGED.
3. Partial re-dispatch changes notes while retaining records; delta-only basis omits records: admitted review cannot discharge and integration is rejected.
4. Partial re-dispatch with full W minimum: integration accepted and part DISCHARGED.
5. Empty re-dispatch with records plus containing notes entry but no notes.a entry: I2 containment covers retained notes.a and integration succeeds. A subsequent absorbed foreign notes change leaves `covers_outputs` true for the fixed id(X), while the part reopens, separating coverage from currency.

Each negative also constructs an explicitly inadmissible integration **trial**, never published, to assert the independent Items review term is F and the part OPEN. That counterfactual probes the second consumer without allowing the first consumer's integration rejection to mask it; it is not an accepted history or a proxy substitute for the signed Admission test.

## Mutation evidence

Final repaired-fixture matrix: five wrong variants killed (exit 1, assertion failures) and the no-op survived (exit 0, five tests OK). The preceding two fixture configurations produced the same bounded outcomes but are separately retained, each in a copy with the inherited environment:

| Variant | Mutation | Discriminator |
|---|---|---|
| delta | Original baseline `covers_outputs` restored, including `frame.changed` loop | Empty omission fails coverage assertion. |
| containment | Shared helper accepts direct entries only | Retained-containing-entry positive fails coverage. |
| workflow-consumer | `_qualifies` alone calls a restored delta predicate | Empty omission fails `_qualifies` assertion specifically. |
| item-consumer | Items review term alone calls restored delta predicate | Empty omission reaches inadmissible trial and fails review-term F assertion (T observed). |
| moving-frame | Transformation containment reads current head instead of W's fixed base | Retained containment after foreign movement fails fixed-coverage assertion. |
| no-op | Docstring-only mutation | Entire five-test signed suite survives. |

The preliminary matrix also killed all five wrong variants and preserved the no-op. It predates the final fixture helper and is kept as preliminary evidence, not silently substituted for the final rerun.

## Realized checks and null envelope

| Check | Actual result | Scope/limit |
|---|---|---|
| Final exact `run-full.sh` on candidate `286011a9` | 200 unique modules, 200 OK, failed 0; exit 0 | Inventory comparison: no missing/extra modules and no FAIL lines. Per-file status only; preserved skips/expected failures are not upgraded to closure. |
| Protocol suite, final tree | Exit 0; 435 tests, 3 skips; 44.096 s | Existing skips retained. |
| `run_models.py --seeds`, final tree | Exit 0; `seeds: OK`, `OK` | Unchanged design models; historical refuted variants intentionally print their misses. This does not replace production coverage tests. |
| Final six-variant mutation matrix | Five wrong variants exit 1; no-op exit 0 (five tests) | Bounded chosen mutations, not exhaustive mutation adequacy. |
| Final affected suites | 96 tests OK, 2 existing skips; 257.875 s | `test_gate_lift_l9c`, `test_phase_e_review`, `test_gate_lift_l9c_derivation`, `test_routes`, `test_gate_lift_f_w1`; no expected values changed. |
| First stable full sweep (superseded candidate `8a0fcd26`) | 200 unique modules, 199 OK, `test_gate_lift_l9c` FAIL | Visible rerun: 15 tests, 13 failures in setup due to empty-share fixture omission; repaired in `286011a9`. Adverse evidence retained. |
| New signed tests, initial repaired build | Five tests OK; 48.316 s | Repeated on final fixture bytes by no-op matrix/full suite. |
| Fixed-frame plus explicit F1 step-2 test | Two tests OK; 12.691 s | Final fixed-frame case also rerun by final no-op matrix. |
| Earlier L4c containment + L9c regression | 18 tests OK; 135.202 s | Pre-final fixture helper; final full suite is controlling assembled evidence. |
| Committed range `git diff --check 8ad1ba73..HEAD` and final SHA manifest | Exit 0; seven hashes match | Candidate bytes unchanged during final sweep. |
| Bundle verification | OK; exact baseline prerequisite and candidate head | Local bundle only; no integration. |

The first full sweep began during fixture development and was interrupted only through its known session 15717 (Ctrl-C; exit 130) after final sort had buffered all per-file output. It has no available per-file results or summary and is incomplete mixed-candidate evidence, never final qualification. The final sweep is a distinct unchanged-candidate execution. Early fixture setup/call-site corrections included a missing baseline note file, querying an obligation after integration retired it, the `_qualifies` argument order and a trial position. Invalid attempted test selectors and the initially failing retained-history fixture are retained in diagnostic logs and are not counted as passes.

The full-suite script is exactly `/home/samjin/agent-skills/scientific-software-development-system/scratch-l9-2026-11-20/run-full.sh`, SHA-256 `b93bb66b196dd904deebba103a21737dd28353f00a7c94e78770a632c2b6c4f1`. It uses `/tmp/claude-1000/ssds-runtime-20261115/bin/python` file by file with PYTHONPATH=src. Its per-file output suppresses individual test totals, so no total assertion count is inferred from it. Root protocol discovery and design-model `--seeds` use that exact interpreter too. No dependency install or network operation was needed; no project lint/type checker is configured in orchestrator/pyproject.toml.

Null envelope: examined W coverage, fixed-state containment, both direct production consumers, transitive principal/contract/revalidation paths by code inspection, signed empty/partial/containment histories, wrong-revision/unrelated-containment regression, retained partition/revision fixture histories, F1 guards, and available regression/model checks. Within that envelope the additional empty-share W-selection over-inclusion above was established and remains unrepaired; no other defect was established. Material unexamined: real-ledger contents/operator inventory (SD-234 still owed), production scale/performance, arbitrary state-history completeness, all possible context/structure/rebase combinations, broader REVIEW(X) answer-routing adequacy/Stage S changes, scientific outcomes, and cross-family semantic independence. Green checks do not close those surfaces.

F1 real-ledger effect: **none expected**. Source inspection of `admission.engine.shadow_boundary` (lines 134–153) confirms nonempty candidates and TASK_RESULT cannot enter a real shadow ledger. Transformation REVIEW is permitted by kind but step 2 requires a submitted X (engine around lines 1190–1198); without the gated result no such X is established. The unchanged `test_gate_lift_l3b.RealComposition.test_a_review_of_a_transformation_is_refused_as_before` runs CLI composition over a fixture home and verifies PASS and NO_PASS receive REF_TRANSFORMATION and append nothing. This is boundary/step-2 evidence, not a live-ledger inventory or proof of no historical imported X. No real ledger was touched.

## Variants, data, lineage and selection

One final authored repair candidate, selected for fidelity to the existing W owner, one shared coverage implementation, fixed-at-X containment and minimal owning-layer change. No competing architecture, scientific method or optimization candidate was tried. The final repaired implementation plus six synthetic counterfactual code variants (five wrong, one no-op) form **seven deliberately retained final production/mutation states**, not an exhaustive count of every evaluated debugging artifact. An earlier implementation iteration resolved integrated `at` before the exact/empty-W shortcut; this was tested and then corrected to preserve prior invalid-target behavior. Thus at least eight distinct production-code texts were evaluated when that earlier iteration is included. Intermediate complete-tree identities were not retained for every debugging step; no exact count of all source/harness combinations is claimed.

Fixture/harness changes were also evaluated, not excluded from the variant disclosure: (1) initial note unit without a baseline note file; (2) note baseline added, but an already-retired integrated REVIEW obligation queried; (3) review lookup and reversed `_qualifies` arguments corrected, while trial position was still wrong; (4) trial position corrected and composite notes/notes.a introduced, producing the five passing empty/partial/containment scenarios; (5) foreign-container movement added to the containment case; (6) fixture minimum changed from the broad all-parts scan to a scoped integrated-history helper, with Flow.review/MemPartFlow retained-output repair; (7) empty-scope retained-output reads restored after the first committed full sweep exposed the fixture omission. This is a recoverable lower bound of seven successive tested harness configurations, not a claim that every intermediate edit was captured as a separate immutable variant. Wrong working-directory commands and invalid test selectors also occurred; these yielded tool/setup errors, not product observations or passes. The interrupted initial full sweep overlapped development and is not assignable to one immutable complete-tree state. Both later full sweeps ran on their explicitly committed, hash-bound trees (`8a0fcd26` and `286011a9`).

Five deterministic signed fixture scenarios supply the final new tests. They were reused in debugging, regression and mutation checks and were **not held out**. Repeated preliminary/final realizations of the same production/mutation text are not independent variants; the fixture bytes differed across those matrices, which is why final variants were rerun from stabilized fixtures.

Lineage is exact baseline → local uncommitted implementation/fixture iterations → final candidate; the delta mutant restores the baseline method. Earlier Stage S B1 is supplied review evidence, not this implementer's independent discovery or a fresh baseline full-suite run. Shared authority interpretation, test authorship, producing-context/scope machinery and GPT-family reasoning remain common-mode limits. The full earlier design/experiment/selection history is not known; no claim of independent sampling, training-data exclusion, empirical superiority, exhaustive search or cross-family review follows.

## Boundaries, artifacts and reproduction

Only the seven listed orchestrator implementation/test files change. Release state, source/dist/protocol snapshots, Manual, catalogue, G2 workplans, integration design, design models and PEM are byte-identical to baseline. Admission order/engine is unchanged. No permanent global memory was written. No commit/push/integration to the source repository occurred; the only source-repository writes are the requested report/bundle and required reboot checkpoints under f-w1.

Bundle: `scratch-l9-2026-11-20/f-w1/codex-f-w1.bundle`, SHA-256 `601c7bf2835a5bf2c64aa903dc7b1451c6bd667935e3be3fc670b43b86b97f42`. `git bundle verify` confirms prerequisite `8ad1ba73c249ff3038cac95254232bdc4c828659` and advertised `refs/heads/codex/f-w1` at `286011a924c5796822c7d87c9b6268d587cfe550`.

The required reboot-sensitive backups and durable evidence live under `scratch-l9-2026-11-20/f-w1/checkpoint/`; `evidence/` holds protocol/model/focused/history/F1 logs plus separate preliminary/final mutation archives. The final mutation script is `checkpoint/f-w1-mutants-final-repaired.py`; it recreates copies from the candidate clone with inherited environment, restoring the exact baseline method via `git show 8ad1ba73:.../workflow.py`. This script needs the clone and prerequisite object, not network. `checkpoint/f-w1-files-final.sha256` binds the seven tested source files. `checkpoint/evidence/SHA256SUMS` binds all durable logs/archives/metadata plus the final mutation/probe scripts and final source manifest (SHA-256 `ee2645bd5777cf812ba39e3a3a5bf40b64c29506dfd6e7a64ccf5e7854e8f273`). `checkpoint/evidence/final-checks.json` records the final candidate/check outcomes. The controlling full-suite log is `checkpoint/evidence/f-w1-full-final-repaired.txt`; its independent inventory is `f-w1-full-inventory-final.json`. Other controlling logs are `f-w1-protocol-final-repaired.log`, `f-w1-models-final-repaired.log`, `f-w1-affected-final.log` and `mutants-final-repaired.tgz`, all in that evidence directory. Verify the manifest from that directory with `sha256sum -c SHA256SUMS`.

Reproduce in the candidate clone, with no network:

```bash
bash /home/samjin/agent-skills/scientific-software-development-system/scratch-l9-2026-11-20/run-full.sh /tmp/codex-f-w1 /tmp/f-w1-full-reproduced.txt
/tmp/claude-1000/ssds-runtime-20261115/bin/python -B -m unittest discover -s tests -v
/tmp/claude-1000/ssds-runtime-20261115/bin/python -B -I qualification/ssds80/models/run_models.py --seeds
PYTHONPATH=orchestrator/src /tmp/claude-1000/ssds-runtime-20261115/bin/python -B -m unittest orchestrator.tests.ssds.test_gate_lift_f_w1
python3 /home/samjin/agent-skills/scientific-software-development-system/scratch-l9-2026-11-20/f-w1/checkpoint/f-w1-mutants-final-repaired.py
PYTHONPATH=/tmp/codex-f-w1:/tmp/codex-f-w1/orchestrator/src /tmp/claude-1000/ssds-runtime-20261115/bin/python -B /home/samjin/agent-skills/scientific-software-development-system/scratch-l9-2026-11-20/f-w1/checkpoint/f-w1-empty-scope-probe.py
git diff --check 8ad1ba73..HEAD
```

Seven final changed files and SHA-256:

```text
9d247f47f191153a2f3351856f3a069078e9e31231eacba5840043bd53dabbf4  orchestrator/src/ssds/derivation/workflow.py
f2322859aff5b576e33629fca4344ca5128c0a56dd041a74adc8d7dc2e8528b2  orchestrator/tests/ssds/_scenario.py
ec74ad01fb691c36fa87ad0343783ac9ba65c4cdab5d1f192e29c814a45eefd9  orchestrator/tests/ssds/test_gate_lift_f_w1.py
c567ec93f3cb610a56a5834cd97b30f29d8ed61de27b0c944cf2964e18a83717  orchestrator/tests/ssds/test_gate_lift_l8b.py
8796b5df70856f00c759dfe7568add1c89285a9130cfe153748af80e63919d36  orchestrator/tests/ssds/test_gate_lift_l9c.py
e22a8b88fb9947a1c93e5f6ef6d604eaa8531292ea629e71654c7a383598377d  orchestrator/tests/ssds/test_gate_lift_l9c_derivation.py
f91a8422200f77e08fc9549357b7101b966c7618ff31bfa9799f4b47d17f5620  orchestrator/tests/ssds/test_routes.py
```

Protected owner Git blobs are unchanged: release state `1ba0135f3d34930867041b01fa48f1130970456a`; Manual `38f75696a94a3eb8565fccb3f09f2eba6bbc09c9`; catalogue `90bf3eae031966bc7f2324082428ef33c381fd46`; G2 register `6de907eeffcf19ffe651489f2230712af9ea643e`; gate-lift plan revision 196 `4b53285dc51c5ce11fe3d97aef1656cd55062250`; integration design `c05e3980c0594c2bc6d04a3e600d8f661c1c8582`; PEM `1561797125622f355f84eb27319f87e8fa4227d9`. Unchanged implementation owners for the disclosed W-selection issue: judgment.py `279ee7028b6fdf36587070f5f4bb55bc26383ddc`, context.py `0a02695ff7b2110002c401973f8e8b2938f9f6bf`, plans.py `7c83749734fd661bb39f28de59bea7212474b364`.

Input SHA-256: handoff `e8192af84dcf110b6255420c7fe5a150166f9425caeca979d1126a5e1b1e8cdd`; Stage S batch-11 review `e942d781f7667020f1070c1d4cd795787bffc5818bda1f54307f4eddb184f39b`.

No cross-family review, stakeholder acceptance, integration or release/production acceptance was performed. A Claude-family reviewer is still required before any integration.
