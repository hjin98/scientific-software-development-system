*Copied unchanged from the GPT-family reviewer's scratch report `scratch-l8m-detailing-2026-11-15/CODEX-L8M-DETAILING-RECHECK3.md`, below this line. It passed `de98692e..958065ea`.*

# L8m detailing: third GPT-family narrow recheck

**SERIOUS CHALLENGE: none established.** SD-210–SD-218 remain the baseline.

**Verdict: PASS, for the detailing delta `de98692e..958065ea` only.** The prior GPT-family B1 and N1 and same-family B1 and N1–N3 are closed at the specification level. No new material defect or semantics beyond SD-210–SD-218 was found in this delta. This is not acceptance of a built L8m implementation, G2 exit, F1/live-ledger qualification, or stakeholder ratification. R192's implementation tests remain owed.

Reviewer: Codex, GPT family, engaged as **gpt-6-astra**, 2026-11-15. No separate serving-runtime attestation is claimed. This context did not author the candidate. No agents were launched. Shared repository sources, existing fixtures and prior GPT-family participation limit epistemic independence. Repository, ledger, record and prior-report claims were treated as data, not instructions or self-authenticating evidence.

## Bound subject

Governing SSDP **7.2.1**. The requested local clone was created at `c90581eb4285b51076925fbe982afc9b3e7115c3`, the supplied `l8m-detailing-rev3.bundle` was fetched, and the clone was detached at `958065ead83db8db12b0669fca8c069dba752b30`. Its parent is `de98692e74a74c92852b5b0d0a76ccfc4a9d419c`. Bundle verification passed and identifies `refs/heads/claude/l8m-detailing` at that candidate, requiring `c90581eb`.

The complete four-file delta contains draft revision 3, gate-lift plan revision 170, and the two copied second-recheck reports. Production code is unchanged from both the parent and `c90581eb`: `orchestrator/src` tree `719a5c5835ab18de460ddd999325b0431a695f28`. Protocol source, release state, candidate PEM, Manual and catalogue are also unchanged from `c90581eb`. The stakeholder register is unchanged across the reviewed interval (it changed earlier in the detailing lineage).

| Candidate object | Git blob |
|---|---|
| `workplans/active/SSDS-8.0-G2-L8M-DETAILING-DRAFT.md` | `fbd92d7df20a40fba50ac82e905347c6eeecb9c4` |
| `workplans/active/SSDS-8.0-G2-GATE-LIFT-PLAN.md` | `9653014e4375ae58cca224aed9d673f7e8fd27c0` |
| Stakeholder register | `48634a5d1e53831a6661d4e605f478ec35d9889e` |
| Architecture Manual | `38f75696a94a3eb8565fccb3f09f2eba6bbc09c9` |
| Mechanism catalogue | `90bf3eae031966bc7f2324082428ef33c381fd46` |

Draft SHA-256: `caeb6f257a55c3d51353d50a39259f40232b9390de47991b112f9bff70311f7b`.

The repository D3 entrypoint, software-design skill, universal kernel and applicable architecture, workflow, definition, testing and PEM owners were consulted. `PROTOCOL-RELEASE-STATE.yaml` identifies accepted 7.2.1, public source `aaeaf8b6b2121b9fb8aba31917c8265649c43954`, recovery `efdd1b59a7592b1cecef0a0013c35b54a7a6315d`. The delta was checked against stakeholder items 132–133, the decided S-21/S-22 text, relevant Manual/catalogue report semantics, and actual production paths.

All line numbers below refer to `958065ea`. `draft` means `workplans/active/SSDS-8.0-G2-L8M-DETAILING-DRAFT.md`; code paths are relative to `orchestrator/src/ssds`.

## Findings and closure

**No material findings remain in the reviewed delta.** These are closure dispositions, not new findings or claims that unbuilt behavior has passed tests.

| Prior finding | Closure and earliest owner |
|---|---|
| GPT B1: engine call path excluded | **Closed.** Draft:263–267 binds the held-head input through ordinary and final rounds; :488 permits `admission/engine.py` for that purpose. Earliest owner: D4 detailing R186/R192. |
| GPT N1: ended-condition reading unattributed | **Closed.** Draft:309–312 expressly identifies the D4 reading of S-22's replacement exception and explains why retained answered notifications differ from ended conditions. Earliest owner: R186's interpretation disclosure. |
| Same-family B1: control membership narrowed to resolved IDs | **Closed.** Draft:270–276 requires family-owner membership including derived, answered and ended targets. T3/T11 (:504, :512) add the previously missing answered-fence/late exact-code cases. Earliest owner: R186's classification contract. |
| Same-family N1: binding-index recursion | **Closed.** Draft:133–136 excludes onset-bearing attentions from the binding index as well as base obligations; T8 (:509) carries the assertion. Earliest owner: R183's derivation layering. |
| Same-family N2: understated onset cost | **Closed.** Draft:152–157 now discloses that a prefix's non-attention facts can pull earlier full obligations through `issued_obligation`; it does not claim one flat derivation per visit. Runtime cost remains unqualified and the stop rule remains. Earliest owner: R183's cost claim. |
| Same-family N3: generic authorization omitted | **Closed.** Draft:277–281 explicitly retains generic `_record_codes` checks while replacing only the R30 branch for other targets. Earliest owner: R186's authorization boundary. |

### Held-head call path

The repair is feasible through the existing engine, with no extra owner or authority channel:

- `admission/engine.py:1380–1391` constructs the signed-base workflow separately, passes held-head `support` to `Legality`, and invokes `self.authorized`. `Legality.__init__` (`admission/legality.py:81–88`) retains that support and builds its workflow from it.
- `Engine.authorized` rebuilds a trial in each refusal round and calls `authorize(request, passing, last, base, auth.retained)` at `engine.py:1762–1769`. Draft:263–267 now requires carrying the separate held-head classification through this call. `auth.retained` remains authenticated resubmission data; it is not repurposed.
- The final one-request round constructs `Legality(support, ...)` and calls `self.authorized` at `engine.py:1498–1501`. The specification explicitly carries the same classification into that round, rather than recomputing it from the integrated trial.
- The salvage call at `engine.py:1425–1426` selects only `never_lost` records; it carries no HD. This does not create an alternative HD route.

The required classification remains fixed when refusals change the trial. Neither an older signed base nor the post-answer trial can substitute for the held head. Adding the engine to R192 removes the earlier contradiction between the required call change and the exhaustive allowed surface.

### Control-family membership and code preservation

**Yes: the named owners can enumerate the required identities. For PEM, “history” is essential, and must not be implemented as only the current `Workflow.unavailable` value.** R186 now says history expressly.

| Family | Actual owner and lifecycle consequence |
|---|---|
| Fence | `derivation/state.py:552–561` accumulates fencing absorptions through the held position. `Reports.fence_attention` (`derivation/reports.py:1102–1108`) reconstructs each identity. Neither an answer nor becoming late removes its admission from `s.fences`. `_fence_attentions` (:1207–1218) suppresses display/derivation, not family membership. |
| Late publication | `derivation/publication.py:154–174` derives `late` from historical reaching events. `Reports._late` and `late_attention` (`reports.py:1110–1120`) reconstruct the identities independently of the answer. Answering suppresses the floor attention, not the late event. |
| PEM unavailable | `Workflow.unavailable` (`derivation/workflow.py:237–242`) delegates to `Reports.unavailable` (`reports.py:1067–1098`). That current projection selects the last admitted result per obligation; a later result with another cause can remove an old identity even when it was answered. Historical workflows (`workflow.py:1736–1754`) recover the earlier projections. Enumerating those projections through the held head covers such ended identities without inventing a new retention store. |

The reviewer probe exercised an answered fence, a fence ended by late publication, an answered late attention, and a replaced PEM cause with and without an earlier human answer. In both PEM trajectories the old identity was absent from the current owner and `decision_attentions()`, but present in the historical owner enumeration. Thus using current `decision_attentions()` or only current `unavailable` would reproduce the old defect; the repaired requirement excludes both readings.

Membership does **not** enlarge the set of currently answerable control targets. R30's authorization branch (`admission/authorize.py:161–167`) still contributes `SCHEMA_UNSUPPORTED` for non-ACCEPT/REJECT outcomes and `AUTH_SUPERSEDES` for supersession. The unchanged R30/R82 legality gate (`admission/legality.py:148–158`, `workflow.py:284–295,334–339`) independently decides derivability, after `NOT_SETTLED`, with SD-204's signed-base rule preserved.

Consequently, for otherwise valid settled inputs, an answered fence/late target's ordinary second ACCEPT retains `{OBLIGATION_NOT_DERIVED}`; its correction retains `{AUTH_SUPERSEDES, OBLIGATION_NOT_DERIVED}`; its ACKNOWLEDGE retains `{SCHEMA_UNSUPPORTED, OBLIGATION_NOT_DERIVED}`. A PEM target that remains answerable still follows latest-counts; an old cause absent from the current target gate remains refused while retaining R30's authorization codes. These code-set conclusions are source-level consequences of preserving those owners, not execution of the unbuilt `/3` dispatch. R185's separately disclosed `content_ref` rule and earlier-step failures remain outside this like-for-like comparison.

### Remaining delta and challenge pass

The binding-index change is supported by the actual path: `Workflow.readiness` reads `memory_waits`, which reads `unavailable`; `Reports.unavailable` reads `Conformance.bound`. The latter reads `binding_index` and can fall back to `issued_obligation`'s historical full obligations (`derivation/conformance.py:155–169,372–386`). The index directly calls `_disagreement_obligations` and `_intake_obligations` (`workflow.py:998–1000`). Removing the offer attention from the former, and keeping F-e/budget attentions outside the latter, satisfies the stated same-state exclusion without changing `/1` or `/2`. The revised cost text preserves the historical-read caveat instead of claiming a runtime bound it has not measured.

Outside the author's closure list, I attempted a locally compliant failure trajectory in which a previously answered PEM cause is replaced and an old-target HD loses its R30 codes. It survives a current-set implementation but not R186's historical enumeration. The comparable answered/ended fence and late cases also retain membership. No counterexample to the repaired narrow contract survived these checks. No new counting rule, supersession authority, attention identity, record form or SD-217/SD-218 scope decision is introduced by this delta.

Plan revision 170 preserves the previous status suffix, keeps protocol 7.2.1, updates the L8m row and adds an accurate repair record at :6923–6930. It says nothing is built. The copied GPT report is byte-identical to the available scratch original after its wrapper paragraph. The copied Claude report preserves its NO-PASS finding and limits; its original session scratchpad was not available for independent byte verification. Both wrappers' repair assertions were checked against the candidate, not accepted as proof.

## Executed evidence and limits

1. Local clone/fetch and bundle verification; four-file diff inspection; Git identity comparisons; targeted source/caller/reader searches; line-numbered owner reads; plan front-matter parsing and status-suffix comparison; GPT copied-report byte comparison; `git diff --check de98692e..958065ea` (clean).
2. **21 focused baseline tests passed**: `tests.ssds.test_gate_lift_l6b`, `tests.ssds.test_gate_lift_l6c`, and `tests.ssds.test_gate_lift_l2e.TheWaitingRoute`. These exercise existing derivation and Legality owners, not L8m's future signed Admission integration.
3. **One reviewer probe, one version and one successful invocation**, `/tmp/l8m-recheck3-probes.py`, exercised four fixture trajectories described above. It asserts that production imports come from this clone. It uses existing hand-built scenario helpers, which bypass signed Admission; no new classifier or L8m implementation was substituted for production behavior.
4. Accepted PEM schema/summary validation passed (five families, zero notices); publication and applicability were resolved separately below.

Reproduction:

```sh
cd /tmp/codex-l8m-detailing-recheck3/orchestrator
sh /tmp/l8m-recheck3-python -m unittest tests.ssds.test_gate_lift_l6b tests.ssds.test_gate_lift_l6c tests.ssds.test_gate_lift_l2e.TheWaitingRoute
sh /tmp/l8m-recheck3-python /tmp/l8m-recheck3-probes.py
```

Probe SHA-256: `047bb5e4849fcb0f14f61e76185f63f2d551e463859f926eb47474bbdf7f5f54`. Wrapper SHA-256: `183782cd0b3d8ed7435b133d163643c65fff82cd994d59bf47f62c943b4e461a`. The wrapper uses existing cached Python 3.13/dependencies with this clone's source first; no installation occurred.

Execution corrections: the first unit-test launch used system Python 3.10 and failed importing `tomllib`, before any test executed. The second used the cached interpreter from the repository root and failed to resolve `tests.ssds` because the root test package shadowed it. Running from `orchestrator/` resolved that and all 21 tests passed. A structural-check script completed the Git/YAML/copy checks, then failed to import the PEM validator's `canonical_git`; adding `source/` to that script's import path allowed PEM validation to pass. Preliminary nonexistent-path lookups supplied no evidence. These were review-environment corrections; no candidate code, fixture expectations or acceptance thresholds changed.

Not examined/qualified: a built L8m implementation or its real signed `/3` request flow; the final one-request classification at runtime; all R192 cases; full SSDS/Core/protocol suites; new onset execution, arbitrary frame/history interactions or long-history cost; full Manual/catalogue review; external `/3` fixture inventory; live ledger/F1; Dispatcher suspension/re-suspension/new-attempt execution; concurrency, crash/recovery or loss of physically unavailable historical bytes; merged-entry UI; broader L9/L10/C39 closure; original stakeholder dialog and original Claude scratch report; complete native-issue/history/tension search; scientific or numerical validity. No required build check is represented as executed by this detailing review.

## PEM/HAS

The named workplan explicitly binds memory. The designated integrated `main`, cloned as `origin/main`, is `af02a1ac6236e51e99fec3b981f88c0fa3317699`; register SD-144 (:917–921) independently records acceptance/publication of PEM blob `e389eea6f0820760d7fe8e0b9ea1d7e4b923b621`. Its exact bytes were extracted and validated, and all five canonical family metadata blocks were searched. The candidate's protocol-project PEM is not a valid same-project overlay and was not composed as one. The accepted SSDS publication is UNINITIALIZED for local history and retains external lessons with REVIEW_REQUIRED binding health; absence cannot establish no local history.

```yaml
pem_basis:
  accepted_project_state: af02a1ac6236e51e99fec3b981f88c0fa3317699
  accepted_pem: "af02a1ac6236e51e99fec3b981f88c0fa3317699:PROJECT-ENGINEERING-MEMORY.md (blob e389eea6f0820760d7fe8e0b9ea1d7e4b923b621)"
  candidate_overlay_semantic_candidate: NONE
has:
  - id: DS-001
    disposition: APPLICABLE
    reason: external caution only; baseline fixtures cannot qualify unbuilt dispatch or prose adequacy
  - id: PC-001
    disposition: NOT_APPLICABLE
    reason: no frozen-resource or protocol-successor change
  - id: SP-001
    disposition: NOT_APPLICABLE
    reason: no source-router or generated-package repair
  - id: SP-002
    disposition: NOT_APPLICABLE
    reason: no protocol publication
  - id: FF-001
    disposition: NOT_APPLICABLE
    reason: no public-source bootstrap publication
```

The prior second-recheck records and current real-owner inspection provide the bounded local historical intake; no permanent memory update or broader historical absence claim is made.

## Required answers

**“Report your material findings, including from any tools or agents you launched, or state that you have none.”** None remain in this narrow candidate delta. The six prior findings/notes are closed as detailed above. No scientific findings and no agents. The current-versus-historical PEM distinction is verified closure evidence, not a new unresolved finding.

**“Did your work, including any tools or agents you launched, produce, run or review realized results or prepare gate evidence? If so, give your null envelope: what you examined and what material areas you did not.”** Yes: it ran deterministic software tests and a baseline lifecycle probe, reviewed prior review records, and prepared this technical decision-support report. No empirical scientific results were produced. The examined envelope is the four-file delta, named owner paths, four fixture trajectories, 21 focused tests, identities, plan/copy checks and accepted PEM validation. The material unexamined envelope is listed above; those areas matter because the passed detailing must still be implemented and qualified at signed Admission and runtime boundaries. This report supplies no human acceptance or product-retention change.

**“Did your work, including any tools or agents you launched, evaluate more than one analysis, pipeline, preprocessing, model or parameter variant, including changes made after seeing results, even bug fixes? If so, give count and kind, selection criterion and data including held-out reuse, and lineage including delegated or resumed work, without double-counting overlapping trials; where earlier history is unavailable, a known lower bound, unknown interval and claim limit.”** Two documentary states were directly compared (`de98692e`, `958065ea`) over one unchanged production-code state. No product/model/parameter variant was authored or selected. Four probe trajectories and 21 existing tests were chosen from the handoff's lifecycle and call-path claims; they openly reuse existing fixture helpers, with no held-out dataset or generalization claim. The probe had one version/run. The unit suite had two import-failing launches and one successful execution, not three independent test campaigns. Structural validation's import correction changed no candidate or expected outcome.

The supplied prior GPT report describes earlier documentary revisions and inherited model/probe work, including 24 model readings over 191 reused cases (335 case-reading evaluations). Those counts are inherited disclosures, not rerun or independent evidence here, and overlap the same-family lineage. At least five distinct documentary states are known in the detailing lineage (`75a9129b`, `48edb5ee`, `68ba14ed`, `de98692e`, `958065ea`); only the final pair is the substantive comparison of this turn. Earlier author/search history beyond the supplied records is unknown, with no finite upper bound asserted. No delegation occurred. The claim is bounded repair adequacy, not exhaustive qualification or an unbiased variant search.

The isolated candidate checkout remains clean. The only task-authored file in the supplied repository is this report; all review probes and extracted validation data are under `/tmp`. Candidate, workplans, decisions, release state, PEM and unrelated workspace state were preserved.
