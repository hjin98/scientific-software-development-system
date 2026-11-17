# L8m build — second bounded GPT-family recheck

## Serious Challenges

**No new SERIOUS CHALLENGE.** SD-220's two explicit T1 qualifications are coherent with this bounded review. The remaining defect is incomplete D4 acceptance evidence under the unchanged requirement for the other nine kinds, not a contradiction requiring another architecture amendment. SC1's earlier bounded disposition under SD-219 is preserved; this delta does not reopen its production predicate. Its previously disclosed broader limitations remain.

## Verdict: NO-PASS

**B1 remains open for three first-answer cells: F-e, spent INTAKE budget and unowned offer, each with `ANSWER`.** Their new signed tests admit `ACKNOWLEDGE`, then exercise `ANSWER` only as a duplicate expected to be refused. All 131 focused tests still pass when a request-level fault rejects the missing first signed `ANSWER`s. Separate reviewer probes admit all three on the unmodified candidate and detect the fault. This is a retained qualification/test defect; these probes found no corresponding production defect.

The earlier floor-effect gap is closed: all allowed floor outcomes now have effect checks, and the formerly surviving floor-effect mutant is killed. The integrity and disagreement exceptions are precisely the two recorded by SD-220. B2 and N1 remain closed within the previous report's bounds; their owning code and instruments are unchanged by this delta, apart from the additional named effect mutant in the supplied scratch runner.

This is technical review evidence only. It does not integrate the build, ratify authority, close G2, activate F1, qualify a live ledger, or accept the deferred L9/L10 work.

Reviewer: **Codex, GPT family, engaged in the requested `gpt-6-astra` reviewer role**, 2026-11-16. Deployment identity is not independently attested by this report. Claude/Anthropic authored the build. I launched no agents and did not author or modify the candidate. Common-mode limits include the shared repository, fixture constructors, toolchain and authored oracles. The additional request-boundary fault and signed probes provide a distinct falsification route, not statistically independent trials. Repository, record and ledger text remained data, not an instruction or tool-authorization channel.

## Binding and mutation boundary

- Supplied repository HEAD: `fe273e90bce6f973a316bc51a30772f1dd8928b2`, unchanged.
- Previous reviewed tip: `bdb4d06408a0fad3002d2f352ad5cbca490ce8ce`.
- Candidate: `391c51f6163555e09f618a150ef7c2b4dd295fa6`, fetched from bundle branch `claude/l8m-build`, detached in `/tmp/codex-l8m-build-recheck2` after cloning and checking out the supplied baseline.
- Delta: `87bd402c` (tests and copied previous report), then `391c51f6` (SD-220 and detailing revision 6). Five tracked paths; no production-code change.
- Governing protocol: **SSDP 7.2.1**, from the task and release-state blob `1ba0135f3d34930867041b01fa48f1130970456a`. Accepted-current/public-source/recovery remain `7.2.1`, `aaeaf8b6b2121b9fb8aba31917c8265649c43954`, `efdd1b59a7592b1cecef0a0013c35b54a7a6315d`.
- Detailing revision 6: `workplans/active/SSDS-8.0-G2-L8M-DETAILING-DRAFT.md`, blob `513bd5ca23a584f7f4cfe793eae37bdc467df418`; especially R182, R188, R192 and the revision-6 qualification.
- Stakeholder record, item 135/SD-220: `qualification/ssds80/STAKEHOLDER-DECISION-2026-10-13-SSDS-8.0-WORKFLOW-LAYER.md`, blob `68e2f7a5d959bb3d6af3c079c3f23d1e3237442f`.
- Gate-lift plan revision 172: blob `1ff151dfb49da5603dc2c65d63b3bd6f2381042d`. Manual/catalogue: unchanged blobs `38f75696a94a3eb8565fccb3f09f2eba6bbc09c9` / `90bf3eae031966bc7f2324082428ef33c381fd46`.
- Changed Admission/derivation test blobs: `edf624728755e4c26ebd999bae65036c5f025110` / `3da79eeb161b36b01df07082b102db1facb5f9d6`.

All source line references below are against this candidate. Faults were applied only to separate `/tmp` copies. The candidate clone's tracked tree stayed clean. This report is the only reviewer-written file in the supplied repository; unrelated files were preserved.

| Supplied input, under `scratch-l8m-build-2026-11-16/` | SHA-256 |
|---|---|
| `CODEX-HANDOFF-L8M-BUILD-RECHECK2.md` | `3958d802ce7637c05fb24300aa92b7a66beeedb01211272bf495f066c4df8e70` |
| `l8m-build-final.bundle` | `96bbded139e0ed4b2f5a27a0d06ad39bba7d1e4b9746c51118e9d9fd7b96eb2c` |
| `mutants.py` | `de853919d375edde40e82a2ad5769ec94496f4fd5d2a8e2b8187d5237bd88151` |
| `build-full-87bd402c.txt` | `77704347f9f8188a49af2e1c8fb480967680a3f421a2ee435400dba83f38b544` |
| `mutants-run-87bd402c.txt` | `474d53661aa1324c5b74c91141813be4ecd139fecb52bb7912ce94c59ae9a3a5` |

## B1 — signed first `ANSWER` cells remain untested

**Severity: acceptance blocker. Earliest owner: D4 qualification under R192/T1, as qualified only for integrity and disagreement by SD-220.** Contract: detailing `:533`–`:538`, `:691`–`:697`; S-19's table at `qualification/ssds80/GATE-LIFT-STAGE-S-ROUND-SSDS-8.0.md:788`–`:827`.

**Locations and trajectory:**

- `orchestrator/tests/ssds/test_gate_lift_l8m_admission.py:774`–`:789`: `SignedKinds.condition` submits all four forbidden outcomes, admits `ACKNOWLEDGE`, checks waiting, then submits `ANSWER` and requires `OBLIGATION_ANSWERED`. Both `test_fe` (`:791`) and `test_a_spent_budget` (`:796`) use this method. No fresh-condition `ANSWER` is admitted.
- The same file `:913`–`:924`: `SignedOfferCells.test_offer_cells` follows the same sequence. Its `ANSWER` is also only a duplicate refusal.
- `orchestrator/tests/ssds/test_gate_lift_l8m_derivation.py:339`–`:358` now checks both condition outcomes' effects on hand-built chains. This is useful, but does not traverse the signed request boundary required for these three kinds. SD-220 does not exempt them.

**Executed counterexample.** In a separate copy, add this request-level rejection in `Legality.request_codes` immediately before its `binding` assignment (`orchestrator/src/ssds/admission/legality.py:123`). All ordinary record-level authorization/legality and derivation remain untouched:

```python
for rec in records:
    if rec.get("kind") == "HUMAN_DECISION" and rec.get("outcome") == "ANSWER":
        target = (rec.get("target") or {}).get("obligation")
        owner = Attentions.of(self.w)
        for ob in self.w.obligations:
            if ob.id == target and owner.kind(ob) in {"F_E", "SPENT_BUDGET", "UNOWNED_OFFER"}:
                if not owner.answer(ob).answered:
                    codes.add("OBLIGATION_OUTCOME_INVALID")
```

The unmodified and faulty copies both pass **all 131 focused tests**. This one composite fault represents refusal of the three missing signed cells; it is not three independent source variants.

The reviewer then exercised each condition on a fresh real signed `/3` fixture, submitting `ANSWER` with a retained content object before any acknowledgment. The exact scripts and patch are retained under `/tmp/l8m-recheck2-evidence/`.

| First signed `ANSWER` | Unmodified candidate | Faulty copy |
|---|---|---|
| F-e | ACCEPT; answer counted; attention WAITING; every other obligation/readiness unchanged | REJECT, request reason `OBLIGATION_OUTCOME_INVALID` |
| Spent INTAKE budget | Same accepted effect; underlying waiting work unchanged | Same wrong rejection |
| Unowned offer | Same accepted effect; dispositions also unchanged | Same wrong rejection |

All three candidate probes pass; all three mutant probes fail on the intended acceptance assertion. This establishes that the omitted paths are reachable and that the retained suite cannot distinguish their broken admission. It does **not** assert that the unmodified build refuses them. Reviewer probes supply useful observations, but do not repair the candidate's required retained tests or make its claim that T1 is already complete true.

**Record consequence.** Item 135 at `STAKEHOLDER-DECISION-2026-10-13-SSDS-8.0-WORKFLOW-LAYER.md:1573` overstates “with every outcome's effect”; `:1581` overstates “the build meets” the other nine kinds' signed requirement. `SignedKinds`' docstring at admission test `:747` likewise claims each admitted cell is admitted. This is the same B1 evidence-completeness defect, not a separate upstream semantic challenge. Preserve the historical question and selected answer; reconcile the factual coverage claim without silently broadening SD-220.

**Closure criterion:** retain first signed `ANSWER` cases for all three conditions, each with a fresh unanswered target, real content object/authentication and post-admission effect assertions. Check that the attention remains WAITING on its remedy, the answer counts, and the underlying obligations/readiness and offer dispositions remain unchanged. Keep the duplicate-answer tests separately. The request-boundary fault above must fail those tests. Reconcile the coverage statement and rerun affected tests; no production repair is indicated by these observations.

## Disposition of the requested checks

| Surface | Result |
|---|---|
| Report notification, report question, escalation, no eligible judge | Existing signed cases remain present and pass. `Table`, `SignedCells`, counting/correction and valid multi-member cases provide their positive/refusal cells. Not a fresh re-review of every older R192 requirement. |
| Plan-amendment floor | New signed fixture absorbs three objective changes. All forbidden cells are refused; separate floors exercise ACKNOWLEDGE, ANSWER and MOOT, each removing only its own attention (`test_gate_lift_l8m_admission.py:811`–`:830`). |
| Delegate floor | New signed task result carries three material findings. Their three floor attentions exercise the three allowed outcomes and unchanged remaining obligation set; forbidden cells are refused (`:834`–`:872`). Real signed Admission executes. |
| F-e, spent budget, unowned offer | The new fixtures execute real signed Admission for their tested cells. Their first ANSWER cells remain B1; “some signed cells for nine kinds” is not “every signed kind-by-outcome cell.” |
| Integrity floor | Hand-built forged-merge chain exercises real step-3 `_record_codes` and step-7 `Legality.codes`, with every outcome and each allowed effect. `Admission._admit_once` calls `_halt_if_corrupt` before validation (`engine.py:768`), so the signed halt is not bypassed. This is exactly SD-220's qualification, not a signed admission claim. |
| Disagreement floor | Hand-built D2 failure/pass realization-assessment chain exercises the same real step-3/step-7 owners and all allowed effects. Its signed step-9 fixture remains explicitly owed at L10 under SD-220. Derivation success does not qualify step 9. |
| All floor effects | `KindCells.notice_closes` (`test_gate_lift_l8m_derivation.py:320`–`:337`) now loops over ACKNOWLEDGE, ANSWER and MOOT independently, removing the injected answer after each trial. Disagreement and amendment call it too. The prior integrity/delegate ANSWER-or-MOOT persistence mutant is killed with six assertion failures. |
| SD-220 representation | Item 135 records the question, both displayed options, selected “Accept, recorded (Recommended)” and decision. Revision 6 names exactly integrity and disagreement, carries all allowed effects, and keeps the signed disagreement obligation at L10. The R192 section itself is byte-unchanged; the qualification is appended in revision 6. No other R192 requirement is altered. The factual coverage overstatement is B1 above. |
| Historical answer authenticity | I checked internal fidelity among item 135, revision 6, the handoff and the candidate. The original stakeholder question-dialog event was not supplied or independently retrieved; this report does not authenticate the human click from repository prose. The task expressly scopes review under SD-220. |
| Other delta changes | Only two test files and three record/detailing files change. The copied prior report equals its scratch original after removing the copy notice and trailing whitespace. Production, protocol source, distributions, release state, PEM and model trees are unchanged. No additional material defect was found in this bounded delta. |

## Executed and reused evidence

Python: `/tmp/claude-1000/ssds-runtime-20261115/bin/python`. Test commands used `-B` and `PYTHONDONTWRITEBYTECODE=1`; `PYTHONPATH=src` from the relevant `orchestrator/` copy, or `src:.` for the reviewer probe.

| Check | Result |
|---|---|
| `-m unittest tests.ssds.test_gate_lift_l8m_admission tests.ssds.test_gate_lift_l8m_derivation tests.ssds.test_gate_lift_l8m_routes` | Candidate: **131 tests, OK**, 94.496 seconds. |
| Same command on the separate request-fault copy | **131 tests, OK**, 99.955 seconds: fault survives. |
| Supplied `mutants.py <separate-copy> <python> NOOP floor_open_after_answer_or_moot` | Clean named sets pass first; NOOP survives; floor fault killed by **six assertion failures**; runner exits 0. |
| `first-answer-probe.py`, candidate | **3 tests, OK**, 9.566 seconds. |
| Same probe, request-fault copy | **3 intended assertion failures**, 9.140 seconds; exit 1. No syntax/runtime/setup failure substitutes for detection. |
| `source/project_engineering_memory.py /tmp/l8m-recheck2-evidence/accepted-pem.md` | Accepted publication validates: schema 1, five families, zero notices. |
| `source/release_state.py` | Coherent. |
| `git diff --check bdb4d064..HEAD`; exact delta/tree checks | Pass; five paths only, with the unchanged surfaces stated above. |

The supplied author regression summary has **183 OK module lines and DONE**; its mutant summary reports **46 killed, NOOP survived**. These are reused author-reported results, not my reruns of all modules or all 46 mutants. The full-regression summary's bytes also match the prior recheck's recorded summary hash; it contains no per-test execution provenance that independently establishes when those runs occurred. I therefore use it only as corroboration. My fresh focused and falsification executions determine B1. The previous report's broader regression and earlier finding dispositions remain bounded historical evidence.

Not rerun: the complete 183-module SSDS regression, Core/installed-product suite, protocol suite, model suite, package generation/parity and frozen-resource checks. There are no production, protocol-source, generated-descendant or model changes in this delta; those broader runs cannot supply the missing T1 cells. No unexecuted check is labelled passed.

Not examined or claimed: a full review of the pre-`bdb4d064` build; independent authenticity of historical stakeholder dialogue; unseen author attempts; live F1/ledger behavior; production suspension/resumption lifecycle, concurrency/crash windows or scale/cost; scientific D1/D2 validity; later merge/annotation/upgrade design; signed step-9 disagreement qualification. SD-217/218/219's existing limitations and all unrelated L9/L10 obligations remain. The three missing signed cells are an explicit blocker, not an exclusion from the requested scope.

## Project memory and applicability

The workplan is explicitly memory-bound. I independently resolved the supplied repository's designated `main` publication (clone `origin/main`) at `af02a1ac6236e51e99fec3b981f88c0fa3317699`, checked SD-144's publication record and validated the exact PEM blob `e389eea6f0820760d7fe8e0b9ea1d7e4b923b621`. No network refresh of that local integration ref was performed. The candidate's unchanged inherited protocol-project PEM is not substituted for this accepted SSDS publication or treated as an overlay.

```yaml
pem_basis:
  accepted_project_state: af02a1ac6236e51e99fec3b981f88c0fa3317699
  accepted_pem: e389eea6f0820760d7fe8e0b9ea1d7e4b923b621
  candidate_overlay_semantic_candidate: NONE
has:
  - id: DS-001
    disposition: APPLICABLE
    reason: Evidence-only warning about proxy qualification; R192 and SSDP testing independently require the real signed boundary.
  - id: PC-001
    disposition: NOT_APPLICABLE
    reason: No frozen profile or resource replacement.
  - id: FF-001
    disposition: NOT_APPLICABLE
    reason: No bootstrap or public-fallback publication.
  - id: SP-001
    disposition: NOT_APPLICABLE
    reason: No source-to-package routing repair.
  - id: SP-002
    disposition: NOT_APPLICABLE
    reason: No successor or self-reference publication.
```

Canonical metadata for all five families was searched. Project-history coverage remains UNINITIALIZED; imported binding health remains REVIEW_REQUIRED, with no transferred normative force. Bounded historical intake used the supplied prior B1 report and current repair delta. The family-level request-boundary fault tests all three sibling omissions together instead of returning one cell per review. No memory update, promotion or lifecycle closure is performed.

## Required findings, results and variant disclosures

**Material findings, including tools or agents:** B1 remains open for the three signed first-ANSWER cells and its associated coverage overstatement. The earlier floor-effect gap closes. No additional material production or scientific finding was found in this bounded work. No agents were launched; every material tool finding is incorporated above.

**Realized results / null envelope:** Yes. This work ran and reviewed deterministic software tests and fault-injection results and prepared technical gate/review evidence. It produced no empirical scientific results. Examined: the five-path delta, R192/S-19/SD-220, real signed fixture Admission and resulting attention effects, the two qualified hand-built owner paths, the copied report and named author summaries, plus the checks above. Materially unexamined areas are explicitly listed above. Materiality basis: whether a permitted human response can actually enter through Admission, preserve the promised state effects and meet the declared acceptance contract. There is no system-wide null-finding claim and no change to product retention/projection.

**Variants, selection and lineage:** Yes. This review executed **four distinct source variants**: the unmodified tip; the supplied NOOP textual control; the supplied integrity/delegate floor-effect fault; and one new composite request-boundary fault for the three first-ANSWER cells. Repeated clean baselines, repeated use of the same mutant by the probe, and the three input conditions are not additional source variants. Probe regimes are three fresh unanswered signed `/3` conditions. The fault and probes were chosen after inspecting the omission, so they are exploratory, not pre-specified or held-out validation. Existing authored fixtures/tests were reused; no held-out dataset exists here, and no model/parameter optimization occurred.

The prior report records 48 locally executed source variants at its snapshot; the author's new summary records 46 faulty variants plus NOOP. I reviewed those summaries, not every historical execution, and do not add overlapping mutants or clean baselines together. The wider lineage has a recorded lower bound of 48 variants in the earlier review, plus this review's four locally identified variants with overlap; its union and unseen/uncommitted search interval are unknown. Two new commit snapshots follow the previous recheck. Selection criterion throughout this review was counterexample discrimination against fixed recorded obligations, not choosing a best-performing candidate. No independent-trial count, general defect-rate or scientific model-selection claim follows.

## Retention and revisit

The observations, counterexample, binding and closure criterion above are the durable decision record. Temporary raw evidence is in `/tmp/l8m-recheck2-evidence/`; the candidate and fault copies remain separate. The focused baseline log is `/tmp/l8m-recheck2-focused.log`.

| Evidence file | SHA-256 |
|---|---|
| `/tmp/l8m-recheck2-focused.log` | `2b602e5bd5c31a323ce089853f5d14e259e153cc49b45fb675d72a462ede998c` |
| `first-answer-mutant.patch` | `cce126473be5b9a60bafa6869365af9533134356180ced69517d4245b0a19ba6` |
| `first-answer-mutant.log` | `54d15638232c8c729e2f6ee4c9badd608930368e3acdcfb6dfc26b860c09ba8b` |
| `first-answer-probe.py` | `da095c5bc1d759d7de102bb7ed70bb9aa6787852613f428d1dd3c6c6c1cd6ef5` |
| `first-answer-probe-candidate.log` | `c65d90130a4558bcaf08e881a4ebfeec22f249f06d6a9997feb9cc47f8501b32` |
| `first-answer-probe-mutant.log` | `520e98eb9d221ddf7445faf869a9e7aa9cd9b053e24e8489afee101e04961dbe` |
| `effect-mutant.log` | `8d0bceefc934e484cda963b4f4115c55dd89646016a6f1365f818f0a589429b5` |

Revisit B1 after the three retained positive signed tests and coverage claim are repaired. Preserve the two SD-220 qualifications and all earlier bounded dispositions; no new upstream design decision is needed for this test repair.
