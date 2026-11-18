# C39 Stage S batch 9 and decision: bounded GPT-family check

## SERIOUS CHALLENGE

No new SERIOUS CHALLENGE. SC-S24 is a sound challenge to SD-190's incomplete premise. SD-221 resolves the ambiguity in favor of the Manual's intake-domain reading; the candidate applies that recorded decision consistently. F-S24a remains an expressly deferred D3 question, not a repaired or accepted-away review gap. The separately requested F-S24b probe confirms a D4 defect and does not change this bounded verdict.

## Verdict: PASS

**PASS for `af5a2c428a376134b7ba02615cde382df1e48bcc..e68a4a8850e57d1a9b33933e68c2c3d1b75fb42b`: the C39 reading, its four model cases, item 136's application, and the specified plan/register delta.** No blocking finding within that scope. One minor prose residue is noted below. This is technical review evidence, not an independent authentication of stakeholder answers, an admitted judgment, integration authorization, L10 closure, or production qualification.

Governing SSDP: **7.2.1**. Review date: **2026-11-17**. Reviewer: **Codex, OpenAI/GPT family**, engaged as `gpt-6-astra`; the supplied launch script and launch-log header identify that model. Those are launch metadata, not independent attestation of the serving model. No subagents were launched. This context did not author the candidate; it did read the author's rationale and Claude check. Shared source texts, fixtures, interpreter and test oracles remain common-mode dependencies. The independent contributions are owner-text reconstruction and direct probes of production derivation.

## Findings and dispositions

### F-S24b confirmed — high consequence, outside the C39 verdict; earliest owner D4

**Locations:** `orchestrator/src/ssds/derivation/judgment.py:611-613,634-641`; `orchestrator/src/ssds/derivation/plans.py:62-82,136-146`. Governing meaning: `orchestrator/docs/ssds-8.0-architecture.md:513-523` (§5.10(b)), with independence at line 549 (§5.10(f)).

Yes: a unit covered only by a file-path scope entry can disappear from both a transformation review's and an integrated-item review's judged content. I probed both real functions through the existing ledger/tree fixture and `derive`, without replacing judgment or scope resolution.

| Probe | Scope resolves to | Actual `W` | Actual judged authors |
|---|---|---|---|
| transformation, scope `["u"]` | unit `u` | current `u` | `agent:A/1` |
| integrated item, scope `["u"]` | unit `u` | current `u` | `agent:A/1` |
| transformation, scope `["u.md"]` | unit `u` | empty | `UNKNOWN` |
| integrated item, scope `["u.md"]` | unit `u` | empty | `UNKNOWN` |
| transformation, scope `["u.md", "v"]`; earlier same-work `v` by B, new `u` by A | both units | only `v` | only `agent:B/1` |

The single-unit cases fall back to unknown authorship, so they do **not** demonstrate permissive agent independence. The mixed case is more consequential: it retains a nonempty `W` while dropping A. This can affect objection reach, authorship-based independence and retained-content comparison, all of which consume the one `W`. It is a violation of coherent §5.10(b), not evidence that §5.10 needs weakening.

**Prefix qualification:** `plans.resolve` resolves `src/` to the unit owning `src/u.md`, but both prefix ledger fixtures were refused by the record schema before derivation: `TASK_RESULT: field binding outside its grammar`. `orchestrator/src/ssds/ledger/schema.py:575` uses `list_of(is_unit)` for `binding.write_scope`. Thus I confirmed file-path exclusion, and confirmed a prefix representation restriction; I did not demonstrate an admitted prefix review with missing `W`. The accepted top-level filename `u.md` is enough to demonstrate the former defect. Admission's context construction also preserves raw entries (`admission/checks.py:469-474`), rather than resolving them into unit IDs.

**Boundary and next action:** these are schema-checked synthetic histories fed into real derivation, not requests processed through authenticated Admission, task issuance and integration. No end-to-end self-review exploit is claimed. Route repair/qualification to the existing D4 judged-content owner, include both work-target forms, retained same-work content and mixed-scope authors, and reconcile path/prefix representation at its actual boundary. The batch already routes F-S24b before L10 (`qualification/ssds80/GATE-LIFT-STAGE-S-ROUND-SSDS-8.0.md:1173-1177`); this report supplies the discriminating evidence. No repair was made or accepted. Revisit when that owner is repaired and its full consumer path is tested.

### N1 — low, non-blocking prose residue; earliest owner the batch's review evidence

**Location:** `qualification/ssds80/GATE-LIFT-STAGE-S-ROUND-SSDS-8.0.md:1111-1112`: option A would add a human disposition “for content its review has already judged.” This retains the presupposition that the same-family check explicitly corrected. Lines 1101-1107 and option B's cost at 1126-1128 correctly explain that such a review is not assured.

Make that clause conditional, or remove it, at the next authorized edit. It does not block this check: the missing-review cost is prominent immediately above it, is presented in item 136's second question, and is expressly carried by SD-222. The S-24 row and cases do not depend on the erroneous presupposition.

### E1 — evidence limit, not a discovered transcription error; decision-record custodian

**Location:** `qualification/ssds80/STAKEHOLDER-DECISION-2026-10-13-SSDS-8.0-WORKFLOW-LAYER.md:1587-1604` (item 136).

Item 136 contains both questions, both sets of option labels/descriptions, both recorded selected answers, and the resulting SD-221/SD-222 decisions. Those are mutually faithful and agree with batch 9 and the application. The supplied material does not include a separately bound original question-dialog response transcript; I did not authenticate who selected the answers or verify verbatim transcription against that transcript. The PASS covers internal fidelity and the requested application against the recorded decisions, not independent proof of stakeholder assent. No record text was treated as tool authorization.

## Results against the five requested checks

1. **SC-S24 holds.** The five baseline blob prefixes in batch 9 match exactly (full bindings below). The quoted passages are present at the cited sections: Manual §18.1 (line 1159), §1.8 (306), §18.2 (1171-1178), §18.5 (1207); catalogue §10.2 (1295), §18.1 (1914), §18.4 (1950); and baseline register §18 row at line 191 (candidate line 195). The §18.1 domain is content not produced by an admitted request; §1.8 expressly permits admitted work to write otherwise unowned content. S3 intake schedules work; §18.5's exclusion from governing use is not conditional on having an intake object. “Uncovered or foreign observed change” is ambiguous in isolation, and batch 9 fairly presents the strongest contrary reading and the undefined “observed change” term. Its pre-A9 explanation is labeled a possible explanation, not established history.

   I searched the Manual, catalogue, G2 register, Phase G and gate-lift plans, Stage S round and stakeholder record for the material intake/ADMISSION/uncovered wording, then read the relevant definitions. No omitted accepted text found there requires the new admission-entry object. The strongest contrary explicit statements are Phase G's aside at line 178 and §6 at 399, both explicitly superseded by SD-221. Its package-table wording at 132 is read through GR14, which defines foreign changes as absorptions. GR14's genesis classification example (375-381) also shows that classification need not have an intake object. A11's offer route, including unnamed shared-content review requirements, remains applicable; exempting the admission entry from intake does not exempt an independently existing offer or absorption.

2. **S-24 realizes SD-221 and nothing more.** The new row is `workplans/active/SSDS-8.0-G2-SHADOW-D4-WORKPLAN.md:327-332`. Earlier S-2/S-3 rows were not edited. “Observed change” there is expressly GR14's foreign change, retaining its fences/no-governed-change exclusions; it is not a claim that every absorption is an object. S-24 introduces neither a new target nor an identity kind, does not change human disposition, R139's diff base, R162's existing foreign form, or the offer/delta routes.

   `state.py:678-687` excludes every non-ABSORPTION entry, fences and changes with no relevant paths. `s3.py:191-215` derives foreign intake from that set, with separate delta and offer loops. Direct real-derivation probes for the same newly unclassified file gave: admitted integration → zero foreign changes and zero intake obligations; absorbed change → one foreign change and one intake obligation; fencing absorption → neither. These corroborate the current behavior. They do not close the explicitly owed L10 production test through real Admission.

3. **Item 136 is internally faithful, within E1's limit.** “Replace SD-190” maps to SD-221, no new part and no admission-entry intake. “Later amendment batch” maps to SD-222, not to “Accept as is”: a question is deferred and disclosed at L10, with no current change to §13.3. F-S24b is explicitly not decided. The Manual's coverage table (820-830) supports the existential claim that an item writing only unowned content *may* lack a review; this does not waive the separate `AUTHOR`, `MIGRATE`, repair-regression or policy-raised obligations for items to which they apply.

4. **The four expectations follow from their sources.** `cases_gl_intake.py:289-307` discriminates admitted unowned content, absorbed unowned content, a records-only admission and a fence. `intake_gl.py:210-221` preserves the foreign-change exclusions. The first case refutes `admission_entry`, which makes the accepted effect-bearing admission an object as SD-190 intended; the other shared cases avoid falsely attributing foreign/records-only differences to SD-190. This is a bounded reproduction of the distinguishing object rule, not a complete implementation or qualification of option A's proposed publication classes, schema, standing and disposition pipeline. In particular, the model has no OVERTAKEN/UNKNOWN publication dimension. No broader claim is warranted by four cases.

5. **No new live contradiction found.** Revision 9 preserves revision 7's separate unresolved status and revision 8's acceptance; its S-24 row remains explicitly conditioned on this bounded check. Gate-lift revision 174 closes the A-G25 part at line 4828, explicitly supersedes the later C39 carry references at 4853-4857, and keeps F-S24b, SD-222's disclosure and the L10 production pin open at 6931-6937. Item 136 explicitly supersedes Phase G's two admission-entry statements. Older question/revision prose is historical under these dispositions; it is not a second live instruction. R162's foreign-intake behavior remains intact. N1 is a local explanatory residue, not a competing rule.

**Out-of-matrix check:** I separately considered an admission that narrows/removes a unit and leaves unchanged bytes under `ssds.unclassified`, as well as admitted content that shares an offer. The first remains outside the admission-entry intake rule regardless of a byte diff (and leaves the disclosed review/prompt gap); the second retains the offer's own review and disposition constraints. Neither justifies inventing an admission intake object or permits unclassified content to become governing authority. F-S24b was the surviving implementation counterexample, and remains outside the requested verdict.

## Identity and custody

The original workspace stayed on `af5a2c428a376134b7ba02615cde382df1e48bcc`. I cloned it without hardlinks to `/tmp/codex-c39-check`, checked out that baseline, fetched the supplied bundle, and detached at `e68a4a8850e57d1a9b33933e68c2c3d1b75fb42b`. The range contains exactly two commits and seven changed files; production code, protocol source, distributions and release state are unchanged. Only this report was written in the original repository. No branches, ledger entries or stakeholder records were changed.

| Bound object | Git blob / SHA-256 |
|---|---|
| Baseline Manual | `38f75696a94a3eb8565fccb3f09f2eba6bbc09c9` |
| Baseline catalogue | `90bf3eae031966bc7f2324082428ef33c381fd46` |
| Baseline G2 register | `ba9e74a19d3cb7899053c77d6c1f10653e2728a8` |
| Baseline Phase G plan | `f68fbc3dc2070c0cf599997a0fd865a1983a2ae9` |
| Baseline stakeholder record | `bad053964b3b77ce5e787c78d2b55321d41f3573` |
| Candidate G2 register | `8c0ccd285861f1d5568dc374576dd9cbb93c41a9` |
| Candidate gate-lift plan | `97cb553cc3fe75b9baa7ca87cdaa8eab6475544b` |
| Candidate batch-round file | `2a7e79aaaa3f9c74cc15333a2825cfc073bfdf03` |
| Candidate stakeholder record | `dfcf9035b6d7e7e1210a9240d96cea2deca0af0b` |
| Supplied decided bundle SHA-256 | `dbe94d31dd0f0a706e82d0c3317cb589313e107f300ee2e56ccaa02a2f422cbf` |
| Handoff SHA-256 | `e7f4c2cb3a5bcf9d75c3ad5d6291395f6473b6ab6d935db34d501b10e821c1d9` |

`PROTOCOL-RELEASE-STATE.yaml` independently identifies accepted-current SSDP 7.2.1, public source `aaeaf8b6b2121b9fb8aba31917c8265649c43954`, recovery `efdd1b59a7592b1cecef0a0013c35b54a7a6315d`. These identities were read, not inferred from the branch. The software-design role, universal kernel, architecture, workflow, definition and testing owners guided the check. Project PEM was not activated: this is a bounded text/application review and local diagnostic, not mature-mechanism replacement or recovery. No historical memory note supplied a verdict premise.

## Executed checks and limits

All executions used `/tmp/claude-1000/ssds-runtime-20261115/bin/python` against the isolated candidate.

| Check | Result | Retained local log |
|---|---|---|
| `python -I qualification/ssds80/models/run_models.py --seeds` | PASS; intake 49 cases, zero settled misses, zero missing refutations; seeds OK | `/tmp/c39-models.log` |
| `python -m unittest discover -s tests -v` | 435 tests, OK, 3 skipped | `/tmp/c39-protocol-tests.log` |
| `python source/release_state.py` | coherent, exit 0 | `/tmp/c39-release.log` |
| `git diff --check af5a2c42 HEAD` | exit 0 | command result |
| Existing `tests.ssds.test_judgment` and `tests.ssds.test_s3`, loaded with candidate source/test paths | 30 tests, OK | `/tmp/c39-derivation-tests.log` |
| Reviewer's direct derivation probe below | final execution exit 0; F-S24b reproduced; two prefix histories explicitly schema-refused | `/tmp/c39-probe-v5.log` |

The custom probe's first four executions stopped on harness issues: prefix binding grammar; the same restriction after changing a task token; duplicate reserved-unit declaration; and printing an S3 obligation through nonexistent `target` instead of `about`. No production source was edited. The final script preserves the prefix refusals as observations and completes the remaining histories. Earlier outputs remain `/tmp/c39-probe.log`, `/tmp/c39-probe-v2.log`, `/tmp/c39-probe-v3.log`, `/tmp/c39-probe-v4.log`. Successful results were not substituted for the failed attempts.

**Not examined or qualified:** the full orchestrator suite; authenticated real-Admission integration of the new-file example; live ledger/publisher/Dispatcher execution; exhaustive §18.5 enforcement; all Manual sections or all historical review claims; scientific D1/D2 semantics; production security/performance; independently authenticated question-dialog responses. No package rebuild was needed for this read-only review of a delta with no protocol-source/generated-descendant change. The L10 production pin and F-S24a amendment/disclosure remain required by their own owners. Green model and regression results do not close them.

## Required inquiry answers

- **Material findings, including tools/agents:** F-S24b's file-path omission is confirmed, with a mixed-scope missing-author counterexample and a separate prefix-schema restriction. N1 is minor prose residue; E1 is an authentication/transcription coverage limit. No further material finding within the bounded C39 delta. No agents were launched.
- **Realized results / gate evidence and null envelope:** yes. This review ran deterministic design models, regressions and real-derivation fixture probes, and prepares evidence for the bounded register decision. It examined intake-object classification, decision/application consistency, raw scope resolution, judged content and authors. It did not produce a scientific experiment or review numerical/scientific outputs. The materially unexamined areas are listed immediately above; their materiality is whether they could change this reading, prove actual Admission behavior, authenticate the decision, or close the separately retained L10 obligations. No retention/projection change to the product was made; results are retained in this agent report and local logs.
- **Variants, selection and lineage:** yes. In the new S-24 cases, two semantic readings (`settled`, `admission_entry`) are evaluated across four cases, seven case/reading pairs. They are a subset of the unchanged runner's S5 inventory: 19 modules, 649 cases, 980 case/reading evaluations and 194 module/reading combinations (not 194 independent scientific models). The runner also compares five S1 rule sets on 23 cases, two S2 rule sets on 22 cases, four S3 routing readings on 31 cases, two S3 identity readings, literal versus amended eligibility, and settled versus revision-2 lifecycle properties (14,508 chains each, length at most four), plus the existing seed/inventory programs. These counts are separate families, not an independence claim; seeds overlap historical questions and are not added into an invented total. The reviewer probe has ten final scenario configurations: two unit-scope controls, two file-path cases, two prefix attempts, one mixed-scope case and three intake-entry histories. Eight reach their queried outputs; two are refused before judgment derivation. It evolved through five executed harness versions, with failures/corrections described above; repeated configurations are not additional independent scenarios. These are synthetic, deterministically constructed cases, chosen to discriminate the cited owner rule and F-S24b, with no held-out dataset, tuning score or selected product survivor. Candidate source stayed fixed throughout. No delegation or resumed trial lineage was added. Earlier author/model-development and same-family trial histories are not fully available: local counts are known counts only, the prior interval is unknown, and no aggregate trial count or unbiased-performance claim is made.

## Reproduction of the reviewer's probe

The final script is embedded below so the finding does not depend on `/tmp` retention. It imports the candidate's existing fixture builders below the real derivation boundary; it does not authenticate synthetic requests. With the supplied bundle checked out at the bound candidate in `/tmp/codex-c39-check`, save the block to `/tmp/c39-probe.py` and run the interpreter above with `-I /tmp/c39-probe.py`.

```python
import sys
import json
sys.path[:0] = ['/tmp/codex-c39-check/orchestrator/src', '/tmp/codex-c39-check/orchestrator']
from tests.ssds.test_judgment import History, key, actor
from tests.ssds._scenario import Scenario, judgment
from ssds.derivation.plans import resolve, units_in
from ssds.derivation.s3 import Consequences

for form, scope in [('unit', ['u']), ('path', ['u.md'])]:
    for target_kind in ('transformation', 'integrated'):
        h = History()
        if target_kind == 'transformation':
            x = h.candidate({'u': 1}, 'A', 'k', scope)
            target = {'transformation': x}
            frame = {'transformation': x}
        else:
            h.enact('a', 'k', {'u': 1}, 'A', scope=scope)
            target = {'integrated': 'ITEM', 'of': key('k'),
                      'at': f'sha256:{h.sc.position - 1:064x}', 'changes': [], 'scope': scope}
            frame = 'ADMITTED'
        r = judgment('REVIEW', target, 'PASS', actor='human:SHA256:reviewer', frame=frame)
        h.sc.admit(r)
        d = h.derive()
        atoms, errors = resolve(d.s.view, scope)
        print(json.dumps({'case': target_kind + ':' + form, 'resolved_units': sorted(units_in(d.s.view, atoms)),
                          'errors': errors, 'W': sorted(d.j.judged_content(r['id'])),
                          'authors': sorted(d.j.judged_authors(r['id']))}))

# Prefix spelling, with a real declared unit under that prefix.
manifest = '[[unit]]\nid="u"\nkind="D4"\nscope=[{path="src/u.md"}]\n'
for target_kind in ('transformation', 'integrated'):
    sc = Scenario(manifest, {'src/u.md': 'u0\n'})
    x, _ = sc.integrate({'src/u.md': 'u1\n'}, actor('A'), 't1',
                       lineage=[actor('A')], binding_extra={'write_scope': ['src/'], 'item_key': key('k')})
    target = ({'transformation': x} if target_kind == 'transformation' else
              {'integrated': 'ITEM', 'of': key('k'), 'at': f'sha256:{sc.position - 1:064x}',
               'changes': [], 'scope': ['src/']})
    r = judgment('REVIEW', target, 'PASS', frame={'transformation': x} if target_kind == 'transformation' else 'ADMITTED')
    sc.admit(r)
    try:
        d = sc.derive()
    except AssertionError as exc:
        atoms, errors = resolve(sc.view(), ['src/'])
        print(json.dumps({'case': target_kind + ':prefix', 'resolved_units': sorted(units_in(sc.view(), atoms)),
                          'errors': errors, 'fixture_refused': str(exc)}))
        continue
    atoms, errors = resolve(d.s.view, ['src/'])
    print(json.dumps({'case': target_kind + ':prefix', 'resolved_units': sorted(units_in(d.s.view, atoms)),
                      'errors': errors, 'W': sorted(d.j.judged_content(r['id'])),
                      'authors': sorted(d.j.judged_authors(r['id']))}))

# A mixed scope can retain another author's content while omitting A's path-covered unit.
h = History()
h.enact('a', 'k', {'v': 1}, 'B', scope=['v'])
x = h.candidate({'u': 1}, 'A', 'k', ['u.md', 'v'])
r = judgment('REVIEW', {'transformation': x}, 'PASS', frame={'transformation': x})
h.sc.admit(r)
d = h.derive()
assert {u for u, rev in d.j.judged_content(r['id'])} == {'v'}
assert d.j.judged_authors(r['id']) == frozenset({actor('B')})
print(json.dumps({'case': 'transformation:mixed', 'W': sorted(d.j.judged_content(r['id'])),
                  'authors': sorted(d.j.judged_authors(r['id']))}))

# Same bytes and effective ownership, three distinct entry histories.
manifest = ''  # The fixture declares the reserved ssds.unclassified leaf itself.
for entry_kind in ('ADMISSION', 'ABSORPTION', 'FENCE'):
    sc = Scenario(manifest, {})
    if entry_kind == 'ABSORPTION':
        sc.absorb({'notes.txt': 'new\n'})
    else:
        sc.integrate({'notes.txt': 'new\n'}, actor('A'), 't1', binding_extra={'write_scope': ['notes.txt']})
        if entry_kind == 'FENCE':
            sc.fence(1)
    d = sc.derive()
    print(json.dumps({'case': 'intake:' + entry_kind, 'foreign': [c.absorption for c in d.s.foreign_changes],
                      'intake': [list(o.about) for o in Consequences(d).intake]}))
```
