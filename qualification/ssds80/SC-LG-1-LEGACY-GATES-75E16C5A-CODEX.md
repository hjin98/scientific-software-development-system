# LEGACY gates — bounded GPT-family analysis

## 1. Accepted text and the decision it leaves open

**SERIOUS CHALLENGE SC-LG-1 — D3 legacy/native authority boundary.** A first imported legacy acceptance can be current while the subject remains invalid solely because its domain requires a gate that cannot be obtained while it remains LEGACY. An SSDS item working on that subject can likewise require an unobtainable gate. The accepted Manual/catalogue do not specify how the legacy process's gates satisfy these SSDS terms, or separate an item's approval from the subject's approval. This is a consequential ambiguity/adequacy challenge to §§5.5, 10.4, 11.3–11.5 and 19.1–19.2, not a claim that the prose is formally contradictory. Preserve it as the baseline; its D3 owner must settle the intended boundary before a repair changes it.

**The handoff's “never” needs narrowing.** New decisions cannot be obtained on a subject that stays LEGACY through the inspected producer. But a prior native gate can still count after rollback and a fresh legacy import: a signed counterexample is below. No universal invalidity claim is justified.

Asserter: Codex, GPT-family AI. The requested reviewer label is `gpt-6-astra`; this session exposes only a GPT-6-based Codex identity to me, so I cannot independently attest that exact model variant. No subagents or other model calls. This is the requested bounded cross-family analysis, not a blind review: I read the supplied GPT-family repair report and reused its fixture family. Shared sources, implementation and fixtures remain common-mode limits.

### Binding and scope

- Governing SSDP **7.2.1**, by the user's task and named handoff. Review candidate: local `claude/2b-build`, **`75e16c5a5d3d1a5f830643b6b86628ccad125ed1`**, cloned to `/tmp/codex-lg`. This is not the calling worktree's HEAD (`e5383ffef79f5aeda88c26be7d14cc63ad9c42ee`).
- Handoff: `scratch-l9-2026-11-20/7b0-slice2/CODEX-HANDOFF-LEGACY-GATES.md`, SHA-256 `5b06d6f34e3dc26df5264340aea317e7075f32071f122839f9415c5a676baae3`.
- Prior evidence, not authority: sibling `2B-BUILD-REPAIR-CODEX.md`, B3 section, SHA-256 `1cbf1b2609fb785fa8120996f6e434f5500f279fb4cb9c239ce680dc9034d0b4`.
- Parent plan metadata is revision **233**. It supplies context, not permission to implement its other work. The explicitly bounded handoff governs this analysis. No protocol, implementation, acceptance, release-state or memory change is proposed as already accepted.
- Root release-state resolves accepted SSDP 7.2.1 public source to `aaeaf8b6b2121b9fb8aba31917c8265649c43954` and recovery to `efdd1b59a7592b1cecef0a0013c35b54a7a6315d`. The loaded role/kernel, architecture, semantic-definition, workflow and testing sources match that public source. No network lookup.

All locators below refer to the pinned candidate unless explicitly called a scratch report.

| Owner/data | Git blob |
|---|---|
| `orchestrator/docs/ssds-8.0-architecture.md` (Manual) | `008927f030dfa10e45789a45510c947b10ea2169` |
| `orchestrator/docs/ssds-8.0-mechanism-catalogue.md` (catalogue) | `316b11bf94f1455de2850dc920ccce3c58e12e2a` |
| `qualification/ssds80/STAKEHOLDER-DECISION-2026-10-13-SSDS-8.0-WORKFLOW-LAYER.md` (SD record) | `20d78a97f756a1e932196510d9b080359700b8f8` |
| `workplans/active/SSDS-8.0-G2-GATE-LIFT-PLAN.md` | `b93e603c2a7e3e55697aeacc3cc24465f6b51424` |
| `PROTOCOL-RELEASE-STATE.yaml` | `1ba0135f3d34930867041b01fa48f1130970456a` |

### What those owners establish

| Locator | Consequence for this question |
|---|---|
| Catalogue §5.5, lines 739–791; Manual §5.5, line 522 onward | `F < P < T`; subject validity requires a current, mode-appropriate exact-triple acceptance **and** the required gates, judgments and evidence. An empty eligible gate set gives `F`. `LEGACY_ACCEPTANCE` is explicitly in `ACC` according to mode; importing it is not itself proof that all other conjuncts hold. The gate formula offers no legacy-process attestation substitution. |
| Catalogue §10.4, lines 1345–1378; Manual §10.4, line 775 onward | Required gates also condition item discharge. Discharge is not latched and retained outputs cannot be silently narrowed. A missing required check is not a pass. This does not define a distinct item-only gate meaning on LEGACY content. |
| Catalogue §11.3, line 1408; Manual §11.3, line 799 | Plan lint requires policy gates for the applicable item kinds/domains. It does not exempt an item because its work remains LEGACY. |
| Catalogue §11.5(3), line 1422; Manual §11.5, line 807 | Integration waits for the candidate's discharge predicate, including required gates. An accepted item or a passing review cannot waive that term. |
| Catalogue §19.1, line 2060; Manual §19.1, line 1280 | LEGACY(p) stays governed by its declared process: SSDS records/derives, never adjudicates/reinterprets it. Mixed-mode work receives the union of obligations. Legacy-only changes may instead arrive as ordinary commits and be absorbed, subject to their mode's policy. That is not an SSDS item-integration receipt. |
| Catalogue §19.2, line 2073; Manual §19.2, line 1296 | Import the legacy process's acceptance of the exact accepted scope/revision, citing its evidence; do not claim SSDS reviewed it or import whole-release acceptance onto a section. The sentence about provisional reliance without an import does not say an import substitutes for every gate. |
| Catalogue §§19.3–19.4, lines 2077–2091; Manual §§19.3–19.4 | Refinement preserves whole-subject acceptance only under its exact conditions; parts have no independent acceptance. Promotion of legacy content needs acceptance by the legacy process. Neither reconstruction status, refinement nor a carve-out release supplies the missing gate. |
| Catalogue §19.5, lines 2093–2108; Manual §19.5, line 1318 onward | **An existing route works:** carry the subject's cutover in the same accepted item. Its acting frame is prospectively NATIVE, so ordinary gates and acceptance are derived there. Use AUTHOR for D1–D3, MIGRATE otherwise; satisfy reconstruction, exact prospective acceptance, equivalence when the revision changes, release if a carve-out, quiescence and signed cutover requirements. A carrier may not also change meaning; that needs a separately governed change. This is not a waiver for a subject left LEGACY. |
| SD-252, record lines 1906–1910; SD-253, lines 1911–1913 | Fencing/overtaking a cutover leaves governance NATIVE and validity follows ordinary terms. Native acceptance of restored bytes is an additional recovery route. These decisions do not authorize gates on a subject that remains LEGACY, nor make imported legacy acceptance equivalent to native acceptance. |
| SD-24/SD-25, record lines 162–163; catalogue §5.5 | Qualification/minimum and state/acting rules constrain gates; they do not establish a legacy gate import mapping. A qualification or risk override cannot turn an absent gate's `F` into a passing term. |
| **SD-125 / SC-G2**, record lines 723–730 | Already records a separate D3 change for provisional `validity` reliance on legacy content **without a current acceptance**, explicitly requiring a Manual amendment before code changes. It does not settle an imported acceptance whose currency is `T` but whose subject validity is `F` for missing gates. The pinned `sat(validity)` still uses ordinary validity. Do not silently apply the pending direction to this case. |

**Do the legacy process's own gates stand in?** They can be evidence behind the imported acceptance, but no loaded owner gives a mapping from that evidence to each SSDS gate, its holder, target, outcome, qualification, veto and currency. Treating them as automatically interchangeable would change the contract. Conversely, simply opening the existing shared gate would permit an SSDS decision to raise legacy subject validity, not just approve an item. The sources leave that choice to D3/stakeholder adjudication.

The earlier repair report's item-only recommendation protects the legacy authority boundary, but **is incomplete if it literally preserves today's legacy validity predicate**: the policy gate would still make the import unusable. Both terms must be decided together.

## 2. Signed-history findings and reach

**LG-F1 — missing gate confirmed.** Two existing B3 tests passed (`tests.ssds.test_gate_slice2b_repair.Legacy`, 7.158 s). Additional unmodified-production probes used authenticated schema-2 `ssds-rules/4` histories, real imports, real Support/Workflow and real prepare. Values below are `F=0`, `P=1`, `T=2`.

| Signed history | Import current | Subject valid | `sat(validity)` / `sat(content)` | Gate term / item gate term | Fresh gate lookup/preparation |
|---|---:|---:|---|---|---|
| D1, policy gate `ordinary`, LEGACY | T | F | F / T | F / F | absent / refused |
| D2, same | T | F | F / T | F / F | absent / refused |
| D3, same | T | F | F / T | F / F | absent / refused |
| D4, same | T | F | F / T | F / F | absent / refused |
| D3, no domain gate; item still declares it | T | T | T / not separately printed | policy requirement absent; item-only route still unavailable | original B3 item-only test pins absence |

All four gated chains qualified as current. Preparation's exact refusal was `policy requires no such gate on that subject triple at the rendering head`. None contained an eligible prior gate. This isolates the gate from absent acceptance, quarantine, malformed content or stale imported evidence. It does not prove every legacy subject in every history is invalid.

Production chain: `derivation/workflow.py:854` (`_subject_obligations`, native filter), `:911` (`gate_names`), `:917` (`required_gate`, native filter); `interface/operations.py:66` refuses preparation without that lookup; `admission/checks.py:621` checks it again against the reconstructed showing. `derivation/items.py:915` reads each item's gates on its worked subjects without a legacy exemption. `derivation/support.py:618` reads domain policy gates for validity without a native exemption. `support.py:364` admits mode-appropriate exact-triple imports to ACC; `:555` gives empty gate eligibility `F`. No forged gate was submitted to bypass preparation.

**LG-F2 — native reliance is affected, not only legacy-writing items.** On a further signed D3-source history I declared existing D4 subject `src` NATIVE at fixture genesis. With a current legacy import for `s1` and `valid(s1)=F`, a signed acceptance of `src` carrying `validity(s1)` was **REJECTED**, record refusal `STALE_BASIS`. An otherwise corresponding acceptance with `content(s1)` was **ACCEPTED**. This is an actual Admission consumer contrast, not just an arithmetic model. `support.py:241–267` explains it: validity consumption is content satisfaction ∧ subject validity; record consumption of the current import and content-only consumption have different meanings. Replacing a required validity dependency with content/identity is not an authorized workaround.

Consequently, support that truly passes through the legacy subject's validity is `F`, not merely qualified `P`: it cannot support unqualified native acceptance, and can block native tasks, reviews or gates that need that premise. Reach is dependency-sensitive, not “all native work stops.” The broader task/gate paths are source implications, not separately executed end-to-end campaigns here.

**LG-F3 — counterexample to “never”: native gate survives rollback.** One signed D1 trajectory used the existing `gated_recut('D1')` composition: a cutover changing fixture bytes from `a = 1` to `a = 2`, with a signed fixture MIGRATION equivalence asserting representation-only change; covering revising review; unqualified gate and native acceptance; transformation review; successful real integration at position 12; signed rollback; fresh `LEGACY_ACCEPTANCE` of the unchanged current triple. The equivalence's semantic truth was not tested; this exercises the governance machinery's treatment of signed judgments. Before rollback native validity was T. Afterwards:

```text
mode=LEGACY; fresh import current=T; prior native gate current=T
eligible gates=[sha256:8b3b1e5cd4a10f67f0bee60c21ad5a9546b29d1b4ffbf5e4fbbf45f4c5d5bbcc]
gterm=T; valid=T; required_gate=None; chain qualification current=true
```

The fresh legacy import supplied acceptance; the surviving **gate** supplied the separate gate conjunct. `support.py:561–578` keys eligibility by current triple, holder, acting/supersession and, **only while NATIVE D1/D2**, run. `state.py:760–778` applies the same native-only run target restriction. Catalogue §5.5 also distinguishes native D1/D2 runs from unchanged-triple reuse for other subjects. This finding is a bound on the liveness claim, not evidence of an unauthorized acceptance, and not a recommendation to cut over/roll back to evade the decision. Changed triples, losses, vetoes and stale premises can remove that reuse. Fresh LEGACY gate creation remains unavailable.

**Migration implications.** A fresh gated legacy ancestor can prevent a native descendant's validity-based acceptance even after an import. Cutting that ancestor over first, or providing its admissible native acceptance/gates in an appropriately composed cutover frame, can remove this particular obstacle. Same-item subject cutover is specified and LG-F3 executes it successfully. Simultaneous multi-subject migration was not exercised; its dependency closure and acyclicity cannot be presumed. A gated legacy meaning change cannot be bundled into a meaning-preserving cutover merely to escape the block. It may instead require the legacy process's own change/acceptance and absorption, then a separate cutover. No new universal migration order is established here. Parts inherit the subject's validity, and scope changes/fresh-tenure imports must still satisfy §§19.3–19.4/19.7.

## 3. Smallest stakeholder question (draft; 26 lines)

For content that stays LEGACY, who should supply the approvals that SSDS requires?
Today an imported legacy approval can still leave the subject invalid, and an SSDS item unable to integrate.
No fresh SSDS gate can be obtained there; a still-current gate from an earlier native stay may count.
Which rule should we adopt?

**A. Keep blocked and disclose.** Keep today's behavior and explain both limitations.
Use the existing cutover route when authorized, or work through the legacy process and absorption.
Cost: fresh gated legacy imports cannot support validity-based native work; gated items can remain blocked.
No behavior amendment; disclosure is needed. A new categorical ban would itself need amendment.

**B. Let SSDS approve both.** Allow SSDS gates on legacy content to satisfy item and subject requirements.
The legacy acceptance is still needed, but SSDS also judges whether the subject can be relied on.
Cost: dual approval and a changed legacy-authority boundary. Requires D3 amendment text.

**C. Import the legacy gates for both.** Let evidenced legacy approvals meet the corresponding SSDS gates.
This permits reliance and item completion while the subject stays under its legacy process.
Cost: define an exact mapping to each gate; a general release approval cannot silently cover extra item gates.
Requires D3 amendment text for import, currency, objections and missing/partial coverage.

**D. Separate the two approvals (recommended).** Legacy acceptance determines legacy subject approval;
SSDS judges its item's work separately, without that gate making the legacy subject valid.
This permits both native reliance on accepted legacy content and gated SSDS work that stays LEGACY.
Cost: define two explicit effects and their bindings; this is more than opening today's gate producer.
Requires D3 amendment text for both validity and item discharge, preserving other applicable safeguards.

I recommend D because it preserves legacy authority while retaining SSDS's responsibility for its own work.

### What the recommended amendment must actually decide

This is a proposed direction, not amendment acceptance or D4 authorization. The D3 owner must specify mode-sensitive requirements in §§5.5/19.1–19.2 and the separate item judgment in §§10.4/11.3–11.5 (with §10.2/record/producer consequences). Preserve exact scope/revision/tenure and current imported evidence, standing challenges, revocations, quarantine and applicable evidence requirements. Do not accidentally exempt missing approvals or unresolved adverse findings.

Bind the item approval to the actual item/work and state, specify whether and when it is reusable, and prevent it from supplying subject acceptance/validity. Explicitly settle how existing native gates after rollback are treated, how mixed-mode work is judged, and how stale or qualified decisions affect continuation. Reconcile the neighboring SD-125 question without claiming that its missing-acceptance decision already answers this imported-acceptance case. Recheck both negative and positive paths before any claim that the gap is closed. No design alternative was implemented in this review.

## Execution, limits and required answers

**Ran:** local clone; read-only Git identity/status/blob/diff checks; targeted `rg`/source reads; Python 3.13.13 from the already-present `/tmp/claude-1000/ssds-runtime-20261115/bin/python`, with `-B` and `PYTHONPATH=src`; the two named existing tests; the three inline probes retained below. No package install, network, shell ledger command, full suite, commit to either source checkout, or push. Signed fixture APIs create disposable local product/history Git objects; those are the handoff's requested signed-history probes, not source commits or operations on a real ledger. The fixture home is temporary; the gate prepare fixture redirects its home there. No real ledger was opened.

**Custody/retention:** the clone remained at the pin with a clean tracked/untracked status after the probes. Only this report was added to the calling repository; its unrelated untracked state was preserved. Fixture histories were cleaned up by their existing context manager, so their raw repositories/signatures are not retained independently. Reproducer source, observations and material record identities are retained here; this is reproducible diagnostic evidence, not an immutable retained-ledger qualification package. Keys and timestamps change on rerun.

**Fixture boundary:** existing helpers permit fixture-native genesis and enumerate a test-only admission surface beyond the frozen real-ledger surface. Keys, legacy acceptance citations, reviewer results, equivalence judgments and coverage inventories are synthetic inputs. Real signature verification, admission, storage/readback and derivation evaluate them; no test makes their scientific or historical assertions true. Neither F1 lifting nor the production legacy acceptance process is qualified by these probes.

**Not examined:** full SSDS/Core regression, package/distribution/release checks, live ledgers or deployment, actual historical legacy gate evidence or an implemented import mapping, all policies/subject kinds, exhaustive rollback/scope/loss combinations, mixed-subject cutover execution, production performance, scientific datasets/results and external issues. F1 and existing separate qualification/authority blockers, including SC-7B0S2-W1, are not resolved. This task does not claim G2/G3/G4 acceptance or authorization. Project PEM was not activated as a new implementation/migration workstream: this bounded diagnostic takes its semantic questions directly from the named current owners. No claim of historical absence or PEM reconciliation is made.

1. **Material findings:** SC-LG-1 and LG-F1–F3 above, including the signed native-consumer refusal and the prior-gate counterexample. The prior recommendation needs a validity decision as well as an item decision. All material tool findings are included; no agents were launched. No scientific finding is asserted.
2. **Realized results/gate evidence and null envelope:** **yes**, deterministic engineering results and a stakeholder decision brief. Examined exact accepted owner passages, the gate/import/support/item consumers and the signed trajectories above. The material unexamined areas are listed immediately above. Materiality basis: whether an apparently accepted legacy authority and a required item can actually be used without quietly transferring authority to SSDS. No scientific D1/D2 conclusion is made merely because fixture subjects have those domain labels; the reviewed semantic owner is the SSDS D3 architecture.
3. **Variants, selection and lineage:** **yes**. One pinned production snapshot, no production patches or mutants. **Nine signed fixture histories** executed: two existing B3 test histories; four domain variants plus one ungated policy control in probe A; one cutover/rollback history in probe B; one native-consumer history with two reliance-mode requests in probe C. These are seven new histories, not nine new ones; native/rollback stages and the two consumer requests are not double-counted as independent histories. All ran once and completed, with no failed execution or post-result harness repair. Investigation was adaptive: source inspection prompted the historical-gate counterexample, and the missing-gate result prompted the direct native-consumer contrast. Four policy alternatives were compared conceptually; none was built. Selection criterion was faithful explanation of both effects while preserving declared authority boundaries, not a favorable test count. No held-out data or blinded trials; all probes reuse the same repository fixture lineage (`_gate_decisions`, `_recutover_fixture`, cutover/carrier helpers). Prior report's development/mutant history was read as evidence, not rerun or counted as independent trials; its complete earlier search history is not reconstructed here.

### Reproduction and retained observations

The clone command used `--no-hardlinks --branch claude/2b-build` against the local repository. Before rerunning, verify HEAD equals the full pin above; a moving branch is not the evidence identity. From `/tmp/codex-lg/orchestrator`:

```bash
PYTHONPATH=src /tmp/claude-1000/ssds-runtime-20261115/bin/python -B -m unittest -v tests.ssds.test_gate_slice2b_repair.Legacy
```

Observed: both tests `ok`; `Ran 2 tests in 7.158s`; `OK`.

Each Python block below was executed via `PYTHONPATH=src /tmp/claude-1000/ssds-runtime-20261115/bin/python -B - <<'PY'` followed by that block and closing `PY`. The blocks are fixture diagnostics, not ledger CLI instructions.


#### Probe A — domains and no-policy-gate control

```python
import json
from tests.ssds._gate_decisions import gated_recut
from tests.ssds._recutover_fixture import fixture
from ssds.derivation import F, T
from ssds.interface.operations import Refused
for domain in ('D1','D2','D3','D4'):
    with fixture(gated_recut(domain)) as f:
        f.prepare_assessed(changed=False)
        imported = f.acceptance('s1', legacy=True)
        w, fw = f.w(), f.gate_workflow()
        entry = {'mode':'validity','target':{'unit':'s1','rev':w.s.cur('s1')},'class':'EXACT'}
        sat = w.d.sat(entry, w._value)
        content_sat = w.d.sat({**entry,'mode':'content'}, w._value)
        item = next(i for i in fw.items.all if i.unit == 'plan.work.item')
        try:
            f.shown(qualifying=[f.result['id']])
            refusal = 'UNEXPECTED SUCCESS'
        except Refused as exc:
            refusal = str(exc)
        row = dict(domain=domain, mode=w.s.mode('s1'), qualified_chain=f.admission.qualification(f.admission.chain()).current,
                   imported=imported['id'], current=w.d.current(imported['id']), valid=w.d.valid('s1'),
                   validity_sat=sat, content_sat=content_sat, gate=w.d.gterm('s1','ordinary',w._value),
                   gate_lookup=fw.required_gate(f.gate_target()), item_gates=item._subject_term_parts(frozenset({'s1'}))['gates'],
                   prepare_refusal=refusal)
        assert (row['current'],row['valid'],sat,content_sat,row['gate'],row['item_gates']) == (T,F,F,T,F,F)
        print(json.dumps(row), flush=True)
class Ungated(gated_recut('D3')):
    def extra_policy(self):
        return super().extra_policy().replace('gates = ["ordinary"]','gates = []')
with fixture(Ungated) as f:
    f.prepare_assessed(changed=False)
    imported=f.acceptance('s1',legacy=True)
    w=f.w()
    entry={'mode':'validity','target':{'unit':'s1','rev':w.s.cur('s1')},'class':'EXACT'}
    row=dict(control='no domain gate; item still gated',current=w.d.current(imported['id']),
             valid=w.d.valid('s1'),validity_sat=w.d.sat(entry,w._value))
    assert (row['current'],row['valid'],row['validity_sat']) == (T,T,T)
    print(json.dumps(row),flush=True)
```


#### Probe B — native integration, rollback and fresh import

```python
import json
from tests.ssds._gate_decisions import gated_recut
from tests.ssds._recutover_fixture import fixture
from ssds.derivation import T
with fixture(gated_recut('D1')) as f:
    f.changed_cutover('item', {'pkg/a.py':'a = 2\n'})
    _, gate, native_acceptance = f.gate_then_accept()
    f.review()
    k=f.publish_change()
    w=f.w()
    print(json.dumps(dict(stage='native integration', position=k, valid=w.d.valid('s1'),
                         gate_current=w.d.current(gate['id']), gate_id=gate['id'])),flush=True)
    f.rollback()
    imported=f.acceptance('s1',legacy=True)
    w=f.w()
    row=dict(stage='rollback and fresh legacy import', mode=w.s.mode('s1'), import_current=w.d.current(imported['id']),
             valid=w.d.valid('s1'), gate_current=w.d.current(gate['id']),
             eligible=w.d.eligible_gate_decisions('s1','ordinary'),
             gterm=w.d.gterm('s1','ordinary',w._value),
             required=w.required_gate({'gate':'ordinary','subject':w._triple('s1')}),
             qualified_chain=f.admission.qualification(f.admission.chain()).current)
    print(json.dumps(row),flush=True)
```


#### Probe C — native consumer through Admission

```python
import json
from tests.ssds._gate_decisions import gated_recut
from tests.ssds._recutover_fixture import fixture
from tests.ssds._fixtures import record
from tests.ssds._scenario import attested, content
from tests.ssds.test_phase_g_7a_schema import NATIVE
Base=gated_recut('D3')
class Consumer(Base):
    MODES={**Base.MODES,'src':NATIVE}
with fixture(Consumer) as f:
    imported=f.acceptance('s1',legacy=True)
    w=f.w()
    print(json.dumps(dict(stage='consumer setup', source_mode=w.s.mode('s1'),
                          consumer_mode=w.s.mode('src'), import_current=w.d.current(imported['id']),
                          source_valid=w.d.valid('s1'))),flush=True)
    for mode in ('validity','content'):
        w=f.w()
        dep={**content('s1',w.s.cur('s1')),'mode':mode}
        rec=record('ACCEPTANCE',target=w._triple('src'),outcome='PASS',actor=f.human(),
                   basis=[content('src',w.s.cur('src')),dep])
        got=f.by_human(*attested(rec))
        print(json.dumps(dict(reliance=mode,decision=got.decision,admitted=rec['id'] in got.admitted,
                              refused=dict(got.refused).get(rec['id']),reasons=got.reasons)),flush=True)
```

Probe A printed the following imported record identities in D1, D2, D3, D4 order:
`sha256:95a47cae8c4a9f2590081c6056cd76e0413c3b832bee8feb609e618a8ef9c900`,
`sha256:088ed9c1e9e7da3ebffd11ed4dedb5ecd7c7abfd824253e96192ed6fc38dece0`,
`sha256:52f481d8f39b894dba7d8f1f897f201f387608077c344568eb4f712de380782f`,
`sha256:f3619386d69ed7ce766125366237589564e1d1e65e5065743d48458ca15c5335`.
For each, the printed tuple (current, valid, validity_sat, content_sat, gate, item_gates)
was (2, 0, 0, 2, 0, 0); qualified_chain was true and gate_lookup null.
The no-domain-gate control printed (current, valid, validity_sat) = (2, 2, 2).

Probe B's full material output is preserved under LG-F3, including the gate identity.
Probe C printed source_mode LEGACY, consumer_mode NATIVE, import_current 2, source_valid 0,
then validity: decision REJECT, admitted false, refused ["STALE_BASIS"], reasons [];
content: decision ACCEPT, admitted true, refused null, reasons [].

