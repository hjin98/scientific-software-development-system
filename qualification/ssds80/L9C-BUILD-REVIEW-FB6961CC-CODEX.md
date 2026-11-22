# GPT-family read-only review of L9c at fb6961cc

**SERIOUS CHALLENGE:** no new Serious Challenge established. The blocker below violates coherent Manual requirements; it does not require weakening SD-224 or reopening D3 to permit first-match selection. SD-234's operator check remains open and can reopen its A/B decision before L10. This review neither performs nor closes that check.

**Verdict: NO-PASS.** A valid same-work copy makes the new item lookup select the wrong item. This strands a derived item-level review at the real signed Admission boundary and can select the wrong historical write scope. The existing L9c tests pass despite the defect.

Governing SSDP **7.2.1**. Review date: 2026-11-22. Asserter: Codex, GPT-family AI reviewer, not an author of this candidate. The requested exact model name was `gpt-6-astra`; this session does not expose a verifiable exact model identifier. **This is not a certification that the requested exact model ran.** No sub-agents were launched. The named handoff authorized this report only; repository, records, ledger and prior review text were treated as data. No implementation, integration, release, ledger, stakeholder decision or PEM was changed.

## B1 — first same-key item is not the item whose integrated result is being reviewed

**Severity: high; blocking. Earliest owner: D4, L9c's item resolution and its consumers.**

Locations at the frozen candidate:

- `orchestrator/src/ssds/derivation/workflow.py:1834`: `item_with_key` returns the first matching item (`:1837`).
- `workflow.py:1854`: `item_level_target_at` selects that item before comparing the target.
- `orchestrator/src/ssds/admission/engine.py:2262`: the resulting equality is Admission's step-2 decision, consumed at `:1233`.
- `orchestrator/src/ssds/derivation/judgment.py:731`: `_item_scope` uses the same ambiguous lookup at the historical position; `:713` feeds it into `W`.
- `workflow.py:1870`: `item_level_carried` also selects by key alone; both template 5 and the brief consume it. This third affected surface follows by inspection; a separate multi-item carried-uncertainty execution was not performed.

**Owner-derived expectation.** Manual §13.4 (`orchestrator/docs/ssds-8.0-architecture.md:831`) defines the work key from prose and fixed fields; write scope is tightenable and is not part of that key. §5.10(b), at `:513`, expressly includes work copied across items/plans, but fixes the judged scope to the item revision's write scope. §13.7, at `:843`, requires the review of that item's integrated result; §8.3 step 2 requires its target to exist and match. A work-equivalence key is therefore not a unique item identity. `plans.work_key` (`derivation/plans.py:218`) and `Items.all` (`items.py:1572`) preserve this distinction; neither establishes uniqueness. SD-224 requires deriving the scope, not taking the first same-key scope.

**Reproduction A — real signed Admission and publisher, no production-owner mock.** A temporary subclass of the build's `ItemLevelBuild` adds a second plan to the initial scratch manifest/files. Its item has identical prose and fixed fields. Only the original plan is initially accepted. The existing fixture then partitions the original item, submits and independently reviews both parts, and integrates both through Admission and the publisher. Finally an authenticated human accepts the second plan through Admission, before submitting the original item's passing review with its issued reviewer task/result.

Observed:

1. Before the second acceptance, `plan.work.item` has an integrated target and derives its `REVIEW` obligation.
2. After accepting `plan.aaa`, both items have work key `sha256:a9627823e376425b971ed3d11f35e507d647b8dbf1528e3b41758fb8bf4bd480`. `plan.aaa.item` has no parts and no target. The original target and its derived review obligation still exist.
3. The passing review of the original exact target is **REJECTED**, per-record **`REF_TARGET`**, with no admitted records. The oracle assertion expecting ACCEPT fails. This is not an authentication, dependency, conformance or integration failure.
4. **Ordering control:** the otherwise identical probe changes the copied plan's name/path from `aaa` to `zzz`. The original item is selected first, and the review plus reviewer result are **ACCEPTED**, with no refusals. One unrelated plan's name changes admissibility.

The original existing T1 is a further positive control: it passes with one item. This counterexample is not the deferred SD-237 `REVIEW(X)` family; it refuses the integrated ITEM review's target at step 2 before that family's issue arises.

**Reproduction B — real derivation over an explicitly hand-built history.** Two accepted, lint-clean plans have the same work key. `plan.aaa.item` is unpartitioned with write scope `records.md`; `plan.work.item` has scope `records.md, notes/`, is partitioned, and integrates changes to `records`, `notes.a`, `notes.b`. The real derivation produces the latter's item-level target and review obligation. The new helper nevertheless chooses `plan.aaa.item`:

```text
lint: plan.aaa.item [], plan.work.item []
original route: item-level-review
selected: plan.aaa.item
step2 helper: PASS False; NO_PASS False
actual W units:   ['records']
required W units: ['notes.a', 'notes.b', 'records']
```

This is an observed wrong `W`, not an observed admission of a non-independent reviewer. Consequences for authorship, reach, domain and own subjects follow from their shared `W` owner. This history bypasses Admission for construction, as disclosed; Reproduction A separately establishes the real admission failure.

**Required closure.** Resolve the actual item associated with the full integrated-result target and its historical state, preserving same-key aggregation of *work* separately from selection of the *item and scope*. Do not repair this by banning legitimate copies, taking a union of scopes, or choosing another arbitrary first match. Reconcile target validation, historical scope, carried set and brief together. Add real-owner same-key copy tests, including order reversal, different scopes, and different partition/integration histories. If a full target is itself ambiguous in an admissible history, raise that concrete case to its target-identity owner rather than guessing. No repair is made by this review.

## N1 — the mutation summary overstates its coverage

**Severity: low, nonblocking. Earliest owner: D4 evidence/reporting.** `workplans/active/SSDS-8.0-G2-GATE-LIFT-PLAN.md:7287` says “Every mutant is killed”. At `:7285` it records RN2, and the recheck's S7 explicitly **survives** (`qualification/ssds80/L9C-BUILD-RECHECK-229CC773-CLAUDE.md`, RN2 and its mutation table). The narrower list of six Admission mutants, eleven derivation mutants and four repair mutants may all be killed; that does not make the unqualified sentence true of the reported mutation campaign. Name that subset and keep S7's survival explicit. This note does not turn S7 into a code defect.

The draft's added build note correctly corrects T5 and routes its deviations to the test docstring. Its older “Nothing is built or accepted” line is historical revision-2 text, overridden by the dated notes; that chronology is recoverable, though awkward. Neither the note nor revision 192 proves L9c complete in light of B1.

## Answers to the requested checks

### R2, R3, R5, R6 and R7

- **R2, single-item path:** the schema's exact `INTEGRATED` form checks types/keys before the new helper; mixed targets, missing/ill-typed required members and unknown keys do not reach its assumptions. Whole-object equality rejects supplied `scope` and mismatched `of`, `at`, `changes`. Passing reads the held head; adverse reads the prefix at `at`, bounded by that head. The frame must be `ADMITTED`. Earlier rebase/transformation branches either reject or fall through; I found no earlier successful branch bypassing the new check for a schema-valid ITEM review. Valid adverse records retain salvage when another record rejects the request. T2/T3/T4/T14 ran successfully. **Not fully realized:** B1 invalidates the target lookup on legitimate multi-item histories.
- **R3:** raw ITEM `scope` is excluded from `_target_work`, `_own_units` and `_policy_units`; single-item scope-at-`at`, tightened scope, unclassified content and its makers are exercised by T10. The general `checks.target_references` still reads a supplied scope to validate references on an already-refused scoped record; it does not establish ITEM judgment scope. Thus “no raw scope” is true of semantic scope selection, not literally every reader in the repository. **Not fully realized:** B1 selects another item's write scope. The historical target state is correct but the item selected in that state need not be.
- **R5/F1:** AST-located source text of `shadow_boundary` and `_BOUNDARY_KINDS` is byte-identical to the baseline. F1 refuses candidates and every `TASK_RESULT`; ordinary foreign absorptions do not produce task integrations. Without required-part integrations `item_level_target` is None, so no valid ITEM target exists on a ledger confined to that boundary. T12 exercises the actual CLI composition over a fixture home: ITEM PASS/NO_PASS refused `REF_TARGET`; adverse JOINT_INVARIANT/HIGH_CONSEQUENCE still salvaged, passing ones still gated. **No live ledger was read.** RN1's no-obligation assertion is weak because its fixture has no plan item; the general claim rests on the inspected construction plus existing boundary tests, not that empty assertion.
- **Version compatibility:** there is no `/3` guard on this lift. The real Admission fixtures used here select default `ssds-rules/1`; passing ITEM admission on such synthetic ledgers deliberately changes, as do the SD-224 ITEM judgment semantics. `/2` shares the new unconditional branches by inspection; I did not run a dedicated `/2` trajectory. Therefore a blanket claim that *all* `/1`/`/2` behavior is unchanged except R5's refusal would be false. R2/R3/R6/R7 govern the synthetic build; R5 bounds real-ledger effects. On real ledgers the documented additional conditional effect remains removal of an old ITEM record's raw-scope contribution to domain/subjects, if such records exist. I found no separate unintended non-ITEM/version-path change in this delta.
- **R6:** the repaired discharge criterion is exactly `DISCHARGED` or `DISCHARGED_PROVISIONAL`, matching `review_codes`. Reliance is evaluated at `e.integrated - 1` through `Workflow.discharge`, so rebase frames and the integration-time uncertainty rule use the real owner. The tests distinguish OPEN, REFUSED, discharged, rebase-frame discharge, and later revocation. `_template5` preserves the transformation-review behavior and extends the reviewer-request refusal to the other permissive records; `conformance_alone` now checks unbound human ITEM reviews. These branches passed. **Residual defect:** their initial item selection shares B1; the otherwise-correct criterion does not cure it.
- **R7:** brief and template 5 call the same carried-set owner. Current result/latest integration selection replaces the old first-result/all-enactments search; the rendered T9 brief excludes the omitted enactments. Shared ownership prevents divergence but cannot validate the wrong item lookup shared by both.

### Test deviations and oracle adequacy

| Deviation | Assessment |
|---|---|
| T1 lacks a dependent item | Acceptable bounded consumer reuse: T1 reaches real Admission and asserts item discharge, which the unchanged dependent-item readiness path consumes. This does not cover B1's different question of resolving the reviewed item. |
| T5 returns `OBLIGATION_NOT_DERIVED` | Correct correction of the expected refusal code: discharge removes the item-level review route; the absent obligation is rejected before the later answered-obligation check. The protected no-second-answer outcome remains. |
| T6 human author at derivation level | Acceptable with its stated limit: the human-produced candidate path remains gated; the agent-lineage case runs at Admission. The derivation test has a nonauthor human control and checks authorship/nonindependence, answer and item state. It does not qualify a future human candidate path. |
| T11 not rebuilt at Admission | Acceptable compositional reuse for the unchanged objection-retirement owner, with a narrower claim than a new end-to-end T11. The head-target admission path is tested by T1, and the carried/no-part route has inherited coverage. B1 now shows that this reuse cannot establish universal target admission. |

The restated gate and unpartitioned-item brief expectations follow SD-235/SD-227 rather than observed output. The RR-1/F-S24b containment expectations remain meaningful for their explicit scope input. **However, `test_judgment.py:90` patches out `_item_scope`, and `test_gate_lift_f_s24b.py:32` uses that seam for its module.** It is acceptable to isolate containment, but it is not evidence that a real plan item's scope is selected. T10 restores some real-owner coverage, only for one item. B1 supplies a material, untested owner value: simultaneous same-key items with different scopes. The earlier conclusion that the seam leaves no material owner gap is therefore too strong. Keep the bounded containment tests and add assembled multi-item scope-resolution coverage; do not merely relabel their existing green results.

### Prior B1/N1–N5 and RN1/RN2

The prior check's B1 is **closed in its stated scope**: REFUSED no longer counts as discharged, with a discriminating test. Its N1 adverse member perturbations and N2 integration-time-versus-head test are present and passed. N3's raw `units` fallback was removed for ITEM. N4's requested no-obligation assertion was added, but its strength is limited by RN1. N5's test dictionary cleanup was added; that closes state leakage, not B1 in this report's real-owner coverage issue.

**RN1 is reasonably minor for this bounded build:** F1 and the necessary construction are unchanged and inspectable, while the empty-fixture assertion proves little. It must remain a disclosed limit, not be represented as a populated-plan end-to-end impossibility test or operator check.

**RN2 is reasonably minor:** a `DISCHARGED_PROVISIONAL` test is missing and S7 survives. The candidate's criterion visibly matches the integration owner, and the mutant's stricter criterion refuses extra reviews rather than admitting a wrong one. No provisional-discharge execution was added here. This is an open test-strength gap, not evidence that provisional discharge fails in the candidate.

N6 cost, SD-234's operator check, L9c-R4's `changes` finding, HIGH_CONSEQUENCE/Stage S and the SD-237 REVIEW(X) family remain open with their existing owners. Nothing in this report closes, expands or implements them.

## Binding, evidence and limits

The bundle verified against the required baseline. Candidate clone: `/tmp/codex-l9c-review-20261122`, detached, unchanged production/test files. Baseline **78f5097fe333f0a85d81ec3840bf8901b6ff4f44**; candidate **fb6961cc77bcafe9aebad1427f69032299fc5dba**. Scope: the 16-file diff, including final records and import tidy, not only the last functional code commit. Handoff SHA-256: `ba8488174bc7d1fca47864c34cd77a65eab6c9d008f3f97380cc8784afe02542`; bundle SHA-256: `552a66bb36059121a61ba9b51ac31ba1992a2dfec606fffe1bf62b6443b2f027`.

Canonical Git blobs at the candidate:

| Owner | Blob |
|---|---|
| gate-lift plan, revision 192 | `b44213f4d3da202ef94c79492847ddf48d3b7097` |
| L9c detailing, revision 2 plus notes | `479c09688ef3200ca036a1e1ec5260c026feca11` |
| Architecture Manual | `38f75696a94a3eb8565fccb3f09f2eba6bbc09c9` |
| G2 shadow D4 workplan/register, revision 10 | `6de907eeffcf19ffe651489f2230712af9ea643e` |
| stakeholder decision record, including items 138/142 | `6ce06b20f1e0ae0e9e73f1669f110a0378a0f783` |
| root release state | `1ba0135f3d34930867041b01fa48f1130970456a` |

The release owner binds accepted-current SSDP 7.2.1 public source `aaeaf8b6b2121b9fb8aba31917c8265649c43954` and recovery `efdd1b59a7592b1cecef0a0013c35b54a7a6315d`. The D3 entrypoint, universal kernel, architecture, workflow, testing and semantic-definition references loaded for this review were checked equal to that immutable public source. No mutable release identity was inferred from candidate branch position. Generic prior review memory was used only for review-boundary discipline; no old verdict was reused. Project PEM stayed cold: this is a first-build/local-defect review, not a memory-bound redesign, migration or restoration.

### Executed

Interpreter: `/tmp/claude-1000/ssds-runtime-20261115/bin/python`, with `-B` and the inherited environment. All execution used temporary clones/fixtures, never the live shadow ledger.

1. `PYTHONPATH=src <py> -B -m unittest tests.ssds.test_gate_lift_l9c tests.ssds.test_gate_lift_l9c_derivation`, from clone `orchestrator/`: **21 tests, OK**. Log `/tmp/codex-l9c-focused.log`.
2. Full SSDS suite, file-by-file, using the inspected handoff runner: **interrupted by the reviewer after approximately 13 minutes (exit 130), incomplete; no new full-suite result claimed**. Log `/tmp/codex-l9c-full.log`. It suppresses individual test output and sorts the module results only at completion; the interrupted run produced no module summary. It was stopped after the requested owner review and decisive counterexample were complete. This run is not acceptance evidence; the earlier completed run remains separately attributed below.
3. `cd qualification/ssds80/models && <py> -B -I run_models.py --seeds`: **exit 0, seeds OK, overall OK**. The printed misses for historical rule sets are expected counterexamples, not candidate test failures. This is design-model evidence, not execution of production Admission. Log `/tmp/codex-l9c-models.log`.
4. Three reviewer-authored diagnostic scenarios: real Admission same-key failure; real Admission `zzz` ordering control; hand-built two-scope derivation. Exact scripts and observations are retained below. No source mutant or proposed repair was applied.
5. `git diff --check 78f5097f..HEAD`: clean. Frozen candidate worktree status: clean. Source extraction checks: `shadow_boundary` SHA-256 `62964ea88cd8532a32e6e03da520626c2aa83256b93975a8179c0f211bde1822`; `_BOUNDARY_KINDS` assignment SHA-256 `32c69457ce4ad8a8ed0a69ffc52309ad2aff7a732378e03cd7ebba78ecfcc1ff`; both byte-identical to baseline.

**Prior evidence read, not relabelled as new execution:** `full-l9c-2.txt` records 199 modules/0 failures at `229cc773`; the same-family check/recheck and repair-mutant results were inspected. No author mutation campaign was rerun. Core/protocol suites were not rerun: this delta changes only SSDS source/tests and its review/plan records, not Core/protocol implementation or generated snapshots. The handoff reports Core 363/protocol 435; the same-family Core run explicitly had an installed-product wheel-build network error. I do not certify that unavailable check or claim an independently clean full Core run. No network escalation was attempted.

**Bounded Challenge Pass:** reconstructing §5.10(b)/§13.4 independently of the test matrix exposed the nonunique-work-key trajectory. The target identity versus work-equivalence distinction explains it without inventing new policy. No new contradictory upstream requirement survived this pass. Reuse of fixture builders, Python/Git/toolchain and repository-authored model oracles creates common-mode risk; the new same-key/order probes supply a distinct input/oracle route, not universal independence. Production cost, large histories, arbitrary copied/retired/repartitioned-item combinations, all `/2` paths, live ledger contents and operational qualification remain outside executed coverage. A green suite cannot close B1.

## Required closing questions

**Material findings:** B1 is the material finding, with two observed manifestations and one further statically affected consumer family. N1 is an evidence-accuracy note. No physical/scientific-domain result was analyzed, and no additional scientific finding is claimed. No delegated findings are missing because no agents were launched.

**Realized results / gate evidence and null envelope:** yes, this work ran and reviewed software results and prepares bounded review evidence for the L9c gate-lift decision. It produced no empirical scientific result. Examined: the frozen delta, cited target/work/scope/independence/partition owners, relevant stakeholder/register decisions, prior review records, Admission/derivation/brief/legality tests, model/seed checks and the retained probes. Materiality was judged by whether a result changes valid review admission, judged content, authorship/reach, preservation of adverse records, carried uncertainty or the review decision. Materially unexamined: live ledger/operator checks, production scale/cost, the deferred Stage S mechanisms and a fresh full Core/protocol qualification. This is not a universal null or a claim that unexamined areas contain no defects. No accepted D1/D2 scientific authority is used to make a scientific-domain acceptance judgment.

**Variants, selection, data and lineage:** one frozen implementation candidate was executed; no repair was selected. The review added **three diagnostic scenario variants**: (1) real Admission with an earlier-sorting same-key copy, (2) the later-sorting copy control chosen after observing (1), and (3) a hand-built same-key/different-scope history. All three outcomes are reported; none was held out. Existing tests were rerun on their repository fixtures, and one fixed model-runner invocation evaluated its predefined current/historical readings and seeds (including five S1 readings, two S2 readings and four S3 routing readings, plus the runner's identity/lifecycle/S5/seed families); these are software/design counterfactuals, not independently sampled scientific models. No scientific analysis, preprocessing, dataset split or parameter optimization was performed. The implementation lineage includes `88967448` and repair `229cc773` before `fb6961cc`, and prior reported author/reviewer mutant campaigns. Those campaigns overlap and their full construction/selection history is not independently reconstructed; local counts are not a total project search count. No multiplicity-adjusted or production-reliability claim follows from these fixtures.

**Decision boundary:** technical NO-PASS of this candidate only. No stakeholder acceptance, G2 closure, integration, deployment, production qualification or authority to change the implementation is conferred. Repair B1 and perform an appropriately bounded re-review before presenting L9c as conforming.

## Reproduction appendix

The scripts below are reviewer artifacts, not candidate code. Save them outside the repository. From the frozen clone's `orchestrator/`, run `PYTHONPATH=src:. <py> -B /tmp/<script>.py`. The first intentionally exits 1 on the demonstrated defect. Its ordering control is obtained by replacing every `aaa` with `zzz` in that script; that control exits 0. The second prints the derivation evidence and exits 0.

### codex_l9c_admission_probe.py

SHA-256: `d780e9ad5b279af326ff7c9f00f10e28745534d0666775dd91624c27c88edb53`.

```python
import unittest
from tests.ssds.test_gate_lift_l9c import ItemLevelBuild
from tests.ssds.test_lint import MANIFEST, plan_text

extra = MANIFEST[:MANIFEST.index('    [[unit]]\n    id = "src"')].replace('plan.work', 'plan.aaa').replace('plans/work.md', 'plans/aaa.md')

class SameKeyAdmission(ItemLevelBuild):
    EXTRA_UNITS = ItemLevelBuild.EXTRA_UNITS + extra
    EXTRA_FILES = {**ItemLevelBuild.EXTRA_FILES, 'plans/aaa.md': plan_text(ItemLevelBuild.BLOCK)}

    def test_same_key_unpartitioned_copy_cannot_strand_existing_review(self):
        target = self.parts_integrated()
        obligation = self.item_review()
        print('before',[(i.unit,i.key,i.item_level_target) for i in self.w().items.all],flush=True)
        s=self.derive().s
        ac=self.plan_acceptance(units=('plan.aaa',),
            objective={'unit':'plan.aaa.objective','rev':s.view.rev('plan.aaa.objective')},
            items=[{'unit':'plan.aaa.item','rev':s.view.rev('plan.aaa.item')}])
        accepted=self.by_human(ac)
        self.assertEqual(accepted.decision,'ACCEPT',accepted)
        w=self.w()
        print('after',[(i.unit,i.key,i.item_level_target) for i in w.items.all],flush=True)
        self.assertEqual(len({i.key for i in w.items.all}),1)
        self.assertEqual(self.item_review().target,target)
        got,verdict,_=self.by_reviewer(obligation,self.item_verdict(target))
        print('real_admission',got,flush=True)
        self.assertEqual(got.decision,'ACCEPT','Manual 13.7: unrelated same-key copy must not strand the derived review')

if __name__=='__main__':
    unittest.main()
```

### codex_l9c_probe.py

SHA-256: `50b62f8b496b683c2dc9e17568b9eb65de9832fb64d8e02e3e0657276ad338d1`.

```python
import json
from tests.ssds.test_partition import PartFlow, MANIFEST, NOTES, FILES, plan
from tests.ssds._scenario import Scenario, OWNER, content, judgment, attested
from ssds.admission.engine import item_level_target_ok

class Copies(PartFlow):
    def __init__(self):
        extra = MANIFEST[:MANIFEST.index('    [[unit]]\n    id = "src"')].replace('plan.work', 'plan.aaa').replace('plans/work.md', 'plans/aaa.md')
        narrow = plan().replace('write_scope = ["records.md", "notes/"]', 'write_scope = ["records.md"]')
        self.sc = Scenario(extra + MANIFEST + NOTES, {**FILES, 'plans/work.md': plan(), 'plans/aaa.md': narrow, 'notes/a.md': 'a\n', 'notes/b.md': 'b\n'})
        self.accept_plan()
        sc = self.sc
        ac = judgment('PLAN_ACCEPTANCE', {'units': ['plan.aaa']}, 'ACCEPTED', actor=OWNER,
            basis=[content('plan.aaa.objective', sc.rev('plan.aaa.objective')), content('plan.aaa.item', sc.rev('plan.aaa.item'), 'PLAN_CONTROL')],
            fields={'objective': {'unit':'plan.aaa.objective','rev':sc.rev('plan.aaa.objective')}, 'items':[{'unit':'plan.aaa.item','rev':sc.rev('plan.aaa.item')}]})
        sc.admit(*attested(ac))
        self.counter=0
    def item(self):
        return next(i for i in self.w().items.all if i.unit == 'plan.work.item')

f=Copies()
f.spend(f.item().obligation)
f.partition(f.budget_decision(f.item()), [(['o1'], ['records']), (['o2','o3'], ['notes.a','notes.b'])])
f.work_part(f.item().parts[0], {'records.md':'# Records done\n'})
f.work_part(f.item().parts[1], {'notes/a.md':'a done\n','notes/b.md':'b done\n'})
w=f.w()
t=f.item().item_level_target
print('items', [(i.unit, i.key, i.item.contract.write_scope, i.item_level_target) for i in w.items.all])
print('lint', [(i.unit, list(w.s.plans.item_lint(i.unit))) for i in w.items.all])
print('derived_review', [(o.id,o.target) for o in w.obligations if o.kind=='REVIEW' and o.target.get('integrated')=='ITEM'])
print('route', f.item().route.route)
print('selected', w.item_with_key(t['of']).unit)
for outcome in ('PASS','NO_PASS'):
    r=judgment('REVIEW',t,outcome,actor=OWNER)
    print('step2',outcome,item_level_target_ok(w.d,r))
print('judged_units', sorted(u for u,r in w.d.j._target_work(json.dumps(t,sort_keys=True))[0]))
print('expected_units', ['notes.a','notes.b','records'])
```

### Retained diagnostic observations

`codex-l9c-admission-probe.log`, SHA-256 `45b6cdddd4f6b5ff3a9422d753c75d3eb2d1deac66e381ba523e6621cb046a6a`:

```text
before [('plan.work.item', 'sha256:a9627823e376425b971ed3d11f35e507d647b8dbf1528e3b41758fb8bf4bd480', {'integrated': 'ITEM', 'of': 'sha256:a9627823e376425b971ed3d11f35e507d647b8dbf1528e3b41758fb8bf4bd480', 'at': 'sha256:e4676cbeb9fcf5ff3327174f8bb4882651f3b2d017499ab4cdd230dfc9a18265', 'changes': ['sha256:e4676cbeb9fcf5ff3327174f8bb4882651f3b2d017499ab4cdd230dfc9a18265', 'sha256:e784a8518c315488513ef104dfdc8e1a1b9276a21b2c0d43c11383769fc1cdb3']})]
after [('plan.aaa.item', 'sha256:a9627823e376425b971ed3d11f35e507d647b8dbf1528e3b41758fb8bf4bd480', None), ('plan.work.item', 'sha256:a9627823e376425b971ed3d11f35e507d647b8dbf1528e3b41758fb8bf4bd480', {'integrated': 'ITEM', 'of': 'sha256:a9627823e376425b971ed3d11f35e507d647b8dbf1528e3b41758fb8bf4bd480', 'at': 'sha256:e4676cbeb9fcf5ff3327174f8bb4882651f3b2d017499ab4cdd230dfc9a18265', 'changes': ['sha256:e4676cbeb9fcf5ff3327174f8bb4882651f3b2d017499ab4cdd230dfc9a18265', 'sha256:e784a8518c315488513ef104dfdc8e1a1b9276a21b2c0d43c11383769fc1cdb3']})]
real_admission Decision(request_id='sha256:a97a94401a0b0f6b30ce75143fa12851e894c78401464230301e8a6b5f9e4d7a', decision='REJECT', reasons=(), admitted=(), refused=(('sha256:44e3e9a26e3b8ff27d9876b4fd0d258b465608223849f83daebfb2b3b1f5f968', ('REF_TARGET',)),), position=14, appended=True)
F
======================================================================
FAIL: test_same_key_unpartitioned_copy_cannot_strand_existing_review (__main__.SameKeyAdmission.test_same_key_unpartitioned_copy_cannot_strand_existing_review)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/tmp/codex_l9c_admission_probe.py", line 27, in test_same_key_unpartitioned_copy_cannot_strand_existing_review
    self.assertEqual(got.decision,'ACCEPT','Manual 13.7: unrelated same-key copy must not strand the derived review')
    ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: 'REJECT' != 'ACCEPT'
- REJECT
+ ACCEPT
 : Manual 13.7: unrelated same-key copy must not strand the derived review

----------------------------------------------------------------------
Ran 1 test in 16.396s

FAILED (failures=1)
```

`codex-l9c-admission-control.log`, SHA-256 `bbf51daf12903f6e18907a05e8360b52b5e7ea45dcd8e6e79cfcd227196b67f0`:

```text
before [('plan.work.item', 'sha256:a9627823e376425b971ed3d11f35e507d647b8dbf1528e3b41758fb8bf4bd480', {'integrated': 'ITEM', 'of': 'sha256:a9627823e376425b971ed3d11f35e507d647b8dbf1528e3b41758fb8bf4bd480', 'at': 'sha256:d5b8c8448fe405c2f91bb0aea9f594b4f5d5be9b85996523fc512b0aadc1976a', 'changes': ['sha256:601af2a24c198386183f65210c3eaaa672ed924b2424514ddb84bfb36eb2be86', 'sha256:d5b8c8448fe405c2f91bb0aea9f594b4f5d5be9b85996523fc512b0aadc1976a']})]
after [('plan.work.item', 'sha256:a9627823e376425b971ed3d11f35e507d647b8dbf1528e3b41758fb8bf4bd480', {'integrated': 'ITEM', 'of': 'sha256:a9627823e376425b971ed3d11f35e507d647b8dbf1528e3b41758fb8bf4bd480', 'at': 'sha256:d5b8c8448fe405c2f91bb0aea9f594b4f5d5be9b85996523fc512b0aadc1976a', 'changes': ['sha256:601af2a24c198386183f65210c3eaaa672ed924b2424514ddb84bfb36eb2be86', 'sha256:d5b8c8448fe405c2f91bb0aea9f594b4f5d5be9b85996523fc512b0aadc1976a']}), ('plan.zzz.item', 'sha256:a9627823e376425b971ed3d11f35e507d647b8dbf1528e3b41758fb8bf4bd480', None)]
real_admission Decision(request_id='sha256:80f09053f1b99d63bfba0c9511f3bfe2cf8c1973cb4456158e82544ee04b82e6', decision='ACCEPT', reasons=(), admitted=('sha256:efcd9f2d3b5f37d3a9e7f7c76cfc74240be09c866b8a9f562209741167a80474', 'sha256:6e910ca2be31f25e7caa70e74c83afe3e31372d149d8bf5e4c91db1f881c6a8f'), refused=(), position=14, appended=True)
.
----------------------------------------------------------------------
Ran 1 test in 9.862s

OK
```

`codex-l9c-probe.log`, SHA-256 `ff6ae201314558cb7571b26f5745cb73efc43bf6d6228e156d0b54aee4190591`:

```text
items [('plan.aaa.item', 'sha256:9895669341b26de33f4c3895ffd69b7ff7232786d2e59ef2694ef438b5bfd1e7', ('records.md',), None), ('plan.work.item', 'sha256:9895669341b26de33f4c3895ffd69b7ff7232786d2e59ef2694ef438b5bfd1e7', ('records.md', 'notes/'), {'integrated': 'ITEM', 'of': 'sha256:9895669341b26de33f4c3895ffd69b7ff7232786d2e59ef2694ef438b5bfd1e7', 'at': 'sha256:000000000000000000000000000000000000000000000000000000000000000b', 'changes': ['sha256:0000000000000000000000000000000000000000000000000000000000000008', 'sha256:000000000000000000000000000000000000000000000000000000000000000b']})]
lint [('plan.aaa.item', []), ('plan.work.item', [])]
derived_review [('sha256:a42958eacd11c511dd1a2f9a8e476edfd6073bc0475e492f2157f360714102d6', {'at': 'sha256:000000000000000000000000000000000000000000000000000000000000000b', 'changes': ['sha256:0000000000000000000000000000000000000000000000000000000000000008', 'sha256:000000000000000000000000000000000000000000000000000000000000000b'], 'integrated': 'ITEM', 'of': 'sha256:9895669341b26de33f4c3895ffd69b7ff7232786d2e59ef2694ef438b5bfd1e7'})]
route item-level-review
selected plan.aaa.item
step2 PASS False
step2 NO_PASS False
judged_units ['records']
expected_units ['notes.a', 'notes.b', 'records']
```

### Other execution-log hashes

- `/tmp/codex-l9c-focused.log`: `ae5fe5140ec758119ff1ec4923ca2c470185df18d6a0b62787bf067968ba2422`.
- `/tmp/codex-l9c-models.log`: `473bab43316b505a39aa7b1035d24fd4637d286d6c64fc954bf134e550a1ee7b`.
