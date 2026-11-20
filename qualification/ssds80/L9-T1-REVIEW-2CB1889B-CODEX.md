# SERIOUS CHALLENGES

## SC-L9T1-1 — T1 is a Manual adequacy challenge, not merely later wording

**Severity: high, authority/acceptance blocker for the affected cutover scope. Earliest owner: Manual D3, §19.1/§19.5 composed with §31.1 G4.**

Locations at the reviewed candidate: `orchestrator/docs/ssds-8.0-architecture.md:1228`, `:1256`, `:1850`; the new disposition is `qualification/ssds80/GATE-LIFT-STAGE-S-ROUND-SSDS-8.0.md:1221` and `:1692` (also the draft questions' final T1 list).

Concrete trajectory: take a Case C subject initially `UNGOVERNED`; supply §19.5's six cutover conditions; attempt to qualify its move to `NATIVE`. G4 requires demonstrated §19.7 rollback **per subject**, but §19.1 explicitly gives this subject no rollback. Demonstrating another subject's rollback cannot meet that requirement. Thus this deployment branch cannot satisfy the composed acceptance contract as written. This is a credible adequacy/unrealizability challenge even if the owner ultimately confirms that permanent exclusion from G4 is intentional.

The draft itself identifies this consequence. Being on a fixture ledger explains why no production cutover is happening; it does not lower an accepted-authority challenge to a non-precondition “tension.” The earlier same-family recheck's contrary classification is not adopted here. Raise T1 to the Manual owner now, keep the existing text as baseline, and explicitly bound which dependent design/qualification claims remain provisional. Independent shadow work can continue; this finding does **not** require implementing rollback or adjudicating C53-C58 in this review. Any continuation override must come from the proper owner. T2, by contrast, is conditional on the proposed baseline reading and is not independently proved to violate a G4 requirement for a genesis-native subject.

## SC-L9f-1 — confirmed, still open under SD-225

**Severity: high for the challenged design; earliest owner: accepted G2 S-10 template 5 and the gate-lift plan's L2e reading, not Manual §16.11(g).** Locations: round record `:1543`; `workplans/active/SSDS-8.0-G2-GATE-LIFT-PLAN.md:7131`.

I independently reran the supplied three-scenario probe on pre-repair source `1b4f00de` and the frozen candidate. On the baseline, the passing review accepted `NO_ACCEPTED_PUBLICATION`, publication changed the cause to `UNPARSEABLE`, and integration returned `ACCEPT ()`. On the candidate it returned `REJECT ('OBLIGATION_PREDICATE_UNMET',)`. The no-drift and drift-to-absent controls returned `ACCEPT ()` on both sources. This supports the reported challenge and the bounded refusal repair. It does not close the register amendment; SD-225 expressly leaves that open. Findings B2, B3 and B5 below qualify the proposed mechanism/evidence and interim closeout.

# Verdict: NO-PASS

The combined first tranche is not ready for an unqualified review pass or for presenting C53-C58 as a fully checked batch. The four original L9b repairs are grounded in owner text and their focused checks discriminate the baseline. The principal-candidate drift repair also closes the demonstrated strand. However, two new model defects, one unsupported “settled” expectation, the interim's omitted required review item, and the stale C58 lifecycle description remain. T1 also needs correct authority routing.

This is a bounded technical review, not stakeholder acceptance, integration authorization, G3/G4 qualification, or permission to lift F1. No implementation, plan, record, ledger, branch, commit, or release state was changed in the original repository. Only this requested report is delivered there.

# Review identity and binding

Reviewer: Codex, GPT family, engaged by the user as **gpt-6-astra**. The host's underlying model identifier was not separately attested by a tool. No subagents were launched. Claude authored the candidate and prior checks. This review independently reconstructed the listed owners, but shares the repository, author-supplied fixtures/probes, Python/Git toolchain and some historical framing; family separation is not proof of epistemic independence.

Governing SSDP: **7.2.1**, from the named handoff/workplan. I used the software-design role and the pinned SSDS falsification-review procedure. The mutable release-state owner reports accepted/public source `aaeaf8b6b2121b9fb8aba31917c8265649c43954` and recovery `efdd1b59a7592b1cecef0a0013c35b54a7a6315d`; its coherence check passed. Those identities do not ratify SSDS 8.0.

The isolated clone is `/tmp/codex-l9-t1-review`, detached at the bundle tip. Scope is the requested `50a8b284..2cb1889b`, including revisions 179-181, SD-224/225, L9b revision 3, batch 10 and L9a's index/triage.

| Subject | Exact Git identity |
|---|---|
| Review baseline | `50a8b28493d4d2807554d90d8f900c969e9cd6a1` |
| Bundle prerequisite / original repository HEAD | `1232260eb28509d137ff148ef0db59d4a569387f` |
| Pre-L9b source used for discrimination | `1b4f00de1bf129e8d9b44ca50a81b403ce87f9d8` |
| Frozen candidate | `2cb1889b662162aee2c0fbde2c6086e43f5442a4` |
| Candidate tree | `686d15d5cdeb609ebca9a30172fa6d19297e7610` |
| Gate-lift plan blob | `de72f9ccdff2e2d10a6e8fe0b5a49d57d0c9f266` |
| Manual blob | `38f75696a94a3eb8565fccb3f09f2eba6bbc09c9` |
| Catalogue blob | `90bf3eae031966bc7f2324082428ef33c381fd46` |
| G2 shadow workplan/register blob | `ff133c5dbc51d7e2df50b0e4f03f95b164387c29` |
| Stakeholder-record blob | `68db9d8f1ca980458c4e0fe144f4dba62e64c18c` |
| Stage S round blob | `72c7935a430667e67b9f2d155330605ea1ac0b70` |
| L9b repair record blob | `86e0fd54b0fa3904ab7342d27af4e17c79827a76` |
| L9a index blob | `748596387699b04ad2150207df96f5303ca571e3` |
| Cutover model / case blobs | `e390c61b3a6dc288204c15099606e0a105758df8` / `22aabd63469df40834adbab8ffd4107b66e12691` |

SHA-256 of untracked inputs in the original repository:

| Input | SHA-256 |
|---|---|
| `CODEX-HANDOFF-L9-T1-REVIEW.md` | `3eba9b33f5a30840ff519313094c8c1ac9935a2a8fc5420fc9e6a8850ad13fb0` |
| `l9-t1-frozen.bundle` | `3753604bf736b3bc0d9d3466ebd7a4175bbbfed74f67f2bb3037da05c2688551` |
| `l9f/questions-draft.md` | `6bf23b42a9684a5274f4b8f8b7f9c8e990193f1aedee221137b175d24b4d46be` |
| `l9f/probes/probe_f_s28a.py` | `8c525a97c264a4ec764fb31989d9d1d3f272dd260cef704f863bb50733a01b96` |

# Findings

All line numbers below are candidate-relative unless explicitly identified as the external draft. Findings concern the reviewed candidate, not an instruction to modify it during this read-only task.

## B1 — The unit-rollback model drops the forbidden-origin condition

**Severity: medium, blocking design evidence. Earliest owner: S-25's D4 model/cases and its proposed register description.** Locations: `qualification/ssds80/models/cutover_gl.py:195`; `qualification/ssds80/models/cases_gl_cutover.py:175`; round record `:1347` (unit rollback described as into any legacy subject).

Manual §19.1 (`architecture.md:1228`) expressly says a unit that entered `NATIVE` from `UNGOVERNED` has no way back. Yet `unit_rollback(destination_mode, fields)` has no origin/history input and returns `ADMIT` whenever a well-formed rollback names the destination's legacy mode. The case `a_unit_rolls_back_into_any_legacy_subject` labels that expectation **settled**, without the origin precondition.

Two histories therefore collapse to the same model input: (A) a unit enters native governance from a legacy subject; (B) it enters from an ungoverned subject. Both later name `LEGACY(7.1.0)` and its baseline. The function returns `ADMIT` for both, whereas B must be refused. I executed the common projection and obtained `ADMIT`; the model's subject-origin control correctly returned `ENACTMENT_ROLLBACK`. This is not a demonstrated production rollback admission: production native transitions remain gated. It is an omitted settled invariant in the evidence intended to settle the next implementation.

Minimum closure: represent the relevant unit-origin fact, or explicitly delegate it to a named guard and compose that guard in the tested decision; add the prohibited-origin discriminator and retain the allowed-origin control. Qualify “any legacy subject” accordingly. No new Manual decision is needed for this prohibition.

## B2 — Option A's model refuses after uncertainty disappears

**Severity: medium, blocking model/conformance evidence. Earliest owner: S-28 model.** Location: `qualification/ssds80/models/cutover_gl.py:299`, especially `:307`; dependent `integration_outcome` at `:385`.

`integrates(..., 'option_a')` requires `u_int in _recorded(e)` even when `u_int` is `None`. With a passing review that previously recorded `(o, UNPARSEABLE)`, no re-review, and no current uncertainty, the model returns `('PENDING', [])`; the model's `built` reading returns `('INTEGRATE', [])`. This differs from the actual interim (`workflow.py:1274` returns true when no route-1 uncertainty is stated) and from the executed drift-to-absent control, which integrates on both source versions.

Reproduction:

```python
e = dict(u_review=('o', 'UNPARSEABLE'), review='PASS',
         integrates=True, u_int=None)
integration_outcome(e, 'built')     # ('INTEGRATE', [])
integration_outcome(e, 'option_a')  # ('PENDING', [])
```

The enumerations include `None`, but checking only that no uncertainty is carried cannot detect this unnecessary refusal. An always-refusing implementation can satisfy that safety-only property. Minimum closure: model the no-current-uncertainty branch and test its successful integration explicitly. Preserve the route-2/C7 exclusion rather than claiming those unrepresented routes are qualified by these models.

## B3 — The restoring review brief omits the required uncertainty

**Severity: medium, blocking interim affected-surface closure. Earliest owner: D4 briefing/rendering for L9b item 5.** Location: `orchestrator/src/ssds/derivation/briefing.py:451`; consumer `orchestrator/src/ssds/interface/render.py:943`; carry disposition in `qualification/ssds80/L9B-REPAIR-SSDS-8.0.md:144`.

The new interim relies on a reviewer answering `REVALIDATE(review)`, but `memory_uncertainties` immediately returns `[]` for every kind other than `REVIEW`. My fixture probe admitted the initial review through real Admission, published the memory to cause drift, and derived a **READY** revalidation. The ordinary review's required items contained `(o, UNPARSEABLE)`; the restoring review's required items were empty. `integration_due` correctly returned `unmet=('review',)`.

Manual §16.11(g)(1) requires the reviewing brief to carry this uncertainty as a required review item; §16.5 supplies its review context. Looking it up separately in a conformance view is possible, so this probe does not prove a strand. It does prove the explicit brief obligation is unmet on the newly relied-on route. The same-family N2 is real; moving it to L9c, whose main work is presently gated item-level reviews, does not make this currently ready route conformant.

Minimum closure: have the re-review brief resolve the reviewed transformation and current uncertainty through the existing owner, and verify the delivered required-item surface. Keep ordinary result revalidation and route-2 results distinct. Alternatively obtain an explicit bounded continuation disposition; this report does not create one.

## B4 — “Unchanged revision needs no equivalence” is not established as settled

**Severity: medium, blocking oracle/authority classification. Earliest owner: S-27 expected-value derivation; Manual §19.5(2) owner if the exemption is to bind.** Locations: round record `:1490`; `qualification/ssds80/models/cases_gl_cutover.py:238`; model `cutover_gl.py:285`.

The draft labels an unchanged carrier without any equivalence as settled and refutes `needs_equivalence_on_unchanged`. The cited §4.4 equation is `sat(content(u,r,k))`: it establishes currency of a **content basis entry** when its revision is unchanged. It does not state that cutover condition 2, which asks for a current `MIGRATION`-class equivalence or a separately governed change, is that content-entry predicate. Likewise, allowing an unchanged-tree carrier does not say its equivalence condition disappears. A judgment comparing unchanged revisions is not ruled out by the cited text.

The concrete model call `condition_2('s', (), {'s':'r0'}, {'s':'r0'}, carrier='AUTHOR')` returns `True` with no judgments. This may be an acceptable design choice, but the supplied owners do not establish it as the settled consequence claimed. The draft itself correctly distinguishes entry-covering semantics from cutover semantics for C57's class question; that distinction must also be applied here.

Minimum closure: supply an applicable owner statement equating these predicates, or make this a proposed C57 choice with the alternative preserved, and route any required D3 exemption explicitly. Do not refute the requirement solely through the model's empty target set. No production cutover defect is asserted.

## B5 — C58 proposes the pre-revision-3 lifecycle as the final interim

**Severity: medium, blocking accuracy of the proposed register decision. Earliest owner: S-28/C58 documentation and model scope.** Locations: round record `:1605`, `:1626`, `:1637`; external `l9f/questions-draft.md`, C58's route and “exactly that mechanism” paragraphs.

Those statements unconditionally keep `X` pending and derive `REVALIDATE(review)`, and say this adopts SD-225's built interim. That is only the item branch. The repaired principal `CONTRACT` branch at `items.py:1544` instead ends `X` when all passing reviews are lost, because no principal review-revalidation route exists; `CONTRACT` becomes ready again. The focused test exercises and passes that repair. The L9b record describes it correctly, but the proposed register row and question still omit it.

Adopting the row literally would promise the route that stranded the principal in revision 2. Minimum closure: state both branches, including the “all passing reviews lost” condition and the no-current-uncertainty/route-2 exclusions, in the proposed owner and its stakeholder projection. Bound S-28's current model to items or add a principal lifecycle discriminator; its `rereview=True` boolean does not prove derivation, issuability or recovery.

# Bounded answers to the handoff

## Split, readings and triage

I found no missing survey ID in the split's assignments/carries: A9-G1–G27, B9-G1–G22 and C9-G1–G17 are represented, including ranges. This is an ID-coverage check, supplemented by reading the parts and selected source obligations, not proof that every historical obligation has been reconstructed exhaustively. L9a text corrections and L9c–g/7a–b closure remain open as the plan says.

- **R193:** its repaired premise matches `Journal.resume`: `/3` uses the attention gate, `/1` and `/2` retain baseline resumption. F67 supplies the older systems' BLOCKER trigger; Manual §15.3 supplies the wider `/3` trigger. No surviving SC-A1 counterexample found in this bounded reading. The trigger/new-attempt implementation is still L9e's.
- **R194:** route-3 ordering remains conditional on the SD-120 clarification; running an explicitly conditional case is not deciding the answer. **R195–R197:** the provisional/multi-item revisit, no-plan refusal and already-built route-3 gate are carried without a new semantic override. I did not requalify their entire historical implementations.
- **R198:** lifecycle token placement is explicitly delegated. A falsely signed `UNCLASSIFIED` endpoint on an otherwise legal crossing is `REF_TARGET`; a carrier actually crossing that mode is a different, currently unreachable production case. `ENACTMENT_MISSING` at integration remains the Dispatcher's wait. No evidence found of an old refusal becoming an admission.
- **SD-224:** the ITEM-target restriction is explicit and remains awaiting L9c's implementation; JOINT_INVARIANT/HIGH_CONSEQUENCE scope meanings remain open. It is not an inferred widening of schema 1.
- **S-5 triage:** SD-202 explicitly permits the legal carrier frame before proof and requires proof at integration; the older `STRUCT_MODE_MIXED` expectation needs reconciliation with that decision. It is not a new unanswered stakeholder question.
- **S-12 triage:** R101's distinction between an unsafe plain absorption of `B_n` and §22.3's mediated publication/fencing/foreign-`L` procedure is technically supported by the procedure and tests. Keep the dependency on the reading of SD-162 explicit; an author review cannot independently repeal a stakeholder decision. The old blanket `HALT_22_3` case is stale under that reading and must not be counted as current production coverage. The index exposes the mismatch; L9a closeout still owes reconciliation.
- **Survey challenges:** SC-C9-1 led to a real S-10/L2e challenge. The baseline and gate choices are visibly proposed with alternatives, which is useful. T1 crossed the Serious Challenge threshold (above). No independent challenge to the Manual was proved for C55's signed-record mechanism merely because its alternative has a separate gate.

## Repairs and affected consumers

The part-contract defect is real under Manual §14.1/§13.7. Historical issue-time lookup repairs repartition and later-item-revision cases with valid envelopes. `_reattestation_contract` remains a separate historical lookup, restricting a part's share. The current-state fallback is **not** a proof of closure for every input: my additional no-envelope fixture, followed by an item-prose revision, widened `('notes.a','notes.b')` to `('records.md','notes/')` and changed `BOUNDARY.write_scope` from `VIOLATION` to `CLEAN`. This is the record's disclosed latent residual, not a newly demonstrated admitted signed-envelope path. An envelope with no derived obligation also retains fallback uncertainty. Keep both limitations with F-S24c N5; do not advertise universal closure.

The unsettled-fence repair uses the accepted enactment family rather than just original/integrated IDs. I traced `rebases_through`, `rebase` and `in_enactment_frame`: readback and declared rebases share the owner; unrelated enactments do not match. The four focused fixture tests pass. I did not add a separate readback-only or TASK_RESULT-targeting-a-rebase fixture; those paths are supported by inspection, not a new real-Admission reproduction.

The stale-HAS repair correctly removes the restorable freshness hit from the merit classification. F35's merit set is unchanged. The focused case exercises `conformance_codes`, derivation and `on_merits`, not the promised full integrating-admission/publication trajectory; that remains L9d's. The record correctly limits its old “ends X” claim because all refusal reasons must be merits. A compound stale-HAS/other-state-INCOMPLETE case, and the current-but-nonqualifying peer-review shape, remain unresolved carried hypotheses. I did not establish their reachability through real Admission and do not count them as either passes or demonstrated new blockers.

The uncertainty predicate closes the executed item path, including a successful re-review followed by integration in the focused test, and the principal-candidate end. No change was found in F35, route-2/C7 exclusions, or the Dispatcher's discharge-based refusal path; the latter was separately probed. Re-attestation-induced obligation changes and absorbed/rebased memory drift were traced but not given new dedicated end-to-end fixtures. No claim of exhaustive drift-path closure is made.

## Index, models, questions and records

The 480-case total reconciles as 49 + 11 + 14 + 103 + 101 + 11 + 191. The 33 plan rows and level totals reconcile arithmetically. My test-body sample covered index rows 3, 10–14, 17, 21 and 28 plus the S-12 mismatch: the route-3 transformation omission, split salvage coverage, fixture-only HAS case and transformation-versus-item-review distinction are honestly marked. The kept-fence tests exercise real Admission and assert the indicated routes. This sample found no new false RA claim; it does not validate all 480 mappings.

Batch 10 runs 42 cases, 26 proposed and 16 labelled settled; 11 refuted readings reproduce in the harness. B1/B2/B4 show why those counts do not establish completeness or correct authority transcription. The emptiness/source-mode agreement claims are correctly disclosed as tautological/definitional. I did not rerun the author's 12-mutant campaign or establish its complete trial history. The “two retargeted mutants” and prior withdrawn readings must remain part of its lineage.

C53–C58 each has a recommendation. Their schema/policy/system-activation and material semantic choices belong to the designated stakeholder/owner, not to this reviewer. C53(c), C55 and C57 must remain proposals; B4 adds an omitted decision boundary, and B5 corrects C58 before presentation. T1 must be presented as a challenge. No answers are supplied on the stakeholder's behalf.

The author/checker/drafter distinction for the SC probe is now stated accurately as a claim of who ran it; I verified reproducibility, not the humans' or agents' historical identities from raw session provenance. The original full-r4 log contains 186 `OK` module rows and zero reported failures. The frozen 19-test suite on pre-repair source produced 12 assertion failures and 3 errors (15 nonpassing, four controls passing), consistent with the aggregate discrimination claim but more precise than “15 fail.” The errors include new-API absence, so those are not all behavioral discriminators. Neither log wording nor model success resolves the findings above.

# Executed evidence and limits

Interpreter: `/tmp/claude-1000/ssds-runtime-20261115/bin/python`, always `-B` for my direct Python commands. SSDS runs used candidate `orchestrator/src` via `PYTHONPATH=src`; tests ran from `orchestrator/`. Models used `-B -I` from `qualification/ssds80/models/`.

| Check | Result and claim limit |
|---|---|
| `tests.ssds.test_gate_lift_l9b` at candidate | 19 tests passed |
| Same 19 tests with `1b4f00de` source | 12 failures, 3 errors; four controls passed |
| Supplied SC probe, three scenarios on each source | Six scenario executions; baseline bad acceptance reproduced, candidate refusal and two preserved controls verified |
| Reviewer `probe_review.py` | Two fixture probes passed their observation assertions: missing re-review item and no-envelope widening reproduced |
| Reviewer model projections | B1 origin information absent, B2 no-uncertainty over-refusal, B4 unchanged/no-judgment result observed |
| Full SSDS suite, file by file | 186 modules completed with exit 0; 3,629 test executions reported, 10 skipped, zero failures/errors. These are execution counts, including inherited tests, not unique semantic cases |
| Protocol suite | Unittest reported `Ran 435 tests` and `OK (skipped=3)`; the skips include a class-level setup skip |
| Core suite, initial attempt | 363 tests passed in 12 modules; `test_installed_product` ran zero tests because setup could not download build dependency `wheel` |
| Offline retry of installed-product module | Cached wheels enabled building; clean-environment install then failed because `typer>=0.12` was unavailable offline. This attempt executed no tests |
| Network-enabled retry of installed-product module | 32 tests passed after dependencies could be fetched. Together with the other 12 modules, all 13 Core modules passed: 395 tests. Earlier setup failures remain environment-attempt history |
| `run_models.py --seeds` | Passed, including batch 10; mechanical evidence only |
| `finding_inventory_check.py` | Zero missing headings according to its parser; no corpus-completeness proof |
| `source/release_state.py` | Coherent |
| `generate_protocol_snapshot.py --check` | Current snapshot matches canonical source; frozen snapshots coherent |
| `git diff --check 50a8b284 HEAD` | Clean |
| Source/distribution/Core delta inspection | No changes under `source/`, `dist/` or `orchestrator/src/ssds/core` |

An initial full-SSDS launch omitted `PYTHONPATH`, so 184 of 186 modules failed import/setup. That harness error was diagnosed and the entire suite restarted with the stated candidate source path; it is not candidate evidence. Logs are retained rather than erased. No product source was patched to make a check pass.

The ten SSDS skips are explicit omissions: six opt-in slow E15 checks (`SSDS_SLOW`, in `test_phase_e_review` and `test_step5_review`) and four host user-namespace live checks (`SSDS_LIVE_SANDBOX`, F113/F118, in `test_phase_f_step9f_ii_ii_live`, `test_phase_f_step9f_ii_iii`, and `test_phase_f_step9g_iii`). I did not enable them. The protocol skips are remote public-fallback/bootstrap realization for 6.2, 6.3 and 6.4 (`SSDP_VALIDATE_PUBLIC_FALLBACK`); the 6.4 skip is at class setup. None is counted as an executed pass.

The Core installed-product requirement was initially unavailable; a network-enabled retry completed it without bypassing its clean installation boundary or weakening the test. No independent full protocol package/distribution build/validation cycle was performed for unchanged protocol source. No production ledger, live agent campaign, deployment, external production repository or existing-ledger ruleset upgrade was exercised. Beyond execution of the existing regression suite, later L9c–g and Phase G 7a/7b were examined only for assignment and proposal boundaries; their new work is not qualified here. SC-F1 and SD-222 were excluded as instructed. Scientific D1/D2 correctness and operational scale/cost are not qualified here.

Review logs and reviewer probe source are retained at `/tmp/codex-l9-t1-evidence/`; the decisive inputs, outputs, source identities and limitations are also in this report so the verdict does not depend on retaining temporary files. Tests and probes used scratch/fixture keys and ledgers only. No messages were sent to other people.

## Project-memory applicability

The memory-bound plan resolves accepted/base PEM independently of the candidate to integrated `main@af02a1ac6236e51e99fec3b981f88c0fa3317699`, blob `e389eea6f0820760d7fe8e0b9ea1d7e4b923b621` (SD-144). I verified the main ancestry/ref and validated those bytes: schema 1, five families, zero notices. Coverage is **UNINITIALIZED** for this project's lineage. The working branch's older protocol-project root is not substituted as accepted SSDS memory; no validated candidate overlay is composed.

```yaml
pem_basis:
  accepted_project_state: af02a1ac6236e51e99fec3b981f88c0fa3317699
  accepted_pem: e389eea6f0820760d7fe8e0b9ea1d7e4b923b621
  candidate_overlay_semantic_candidate: NONE
has:
  - id: DS-001
    disposition: APPLICABLE
    reason: External evidence-only warning about model proxy claims; current testing and Manual owners independently bind review limits.
  - id: FF-001
    disposition: NOT_APPLICABLE
    reason: No immutable bootstrap publication in this bounded review.
  - id: PC-001
    disposition: NOT_APPLICABLE
    reason: No successor profile mutation; frozen resources were separately checked through current repository requirements.
  - id: SP-001
    disposition: NOT_APPLICABLE
    reason: No canonical router or package-route repair.
  - id: SP-002
    disposition: NOT_APPLICABLE
    reason: No self-referential release publication.
```

Canonical family metadata was searched across all five entries, irrespective of temperature. Their foreign-project binding health remains `REVIEW_REQUIRED`; none supplies authority here. Bounded intake consisted of the supplied surveys, L9b check/recheck chain, batch-10 checks, affected workplan readings and current owner text. Missing project history is not evidence of absence. No PEM update or admission is performed.

# Required disclosures

**Material findings, including tools/agents:** SC-L9T1-1, reaffirmed SC-L9f-1, and B1–B5 above. Tools also confirmed the disclosed no-envelope residual. The mixed-HAS and nonqualifying-peer-review paths remain unproved limits, not findings of observed admissible trajectories. The initially unavailable Core installed-product check passed once dependencies were accessible. No agents were launched.

**Realized results/gate-evidence null envelope:** Yes—this work ran and reviewed executable test/model/probe results and prepares technical review evidence. Materiality was whether a difference could change conformance, discharge, integration, rollback permission, recovery routing, required review context, or the stakeholder's interpretation of the proposed register decisions. The examined surface and positive/negative observations are listed above. It produced no scientific dataset or empirical scientific conclusion. Unexamined material areas include production/live behavior, the ten skipped SSDS executions and three skipped protocol entries described above, every unexecuted later-stage case, complete mutation history, exhaustive survey/index semantic coverage, and D1/D2 validity. “No scientific dataset” is not represented as “no realized results.”

**Variants and lineage:** Yes. Two production source variants were evaluated: frozen candidate `2cb1889b` and pre-repair `1b4f00de`; the candidate test code was held fixed for the 19-test comparison. The supplied three-scenario SC probe was unchanged and run on each source (six executions, three scenarios, not six distinct scenarios). Two new reviewer fixture scenarios ran on the candidate; their source was not revised after results. The model harness evaluated its committed readings and seeds; batch 10 contains 42 cases, 11 refuted readings and the separately proposed/computed alternatives, not 42 independent empirical datasets. Five direct model projections, grouped into three discriminators (origin, absent uncertainty, unchanged content), used the same source; the first three projections were repeated for a retained log, not new variants. Selection was based on owner-sensitive edge cases and suspected common-mode gaps, not agreement with a preferred verdict. No held-out data existed; all inputs were synthetic fixtures or the same author-provided cases. No production source fixes or mutant source variants were created. The corrected `PYTHONPATH` run and three installation setup attempts (restricted-network failure, offline dependency failure, network-enabled success) are environment attempts, not extra product candidates.

This is one reviewer context with no delegation. Earlier Claude work, repair rounds and mutation trials are reviewed evidence, not work performed by this reviewer. Known lower bounds include the recorded L9b revisions 1–3, batch-10 revisions 0–2 and its 12 named mutation trials, with two retargetings disclosed; a deduplicated complete historical search count is unavailable. Earlier unrecorded/overlapping trials remain an unknown interval and cannot support selection-independent or statistical generalization claims.
