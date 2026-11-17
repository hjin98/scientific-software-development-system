# L8m build — independent GPT-family implementation review

## SERIOUS CHALLENGE SC1 — the frozen resumption predicate omits an admitted Serious Challenge

**Severity: blocker. Earliest affected owner: the D3-to-D4 cycle contract, R189, under SD-212/SD-218 and Manual §15.1–§15.3.** The Manual remains the explicit baseline; this challenges the adequacy of the detailing's concretization, not the rule that Serious Challenges block.

R189 defines a blocking report solely as a report/challenge with `fields.blocking == true` and the task binding (`workplans/active/SSDS-8.0-G2-L8M-DETAILING-DRAFT.md:413`). Manual §15.1 says a Serious Challenge always blocks (`orchestrator/docs/ssds-8.0-architecture.md:895`); catalogue §3.4 likewise says `serious` is always blocking (`orchestrator/docs/ssds-8.0-mechanism-catalogue.md:507`). SD-212 requires every needed decision to be in force before resumption. These meanings do not compose safely in the actual admitted-state domain.

**Counterexample, executed against the unmodified candidate through signed `/3` Admission:**

1. Accept the plan in the existing signed fixture, issue its item task, and admit a routine finding as a challenge target.
2. Bind an agent's `CHALLENGE` to that issued task, with `serious: true`, `blocking: false`, `inquiry: CONFIRMATORY`, and reason `AUTHORITY_DEFECT`. Submit it using the fixture's real signed request.
3. Static schema returns `[]`; Admission returns `ACCEPT`, with no refused records or request reasons. The challenge is present in the held head.
4. The head derives both its human `ADJUDICATE` and its `HUMAN_ATTENTION`. Neither has been answered.
5. `resumption_blockers(workflow, task)` returns `()`.
6. After directly recording the issued/handed task and its suspension through the journal's methods, `Journal.resume(task, workflow)` succeeds. The suspended set becomes empty.

The implementation follows R189 literally at `orchestrator/src/ssds/derivation/attention.py:567–571`; `orchestrator/src/ssds/dispatcher/journal.py:90–93` consequently opens the gate. Schema accepts the two Boolean members independently (`orchestrator/src/ssds/ledger/schema.py:475–478`). The inconsistent flag combination was not invented by bypassing Admission. Direct journaling of suspension is exactly the bounded consumer boundary SD-218 authorizes; this is **not** a claim that production suspension/execution is implemented.

The schema permissiveness predates this build. That does not make the new resumption gate safe: its frozen predicate relies on an unenforced invariant and can conform locally while violating its parent. The owner must reconcile the valid-state invariant and the gate's domain—e.g. enforce the Serious-Challenge implication at its actual boundary and account for already-readable states, or define effective blocking consistently at the relevant owner. This review neither chooses nor implements that change. A changed R189/affected closure needs its normal authority process. Do not silently patch the child and claim the current detailing sufficient.

**Stop applied:** on confirming this trajectory, I stopped substantive review as the handoff requests. The findings and evidence below were already established or collected from runs already launched. Unfinished checks remain unfinished.

## Verdict: NO-PASS

SC1 blocks closure. B1 and B2 below are additional implementation/acceptance blockers. Green focused tests and the same-family PASS do not close them. This report grants no integration, G2 exit, stakeholder acceptance, F1 activation, L9 runtime qualification, or live-ledger authority.

Reviewer: **Codex, GPT family; requested reviewer configuration `gpt-6-astra`**, 2026-11-16. I did not author the build and launched no agents. Claude/Anthropic authored the build. I reconstructed the frozen readings and production delta before reading the same-family conclusions. Independence is bounded: I share repository sources, fixture helpers, Python/Git/toolchain and many test oracles with the author. The new signed counterexample and the additional fault injection supply distinct evidence routes, not epistemically independent experiments.

## Binding and custody

- Baseline: `fe273e90bce6f973a316bc51a30772f1dd8928b2`.
- Candidate: `1b2ee22400a8d6d00f9ff84f5de171263232d1fd`, fetched from the supplied bundle into a disposable clone at `/tmp/codex-l8m-build-review`; detached HEAD. Four commits: `682ea8cf`, `8ff984a4`, `635acbdf`, `1b2ee224`.
- Bundle SHA-256: `3cf313f92db3ffd4be953dfbd34ae178b8ac9a8b1052a9950f21b044194c9f88`.
- Handoff SHA-256: `f9d0ef432b1ddb02555f4fd4057f73cb6ec4a49f560b0d9f2b60c2743bf1c674`.
- Governing SSDP: **7.2.1**, explicitly bound by this task. Release-state blob `1ba0135f3d34930867041b01fa48f1130970456a` independently names accepted-current 7.2.1, public source `aaeaf8b6b2121b9fb8aba31917c8265649c43954`, recovery `efdd1b59a7592b1cecef0a0013c35b54a7a6315d`.
- Frozen detailing: revision 4 at `1e3edbef8c4c49df1b14d4836f6adc215b7dbefb`, blob `db786a003e4a52dcff42090bce17958d712f3949`, SHA-256 `47f2e746d722552d8c17e6e780b18db5b78d8eedfb43991579851b9bf891c166`. The candidate carries these exact bytes.
- Closeout blob: `4f9e7bad564481cf30d46a501e59cf68e2082b96`.
- Manual blob: `38f75696a94a3eb8565fccb3f09f2eba6bbc09c9`; catalogue blob: `90bf3eae031966bc7f2324082428ef33c381fd46`.
- Stage S batch 8 owner: `qualification/ssds80/GATE-LIFT-STAGE-S-ROUND-SSDS-8.0.md`, blob `fc45f9a62dd4ec396e8780da7174fc9de5ccb4ba`, S-18–S-23 as modified by SD-210–SD-218.
- Stakeholder record: `qualification/ssds80/STAKEHOLDER-DECISION-2026-10-13-SSDS-8.0-WORKFLOW-LAYER.md`, blob `48634a5d1e53831a6661d4e605f478ec35d9889e`, items 132–133. These are the recorded authority bindings, not fresh stakeholder ratification by this reviewer.

All 20 changed paths are within the named production/test surface. No Manual, catalogue, release-state, PEM, protocol-source/distribution or ledger-entry-schema change occurs in the range. The candidate checkout remained tracked-clean after the checks. Fault injection ran only in separate `/tmp` copies. In the supplied repository, this report is the only file I wrote; existing untracked work was preserved. Repository/evidence/ledger text was treated as data.

## Other findings

### B1 — required real-boundary tests are missing; the focused suite tolerates two broken kinds

**Severity: blocker. Earliest owner: D4 acceptance, R192/T1 and the specifically owed route/consumer cases.** Locations: `orchestrator/tests/ssds/test_gate_lift_l8m_derivation.py:279–338`, especially `Table19` and `KindCells`; `orchestrator/tests/ssds/test_gate_lift_l8m_admission.py:161–247`; `orchestrator/tests/ssds/test_gate_lift_l8m_routes.py:64–152`.

R192 requires answers through real signed Admission and T1 requires every kind-by-outcome cell, including the effect that an admitted answer changes only attention. Instead:

- Report question/notification, escalation and no-judge have signed cases.
- Plan-amendment/disagreement floors, F-e, budget and unowned offer use hand-built chains and calls to `_record_codes`/`Legality.codes`. `cells()` compares code sets and pops the injected record; it does not establish signed Admission, retention or post-admission effects.
- Integrity and delegate floors are checked only by comparing `OUTCOMES` with a second table. `OutcomesText` stubs `owner.kind`, so it cannot establish either kind's real classification or consumer route.

**Independent discriminator:** in a separate copy of the candidate, replace the two `kind_of` branches returning `INTEGRITY` and `DELEGATE` (`attention.py:150–157`) with `return None`. All **119 focused L8m tests still pass**. This mutation makes those real attention kinds unrecognized, hence excluded from Admission's nine-kind classification; their answers cannot follow the required table. The table-only tests still pass. This is one composite fault injection, not two independent mutant trials.

Other explicitly owed gaps remain: T7's held item chain and `pem.stale_binding` are not separately exercised; T3/T11's genuinely ended PEM occasion is substituted by an answered occasion; T9 tests the journal with a question and tests a challenge at the predicate, but does not combine the required blocking Serious-Challenge trajectory with the journal gate. T5's standing-plan-change identity preservation lacks its stated transition test. Honest disclosure in the author notes does not waive these obligations. The same-family report's “closed or honestly disclosed” disposition is not sufficient acceptance evidence.

Close with discriminating tests at the required owners, or an explicit owning-authority change to the acceptance contract. Do not solve this by adding more table comparisons.

### B2 — decision-brief attention lines omit required answer information

**Severity: blocker. Earliest owner: D4 renderer conformance to R190.** Location: `orchestrator/src/ssds/interface/render.py:874–884`, consumed at line 851; weak test at `orchestrator/tests/ssds/test_gate_lift_l8m_routes.py:384–401`.

R190 expressly includes the decision brief's attention lines in the surfaces showing outcomes/effects and required content, counted answer actor/content/force, and condition onset/remedy. `_attention_line` emits only id, target, materiality and `waits()`. For an answered no-judge condition, the executed probe shows answer id/outcome/remedy, but no actor, content digest or retention, explicit force, onset, or allowed outcomes/effects/required `content_ref`. Before an answer it emits only id/target/materiality. Its current test asserts just materiality and “WAITING: answered by”.

The inspector core does contain the richer answer object; this is a narrower missing consumer, not a claim that the data are unretained or absent everywhere. Reuse the one attention owner's projection on the promised brief surface, respecting inert rendering. If a compact routed summary is intended instead, reconcile R190 explicitly rather than treating missing fields as implemented.

### N1 — supplied mutation result was not fully reproducible

**Severity: note; evidence unresolved. Earliest owner: D4 qualification harness/evidence.** Location: supplied `scratch-l8m-build-2026-11-16/mutants.py`, `MUTANTS` and `main`.

My run of the supplied runner on a separate candidate copy returned exit 1: **40 faulty variants killed, `nonacting_counts` survived, NOOP survived**. The author's current log reports all 41 faulty variants killed. I have not adjudicated this discrepancy after SC1's stop; it is not established as a counting bug or genuine oracle survivor. In-place rapid source rewrites and Python bytecode-cache reuse warrant checking, with fresh caches/process source verification and retained failing test output. The runner otherwise compresses outcomes to exception types and a final line; that is weaker evidence of the reason for a kill than full failure records.

The current runner guards against syntax/indentation failures, repairing the earlier reported malformed `correction_ignores_actor` mutant. Its `control_reads_the_owner` and `resume_gate_everywhere` failures are runtime errors, not assertion failures; they exercise actual broken consumer behavior. Some named model readings are deliberately narrow projections: e.g. `all_held` deletes escalation attention rather than implementing a complete alternative held-chain model. Their kills establish those discriminated consequences, not an exhaustive qualification of the named alternative.

### N2 — cost and final regression remain bounded/unclosed

**Severity: note, with required incomplete acceptance evidence still blocking closure. Earliest owner: D4 acceptance; production-scale cost qualification remains L9/L10/F1.** Locations: `attention.py:379–403` (onset), `attention.py:465–505` (historical classification), R192 regression.

Onset scans historical prefixes, and classification can derive historical workflows for answered notifications on every `/3` request. The code's memoization does not establish cold-history time/space bounds. I did not conduct production-scale cost qualification or claim the author's timings as my measurements. R183 explicitly defers runtime cost qualification; it is not independently a reason to reject the fixture-only build.

The full final SSDS suite was not rerun by me before the stop. The author's `635acbdf` log contains 183 module-OK lines and `DONE`; it is predecessor evidence, not final-tip execution. At my recorded inspection, the `1b2ee224` log had 54 OK lines and no completion marker. Core's installed-product check failed on unavailable network dependencies, as detailed below. These cannot be counted as completed final acceptance.

## Conformance and acceptance coverage at the stop

| Readings | Review result / limit |
|---|---|
| R181–R183 | Exact `/3` predicate; notification empty params and separate materiality; conditions appended outside base obligations; historical onset reads non-attention facts. Focused no-reentry/index/onset tests pass. No exhaustive frame/cost qualification. |
| R184 | Reviewed first-candidate/tie/acting/continuity/author-correction implementation and predecessor-state correction check. Focused force, correction-chain, integrated/nonacting-frame tests pass. Mutation discrepancy N1 prevents an unqualified all-mutants claim. |
| R185 | Reviewed schema member, step-1 activation and rebase pre-pass, object reference/retention path. Signed missing-content, extra-content, secret/reference and `/1`/`/2` refusal tests pass. |
| R186 | Traced held-head classification through ordinary, salvage and final-integration callers; reviewed nine-kind codes, historical notification lookup, PEM/fence/late membership and duplicate gate. FinalRound signed test passes. Genuinely ended PEM membership and exhaustive stale-base cases remain unprobed. |
| R187–R188 | Reviewed notification suppression, S-1 exception, persistent conditions and unchanged underlying waits. Focused tests pass. B1's per-kind/route omissions remain. |
| R189 | **SC1.** Literal implementation is insufficient against the actual admitted domain. Existing positive blocking-flag tests pass but miss the counterexample. |
| R190 | Inspector uses the owner and inert digest projection; condition entries remain visible. Decision brief fails B2. Merge/annotation/upgrade remain deferred as recorded, with no closure claimed. |
| R191 | Reran the reader search with both quote styles and target keys; inspected hits. No further “event absent because open attention absent” inference found in the searched surface. `unfloored_failures` now reads latched disagreement events. |
| R192 | Focused tests pass; acceptance is incomplete under B1 and N1/N2. No full-compliance claim. |

The reader inventory is retained at `/tmp/l8m-review-evidence/readers.txt`. It includes the new attention owner; legacy `_resolved_by_human` branches; Workflow's PEM duplicate removal and control gates; renderer ordering/waits/brief/core; and the existing `identities()` binding-index route. `dispatcher/checks.py`'s similarly named journal state is not a derived attention. This was a bounded source search, not a proof against arbitrary dynamically introduced readers.

| Owed tests | Executed/reviewed evidence and remaining distinction |
|---|---|
| T1 | Four signed kind categories; five helper-level categories; two table-only categories. Composite missing-kind mutant survives. **Not closed.** |
| T2 | Signed content/schema/reference/secret cases, both legacy step-1 cases, control content case pass. |
| T3 | Signed first/second/correction/foreign cases and withdrawn notification; injected tie/ended-condition/control cases. Genuinely ended PEM case remains missing. |
| T4 | Signed duplicates, identical bytes, mixed failure/salvage and valid multi-member tests pass. |
| T5 | Both stored seven-scenario goldens pass; materiality tests pass. I did not regenerate baseline goldens independently or establish the standing-plan transition. |
| T6 | Force/loss/frame/correction tests pass, predominantly synthetic derivation. This is not signed proof of every described transition. |
| T7 | Item/report/recurrence/refused-review/late-revert/S-1 and signed newer-external paths covered; held item chain and stale-binding origin omitted. |
| T8 | Four condition families have onset/readiness checks; cold/warm/no-reentry/index assertions pass. Genesis checks are bounded by whether a condition can exist there. Budget-rise case is omitted; the author's impossibility rationale was not independently established before the stop. |
| T9 | Predicate cases and question-based journal gate pass; SC1 escapes both. Required challenge-plus-journal composition lacks a test. |
| T10 | Inspector outcomes/answer/conflict and latched-event tests pass; decision-brief assertions are insufficient under B2. |
| T11 | Rerun inherited `/3` PEM/fence/late/settlement tests and helper-level ended-fence cases pass. Ended PEM gap remains; full inherited SD-204 coverage not independently rerun. |
| T12 | Both seven-scenario goldens and signed legacy content/code cases pass. No exhaustive legacy-equivalence conclusion. |

For `/1` and `/2`, source inspection found explicit guards around the widened identities, counts, codes and renderer projections; journal gating is `/3`-only, although the method now requires its workflow argument. The two declared every-system changes remain the static schema member and R191's correction. I found no additional byte-level regression in the exercised scenarios. Integrity/delegate floors, standing-plan transitions and more historical/control states are outside those goldens; the stop precluded the planned expanded differential and independent baseline regeneration.

## Executed evidence

Python: `/tmp/claude-1000/ssds-runtime-20261115/bin/python`. Unless specified otherwise, commands ran in the disposable candidate's `orchestrator/` with `PYTHONPATH=src`.

| Command / probe | Result |
|---|---|
| `python -m unittest tests.ssds.test_gate_lift_l8m_admission tests.ssds.test_gate_lift_l8m_derivation tests.ssds.test_gate_lift_l8m_routes` | **119 tests, OK**, 66.833 s. |
| Separate derivation/routes run | **78 tests, OK**, 8.847 s; overlaps the 119, not additional coverage. |
| Same three modules with reviewer missing-integrity/delegate-kind mutation | **119 tests, OK**, 73.099 s: mutant survived. |
| Supplied `mutants.py` on `/tmp/l8m-mutant-review/orchestrator` | 40 killed; `nonacting_counts` and NOOP survived; runner exit 1. |
| `/tmp/l8m-review-evidence/probes.py` with `PYTHONPATH=src:.` | Signed SC1 trajectory and brief projection observed; exit 0. Initial launch without `.` in `PYTHONPATH` failed at import before executing either probe, then corrected. |
| Root `python -m unittest discover -s tests` | **435 tests, OK, 3 skips**, 35.761 s. |
| Root `python orchestrator/scripts/run_core_tests.py` | **363 tests passed** in other modules; installed-product setup failed before its tests. Wheel/sdist build isolation tried to fetch `wheel`, DNS/network unavailable. No installed-product acceptance claimed. |
| Root `python -I qualification/ssds80/models/run_models.py --seeds` | Exit 0; **191 attention cases, zero settled misses, zero unreproduced refuted readings; seeds OK**. Other historical/alternative readings intentionally report misses. Model success is not real-owner qualification. |
| `python source/project_engineering_memory.py /tmp/l8m-review-evidence/accepted-pem.md` | Valid schema 1, 5 families, 0 notices. |
| `git diff fe273e90 HEAD --check`; candidate `git status --porcelain` | Clean whitespace and no tracked/untracked changes in the candidate checkout at the check. |

Logs are `/tmp/l8m-review-{focused,derivation-routes,blindspot,mutants,probes,protocol,core,models}.log`. Durable discriminating observations are above and the SC1 reproduction is below. Log SHA-256 bindings:

```text
focused           ee1d2cb55a0d7215ab6c517a4512dafa3bfd02d75f221c4befe4bebce3746279
derivation-routes a5ae3ac22cf54f089098a62c90bec0ebef5df266b9dbd087c9cdd300c4797989
blindspot         4c8410596ed4f036d2dfb2e82f17922b677fa4276496754ec663c144051b8fd3
mutants           48d92bb0bd101146d5d9e3372fac946e447ad90156b97f709966a1cbcaa005a9
probes            abad9d559c4fa5697f9b1979dc448d33235a6557fce473ec49c7b0a011c51468
protocol          364ab20e1960259eb5f2ad123313ed2e88f9382af08f159fc0a43052a2b5a0d4
core              41d015d42b7289eaaa258702493c5feadd5986bf3b84fa969201d560f5c1cf78
models            c325e48e72489dd1276f3990b84b8030006863a50f711c8e9b8ce868fec12071
```

Supplied evidence was read as claims: author notes, same-family recheck, mutation source/current log, and predecessor/final-suite logs. The current mutation source SHA-256 is `4bc346c850957c0f5954a7f538e27a82ee7cc5bb10143c6d43da3e265db7c04b`; author's final mutation-log SHA-256 is `90a8b68d9142233fc19861d0094fcd98f9af6487328e5d58a3b115fdb68c5d6e`. The completed predecessor-suite log SHA-256 is `77704347f9f8188a49af2e1c8fb480967680a3f421a2ee435400dba83f38b544`. The in-progress final-suite snapshot had SHA-256 `87b1e403cee80f320de4b40663802482923423643f9275b08ec31a219bdd7b6a`; later growth is not evidence this review observed completion.

## Project memory and review limits

The detailing explicitly binds PEM, so I independently resolved the project-designated integrated publication line: cloned `origin/main` is `af02a1ac6236e51e99fec3b981f88c0fa3317699`, with PEM blob `e389eea6f0820760d7fe8e0b9ea1d7e4b923b621`, matching SD-144's accepted publication. I validated an extracted copy and searched all five family metadata records, not only the summary. Candidate-root PEM is inherited protocol-project content, not a validated overlay over this SSDS base; it was not composed or treated as accepted local memory.

```yaml
pem_basis:
  accepted_project_state: af02a1ac6236e51e99fec3b981f88c0fa3317699
  accepted_pem: "hjin98/scientific-software-development-system@af02a1ac6236e51e99fec3b981f88c0fa3317699:PROJECT-ENGINEERING-MEMORY.md"
  candidate_overlay_semantic_candidate: NONE
has:
  - id: DS-001
    disposition: APPLICABLE
    reason: External evidence caution about model/table proxies; independently tested real Admission and consumer behavior.
  - id: FF-001
    disposition: NOT_APPLICABLE
    reason: No immutable protocol fallback publication in this review.
  - id: SP-002
    disposition: NOT_APPLICABLE
    reason: No successor protocol bootstrap or self-reference publication.
  - id: SP-001
    disposition: NOT_APPLICABLE
    reason: No protocol package routing repair or generated distribution change.
  - id: PC-001
    disposition: NOT_APPLICABLE
    reason: No historical protocol profile replacement; source-project authority is not imported through memory.
```

The accepted PEM is explicitly UNINITIALIZED for local project history, with external entries; its absence of local entries is not evidence of no relevant prior issue. Bounded historical context was the named detailing/closeout, stakeholder decisions, four-commit build range and supplied same-family recheck. I did not conduct unrestricted historical archaeology, external issue searches, or a full re-review of the older architecture.

**Material unexamined areas:** complete final SSDS regression; final installed-product Core tests; package/snapshot parity beyond the unchanged-file boundary; production execution, automatic suspension, re-suspension and new-attempt execution; live-ledger qualification; cost/scaling under long real histories; exhaustive frame/loss/withdrawal combinations; fully signed T1 cells for every kind; missing T7/T9/T11 compositions; baseline golden regeneration and expanded legacy differential; adjudication of N1. Required missing checks remain blocking, not waived by the stop or this report.

SD-217's merge representation and SD-218's production suspension/execution are deliberately deferred, not new defects attributed to this build. Their deferral does not excuse an incorrect predicate/gate within L8m.

## Required disclosures

**Material findings, including tools/agents:** SC1, B1, B2 and N1/N2 above. No agents were launched. No empirical scientific result about a physical system or scientific model was found; these are governance-software behavior and evidence/inspectability findings. No findings are hidden in tool-only output.

**Realized results / null envelope:** yes—this review ran and reviewed executable tests, signed Admission/journal behavior, mutation trials and model qualification output, and prepares bounded implementation-gate evidence. Examined: the exact candidate range, selected canonical semantics, its new attention/Admission/render/journal owners, focused tests and the listed regression/model checks. Material unexamined areas are enumerated above. Materiality was judged by whether behavior could release work despite an unresolved required decision, change an allowed human response or identity, hide required answer evidence, or falsely close an owed acceptance condition. No claim of no defects outside that envelope follows from passing tests. No D1/D2 scientific authority was relied on for a scientific conclusion; D1/D2 labels in fixtures are software test data.

**Variants / selection / lineage:** the local production-code execution population comprises one unmodified submitted candidate, 41 supplied faulty-source variants, one comment-only NOOP control, and one reviewer composite two-branch mutant: **44 source configurations**, with repeated baseline runs counted once. The two bespoke probe scenarios test the selected candidate and do not create extra product configurations. The supplied model runner additionally evaluates fixed settled and alternative readings: at least 24 attention-model readings (settled plus the 23 named rejected readings); I did not enumerate a whole-run unique reading count across its other modules. Those are separate semantic models, not additional production implementations or independent trials.

The criterion was conformance/falsification against the fixed owners; no best-performing candidate was selected and no production repair was made after seeing results. Existing authored tests were reused, so they are not held-out evidence. The SC1 input and composite mutant were chosen after source/coverage inspection; they are explicitly exploratory. The build has four known commit snapshots and prior review/repair history, but I executed only its final tip and the disclosed mutations. The author's earlier uncommitted attempts and full search history are unknown; four commits are a lower bound on recorded build snapshots, not the complete search count. No statistical independence, general defect rate, or pre-specified validation claim is made. No delegated or resumed agent lineage exists in this review.

## SC1 reproduction

In the exact candidate clone, save the following outside the repository and run from `orchestrator/` using the Python above and `PYTHONPATH=src:.`. This uses existing fixture setup, real signed Admission and the real journal methods; it edits only disposable fixture products/home state.

```python
from ssds.derivation import resumption_blockers
from ssds.dispatcher.journal import Journal
from ssds.ledger.read import record_violations
from tests.ssds.test_gate_lift_l8m_admission import Ledger3
from tests.ssds._fixtures import record

c = Ledger3('runTest')
c.setUp()
try:
    c.accept_plan()
    o = c.item_obligation()
    issued = c.issue_for(o)
    anchor = c.raised('FINDING', materiality='ROUTINE')
    ch = c.bind(record(
        'CHALLENGE', target={'record': anchor['id']},
        fields={'blocking': False, 'serious': True,
                'inquiry': 'CONFIRMATORY'},
        reason=['AUTHORITY_DEFECT']), issued)
    assert record_violations(ch) == []
    result = c.admit(c.signed(issued, [ch]))
    assert (result.decision, result.refused, result.reasons) == ('ACCEPT', (), ())
    w = c.w()
    task = issued.envelope['task_id']
    assert ch['id'] in w.s.records
    owed = [x.kind for x in w.obligations
            if x.target in ({'record': ch['id']}, {'report': ch['id']})]
    assert 'ADJUDICATE' in owed and 'HUMAN_ATTENTION' in owed
    assert resumption_blockers(w, task) == ()  # observed defect
    j = Journal(c.home, 'demo')
    j.intent(task, o.id, w.s.n, w.s.h.chain.entries[w.s.n].digest)
    j.issued(task, {'envelope': issued.envelope, 'signature': issued.signature})
    j.handed(task)
    j.suspend(task, 'Serious Challenge')
    j.resume(task, w)                          # incorrectly succeeds
    assert not j.suspended()
finally:
    c.doCleanups()
```

Revisit this decision after the owner resolves SC1, the resulting candidate is rebound, B1/B2 are closed, the mutation discrepancy is adjudicated and required final regression is available. No repository authority or acceptance record was changed by this review.
