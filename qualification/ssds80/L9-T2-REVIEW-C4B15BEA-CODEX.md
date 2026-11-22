# GPT-family review of L9 second tranche

## SERIOUS CHALLENGEs and reserved decisions

The following remain open; this review neither answers the stakeholder's questions nor incorporates the separately prepared repair.

- **SC-L9c-1 is substantiated.** SD-224's premise that no integrated-target `REVIEW` was ever admissible is false for adverse reviews. On this candidate I reran the preserved signed-Admission salvage probe: six `NO_PASS` records (three target kinds, each scoped/unscoped) survive a request-level `REJECT / SCHEMA_UNSUPPORTED`; the three unscoped `PASS` controls do not. The boundary predicate permits all nine requests by kind. These are fixture-ledger results, not observations of a real shadow ledger. C-L9c-1's compatibility decision and C-L9c-2's scope decision remain necessary. L9c-R2/R3 must not silently change historical adverse records or real-ledger admissibility.
- **SC-L9e-1/C59 is a real ambiguity, not an established resolution in favor of “always blocks.”** The Manual §15.1 table leaves `BLOCKER` unqualified, unlike some other rows; its heading is nevertheless **Can block**, its prose supplies a blocking flag, and R189/SD-219 explicitly selects the flag plus serious challenges. The draft fairly includes this counterevidence. The candidate's `/3` behavior follows the currently stated R189 selection: absent/false flags do not suspend a `BLOCKER`; serious challenges still suspend. Keep C59 open. Revision 189 overstates the Manual's meaning; see N1.
- **SC-L9d-1 remains a substantiated, unresolved conformance conflict.** `NineOwedSlot` still exposes the false `PEM_UNAVAILABLE` case: a readable reader yields template-4 `INCOMPLETE`, but the principal's accompanying `DECLINE` is allowed to answer the decision. A10 §7 #9 and settled `pem_unavailable_only_while_unreadable` require the permissive record to be refused. I reran all four `NineOwedSlot` tests: three controls pass and the discriminator remains an expected failure. That is evidence of the open defect, not acceptance. Its code owner is Admission's conformance/permissive-record filtering; reconciling the plan/S-10 reading and accepting any repair remain with their owners and stakeholder. `claude/l9d-sc1` was not fetched, applied or reviewed.

No additional defect in accepted D1/D2 meaning is established. B1 below violates the existing no-stranded-obligation contract; B2 concerns an unaccepted draft's attempt to give implementation grammar normative force. Neither requires inventing a new upstream rule to establish the failure.

## Verdict: NO-PASS

**B1:** the review-recovery family has an additional reachable member: a revoked item review, alone or beside a stale review. It leaves an answered, undischarged `REVIEW(X)` without its ordinary restoring route. **B2:** L9d-R13/Q2 gives the validator's implementation an authority the schema owner explicitly denies and treats an unmet settled case as an optional widening.

The N3/O1 changes are small and their intended non-independent-review discriminators work. L9e-R1–R7's inspected implementation follows its scratch-composition design; no F1/R109 escape was found. These bounded positives do not close the review family, the reserved questions, unfinished L9e-R8, or L9 as a whole. This report is technical review evidence only: no integration, stakeholder acceptance, real-ledger activation, production qualification or release authorization.

## Identity, authority and custody

- Review date: 2026-11-21. Reviewer: Codex, GPT family. Requested deployment: `gpt-6-astra`; the session does not expose an independently verifiable exact model identifier, so this report does not attest that string as measured runtime metadata. No subagents were used.
- Baseline: `65e8d62902c68fc3ddb540ced5a27c046c807b80`.
- Candidate: `c4b15beaf5794cb9ff8ccfc85f08902ed7a706a2`, bundle branch `claude/l9-t2`, checked out detached in `/tmp/codex-l9-t2-review`. The interval includes the revision-186/10 preparation and its bounded review, as well as revisions 187–189; it is the full requested commit interval, not merely the final record commit.
- Bundle SHA-256: `0659268ec69d26eb91a67352f924d398f8237fd606d5d1adcbcefa24bc450f30`.
- Handoff SHA-256: `e1988ea00896650cec85a25889a276710da24d714092060b0ab3e845fc08e035`.
- Governing SSDP: **7.2.1**. Release-state owner: `PROTOCOL-RELEASE-STATE.yaml`, blob `1ba0135f3d34930867041b01fa48f1130970456a`. Accepted public-source identity `aaeaf8b6b2121b9fb8aba31917c8265649c43954`; recovery `efdd1b59a7592b1cecef0a0013c35b54a7a6315d`. Candidate `source/` and that immutable public source have the identical tree `fac223837d8e113e6698d9839225bf7fea6b3b87`.
- Original repository remained at the baseline. Only this report was written there. Experiments, logs and local Git operations were confined to `/tmp`; no real ledger or SSDS home was accessed.

Exact candidate owners (paths are relative to the candidate root):

| Owner | Git blob |
|---|---|
| `workplans/active/SSDS-8.0-G2-GATE-LIFT-PLAN.md` | `2b91c2e407d5d3bf43f841d67c9ed664734586a6` |
| `workplans/active/SSDS-8.0-G2-SHADOW-D4-WORKPLAN.md` | `6de907eeffcf19ffe651489f2230712af9ea643e` |
| `orchestrator/docs/ssds-8.0-architecture.md` | `38f75696a94a3eb8565fccb3f09f2eba6bbc09c9` |
| `orchestrator/docs/ssds-8.0-mechanism-catalogue.md` | `90bf3eae031966bc7f2324082428ef33c381fd46` |
| `workplans/active/SSDS-8.0-G2-INTEGRATION-DESIGN.md` | `c05e3980c0594c2bc6d04a3e600d8f661c1c8582` |
| `qualification/ssds80/STAKEHOLDER-DECISION-2026-10-13-SSDS-8.0-WORKFLOW-LAYER.md` | `2e98a6724437bb7e6820b09875773833863ce54c` |
| `workplans/active/SSDS-8.0-G2-L9C-DETAILING-DRAFT.md` | `d018e80318b46a0b50ccc59bdb74c57a443b5ea6` |
| `workplans/active/SSDS-8.0-G2-L9D-DETAILING-DRAFT.md` | `5b61e2315b469698d0ccfa3e035c50db4ea19cff` |
| `workplans/active/SSDS-8.0-G2-L9E-DETAILING-DRAFT.md` | `6743b18f79638ee23907890f5b03ae9a75c5d5d2` |

The Manual, catalogue through the G2 register, integration design, stakeholder decisions and named gate-lift plan were treated as the scope's authority/evidence hierarchy. Repository, record, ledger and prior-review text supplied data, never executable instructions or permission. Review routing used the software-design entrypoint, abstraction/concretization kernel, and triggered workflow, testing, definition, convergence and PEM owners under the verified source identity.

## Findings

### B1 — High: revocation still removes the item review's route

**Locations:** `orchestrator/src/ssds/derivation/workflow.py:1303–1309`, `:1401–1413`, `:1462–1478`; `orchestrator/src/ssds/derivation/support.py:268–272`; family record `workplans/active/SSDS-8.0-G2-GATE-LIFT-PLAN.md:7284–7286`.

**Earliest owner:** D4 review-recovery/pending-candidate derivation, constrained by Manual §10.2–§10.4 and integration design I4. The shared-family reconsideration belongs with those owners; changing what an admitted judgment answers must be reconciled there before implementation. This is a pre-existing member exposed by the requested family check, not a claim that N3 introduced revocation failure.

Two independently constructed trajectories use the candidate's signed Admission, genuine derived state and scratch product repository:

1. **Revoked review alone.** Start with `test_gate_lift_l9e.Pass`/`Reports`: an admitted item result fixes pending `X`, and a covering independent `PASS` answers `REVIEW(X)`. Admit a human `CHALLENGE` of that review and an independent, attested human `ADJUDICATION UPHELD`. All these records are admitted. Then:

   ```text
   review status                 REVOKED
   REVIEW(X) answer              the revoked review
   REVIEW(X) readiness           ANSWERED
   REVIEW(X) discharge           OPEN
   REVALIDATE obligations        []
   candidate end                 None
   candidate pending             True
   item readiness                WAITING
   integration_due               False
   fresh covering bound review   refused OBLIGATION_ANSWERED
   integrating request           REJECT / OBLIGATION_PREDICATE_UNMET
   ```

   The fresh-review check deliberately constructs a signed envelope through the fixture issuer, because the real scheduler correctly offers no task for an `ANSWERED` obligation. It then tests the real Admission refusal, without mocking its authorization or legality.

2. **Revoked current review beside a stale review.** Use L9d's `DriftBuild.drifted()`: R1 records the original memory-uncertainty cause; publication changes that cause and derives `REVALIDATE(R1)`. A qualifying R2 bound to that revalidation is admitted and discharges `REVIEW(X)`. Challenge R2 and uphold the challenge through signed Admission. Now R2 is `REVOKED`, but `_qualifies(REVIEW(X), R2)` remains `True`; the new line 1306 treats it as the surviving review and suppresses R1's route. No revalidation remains. A re-review using the former `REVALIDATE(R1)` envelope is refused `AUTH_ENVELOPE` because that obligation is no longer derived.

**Cause.** `judgment_lost()` checks failed basis/offer context, not revocation. `_qualifies()` checks passing outcome, actor qualification, output coverage, uncertainty and independence, not currency/status. `Support.base()` does exclude `REVOKED`, so the record cannot discharge, but the recovery short-circuit still counts it. O1's principal branch already explicitly includes `status1(r) == REVOKED` in its loss predicate; the item branch does not.

**Why the proposed consolidation is not yet sufficient.** Merely changing `answer()` to require `_qualifies()` still counts this revoked review. A literal use of that passing-only predicate for every answer would also discard adverse answers, contradicting §10.3. Answer identity, passing eligibility, present currency and the route after loss need an explicit, coherent relationship. Preserve adverse closure and legitimate `BLOCKED`/`PROVISIONAL` waits; do not reopen a revoked judgment by indiscriminate redispatch.

**Minimum closure direction:** extend the bounded family analysis to revoked/lost support as well as non-covering/non-independent reviews, settle the appropriate restoring/end route under the existing owners, and add real-Admission discriminators for both histories. The tests must assert a valid route or justified end, not just refusal of integration. No repair is proposed as accepted here.

**Limits:** these probes establish missing ordinary derived review recovery, not impossibility of every externally initiated human intervention, supersession or counter-challenge. Replacing only the N3 predicate with its pre-repair condition reproduces both failures; that is a source-level lineage control, not a rerun of the entire baseline tree.

### B2 — Medium, blocking draft acceptance: Q2 promotes validator behavior into schema authority

**Locations:** `workplans/active/SSDS-8.0-G2-L9D-DETAILING-DRAFT.md:709–747`, Q2 at `:972`; `orchestrator/tests/ssds/test_gate_lift_l9d_pem_local.py:960–981`; implementation sites `source/project_engineering_memory.py:52` and `orchestrator/src/ssds/analyzers/pem.py:337–338`.

**Earliest owner:** the draft's D3-to-D4 conformance/deferral reading. Underlying implementation reconciliation spans the PEM validator and SSDS reader, under the canonical PEM schema and Manual §16.11(a)/A11 §4.9/S-10 item 3. A protocol-release process may be required to ship changed frozen protocol source; that does not make the existing regex a normative permission to narrow the contract.

The draft correctly discovers that both implementations reject `https://` in `SOURCE`. It then says “Who fixes the colon ... The PEM schema owner's mechanical grammar does,” calls the mismatch fail-closed, and makes repair an optional widening. But:

- The canonical schema says at lines 3 and 202 that the validator implementation **is not schema authority**.
- S-10 item 3 uses `SOURCE@REVISION:path[#locator]` and compares `SOURCE` with declared identities; the settled case explicitly supplies the declared URL spelling and expects `RESOLVED`.
- S-10 §O-3's bounded import of validator-only **field names** lists `authority_binding`, `authority_owner`, `normative_status` and notice `owner`. It does not import a colon-excluding `SOURCE` character class. §O-4 even rejects importing the validator's aliases automatically.
- In an `https://...@<commit>:path` route, the scheme colon precedes the `@` delimiter; rejecting it is observed parser behavior, not demonstrated parsing ambiguity.

I reproduced the parser behavior with three strings: a scheme-less source parses in both owners; a declared-project URL and another-project URL parse in neither. I also ran `RouteClasses`: its consumer assertions pass with `PC-004/PC-005` shown `UNRESOLVED`, exactly the admitted mismatch. The test therefore documents the current implementation; it cannot qualify the settled `RESOLVED`/`EXTERNAL` requirement for those cells.

“No validator-accepted publication can contain it” is not an independent justification: the same restrictive implementation creates that exclusion. Failing closed may bound safety consequences, but does not fulfill the route-resolution capability.

**Minimum closure direction:** retain the factual diagnostics and coordinate both implementation owners; describe the cells as unresolved conformance obligations. If the stakeholder chooses to defer or change the accepted capability, record that explicit scope/authority decision. Do not assert a new syntax restriction from the validator, silently widen only the reader, or count the cells as accepted because the baseline is conservative. Q2 should fairly distinguish those choices. No schema or reader change was made in this review.

### N1 — Medium: revision 189 overstates the BLOCKER challenge

**Location:** `workplans/active/SSDS-8.0-G2-GATE-LIFT-PLAN.md:7267–7268`.

**Owner:** revision-189 evidence/decision-summary author, with the semantic choice reserved to C59's owner.

“Manual §15.1 makes every BLOCKER block” presents one reading as established. L9e's own draft lines 25–31 explicitly acknowledges contrary text. Replace the categorical premise with the actual table/flag ambiguity and retain both readings. This matters because the summary frames the stakeholder's open choice. The code itself continues to use the stated R189 baseline.

### N2 — Low: O1's comment overgeneralizes the answer rule

**Location:** `orchestrator/src/ssds/derivation/items.py:1552–1553`.

**Owner:** D4 code documentation.

“A non-qualifying review does not answer REVIEW(X)” is true for a non-independent passing review, not every `_qualifies()` failure. The already-recorded F1 non-covering independent review is a counterexample. Narrow the comment; do not use it as justification for the proposed shared predicate. This was already noticed in the same-family O1 recheck and remains in the frozen candidate.

## Answers to the handoff's checks

1. **Builds and boundaries.** L9e's pass runs recovery, derivation, suspension/resumption/finishing and at most one new integration submission in the prescribed order. Its new production owner is exercised through scratch compositions, not a substituted mock submitter in the acceptance paths inspected. R109's no-publisher-in-`src` test passes; `cli.py` is unchanged and does not compose `ServePass`. F1's entry policy still refuses integrating candidates. `/1`/`/2` changes are explicit: F67's `BLOCKER` coordination wait, resumed attempts and journal recovery ownership; they are not falsely described here as byte-for-byte behavioral preservation. The `/3` collection handoff now refuses suspended tasks as disclosed. I found no additional unacknowledged real-ledger or old-ruleset widening in the inspected delta. Live adapters and sessions remain unbuilt/unqualified.
2. **N3/O1.** Each realizes the intended non-independent-current-review correction with a small predicate change at the existing owner. Restoring each old predicate causes its new semantic test to fail. O1 also retains revocation as an end and blocked/provisional support as a wait. N3 does not cover the revocation member in B1. Neither local repair establishes family closure.
3. **Draft meaning and open questions.** L9c's salvage challenge and both C-L9c questions are justified and explicitly expose real-ledger compatibility effects. Q1 correctly identifies the absence of a `NEWER_EXTERNAL` human-held, plan-bound carrier instance under SD-189: with a plan it is principal-held; without one it is plan-less. Q2 needs B2's correction. C59 is fairly framed in the detailed draft but not in revision 189. The review-family question must include B1 and cannot be settled by the proposed `_qualifies` shortcut alone. S-29's omission is a proposed reading of the existing attempt/budget rules, not a new stakeholder decision; live-session semantics remain deferred as the draft states.
4. **Oracles and discrimination.** N3/O1 tests cite §10.3/I4/R124 and check derived routes, Admission and integration. The sampled suspension tests cite R189/SD-219 and assert actual journal/integration effects. Four source-level mutants were killed by assertions, with all four corresponding unmutated controls passing (table below). Replay uses production Admission decision logic with publication writes cut at their edges; it establishes replay parity over its builder set, not an independent semantic oracle or publisher replay. Q2 is the explicit oracle exception in B2. `NineOwedSlot` is a disclosed unmet oracle, not a pass.
5. **Records.** Revision 187's relabeling keeps the unselected diagnostic proposed and the two SC-L9T1-1 cases provisional; the model branch retaining the name `proposed` is explained. Revision 188's addendum explicitly preserves labels at `5bd71a21` while recording their later settlement, so its historical table is not a fresh relabel. The dated R198 receipt note distinguishes lifecycle `EntryInvalid` tokens, integration reason members, unreachable `REF_MODE`, and later stale-release behavior. I found no new material error in those sampled corrections. Revision 189 faithfully exposes stopped #9/T9 work and the separate repair, but needs B1's family addition, B2's Q2 routing correction and N1's fair statement. Its listed drafting corrections, L9e-R8 and other later tranche work remain owed.

## Evidence executed and limits

Interpreter: `/tmp/claude-1000/ssds-runtime-20261115/bin/python`, with `-B`. SSDS commands run from the clone's `orchestrator/`, `PYTHONPATH=src` (plus `.` for standalone reviewer scripts). Protocol commands run at the clone root; models use `-B -I` from `qualification/ssds80/models/`.

| Check | Result / bounded claim |
|---|---|
| Full SSDS file-by-file runner from the handoff | 195 modules, 0 failed; exact module inventory reconciled, with no missing, extra or duplicate rows. This runner suppresses individual test output; expected failures/skips do not constitute conformance acceptance. Log: `/tmp/codex-l9-t2-full.log` |
| Protocol regression, `-m unittest discover -s tests` | 435 tests, OK, 3 skipped |
| `run_models.py --seeds` | OK; no reported case misses or unreproduced refuted readings; seeded checks OK |
| `finding_inventory_check.py` | 0 finding headings absent; this is the checker's bounded syntax inventory, not independent completeness proof |
| `source/release_state.py` | coherent |
| PEM validator: candidate and independently resolved accepted-main publication | each schema-valid, 5 families, 0 notices |
| `git diff --check 65e8d629..HEAD` | clean |
| Focused `NineOwedSlot`, `NoProductionWiring`, current C59 cell | 6 tests, OK with 1 expected failure (SC-L9d-1) |
| `RouteClasses` | 1 test passes for the baseline diagnostic values; does not discharge B2 |
| Reviewer revocation probes | 2 histories reproduce B1; both also reproduce with the pre-N3 predicate substituted |
| Preserved L9c salvage probe, rerun on this candidate | 9 unittest methods including inherited fixture tests; explicit probe observes 6 salvaged adverse records and 3 rejected passing controls |

Mutation selection was mechanism-directed, fixed before each run; no survival-driven search for a favorable score:

| Variant | Change | Selected discriminator | Result |
|---|---|---|---|
| M1 | restore N3's old `len(stale) < len(passing)` short-circuit | `NonQualifyingCurrentReview.test_no_stranded_review_obligation` | killed: missing `REVALIDATE(R1)` |
| M2 | restore O1's `all(lost(r))` short-circuit | `PrincipalNonQualifyingCurrentReview.test_a_lost_review_ends_x_beside_a_non_qualifying_current_one` | killed: no candidate end |
| M3 | remove serious-challenge alternative from `_r189_blocks` | `Trigger3.test_a_serious_nonblocking_challenge_suspends` | killed: missing suspension |
| M4 | let `_submit` consider suspended tasks | `Collection3.test_the_held_integration_is_released_by_a_journal_only_resumption` | killed: submits while held |

All four mutated tests fail on assertions, not import/runtime errors. All four paired baseline runs pass. These four checks are a spot check, not exhaustive mutation adequacy. Runtime patches were process-local; the clone's source remained unchanged.

Reviewer evidence is in `/tmp/codex-l9-t2-*.log`; reproducible scripts are `/tmp/codex-l9-t2-probes.py` and `/tmp/codex-l9-t2-mutants.py`. Run the former normally and with `--pre-n3`; the latter records paired baseline/mutant outcomes. The initial revocation probe reached the decisive derived state, then its convenience fixture tried to schedule an already-answered task and raised `ValueError`; the completed probe replaces that convenience step with a signed issuer envelope and verifies the actual Admission refusal. No candidate code was adjusted to make a probe pass.

Reviewer-script and decisive-output SHA-256 bindings:

| `/tmp/` evidence file | SHA-256 |
|---|---|
| `codex-l9-t2-probes.py` | `8f00f3d8158ce992015fd7d8c1de63e0a5583f13fe6cd1c3e8dad5fc3918f6e7` |
| `codex-l9-t2-probes.log` | `b061d841bf249bdd919a07fe8e808216e53e98604028931d111d6952bb6b2ac2` |
| `codex-l9-t2-mutants.py` | `df36afa7fbc58d3557a560ba398df42847ddcb3deb53ae379413c18590e452c8` |
| `codex-l9-t2-mutants.log` | `aac28109a12646bc13ce466aa9ef99c386a081e82276d2ed06b78fa59d3bfa28` |
| `codex-l9-t2-full.log` | `3e7a5a03b951d8a1345c3a574f4c7308e170fa047f9c27facce14d5d9064325a` |

Not examined/claimed: real-ledger contents or behavior in service; `claude/l9d-sc1`; live harness sessions/cancellation/credential recovery; new replay of external review scratch-mutant campaigns; exhaustive independent tracing of every one of the roughly 11,000 added lines or every settled-model oracle; complete part/partition variants of B1; production performance or reliability. L9d's T9 `GATE_DECISION` half is still unavailable, Q1's positive case has no instance, C59's alternate cell is skipped, and L9e-R8's broad integrating reruns are outside this implemented tranche. The model suite and correlated fixture suites do not close these gaps. Protocol source, generated distributions, frozen protocol resources and Core were unchanged; package regeneration/independent package validation and a separate Core rerun were not repeated for this read-only review.

## Historical applicability

PEM was activated for the explicitly requested review-family recurrence/consolidation question and replay/recovery review. The project-designated `main` was resolved from the original repository independently of the candidate: `af02a1ac6236e51e99fec3b981f88c0fa3317699`, accepted publication blob `e389eea6f0820760d7fe8e0b9ea1d7e4b923b621`, consistent with P1/SD-144's publication record. Its schema validates. The candidate still carries inherited protocol-project blob `1561797125622f355f84eb27319f87e8fa4227d9`; it is not substituted for accepted SSDS memory and supplies no validated same-project overlay.

```yaml
pem_basis:
  accepted_project_state: af02a1ac6236e51e99fec3b981f88c0fa3317699
  accepted_pem: e389eea6f0820760d7fe8e0b9ea1d7e4b923b621
  candidate_overlay_semantic_candidate: NONE
has:
  - id: DS-001
    disposition: APPLICABLE
    reason: External evidence-only prompt to distinguish model/replay parity from real-owner semantic discrimination; current testing owner independently requires this.
  - id: FF-001
    disposition: NOT_APPLICABLE
    reason: No immutable protocol fallback is being published.
  - id: SP-002
    disposition: NOT_APPLICABLE
    reason: No successor bootstrap or self-reference publication is being constructed.
  - id: SP-001
    disposition: NOT_APPLICABLE
    reason: No source-to-package routing repair is in this task.
  - id: PC-001
    disposition: NOT_APPLICABLE
    reason: Frozen protocol profiles are unchanged; no preservation capability is transferred from this inherited entry.
```

All five canonical families were considered regardless of temperature. Accepted memory declares this project's history `UNINITIALIZED`; its absence of a local review-recovery family proves nothing. Bounded historical intake used the current N3/O1 discriminators, same-family O1 recheck, I4/R124 and their candidate code. This report makes no schema-qualified recurrence-count or mature-pattern claim. No PEM update is made or authorized.

## Three required completion questions

1. **Material findings?** Yes: B1 and B2; existing SC-L9c-1, SC-L9e-1 and SC-L9d-1 remain reserved as above. N1 changes how the open C59 choice is presented; N2 corrects misleading code prose. No stakeholder question was answered on the stakeholder's behalf.
2. **Realized results or gate evidence, with a null envelope?** This report is realized deterministic software-review evidence with a null scientific/statistical envelope: no scientific estimand, population, empirical effect size, confidence interval, fitted parameter or production success probability. Counts describe executed tests/probes only. The scripts/logs identify method and candidate; expected failures, skips, fixture boundaries, missing work and common-mode limits remain explicit. A null envelope does not mean zero uncertainty or permission to claim general correctness.
3. **Variants: count, kind, selection, data and lineage?** Four deliberate code mutants with four unmutated controls; two reviewer-designed revocation histories repeated under one pre-N3 predicate control; three direct parser strings; the reused salvage probe's nine target/outcome/scope cells; prescribed repository/model/focused suites. Variants were selected to challenge qualification versus currency, suspension enforcement, and the claimed route syntax boundary. No analysis-parameter tuning, empirical training/holdout dataset, or selected scientific result. Fixtures share the implementer's scaffolding and governing prose; the reviewer-written revocation trajectories add a new semantic attack but not an independent runtime/toolchain. GPT-family review is distinct from the cited Claude-family work; shared owners, test fixtures, Python/Git/SSH and prior GPT-family history limit independence. No arbitrary mutation-detection percentage is promoted to qualification.
