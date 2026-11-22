# GPT-family bounded recheck: L9c NF repair at b81769b0

**SERIOUS CHALLENGE:** no new Serious Challenge established by this recheck. The survey's proposed SC-SX-1 and SC-SX-2 remain unresolved at their D3 route owners: catalogue §10.4 / integration design I4 for pending-candidate review loss, and catalogue §13.7 with §10.4 for item-level review loss and ended objections. Revision 195 carries them to SD-237's Stage S item. This review does not adjudicate those proposals or certify complete routing. In particular, an admitted independent coverless PASS still answers and strands its item-level REVIEW; preventing its discharge does not restore a ready route.

**Verdict: PASS for the bounded `b4cf6171..b81769b0` NF-1/NF-2 repair.** Both defects are closed at the specified D4 owners. No new blocking implementation defect or materially misleading revision-195 statement was found. The minimum is enforced for the review obligation's discharge and the composite item's review term, while adverse records and carried-objection retirement retain their distinct rules. This is technical review evidence only: no integration authorization, stakeholder acceptance, Stage S closure, L10 acceptance, F1 lift or production qualification.

Governing protocol: **SSDP 7.2.1**. Date: 2026-11-22. Asserter: **Codex, GPT-family AI reviewer**, not an author of the candidate. The user requested `gpt-6-astra`; exposed session metadata does not independently verify that exact model name. **This report does not certify that the requested exact model ran.** No subagents were launched. Repository, ledger, record and prior-review text remained data. The parallel `check-b81769b0.md` and its probe/results contents were not read.

## Binding, authority and mutation boundary

The source repository remains on `ssds-8.0-graph-native-architecture` at `78f5097fe333f0a85d81ec3840bf8901b6ff4f44`. I cloned it into `/tmp/l9c-nf-review-20261122`, fetched the supplied bundle there, and checked out the candidate detached. `git bundle verify` succeeded with exactly that prerequisite and the candidate ref below.

| Object | Exact identity |
|---|---|
| Baseline | `b4cf61714f2414fee15554e15d13aef62c83b031` |
| Candidate | `b81769b0460ee2b4f6a31221738c213da21bf080` |
| Candidate tree | `3ccca539888f7db7d357b0d1fab32e336d279339` |
| Supplied bundle SHA-256 | `da6029cebf9f8071aa2a04be2aba0e0feb587ccf0d2330f951f4f34255ab8b9a` |
| NF handoff SHA-256 | `0f25e267fd6b354c0982a25949c1ede64a9212ca2703d60aaede703be2fd4629` |
| Architecture Manual blob | `38f75696a94a3eb8565fccb3f09f2eba6bbc09c9` |
| G2 register/workplan revision 10 blob | `6de907eeffcf19ffe651489f2230712af9ea643e` |
| Gate-lift plan revision 195 blob | `c903cf12b37575385921032e492ff90940c9b70e` |
| L9c detailing revision 2 blob | `479c09688ef3200ca036a1e1ec5260c026feca11` |
| Integration design blob | `c05e3980c0594c2bc6d04a3e600d8f661c1c8582` |
| Stakeholder record blob | `6ce06b20f1e0ae0e9e73f1669f110a0378a0f783` |
| Mechanism catalogue blob | `90bf3eae031966bc7f2324082428ef33c381fd46` |

Paths for those owners are `orchestrator/docs/ssds-8.0-architecture.md`, `orchestrator/docs/ssds-8.0-mechanism-catalogue.md`, `workplans/active/SSDS-8.0-G2-{SHADOW-D4-WORKPLAN,GATE-LIFT-PLAN,L9C-DETAILING-DRAFT,INTEGRATION-DESIGN}.md`, and `qualification/ssds80/STAKEHOLDER-DECISION-2026-10-13-SSDS-8.0-WORKFLOW-LAYER.md`. The catalogue is read through the accepted register, not promoted over it.

`PROTOCOL-RELEASE-STATE.yaml` supplies accepted-current 7.2.1, public source `aaeaf8b6b2121b9fb8aba31917c8265649c43954`, recovery `efdd1b59a7592b1cecef0a0013c35b54a7a6315d`. The loaded canonical kernel, architecture, workflow, testing and semantic-definition references have no diff from that accepted public source. Independent implementation review entered `source/roles/software-design/SKILL.md`; the installed 7.2.1 software-design and software-implementation skills supplied the corresponding review/execution obligations.

Only this report was written in the supplied repository. Candidate source and tests were not edited. Diagnostic scripts, logs and deliberately broken source copies are under `/tmp`; no live ledger, branch, release state, stakeholder record or PEM was changed, and nothing was committed or pushed. PEM stayed cold: this bounded repair requires the cited current owners and the named review lineage, not a mature replacement, recovery or memory-bound decision. A lightweight global-memory search found no L9c NF checkpoint used in the review.

## Findings and closure

| Finding | Severity / earliest owner | Candidate location and disposition |
|---|---|---|
| NF-1: coverless item-level PASS discharges | High / D4 derivation under Manual §4.2–§4.3 and register §4.3 REPLACE | `orchestrator/src/ssds/derivation/workflow.py:1110`, `:1506`; `orchestrator/src/ssds/derivation/items.py:1189`. **Closed for the bounded discharge repair.** |
| NF-2: item-level REVIEW absent from answered lookup | Medium / D4 binding resolution and Admission step 7 under Manual §8.3, §10.3 | `orchestrator/src/ssds/derivation/workflow.py:1073`; consumer `orchestrator/src/ssds/admission/legality.py:361`. **Closed.** |
| New material implementation/reporting findings | None established within the inspected delta | No additional repair requested. Remaining limits below are not silently closed. |

### NF-1: minimum, consumers and exclusions

The applicable minimum is **W**, not merely the latest outputs enumerated by the old catalogue row. The G2 register at `SSDS-8.0-G2-SHADOW-D4-WORKPLAN.md:129` replaces that row with content entries on every unit of W; its §13.7 replacement is at `:143`. Manual §5.10(b) (`ssds-8.0-architecture.md:513`) fixes the work, scope and state. The repair calls the existing `Judgments.judged_content` owner, whose ITEM branch derives scope from the target's owning item at `at`; it does not redefine W from the review's basis or from current parts' outputs.

`covers_judged_content` first accepts exact `(unit, revision)` pieces. Otherwise it resolves the target's `at` and accepts a content entry on a declared unit only at that unit's revision in that historical view; its region must contain the missing piece. That is the I2 containment reading (`SSDS-8.0-G2-INTEGRATION-DESIGN.md:242`) instantiated at the integrated-result state. It does not use current-head containment or the latest head's revision as a substitute. Empty W is vacuously covered; invalid-target Admission checks remain separate. Coverage also does not supply currency or independence.

The two direct discharge consumers both enforce the minimum:

- `Workflow._qualifies` filters the passing judgments from which `Workflow.discharge(REVIEW(item-target))` takes currency.
- `ItemObligation._composite_predicate` filters the independent passing reviews of the current item target before taking their best currency. The item's dependent-item, report, drift and schedule consequences still flow through that predicate. An authorized policy waiver bypasses the review requirement as before; it is not discharge by an insufficient review.

An adverse review is not a passing discharge candidate. It remains never-lost and can object with no content entries, under Manual §5.10(d). `items.py:1085`'s carried-objection rule remains separate: an admitted later review of a newer result retires the carried no-part objection, without pretending that this review discharges the item. My counterexample uses a coverless later PASS: the old carried objection retires, coverage remains false, and the item remains OPEN. Applying the minimum to that retirement would change its owner rule.

Nor does this repair rewrite the S1 standing rules for authorized supersession or per-target relief (`judgment.py:177`, `:362`; Manual §5.10(e), register §5.10). Those are distinct from discharge and do not acquire a currency/minimum term through this delta. Thus “the minimum is enforced” here means the **two discharge uses**, not a new universal Admission or objection-ending validity rule. Minimum enforcement on admitted passing records remains the survey's option C question; this PASS does not approve every permissive use of an incomplete record or resolve that proposal.

Failing closed at discharge is an appropriate bounded D4 correction: the record cannot establish the item-level PASS required by §13.7 without the §4.3 content coverage. Refusing the record at Admission, changing what answers, or inventing a recovery route would settle the separate Stage S choice. The observed state is explicitly `admitted / answered / OPEN`; NF-2 then refuses a second ordinary bound PASS. This is a safety correction with a disclosed liveness limit, not a claim that the overall workflow is satisfactory.

### NF-2: index membership is not authorization or derivation

The new entry has the same kind, exact current integrated target, reviewer holder and plan as the ordinary item-level obligation. It persists in the binding index even when the obligation leaves the derived set after discharge. Resolving an identity does not authorize issue: step 3 still looks in `base.obligations` (`admission/authorize.py:80`) and checks the role and system contract. Step 7's request-level existence check still reads the derived set (`legality.py:125`). No obligation is made dispatchable by index membership alone.

The relevant step-7 change is precisely the missing lookup: a later bound PASS sees the first answer and receives `OBLIGATION_ANSWERED`. Never-lost adverse records return before that check; an unbound human record names no binding to look up; an authorized supersession retains its exemption. A genuinely new integrated target has a new identity and no old answer. The original T5, where the first review discharges the item and the obligation is no longer derived, correctly continues to encounter `OBLIGATION_NOT_DERIVED` at request level.

I also inspected the index's other consumers: transformation integration/dispatch explicitly match `{transformation: X}`; conformance's judged-frame reader requires `transformation`; recurrence classification is kind-specific; system-contract and historical-brief lookup gain the correct REVIEW identity. No collision, recursive derivation dependence or new unrelated refusal was found. Signed Admission confirmed the ordinary first review, later answered refusal, adverse exemption, and a human author's authorized supersession. The finer supersession-bound/unbound/new-target matrix additionally exercised real Currency/Legality over fixture histories; it is not represented as five new signed requests.

### Fixtures and revision 195

`test_gate_lift_l9c.py:108` and `test_partition.py:124` construct basis entries from parts' accumulated outputs, with PartFlow retaining its explicit `records` entry. They do not call `covers_judged_content`, `_qualifies` or the composite predicate to fabricate the expected answer. They reuse the production `part.outputs` reader, so they are not a wholly independent oracle for arbitrary historical W. In the exercised fixtures the outputs provide the needed entries. The text should be read as describing those fixtures, not as proving that current-part output enumeration equals W across every re-partition, copied-work or historical-target case.

To avoid that shared-oracle limitation, my basis matrix explicitly names the three written units and their tree revisions and asserts the complete W before checking either discharge owner. The enclosing-unit case independently declares a composite and its two children. The two new committed tests (`test_gate_lift_l9c.py:286`, `:299`) execute signed Admission, assert admitted/refused record presence, and observe both review and item discharge. Their result is not just an assertion against the new helper.

Revision 195's §9 entry (`SSDS-8.0-G2-GATE-LIFT-PLAN.md:7255`) accurately separates this repair, the resulting stranding, the proposed Challenges and the reviews still owed at that commit. Its test prose is a historical author claim, not fresh execution by this reviewer. No protocol, generated distribution, Core snapshot or Admission boundary source changed in this delta. `_BOUNDARY_KINDS` and `shadow_boundary` remain unchanged. The focused suite includes the existing real-ledger-composition refusal and JOINT_INVARIANT/HIGH_CONSEQUENCE salvage fixtures; no live-ledger behavior was measured.

## Executed evidence and limits

Interpreter: `/tmp/claude-1000/ssds-runtime-20261115/bin/python`. Working directory: `/tmp/l9c-nf-review-20261122/orchestrator`. No network was used. Commands:

```bash
PYTHONPATH=src /tmp/claude-1000/ssds-runtime-20261115/bin/python -B -m unittest tests.ssds.test_gate_lift_l9c tests.ssds.test_gate_lift_l9c_derivation tests.ssds.test_partition
PYTHONPATH=src /tmp/claude-1000/ssds-runtime-20261115/bin/python -B -m unittest tests.ssds.test_phase_f_step5b tests.ssds.test_phase_f_step5b_iii tests.ssds.test_phase_e_review tests.ssds.test_judgment
PYTHONPATH=src:. /tmp/claude-1000/ssds-runtime-20261115/bin/python -B /tmp/l9c_nf_probes.py
PYTHONPATH=src:. /tmp/claude-1000/ssds-runtime-20261115/bin/python -B /tmp/l9c_nf_signed.py
/tmp/claude-1000/ssds-runtime-20261115/bin/python -B /tmp/l9c_nf_mutations.py
```

| Execution | Result |
|---|---|
| Three focused modules | 36 tests, 146.046 s, OK |
| Four sibling modules | 98 tests reported, 66.114 s, OK with 2 skipped; 96 executed |
| Final derivation/Legality probes | 6 test methods, 1.701 s, OK; basis and step-7 matrices below |
| Additional signed Admission probes | 2 tests, 18.787 s, OK |
| Mutation controls in copied source trees | Four semantic mutants killed by assertion failures; unchanged control survives; no import/syntax/runtime error counted as a kill |
| Bundle, whitespace and cleanliness | Bundle verified; `git diff --check b4cf6171 b81769b0` clean; candidate checkout clean |

The two skipped sibling tests are `LifecycleRetainedFull` at `test_phase_e_review.py:630`: an inherited no-op override and the optional exhaustive E15 chain enumeration gated by `SSDS_SLOW`. The ordinary sampled lifecycle test ran. No exhaustive-chain or performance qualification is claimed; these skips do not remove a specifically required NF closure check.

| Discriminator | Observed result |
|---|---|
| Exact three-unit content basis | Coverage true; review and item DISCHARGED |
| Empty basis, one missing unit, wrong revision, identity instead of content, unrelated unit | Coverage false; review and item OPEN in each case |
| Enclosing unit at target's historical revision | Covers both children and itself; item DISCHARGED |
| Later head moves a child | Old review still covers its historical W, but its currency becomes F |
| Current-head enclosing revision offered for old target | Does not cover historical W |
| Empty-work integrated target | Empty W; coverage vacuously true |
| Coverless adverse, then newer coverless PASS | Adverse initially remains carried; newer result retires that carried objection; item stays OPEN |
| Discharged review leaves derived set | Its exact identity remains indexed and its answer remains discoverable |
| Step-7 matrix after an answer | Bound PASS refused; unbound human PASS, adverse, superseding PASS and new-target PASS escape the answered-only refusal |
| Signed bound adverse after coverless PASS | ACCEPT; adverse stored; item not discharged |
| Signed human author's supersession of adverse review | ACCEPT; covering superseder discharges item |

Mutants remove the composite minimum, remove `_qualifies`' minimum, replace W with the empty set inside coverage, or omit the new index entry. The final probe suite detects all four separately. Copies inherit the normal environment. These are sensitivity checks of this bounded oracle, not proof of exhaustive independence or runtime qualification.

**Prior evidence inspected, not rerun:** the supplied `full-l9c-5.txt` reports 199 module files and zero failures (SHA-256 `e74992f1356b25fa6c462d1b1e5ab6ad31a4936b97778ec0ef40368bccbf4bd7`). Its attribution to this candidate comes from the handoff; the log itself is not a fresh candidate-bound realization here. The commit/plan reports protocol-suite success and its own four mutants; I did not independently rerun the protocol suite or rely on its mutant claim instead of my controls. The prior GPT-family `L9C-BUILD-RECHECK-B0CCBE86-CODEX.md` was read for scope and retained obligations, not treated as a new execution.

**Coverage limits and still-open owners:** no full SSDS/Core/protocol/package/model rerun, live shadow-ledger inspection, production performance measurement, dedicated `/2` replay, exhaustive history enumeration, or complete Stage S design review. The candidate changes SSDS derivation/test fixtures and records, so protocol-source/generated-descendant acceptance is not newly triggered by this report. The broader implementation acceptance obligations remain with the integration owner. SD-234's operator ledger check, N6 costs, L9c-R4's `changes` finding, HIGH_CONSEQUENCE/Stage S, SD-237's REVIEW(X) family, and the prior RN1/RN2 real-ledger/provisional-carried coverage limits remain open. No new allowance or stop resolution is inferred from this PASS.

**Independence and Challenge pass:** I reconstructed W and the two discharge uses from the Manual/register and tested incomplete, historical and enclosing bases outside the added test pair. I separated answer, discharge, adverse standing and carried retirement rather than treating them as one success flag. No additional owner contradiction was established by that pass. Repository fixtures, lower-level readers, Python/Git and the accepted texts are shared dependencies with the author; a different model family does not eliminate those common modes.

## Required three answers

1. **Material findings:** NF-1 and NF-2 close within the stated D4 scope; no new material implementation finding or scientific finding. The unresolved route Challenges, Admission-minimum choice, retained obligations and coverage limits above remain visible. No delegate findings exist, and no tool finding is withheld.
2. **Realized results / gate evidence, with null envelope:** this work ran software tests, deterministic fixture histories and mutation controls, and prepared bounded technical review evidence. It produced no empirical scientific result. Examined: content coverage, historical containment and currency separation, both discharge owners, binding-index identity, step-3/step-7 selectivity, adverse retention, carried retirement, fixture construction and revision-195 claims. Materiality means an observation could change a discharge, refusal, finding retention, authority boundary or this bounded verdict. The null applies only to those examined surfaces; materially unexamined areas are enumerated immediately above. No D1/D2 scientific authority acceptance or scientific retention/projection change is made.
3. **Variants, count, selection, data and lineage:** one supplied production candidate was executed without repair. Four deliberately defective source variants and one unchanged control copy were evaluated; all four semantic mutants failed and the control passed. The final added harness has six derivation/Legality test methods (six explicit basis alternatives and five step-7 queries among them) and two signed Admission histories. Inputs are synthetic repository fixtures; there is no empirical or held-out dataset. Selection was exploratory falsification of the four handoff questions, not optimization of a reported outcome. Harness lineage: an initial import-path failure ran no tests; the first runnable five-method harness had one invalid empty-work fixture because two empty transformations shared an identity. A context move outside the item distinguished their bases; all five then passed. The step-7 matrix was then added, yielding six passing methods, and the same six ran on all five mutation/control copies. The signed two-method harness passed on its first execution. Thus there were three runnable derivation-harness revisions, plus the import-only attempt; no candidate failure was hidden as a repair. Existing suite cases and earlier author/reviewer trials are inherited coverage, not newly independent variants. The local source-variant count is complete for this review; the total earlier exploratory history is unknown and this review makes no whole-search or scientific-generalization claim.

## Evidence custody

The exact additional scripts follow so the review does not depend on retaining `/tmp`. Mutation-script replay requires a fresh `/tmp/l9c-nf-mutations` destination (or changing its output path); it deliberately refuses to overwrite existing copies. Logs remain at the following local paths.

| File | SHA-256 |
|---|---|
| `/tmp/l9c_nf_probes.py` | `4f787d003df82387ae81c3d38c1556abff6013e442004e39474fbb6f7b4cff39` |
| `/tmp/l9c_nf_signed.py` | `9558b0b14f5b430ad47e4844123f6c59e8472c195e8be1770aa8f4e45dd48532` |
| `/tmp/l9c_nf_mutations.py` | `9818cde18e67221c92fc27e33f4db7bd3bb7c3a22a56dbc828c2c1f7f7d942e8` |
| `/tmp/l9c-nf-focused.log` | `bf920c6bb3af64e0b71a25dcfbf36e9591bf9a1962ea22a7c0588061d71bd065` |
| `/tmp/l9c-nf-siblings.log` | `52ee4bff02300dd2b8f13a5c17cae41e383aeb57e95be69d3ae712c566aabf00` |
| `/tmp/l9c-nf-probes-v3.log` | `1d0ac5fd170facfd401bf35cf07feb24c625e54c047472177c0bc9c235dc0de6` |
| `/tmp/l9c-nf-signed.log` | `4cd7fd8415bce26b4344cf6d6c4e33a2b48271e3a8a3c550c2380824f80975c5` |
| `/tmp/l9c-nf-mutations.log` | `5bc05853e6d6b847c952be4df3d273966b5b76ca6da46e1b84697a8727020b18` |

The first runnable probe failure is retained in `/tmp/l9c-nf-probes.log`; the corrected five-method run is `/tmp/l9c-nf-probes-v2.log`. Individual mutation outputs are `/tmp/l9c-nf-mutations/{noop,predicate_without_minimum,qualifies_without_minimum,vacuous_coverage,unindexed}.log`.

## Appendix A: derivation and Legality probes

```python
import json
import unittest

from ssds.derivation.workflow import make, REVIEWER
from ssds.ledger.read import with_id
from tests.ssds._scenario import Scenario, HUMAN, judgment, content
from tests.ssds.test_partition import PartFlow, partitioned_and_worked, NOTES, plan
from tests.ssds.test_lint import MANIFEST, FILES
from tests.ssds.test_phase_f_step5b import step7


def add_review(f, basis, outcome='PASS', target=None):
    r = judgment('REVIEW', target or f.item().item_level_target, outcome,
                 actor=HUMAN, basis=basis)
    f.sc.admit(r)
    return r


def explicit_basis(f):
    return [content(u, f.sc.rev(u)) for u in ('records', 'notes.a', 'notes.b')]


class Probe(unittest.TestCase):
    def test_basis_matrix(self):
        for variant in ('exact', 'empty', 'one_missing', 'wrong_revision', 'identity', 'unrelated'):
            with self.subTest(variant=variant):
                f = partitioned_and_worked()
                basis = explicit_basis(f)
                if variant == 'empty': basis = []
                if variant == 'one_missing': basis = basis[:-1]
                if variant == 'wrong_revision': basis[-1]['target']['rev'] = 'sha256:' + '9' * 64
                if variant == 'identity': basis[-1]['mode'] = 'identity'
                if variant == 'unrelated': basis = [content('design', f.sc.rev('design'))]
                r = add_review(f, basis)
                w = f.w()
                self.assertEqual(w.d.j.judged_content(r['id']),
                                 frozenset((u, f.sc.rev(u)) for u in ('records', 'notes.a', 'notes.b')))
                expected = variant == 'exact'
                self.assertEqual(w.covers_judged_content(r['id']), expected)
                o = make('REVIEW', r['target'], holder=REVIEWER, plan=f.item().plan)
                self.assertEqual(w._qualifies(o, r['id']), expected)
                self.assertEqual(w.discharge(o), 'DISCHARGED' if expected else 'OPEN')
                self.assertEqual(f.item().discharge(), 'DISCHARGED' if expected else 'OPEN')
                print('basis', variant, expected)

    def test_cover_at_historical_state(self):
        parent = '\n[[unit]]\nid = "notes"\nkind = "EVIDENCE_RECORD"\nrole = "composite"\nscope = [{prefix = "notes/"}]\n'
        children = NOTES.replace('kind = "EVIDENCE_RECORD"', 'part_of = "notes"\n    subject = false')
        f = PartFlow()
        f.sc = Scenario(MANIFEST + parent + children,
                        {**FILES, 'plans/work.md': plan(), 'notes/a.md': 'a\n', 'notes/b.md': 'b\n'})
        f.counter = 0
        f.accept_plan()
        f.spend(f.item().obligation)
        f.partition(f.budget_decision(f.item()), [(['o1'], ['records']), (['o2', 'o3'], ['notes'])])
        f.work_part(f.item().parts[0], {'records.md': '# done\n'})
        f.work_part(f.item().parts[1], {'notes/a.md': 'done a\n', 'notes/b.md': 'done b\n'})
        target = f.item().item_level_target
        old = f.sc.rev('notes')
        r = add_review(f, [content('records', f.sc.rev('records')), content('notes', old)])
        w = f.w()
        self.assertEqual({u for u, _ in w.d.j.judged_content(r['id'])}, {'records', 'notes', 'notes.a', 'notes.b'})
        self.assertTrue(w.covers_judged_content(r['id']))
        self.assertEqual(f.item().discharge(), 'DISCHARGED')
        f.sc.absorb({'notes/a.md': 'moved later\n'})
        self.assertNotEqual(f.sc.rev('notes'), old)
        self.assertTrue(f.w().covers_judged_content(r['id']), 'coverage uses at, not current head')
        self.assertEqual(f.w().d.current(r['id']), 0, 'coverage does not confer currency')
        later = add_review(f, [content('records', f.sc.rev('records')), content('notes', f.sc.rev('notes'))], target=target)
        self.assertFalse(f.w().covers_judged_content(later['id']), 'head parent cannot cover old W')
        print('historical containment: old True / head-only False / old current F')

    def test_empty_work(self):
        f = PartFlow()
        f.spend(f.item().obligation)
        f.partition(f.budget_decision(f.item()), [(['o1'], ['records']), (['o2', 'o3'], ['notes.a', 'notes.b'])])
        f.work_part(f.item().parts[0], {})
        # Distinguish the two empty transformation identities by their bases;
        # an unrelated absorption contributes no item work to W.
        f.sc.absorb({'design.md': '# unrelated context move\n'})
        f.work_part(f.item().parts[1], {})
        r = add_review(f, [])
        self.assertEqual(f.w().d.j.judged_content(r['id']), frozenset())
        self.assertTrue(f.w().covers_judged_content(r['id']))
        print('empty W: vacuous coverage True')

    def test_adverse_and_carried_retirement(self):
        f = partitioned_and_worked()
        a = add_review(f, [], outcome='NO_PASS')
        self.assertIn(a['id'], f.item().no_part_objections)
        f.work_part(f.item().parts[0], {'records.md': '# revised\n'})
        r = add_review(f, [])
        self.assertFalse(f.w().covers_judged_content(r['id']))
        self.assertNotIn(a['id'], f.item().no_part_objections)
        self.assertEqual(f.item().discharge(), 'OPEN')
        print('coverless adverse retained; newer coverless review retires carried objection, item stays OPEN')

    def test_index_after_discharge(self):
        f = partitioned_and_worked()
        r = add_review(f, explicit_basis(f))
        w = f.w()
        o = make('REVIEW', r['target'], holder=REVIEWER, plan=f.item().plan)
        self.assertNotIn(o.id, {x.id for x in w.obligations})
        self.assertIn(o.id, w.binding_index())
        self.assertEqual(w.answer(o), r['id'])
        self.assertEqual(w.discharge(o), 'DISCHARGED')
        print('answered review indexed after leaving derived set')

    def test_step7_selectivity(self):
        f = partitioned_and_worked()
        first = add_review(f, [])
        o = make('REVIEW', first['target'], holder=REVIEWER, plan=f.item().plan)
        for label, outcome, bound, supersedes, expected in (
            ('bound pass', 'PASS', True, [], {'OBLIGATION_ANSWERED'}),
            ('unbound human pass', 'PASS', False, [], set()),
            ('bound adverse', 'NO_PASS', True, [], set()),
            ('superseding bound pass', 'PASS', True, [first['id']], set()),
        ):
            with self.subTest(label=label):
                r = judgment('REVIEW', first['target'], outcome, actor=HUMAN,
                             basis=explicit_basis(f), supersedes=supersedes)
                if bound: r = with_id({**r, 'binding': {'obligation': o.id}})
                self.assertEqual(step7(f.sc, r), expected)
                print('step7', label, sorted(expected))
        f.work_part(f.item().parts[0], {'records.md': '# new target\n'})
        target = f.item().item_level_target
        new = make('REVIEW', target, holder=REVIEWER, plan=f.item().plan)
        r = with_id({**judgment('REVIEW', target, 'PASS', actor=HUMAN, basis=explicit_basis(f)),
                     'binding': {'obligation': new.id}})
        self.assertNotEqual(new.id, o.id)
        self.assertEqual(step7(f.sc, r), set())
        print('step7 new target: no answered refusal')


if __name__ == '__main__':
    unittest.main(verbosity=2)
```

## Appendix B: signed Admission probes

```python
import unittest
from ssds.ledger.read import with_id
from tests.ssds.test_gate_lift_l9c import ItemLevelBuild, NONE_FOUND, FINDING_IN


class Signed(ItemLevelBuild):
    def setUp(self):
        super().setUp()
        self.target = self.parts_integrated()
        self.o = self.item_review()

    def test_bound_adverse_survives_answered_review(self):
        got, first, _ = self.by_reviewer(self.o, self.item_verdict(self.target, basis=[]))
        self.assertEqual(got.decision, 'ACCEPT', got)
        got, adverse, _ = self.by_reviewer(
            self.o, self.item_verdict(self.target, 'NO_PASS', basis=[]),
            slots={'claims': NONE_FOUND['claims'], 'findings': FINDING_IN})
        self.assertIn(adverse['id'], self.state().records)
        self.assertNotIn('OBLIGATION_ANSWERED', dict(got.refused).get(adverse['id'], ()))
        self.assertNotEqual(self.w().items.all[0].discharge(), 'DISCHARGED')
        print('signed bound adverse retained after coverless answer', got.decision, got.refused)

    def test_unbound_human_and_author_supersession(self):
        first = self.item_verdict(self.target, 'NO_PASS', basis=[], actor=self.human())
        got = self.human_put(first)
        self.assertEqual(got.decision, 'ACCEPT', got)
        self.assertEqual(self.w().answer(self.o), first['id'])
        later = with_id({**self.item_verdict(self.target, actor=self.human()), 'supersedes': [first['id']]})
        got = self.human_put(later)
        self.assertEqual((got.decision, got.refused), ('ACCEPT', ()), got)
        self.assertEqual(self.w().items.all[0].discharge(), 'DISCHARGED')
        print('signed human supersession: ACCEPT, item DISCHARGED')


if __name__ == '__main__':
    unittest.main(verbosity=2)
```

## Appendix C: isolated mutation controls

```python
from pathlib import Path
import os
import shutil
import subprocess
import sys

root = Path('/tmp/l9c-nf-review-20261122/orchestrator')
out = Path('/tmp/l9c-nf-mutations')
out.mkdir(exist_ok=True)
variants = {
    'noop': None,
    'predicate_without_minimum': ('ssds/derivation/items.py',
        '                   and self.w.covers_judged_content(r)]', '                   ]'),
    'qualifies_without_minimum': ('ssds/derivation/workflow.py',
        'if o.kind == "REVIEW" and "integrated" in o.target and not self.covers_judged_content(rid):',
        'if False:'),
    'vacuous_coverage': ('ssds/derivation/workflow.py',
        '        judged = self.d.j.judged_content(review)',
        '        judged = frozenset()'),
    'unindexed': ('ssds/derivation/workflow.py',
        '                if item.item_level_target is not None:', '                if False:'),
}
failed = False
for name, change in variants.items():
    src = out / name / 'src'
    shutil.copytree(root / 'src', src)
    if change:
        file, before, after = change
        p = src / file
        text = p.read_text()
        assert text.count(before) == 1, (name, text.count(before))
        p.write_text(text.replace(before, after))
    env = dict(os.environ, PYTHONPATH=str(src) + ':' + str(root))
    run = subprocess.run([sys.executable, '-B', '/tmp/l9c_nf_probes.py'], cwd=root,
                         env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    (out / (name + '.log')).write_text(run.stdout)
    expected = run.returncode == 0 if name == 'noop' else run.returncode != 0
    # A syntax/import/runtime error is not a semantic kill.
    semantic = 'FAILED (failures=' in run.stdout and 'errors=' not in run.stdout
    if name != 'noop': expected = expected and semantic
    print(name, 'exit', run.returncode, 'control_survives' if name == 'noop' else 'semantic_kill', expected)
    failed |= not expected
sys.exit(int(failed))
```
