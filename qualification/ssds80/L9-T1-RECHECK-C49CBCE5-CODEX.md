# SERIOUS CHALLENGES

**SC-L9T1-1 remains open, with the baseline and continuation limits recorded faithfully to SD-226.** Earliest owner: Manual D3, §19.1/§19.5/§19.7 composed with §31.1 G4 and §32.2. The current text gives an ex-`UNGOVERNED` subject no rollback while requiring demonstrated rollback per subject at G4. Stakeholder-record item 140, plan revision 182 §9, and batch 10 now expose that conflict, retain today's text, limit the continuation to fixture cutovers marked never G4-qualifiable under current text, and carry disclosure to L10. This recheck does not authenticate the historical stakeholder dialog independently of the supplied record, adjudicate the challenge, or extend the recorded authorization.

**E-B1's text correction is sound within its stated limit.** At `cutover_gl.py:198` and the round record `:1385`, the false claim that an earlier native stay could only have ended from a non-`UNGOVERNED` unit origin is gone. A legacy-origin subject can contain a unit whose own entry was from `UNGOVERNED`; the subject's rollback would carry that unit out too. Whether the no-way-back rule forbids that subject rollback remains a Manual question. The model still admits the later unit rollback for history `(unit_cutover from U, subject_cutover from L)`; I reproduced it. The revised text explicitly disclaims a conclusion for this history. It is not a qualified allowed trajectory or an answer supplied by SD-226. Preserve this additional mixed-origin question with the challenge when preparing the later Manual batch.

**SC-L9f-1 remains open under SD-225.** Earliest owner: G2 S-10 template 5 and the plan's L2e reading, not Manual §16.11(g). The refusal interim and restored brief do not accept the proposed register amendment. C58 remains a stakeholder question. No additional independent Serious Challenge is raised by this recheck; the two blockers below concern D4 design evidence.

# Verdict: NO-PASS

The production brief repair closes B3, and the original B1/B2 counterexamples are closed under the explicit baseline/domain limits. B4's unsupported settled classification and B5's missing principal branch have been corrected in the principal prose and cases. However, C57(d)'s newly retained alternative is not computed as described, and the new C58 lifecycle helper reports review loss when integration simply has not been attempted. These block an unqualified pass for the combined repaired evidence or presentation as a fully checked batch.

This is a bounded technical recheck of `2cb1889b..c49cbce5`, not a fresh review of every first-tranche obligation, stakeholder acceptance, integration permission, G2/G3/G4 qualification, or authority to lift F1. The original repository is changed only by the requested report. No product, plan, record, ledger, branch or release-state mutation, commit, push, or communication to other people was performed there.

# Findings

All locations below are relative to candidate `c49cbce5857dfca992dd6f97b8d94f70ea77972d`, unless marked external. Asserter: this AI reviewer, Codex/GPT family. Findings are exploratory semantic counterexamples, not empirical incidence estimates.

## R1 — C57(d)'s alternative accepts an unrelated or vetoed equivalence

**Severity: medium; blocking design-evidence accuracy. Earliest owner: S-27's D4 model and its C57(d) case/oracle.** Locations: `qualification/ssds80/models/cutover_gl.py:316`–317; changed case `qualification/ssds80/models/cases_gl_cutover.py:264`; proposed alternative and evidence claim in `qualification/ssds80/GATE-LIFT-STAGE-S-ROUND-SSDS-8.0.md:1583` and `:1591`.

The corrected text asks whether an unchanged `AUTHOR` carrier still needs an equivalence **relating the unchanged revisions**. Other C57 choices remain separate. The model's alternative instead returns `any(e[0] in (subject, *parts) for e in equivalences)`: it checks only the unit name. It ignores endpoints, class, vetoes, and even whether the judgment is about the subject rather than one part.

Concrete call family:

```python
condition_2('s', ('p',), {'s':'r0','p':'p0'}, {'s':'r0','p':'p0'},
            equivalences=E, vetoed=V, carrier='AUTHOR',
            reading='needs_equivalence_on_unchanged')
```

| Sole evidence `E` / veto `V` | Observed | Required by the stated alternative, holding the other proposed choices fixed |
|---|---|---|
| No equivalence | `False` | `False` |
| `('s','r0','r0','MIGRATION')`, no veto | `True` | `True` |
| `('s','r0','r0','CONSUMER:api')` | `True` | `False` |
| `('s','old','other','MIGRATION')` | `True` | `False` |
| `('s','r0','r0','MIGRATION')`, veto `('s','r0','r0')` | `True` | `False` |
| Only `('p','p0','p0','MIGRATION')` | `True` | `False` for the subject-only branch |

The class/veto constraints are independently retained in the round's “Settled by the texts” and its existing case `a_consumer_class_or_vetoed_equivalence_does_not`; Manual §19.5(2) requires a current migration equivalence, and catalogue §4.4 excludes vetoed judgments. Choosing C57(d)'s alternative cannot silently choose different answers to C57(a)/(b), change the endpoint pair, or remove currency.

This branch predates the recheck delta; it becomes directly material because the B4 repair now presents it as a viable, computed stakeholder alternative rather than a refuted reading. The sole unchanged-revision case supplies no equivalence, so it cannot discriminate these errors. The green harness therefore does not substantiate “computed as stated” across the alternative's meaningful inputs.

**Minimum closure:** make that alternative retain the applicable subject, revision, class and veto checks, changing only the unchanged-revision exemption; add a valid positive and the invalid-evidence discriminators. Alternatively stop claiming it is an executable representation of that alternative until it is one. No Manual choice is made by this finding. Revisit when the model/cases and corresponding evidence claim change.

## R2 — The new lifecycle helper confuses no integration attempt with review loss

**Severity: medium; blocking new model error. Earliest owner: S-28's D4 `interim_lifecycle` model and its declared input domain.** Locations: `qualification/ssds80/models/cutover_gl.py:430`–445, composed with `integrates` at `:332`; the event-field meaning is documented at `:351`–356. Dependent lifecycle case: `qualification/ssds80/models/cases_gl_cutover.py:327`.

The event's `integrates` flag means “an integration is attempted.” `integrates(e, 'option_a')` is false both when no attempt occurred and when a current uncertainty is unrecorded. `interim_lifecycle` treats either false value as loss of every review.

```python
e = dict(u_review=('o','A'), review='PASS', integrates=False, u_int=('o','A'))
interim_lifecycle(e, 'item')
# ('PENDING', 'REVALIDATE(review)')
interim_lifecycle(e, 'CONTRACT')
# ('ENDED: 4 review lost', 'CONTRACT ready')
```

Nothing drifted and the passing review records the current uncertainty. The correct state is pending with no uncertainty-restoration route; the principal must not end for review loss. The same wrong outputs occur with `u_int=None`. With `integrates=True`, both controls integrate correctly. Thus the B2 repair is correct in `integration_outcome`, but the new lifecycle composition reintroduces a false refusal/end on a distinct input.

I independently exercised the production principal-candidate fixture through real Admission: after its passing review, before an integration attempt, `review_records_uncertainty` was true, `pending` existed and `candidate_end` was `None`. Publishing the changed memory cause then ended it with `4 review lost`, without needing an integration attempt. That discriminates loss of qualification from attempted execution. The real owners are `Workflow.review_records_uncertainty`, `_review_revalidations`, and `ContractCandidate._extra_end`; this is a model defect, not an observed production defect.

The helper's first sentence describes drift, but its explicit domain says “a candidate with a passing review,” and its committed controls already include no-current-uncertainty inputs. Neither that domain nor the event grammar excludes `integrates=False`. If this helper is intended only as the projection of attempted integrations, make that restriction explicit and reject out-of-domain calls; do not silently emit a false lifecycle state.

**Minimum closure:** distinguish current-review qualification from the attempt flag, or narrow and enforce the model domain with accurately bounded claims. Retain both current/no-uncertainty controls and the genuine drift case for both holders. Revisit when this predicate composition and its discriminators change.

## N1 — B4's rejected rationale remains in the model docstring

**Severity: low; documentation correction, not an independent blocker. Earliest owner: S-27 model documentation.** `qualification/ssds80/models/cutover_gl.py:305`–307 still calls the unchanged exemption a literal reading justified by §4.4's `sat`. The repaired case and round record correctly withdraw that justification. Reconcile the docstring to C57(d)'s proposed, unaccepted status. The external questions draft at `:149` also says “none relates two equal revisions” immediately before offering an equivalence relating unchanged revisions as an alternative; the fact that no revision changed is not a proof that such a judgment cannot exist.

## N2 — Record-level “no realized results” is too broad

**Severity: low; evidence-disclosure accuracy. Earliest owner: batch-10/check-report evidence summaries.** The round record's batch-10 Bindings ends at `:1300` with “No realized result is produced or reviewed”; the same-family E-B1 report's required answer says none while also reporting executed harnesses and model calls. These are realized executable evidence results under SSDP 7.2.1's evidence owner, albeit synthetic design diagnostics rather than scientific measurements. Their enumerated commands make the activity recoverable, so this is not another blocking missing-evidence claim. State “no empirical scientific result” and give the actual diagnostic envelope. This review's disclosure below does so.

# Answers to the bounded recheck

| Earlier finding / question | Disposition |
|---|---|
| B1: forbidden unit origin | Closed for the described current-stay histories, including own and subject cutover and an earlier legacy-origin stay. The history input contains the cutovers that made the unit native, not native-to-native membership moves. Genesis/legacy controls survive. The E-B1 mixed-origin history remains explicitly unqualified. |
| B2: uncertainty disappears | Closed for attempted route-1 integration: absent current uncertainty permits integration despite the old review member. Route 2/C7 remain excluded from this model. R2 concerns the new lifecycle wrapper. |
| B3: restoring brief | Closed. The real renderer exposes the new current cause on `REVALIDATE(REVIEW(X))`; the original candidate omits it. Ordinary review items and result revalidation remain as expected. No production regression found in the inspected guards and executed affected checks. |
| B4: unsupported settled exemption | Authority classification repaired: C57(d) is proposed, the contrary reading is no longer refuted, and adopting either D3 rule needs its owner. R1 blocks complete evidence closure; N1 is stale rationale. |
| B5: principal lifecycle omitted | Text repaired in the round, proposed row, and external C58 draft: item re-review versus principal end after all passing reviews are lost, plus no-current-uncertainty and route-2 exclusions. R2 is a new error in the added model. |
| SC-L9T1-1 faithful to SD-226? | Yes for the original G4 conflict and its fixture continuation; still open and provisional. E-B1 is a newly exposed related question, not a stakeholder-adjudicated permission. |
| Anything else regresses or misleads? | R1/R2 and N1/N2 above. No additional production-code regression established. The surviving first-review residuals remain carried, not silently closed. |

The old no-envelope/conformance fallback, mixed stale-HAS case and nonqualifying-peer-review hypothesis remain the first review's disclosed limitations and L9d/F-S24c carries. I did not rerun or close them. The bounded abstraction-adequacy pass rechecked mode inheritance versus rollback and separated review qualification from integration attempt; it found the already recorded E-B1 ambiguity and R2, not a reason to change accepted Manual semantics during this review.

# Identity, authority and evidence binding

Reviewer: Codex, GPT family, engaged as **gpt-6-astra**. The underlying host model identifier was not independently attested by a tool. No agents were launched. This context did not author the candidate. It used the software-design role and pinned SSDS falsification-review procedure, independently reconstructing affected owners. It shares source, Python/Git, author fixtures, the previous GPT review and some historical framing; family separation does not establish epistemic independence.

Governing SSDP: **7.2.1**, as explicitly requested and bound by the plan. Candidate `source/` is byte-identical in Git to the release owner's public-source ref `aaeaf8b6b2121b9fb8aba31917c8265649c43954`; recovery is `efdd1b59a7592b1cecef0a0013c35b54a7a6315d`. Release-state coherence passed. These identify SSDP authority, not SSDS 8.0 acceptance. The original repository HEAD remains `1232260eb28509d137ff148ef0db59d4a569387f`; the bundle was fetched only into `/tmp/codex-l9-t1-recheck`, detached at its tip.

| Subject | Git identity |
|---|---|
| Recheck baseline | `2cb1889b662162aee2c0fbde2c6086e43f5442a4` |
| Candidate | `c49cbce5857dfca992dd6f97b8d94f70ea77972d` |
| Candidate tree | `3b0cc9acb571696ec06bcfa9a9a07bc711e5ffe7` |
| Plan revision 182 | `ebae7b0ab603a5886b1110665670afea3c2e4c62` |
| Manual | `38f75696a94a3eb8565fccb3f09f2eba6bbc09c9` |
| Catalogue | `90bf3eae031966bc7f2324082428ef33c381fd46` |
| G2 shadow workplan/register | `ff133c5dbc51d7e2df50b0e4f03f95b164387c29` |
| Stakeholder record | `ebfce17905e15fdcb7cce6ab9cdd9b6d8d0848be` |
| Stage S round | `adf740d1a654b260cb52dcbb03845e69fdd1d2ce` |
| L9b revision 4 | `20ac40179d46a93e70ddc9f98035e0a2e67f6030` |
| Cutover model / cases | `6f42cc82ebe04c3e1be0644fe4b6677293093d30` / `cc008fce88ae66a495bb2a3075abb011773f54de` |
| Production briefing | `b04c038e096a894ef0ae48f5bf2128bd3b5785fc` |
| Release state | `1ba0135f3d34930867041b01fa48f1130970456a` |

SHA-256 bindings of external inputs:

| File under `scratch-l9-2026-11-20/` | SHA-256 |
|---|---|
| `CODEX-HANDOFF-L9-T1-RECHECK.md` | `cc4caf6f92b50bc2c985fad36b882cc994b1aec1d54a3b8a9d6d96ba4bf503d4` |
| `l9-t1-recheck.bundle` | `d60e1d9df867b203c4166e265e57b9854d8e5aa622c9805f5febdd10f862e45e` |
| `CODEX-L9-T1-REVIEW.md` | `0d4ee2d46e51bf10f017fef89457dea5e146f94bc444b51f41f4bd47d653ddf8` |
| `l9f/questions-draft.md` | `0d9841094ba8527d7c3d2a90e02bfdc5a0befffc80625cc894ac92d4199b9647` |
| `full-t1-r3.txt` | `ca1d7bacd40cc799e06e6f28af29a6db7604dbf85d08d2828182f17eb9c1cc64` |

The committed copy of the first GPT review is byte-identical to its supplied scratch original. The repair delta comprises five commits and eleven files. No protocol source, distribution, Core source, or root PEM change occurs in it.

# Executed checks and limits

Interpreter: `/tmp/claude-1000/ssds-runtime-20261115/bin/python`, with `-B`; models also used `-I` except the small explicit local-import follow-up. Tests used candidate `orchestrator/src`. All product probes used fixture ledgers, keys and repositories.

| Check | Observed result / limit |
|---|---|
| `tests.ssds.test_gate_lift_l9b` | 19 tests passed at the tip, including the new required-item assertion and item/principal drift trajectories. |
| Affected regressions plus fitness | 17 modules, 406 test executions, all passed, no skips. Modules: `test_briefs`, `test_interface`, `test_gate_lift_l2e`, `l3d`, `l4e`, `l4e_r41`, `l7e`, `l7f_contract`, all eight `test_phase_f_step8*` modules, and `test_fitness`. Together with L9b: 18 modules and 425 executions, not 425 unique semantic cases. |
| Supplied `l9b/check4/probe_brief.py` | Two scenarios on each of `2cb1889b` and `c49cbce5`: four executions. Re-review required item absent before, present after; result revalidation remains `TASK` with no uncertainty item. |
| Reviewer principal-pending probe | New real-Admission scenario confirmed pending/current-review before integration attempt and review-loss end after drift. Its imported original test also passed: two executions. |
| Direct model probes | Nine origin calls; seven equivalence calls covering six conceptual scenarios; six lifecycle events for two holders. R1/R2 reproduced; B1 controls held; E-B1's explicitly unqualified admission reproduced. |
| `run_models.py --seeds` | Exit 0, seeds OK; batch 10: 46 cases, zero expected-value misses, zero missing refutations. Does not detect R1/R2. |
| `finding_inventory_check.py` | Exit 0, zero missing headings according to its parser; not corpus-completeness proof. |
| `source/release_state.py` | Exit 0, release state coherent. |
| Bound accepted-base PEM validator | Schema 1 valid, five families, zero notices. |
| Delta/working-tree checks | `git diff --check 2cb1889b HEAD` clean; isolated candidate tracked/untracked status clean. Production source/tests unchanged from `afda4da6` through the tip. No `source/`, `dist/`, Core source, or root PEM delta. |

Logs and reviewer probe sources are retained at `/tmp/codex-l9-t1-recheck-evidence/`; decisive observations and inputs are also preserved above. The first renderer-probe launch failed before tests because an external script's `PYTHONPATH=src` omitted the orchestrator test package. Retrying with `PYTHONPATH=src:.` ran the two scenarios; the failed launch remains in `brief-tip.txt`. No source fix or test weakening was used. The production pending probe also replayed the imported original contract-drift test: two test executions, one new scenario.

No fresh full SSDS, Core or protocol/package build cycle was run in this bounded recheck. The author-supplied full SSDS log reports 186 successful module rows and zero failures; it is author evidence, not my execution or proof of all semantic paths. The first GPT report's full suites remain historical evidence at `2cb1889b`, not fresh tip qualification. No production/live ledger, deployment, external production repository, slow/live sandbox qualification, operational scale/cost, or scientific D1/D2 validity was examined. No 15-mutant campaign was rerun; its reported revision-3 results are explicitly not tip mutation evidence after the origin changes. Later L9c–g/7a/7b and SC-F1/SD-222 remain outside scope except named boundary/carry references. The stakeholder's answers to C53–C58 are not supplied by this review.

## Project-memory applicability

The memory-bound plan and SD-144 bind the accepted publication on designated integrated `main@af02a1ac6236e51e99fec3b981f88c0fa3317699`, blob `e389eea6f0820760d7fe8e0b9ea1d7e4b923b621`. I independently verified the local integrated ref/ancestry and validated those bytes: schema 1, five families, zero notices. Candidate root memory is not substituted for this base and no candidate overlay is composed. Canonical metadata of all five families was searched, regardless of temperature. Coverage is `UNINITIALIZED` for SSDS lineage; foreign entry bindings remain `REVIEW_REQUIRED` and confer no authority.

```yaml
pem_basis:
  accepted_project_state: af02a1ac6236e51e99fec3b981f88c0fa3317699
  accepted_pem: e389eea6f0820760d7fe8e0b9ea1d7e4b923b621
  candidate_overlay_semantic_candidate: NONE
has:
  - id: DS-001
    disposition: APPLICABLE
    reason: Evidence-only model-proxy warning; current testing and Manual owners independently bind claims.
  - id: FF-001
    disposition: NOT_APPLICABLE
    reason: No immutable bootstrap publication.
  - id: PC-001
    disposition: NOT_APPLICABLE
    reason: No successor protocol or frozen-resource mutation.
  - id: SP-001
    disposition: NOT_APPLICABLE
    reason: No canonical package-router repair.
  - id: SP-002
    disposition: NOT_APPLICABLE
    reason: No self-referential release publication.
```

Bounded history intake covered the first GPT findings, L9b revision-4 check and record, batch-10 repair/check chain, relevant plan/decision entries and exact current owners. Missing/unreconciled project history is not evidence of absence. No memory update or lifecycle closeout is performed.

# Required disclosures

**Material findings, including tools/agents:** retained open SC-L9T1-1/E-B1 and SC-L9f-1; R1 and R2 block evidence closure; N1/N2 are accuracy notes. B1/B2/B3 and the specific B4/B5 prose corrections have the bounded dispositions above. No delegate was launched and no material delegated answer is missing.

**Realized results/gate-evidence null envelope:** yes. This review ran and assessed tests, rendered fixture briefs, executable models and direct counterexample probes, and prepares technical gate-supporting evidence. Materiality is whether an observation could change rollback qualification, uncertainty acceptance, review context, candidate lifecycle, or a stakeholder's interpretation of C57/C58. The examined and materially unexamined areas are stated above; no empirical scientific conclusion or scientific dataset was produced. “Synthetic” does not mean “unrealized.” D1/D2 authority is not used for a consequential scientific judgment here; the governing semantics are D3 and D4, and the historical search is correspondingly bounded.

**Variants, selection, data and lineage:** two production-source variants were executed: `2cb1889b` and `c49cbce5`, for the same two renderer scenarios; the production code was never edited. The focused and affected regressions use the tip. One new principal-candidate trajectory checks pending before drift and ended after drift; the inherited original test is a repeated control, not another candidate. Direct model probes used nine origin histories, six equivalence scenarios, and six lifecycle events projected onto two holders. The first wrong-class equivalence probe used the noncanonical token `consumer`; a separate follow-up used the model's existing `CONSUMER:api` spelling and reproduced the result. Thus seven equivalence calls test six conceptual scenarios, not seven independent findings. No result was dropped when that input was refined. The committed model harness additionally runs its existing readings/seeds; batch 10 has 46 cases, 14 settled, 2 provisional and 30 proposed, with 10 named refutations. These are synthetic cases, not independent datasets or empirical trials.

Selection targeted repaired predicates and owner-sensitive boundary inputs after inspection, not a held-out evaluation. There is no held-out data. The imported fixture/probe and earlier reviews create common-mode limitations. This recheck continues the earlier GPT review's evidence lineage but does not count its tests as rerun. Known historical lower bounds include L9b revisions 1–4, the batch's recorded revisions 0–4 and subsequent origin/text corrections, and 15 reported revision-3 mutation variants (including the earlier 12 and retargetings, not summed as 27). Complete historical search/trial counts, deduplication across author/checker contexts and any unrecorded attempts remain unknown; no selection-independent generalization is claimed. No production retention/projection change was made; the review record retains the decision-changing evidence and routes to the temporary raw logs.
