<!-- Verbatim record, saved by Claude for plan revision 234, from scratch-l9-2026-11-20/7b0-slice2/CODEX-2B-BUILD-REVIEW.md (trailing whitespace stripped). -->
# NO-PASS — slice 2b build review

**No new SERIOUS CHALLENGE to accepted authority is established within this review's scope.** The unknown-authorship challenge is expressly outside scope; neither its truth nor its disposition is decided here. NO-PASS follows from mandatory qualification gaps and two reproduced, inherited gate-liveness defects. I found no new executable counterexample granting forbidden ACCEPT relief or discharge in the reviewed paths. That bounded negative finding is not a proof that no such history exists.

Reviewer/asserter: **Codex, gpt-6.1-sol, GPT-family AI**, the sole substantive reviewer for this handoff. Governing SSDP: **7.2.1**. This is technical Review, not stakeholder acceptance, G2/G3/G4 ratification, production qualification or installation authority. No reviewer subagents were launched. The coordinating parent did no substantive review/testing. Cross-family separation from the Claude implementer helps, but fixture/oracle reuse, the GPT-authored detailing and earlier GPT work on the source retain common-mode limits. No blindness is claimed.

## Binding and scope

Reviewed local clone `/tmp/codex-2bbuild`, detached at **`013fc966303dee2aa13098280fcded65dd773adf`**, against **`e0733d13778551347f097856e27a09312e144553`**, plan revision 233. The complete executable diff has 18 files; accepted semantic owners are unchanged by that diff. Later main-repository HEAD/scratch repairs were not substituted for this candidate. The builder report names older `92d8cf5b`; its statements are claims checked against the requested later assembly, not a candidate binding.

Exact owner blobs at the reviewed assembly:

| Owner | Git blob |
|---|---|
| `orchestrator/docs/ssds-8.0-architecture.md` | `008927f030dfa10e45789a45510c947b10ea2169` |
| `orchestrator/docs/ssds-8.0-mechanism-catalogue.md` | `316b11bf94f1455de2850dc920ccce3c58e12e2a` |
| `workplans/active/SSDS-8.0-G2-7B0-SLICE2-DETAILING-DRAFT.md` | `183d5df2f2cd19b3e14d260860984e562a9d1f29` |
| `workplans/active/SSDS-8.0-G2-SHADOW-D4-WORKPLAN.md` | `453328386fb6fb5b4eb4fbf508189d3af8429082` |

The slice-2 detailing, including §12's SD-288–291 readings, is read with the accepted G2 register/amendments and catalogue §§4.3, 5.5, 6.10, 8.3, 10.2–10.4, 11.3–11.5, 13.5 and 16.6. Older wording is reconciled through its explicit amendments, not silently promoted. The repository's source role entrypoints and relevant kernel, architecture, specification, workflow, testing, evidence, definition, security and PEM references were read from the pinned 7.2.1 clone. No newer source was applied.

## Blockers and the two known findings

### B1 — Required passing-cell contrasts remain unqualified (D4 evidence closure)

**Authority:** slice-2 detailing lines 577–578 explicitly retain D01's full contrasts; lines 582–591 include D3/D4 controls, holder-author permission, wrong-revision/loss-withheld assessment refusal, and discharge-claim contrasts. D01's owned matrix says to record outcomes per subcell, not an aggregate green row. Its final assembled acceptance also requires the affected regression/full assembled SSDS evidence.

The builder's own cell table says G03 has no recorded-author holder exercise, G07 lacks wrong-revision and loss-withheld assessment exercises, G01 has no D4 frame exercise, and G10 has not reached a real U discharge claim or its duplicate. These are explicit owed contrasts, not optional test embellishments. Existing slice-1 ACCEPT-stop tests do not exercise the newly opened positive path and cannot fill that gap. I did not locate a completed substitute receipt for these contrasts in the build/report reviewed. The 40-test slice2b module passing does not close them.

My attempted G10 extension also **does not close G10**: it claimed a prospective-frame gate through an unbound HUMAN request, whose claims resolve in the admitted workflow (`Workflow.task_workflow`, `workflow.py:1349`; `Legality.request_codes`, `legality.py:122`). The request correctly returned `REF_OBLIGATION` and `OBLIGATION_PREDICATE_UNMET`; the duplicate stage was never reached. This is a mistaken reviewer probe premise, not an additional product defect.

The handoff's named full-suite file, in the main repository at `scratch-l9-2026-11-20/7b0-slice2/full-013fc966/suite.txt`, was **zero bytes when inspected**, so no completed full-suite result was available for reuse. I did not run the full suite, as instructed. Missing results are not test failures, but cannot support closure.

**Minimal repair:** complete the missing signed real-owner contrasts (or bind already executed exact-candidate evidence that actually discriminates them); obtain the completed required assembled-regression result; replace aggregate cell labels with subcell dispositions. Keep waiting/out-of-scope consumer cells separate. No weakening of the accepted requirements is authorized by this Review.

### B2 — An additional item-declared gate has no decision/preparation route (inherited D4 liveness defect)

**Observed counterexample:** on a real signed D3 cutover fixture, the accepted/issued item's `gates` is `('ordinary',)`, domain policy's `gates` is empty, and the prospective subject is NATIVE. The real item predicate's `gates` term is F. `required_gate` returns None and production `Composition.prepare('decide', …)` refuses: `policy requires no such gate on that subject triple at the rendering head`. Probe `Probes.test_item_only_gate_stranded` passed.

**Locators:** `derivation/plans.py:594–598` requires inclusion of policy gates but permits extra item gates; `derivation/items.py:919–931` evaluates every item gate; new `derivation/workflow.py:886–896` resolves only policy gates; `interface/operations.py:66–68` refuses preparation; the same resolver controls reconstruction and ACCEPT target diagnostics. These are the real owners, not mocked predicates. The probe evaluates the gate term and real preparation; it is not a completed integrating history.

**Authority:** catalogue §11.3 requires policy gates to be present, without forbidding additional gates; §§10.4/11.5 require the item's gates for discharge/integration. The existing item-only T8 companion expressly names this situation (`test_phase_g_7biv_recutover.py:594–607`). No accepted rule authorizes accepting/issuing such an item and then making its required human decision impossible.

**Impact/ownership:** an ordinary D4 inconsistency between item-gate demand and gate discovery/preparation/admission; it blocks otherwise permitted work and fails closed. It predates this build: item/lint owners are unchanged, and the baseline preparation searched only derived policy GATE obligations. Decision 1's new resolver preserves rather than creates the defect. This is not a demonstrated unsupported relief or a new Serious Challenge.

**Minimal repair:** reconcile required-gate discovery/preparation/reconstruction/reference checks with the gates genuinely required by an applicable item, preserving exact subject/frame/run, authorized holders and source-complete showing. A valid item requirement must not become permission to decide arbitrary undeclared gates. If the intended product instead forbids additional item gates, that is an upstream D3/acceptance decision, not a silent lint restriction a reviewer can impose.

### B3 — The same item term strands ordinary LEGACY work in a gated domain (inherited D4 liveness defect)

**Observed counterexample:** a real signed D3 item remains on a LEGACY subject (no cutover submitted), with both item and domain policy requiring `ordinary`. The real item gate term is F; `required_gate` returns None because of its NATIVE condition; real prepare refuses as above. Probe `Probes.test_legacy_item_gate_stranded` passed. Again this proves the demand/route mismatch, not a complete integration refusal trajectory.

**Locators/authority:** `items.py:919–931`, `workflow.py:890–892`, `operations.py:66–68`; catalogue §§10.4/11.3/11.5 and §19.2's separation of legacy subject governance from native item machinery. “No SSDS subject acceptance” does not itself erase a gate explicitly required by the native item predicate.

**Impact/ownership/minimal repair:** the same D4 gate-demand owner split as B2, at the mode boundary. It is a real fail-closed workflow obstruction, not an authorization hole. Reconcile the gate route with the item contract/mode contract together; do not bypass the LEGACY subject's own process or remove a required gate to make integration green. B2/B3 can share one owning repair. A proposed restriction on which items may touch LEGACY content would need the real upstream owner.

## Decisions 1–8

| Decision | Assessment against accepted text |
|---|---|
| **1. `required_gate` for further decisions** | **Supported for its policy/NATIVE domain.** Catalogue §5.5 explicitly permits any qualified holder to record a further passing decision on an answered gate; §10.3's no-redispatch rule does not prohibit that human decision. Looking only in currently owed GATE obligations cannot implement this. B2/B3 bound the new helper's completeness; they do not refute this correction. |
| **2. Evidence obligations are citable** | **Supported.** §13.5 SourceRef includes existing obligation identities, and the finite source includes evidence obligations named by admitted assessments. Initializing known identities from `self.d.a.by_obligation` fixes reference recognition; it does not issue an ASSESS/REALIZE task or grant relief. The evidence cells exercise citations through actual coverage results. |
| **3. Failing evidence excludes U** | **Supported.** In §5.5 every live adverse assessment enters `undisputed`; without a standing disposal it contributes P, regardless of whether a PASS also exists. §6.10 describes that as live dispute. The view label `failing` is a presentation subtype, not an exemption from §16.6. `Evidence.test_r43_2_a_failure_with_no_passing_assessment` reaches complete coverage and the evidence-only refusal. No stakeholder question is needed to apply the existing formula. |
| **4. Retain S-43 refusal record bytes** | **Supported within existing withholding boundaries.** See retention assessment below; no source prose is copied into a new record field. |
| **5. Declared other core format vs absent format** | **Supported.** Detailing §6 requires unsupported core/preview version refusal; an object declaring no format is unreconstructable, hence REF_OBJECT. This is confined to activated /4 ACCEPT. REJECT's retained-object rule is preserved. |
| **6. Brief changes before activation** | **Supported and required by N4.** Unactivated /4 truthfully advertises REJECT and unavailable ACCEPT. Activated /4 explains U/Q and the cap. Earlier systems retain their old strings. |
| **7. Keep derivation `/27`** | **Supported for this diff.** No persistent checkpoint/state encoding or gate-core projection changes. See cache assessment below. |
| **8. T8 first cutover writes new bytes** | **Admissible fixture choice, bounded receipt.** The second cutover still restores the same triple into a distinct run, so the run/enactment discriminator is retained. I do not adjudicate the unknown-authorship rationale. Separately, `gated_recut` adds the gate to policy (`_gate_decisions.py:136–137`), whereas the original companion has an item-only gate: the positive cannot close B2 or be described as qualification of that original configuration. |

## Retention, cache and cell sample

**Refusal bytes.** `gate_refusal` (`admission/legality.py:417–422`) marks only S-43 diagnostics as Retained. Record schema, bounds and secret checks precede those diagnostics (`engine.py:1299–1329`); a step-1 refusal never acquires an S-43 code. The retained GATE_DECISION body has closed typed fields: no general result slots or free narrative field; provenance is also closed (`ledger/schema.py:743–768`). SD-153's typed/narrative-reference boundary remains intact. Canonical bodies are inert objects linked from the refusal, not admitted judgments. Offending source data is reconstructed from the preceding prefix rather than copied into refusal fields. The actual retention test in the 40-test module passed; my added schema/secret negatives also showed no body retained. The secret negative deliberately had an invalid provenance member as well, so it tests simultaneous shape/secret rejection, not a secret-only discriminator. No new leak was found; this is not a general credential-detector or private-data audit.

**`/27`.** `derivation/history.py` and its checkpoint body/key are byte-unchanged by the diff. The existing obligation constructor is factored without changing its values. `known_obligation_ids` is Workflow-instance reference recognition, not serialized state. The extra `failing` exclusion is a fresh S3 admission/view check, not an S2/checkpoint/core change. `gate_core.py` changes reconstruction's target lookup, not projection fields; final core generation remains identical for the same formerly renderable prefix/target. Newly retained refusal bodies are new ledger inputs with a different prefix identity. Keeping `/27` does not reuse an old cache for changed encoded state in this build. The pending old-core test exercises declared-version mismatch; it is not an actual binary-upgrade campaign.

**F1's frozen kind set is unchanged.** At `admission/engine.py:2199–2203`, `_BOUNDARY_KINDS = frozenset(_ACCEPTED)` still executes before `GATE_DECISION` is added to the mutable fixture allowlist. Neither that snapshot statement nor the dictionary contents preceding it changes against `e0733d13`; the nearby diff changes a comment only. `Admitted.test_g15_f1_refuses_every_decision_before_validation` passed with the real boundary imposed and validation replaced by a fail-if-called observer: both Q ACCEPT and REJECT were refused without append. The module's real prepared-submission test also first encounters production F1. Those dynamic cases are narrower than G15's entire mixed/candidate/lifecycle matrix; the latter is not declared complete.

The requested history/path audit has the following bounded coverage:

| Surface | What was inspected or executed |
|---|---|
| Frames, enactment and clean rebase | Static current-frame reconstruction, `Currency.locate`, holder and legality checks; dynamic Native/NativeD2 frame positives and `Enactments.test_g08_clean_rebase_keeps_and_another_task_does_not`. A different producing task loses the old frame gate. Full integration/consumer parity is not closed here. |
| Restore / repeated earlier bytes | Static run/eligibility semantics and the new T8 trajectory's equal-triple/distinct-run assertions. No independent restore/T8 module execution by this reviewer. Unknown-authorship implications remain outside scope. |
| Earlier systems and replay | Static `/4` and schema selectors plus unchanged historical admission reading. Dynamic cold/checkpoint U/Q replay and a pending declared-old-version core refusal. No fresh comprehensive `/1`–`/3` behavioral replay campaign. |
| Unactivated ledger | Static validation's schema-2 stop and `gated`'s second schema stop; dynamic unactivated brief, which advertises unavailable ACCEPT. The schema-1 producer-stop module was inspected, not rerun. |
| Batch and paths around validation | Static `admit`'s common `validate` call (`engine.py:855`), fixed-point `authorized`, `_one_request`, final salvage and lifecycle kind allowlist. Dynamic mixed valid/invalid sibling salvage and real prepare/sign/submit/retry. ACCEPT is not never-lost and cannot escape a rejected request through adverse-only salvage. No complete batch/principal/candidate permutation campaign was run. |

No executable bypass granting positive gate relief was found in that bounded audit; static reachability reasoning is not substituted for the missing mandatory dynamic contrasts in B1.

**Sampled passing cells:**

- **R43-2 / evidence-only exclusions:** meaningful. The evidence fixture invokes the real Executor/Admission and reaches complete source coverage, then independently observes unavailable, stale, disputed and failing states. Two-support minima are removed/downgraded one at a time. These assertions ran in the passing module.
- **R43-1/A11:** meaningful. An unrelated append retains the old showing; a material new source causes REF_GATE_SHOWING; a new core then reaches the independent exclusion; old admitted U is not retroactively revoked by a new gap. These actual paths ran.
- **G11 unrelated gate:** despite its final coverage refusal, it discriminates the absence of a global NOT_SETTLED refusal (exact code assertion); it is not evidence that the unrelated gate passes every other check.
- **G14:** cold/checkpoint comparisons ran through real readers and compare records, retained objects, gate/discharge/veto and inspector. They remain bounded fixture replay evidence, not production restart/scale qualification.
- **G03/G07/G10:** the explicitly listed missing contrasts are B1. The matrix's retained obligations make them closure blockers even though nearby cases pass. A passing label cannot erase them.
- **T8:** a real positive policy-gated run trajectory in source, not the item-only configuration; I inspected it but did not independently execute its module. **G16/N7:** consumer receipts remain slice 3's, including the seven old-fixture cells. No producer receipt closes those consumers.

## Methods, results and limits

No source, candidate test, authority, release-state or PEM file was edited. Only this report was written in the main repository. All probes/logs are under `/tmp`; clone-local `orchestrator/review_probes.py` is the only untracked clone file. No commit, push, network attempt, install command or real-ledger command was run; `~/.ssds` was not used. Fixtures use their own temporary homes.

All runtime commands below used Python **3.13.13**, from the clone's `orchestrator/`, with one focused test job at a time:

```sh
PYTHONPATH=src /tmp/claude-1000/ssds-runtime-20261115/bin/python -B -m unittest tests.ssds.test_gate_slice2b > /tmp/codex-2bbuild-slice2b.log 2>&1
PYTHONPATH=src /tmp/claude-1000/ssds-runtime-20261115/bin/python -B review_probes.py > /tmp/codex-2bbuild-review-probes.log 2>&1
```

- Candidate module: **40 tests, OK, 418.951 s**.
- Added probe suite: **4 tests, 16.012 s; 3 passed, 1 failed because its prospective-frame claim premise was invalid** (B1). No candidate defect is inferred from that failed assertion.
- Initial direct `/tmp` script launch failed to import `tests`; copying the same script into the clone's orchestrator fixed module lookup. A second launch accidentally discovered imported fixture classes; interrupted after four existing cases passed. Final launch explicitly selected `Probes`. These harness errors are preserved, not counted as independent qualification or hidden as successful runs.
- `git diff --check e0733d13..HEAD`: passed. No full suite, model campaign, mutants or consumer modules were run by this reviewer.

Retained SHA-256 evidence (absolute `/tmp/` paths):

| Artifact | SHA-256 |
|---|---|
| `codex-2bbuild-slice2b.log` | `b939b53da0fc2013391441c2e6912cb382abd164054a03280dd842961cc407d4` |
| `codex-2bbuild-review-probes.py` (same bytes as clone `orchestrator/review_probes.py`) | `65e518908a07a17d3d062f95774f05ac31f67569e0ce6241bfb8734bf0831d86` |
| `codex-2bbuild-review-probes.log` | `996d7d0e61a03774b079464b3732dacb0eab518b950fe33ebdcc41bd379a7326` |
| `codex-2bbuild-review-probes-import-error.log` | `778a1443f958656971e10027b5112d99e461f58bd8e130a67e9230c3f0a83acf` |
| `codex-2bbuild-review-probes-discovery-interrupted.log` | `747259e7af35fc35e1d9101f699e8bfc7df9fa3ee2d265064dc9494150e82bc4` |
| `codex-2bbuild-pem-validation.log` | `5a76d9f707f4188896ae20dfa217360d9ba95200bb8c3df029f59adbf8647266` |

Input handoff SHA-256: `97d654b9a1601ddd4c9a890c5ba60651c4f87b3a1bbd83e15679d88d1b286c57`; builder report SHA-256: `a918338a0fe872b92c1711cda837d3833600eeffff2c5fc12d6947fd6a18870e`.

**Historical applicability:** the workplan explicitly binds PEM. Independently resolved project-designated publication line `origin/main` in the local clone is `af02a1ac6236e51e99fec3b981f88c0fa3317699`; SD-144 records acceptance/publication of PEM blob `e389eea6f0820760d7fe8e0b9ea1d7e4b923b621`. Extracted publication validated with pinned `source/project_engineering_memory.py`: schema 1, five families, zero notices. All five canonical metadata blocks were searched. The candidate's inherited old-project PEM is not a validated same-branch overlay and was not composed. Task-local HAS:

```yaml
pem_basis:
  accepted_project_state: af02a1ac6236e51e99fec3b981f88c0fa3317699
  accepted_pem: hjin98/scientific-software-development-system@af02a1ac6236e51e99fec3b981f88c0fa3317699:PROJECT-ENGINEERING-MEMORY.md
  candidate_overlay_semantic_candidate: NONE
has:
  - id: DS-001
    disposition: REVIEW_REQUIRED
    reason: External proxy-evidence lesson used as a review hypothesis; real-owner requirements independently come from accepted owners.
  - id: PC-001
    disposition: NOT_APPLICABLE
    reason: No frozen-profile replacement or regeneration in this diff; historical runtime controls remain independently required.
  - id: FF-001
    disposition: NOT_APPLICABLE
    reason: No immutable bootstrap publication.
  - id: SP-001
    disposition: NOT_APPLICABLE
    reason: No protocol router or package repair.
  - id: SP-002
    disposition: NOT_APPLICABLE
    reason: No fallback or recovery publication.
```

PEM coverage remains UNINITIALIZED for local SSDS history; no absence claim follows. Bounded historical intake was the exact base diff, retained slice-1/item-only companion, named detailing/amendments and builder report. No PEM update or general recurrence claim is made.

**Coverage limits:** not an exhaustive search over signed histories. Static review covered all production changes, ordinary validation, fixed-point authorization, final salvage, the batch/one-request route, lifecycle refusal, F1 selection and core/refusal transport. Dynamic evidence is the module and bounded probes above; these paths were not each independently executed in every combination. No full regression, fresh frozen-system byte/behavior campaign, complete loss/restore/adoption/rebase permutation campaign, mutation replication, production prefix/latency/retention study, real ledger, model checker, source-package acceptance or slice-3 receipt qualification. S42/A07's distinct-stakeholder leg remains with L9h under SD-288. Unknown-authorship and its third-exit implications are not judged. These limits qualify the negative false-relief conclusion and do not silently close any mandated cell.

## Three required answers

1. **Material findings, including tools/agents:** B1 is mandatory evidence non-closure; B2/B3 are reproduced inherited fail-closed gate-liveness defects. The T8 policy substitution limits its receipt. No new forbidden relief or disclosure was demonstrated. The invalid G10 reviewer probe and incomplete named suite result are explicit coverage/evidence limits. No scientific finding is claimed. All tool findings are reported here; no reviewer subagents were launched.
2. **Realized results / gate evidence and null envelope:** yes, engineering test results were run/reviewed and this record prepares technical acceptance evidence. No scientific realization or scientific-human-gate evidence was produced. Examined: pinned production delta and owners, typed core/retention/reference paths, the 40 signed-fixture cases and added probes. Materially unexamined areas are the coverage limits above, especially mandatory G07/G10 contrasts and complete assembled regression. Materiality basis: whether an omission can grant unauthorized support/discharge, conceal uncertainty, suppress a valid veto, strand permitted work, disclose withheld bytes, corrupt historical interpretation or falsely close a required cell. No retention/projection change was made to the product; this report retains the engineering findings and evidence limits.
3. **Variants, selection, data, held-out reuse and lineage:** **one implementation candidate**, unchanged, with its base inspected statically. No alternative implementation or scientific survivor was selected by this reviewer. The 40 existing tests exercise their declared fixture/input variants; the new suite has four test methods: two gate-demand/mode regimes, two malformed/secret inputs within one retention method, and an attempted positive-then-duplicate claim trajectory whose first stage refused. Selection was deliberate falsification of the handoff's highest-risk claims, using reused synthetic implementer fixtures, not held-out data; no held-out dataset or blind allocation exists. Harness lineage: import-location correction, unintended discovery interrupted, then explicitly selected four-probe execution; the failed claim probe was retained without retuning it to pass. No candidate fixes, mutants or delegated trials were made. The builder reports an unmutated build plus 15 mutants and further fixture/repair variants; that is inherited author disclosure, not independently replayed reviewer evidence or an exhaustive count of earlier search history.

Revisit this NO-PASS after B1 has exact discriminating receipts and the real owners resolve B2/B3 or explicitly delimit the accepted producer contract through the proper acceptance process. No human decision is inferred from this report.
