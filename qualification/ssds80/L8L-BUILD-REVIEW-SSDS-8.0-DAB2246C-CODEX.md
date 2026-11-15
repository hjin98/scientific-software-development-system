NO-PASS

# Independent GPT-family review of L8l SD-206/SD-207

**Candidate:** `dab2246c1fb57a30d8a933b4c8e84abcbb3bb860`. **Reviewed delta:** `15ec4f3c6eb9b6fdc378b8d96cf13a758401fa9e..dab2246c1fb57a30d8a933b4c8e84abcbb3bb860`. **Governing SSDP:** 7.2.1. **Reviewer/asserter:** Codex, GPT family, engaged by the stakeholder; 2026-11-15. No subagents were launched.

Three reproduced D4 conformance blockers remain: the first judgment declaring a rebase frame cannot resolve its named-offer context at Admission; an unchanged-tree shortcut bypasses SD-207's pending-bound wait; and closure can be bounded by a record premise that is false in the judged frame. The original suite passes. These findings therefore also identify missing discriminators in that suite. This is a review verdict, not stakeholder acceptance, release approval, deployment authorization, or production qualification. No candidate repair was made.

## SERIOUS CHALLENGE and authority boundary

**The previously recorded brief-to-admission question remains open.** SD-206(b)/(c) speaks of the revisions judged and an informed revalidation. The implementation anchors at admission minus one; a change after the brief/task issue is treated as judged. The existing signed test `test_movement_between_issue_and_admission_is_judged_and_replays_alike` passed in my full-suite run and explicitly demonstrates that behavior. The handoff directs this review not to make the window a blocker absent an additional unsafe consequence. I found no additional consequence of that window sufficient to override that scope instruction and do not use it to reach NO-PASS. Neither the test nor this review settles the stakeholder question.

**No additional Serious Challenge to the accepted architecture is established.** B1–B3 below are failures of the candidate to implement the stated frame and bound rules. In particular, “only current in that frame” and “a pending challenge ... is a wait” remain the baselines; I have not amended them to match an optimization. An owner decision could change either rule, but author rationale or a prior review's non-blocking label does not supply that decision.

## Blockers

### B1 — The first named-offer judgment in a valid rebase frame is refused

**Reproduced. D4 owner:** `orchestrator/src/ssds/derivation/offer_basis.py:179-181,267`; consumer `orchestrator/src/ssds/admission/currency.py:71-80,49-50`.

**Required behavior:** Manual §§7.2, 7.6 and 8.3 admit a valid declared rebase of the same enactment. SD-206(b) requires its named-offer context to be judged in its frame; SD-207 says movement before the judgment refuses nothing. The ordinary non-offer rebase route already resolves a newly declared rebase from the request's trial.

**Signed trajectory:**

1. Admit a human offer of `plans/work.md`; admit a pending CONTRACT carrier X naming it; admit independent ABSORB.
2. Absorb an unrelated change to `uncovered.md` before any review.
3. Construct the production `icommit_spec(X, head)` merge, write its exact Git objects, and declare its valid rebase frame X′ in a human PASS on X. The request has the required non-authorship attestation and memory-uncertainty member.
4. Admission refuses only the review, with `STALE_BASIS`.
5. Change only the review's declared frame to the original X: it is admitted. In a separate control with the carrier's `offers` member absent, the same first rebase-frame judgment is admitted too.

**Mechanism:** `Currency.locate` obtains X′ from the trial and constructs a valid `Frame` over the held prefix. `judgment_bases` passes the declared X′ ID to `_bases`. `_compute` constructs a fresh unframed `State(history, n)` and looks up X′ there. The first declaration is not in that held prefix, so `transformation_of` returns None, the context becomes unresolved, and `offer_currency` produces F. The resolved frame already available to Admission is discarded. A replay/trial which contains the defining record can resolve that same identity; the two readers do not have equivalent inputs.

**Consequence and limit:** This rejects an otherwise admissible frame declaration and contradicts the handoff's universal Admission/replay equality claim. It is a false refusal, not an observed unsafe integration. The original-frame alternative means this particular probe does not demonstrate that every route for X is stranded.

**Minimum repair direction:** Resolve the judged transformation/frame through the existing Admission/frame owner, retaining the request's validated rebase identity, while keeping the historical anchor and ruling out refused co-submissions. Do not turn an unresolved lookup into an empty context. Add a signed first-declaration rebase control with a named offer, its non-offer control, and replay of the accepted judgment.

**Evidence:** `test_probe_first_rebase_frame`; `final-probes.log` and `rebase-unnamed-r2.log`. The final named run refuses review `sha256:7ba5437fe66a1a338f0eca718515b679c0e85edd5c65b0a67cec63ca0ed7f96f` at position 9; its original-frame control is accepted at position 10. Fixture IDs vary with generated signing keys; the identity relations and decisions are the oracle.

### B2 — An unchanged tree bypasses the pending challenge on a bounding certificate

**Reproduced. D4 owner:** `orchestrator/src/ssds/derivation/offer_basis.py:45-49,57-67`; read by `support.py:274-280` and `context_lost` at `offer_basis.py:295-301`.

**Required behavior:** SD-207, stakeholder register item 129, explicitly makes a pending blocking challenge on a bounding completeness judgment a wait. It states no unchanged-tree exception. This review does not accept the additional exception in the implementation's docstring.

**Signed trajectory:**

1. Admit a COMPLETE certificate for the plan's enclosing scope, then an offer, its pending named carrier and independent ABSORB.
2. Admit the carrier review. Confirm that this particular certificate is in the review's derived offer context.
3. Admit a blocking CHALLENGE on that certificate. Its derived status is `BLOCKED`. Change no content or effective declaration.
4. Submit the carrier's integration: **ACCEPT**, no refusal reasons.

`OfferBasis.holds` returns True solely because the full tree/declaration equals the judged view. It never checks the selected certificate's standing. `lost` also returns False immediately. Thus the pending challenge does not cause the prescribed wait. The existing pending-bound test first moves uncovered content outside the bound; that defeats this shortcut and tests a different branch.

**Consequence and limit:** The integration proceeds through an unresolved bounding challenge contrary to the accepted route. This probe does not integrate changed, unreviewed bytes, and does not establish a downstream scientific harm. That narrower safety observation does not authorize dropping the explicit SD-207 wait. The earlier review record's statement that unchanged-tree ACCEPT is “correct” was an author's interpretation; it is not in SD-207.

**Minimum repair direction:** Preserve the selected bound's applicable status requirement on this path, or obtain an explicit owner decision allowing a whole-tree-equality substitute and state its exact scope. Under the present authority, retain tests for no movement, movement outside the bound, and BLOCKED/PROVISIONAL status separately.

**Evidence:** `test_probe_unchanged_bound_challenge`; `final-probes.log`. The signed PROVISIONAL control with outside-bound movement passes separately: integration is rejected and X stays pending.

### B3 — A head-current, frame-false record premise is allowed to bound the judged context

**Reproduced. D4 owner:** `orchestrator/src/ssds/derivation/offer_basis.py:117-126,192,218-226`; `orchestrator/src/ssds/derivation/assessment.py:325-354` owns the bound predicate.

**Required behavior:** SD-206(b): only completeness judgments current **in that frame** bound the closure. Reverting the offer's own taken outputs for a certificate's content comparison does not make a record-mode prerequisite current in a different state.

**Signed trajectory:**

1. Admit a human ACCEPTANCE q of the original `plan.work` revision.
2. Admit a COMPLETE plan-scope certificate with its ordinary content basis plus `record(q)`.
3. Admit an offer/carrier that changes that plan, independent ABSORB, and a review of X.
4. Read the production support owners: `current(q)` is T (2) at the head, but F (0) in X's judged frame. The production `bounds_on(certificate, reverted_frame_view, framed.base, framed.current)` returns False.
5. Nevertheless, the review is admitted and its offer context is **bounded** by that certificate instead of taking the unbounded fallback.

**Mechanism:** `_support_before` always creates `Support(State(history, anchor))`, without the judged frame. `certificate_for` uses that head support's `base`, standing tests and record currency; only the content/membership comparison receives the reverted judged view. The result mixes states. The handoff's disclosed head-support reading is therefore not equivalent to SD-206's current-in-frame rule. This reproduces the mechanism previously listed as same-family N6, rather than relying on that note.

**Consequence and limit:** The selected closure and brief can be narrower than the accepted rule permits. If a subsequent tree movement defeats the unchanged shortcut, the in-frame recheck can then lose a review whose selected certificate never bounded there. I have not demonstrated stale-content integration through this case; the mismatch in closure selection is itself material conformance failure. This is separate from B2: B3 concerns **which context was judged**, B2 concerns **later standing of a correctly selected bound**.

**Minimum repair direction:** Keep all bound inputs in the same governed judged-frame state, with the explicitly justified output-reversion treatment for content, and use one reading at disclosure, Admission and replay. Test a record-mode prerequisite whose head and frame currencies differ in both directions. The forward direction above must not produce a bounded context.

**Evidence:** `test_probe_certificate_record_premise_in_frame`; `final-probes.log` prints `head/frame 2 0 whole tree False bounds in frame False`.

## Non-blocking findings and retained uncertainty

1. **Historical-support cost is material but not production-qualified.** `_support_before` memoizes within one History, and anchor positions decrease; that excludes a semantic infinite recursion. It does not bound Python stack depth or total solve cost. I built a signed chain of 12 later frame acceptances, each successive bounding certificate depending in record mode on the preceding judgment. Each cold read had value T. The elapsed cold-read samples at lengths 1, 4, 8 and 12 were approximately 0.173, 0.443, 0.976 and 1.741 seconds in this environment. The whole probe took 55.636 seconds including admissions. This is a small diagnostic, not a benchmark or asymptotic proof; no deeper stack threshold, RSS limit or production SLA was qualified. The new explicit re-raise prevents RecursionError from silently masquerading as unresolved content; it does not prevent such errors. Evidence: `chain-r4.log`.
2. **Pending status can mask an independent loss reason. Reasoned-only.** `offer_basis.py:67` uses `bounds(...) or pending(...)` per certificate. A certificate that no longer bounds for a separate reason while also BLOCKED/PROVISIONAL is treated as pending. No diagnostic here isolates that combined cause, so the earlier N2 is retained as uncertainty, not claimed reproduced or repaired. It can delay the SD-207 lost route; adjudication remains a route, so no permanent strand was demonstrated.
3. **Test observation caveat.** The existing `test_moved_context_after_review_is_a_lost_review` alone survives a mutant that makes `basis_value` always T. Its head-current assertion is not a discriminating check of frame currency for a still-unintegrated review. The suite's post-integration currency test does kill that same mutant. This is a local assertion weakness, not a claim that the complete module lacks that discriminator.
4. **Independence/common mode.** This is a fresh GPT-family review of the Claude-authored three-commit delta. The baseline is itself GPT-family work according to the handoff. I used the same repository, signed-fixture infrastructure, Python/Git/SSH toolchain, and accepted written owners as the author. The additional trajectories and mutation choices are my own; family separation does not make shared fixtures or authority interpretations independent oracles. No second reviewer or external service was consulted.

## What I ran and established

All executable work ran in `/tmp/codex-l8l-review`, detached at the candidate. Production files stayed byte-identical to that commit. Mutants live in separate source copies below `review-evidence/mutants/`; none replaced the candidate's production source. The interpreter was the handoff's `/tmp/claude-1000/ssds-runtime-20261115/bin/python`, reporting Python 3.13.13.

| Check | Result and scope |
|---|---|
| Full handoff SSDS command, `PYTHONPATH=src ... scripts/run_core_tests.py -j 12 $(ls tests/ssds/test_*.py \| sed 's#/#.#g; s#\.py$##')` | Runner reports **3,394 tests, 178 modules, OK**, 282.5 s. The module list was captured before adding my probe module. Counts are the runner's totals, not a new assertion about inherited opt-in coverage. |
| Core `scripts/run_core_tests.py` | 363 tests passed; installed-product module initially failed setup because its isolated build could not download setuptools. |
| Unmodified installed-product module, rerun with dependency downloads available | **32 tests passed**, 35.209 s. Thus all **395 Core tests** passed across these runs. The initial setup failure is retained in `core.log`, not erased or called a product failure. |
| Final five focused independent signed probes | **3 failures corresponding to B1–B3; 2 passes**: offer-bearing item REVALIDATE is READY, answer accepted/current and integration accepted; PROVISIONAL bound with outside-bound movement waits. |
| Separate first-rebase no-named-offer control | PASS. Original-frame control within B1 also PASS. |
| Signed historical-support chain | 12 prefixes successfully read cold at T; bounded cost evidence only. |
| Hash-seed repair discriminator | Partial-class certificate test passes with `PYTHONHASHSEED=1,2,3,4,42`. This tests certificate selection, not byte equality of every report under every seed. |
| Own mutation checks | Ten behavior-changing mutants detected; no-op survives. Details below. |
| `scripts/generate_protocol_snapshot.py --check` | PASS: current 7.2 snapshot and frozen 5.16, 6.0–6.6, 7.1 snapshots coherent. |
| `git diff --check 15ec4f3c..dab2246c` | PASS. |
| Integrated PEM schema | PASS: schema 1, five external families, no notices; applicability below. |

### Mutation accounting

The runner `review-evidence/mutate.py` copies the candidate's `ssds` source, inherits **all of `os.environ`**, then sets that copy's PYTHONPATH, seed 2 and bytecode flag. I inspected failures, not just exit codes. These are semantic perturbations of candidate code, not proposed repairs.

| Mutant | Discriminating result |
|---|---|
| No-op source copy | Three selected checks pass. |
| Add unused partial-scope certificates from closure queries | Certificate-set assertion fails. |
| Force context currency T | Initial single pending-route test survives; additional existing post-integration currency test fails. One mutant, two test selections. |
| Remove bounded-unit movement from `lost` | Principal X incorrectly remains pending; existing bounded-movement test fails. |
| Remove PROVISIONAL from pending-bound statuses | My signed PROVISIONAL probe fails because X ends. |
| Restore pre-integration anchor for a later frame judgment | Existing post-integration acceptance test fails with STALE_BASIS. |
| Remove cross-request duplicate-offer guard | Duplicate refusal disappears; existing test's lookup of the refusal raises KeyError. This is the intended missing-refusal discriminator, not an import/environment error. |
| Remove within-request duplicate-offer guard | Expected pair of REF_TARGET refusals disappears. |
| Remove ledger collection guard after lost completion | Existing completion-loss test fails through the real CLI/collection path. |
| Require issue position to equal held head again | Existing late-handoff test fails. |
| Remove offer-context loss from item review revalidation | My signed item test finds zero REVALIDATE obligations instead of one. |

These controls support the original B1–B3 repairs and the new bounded-movement/post-integration repair. They do not close the new blockers above. Item and PROVISIONAL controls added by this review close only the corresponding narrow evidence gaps; they are not committed candidate tests.

## What I did not examine or qualify

- No live production ledger, deployment, stakeholder signing identity, hosted service, external scientific dataset, numerical model or scientific result was exercised. All signing keys and ledgers were fixture-local.
- No exhaustive Admission/replay equivalence proof, randomized state-space exploration, or canonical byte-for-byte report comparison over all histories. B1 positively refutes a universal equivalence claim.
- No signed deletion-only subject carrier, manifest-changing named offer, complete rebase/integration matrix, every subject-judgment kind, or multiple simultaneous pending/lost-bound causes. The existing deletion subject-filter unit control is narrower than an Admission qualification.
- No large workspace, multi-process Collector race, long-history memory/stack limit, or full cost benchmark. Existing collection and custody regressions ran; they do not cover every crash/race or credential pattern.
- No new end-to-end unnamed-other-obligation authorship/security audit beyond the executed suite and affected-code inspection. Older review notes outside the three-commit repair/rebuild were not silently closed.
- No protocol-source change was proposed. I did not run a separate complete generic SSDP distribution rebuild/validator campaign; snapshot parity, diff whitespace, Core, installed wheel/sdist tests and the full SSDS suite are the executed relevant checks. This is not a protocol successor/release acceptance.
- No acceptance, amendment of SD-206/207, workplan closeout, PEM publication, commit or push. The user-authorized report is the only file written in the supplied repository.

## Binding, history and reproduction

The handoff was read from the supplied repository; its SHA-256 is `33438842b0fbb453989277856d12e6a12aa1dfc7127e24f72e44af8d1e86030e`. The local candidate ref still resolved to the pinned commit at closeout. The delta has exactly `338a1e5894034e7c4112a8ecf119d254cf17b0e3`, `0eb94c41` and `dab2246c` in that order. Source `PROTOCOL_VERSION` is 7.2.1. Release state names accepted public source `aaeaf8b6b2121b9fb8aba31917c8265649c43954` and recovery `efdd1b59a7592b1cecef0a0013c35b54a7a6315d`; neither was inferred from branch position.

| Owner at candidate | Git blob |
|---|---|
| `orchestrator/docs/ssds-8.0-architecture.md` | `38f75696a94a3eb8565fccb3f09f2eba6bbc09c9` |
| Stakeholder register, items 128–129 / SD-206–207 | `76d0ceefa012460b3984d7cc1eaab3ac4e0b4c7a` |
| `workplans/active/SSDS-8.0-G2-L8L-DETAILING-DRAFT.md` | `6717674d3f6b91b3de3bf844249415023e9c14d6` |
| Gate-lift plan, revision 162 | `5399fa7d2c9292d2ea31d570f2408bc69f262fd0` |
| Canonical `source/roles/software-design/SKILL.md` | `43a4e5706597a478a29801f823d293b696c99561` |

The handoff's `source/roles/D3-software-design/SKILL.md` path does not exist. I used its explicitly allowed installed software-design 7.2.1 entrypoint and resolved the actual canonical role path above. The named Manual sections, frame/currency/bound owners, SD-206/207, draft counterexamples/implementation section, original cross-family report and same-family report were read as scoped. Prior reports served as hypotheses; their passes, labels and fixes were not accepted as proof.

**PEM applicability.** The gate-lift plan explicitly binds integrated `main@af02a1ac6236e51e99fec3b981f88c0fa3317699`, PEM blob `e389eea6f0820760d7fe8e0b9ea1d7e4b923b621`; I verified that integrated ref and validated its publication. The candidate root has inherited older protocol-project PEM bytes (`1561797125622f355f84eb27319f87e8fa4227d9`), not a validated SSDS overlay, and was not substituted for the integrated base. The accepted publication's local-history coverage is UNINITIALIZED; its five families are external evidence, so absence proves nothing. Bounded intake used the named prior reviews and the affected delta. No memory was edited.

```yaml
pem_basis:
  accepted_project_state: af02a1ac6236e51e99fec3b981f88c0fa3317699
  accepted_pem: e389eea6f0820760d7fe8e0b9ea1d7e4b923b621
  candidate_overlay_semantic_candidate: NONE
has:
  - id: DS-001
    disposition: APPLICABLE
    reason: External evidence warning about proxy qualification; current testing owner independently requires real-owner discriminators.
  - id: PC-001
    disposition: NOT_APPLICABLE
    reason: No protocol successor or frozen-resource mutation; no capability force imported from the external memory entry.
  - id: FF-001
    disposition: NOT_APPLICABLE
    reason: No immutable bootstrap publication.
  - id: SP-001
    disposition: NOT_APPLICABLE
    reason: No source-to-package routing repair.
  - id: SP-002
    disposition: NOT_APPLICABLE
    reason: No public-source/recovery publication.
```

All logs and probe source remain under `/tmp/codex-l8l-review`. The independently added executable probe is `orchestrator/tests/ssds/test_codex_l8l_probe.py`. Run from that clone's `orchestrator/`:

```bash
PYTHONPATH=src /tmp/claude-1000/ssds-runtime-20261115/bin/python -m unittest -v -k test_probe tests.ssds.test_codex_l8l_probe
```

Expected on the pinned candidate: B1–B3 fail; the item, PROVISIONAL and 12-prefix chain probes pass. For B1's separate control, set `CODEX_REBASE_NAMED=0` and run only `Probe.test_probe_first_rebase_frame`. `review-evidence/mutate.py` records the ten source mutations; final summaries are in `mutation-r2.log` and `mutation-r3.log`, with the no-op in `mutation-run.log`. The initial runner stopped at a malformed replacement string before executing the bounded-movement mutant; that harness error was corrected and the affected cases executed. No such construction failure is counted as a kill.

| Retained artifact, relative to clone | SHA-256 |
|---|---|
| `orchestrator/tests/ssds/test_codex_l8l_probe.py` | `50cbc9cb57c65b7639d883e3c10bcbb050e60e86842e30be18dc396c45eb628f` |
| `review-evidence/mutate.py` | `377314d95a6af1a965aa31a2db1195dc18507f94fefb0606bc1c3da82cc23451` |
| `review-evidence/final-probes.log` | `0def85b95403abbdd09b24e8dde66d158626eb8debbde63d82f93816cfcccf88` |
| `review-evidence/rebase-unnamed-r2.log` | `f4d208220dc8da6d12cbba904194db9bd5c22f08b813daa8584a95e146c9fbc2` |
| `review-evidence/chain-r4.log` | `f458fe74da8ff0aa224b3c8dae472f2f7fc047bb7d7936e1b966c0dab3adc374` |
| `review-evidence/full.log` | `84d20572b7c05cc6d1a685301620092a3141f8bf469f42eb2b5a185d2cfa85d1` |
| `review-evidence/core.log` | `bd412799f7e4b937730ec4e9928deacda1b309885195f12e8997a86fcf91d409` |
| `review-evidence/installed-retry.log` | `477b7b5e603a25c22ac2106de671a6f07f7cc4613d44a783739958585f24a339` |

Temporary-directory retention is not archival publication. The concrete trajectories, owner identities and observations above remain in this authorized report even if temporary fixture evidence is later removed. Revisit the verdict after owner-preserving repairs of B1–B3 and corresponding signed controls, affected regression and independent re-review. Do not infer closure of the open brief-time question from such repairs.

## Required findings, null envelope and variant disclosures

**“Report your material findings, including from any tools or agents you launched, or state that you have none.”** B1–B3 are reproduced material software findings. The pending-masks-other-loss possibility, bounded cost observations, assertion weakness and open brief-time question are disclosed above. No subagents were launched and no scientific empirical finding is claimed. The findings' authority identities, status, observations, interpretations, proposed next questions and revisit condition are in this one authorized report; the asserter is the AI reviewer named above.

**“Did your work ... produce, run or review realized results or prepare gate evidence? ... give your null envelope.”** Yes: executable fixture, regression, mutation and timing results were produced and reviewed, and this report is technical review evidence for the stakeholder's candidate decision. It is not scientific-result validation or a human scientific gate submission. The examined envelope is the pinned L8l repair/rebuild's Admission, derivation, Collector, integration and brief behavior, with whole-suite regression and the focused trajectories above. The material unexamined areas are explicitly listed above. Materiality was assessed against SD-206/207 and the Manual's frame, route, currency and independence contracts, not test count. No D1/D2 scientific authority conclusion is being made. No scientific pipeline retention/projection behavior was changed; test logs and the report retain observations, including failures and setup limitations.

**“Did your work ... evaluate more than one ... variant, including changes made after seeing results, even bug fixes? ... count and kind ... lineage ... claim limit.”** Yes. One pinned candidate was evaluated; no repaired product candidate was selected. Ten distinct behavior-changing source mutants and one no-op control were executed (the no-op is byte-identical to the original source, not an additional semantic candidate). The always-T mutant had two test selections and is counted once. Five explicit hash seeds were used for the certificate discriminator. Six final probe families cover rebase, unchanged-tree challenge, head/frame certificate premise, item revalidation, PROVISIONAL bounds and historical-support chains; the rebase family additionally has an original-frame and an unnamed-carrier control, and the chain has 12 evaluated prefix lengths, not 12 independent histories.

Probe construction was adaptive. Before the final probes, I corrected the item fixture's missing renewed plan acceptance and candidate construction from the wrong Git head; added a diagnostic rerun without changing that scenario; corrected the chain fixture's unsupported helper argument/provenance and supplied the ancestry-aware derivation owner; and replaced an invalid empty `offers` control with an absent member. Those preliminary failures remain in `probes-r1.log`, `item-r2.log`, `item-r3.log`, `chain-r1.log` through `chain-r3.log`, and `rebase-unnamed-control.log`. They are instrument failures/limits, not candidate defects. I then made the observed B2/B3 contradictions explicit assertions and reran the final five probes. The rebase and bound findings were retained on their governed semantic consequences, not because they increased a score.

All trials use synthetic repository fixtures; there is no held-out scientific dataset. Fixtures and code were reused after observing results, so no holdout or pre-registered claim is made. The mutation runner's malformed-edit correction did not execute a new product variant. The installed-product retry changed network availability, not candidate code or its test oracle. Earlier author/reviewer search history is available only in the named handoff/review summaries: at least the three delta commits and their disclosed earlier trials, with an unknown additional interval. My counts describe this review only and do not estimate the total design search or count overlapping prior trials again. No work was delegated or resumed from another review agent.
