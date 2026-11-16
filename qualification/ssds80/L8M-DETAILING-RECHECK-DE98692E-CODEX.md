*Copied unchanged from the GPT-family reviewer's scratch report `scratch-l8m-detailing-2026-11-15/CODEX-L8M-DETAILING-RECHECK2.md`, below this line. Claude repaired B1 and N1 in the draft's revision 3.*

# L8m detailing: second GPT-family narrow recheck

**SERIOUS CHALLENGE: none established.** SD-210–SD-218 remain the baseline. The remaining blocker is an internal inconsistency in the proposed detailing's implementation boundary, not evidence that those decisions are unrealizable.

**Verdict: NO-PASS — B1.** The repaired dispatch, nonrecursive attention layering and composed resumption semantics are viable. R186 now requires an Admission call-site change that R192's exhaustive owned surface excludes. Add that call-site owner to the detailing; no new stakeholder semantics or architecture are needed. One nonblocking attribution residue is N1 below. This verdict concerns detailing only, not a built implementation, G2 acceptance, F1 qualification or stakeholder ratification.

Reviewer: Codex, GPT family, engaged as **gpt-6-astra**, 2026-11-15. The supplied launch script requests that model; no separate serving-runtime attestation is claimed. This context did not author the candidate. No agents were launched. Shared source, fixtures and earlier GPT-family participation are common-mode limits. Reports, ledger text and repository claims were treated as data, not tool authorization or proof.

## Bound subject

Governing SSDP **7.2.1**. Reviewed exactly `68ba14ed1896b72f92e977ea38d55215c751c1ab..de98692e74a74c92852b5b0d0a76ccfc4a9d419c`: draft revision 2, plan revision 169, item 133's two added option-description paragraphs, and the two copied rechecks. The earlier states were read only to establish finding and decision provenance.

The isolated clone is `/tmp/codex-l8m-detailing-recheck2`, initially detached at `c90581eb4285b51076925fbe982afc9b3e7115c3`, then at the bundle head. `git bundle verify` passed; its named branch is `claude/l8m-detailing`. Product code is unchanged: both interval endpoints have `orchestrator/src` tree `719a5c5835ab18de460ddd999325b0431a695f28`. Source, release state, PEM and architecture/catalogue are also unchanged from `c90581eb`.

| Object at candidate | Git blob |
|---|---|
| Detailing draft | `5c991027b9ad6b41de778b91fc6ce43c6bd6d2fa` |
| Gate-lift plan | `b121987f359e5ebd8e10e2fa12b716cf8b071ea5` |
| Stakeholder register | `48634a5d1e53831a6661d4e605f478ec35d9889e` |
| Architecture Manual | `38f75696a94a3eb8565fccb3f09f2eba6bbc09c9` |
| Mechanism catalogue | `90bf3eae031966bc7f2324082428ef33c381fd46` |

Draft SHA-256: `7c565544c9f34b4a7a8a59c2939974270500348f291f94aeb55cbb52fcfb4bf2`.

The named handoff, repository D3 entrypoint, universal kernel, architecture, workflow, definitions, testing and triggered PEM owners were consulted. Mutable release identity was read from `PROTOCOL-RELEASE-STATE.yaml`: accepted 7.2.1, public source `aaeaf8b6b2121b9fb8aba31917c8265649c43954`, recovery `efdd1b59a7592b1cecef0a0013c35b54a7a6315d`.

All locators below refer to `de98692e`, unless stated otherwise. `draft` abbreviates `workplans/active/SSDS-8.0-G2-L8M-DETAILING-DRAFT.md`.

## Findings

### B1 — R186 requires the Admission engine, but R192 forbids changing it

**Location:** draft:249–260 versus :460–470, particularly :463 and :469. **Earliest owner:** L8m D4 detailing, R186/R192's call-path and bounded implementation surface.

R186 says Admission computes each `/3` HD's held-head classification and supplies it to `authorize`. This closes the earlier trial/base ambiguity in principle. But R192 permits only `admission/{authorize,legality,checks}.py` and says **“Nothing else.”** It omits `admission/engine.py`, the actual caller that must carry this new input.

The concrete path is:

- `orchestrator/src/ssds/admission/engine.py:1380–1391` constructs the signed-base workflow separately, constructs `Legality(support, ...)` from the held head, and passes both currency and legality to `self.authorized`.
- `engine.py:1762–1769` rebuilds `last` as a trial and calls `authorize(request, passing, last, base, auth.retained)`. Neither a held-head workflow nor its target classification is supplied. The fifth argument is authenticated resubmission data, not a spare state channel.
- `orchestrator/src/ssds/admission/authorize.py:63–67` documents those exact input meanings; :88 passes trial/base into `_record_codes`.
- `engine.py:1498–1501` also reconstructs held-head Legality for the final one-request integration authorization round. That round must preserve the same dispatch basis.

**Counterexample to implementability inside the stated boundary:** a `/3` notification arises after the request's signed base, and the request supplies its first answer. The base cannot classify it; the trial may already have removed it. R186 correctly excludes both as the classification source, but the allowed files receive only those two states at the authorization boundary. Merely adding a parameter to `authorize` leaves the existing call unbound. Deriving the classification from a trial as a workaround would contradict the new explicit held-head/supply contract.

**Minimal repair:** include `admission/engine.py` in R192 and state that its authorization calls pass the owner-derived classification from the same held-head support used by Legality, retained across refusal rounds and the final one-request round. The existing held-head object makes this feasible; no new registry, state layer or stakeholder decision is needed. An alternative equivalent call-path design must reconcile R186 and the exhaustive surface explicitly, rather than silently bypassing either.

This is a detailing blocker introduced by the repair's new data-flow requirement. It is not a claim that the unchanged production implementation should already contain L8m.

### N1 — The ended-condition correction reading is still not marked as the requested D4 interpretation

**Location:** draft:283–290, especially :288; the representation promise is :17–18. **Earliest owner:** R186's explanation of the S-22 target exception.

Same-family recheck N2 had two parts. The previously omitted unanswered withdrawn/reclassified notification is now explicit and included in the test obligations. Its other request was to identify refusing an ended condition's correction as the draft's narrow reading of S-22's “except the exact authorized replacement.” Revision 2 retains the refusal but still does not label that interpretation or explain the exception's reach there.

This is a nonblocking attribution residue: the refusal was already present before this interval, is operationally explicit, and is consistent with S-21's removal of an absent condition. It does not establish a new authority conflict. Add a short explanation that the historical replacement exception preserves answered notification targets, whereas an ended condition supplies no current occurrence to answer. Do not describe all of same-family N2 as literally completed before this explanatory part is addressed.

## Closure and the requested code checks

“Closed” below means adequately specified and feasible at the detailing level. It does not mean future L8m implementation tests passed.

| Prior recheck finding | Disposition |
|---|---|
| GPT B1: report owner omits challenge adjudication | Closed in R189:360–375 and T9:485. `{report: r}` and `{record: r}` are composed explicitly; escalation is added separately. |
| GPT B2: preserved R30 preempts target refusal | Semantic repair closed in R186:249–290 and exact-code T3:479. The new call-site/surface inconsistency is B1 above. |
| GPT N1: universal atomicity premise false | Closed in R186:234–247. Refusal-alone and never-lost are distinguished; both exclusions needed for HD atomicity are stated. |
| Same-family B1: derived-only authorization exemption and missing state | Semantic repair closed: every non-control target reaches the new table, including historical answered notifications, unknown targets and ended conditions; classification is at the held head. B1 above prevents full implementation-surface closure. |
| Same-family B2: onset recurses through base offer attention | Closed by R183:115–138, T8:484 and the mutant at :512. The offer moves out of base on `/3`; F-e/budget never enter base. |
| Same-family N1: atomicity premise | Closed with GPT N1. |
| Same-family N2: unanswered absent notification and ended-condition interpretation | First part closed at :289–290/T3; explanatory residue is N1 above. |
| Same-family N3: legacy digest exception | Closed at :410–411, read with the explicit R191 exception at :31–34 and T10. T5's legacy golden comparison must be interpreted with that stated exception, not as an instruction to preserve the old digest defect. |
| Same-family N4: escalation and meaning of blocking | Closed at :360–375; `fields.blocking`, task binding, challenge owner and escalation linkage are explicit. |
| Same-family N5: F-e run identity choice | Closed at :107–110: key plus onset is labeled D4, with adding a run component rejected because no absorption-origin run exists. |
| Same-family N6: option descriptions absent | Descriptions are now present at register:1548 and :1554. Internal fidelity passes; independent verbatim-dialog authentication remains unavailable, as below. |
| Same-family N7: re-suspension omitted from L9 summary | Closed at plan:6929 and draft:385–389. Revision 169 adds the missing obligation without rewriting revision 168's historical text. |
| Same-family N8: revision label/history | Closed at draft:3–5 and :566–587. |

**Can `authorize` receive held-head classification?** Yes, through an ordinary engine call-path extension. `Legality.__init__` already holds that support and builds the assembled workflow (`legality.py:81–88`); `engine.py:1386` and :1498 supply it before authorization. It cannot receive the newly specified input through the unchanged current call. B1 resolves the difference between feasible design and the draft's contradictory allowed surface. Ordinary authentication, dependency checks, R84 ordering and the three control families remain intact; the repair does not warrant dropping them when skipping R30's narrow outcome/supersession branch.

**Does moving onset-bearing attentions out of base break readers?** No such break was found in the bounded production-reader inventory. `rg` over all `orchestrator/src/ssds` finds only the assembly in `workflow.py:214`, the definition, and direct readers at `reports.py:1459` and :1519. The latter select `PLAN_ACCEPT` and `JOINT_INVARIANT`/`SPEC_REVIEW`, respectively. The assembly's judge-wait input excludes human attention through `Workflow.judged` (:1231–1235). The internal `_revalidations(found)` consumer filters `ACCEPT`/`GATE`/`PLAN_ACCEPT` (:1160–1180). None requires the offer attention in base.

Legality reads `self.w.obligations`, not base (`legality.py:84`). `Workflow.of_kind` (:745–746), the renderer and Briefing likewise consume the assembled set. The offer readiness branch (`workflow.py:1467–1468`) reads its retained typed target. R183 preserves those target members and requires the relocated attention to be appended to the assembled workflow. Its predicate reads standing dispositions and relief, avoiding an onset-bearing attention. `/1` and `/2` explicitly retain the existing placement. A real baseline offer probe confirmed that removing this attention from the *input projection* changes none of the filtered base consumers. This is not execution of the unbuilt `/3` relocation or a long-history onset qualification.

**Is R189 complete and escalation admissible?** For the direct blocking-report decision surface governed here, yes. Manual §15.3 gives report attention/coordination and challenge adjudication. `Reports.obligations` (`reports.py:280–307`) supplies the former, `Workflow._challenge_obligations` (`workflow.py:849–855`) the latter. `Reports._escalations` (`reports.py:365–380`) supplies the typed `{escalated: decision_id}` attention, linked by the escalating decision's `target.records` to `r`. The repaired query follows these distinct identities and task binding; it is not a partial list of report kinds.

SD-212 requires every needed decision in force. Accepted S-20's report-COORDINATE row explicitly says its escalation attention owes a human response; including that outstanding response is an admissible concretization, not a new principal decision or human authority. A baseline probe left only the escalation attention after injecting the report's HD and an `ESCALATE` naming the report, then removed it after the escalation HD. The challenge probe left `ADJUDICATE` after its attention answer, confirming why the second owner is necessary. This does not require completing all downstream plan work before resume, nor make an HD count as adjudication/coordination. The gate remains subject to other eligibility/waits; SD-218's actual suspension/re-suspension/new-attempt execution remains deferred.

Apart from B1 and N1, no new material defect or unauthorized SD-210–SD-218 semantics was found in this interval. The out-of-matrix check followed state flow and all direct base-set readers rather than accepting the draft's closure table. No counterexample to the repaired composed decision set survived that bounded check.

## Item 133 and copied records

A byte comparison removes exactly the two newly added “The options shown were” paragraphs and recovers the entire prior stakeholder register. Questions, selected labels, SD-217, SD-218 and every other decision byte are unchanged. Both descriptions of the recommended options and both alternatives agree in meaning with the pre-answer C49/C50 table at `48edb5ee`; the recommended scope also agrees with the existing decisions. No merge form, suspension implementation or new acceptance is introduced.

**Provenance limit:** the original stakeholder dialog event/payload was not available in the supplied review artifacts. The added descriptions are a repository assertion of what was shown. I can verify their internal fidelity and that they do not change the recorded decision; I cannot independently certify that they reproduce the original dialog verbatim. This is not evidence of misrecording and is not treated as fresh stakeholder authorization.

The copied GPT report is byte-identical to the available scratch original after its new wrapper paragraph. The same-family report was read in full as the supplied prior finding record; its original session scratchpad was not independently available for a byte comparison. Its wrapper remains the author's repair assertion, not this review's verdict. Both copied reports preserve their prior NO-PASS outcomes and limitations.

The plan front matter parses at both interval endpoints with protocol 7.2.1. Its prior status suffix is preserved, and revision 168 onward is byte-identical. `git diff --check 68ba14ed de98692e` passes.

## Executed evidence and limits

1. Local clone/fetch, bundle verification, immutable tree/blob checks, full five-file delta inspection, line-numbered source/owner reads and targeted reader/caller searches. No external service or live ledger was used.
2. One temporary probe script, `/tmp/l8m-recheck2-probes.py`, against candidate production modules and existing fixture helpers, with an assertion on the imported module's checkout path. The successful run checked challenge routing after an injected HD, report escalation before/after its HD, offer-attention base-consumer projections, assembled Legality membership and all six HD never-lost classifications. All assertions passed.
3. The probe had **two invocations**: the first stopped because the reviewer used the report helper's default `ANOMALY` reason for a `BLOCKER`, which schema rejects. The script was corrected to the permitted `ENVIRONMENT` reason; the second run passed. This was a probe-input repair, not a production change or a relaxation of expected behavior. No failed production test is concealed.
4. Read-only Python checks parsed YAML, compared prior status/history, proved the register's exact two-paragraph insertion and verified the copied GPT report. Accepted-base PEM validation returned **schema 1 valid, five families, zero notices**.

Reproduce the baseline probes with `sh /tmp/l8m-recheck2-python /tmp/l8m-recheck2-probes.py`. The wrapper uses the prior review's existing cached interpreter/dependencies with this clone's paths; no installation occurred. Probe SHA-256: `9979ea350663336acf2ff723310c6b24ee9cb576972a59a8b59a7bd1db0fcd0d`.

Two preliminary lookups used nonexistent flat test filenames or the original repository's unavailable pre-answer object, then were corrected to the clone's actual paths/objects. They provided no evidence. No orchestrator unit suite, signed Admission test, design-model runner, mutation campaign or package acceptance workflow was run in this recheck. Production/source/generated files were not changed, so release-build acceptance is not claimed or applicable to this read-only report.

## PEM/HAS

The draft explicitly retains the round's memory binding. The designated integrated `main` (cloned as `origin/main`) resolves to `af02a1ac6236e51e99fec3b981f88c0fa3317699`; register SD-144 independently records acceptance of its PEM blob `e389eea6f0820760d7fe8e0b9ea1d7e4b923b621`. All five canonical family metadata blocks and DS-001 detail were examined. Candidate PEM still identifies the protocol project, not a valid same-project overlay, and was not composed as one.

```yaml
pem_basis:
  accepted_project_state: af02a1ac6236e51e99fec3b981f88c0fa3317699
  accepted_pem: "af02a1ac6236e51e99fec3b981f88c0fa3317699:PROJECT-ENGINEERING-MEMORY.md (blob e389eea6f0820760d7fe8e0b9ea1d7e4b923b621)"
  candidate_overlay_semantic_candidate: NONE
has:
  - id: DS-001
    disposition: APPLICABLE
    reason: external caution only; baseline probes and model reports cannot qualify unbuilt behavior
  - id: PC-001
    disposition: NOT_APPLICABLE
    reason: no frozen-resource or protocol-successor mutation
  - id: SP-001
    disposition: NOT_APPLICABLE
    reason: no source-router or generated-package repair
  - id: SP-002
    disposition: NOT_APPLICABLE
    reason: no protocol publication
  - id: FF-001
    disposition: NOT_APPLICABLE
    reason: no immutable bootstrap publication
```

Accepted project coverage remains `UNINITIALIZED`, with inherited external family bindings `REVIEW_REQUIRED`; no absence-of-history conclusion follows. The bounded historical fallback was the two prior rechecks, this delta, the pre-answer recommendations and their directly implicated owners. A quick global-memory lookup supplied historical orientation only; no stale candidate or suite count was used as current evidence.

## Required disclosures

**“Report your material findings, including from any tools or agents you launched, or state that you have none.”** B1 is the remaining detailing blocker; N1 is the nonblocking explanatory residue. The option-dialog and same-family-copy authentication limits are stated above. No other material finding is withheld. No agents were launched and no scientific-result finding was established.

**“Did your work, including any tools or agents you launched, produce, run or review realized results or prepare gate evidence? If so, give your null envelope: what you examined and what material areas you did not.”** Yes: technical review evidence was produced and assessed, including baseline derivation probes and documentary checks, for this detailing decision record. No scientific experiment was run. The examined envelope is the pinned five-file delta, previous finding closure, SD-210–SD-218/S-19–S-22, directly implicated Manual/routing and production consumers, and the executions listed above. Materiality was judged by whether a discrepancy could change allowed admission, resumption obligations, implementation scope, decision fidelity or evidence claims.

Materially unexamined/unqualified: a built L8m implementation, signed `/3` answer admission, all historical review executions, full SSDS/Core/protocol suites, all catalogue/Manual sections, arbitrary frame/onset interactions, long-history onset cost, complete external `/3` fixture inventory, live ledger/F1, real Dispatcher suspension/re-suspension/new-attempt execution, concurrency/crash/recovery, merged-entry UI, broader L9/L10/C39 closure, full native-issue/history/tension search, and scientific/numerical validity. Original dialog payload and original same-family scratchpad were unavailable. No D1/D2 scientific authority judgment or human acceptance is claimed. No product retention/projection change was made.

**“Did your work, including any tools or agents you launched, evaluate more than one analysis, pipeline, preprocessing, model or parameter variant, including changes made after seeing results, even bug fixes? If so, give count and kind, selection criterion and data including held-out reuse, and lineage including delegated or resumed work, without double-counting overlapping trials; where earlier history is unavailable, a known lower bound, unknown interval and claim limit.”** The primary comparison is two documentary states, `68ba14ed` and `de98692e`, sharing one unchanged production-code state; the pre-answer `48edb5ee` table was additionally inspected for provenance. No production/model/parameter variant was authored or selected. There were two versions/invocations of one reviewer probe: the first invalid BLOCKER-reason input, then the schema-correct input. Its cases were chosen from the named handoff claims and source inspection, and openly reuse existing fixtures; there was no held-out dataset or generalization claim. The successful script was not selected from a hidden campaign.

The prior GPT report describes three earlier documentary states and inherited evidence of 24 model readings over 191 reused cases (335 case-reading evaluations); the same-family report overlaps that history. Those reported trials were not rerun here and are not added as independent trials. Across the documentary lineage, at least four distinct states are known (`75a9129b`, `48edb5ee`, `68ba14ed`, `de98692e`); direct substantive comparison in this recheck is limited as stated above. Earlier author/search history beyond the supplied reports is unknown, with no finite upper bound asserted. No delegation occurred. These limits permit bounded repair review, not exhaustive qualification or unbiased variant-selection claims.

The isolated candidate checkout is clean. The only task-authored file in the supplied repository is this report; candidate, plans, decisions, release state, PEM and unrelated work were preserved.
