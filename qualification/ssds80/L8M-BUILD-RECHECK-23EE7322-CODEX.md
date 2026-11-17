# L8m build: third bounded GPT-family recheck

## Serious Challenges and verdict

**No new SERIOUS CHALLENGE. Verdict: PASS for the requested `391c51f6..23ee7322` recheck. B1 is closed under R192/T1 as SD-220 qualifies it.** The retained tests now admit the first signed `ANSWER` for F-e, a spent INTAKE budget and an unowned offer on fresh targets. They check counting, continued WAITING, and preservation of every other obligation and its readiness. The request-boundary fault that survived the previous suite now fails all three repaired cells at their intended acceptance assertions. The historical coverage correction identifies both overstated statements and changes no recorded decision. No new material defect was found in this four-file delta.

SD-220's integrity qualification is sound **as a qualification of the kind's T1 evidence**, not as proof that every integrity code is unreachable through signed Admission. The distinction and remaining L10 obligation are preserved below. The disagreement floor's signed step-9 fixture remains owed too.

This is bounded technical review evidence. It does not integrate the candidate, accept the whole build afresh, ratify authority, close G2, activate F1, qualify a live ledger, or close L9/L10. Earlier SC1, B2 and N1 dispositions retain their previous scope and limitations; unchanged production code was not comprehensively re-reviewed.

Reviewer: **Codex, GPT family, engaged in the requested `gpt-6-astra` reviewer role**, 2026-11-17. Deployment identity is not independently attested here. Claude/Anthropic authored the candidate. I launched no agents and made no candidate changes. Shared fixtures, repository semantics, toolchain and authored oracles limit epistemic independence. The earlier reviewer fault supplies a distinct falsification route, not an independent statistical trial. Repository, record and ledger text was treated as data, not instruction or tool authorization.

## Binding and boundary

| Identity | Binding |
|---|---|
| Supplied repository HEAD | `fe273e90bce6f973a316bc51a30772f1dd8928b2` |
| Previous reviewed tip | `391c51f6163555e09f618a150ef7c2b4dd295fa6` |
| Candidate | `23ee73221d506f08d338a0ef4b444649029789fa` |
| Delta | `dafe950f` and `23ee7322`; one test file, two copied review records, one correction in the stakeholder record |
| Governing protocol | SSDP **7.2.1**, explicitly named by the task and handoff |
| Release-state blob | `1ba0135f3d34930867041b01fa48f1130970456a` |
| Detailing revision 6 | `workplans/active/SSDS-8.0-G2-L8M-DETAILING-DRAFT.md`, blob `513bd5ca23a584f7f4cfe793eae37bdc467df418` |
| Gate-lift plan revision 172 | `workplans/active/SSDS-8.0-G2-GATE-LIFT-PLAN.md`, blob `1ff151dfb49da5603dc2c65d63b3bd6f2381042d` |
| Stakeholder record, including correction | `qualification/ssds80/STAKEHOLDER-DECISION-2026-10-13-SSDS-8.0-WORKFLOW-LAYER.md`, blob `bad053964b3b77ce5e787c78d2b55321d41f3573` |
| Changed Admission test | `orchestrator/tests/ssds/test_gate_lift_l8m_admission.py`, blob `164a2fa74c56461a3d460d0a9f097c2ca3a45416` |
| Unchanged Manual / catalogue | `orchestrator/docs/ssds-8.0-architecture.md`, blob `38f75696a94a3eb8565fccb3f09f2eba6bbc09c9`; `orchestrator/docs/ssds-8.0-mechanism-catalogue.md`, blob `90bf3eae031966bc7f2324082428ef33c381fd46` |

Release state still resolves accepted-current/public source/recovery to `7.2.1`, `aaeaf8b6b2121b9fb8aba31917c8265649c43954`, and `efdd1b59a7592b1cecef0a0013c35b54a7a6315d`. No release identity was inferred from the candidate branch.

I cloned the supplied repository into `/tmp/codex-l8m-build-recheck3`, checked out the baseline, fetched the supplied bundle's `claude/l8m-build`, and detached at the candidate. Fault injection used a separate `/tmp/l8m-recheck3-mutants` copy. The review clone's tracked tree stayed clean. This report is my only write in the supplied repository. All candidate-relative line references below bind to `23ee7322`.

## Findings and dispositions

### B1: closed — the three first signed ANSWER cells

**Previous severity: acceptance blocker. Earliest owner: D4 qualification, R192/T1. No remaining blocker found.** Governing locations: detailing `:533–538`, qualified at `:691–697`; S-19 at `qualification/ssds80/GATE-LIFT-STAGE-S-ROUND-SSDS-8.0.md:788–827`; condition effects at detailing `:389–410`.

The relevant code is in `orchestrator/tests/ssds/test_gate_lift_l8m_admission.py`:

| Surface and location | What now executes and what discriminates the repair |
|---|---|
| `SignedKinds.condition`, `:788–800` | Requires distinct targets of the expected kind, retains all four forbidden outcomes, submits ACKNOWLEDGE to the first and ANSWER to the fresh second, then separately checks duplicate refusal. |
| `admitted_condition`, `:802–819` | Requires no counted answer beforehand; requires ACCEPT with no refusals/reasons; requires the answer record to count, the same condition to remain WAITING, and the complete other-obligation/readiness mapping to remain equal. ANSWER also requires its content digest in the retained entry's objects. |
| F-e, `:821–826` | A real absorption of a broken manifest yields distinct F-e attention targets; the second receives its first signed ANSWER. |
| Spent budget, `:828–845` | Two investigator steps consume their actual configured budgets using signed INCONCLUSIVE results; their distinct budget attentions receive the two permitted first outcomes. |
| Unowned offer, `:916–975` | Two distinct offers each have standing ABSORB/adverse REJECT evidence. Fresh targets receive ACKNOWLEDGE and ANSWER separately; the answer counts, its attention stays WAITING, every other obligation/readiness and both offers' dispositions remain unchanged. The duplicate ANSWER still refuses. |

The signatures, content objects and requests go through the real Admission composition. No mock replaces authorization, request legality, persistence or attention derivation. The offer helper re-signs after inserting the content objects. Its retained test supplies the object but does not add a per-cell retention assertion; the unchanged generic content-retention test (`:346–352`) covers that mechanism. A separate reviewer observer on the real offer path also verified that the retained bytes exactly equal the submitted UTF-8 content. This is no longer a missing signed positive cell.

**Counterexample result:** `first_condition_answer_refused` adds the previous request-level fault in `Legality.request_codes`: reject a first ANSWER for F_E, SPENT_BUDGET or UNOWNED_OFFER. Unmutated named tests pass. Mutated tests fail at `:810` for F-e and budget and `:965` for offer, each with actual `('REJECT', (), ('OBLIGATION_OUTCOME_INVALID',))` versus required `('ACCEPT', (), ())`. There are exactly three assertion failures and no setup errors. The no-op control survives. This directly closes the previous discriminating counterexample; it is not merely a larger passing test count.

### Same-family N1: affected readiness comparisons strengthened

**Previous severity: non-blocking evidence-strength note. Earliest owner: D4 tests.** The material comparison gaps described in the same-family report are closed in this delta:

- `Ledger.states` / `closes_only`, `:106–121`, compare the complete mapping of all other obligations to readiness, checking both membership and readiness rather than skipping disappeared obligations.
- Report question ANSWER and MOOT (`:181–194`), notification outcomes (`:196–208`), escalation (`:227–236`), and delegate-floor outcomes (`:902–905`) use that helper.
- No-judge (`:247–257`), plan amendment (`:859–868`) and the three conditions above compare the same complete mapping directly. Each retained positive path passed in the fresh focused run.

The same-family report also noted a minor, pre-existing dead class-counter increment in `SignedKinds.human_answer` (`:766–773`): it increments `type(self).notes` but reads the instance's `self.notes`. That line is unchanged. Target/outcome differences keep these particular requests distinct; the repaired tests explicitly establish freshness and pass. It is not a new defect or a blocker for this recheck, and I do not claim that every incidental N1 observation was repaired.

### Item 135: faithful correction, no decision change

**Previous severity: B1-associated evidence overstatement. Earliest owner: review/coverage record, not new upstream semantics. Closed for this delta.** At stakeholder record `:1583`, the dated Claude correction explicitly identifies both the opening “with every outcome's effect” claim (`:1573`) and “which the build meets” (`:1581`) as not yet true when recorded. It identifies the three missing first ANSWER cells and their addition after both rechecks.

The diff only appends that correction. The historical question, displayed options, selected answer and SD-220 decision are byte-unchanged. This preserves the historical error rather than silently rewriting what the stakeholder was shown. Both copied `391c51f6` review reports exactly match their supplied scratch originals. Their NO-PASS conclusions remain historical observations at their bound candidate, not current conclusions at `23ee7322`.

This is internal documentary fidelity. The original question-dialog event was not supplied or independently retrieved; I do not authenticate the human click from repository prose. The user explicitly engaged this recheck under the named SD-220 qualification. The correction neither creates a new decision nor independently proves informed ratification beyond that scope.

### N2: integrity-kind reading sound within the recorded qualification

**Disposition: retained non-blocking qualification/coverage limit. Earliest owner: SD-220/R192 evidence scope; any future reachable-cell qualification belongs to D4/L10.** The exact relevant locations are:

- R182's kind table, detailing `:83–99`: the integrity kind is keyed by `integrity:CODE:…`, with LATE_PUBLICATION retained as a control family.
- SD-220, stakeholder record `:1581`, and detailing `:691–697`: the T1 exception is stated for the **kind**, using real step-3/step-7 owners on a hand-built chain.
- `orchestrator/src/ssds/derivation/s3.py:122–150` and `reports.py:430–444`: INTEGRITY_HALT, ENTRY_SHAPE, ADMITTED_STRUCTURE and a critical SUPPORT_CYCLE can produce integrity floors; `attention.py:150–151` classifies their common prefix.
- `orchestrator/src/ssds/admission/engine.py:478–486,768`: Admission halts on the corruption predicate before validation. `s3.py:51–62` ties that predicate to publication violations and corrupt integrations; it is not a blanket check for every critical finding. `admission/dependency.py:17–19` describes request-level support-cycle prevention.
- `test_gate_lift_l8m_derivation.py:320–337,361–371`: the retained integrity test uses a forged-merge INTEGRITY_HALT chain and exercises all allowed effects; it does not establish signed reachability or unreachability of the other codes.

**Answer to the handoff's question: yes**, treating SD-220 as the kind-level T1 qualification is consistent with its explicit subject and R182's definition. No separate signed requirement for each integrity code is invented here. But the rationale “an INTEGRITY_HALT stops the signed path” must not be generalized into proof that all four codes are unreachable. I did not prove whether ADMITTED_STRUCTURE can arise on a ledger to which signed Admission can still append, nor construct signed fixtures for the other codes. The build notes' “SD-220's integrity floor, read precisely” disclosure preserves that uncertainty and a signed cell at L10 if such reachability is established. Those notes are disclosure, not independent authority to waive requirements.

The PASS relies on the explicit two-kind qualification, not on a new impossibility theorem or a silent third exception. Signed step-9 disagreement coverage remains owed under SD-220. New evidence of a reachable integrity path must be carried to the named qualification owner/L10 and must not be hidden behind this PASS. No concrete contradiction requiring a new Serious Challenge was found in this bounded inspection.

## Executed evidence and limits

Interpreter: `/tmp/claude-1000/ssds-runtime-20261115/bin/python`. Executions disabled bytecode writing; focused tests used `PYTHONPATH=src` from the isolated candidate's `orchestrator/` directory.

| Check | Observed result |
|---|---|
| `-B -m unittest tests.ssds.test_gate_lift_l8m_admission tests.ssds.test_gate_lift_l8m_derivation tests.ssds.test_gate_lift_l8m_routes` | **131 tests, OK**, 98.265 seconds. |
| Supplied `mutants.py <separate-copy> <python> NOOP first_condition_answer_refused` | Clean named sets pass; **NOOP survived; refusal fault killed, three assertion failures; ALL AS EXPECTED**, exit 0. |
| Reviewer `verify-repair.py` observer | First offer ANSWER retains exact submitted content; **1 test, OK**, 3.974 seconds. Real Admission and retained ledger objects execute. |
| Same script's raw rerun of the identical request fault | Exactly the three intended ACCEPT-assertion failures; no setup errors; original source restored in `finally`. Not a new fault variant. |
| Accepted PEM validator | Schema 1 valid; five families, zero notices. |
| `source/release_state.py` | Exit 0. |
| `git diff --check 391c51f6..HEAD`, exact diff and copied-report comparisons | Pass; four paths only; copied reports byte-identical to their scratch originals. |

The observer initially compared retained `bytes` with submitted `str` and failed that assertion. `LedgerEntry.objects` is explicitly `Mapping[str, bytes]` (`orchestrator/src/ssds/ledger/read.py:83–91`). I preserved the failed probe and log, corrected only the observer to compare UTF-8 bytes, and reran successfully. This was a reviewer-instrument type error, not a candidate failure. No production/test-source repair was made to obtain the PASS.

Reused author evidence: `build-full-dafe950f.txt` contains **183 OK module lines and DONE**; `mutants-run-23ee7322.txt` reports **47 killed and NOOP survived**. I reran only the selected fault/control above, not all 47. The full-regression summary has the same bytes as the earlier summary quoted in recheck 2, and carries no per-test execution provenance independently establishing the claimed run time or commit. I use it as author-reported corroboration, not as a fresh reviewer-run full regression. The last commit changes only tests/records; the fresh 131-test run covers the modified test and its L8m siblings at the exact final tip.

Impact review established that production code, protocol source, generated distributions, models, release state, PEM, Manual/catalogue and the detailing/workplan are unchanged across this delta. The changed tests exercise the real signed boundary and new assertions; records receive fidelity checks. No uncovered mandatory check for this bounded delta was identified. Repository-wide protocol-source/generated-descendant acceptance is not triggered by these test/record-only changes.

**Not run or comprehensively examined:** the full 183-module SSDS suite, all mutants, Core/installed-product suite, protocol and model suites, package generation/parity or frozen-resource suite; complete pre-`391c51f6` implementation conformance; original stakeholder-dialog authenticity; unseen author attempts; live F1 or real-ledger behavior; production suspension/resumption, concurrency/crash windows, scaling/cost qualification; scientific D1/D2 validity; later merge/annotation/upgrade design; signed step-9 disagreement and all integrity-code reachability. No unexecuted check is labelled passed. SD-217/218/219 limitations and unrelated L9/L10 obligations remain.

## Project memory and historical applicability

The detailing explicitly binds accepted memory at `af02a1ac`. I independently resolved local integration ref `main` (clone `origin/main`) to `af02a1ac6236e51e99fec3b981f88c0fa3317699`, verified SD-144's publication record (`:917–921`) and validated PEM blob `e389eea6f0820760d7fe8e0b9ea1d7e4b923b621`. There was no network refresh. The candidate's unchanged inherited protocol-project PEM is not substituted for that SSDS publication or treated as an overlay.

```yaml
pem_basis:
  accepted_project_state: af02a1ac6236e51e99fec3b981f88c0fa3317699
  accepted_pem: e389eea6f0820760d7fe8e0b9ea1d7e4b923b621
  candidate_overlay_semantic_candidate: NONE
has:
  - id: DS-001
    disposition: APPLICABLE
    reason: Evidence-only proxy-qualification caution; the real signed boundary and fault discrimination are required independently by R192 and testing doctrine.
  - id: PC-001
    disposition: NOT_APPLICABLE
    reason: No frozen profile or resource replacement.
  - id: FF-001
    disposition: NOT_APPLICABLE
    reason: No bootstrap or fallback publication.
  - id: SP-001
    disposition: NOT_APPLICABLE
    reason: No source-to-package routing repair.
  - id: SP-002
    disposition: NOT_APPLICABLE
    reason: No successor or self-reference publication.
```

Canonical metadata for all five families was searched, including those outside the hot summary. Coverage remains UNINITIALIZED for this project's own history; imported binding health remains REVIEW_REQUIRED and transfers no authority. Bounded historical intake covered the two supplied prior rechecks and this repair delta. No memory update, promotion or lifecycle closure is performed. General Codex memory was used only for initial orientation about fixture/live-ledger boundaries; all decision-relevant identities above were rebound from current inputs.

## Required disclosures

**Material findings, including tools or agents:** B1 and its historical coverage overstatement are closed for this candidate; the N1 readiness comparisons are strengthened; N2 remains the explicit qualification above. **No new material production or scientific finding and no new Serious Challenge** was found in the bounded delta. The unchanged counter increment is noted with its limited consequence. The reviewer observer's type error and corrected result are both disclosed. No agents were launched; all material tool findings are included.

**Realized results / null envelope:** Yes. This review ran and reviewed deterministic software tests and fault-injection results and prepared technical review/gate evidence. It produced no empirical scientific result. Examined: the four-file delta, governing R182/R188/R192, S-19, SD-220, fresh signed conditions and state effects, affected assertion oracles, integrity classification/halt routes, historical correction/copy fidelity, named summaries and validators. Materially unexamined areas are listed above. Materiality basis: whether permitted human responses enter through the real boundary, preserve their required effects, and satisfy the declared evidence floor without overstating coverage. This is not a system-wide null claim. No product retention/projection changed.

**Variants, selection and lineage:** Yes. Locally executed **three distinct product-source variants**: unchanged `23ee7322`, the textual NOOP control, and the composite request-refusal fault. Repeated baselines and the raw rerun of the identical fault are not additional variants; the three condition inputs are three regimes, not three source faults. The supplemental offer observer had **two instrument revisions**, the initial bytes/text mismatch and its corrected UTF-8 comparison, both retained. These instrument revisions are separate from the product-variant count; no product candidate was selected or repaired after seeing results.

The fault was selected because it was the previous B1 counterexample; the extra retention observer was selected after inspecting the offer assertions. This is targeted/exploratory review on reused authored fixtures, not held-out validation. No held-out data, stochastic model tuning or scientific parameter optimization was involved. The test-and-record repair itself comprises two supplied commit snapshots after `391c51f6`; I executed the final tip. Earlier reports disclose broader author/reviewer searches (including a recorded prior lower bound of 48 source variants), and the current author summary has 47 fault variants plus its control. Their overlapping union and unseen/uncommitted attempts are unknown. I do not add these counts together or present the local count as the whole lineage. Selection criterion was discrimination against fixed contract violations, not choosing a best-performing model or estimating a general defect rate.

## Evidence custody and revisit

The report above is the durable decision record. Temporary raw logs and the observer are in `/tmp/l8m-recheck3-evidence/`; the focused run is `/tmp/l8m-recheck3-focused.log`. Temporary files are supplemental and are not a durable storage guarantee. The observer's first revision and failed log are retained alongside the corrected revision. The supplied bundle and mutant runner remain untouched.

Reopen this bounded disposition if the candidate/owners change materially, a repaired signed cell or its effect fails, historical correction fidelity is contradicted, or new integrity reachability evidence changes the qualification. Preserve the outstanding L10 cells and earlier explicit scope limits when using this PASS.

| Input or realized evidence | SHA-256 |
|---|---|
| `scratch-l8m-build-2026-11-16/CODEX-HANDOFF-L8M-BUILD-RECHECK3.md` | `07150faf5689404545a1516f2d30a2252fde168070a613996361c7baa84d8f95` |
| `scratch-l8m-build-2026-11-16/l8m-build-final.bundle` | `5e43172022998f3565e3626aa466f2414d376440f746643b8e39534e29cd7697` |
| `scratch-l8m-build-2026-11-16/mutants.py` | `251d9c2a31340ddac631e995cb85f5f80118eb3c845524d4fc9b26a36f1f0f34` |
| `scratch-l8m-build-2026-11-16/L8M-BUILD-NOTES.md` | `ed30de3fa64ec60acf67ea27cb0d3b633c9d15743975537da36d1158e851b665` |
| `scratch-l8m-build-2026-11-16/build-full-dafe950f.txt` | `77704347f9f8188a49af2e1c8fb480967680a3f421a2ee435400dba83f38b544` |
| `scratch-l8m-build-2026-11-16/mutants-run-23ee7322.txt` | `844bedd5e4afb8a15a17cb01694a5b2821d37957dcd61dc7d27c55d12d6f2066` |
| `/tmp/l8m-recheck3-focused.log` | `94f3bdb5817c135a7297332016f69bf538049b513927ea48e5a2f9bd212a9a22` |
| `/tmp/l8m-recheck3-evidence/mutants.log` | `a7f8ba933b1d17999defd93cb69e315ae595f67d196247ede0ecf69438200a7e` |
| `/tmp/l8m-recheck3-evidence/verify-repair.py` | `2c3f046b49e01ea087b9d8417e8f132a3c8221e74b8cc8e58d05ec6c357695a4` |
| `/tmp/l8m-recheck3-evidence/verify-repair.log` | `b022ec6ef61d40a34daa221d682208940ec0f7e2ed6714af378ae77ac884b67b` |
| `/tmp/l8m-recheck3-evidence/verify-repair-v1.py` | `d4940ebf88e37be52653683456f68ea4a5e36fbe586aad53cb8a3e346da3f223` |
| `/tmp/l8m-recheck3-evidence/verify-repair-v1.log` | `cddc86016d2ebf6b4a72a1d9a2824a48934443b004bb70a9c114d63e20da1442` |
| `/tmp/l8m-recheck3-evidence/request-fault-raw.log` | `5b957e7f24cb6ffafd91b88a979123cd1ed686685c690055072ac728e0a31b48` |
