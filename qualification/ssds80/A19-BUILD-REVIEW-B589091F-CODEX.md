<!-- Verbatim record, saved by Claude for plan revision 237, from scratch-l9-2026-11-20/7b0-slice2/CODEX-A19-REVIEW.md (trailing whitespace stripped). -->
NO-PASS

# A19 implementation review

Governing SSDP **7.2.1**. Reviewer: GPT-family Codex AI, independent of the Claude-written build in this review. The user requested `gpt-6.1-sol`; this session cannot independently attest that runtime variant and does not claim it. No agents were launched. A19's proposal and some inherited fixtures were written or reviewed by GPT-family agents, so cross-family separation from Claude does not establish independence from every specification or test assumption.

## Serious Challenges and decision

No new Serious Challenge to the accepted A19 semantics. The blockers below concern D4 conformance and evidence closure. This review supplies no stakeholder acceptance, integration authorization, G3/G4 qualification, installation or live-ledger authority.

### B1 — LEGACY D1/D2 gate briefs invent a native revision-assessment wait

**Locator:** candidate `orchestrator/src/ssds/interface/render.py:877-887`, especially the kind-only condition at line 878 and the fallback at line 882. The newly reachable LEGACY gate takes this branch because its subject's kind is D1 or D2, although its mode is LEGACY.

**Reproduced consequence, D1 and D2:** a real signed fixture prepares LEGACY item work with `revision_assessments = {none: NONE_MADE}`, reviews it and obtains its A18 coverage reading. Production readiness is `Readiness(state='READY', waiting_on=())`, the gate's run parameters are empty, and `counting('s1')` is empty. Nevertheless section `3. D1/D2 revision assessments` says:

> no counting revision-assessment record: the gate is not ready (§10.2)

In both domains the human's real prepared/shown/signed decision is then admitted and the gate becomes `(T, DISCHARGED)`. That is not the gate's actual requirement. `Workflow._revised_kind` (`workflow.py:148`) includes the NATIVE mode test, and readiness (`workflow.py:2012`) uses it. `gate_core._projection` also tests both kind and NATIVE mode. F2 exposes this previously bypassed renderer branch by sending LEGACY gates into the ordinary SSDS gate brief.

**Authority:** A19 as applied, catalogue §§10.2 and 10.4: no native revision-run duty is derived for LEGACY item gates; only NATIVE D1/D2 bind a revision run. The accepted proposal's inspectability paragraph requires truthful waiting reasons and the distinction between content acceptance and work approval. The Work test at `test_a19_legacy_approvals.py:171-173` asserts governance and allowed outcomes but never checks this section, so it can stay green while the brief gives the holder a false prerequisite.

**Consequence:** the human-facing brief contradicts the actual gate readiness/Admission contract. This is a product defect, not merely a missing assertion, even though it does not itself relax Admission.

**Minimal repair:** apply the existing NATIVE-and-D1/D2 condition to this section. For a LEGACY subject, state that native revision assessment is not applicable and that the decision approves SSDS work without supplying legacy-content acceptance. Add D1 and D2 real-work-gate checks comparing the rendered section with production readiness and an admitted decision; retain the NATIVE missing-assessment contrast. No new record, core format, import prerequisite or authority change is needed.

### B2 — Required acceptance coverage remains unclosed

**Locator:** `qualification/ssds80/PROPOSED-LEGACY-APPROVALS-AMENDMENT-DRAFT.md:46-55`, especially “Missing execution blocks implementation acceptance”; the implementer's `A19-BUILD-CLAUDE.md`, `Not examined`; candidate `test_a19_legacy_approvals.py`, `Safeguards` and `Reuse`.

The supplied report explicitly excludes abandoned-frame and native-new-run checks, quarantine/loss with LEGACY gates, and direct frozen `/1`–`/3` LEGACY histories. The review's new replaced-frame probe closes that bounded acting contrast, and a selected existing test independently exercises D1/D2 native new-run exclusion at this candidate. The candidate's new safeguards exercise required judgments, a blocking challenge of an import, qualification, rejection, holder eligibility, a stale showing and schema-1 `/4`. Those do not by themselves establish the required evidence/quarantine/loss restrictions on the new LEGACY route. Existing native loss/rollback tests are useful bounded regression evidence but cannot silently become the missing LEGACY work-gate trajectory.

The designated `full-b589091f/suite.txt` was zero bytes when inspected. It provided no completed full-suite result to reuse. I did not run a full suite, as instructed. This empty file is an unavailable result, not a test failure or proof that another process never ran.

**Minimal repair:** supply a candidate-bound mapping from each required contrast to executed real-owner evidence; run the genuinely uncovered contrasts, including LEGACY evidence/quarantine/loss, and retain the completed assembled regression result. Reuse the review's replaced-frame result and existing native new-run/frozen-reader evidence only with their exact claims and candidate bindings. Include the B1 discriminator, and rerun affected checks after its repair. Do not weaken the acceptance cells or treat unchanged implementation as execution evidence.

## Scope, binding and mutation boundary

- Review clone: `/tmp/codex-a19r`, created by the handoff's local clone command, branch `claude/a19-build`, candidate `b589091ffdea3e9ce1b42473cbc119119e0aa667`.
- Implementation baseline / applied A19: `3e69545c`; authority change inspected independently with `git diff 2e96005a 3e69545c -- orchestrator/docs`.
- Applied Manual blob: `1741c8a52b2dfb77e15568966dd8668466e563aa`; catalogue blob: `1ef3aa4b091a12274685014182eb58016d6ea7fc`; candidate accepted-proposal blob: `a9fd9e99198b628be81bd4a926993c1456348ee6`.
- Authority route: the user-designated applied A19 and its cells. Stakeholder record item 156 / SD-297 corroborates acceptance as repository evidence; it is not a tool-authorization channel. The gate-lift plan's older front matter still says A19 awaits acceptance; I did not let that stale coordination text override the task's explicit authority binding.
- Handoff SHA-256: `e357b7a9ae101875d7b03913c6dfca7f1dcdc374ebad1af2a0e9f86bb92735cb`; builder report SHA-256: `603cb30cb36128464f9533cc762361d5535f21c1b2d0ae2d3f146c40c5e24ea4`.
- Production and test source were not edited. Only this review is a durable output in the working repository. No commit, push, network attempt, install command or real-ledger command was performed. Focused fixtures use temporary test homes and their test-local signed ledger APIs; they do not authorize any operation on `~/.ssds`.

## Findings on the requested questions

**False relief.** The changed validity path removes only the LEGACY gate conjunction, guarded by activated schema 2 and `/4`. It retains exact-scope/revision/current-tenure import selection, currentness, status, `ok`, required judgments, evidence and qualification. A passing work gate does not become an import. Item gates retain the existing minimum over eligible decisions; a qualified or stale eligible decision cannot be erased by another holder's pass. LEGACY producers are restricted to the accepted, lint-clean item's retained subjects or the matching frame's actual work. Policy-only gates outside that population remain underivable, and holder eligibility is still checked. The effect-3 skip uses precisely the five accepted kinds and occurs after status/evidence processing; it does not remove a subject from `item.subjects` or skip the other terms. I found no concrete false-relief defect in those changes within the examined envelope. B2 limits qualification beyond it.

**Structural-cell vacuity and F1.** The four positive cells retain real subject transitions, native review/run and acceptance duties, signed LEGACY work-gate decisions, Admission-backed integration, and cold/warm replay. Wait controls omit the LEGACY decision while retaining the native pass, and assert the actual item gate failure and Admission refusal. The manifest remains a subject whose own gate value is F while its item-gate contribution alone is T. The four positive tests have no `expectedFailure` marker. `lint_clean` removes `design`, an unwritten D3 unit, from a D1/D2 AUTHOR write scope, then the positives assert real `issuable`. Accepted text preserves existing required premises. This fixture correction is supported; widening production lint or deriving gates for rejected item text would not be a faithful alternative.

**F2.** SSDS governance for a derived LEGACY work gate is supported: the gate approves SSDS work, not acceptance by the target's legacy process. For production-reachable older-system gates the subject is already NATIVE, so the governance override is redundant there. This does not justify claiming that every possible fabricated GATE object has legitimate native authority. The actual defect is the incomplete adaptation of the remaining brief, B1.

**Compatibility.** The `a19` predicate gates effects 1 and 3 by both ruleset and schema. The inherited `_item_gates` guard gives effect 2 the same boundary. NATIVE gate generation still follows the prior branch; native-only revision/run checks and exact-triple acting/supersession rules were not rewritten. F1's early entry policy and accepted-kind boundary were not changed. Structural inspection is not exhaustive frozen-history qualification; executed and missing evidence is separated below.

## Surviving mutants

| Mutant | Review disposition |
|---|---|
| M2: retain the LEGACY valid-to-gate evaluation edge | The shown core's *minimum* basis is not a complete admissibility proof: `operations.py` preserves extra supplied basis entries, and `gate_reference_diagnostics` checks a minimum, not exact equality. Also, the evaluator clamps nontrivial SCCs to F, so an unused extra edge is not generically harmless. However `Support.static_deps/static_forced/grows_a_cycle` retains the conservative gate edges and Admission's `CYCLE_SUPPORT` rejects a newly introduced support cycle. Thus the simple extra-validity-basis counterexample is subject to a real admission restriction. I did not establish a distinguishing admissible history or a universal equivalence proof. Keep the accepted candidate's edge removal; do not remove it just because the existing tests failed to kill M2. The builder's equivalence explanation needs this narrower claim and the cycle restriction. |
| M4: remove the ruleset test from `a19` | Equivalent on the currently supported admitted-history regime: schema-2 activation requires schema-1 `/4`; `selected_policy` permits only same-system `/4` adoption; checkpoint restoration also refuses a cross-`/4` activation identity. Activation alone would not prove invariance under a later ruleset change, but the adoption/restoration constraints close that route today. Keep the explicit ruleset guard as the direct contract expression; no need to manufacture a signed unsupported state to kill this mutant. This is not equivalence for arbitrary mocked states or future ruleset support. |
| M7: remove `NO_ACCEPT_KINDS` from `_legacy_item_gates` | **Distinguished by a real-history probe.** The existing tests make manifests UNGOVERNED; an explicit LEGACY manifest can be in the same structural item's actual frame work. On that signed schema-2 history the candidate omits the manifest's item-gate contribution and derives no GATE. Temporarily removing just the kind guard in memory derives a GATE on that manifest. This is neither equivalence nor general unreachability; it was fixture noncoverage. The candidate's guard is correct. Retain this negative discriminator when repairing the tests. |

## Evidence executed and limits

The focused runtime command prefix is, from `/tmp/codex-a19r/orchestrator/`:

```sh
PYTHONPATH=src /tmp/claude-1000/ssds-runtime-20261115/bin/python -B
```

Runs are serialized, one test job at a time.

| Execution | Result / interpretation |
|---|---|
| `-m unittest tests.ssds.test_phase_g_7bii_consumers tests.ssds.test_phase_g_7biii_unit -v` | **37 tests passed**, 614.979 s, exit 0. Includes all four structural positives, their omitted-LEGACY-gate controls, real integration and cold/warm replay. One `ResourceWarning` reports an inherited unclosed `fourth.txt` read at `test_phase_g_7biii_unit.py:528`; it did not fail a test. |
| First stdin diagnostic: B1, M7, replaced LEGACY frame | 3 methods, 30.302 s, exit 1: M7 and replaced-frame probes passed; the B1 probe failed in both domain subtests because the inherited `prepare_assessed` fixture had supplied an optional AUTHOR assessment. This was a failed diagnostic precondition, not a candidate regression. It exposed why the builder's existing Work path masks the fallback. |
| Revised stdin B1 diagnostic with an explicit `NONE_MADE` assessment slot | **1 method / both D1 and D2 passed**, 18.989 s, exit 0. Its assertions reproduce the defect: READY + no assessment, contradictory brief, then real decision admitted and gate T/DISCHARGED. This successful diagnostic is evidence of a product failure, not a passing acceptance test. No production change was made between diagnostics. |
| Selected Subject, qualification/adversity, native new-run, historical item-gate, old-core/loss replay and F1 matrix checks (command below) | **6 tests passed**, 161.696 s, exit 0. D1–D4 exact current LEGACY imports give validity T without a gate; qualification remains in the gate minimum; native D1/D2 new runs exclude the old decision; schema-1 `/1`–`/4` preserve historical item-gate state; retained old cores keep their meaning across loss; F1 refuses its route matrix before effects. The loss trajectory is NATIVE, not the missing LEGACY-loss qualification. |

The selected command, following the prefix above, was:

```sh
-m unittest \
  tests.ssds.test_a19_legacy_approvals.Subject.test_d1_d4_exact_current_import_makes_the_legacy_subject_valid \
  tests.ssds.test_a19_legacy_approvals.Safeguards.test_qualified_and_adverse_decisions_enter_the_minimum \
  tests.ssds.test_gate_slice2b_repair.Recut.test_t8_item_only_second_cutover_d1_d2 \
  tests.ssds.test_gate_slice2b_repair.Recut.test_b2_historical_systems_and_unactivated_four_keep_item_gate_state \
  tests.ssds.test_gate_slice2b_g14_g15 -v
```

In total, **43 existing tests passed**. The separate custom diagnostics and their initial two failed subtests are reported independently above. At closeout the designated full-suite log remained zero bytes, the clone remained exactly at the bound candidate with a clean status, and the original repository had no tracked changes. The only intentional durable deliverable is this review; unrelated untracked state was preserved.

The M7 probe changes only the fixture's genesis modes to make `ssds.manifest` LEGACY; the real item remains accepted and lint-clean, its frame work includes the manifest, and its manifest gate contribution is T. It asserts that the candidate has no manifest gate, then temporarily patches only `Workflow._legacy_item_gates` to remove its `NO_ACCEPT_KINDS` check and observes a derived manifest GATE. No stored source file is patched. Reproduction using the same stdin interpreter:

```python
from unittest import mock
from ssds.derivation import T, Workflow
from tests.ssds._gate_consumers import schema_two, lint_clean
from tests.ssds._unit_cutover_fixture import fixture
from tests.ssds.test_phase_g_7bii_consumers import consumer

base = schema_two(lint_clean(consumer('D1', True)), 's2')
class LegacyManifest(base):
    MODES = {**base.MODES, 'ssds.manifest': dict(base.MODES['s1'])}

with fixture(LegacyManifest) as f:
    f.proposal()
    f.prepare_assessed(False)
    w = f.frame_workflow()
    subject = 'ssds.manifest'
    target = {'gate': 'ordinary', 'subject': w._triple(subject)}
    assert w.s.mode(subject) == 'LEGACY'
    assert 'ordinary' in w._item_gates[subject]
    assert w.items.of(f.o.id)._subject_term_parts(frozenset({subject}))['gates'] == T
    assert w.required_gate(target) is None
    def mutant(self, subject):
        return tuple(sorted(self._item_gates.get(subject, ()))) \
            if self.s.mode(subject) == 'LEGACY' else ()
    with mock.patch.object(Workflow, '_legacy_item_gates', mutant):
        changed = Workflow(w.d)
        gate = changed.required_gate(target)
        assert gate is not None
        assert gate.id in {o.id for o in changed.of_kind('GATE')}
```

The replaced-frame probe uses `gated_recut('D3')`: prepare/review work changing `pkg/a.py` to `a = 2`, obtain A18 reading and admit a gate decision, then prepare item `again` with the exact same subject triple. The old decision is inactive, eligible decisions are empty, and the new gate is `(F, OPEN)`. No old decision is reused merely because the bytes match.

Minimal B1 reproduction (same command prefix with `-` and stdin):

```python
from ssds.interface.render import Renderer
from tests.ssds._a18_fixture import Investigation
from tests.ssds._gate_decisions import gated_recut
from tests.ssds._recutover_fixture import fixture
from tests.ssds.test_gate_lift_l8i_integration import AUTHOR_SLOTS

for domain in ('D1', 'D2'):
    with fixture(gated_recut(domain)) as f:
        f.prepare_candidate('item', {'pkg/a.py': 'a = 2\n'},
                            {**AUTHOR_SLOTS,
                             'revision_assessments': {'none': 'NONE_MADE'}})
        f.review()
        Investigation.reading(f, Investigation.request_reading(f))
        w = f.gate_workflow()
        gate = w.required_gate(f.gate_target())
        assert w.s.mode('s1') == 'LEGACY' and gate.params == {}
        assert w.counting('s1') == [] and w.readiness(gate).state == 'READY'
        brief = Renderer(w, {'label': 'QUALIFIED'}, lambda *_: None).gate(gate)
        print(domain, dict(brief.sections)['3. D1/D2 revision assessments'])
        f.admitted(f.decide())
        assert f.gate() == (2, 'DISCHARGED')  # T == 2
```

`git diff --check 3e69545c b589091f` passed. All 19 changed paths are under `orchestrator/src` or `orchestrator/tests`; no protocol-source/distribution change is in this implementation diff. The builder's listed runs and mutation results were read as claims, not silently counted as my executions. No full suite, install or package-generation workflow was run.

Not exhaustively examined: every A19 cell combination, all policy/holder changes, recovery and adversarial histories, external/native issues, Dispatcher scheduling of the new LEGACY gate, every CLI rendering route, production scale/concurrency/crash windows, actual legacy acceptance evidence, SD-125, or live-ledger behavior. No unexecuted check is represented as passing.

## Historical applicability

The plan binds the independently published integrated PEM basis `main@af02a1ac6236e51e99fec3b981f88c0fa3317699`, blob `e389eea6f0820760d7fe8e0b9ea1d7e4b923b621`, confirmed in the original repository. Its SHA-256 is `576732c2e008276ef75c54b7b46bcdb3e1e340388b26f422489bca1338ce080b`. It has schema 1, five external protocol families, zero notices, and UNINITIALIZED local history coverage. The retained accepted-PEM validator log reports five families/zero notices valid; I reused that bounded result rather than claiming a new validation run. The candidate's inherited blob `1561797125622f355f84eb27319f87e8fa4227d9` is not a validated SSDS overlay and was not substituted for the integrated base.

Task HAS:

```yaml
pem_basis:
  accepted_project_state: af02a1ac6236e51e99fec3b981f88c0fa3317699
  accepted_pem: hjin98/scientific-software-development-system@af02a1ac6236e51e99fec3b981f88c0fa3317699:PROJECT-ENGINEERING-MEMORY.md
  candidate_overlay_semantic_candidate: NONE
has:
  - id: DS-001
    disposition: APPLICABLE
    reason: External evidence-only proxy-qualification hypothesis; recorded REVIEW_REQUIRED binding health preserved; testing authority independently governs.
  - id: FF-001
    disposition: NOT_APPLICABLE
    reason: No public-source fallback publication.
  - id: SP-002
    disposition: NOT_APPLICABLE
    reason: No immutable fallback or recovery publication.
  - id: SP-001
    disposition: NOT_APPLICABLE
    reason: No source-router or generated-package repair.
  - id: PC-001
    disposition: NOT_APPLICABLE
    reason: No historical protocol-profile generation in the changed mechanism.
```

All five families' canonical metadata was considered, not merely the summary. Partial/UNINITIALIZED memory cannot prove absence of applicable SSDS history. Bounded intake also inspected A19's check, slice-3 lineage/fixture changes, the builder report, applied owner diff and the gate-lift plan's relevant entries. No PEM update or capability promotion is proposed.

## Required answers

1. **Material findings:** B1, B2 and the bounded mutant dispositions above. No other material scientific finding was discovered; this is synthetic engineering verification, with no physical/scientific result. No agents were launched; shell/source inspection and focused test tools are included in these findings.
2. **Realized results / gate evidence:** yes, synthetic engineering test results and this implementation-review evidence. The examined envelope is the pinned diff, accepted A19 meanings/cells, real fixture import/support/workflow/prepare/show/sign/Admission/integration/replay paths and the diagnostics documented here. The material unexamined areas are B2 and the limits above. Materiality is whether a path could change LEGACY validity, item integration, holder permission, truthful human decision information or the frozen execution boundary. The null is only that no additional false-relief defect was found in this bounded envelope; it is not a null over unexecuted required safeguards or all histories.
3. **Variants / selection / lineage:** five production semantic states were considered in the explicit comparison: applied-A19 baseline, the candidate, and the three reported mutant variants (M2/M4/M7); that comparison exercised two implementation configurations, the candidate and an in-memory M7 guard removal. M2/M4 were source-level analyses, not new runtime mutation kills. The inherited LossReplay test additionally emulates an old `/27` producer by patching its version and `_shown` projection; it is a third known runtime code configuration, used for historical-core input rather than as a candidate alternative. I did not reconstruct an exhaustive count of every internal mock combination in all inherited test methods; those are not represented as independently selected product designs. Custom input lineage: original assessed-work B1 fixture and post-result `NONE_MADE` B1 fixture, each D1/D2 (four domain trajectories); one LEGACY-manifest fixture, evaluated on candidate and M7; one replaced-frame D3 fixture. The first B1 diagnostic's two failed subtests are retained above. The correction was selected to exercise the accepted absence of a native revision duty, not to alter production until an assertion passed. Existing test-method counts do not count every inherited subtest as an independent design trial. Fixtures inherit signed `gated_recut`, A18 Investigation and 7b-ii/7b-iii compositions. No held-out dataset exists; all fixtures were available during review and reused for diagnostics. No implementation survivor was selected, no scientific parameter/model search occurred, and the builder's earlier post-result changes remain its disclosed lineage rather than trials newly performed here. Unknown earlier search history is not asserted absent.
