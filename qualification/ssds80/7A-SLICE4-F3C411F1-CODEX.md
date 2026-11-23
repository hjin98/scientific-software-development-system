# Phase G 7a slice 4 — bounded D4 implementation

## Serious Challenges and qualification limits

**No new SERIOUS CHALLENGE.** Inherited **SC-G2** and **SC-L9T1-1** remain with their existing owners. This work neither resolves the disputed legacy `P` nor qualifies an ex-UNGOVERNED cutover for G4. F-RUN on older systems remains disclosed and unchanged. This is fixture implementation evidence for the stipulated Claude-family Review, not integration, stakeholder acceptance, G2 exit, G4 approval or production qualification.

**Evidence is composite and commit-bound:** the full SSDS suite ran once at `5fb2da27` (214 modules, zero failed). A subsequently demonstrated discharge-claim defect received a narrow repair at final candidate `f3c411f1`; all seven affected cutover modules (69 tests) and the prescribed mutant set were rerun on that final tree. **A full-suite run on the final commit is not claimed.** The precise reuse boundary and final evidence are below.

**Ordinary gate production remains staged out.** Normal Admission still refuses the earlier-gate control with `SCHEMA_UNSUPPORTED`. T9 checks ordinary gate readiness through the real Workflow and earlier-run gate ineligibility through a labeled post-authentication derivation diagnostic. It does not claim an admitted positive gate trajectory or seed a gate discharge. Native revising-review results, prospective acceptances, and a non-gated native acceptance task claiming its own discharge do complete through real signed Admission.

Implementer: this Codex GPT-family session, without sub-agents. The user-assigned exact model label `gpt-6.1-sol` is not exposed/certifiable in this session and **is not claimed**. This is a process/provenance limitation, not independent Review; Claude-family Review remains pending.

## Identity, authority and custody

- Governing protocol: **SSDP 7.2.1**, explicitly bound by the task/handoff. Scope: SSDS 8.0 G2 Phase G part 7a, **slice 4 / T9 and T13**.
- Clone: `/tmp/codex-7a-s4`; branch: `codex/7a-slice4`; baseline: `ab35fcea92fe478c89fbbf5097ca12f164d49050`.
- Final candidate: **`f3c411f1d73b1c5ea17e17224be4f111378ae91f`**, two commits above that baseline; clean worktree.
- [Source bindings](evidence/source-bindings.json) bind the handoff, accepted detailing, Manual, catalogue, both governing plans, revision-11 register, stakeholder record, release-state/version owner, and all named 7A/G2R11 build records. The revision-206 prerequisite merge `06f16a5c`, revision-11 repair `f002b6f9`, and 7a follow-up `33b4a5a5` were verified ancestors. Release identity came from `PROTOCOL-RELEASE-STATE.yaml`, not a branch/version-name inference.
- [Bundle](codex-7a-slice4.bundle), range `ab35fcea..codex/7a-slice4`, was created immediately after **each** commit and verified. Final SHA-256: `bd51d3d350a03fb3998f980cf4d837a859c9742b74985be54c837bfd4311e52f`.
- [Final custody receipt](evidence/final-custody.json) binds the candidate, report, bundle and evidence hashes. [Git log](evidence/git-log.txt), [diff statistics](evidence/final-stat.txt), [bundle verification](evidence/bundle-verify.log), and [state checks](evidence/final-state-checks.json) provide the corresponding mechanical records.
- No push or network operation was performed. Development used temporary fixture homes/content. Original-repository writes were confined to this authorized scratch folder. No Manual, catalogue, workplan/plan/draft, model, PEM, release-state, protocol source, distribution or snapshot was changed. `admit_lifecycle` is textually unchanged from the baseline; the concurrent F-GR29 owner was left alone.
- Project PEM stayed cold under the detailing's explicit bounded-new-feature classification; no accepted PEM entry or promotion is relied on.

| Commit | Work |
|---|---|
| `5fb2da275c0e4af17e8c71f9246fc0a71126540f` | Explicit cutover-frame workflow consumers, normal task validation/conformance, T9/T13 fixtures and tests |
| `f3c411f1d73b1c5ea17e17224be4f111378ae91f` | Preserve the trial's frame when its answer removes its obligation; add the real claimed-discharge regression |

## Implementation and D4 choices

1. **Use the existing frame owner, explicitly.** `derivation/workflow.py:cutover_workflow` returns the real pending `/4` cutover Workflow using the existing frame/Support construction. It requires an admitted cutover of the enactment, no integration, and an existing frame. `dispatcher/schedule.py:ready` and `brief_for` accept an explicit `frame` keyword and consume that Workflow. This avoids projecting prospective obligations into admitted state, fabricating obligation lists, changing default scheduling, or introducing a store/registry. Owners: 7a-R5/R6/R7, Manual §7.5/§26.1.

2. **Resolve task context at real prefixes.** `Workflow.task_workflow` uses the task-bound records' single declared transformation and requires the obligation to exist in that cutover frame at the envelope's issue prefix. It cannot borrow a later cutover record. `admission/engine.py` supplies that context to the normal base authorization/reference and request legality paths; `admission/legality.py` uses it for current/trial workflow checks. Cryptographic authentication, target checks, current derivation, qualification, independence, counting and refusal ownership remain the normal ones. Owners: R6's admission-time table, R7, Manual §8.3.

3. **Preserve the context after an answer.** The first implementation also required the obligation to be currently derived when selecting its context. A valid acceptance can remove `ACCEPT` in its trial, making its own claimed discharge fall back to the legacy admitted state and fail `OBLIGATION_PREDICATE_UNMET`. The actual signed probe and regression demonstrated this. The final repair removes that current-presence requirement from the context resolver; authorization and legality still check current derivation separately, and the issue-prefix check remains. Owners: Manual §7.5, §8.3 step 7, catalogue §10.4. This is a coherent-parent D4 repair, not a new rule. See [before](evidence/frame-claim-before.log), [after](evidence/frame-claim-after.log), [probe](evidence/probe-frame-claim.log), and [exact runtime repair diff](evidence/repair.diff).

4. **Recover the issued system contract historically.** `derivation/conformance.py:issued_obligation` can resolve the declared cutover frame at the verified issue position. A completed revising review disappears from derivation, but its result still owes that issued contract. The test checks the admitted result's actual bound contract and clean conformance. It neither changes an old record's named run nor invents a second result for its ended producing task. Owners: catalogue §10.2/§13.6/§14.1, R6.

5. **Reuse the revised owners.** `Briefing`, `Renderer`, `Runs`, `Support`, prospective tenure/preflight and `select_judge` needed no candidate changes: supplied the real frame, they already produce the required run, waiting state, slots, carried revocation, native version and eligibility. The cutover-specific revocation test executes revision 11's real `_review_revalidations`, `Briefing.carried`, selector and signed re-review completion. No parallel revalidation mechanism or permissive replacement Workflow was added. Rows 2(a)/3 remain the reviewed inherited owners; adverse row 2(b) remains stopped under its Manual precondition.

6. **Use the named test-local composition.** New `_cutover4_dispatch_fixture.py` composes real AdmissionHome/Admission, signed `/4` fixture genesis, local content/ancestry/parents, recorded observation, real qualification/readback, Journal, Dispatcher `ready → issuable → brief_for → issue`, issuer and signed request submission. It has no publisher and a test-local allow-list of required record kinds. The legacy plan/carrier preserves a legacy brief/envelope; exact AUTHOR assessments are supplied explicitly, not attributed to native rendering of that legacy brief. The default test domain is D2, with explicit D1/D3/D4 controls. Slots, gate configuration and the non-gated D3 claim case are agent-chosen **test inputs**, not product defaults or new accepted authority.

**No new obligation kind, cutover gate, persistent identity, registry or integration capability was introduced.** The signed lifecycle remains the cutover decision/attestation, and R8's non-merit integration/readback guard stays until 7b-i. Admitted mode and integer tenure remain unchanged.

### Inherited review disclosures

- **N3 / R1:** `/4`'s shared prospective-tenure classification for every tenure start remains intact, including promotions/restorations. The native-parity owner-property module was rerun. No old-system F-RUN repair was attempted.
- **N4:** the previous build's `/4` execution-context matrix remains a disclosed D4 choice; no matrix or adoption claim changed here.
- **N5:** bounded inspection of `cutover._accepted_item`, `Workflow.covered` and the `plans/items/workflow` predicate inventory found different questions: immutable bound-item acceptance before submission versus current item/Objective coverage. No speculative consolidation was made and no general uniqueness proof is claimed; the inherited possible-consolidation note remains discoverable in the bound review.
- **N6:** old-system guards and verdicts are preserved; no existing expected value was changed.
- **N7:** prior structural freeze/adoption/tenure controls remain, and their affected modules were rerun. No additional native unit-move permission was introduced.

## Tests by row and oracle owner

All new test docstrings name their owner. **Changed existing test expected values: none.** The only test files in this diff are new files.

| Row | Executed discriminator | Owner / result |
|---|---|---|
| T9 | Unchanged-tree D1/D2 AUTHOR result has an exact assessment before the record; later frame has the enactment run while the early result retains its old run; real early acceptance is refused `OBLIGATION_REVIEW_OPEN`; an actually issued later revising task/result counts, removes the revising obligation and makes acceptance/ordinary gates ready; prospective acceptance supplies preflight | Catalogue §10.2 admission-time naming, §19.5; 7a-R6 table; Manual §7.5/§7.6. Pass |
| T9 | Changed-revision AUTHOR exact complete slot names its enactment before and after the record and can count; legacy brief stays `LEGACY`/Core and the contract still owes `revision_assessments` | Catalogue §10.2/§13.5, R6. D1/D2 controls pass |
| T9 | Missing slot, empty unanswered slot, filled NONE, and a non-standing exact in-run result do not count; review remains owed and acceptance/gates wait. Missing/empty/NONE controls complete a later real revising task. The malformed partial-object exploratory input was rejected by schema and was corrected to the schema-valid empty-slot control | §10.2, §14.3; SD-153 slot grammar. Pass; missing/empty/NONE matrix uses D2 fixtures, non-standing controls also run as D1 |
| T9 | A new producing task over identical bytes has a different enactment/run and cannot borrow the first task's assessment; D3 AUTHOR and D4 MIGRATE have native acceptance but no D1/D2 revising-review obligation | §7.6/§10.2, SD-26, §19.5. Pass |
| T9 | Earlier-run ordinary gate is ineligible despite unchanged triple | §10.2 / real `Support.eligible_gate_decisions`. Normal producer refusal is recorded; subsequent gate insertion is explicitly a post-authentication derivation diagnostic, not an Admission pass or seeded readiness proof |
| T13 | Two separately read signed histories/homes with the same prefix/content/recorded observation; contradictory, empty and actually unreadable journal surfaces; checkpoints discarded, resumed before/at the cutover, and resumed after result/acceptance | Manual §26.1, PG 362af9f N6, R6. Equal normalized obligation IDs/kinds/targets/parameters/holders/plans, readiness, discharges, runs/counting and reference/authentication verdicts. Pass |
| T13 | Actual native revising task uses real scheduling/brief/issue path and normal signed Admission; brief/envelope pin `/4`; result resolves its issued system contract; human prospective acceptance completes | R6/R7, catalogue §10.2/§13.6. Pass |
| T13 | A journal-only identity cannot satisfy a record reference; an early guessed revising envelope is refused before the record and remains refused after it | §26.1, Admission step 2, R6 issue/admission-time boundary. `REF_RECORD` / `AUTH_ENVELOPE` controls pass |
| T9/T13 assembly | Passing transformation review revoked through Admission; the cutover frame derives the revision-11 recovery, carries challenge/upholding, selects an eligible judge and admits a completing signed re-review | Revision 11 rows 1/3, SD-241/244/245. Pass |
| T13 request closure | A real non-gated D3 acceptance task claims its discharge, disappears from derivation, yet its trial keeps the correct frame and Admission accepts both verdict and result | Manual §7.5, §8.3 step 7, catalogue §10.4. Reproduced failure at `5fb2da27`, passes after final repair |

The supplied path qualifies these explicit scratch APIs. It does not qualify automatic frame selection by the default CLI/`serve`, frame-aware `open(task)`/read transports, scientific task execution, or the 7b integrating consumer.

## Mutants

[Driver](evidence/run-mutants.py) creates a separate copy for every mutant/control and inherits `os.environ`, overriding only `PYTHONPATH=src`. Runs are serial and never overlap a full suite. [Final metadata](evidence/mutants.json) records each copy, exact patch, test and sampled load; [driver result](evidence/mutants-driver.log) records exits.

| Variant | Final result / discriminator |
|---|---|
| No-op | 19 tests pass in the isolated final-tree copy |
| Name the early result's run at the later head | Killed by the unchanged-tree admission-time run assertion |
| Accept a revising task issued before the lifecycle | Killed by the real early-envelope rejection trajectory |
| Let a journal-only identity satisfy step-2 references | Killed by the required `REF_RECORD` assertion (the broken path instead reaches `STALE_BASIS`) |
| Render native `/4` brief as `/3` | Killed by the actual rendered version pin assertion |
| Bypass revision-11 recovery in a cutover frame | Killed by the explicit required-recovery assertion |

Earlier batches are retained under `evidence/mutants-attempt1/`, `mutants-before-early-acceptance-assertion/`, and `mutants-5fb2da27/`. In the first batch the last mutant caused an unpacking error; its oracle was strengthened to an explicit semantic assertion and rerun. This error is not counted as the final assertion-based kill. No survivor was hidden and no production expectation was weakened.

## Evidence, applicability and reproduction

| Check | Executed result and receipt |
|---|---|
| Full SSDS suite, **once at `5fb2da27`** | **214 modules, 0 failed**; [full log](evidence/full-ssds-5fb2da27.log). Module set matches the [discovery inventory](evidence/suite-inventory.json): 4,135 cases and three expected-failure markers (discovery metadata, not an independently captured runtime tally) |
| Final complete affected cutover regression | **69 tests pass** across all seven cutover modules: [derived/replay: 19](evidence/final-derived-replay.log), [admission/frames: 33](evidence/final-admission-frames.log), [activation/tenure/schema: 17](evidence/final-activation-tenure-schema.log) |
| Final isolated no-op + five required mutants | **19 tests pass; 5/5 killed by assertions**; metadata/individual logs above |
| Protocol suite | **435 tests run, 3 skipped; no failures**; [log](evidence/protocol.log). Skips are opt-in remote public-fallback checks for historical 6.2/6.3/6.4, not silently reported passes; no network run was enabled |
| Design models | `run_models.py --seeds`: **OK, seeds OK**; [log](evidence/models.log). Includes 21 S5 modules / 753 case rows plus the runner's other configured readings/cases. Settled/proposed/provisional targets match and required alternative-reading refutations are reproduced; intentional misses in refuted readings are not product failures or ratification |
| Final architecture fitness | **21 tests pass**; [log](evidence/fitness-final.log) |
| Final frozen snapshots | Current snapshot matches canonical source and historical snapshots remain coherent; [log](evidence/snapshot-final.log) |
| Whitespace, scope and custody | Range `git diff --check ab35fcea..HEAD` exits 0; canonical bindings and `admit_lifecycle` unchanged; clean final branch; bundle verifies. Receipts linked above |

**Why the full run is not repeated after the final repair:** the [runtime diff](evidence/repair.diff) changes only `Workflow.task_workflow`'s current-presence condition, plus explanatory comments. The existing `cutover_workflow` guard is identical: non-`/4`, absent cutover, integrated or nonexistent-frame cases cannot enter the changed branch. All other runtime Python files are byte-identical to the full-tested tree. The affected surface is the `/4` pending-cutover request/trial context after an answer removes an obligation; every cutover module, its actual claimed-discharge regression, and all prescribed counterfactuals were rerun. [Final source/scope inventory](evidence/final-scope-inventory.json) records the mechanical constancy and final discovery count (214 modules / 4,136 cases); the impact/exclusion reasoning here is the implementer's bounded semantic argument, not a machine proof or a full final-commit suite receipt. This preserves the handoff's single full-run instruction while closing the final affected regression.

Commands used the stipulated interpreter `/tmp/claude-1000/ssds-runtime-20261115/bin/python`, `-B`, `PYTHONPATH=src`, cwd clone `orchestrator/`. The full command was `SSDS_JOBS=3 bash /home/samjin/agent-skills/scientific-software-development-system/scratch-l9-2026-11-20/run-full-jobs.sh /tmp/codex-7a-s4 <absolute log>`; the runner is hash-bound in [runner-sha256.txt](evidence/runner-sha256.txt). Protocol tests used `-B -m unittest discover -s tests -v` from the clone root. Models used `/home/samjin/miniconda3/bin/python -B -I run_models.py --seeds` from `qualification/ssds80/models`. Final fitness used `tests.test_layout_and_fitness`; snapshot check used `scripts/generate_protocol_snapshot.py --check`.

Load was read before heavy runs; at most three test jobs were active, sampled loads stayed below 24, and no mutants ran beside the full suite. Early fixture/schema errors, an incorrect-cwd invocation ([log](evidence/wrong-cwd-focused.log)), and the later claim failure are development diagnostics, not passes. Initial staged checks remain in the evidence directory; final logs above supersede their affected claims.

## Required findings, null envelope and variants answers

**Material findings:** repaired D4 gaps were admitted-only task consumers, lost historical system-contract resolution after a counting result, possible reuse of an envelope issued before the cutover, and loss of trial context for a claimed discharge. The inherited staged gate producer, older-system F-RUN, N4-N7 and the named Serious Challenges remain disclosed. No material scientific finding was produced or inferred.

**Realized results / gate evidence and null envelope:** this work prepares bounded technical gate/Review evidence. Examined: synthetic signed `/4` histories, exact record/target/binding/run semantics, prospective acceptance, normal Admission refusals/completions, revision-11 recovery, checkpoint/journal independence and regression/counterfactual outcomes. Materiality was whether a cutover-frame task can be correctly derived, issued, authenticated, counted and answered without changing admitted governance or bypassing existing owners. Materially unexamined: real scientific or numerical results, actual legacy-work completeness, production/live shadow ledgers, G4/project approval, 7b integration/rollback/fencing, large-scale concurrency/crash/cost qualification, live public fallback, and the broader transport/CLI paths noted above. D1/D2 here are synthetic domain labels, not a consequential judgment relying on scientific/numerical authority content. Fixture ledgers are temporary and cleaned by the fixtures: retained code/logs/bundle reproduce their semantics, but no archival custody of each exact generated signed ledger is claimed. No product retention/projection policy changed.

**Variants:** one baseline diagnostic, at least four successive executed build states, and five distinct intentional mutant code variants give a known local lower bound of **10 executable code variants**; repeated mutant batches and no-op reruns are not counted again as different production variants. Transient fixture edits were not all preserved as immutable snapshots, so this is not an exhaustive count of every intermediate input/program state. Selection criterion was conformance to the pre-existing T9/T13 owners and closure of concrete defects, not a performance/statistical score. The claimed-discharge case and explicit mutation assertion were added after their observed failures and are not presented as pre-specified tests. Data were synthetic fixture trees, policies, signed records and deterministic expected relations; fixtures were repeatedly reused, with no held-out-data claim. The unchanged model runner exercised all its configured readings/seeds; no favorable subset was selected or model amended. Earlier project/agent search history is not reconstructed, and no aggregate success-rate or whole-project variant-count claim is made. No delegates were launched.

## Work deliberately left with its owners

No 7b-i integration/mode/tenure fold or conditions 1-6 implementation; no unit cutover, rollback, re-cutover/fencing, baseline process invention, real-ledger activation, `/4` collection factory/CLI widening, new publisher, new kind/gate/store/registry, adverse revision-11 row 2(b), Manual/catalogue/plan/PEM/release mutation, protocol release/documentation closeout, or independent Claude Review. R8 stays in force and these 7a fixture receipts remain bound to this implementation stage; they are not asserted replay-stable across 7b-i's replacement fold. Integration and acceptance remain unauthorized by this report.
