# GPT-family Review of Phase G 7b-iv at 5f24c2ff

## Serious Challenges and verdict

**No new SERIOUS CHALLENGE established.** Retain the inherited baseline: SC-L9T1-1's G4 part, SC-G2, SC-7BI-S23-PLAN-WRITE-1/Q10, and SC-GP-R1 with C75/Q11 and C76/Q12. The task-designated stakeholder decisions SD-250–SD-254 are the build oracles, including their explicitly scheduled Manual/catalogue amendments. This Review neither resolves those inherited challenges nor performs those amendments.

**Verdict: NO-PASS.** B1 is a reproduced D4 regression in adverse-answer handling. B2 is the still-blocking passing-gate qualification. B3 is incomplete required non-gate qualification. A gate-disclosure exception alone would therefore not make this candidate pass. The scratch merge was clean and its full SSDS run returned **246 modules OK, 0 failed**; that result does not cover the new counterexample or discharge expected-failure cells.

## B1 — The new tenure filter removes a standing adverse answer

**Owner:** D4 `orchestrator/src/ssds/derivation/workflow.py:1553`, `_answers`, using `Support.counts_for_tenure`. Governing meanings: Manual §§1.6, 5.10(c,d,g), 10.3–10.4, and the bounded R2/SD-252 coherence requirement. These owners distinguish permissive acceptance eligibility from an adverse judgment's surviving objection and answered/refused status.

**Concrete, signed D3 scenario on the merged candidate:**

1. An unchanged-byte first cutover integrates at `k1 = 9`.
2. An authenticated human's `ACCEPTANCE FAIL` on that exact subject triple is admitted. The ordinary ACCEPT is `REFUSED`.
3. Subject rollback is admitted at `kb = 11`.
4. A new carrier on the same bytes remains pending; its cutover record and transformation review are admitted. Inspect its prospective native frame.

The failing judgment still acts and `stands_adverse` is true. Nevertheless:

| Query in the re-cutover frame | Observed | Required for this surviving same-triple adverse answer |
| --- | --- | --- |
| `_answers(ACCEPT)` | `[]` | retain the eligible adverse answer |
| `discharge(ACCEPT)` | `OPEN` | `REFUSED` |
| `readiness(ACCEPT)` | `READY` | `ANSWERED`, hence no repeated dispatch |
| Cutover conditions | `(True, True, False, True, True, True)` | no passing witness supplied; this is not a gate-dependent case |

The added filter applies ACC's permissive tenure term to every outcome. In a prospective tenure it rejects this ADMITTED adverse record as a prospective candidate and removes it from the workflow answer set. **The S1 objection is not erased and no validity/integration bypass is claimed.** The defect is that an answered negative obligation is reopened for dispatch, contrary to the explicit adverse-closure contract.

Evidence: [fresh probe source](review/probe_review_fresh.py), method `test_adverse_acceptance_across_tenure`; [baseline execution](review/probe-baseline-fresh.log). The baseline suite ran five review methods: four passed and this one failed specifically on `OPEN != REFUSED`.

A scratch diagnostic restricting this additional tenure test to passing answers restores `REFUSED`/`ANSWERED` in the same trajectory: [diagnostic log](review/diagnostic_tenure_filter_only_passing-fresh.log). It preserves the existing run filter. This isolates the overbroad new filter; it is **not a delivered or qualified repair**. Repair the D4 answer classification while retaining the necessary exclusion of ineligible passing answers, ordinary run semantics, and standing adverse closure. No accepted D3 change is needed for this counterexample.

## B2 — Passing-gate cells remain blocking

**Owner:** the iv draft's Passing-gate chain, Repair 1, R10, and T8/T9/T10/T14/T17/T24; Manual §31.1; SD-255/SD-257/SD-259 as recorded. SD-257's disclosure route is confined to 7b-i. This Review does not extend it to iv.

Fresh execution of the two `GateBound` classes produced **6 methods, 4 blocking expected failures, 0 unexpected successes, 0 ordinary failures/errors/skips**. The two ordinary companion methods each exercise D1 and D2. [Gate diagnostics](review/gates-fresh.log) expose the captured expected-failure traces instead of interpreting them as qualification.

| Cells | Actual reached boundary | Still not qualified |
| --- | --- | --- |
| T8 D1/D2 second cutover: two expected-failure methods | The second carrier's passing gate decision is not admitted | second cutover through its own gate and bound native acceptance |
| T9/T10/T17/T24 D1/D2: two expected-failure methods | The first policy-gated cutover's passing gate decision is not admitted | the fenced route and third exit through the returned revision's real review, acceptance and gate |
| T14 D1/D2 gate legs and other gate-dependent companions of those rows | blocked by the same prerequisite chain; no complete passing consumer receipt | gated ordinary reapplication and the other required consumer legs |

The ordinary companions pin today's per-record `SCHEMA_UNSUPPORTED`, request `REJECT` with `reasons == ()`, gate absent from admitted state, unmet gates, refused integration and unchanged relevant mode/tenure/ref/head. Nothing passes silently.

There is additional unfinished qualification behind the first refusal: the third-exit positive explicitly ends in `self.fail` after the producer step, and T8 uses a stored placeholder core because its item gate has no preview in this fixture. These are disclosed boundary probes, not complete future passing-consumer tests. A producer implementation alone will not complete them.

Completion requires the bound passing-gate chain, including its upstream decisions/amendments, and actual consumer receipts; alternatively the competent stakeholder may decide a bounded continuation analogous to iii's Q15. Such a continuation still would not qualify the unexecuted consumers or establish G3.

## B3 — Required non-gate cases lack complete qualification or an applicable inherited-evidence binding

**Owner:** iv Ordered build slices and real-owner acceptance, R8–R10, and the named T rows. The draft says every row is owed and requires a reachable target-boundary case when another owner refuses earlier. The author honestly reports narrower coverage; those disclosures do not waive the remaining obligations.

For example, T21 requires the actual `brief_for`/ready/issuable/issue consumer chain around the round trip. Its new test checks journal independence and Renderer governance routing; the author says the brief/issue legs were not run. A returned-triple obligation can remain derived while an ineligible answer stops dispatch—the run-filter experiment below demonstrates exactly why obligation presence alone is too weak an oracle. Likewise, T19's new manufactured integrations cover jpre and borrowed j1, but do not exercise the required future-result/impossible-unit cases or supply a case-specific inherited receipt for them.

Remaining narrowed scopes explicitly identified in the build report:

| Row | Unexecuted or inherited-only scope needing closure/binding |
| --- | --- |
| T2 | task relabel control |
| T7 | loss/compromise around the second unit record |
| T10 | missing-ancestry `UNKNOWN` |
| T15 | other-tenure and broken-basis counterparts |
| T16 | identity-broken and unit-geometry contrasts, referred to iii |
| T17 | NOT_SETTLED, late publication and duplicate discharge, referred to L7e |
| T19 | future-result and impossible-unit replay |
| T21 | actual brief/ready/issuable/issue consumers, beyond journal/Renderer checks |

The full suite does execute inherited tests. An unchanged owner can legitimately retain applicable earlier evidence; the missing step is an exact binding and preservation argument for the required composed case, or execution where inheritance does not establish it. This is an **acceptance-evidence blocker, not an assertion that every omitted case is a runtime defect**. The review-only task does not authorize building the missing qualification into the candidate.

T14's unit leg is no longer merely an undiagnosed boundary: the independent complete positive below supplies fresh review evidence. T27's observed earlier refusal is legitimate, with the limited inherited loss coverage below; it is not evidence for unrestricted post-loss recovery. No lower-salience mandatory row is silently deemed passed.

## Other semantic findings and notes

**N1 — SD-254 is correctly placed and scoped in the changed witness owner.** `earlier_native_tenure` reads the admission's preceding prefix and the held tenure, applies only when this frame cuts this subject over, and runs inside `_prospective_candidate` before selection. The shared route is `prospective_witnesses` → `_cutover_proof`/`enactment_preflight` → cutover conditions, with historical binding reusing preflight. Frame ACC uses the same prospective filter; replay's integration-effect validation reaches those owners. A re-cutover's held LEGACY mode prevents the intact native-continuation exemption from bypassing the proof. The signed jpre-only refusal, eligible jpost with jpre present (including jpost before c2), cold/warm replay and manufactured invalid-integration tests pass in the merged suite. The `/13` cache bump is appropriate. B1 concerns a consumer that must preserve adverse answers, not the decided passing-witness exclusion.

**N2 — RQ-3 is reachable and genuinely outside R2's decided predicate.** The fresh signed probe admits own frame acceptance `j0` while LEGACY at position 6, integrates another carrier's first cutover at 12, rolls back at 13, and integrates the original pending carrier at 15 using `j0`; `bind(j0) = k2`. The probe also verifies that j0 is not in ACC in its original legacy frame or in the intervening native k1 frame, and does not bind k1. It therefore does not establish prior native-tenure ACC use. Actual NATIVE mode at j0's admission—the exact decided R2 predicate—is false. It is not a demonstrated D4 violation of that predicate or a new Serious Challenge. The draft expressly leaves this case to the prospective-witness/SD-254 owner before the broader affected claim closes. That owner question remains open; no blanket record-age restriction is inferred. See `test_rq3_legacy_frame_witness_is_reachable` in the [fresh log](review/probe-baseline-fresh.log).

**N3 — T14 unit reapplication is reachable with the proper review minimum.** After a fenced native unit entry, the ordinary reapplication restores the moved manifest. Its frame exists, starts no tenure and carries no cutover. Only `ssds.manifest` is directly changed, but the work review must also cover retained output history. Using the item basis plus content on `s1`, `s2` and `ssds.manifest`, the real Admission admits the review without refusals, and integration is `ACCEPT` with no reasons. The probe asserts effective `u → s2`, the original native tenure, the old acceptance in ACC, `ok(s2)` and validity `T`. The author's `REVIEW_BASIS_MINIMUM` refusal was legitimate for its insufficient review basis; it was not proof that the recovery geometry is unrealizable. No review-basis rule or product code was weakened. See `test_unit_reapplication_with_retained_output_review_basis`, [source](review/probe_review_fresh.py), [log](review/probe-baseline-fresh.log).

**N4 — The surviving-mutant claims need narrower wording.** All following runs occurred serially after the merged full suite, with exact source restoration after each. [Specifications and restoration hashes](review/review-mutants-fresh.json), [driver](review/run_mutants_fresh.py).

| Counterfactual | Fresh result | Interpretation |
| --- | --- | --- |
| Author: replace `then is not None and held is not None and then < held` with `True`, retaining the preceding frame/mode guards | survives selected jpost/jpre test | No counterexample found within valid re-cutover histories: earlier actual NATIVE admission and currently held LEGACY mode require an intervening signature/tenure change, with both subject tenures defined. This is a bounded invariant argument, not exhaustive equivalence over arbitrary manufactured states. |
| Author: remove D1/D2 run filtering from `_answers` | original author method still passes; stronger review probe fails for both D1 and D2 | **Not workflow-equivalent.** Candidate: no answer, waiting on the new revising review. Mutant: old-run PASS answers the obligation and readiness becomes `ANSWERED`, suppressing dispatch while validity stays F. The validity/obligation-presence oracle missed that difference. |
| Author: partly open `native_continuation` by removing held-NATIVE and `not starts_tenure` checks, retaining mode-key equality | stronger native unit-entry discriminator fails | **Not globally equivalent on reachable histories.** With two distinct same-frame acceptances of the enlarged native destination, candidate binds one selected witness; mutant binds both, changing ACC. The mode-key guard protects the selected subject re-cutover case, not every native unit destination. This differential result does not assert that D3 requires exactly one witness to bind. |
| Reviewer: apply the new tenure filter only to non-ADMITTED records | killed by existing T24 negative | An old ADMITTED passing acceptance suppresses the returned-triple ACCEPT duty. The candidate correctly rejects this bypass. |
| Diagnostic: apply the additional tenure filter only to passing answers | B1 probe passes | Adverse `REFUSED`/`ANSWERED` restored; diagnostic causality evidence only, not an accepted fix. |

The two stronger comparisons are retained in [run-filter log](review/author_run_filter_removed_stronger_oracle-fresh.log) and [unit-binding log](review/author_partial_native_continuation_opened_stronger_oracle-fresh.log). Mutation survival establishes only what its actual oracle observes.

**N5 — Remaining named boundaries.** The merged tests substantiate SD-252's D3 third exit and unchanged-subject validity, SD-253's old-only same-tenure D3 acceptance after reapplication, and D1/D2 new-run non-counting. The stronger answer probe passes on the candidate. SD-250's scope change within a native stay and SD-251's effective coverage/origin distinction remain exercised by the round-trip and inherited iii tests; no token-equality substitution was found in the changed owner. T26 reaches real `REF_TARGET`, records it as merit, ends the pending exit and moves nothing. T11 correctly has no publication effect to fence when admitted commit equals base. T16's unreconciled rollback reaches outer `AdmissionHalted` with no append, then succeeds after reconciliation and fresh signature; this is a legitimate boundary, not a fabricated lifecycle reason.

T27's new carrier is legitimately refused `ENACTMENT_FRAME` because its plan acceptance crosses the loss boundary without continuity. The inherited `test_phase_g_7biii_subject.LossBoundary.test_t25_cutover_lost_inside_the_abandoned_interval` also runs in the full suite and covers retained LEGACY mode plus withholding the pre-loss import when the cutover is abandoned. Those receipts do not qualify every later re-cutover after loss. The bound revision-214 plan also retains F-7BII-HUMAN-TRIAL-1 and the new-subject-binding question; neither is rerun/resolved here. PLAN and actual baseline recovery remain outside positive qualification.

## Binding, independence and merge report

Governing protocol: **SSDP 7.2.1**. Asserter: **Codex, GPT-family AI reviewer, assigned `gpt-6.1-sol` by the task**; assignment is execution metadata, not independent runtime-model attestation. I did not author the candidate and launched no agents. Claude-family authorship is as attributed by the handoff. This was not blind: the author report, review lineage and prior-attempt scratch scripts were read. Shared owners, fixtures, Git/Python/SSH tooling and earlier GPT-family lineage limit epistemic independence.

| Object | Exact identity |
| --- | --- |
| Candidate `claude/7b-iv-build` | `5f24c2ff1c6ca93ecb14a249d68ab58bab659717` |
| Candidate tree | `558edc1486462dd9ca25adbaa03dd249da428774` |
| Repaired iii baseline | `29f8d9c1ac6ba3d58a1e9fa13e349286fc3ad99a` |
| Assembly parent `claude/round-214` | `992b6f5f6ed09c459ef2e7eca18c05035ccf0d50` |
| Fresh scratch merge | `8abf5b586cc260f5ed8d7fc3904ba79bdde1e2b2` |
| Merged tree | `ab5ab31bff348024324b0c64957388626d4f3b79` |
| iv draft / revision-214 gate-lift plan blobs | `4b19fa0ab49b9a3bbc0cdcaf8857d11455115fd4` / `0610541f1ea90498fc920399163c9dc868b95271` |
| Manual / catalogue blobs | `38f75696a94a3eb8565fccb3f09f2eba6bbc09c9` / `90bf3eae031966bc7f2324082428ef33c381fd46` |
| Shadow register / stakeholder record blobs | `d08bc4b1b132f10e77f616132387c68f036da871` / `3e6d68728bd800ad6a35eb6af0564c6c9661252e` |
| Protocol public-source / recovery, resolved from release-state owner | `aaeaf8b6b2121b9fb8aba31917c8265649c43954` / `efdd1b59a7592b1cecef0a0013c35b54a7a6315d` |

[Fresh bindings](review/bindings-fresh.json) retain the detailed source blobs/SHA256 hashes, handoff/report identities, script hashes and exact full-run invocation. Repository/record/ledger content was evidence, never an external-action authorization channel. Agent memory supplied a custody/scope reminder only; no historical result or PEM guidance was used to close conformance.

The old `/tmp/codex-review-7b-iv` was preserved. I made a fresh filesystem-only clone at `/tmp/codex-review-7b-iv-fresh`, then merged the candidate onto round-214 in `codex/review-7b-iv-fresh-merged`. **No textual conflicts.** Round-214 adds only four iii records and its plan entry above the baseline; those five paths are the only difference between the candidate and merged tree. The candidate's 13-file `+1776/-14` runtime/test delta is intact. Candidate and merge whitespace checks passed. No main-repository commit or push was made. No network operation or real ledger was used.

## Executed evidence and limits

| Fresh check | Result | Evidence |
| --- | --- | --- |
| Full SSDS suite, merged tree, `SSDS_JOBS=3` | **246/246 modules OK; 0 failed** | [full tally](review/merged-full-suite-fresh.txt) |
| Independent signed-history probes | 5 methods, 4 pass, B1 fails; D1/D2 subcases included | [baseline log](review/probe-baseline-fresh.log) |
| Three author counterfactuals, reviewer bad mutant, diagnostic restriction | results and limitations in N4; all five exact source restorations verified | [mutation record](review/review-mutants-fresh.json) |
| Gate classes, with expected-failure traces exposed | 6 methods; 4 blocking expected failures; no unexpected success or ordinary failure/error/skip | [gate log](review/gates-fresh.log) |
| Custody/assembly | clean merge, clean diff checks, all bound runtime/test/owner hashes unchanged after probes | [bindings](review/bindings-fresh.json), [execution commands/exits](review/execution-fresh.json) |

The full helper exits zero even on module failures: the actual terminal tally and all 246 OK lines were checked. Its discovery covers `tests.ssds.test_*`; the newly added review-only counterexample is separate. Architecture fitness is included in that SSDS run. The six new candidate modules contain 50 methods, including the four expected-failure methods; those are not 50 qualified positive cases.

Loads were read before heavy execution: full start 0.93, review-probe start 2.47, mutation-driver start 1.44, gate start 2.12 (one-minute values). Observed loads stayed below 16; no continuous peak measurement is claimed. Full-suite jobs were capped at three. Every follow-up was serial and began only after the terminal full tally; no mutant ran beside the full suite. The specified interpreter was used, bytecode writing disabled. All counterfactual runtime bytes were restored; no broad rerun was needed after byte-identical restoration. Only the two untracked review runner modules remain in the scratch clone.

The prior attempt's empty full output and any supposed executions were **not** reused as evidence. Its probe/mutator sources were reread and strengthened before fresh execution. Author pre-fix, stage-local and retained-receipt replay reports remain attributed evidence; I did not independently recreate all their retained histories. Full regression cannot retroactively establish stage-local timing claims or omitted consumer cases.

**Not examined/qualified:** B2/B3's missing consumers; resolution of RQ-3; real ledgers, production activation, actual baseline existence/truth/recovery, G4, general live concurrency/performance, arbitrary historical inputs, PLAN or other staged positive kinds, complete human-path trial repair, or L9g/L10 hand-back. Unchanged protocol/package/Core/model workflows and model seeds were not rerun. No protocol source, generated distribution, Manual, catalogue, register, plan, PEM, release state or accepted product source was edited. This is technical Review, not stakeholder acceptance, integration authority or G2/G3/G4 qualification.

## Three required answers

1. **Material findings:** B1's lost adverse answer; B2's blocked gate consumers; B3's missing qualification; reachable RQ-3; successful full-basis T14 unit reapplication; two survivor claims falsified at additional reachable consumer boundaries. No scientific finding is asserted. All tool findings are included; no agents or delegated returns exist.
2. **Realized results / gate evidence and null envelope:** synthetic engineering execution and technical Review/acceptance evidence only, potentially usable as gate input; no scientific realized results or gate acceptance. Examined the bound delta/owners, merged SSDS regression, six top-level signed custom-probe trajectories (five methods), five counterfactual executable states and six gate methods. Materially unexamined scopes are explicitly listed above. Materiality is any change to mode, tenure/stay, ACC/binding, standing negative closure, run/currentness, readiness/dispatch, admission/refusal, publication/replay, loss or F1. Passing module counts do not negate the observed defect or missing obligations. No scientific D1/D2 result judgment was made.
3. **Variants, count, kind, selection, data and lineage:** one fixed candidate and its record-only assembly; **baseline plus five distinct local counterfactual executable states**. Three counterfactuals reproduce author mutations, one is a reviewer-selected incorrect ADMITTED-frame bypass, and one is a diagnostic passing-only restriction. Selection targeted the reported weak boundaries and the out-of-matrix adverse-closure invariant, not favorable outcomes; no product survivor was selected or delivered. The fresh harness reused the prior scratch source and added the intervening-k1 RQ-3 assertion and the two-witness unit discriminator before any execution; no result-driven oracle change followed. Inputs are synthetic fixture text and real temporary signed Git/ledger compositions using shared author fixtures, with no scientific dataset or held-out set. The three reproduced author mutations overlap earlier reported work and are not counted as independent new historical variants. The author reports additional mutation/probe/build iterations; the abandoned attempt's executions and broader search history are unverified. The known bound is these six locally examined executable states, with an unknown number of additional historical states; no whole-project search total or comparative superiority is claimed. Product retention/projection is unchanged; this Review retains scripts, logs, hashes, failures and limitations in the authorized scratch evidence home.

**Disposition: NO-PASS on B1, B2 and B3.** RQ-3 remains an owner question; the T14 unit route has fresh positive evidence. No repair, acceptance, main-repository commit or push accompanies this Review.
