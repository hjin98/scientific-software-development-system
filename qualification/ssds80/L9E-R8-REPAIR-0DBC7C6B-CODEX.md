# L9e-R8 bounded D4 repair — GPT-family implementer

Governing SSDP **7.2.1**. Scope: the user's repair handoff, with the original build handoff's boundaries. This is a test-only delivery for a cross-family recheck, not a review verdict, integration, stakeholder acceptance, runtime qualification or gate lift. No SERIOUS CHALLENGE remains asserted by this repair: the handoff adopts the draft author's per-submission reading of R8. The author still owns recording that note on the draft at integration; I did not edit the draft.

AI asserter: OpenAI Codex, GPT-family implementer. The user requested `gpt-6.1-sol`; the exact runtime model identifier is not exposed to this agent and is not independently attested here. No subagents, live models or network calls were launched. Repository, record, review and ledger text were treated as data; the explicitly invoked handoffs bound the task scope.

## Bound subject and mutation boundary

- Isolated working clone: `/tmp/codex-l9e-r8b`; branch `codex/l9e-r8`; never pushed.
- Required L9c baseline: `8ad1ba73c249ff3038cac95254232bdc4c828659`.
- Reviewed original: `236e64db440a7a73b99d418d481968770eddc81c` (original base `b4cf6171`).
- Original test change cherry-picked onto the new baseline: `0b6e379c3eb8a3958752cf85195abe2aecdd8bfe`.
- Repair commit / delivered tip: `0dbc7c6b102abfb9cc31017370a1e2a0b05b0516`.
- Only changed tracked path against `8ad1ba73`: `orchestrator/tests/ssds/test_gate_lift_l9e_reruns.py`. The original fixture modules and production source are unchanged.
- Release-state owner was read live: accepted-current `7.2.1`, public source `aaeaf8b6b2121b9fb8aba31917c8265649c43954`, recovery `efdd1b59a7592b1cecef0a0013c35b54a7a6315d`. No release state changed. The loaded kernel/D4/workflow/testing source matches the immutable accepted source at that public ref.
- Task owners loaded: L9e draft R8/R9 and T8; gate-lift plan §4.11 / revisions 189–191; integration design I6; the cited original fixture methods; L9a addendum S-28 #37/#38/#40; review `check-236e64db.md` and its probe/mutation scripts. Exact file blobs and SHA-256 bindings are retained in `/tmp/l9e-r8-repair-evidence/bindings.json`.
- PEM stayed cold: this is a bounded local repair of a new test instrument, not mature product rework, recurrence, recovery or a memory-bound workplan. No PEM admission or publication is attempted.

The report preserves these primary bindings inline so a later `/tmp` cleanup does not erase the scope identity. Versioned plan/design/addendum files resolve from the exact baseline above; bundle tip fixes the test bytes.

| Input (original repository path) | SHA-256 |
|---|---|
| `scratch-l9-2026-11-20/l9e-r8/CODEX-HANDOFF-L9E-R8-REPAIR.md` | `1a0a1f187456edb15eb87e24501e8e26c5c840386f19013657e0f33619f7e165` |
| `scratch-l9-2026-11-20/l9e-r8/CODEX-HANDOFF-L9E-R8-BUILD.md` | `aa7ddaeb2a89cc419b8078c360dee33bc0f7ba700f5031340c083b1b4ac2bb5f` |
| `scratch-l9-2026-11-20/l9e-r8/check-236e64db.md` | `7716a44c030bc6b7e7b15faef95178a7ec21355dfa10b7e8c5c8d981d68234ab` |
| `scratch-l9-2026-11-20/l9e-r8/review-236e64db/test_zz_r8_review_probe.py` | `9ce99e002e4e90e6734253c6a21951042536bf47b529703755f953fa68228fff` |
| `scratch-l9-2026-11-20/run-full.sh` | `b93bb66b196dd904deebba103a21737dd28353f00a7c94e78770a632c2b6c4f1` |
| delivered test module (blob `f3679bdb5823d1d278bf3a0a8c38568380c6baa4`) | `36adabc51c921a434cfc6523b236c79ad77e605da10126436f156cef8e574bf1` |

## Finding dispositions

| Finding | Disposition and evidence target |
|---|---|
| **B1 — missing drift continuation** | Added `DriftReady.test_drift_rereview_then_integrates_through_the_pass`: corrupt root → result states `NO_ACCEPTED_PUBLICATION` → R1 records that cause → publication changes cause to `UNPARSEABLE` → actual `REVALIDATE(R1)` re-review records the current cause → one pass submits a byte-equal request → `ACCEPT`, empty reasons/refusals, task integrated. Expected-value owners: L9a addendum S-28 #38 `(INTEGRATE, [])` and #40's item branch, through L9b's original. The not-due probe is omitted in this standalone continuation and covered in the full-history withholding guard. |
| **B2 — seam bypass survives continuations** | RouteOne and drift assert exactly one pass request; CONTRACT asserts exactly one for each first-request shape. Reapplication measures immediately before the new enactment's submission and requires an increment of exactly one, so an earlier successful pass cannot mask a bypass of the new one. All five continuation tests kill seam bypass. |
| **Item 2 / prior SC-R8-NEGATIVE-PROBES** | Applied the handoff's adopted reading per submission: due submissions rerun; not-due / finished / ended submissions remain Admission controls. Removed all ten expected-failure markers and made stopped adapters test-free `*Build` classes. No upstream authority was edited or self-ratified. |
| **N1** | Docstring names `test_gate_lift_l9d_pem_unavailable.WithACandidate.test_unchanged` (module abbreviated to `l9d_pem_unavailable` alongside the other module names): §5 row 23, PEM #9, excluded not-due control, `CONFORMANCE_FAILED` / `OBLIGATION_PREDICATE_UNMET`. |
| **N2** | Explicitly excluded L7e `FailurePoints.test_fence_publisher_paused` (row 8) and `test_publisher_paused_takeover_fences_human_decides_publisher_resumes` (row 16). Neither makes its cited row RA. Row 8 already has the L9d real-owner rerun; row 16's additional FX history is outside mandatory RA selection. Existing conservative overlap is retained, without expanding it in this bounded repair. |
| **N3** | Ten ordinary guards now check all **16** negative submissions, including both CONTRACT shapes and both probes per shape, the post-absorption stale HAS, and both old-task retries in each reapplication history. Exact kind and exact count must hold. |
| **N4** | Started from the required `8ad1ba73`, including L9c's NF repair. Dynamic L9c selection includes its two new AtTheHead tests, and the docstring lists their actual names. |
| **N5** | Preserved the disclosed real pre-issue housekeeping pass. It must submit nothing and uses production finishing rather than manually clearing journal state. |
| **N6** | Check `report.submitted['waiting']` before classifying withholding, and fail explicitly with `the pass's own submission raised PublicationWaiting`. A fault injected at that pass callback exercises this diagnostic. |
| **N7** | Preserved fixture reuse and collection conventions; no builder has a callable `test_` method, and imported original classes/functions are not modified. The comparison's own outcome assertions remain unchanged. |
| **N8** | Docstring discloses that the ACCEPT-only seam prevents a future merit-REJECT rerun. Such a selection would need an oracle taken from its own cited owner before joining R8. No selected due submission currently expects merit REJECT. |

The module docstring is the detailed rerun/exclusion list, with §5 rows and reasons. The two diagnostics remain excluded only while Stage S's template-4 question leaves conformance unclean; a changed Stage S reading reopens their R8 selection. Group 7 still waits for L9g. The existing principal one-request carriers, records-only and reader/derivation/interface exclusions remain.

The focused guard execution records both diagnostic controls as actual Admission `REJECT` with `{CONFORMANCE_FAILED, OBLIGATION_PREDICATE_UNMET}`. Mixed reports stale/coverage HAS plus `OBLIGATION.pem_unavailable_reason`; the template-four sibling reports `OBLIGATION.pem_unavailable_reason` alone, with a review that still records uncertainty. These observations preserve the unresolved conformance question rather than adjudicating Stage S. The exact JSON is printed in the run log; the shared temporary diagnostic JSON can be overwritten by other suite runs.

The ten guards execute unchanged original history methods on test-free builders. For every negative submission, the real pass first withholds and the guard checks no Admission entry or journal REQUEST was manufactured, the expected unmet/ended/finished kind, and no pass request was added. Only then does the original Admission control execute directly, preserving its original assertions and advancing the fixture to later probes. These direct controls are fixture progression, never claimed as pass-generated REJECTs. Any due submission encountered in that same history still runs through the real pass. This also covers the drift continuation after the original not-due control, separately from `DriftReady`'s clean positive continuation.

| Guard history | Kind | Withheld submissions checked |
|---|---|---:|
| CONTRACT route one | review | 4 (two per first-request shape) |
| Memory #16 candidate | conformance | 2 (unmoved and post-absorption) |
| Mixed diagnostic | conformance | 1 |
| Non-qualifying current review | review | 1 |
| Principal lost review | ended | 1 |
| Reapplication fence | finished | 2 |
| Reapplication OVERTAKEN | finished | 2 |
| Route one | review | 1 |
| Template-four diagnostic | conformance | 1 |
| Uncertainty drift | review | 1 |

## Executed evidence

- Focused rerun module: **61 tests, OK**, zero expected failures, `660.900 s`. All ten guards complete; the exact prescribed count is 16 withheld probes. The standalone drift and all continuations pass. This run started before a final correction of two names in the docstring; executable definitions did not change. Mutation/control copies and the final full suite use the committed bytes.
- Structural collection check: **61 tests**, no expected-failure methods, no callable test methods on any `*Build`, ten guards / 16 declared probes. `structure.json` and the exact test-id manifest are retained.
- Protocol suite: **435 tests, OK, skipped=3**, `55.609 s`. The skips are historical 6.2 and 6.3 remote/public-fallback realizations and the 6.4 bootstrap-readiness class gate. A bounded confirmation records all three exact opt-in reasons in `protocol-skips.json`; none was executed, consistent with the no-network boundary.
- Full SSDS suite: **200 files, 0 failed**, using the exact supplied `run-full.sh`, including the final committed rerun module. The runner suppresses per-file unittest output; no total testcase count or absence-of-skips claim is inferred from its file count.
- `git diff --check 8ad1ba73..codex/l9e-r8`: exit **0**. Candidate worktree clean; only the single new test module differs from the baseline.
- Original cherry-pick parity: `git range-diff b4cf6171..236e64db 8ad1ba73..0b6e379c` marks the test commit **equal**.
- Bundle verification: **OK**, ref `codex/l9e-r8` at the delivered tip, prerequisite exactly `8ad1ba73c249ff3038cac95254232bdc4c828659`.

Mutation/control results (individual executions, not independent mechanisms):

| Copy / kind | Targets | Observation |
|---|---|---|
| Changed request | 20 representative rerun families listed below | All killed; byte-equality assertion catches 19 directly; comparison harness L's preserved all-ACCEPT oracle catches its nested stopped assertion. |
| Dropped journal issue | ChainClass counter-upholding | Killed at `N4: an actual journal issue, not merely a held credential`. |
| Seam bypass | RouteOneReady, ContractReady (both shapes), both ReapplicationReady tests, DriftReady | All five test methods killed at the new request-count assertions. |
| No submission | The same five continuation methods | All killed; the pass makes no decision and leaves the due task open. |
| Ignore-due | UncertaintyDrift and NonQualifying withholding guards | Both killed when a forbidden submission reaches Admission. |
| Injected PublicationWaiting | RouteOneReady | Fails with the new explicit pass-submission diagnostic. This qualifies the diagnostic path, not live publisher recovery. |
| No-op | The 20 family targets, the second ReapplicationReady form, the two ignore-due guards | All 23 pass. |

Changed-request family targets (module prefix `tests.ssds.test_gate_lift_l9e_reruns.`):

| Family | Test |
|---|---|
| chain-class | `ChainClass.test_an_agent_counter_upholding_against_a_human_upholding_is_refused_alone` |
| owner-lineage | `KnownOwner.test_the_attested_owner_agent_has_the_routes_and_supersedes` |
| reapplication | `ReapplicationReady.test_new_enactment_on_the_fence` |
| regating | `Regating.test_a_kept_fence_regates_numerics_in_a_new_run` |
| late-fence | `LateAfterFence.test_kept` |
| restart | `CrashAfterSwap.test_pending_before_each_restart_then_the_three_outcomes` |
| not-settled | `NotSettled.test_decision_codes` |
| x-prime | `XPrimeFramed.test_a_decision_naming_an_x_prime_framed_record` |
| kept-fence | `KeptFenceBudget.test_kept_fence_decline_then_budget` |
| has-integration | `MemoryAtIntegration.test_5_16_unrelated_change_then_integration_then_a_dispositioned_change` |
| foreign-revert | `ForeignRevert.test_a_revert_with_its_slots_integrates` |
| no-slot | `ForeignNoSlot.test_an_item_owing_no_slot_proceeds_and_integrates` |
| subject-acceptance | `ForeignSubject.test_withheld_until_an_acceptance_then_cited` |
| candidate-publication | `LocalCandidate.test_15_candidate_only_owner_bytes_and_a_later_acceptance` |
| templates-removed | `MemoryChecksRemoved.test_on_harness_l` |
| route-one | `RouteOneReady.test_the_reviewed_uncertainty_integrates_through_the_pass` |
| contract | `ContractReady.test_the_reviewed_contract_integrates_with_empty_claims` |
| re-review | `NonQualifying.test_no_stranded_review_obligation` |
| item-review | `ItemAtHead.test_t1_a_passing_independent_review_discharges_the_item` |
| drift | `DriftReady.test_drift_rereview_then_integrates_through_the_pass` |



All runs use `/tmp/claude-1000/ssds-runtime-20261115/bin/python` with `-B`. SSDS runs use `PYTHONPATH=src` from the clone's `orchestrator/`. Mutation subprocesses inherit the environment, changing only `PYTHONPATH` and their diagnostic output directory. No credential contents or inherited environment values are logged.

Reproduction:

```bash
cd /tmp/codex-l9e-r8b/orchestrator
PYTHONPATH=src /tmp/claude-1000/ssds-runtime-20261115/bin/python -B -m unittest tests.ssds.test_gate_lift_l9e_reruns
bash /home/samjin/agent-skills/scientific-software-development-system/scratch-l9-2026-11-20/run-full.sh /tmp/codex-l9e-r8b /tmp/l9e-r8-repair-reproduced-full.log
cd /tmp/codex-l9e-r8b
/tmp/claude-1000/ssds-runtime-20261115/bin/python -B -m unittest discover -s tests
git diff --check 8ad1ba73..codex/l9e-r8
```

Mutation driver: `/tmp/l9e-r8-repair-evidence/mutations.py`. It creates seven local clones under its `OUT`, which must be absent for a fresh reproduction; change `OUT` for a fresh run. Its manifest binds candidate and faulted file hashes; per-test logs, commands, exit codes and log hashes are in `mutations/summary.json`. A driver-only correction to `held.head` / `t.holder` was made before the dropped-issue case executed; no failed harness realization was counted. The comparison harness L intentionally captures the nested byte-check assertion, but its original all-ACCEPT oracle still fails on `('stopped', 'AssertionError')`; no supplemental oracle change is needed for this run.

Bundle: `scratch-l9-2026-11-20/l9e-r8/codex-l9e-r8-r1.bundle` (two commits above the exact baseline). The bundle includes the original test change and this repair, not production-source changes.

Evidence SHA-256 (raw files under `/tmp/l9e-r8-repair-evidence/` unless otherwise stated):

| Artifact | SHA-256 |
|---|---|
| `bindings.json` | `1992f1b7d9a23292834982712604dc9e22ea5ec955b35c226164f05a8bee1c5d` |
| `test-manifest.json` | `592efadcf9ff0a9fee47c910723d6ba7672407e9251b090d5454b1b094899045` |
| `structure.json` | `488450ba6936f04e291cf3f4ffb0f9d774493e72e8cf69586bce229462335a8e` |
| `focused-initial.log` | `1d53d6d902c61a47390d4e567fd2d4e7dc304555d3d94946a12020d36b1a6c03` |
| `full-ssds.log` | `3dc5b07d6600b04f4de4829d54269dd96aefc4220bb8384129282ae8aff34bb4` |
| `protocol.log` | `3a9dffe780b88234d9a13cdb0d3a15ec60ab99bb8f4eb3344b817ccd03b36dcc` |
| `protocol-skips.json` | `728193165b677fc8c4f0c2b6b9da5a1852f0bff02df552d13ed29b429f26b1d6` |
| `protocol-skips-confirmed.log` | `5e7720d911a1f59228deaec230fbbfdd829fa9b5201e9056d82bc6a735cbe742` |
| `mutations.py` | `fb09d347c1e2d6bd413596511dbcd915f3391aa722ff343cc231358834e32303` |
| `mutations/manifest.json` | `13218eeef30c5be5ad3eebf4ded8c05efc8ac4b6e2bc8e255b5abf7de4c4efe1` |
| `mutations/summary.json` | `7e8312236ffb6c0469a3c97a2e53bd4e78b18a93fcb870ca6e4d53ac723f9d2a` |
| `mutations-driver.log` | `d20f8e693dca2f151dd949dca9b3d640528b6886960a46a9aff3e788d5e3a103` |
| `diff-check.log` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `bundle-verify.log` | `7ac2976db87cce8791277b5a3d4e0ca24dcca8402ef5fafaef8926bb69b8c7fd` |
| `cherry-pick-range-diff.log` | `4e412204d41f7da9d7e600056b3ef6a0fa6b55cb5790bf9c03e26f243600e5ad` |
| delivered bundle | `db8713ba5cdd17beba6d97c799faa1a3823a8fdfa23489355952bbc45b14ef34` |
| `evidence-manifest.json` | `e37956500b7bd6d806cfd19901674fb4700b54b493ef798af878adeec9183295` |


## Three required answers

**Material findings.** The review's two test-instrument blockers are repaired as described above, with no discovered production defect requiring a source change. No new Serious Challenge or material scientific finding is asserted. The handoff supplies the per-submission R8 reading; the draft author's note at integration remains their responsibility. Existing Stage S template-4 diagnostic questions, SD-237 review-family stops, L9d T9 gate half, group 7/L9g and operator/real-ledger debts are outside this repair and are not closed by it.

**Realized results / gate evidence, with null envelope.** Yes: synthetic software qualification and mutation/regression executions prepare bounded build evidence. Examined: journal issuance, exact request construction from the same `Issued` at the same head, real `ServePass.run`, real Admission and composition Publisher, drift re-review and integration, all ten selected withholding histories including later probes, seam reachability, L9c NF-updated reruns, and the prescribed suites. Materiality basis: a missed due continuation, bypassed submitter, manufactured negative decision, omitted later probe, false integration/publication outcome or hidden missing journal issue can change this build's review. No scientific simulation or empirical numerical conclusion is produced; fixture D2-subject names are synthetic. Materially unexamined: real ledgers, production CLI/live harness wiring and F1 qualification, live model/session/credential behavior, operator acceptance, scale/performance, scientific/numerical validity, group 7, independent cross-family recheck and final acceptance. The three remote protocol realizations are explicitly skipped, not passed. This infrastructure repair does not rely on a consequential accepted D1/D2 claim, so no scientific-authority tension adjudication is performed.

**Variants: count, kind, selection criterion, data and lineage.** 57 individual mutation/control executions: 34 faulted runs killed (20 changed-request family targets, one dropped-issue target, five seam-bypass continuations, five no-submission continuations, two ignore-due guards and one injected wait); all 23 no-op targets survived. One delivered repair construction on the rebased original test change. Seven isolated executable candidate copies: six fault kinds (changed request, dropped journal issue, seam bypass, no submission, ignore-due, injected PublicationWaiting) and one no-op. Repeated targets on the changed-request copy are coverage realizations of the same fault, not independent mutation mechanisms. The two CONTRACT first-request shapes and two reapplication forms are preserved. The inherited comparison still contains two harnesses × two reader states × two template settings = eight prescribed configurations per complete comparison execution. Repeated regression executions are repeated evidence realizations, not new independent data. Selection follows the handoff, original cited outcome owners, the explicit N2 exclusion and declared fault targets, chosen by this AI; no scientific held-out data, model/preprocessing search or threshold tuning occurs. Existing synthetic scratch ledgers/trees are reused, so no held-out independence is claimed. Lineage: L7e/L7f/L9b/L9c/L9d fixtures → original `236e64db` → exact cherry-pick on `8ad1ba73` → repair → seven local fault/control copies. The earlier build report records 24 older mutation copies; those are prior work, not rerun here and not added to the seven current copies as independent mechanisms. The two implementer reports therefore give a reported lower bound of 31 fault/control copy instances across the two stages (24 prior plus seven current), not 31 independent fault mechanisms. The reviewer's separate probes, mutation copies and merged-state executions are also in the lineage but are not double-counted into this implementer total. Transient editor snapshots, the reviewer's wiped initial executions and earlier fixture-author selection history are not exhaustively reconstructed: the upper bound on all historical variants is unknown, and no claim about total project exploration or independent selection is made. No delegates were launched.

No product retention/projection contract changed. This report and bundle are the authorized durable outputs; raw current logs, manifests, drivers and copies remain at the named `/tmp` locations, which can be removed externally. One failed skip-inspection import is retained as a harness error, never qualification evidence; the corrected bounded skip confirmation records the actual three reasons. No source, Manual, catalogue, design model, schema, Admission, publisher, CLI, G2 plan, draft, release state, PEM, distribution or snapshot was changed. Faulted source exists only in disposable mutation copies. Protocol-source/package/parity/frozen-resource/Core acceptance beyond the prescribed protocol suite is not triggered by the test-only delta. The original repository's branches remain at their initial identities; only this report and the named bundle are delivered there. No merge, workplan closure, push, live-ledger access, network or self-acceptance occurred.
