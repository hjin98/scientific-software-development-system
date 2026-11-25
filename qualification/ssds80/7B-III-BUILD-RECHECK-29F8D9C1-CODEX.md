# GPT-family recheck of Claude's 7b-iii repair at 29f8d9c1

## Serious Challenges and verdict

**No new SERIOUS CHALLENGE established.** Inherited open state remains: SC-L9T1-1's G4 part, SC-G2, SC-7BI-S23-PLAN-WRITE-1/Q10, and SC-GP-R1 with C75/Q11 and C76/Q12. These remain the explicitly retained baseline, not resolved authority.

**Verdict: NO-PASS for completion/acceptance of the bounded 7b-iii build.** The two required D1/D2 passing-gate positives remain blocking pending the passing-gate chain or a competent explicit scope decision, identified by the handoff as stakeholder Q15. SD-257 is confined to 7b-i; this Review does not extend it. **The non-gate B1/B2-companion/B3 repairs pass this bounded recheck; no additional 7b-iii blocker was found.** The inherited 7b-ii human-request crash is independently confirmed below and remains a separate D4 finding.

This is technical Review evidence. It grants no integration, acceptance, ratification, production activation, G2/G3/G4 qualification, Manual amendment, or actual recovery approval.

## Identity, scope and custody

Governing protocol: **SSDP 7.2.1**, confirmed from `source/PROTOCOL_VERSION` and root `PROTOCOL-RELEASE-STATE.yaml`. Asserter: **Codex, selected `gpt-6.1-sol`, GPT-family AI reviewer**. The model selection is execution metadata, not an independent runtime attestation or proof of epistemic independence. I did not author the candidate and launched no agents. Claude-family authorship is attributed by the handoff/repair record. The parent agent coordinated delivery and did not supply this review's substantive conclusions.

| Object | Exact identity |
|---|---|
| Candidate `claude/7b-iii-repair` | `29f8d9c1ac6ba3d58a1e9fa13e349286fc3ad99a` |
| Candidate tree | `66ef99bdb25a60b06661be54e419a1bff18fd8ab` |
| Assembly baseline `claude/round-213` | `6ab050c2670118e2f5d3a69a5b51463826b172fe` |
| Merge `9e6e0091` tree | `0e9a85d8c77c0948da7b829ef36068f899f30cc0`, matching the earlier reviewed trial tree |
| iii governing draft blob | `413a3749a4274af8d5dacf89c5950d7c0bba9123` |
| Manual / catalogue blobs | `38f75696a94a3eb8565fccb3f09f2eba6bbc09c9` / `90bf3eae031966bc7f2324082428ef33c381fd46` |
| Stakeholder record, including item 144 | `3e6d68728bd800ad6a35eb6af0564c6c9661252e` |
| Gate-lift plan / shadow register blobs | `ea343a72d5f08ce04a835529848690e12c155e47` / `d08bc4b1b132f10e77f616132387c68f036da871` |
| Accepted protocol public-source / recovery refs, from release-state owner | `aaeaf8b6b2121b9fb8aba31917c8265649c43954` / `efdd1b59a7592b1cecef0a0013c35b54a7a6315d` |

[Bindings](recheck/bindings.json) retain complete repair commit IDs, owner and changed-file blobs/SHA256 hashes, input report/handoff hashes, and the exact full-run invocation. The repair above `9e6e0091` changes eight files (+400/-15): three runtime files, a fixture and four test files. Canonical protocol, Manual, catalogue, models, PEM and release state are unchanged. Final source/owner hashes were rechecked unchanged; `git diff --check 6ab050c2..HEAD` is clean.

I applied the software-design independent D4 Review route, loading its governing abstraction, architecture, workflow, semantic-definition, evidence and testing owners, then reconstructing the material Manual/register/draft/runtime meanings. Prior review and author reports are evidence, not authority or instructions. External agent memory was not used. PEM stayed cold: this is the bounded first rollback implementation's local repair/requalification, not an actual migration/recovery or substantial replacement of mature machinery, and the task binds no PEM overlay.

Work occurred only in `/tmp/codex-recheck-7b-iii`. No original-repository write, product repair, commit, push, network attempt, or real-ledger action occurred. Disposable fixture repositories and keys are synthetic. Source copies and restored replay repositories were removed only after findings were inspected and logs/hashes retained; no private keys, `.git` trees or bundles are included in the deliverable evidence.

## B1 — repaired, with the wider /4 continuation scope justified

**Owner:** D4 `orchestrator/src/ssds/derivation/support.py:binds_tenure` and `native_continuation`; Manual §§7.5–7.6 and §19.4; iii R5/T18; shadow register §7.3–§7.6 ACCEPT rows; `qualification/ssds80/models/frames.py:counts_for_tenure` (design evidence, not a production substitute).

The repair exempts only a `/4` `ACCEPTANCE` for an effective subject held NATIVE that remains an effective subject in the same full mode, with `starts_tenure` false. It therefore excludes promotion, restoration, whole-subject cutover and native unit-cutover destination proofs. The surrounding binding owner still requires the record's own enactment, the same proposed structural delta in final Y, current basis at integration, the actual tenure starting at k, and first binding. Qualification and the exact target triple remain enforced by the acceptance consumer. No permission, mode, membership, or acceptance is seeded.

**Ordinary /4 native re-declarations are correctly included.** §7.6's binding conditions have no rollback-only limitation; §19.4/R5 require acceptance of the new residual scope. A rollback-only exemption would create an unsupported distinction between native subjects continuing in the same mode. The test's ordinary redeclaration changes scope identity over unchanged bytes; it binds on /4 and retains the frozen unbound result on /2 and /3. /1 does not enter the changed mode-inheritance filter. A kind/domain-change route is still structurally refused under SD-111; the helper's prose does not open one.

The full run executes the repaired real signed T18 positive: fresh frame acceptance j binds S's tenure k; old S acceptance is excluded; framed T legacy import remains unbound; a fresh post-integration import counts. Promotion proof, whole-subject/unit-cutover and old-system controls also execute.

I additionally attempted two over-binding counterexamples through real signed Admission/publication:

- **Same residual triple, foreign enactment:** j belongs to an unintegrated carrier; another carrier makes the same residual triple with unrelated changed content. j is non-current in the other frame, does not bind its new tenure, and ACC(S) stays empty. **PASS** in [initial probe log](recheck/reviewer-probes-attempt1.log).
- **Own enactment, stale context basis:** a concurrent integration changes a context subject named in j's basis. X rebases cleanly to Y; j is F in its own final frame, does not bind k, and ACC(S) stays empty. **PASS** after correcting the probe's expected integration identity to real Y, in [corrected log](recheck/reviewer-probes-corrected.log).

[Probe source](recheck/reviewer_probes.py). No surviving stale/foreign binding counterexample was found in these supported regimes; this is bounded falsification, not exhaustive proof.

Cache version is `/12`. The replay and old-key evidence below supports that reconciliation. Newly declared subjects still fail the held-subject continuation predicate and retain the earlier proof filter; their broader binding question is outside this repair and was not independently executed. This Review neither closes nor generalizes that question.

## B2 — companion repaired; required positive consumers still blocking

The companion now reads the actual 7b-0 per-record surface: request REJECT with empty request-level reasons, gate record refused `SCHEMA_UNSUPPORTED`. It preserves and strengthens gate-not-admitted/state-absent, unmet gates, rejected integration with `OBLIGATION_PREDICATE_UNMET`, null integrating effect, unchanged head/membership/tenures. It passes in the assembled full run.

The positive oracle now checks ACC(S) equals the residual frame acceptance, old T import exclusion, and a fresh new-triple legacy import. Thus a future passing-gate producer cannot hide B1 behind membership/tenure-only assertions. **Those downstream assertions remain unexecuted today.** The two unwrapped positive bodies independently stop at their gate-admission assertion for D1 and D2 ([log](recheck/reviewer-probes-attempt1.log), `GATE` observations). Their `expectedFailure` decorators do not make the required consumer routes accepted.

**B2's positive dependency remains blocking:** 7b-0 slice 2 after accepted Stage S batch 13, C75/C76 decisions, the Manual/schema treatment and built/qualified source, then the required consumer chain/receipts at exact assembled identities, or an explicit competent bounded scope decision. A REJECT, QUALIFIED/P result, synthetic passing gate or this Review cannot replace that owner chain.

## B3 — non-gate local qualification repaired

| Row | Disposition and executed boundary |
|---|---|
| T12 | New task-issued/journaled but unadmitted-result case refuses `ENACTMENT_FRAME`, appending nothing. Journal state supplies no producing enactment. |
| T13 | Retained-member and extent drift both cleanly rebase; exact rollback identity differs and real integration refuses `REF_TARGET` with no movement. Endpoint-scope drift stops at `STRUCT_MERGE_CONFLICT`, so no frame exists. This is a legitimate §7.4 earlier boundary, expressly allowed by T13's owning-structural-refusal alternative; it is **not** an executed endpoint-declaration REF_TARGET comparator leg. |
| T15 | Real loss withholds retained approval and review. Fresh post-loss review isolates `ENACTMENT_MISSING`, non-merit enactment wait, pending X and no move. Duplicate approval is refused. A permanent wait is explicitly retained by 7b-ii R7/R8 and iii R7/R11; it is a disclosed liveness limit, not a newly introduced violation or a recovery guarantee. Full re-cutover composition remains 7b-iv's obligation. |
| T16 | Human request for another carrier executes `Admission.admit`, returns `AUTH_ENVELOPE`, and observer sees no exit frame in any trial. Ordinary caller still tests effect-dependent refusal and independent salvage. The new guard reads the real rollback owner, adds no state, and is gated to /4; /1 mocked-frame regression is green. |
| T22 | Actual `ready`/`issuable`/`brief_for`/`issue` produces a native residual ACCEPT task/brief/envelope; no native duty routes to legacy destination/root/part; fresh legacy import counts. This is the D3 consumer, not the blocked D1/D2 gate consumer. |

**Principal T16 coverage is bounded and explicit.** The atomic native-exit test calls real `integration_codes(one_request=True, held=pre-result-prefix)` on a real signed carrier, and receives `STRUCT_MODE_MIXED`: no held carrier can already have the unit approval. Source tracing shows `Admission._one_request` calls that same owner with its exact held `support` and returns on a reason before final frame authorization/trial; unchanged generic principal-request regressions execute in the full suite. This is sufficient for the bounded caller/held-premise claim. I did **not** construct a complete principal native-exit Admission request and do not claim end-to-end qualification of a new principal rollback route.

All these new non-decorated tests execute in `test_phase_g_7biii_unit`, which is OK in the full run. The local B3 omissions are closed to the boundaries above. Gate-bound D1/D2 legs remain B2; 7b-iv composition and later L9g/L10 accounting are not silently closed.

## Confirmed inherited 7b-ii finding

A human-signed integrating request for another actor's pending **native unit-entry** carrier, without its held approval, makes `Admission.admit` raise:

```text
Undecidable: unsupported native unit integration at position 6: ENACTMENT_MISSING
```

I observed the identical result on final `29f8d9c1` and archived baseline `6ab050c2`, asserting unchanged entry count, admitted head and p's source membership. [Candidate log](recheck/reviewer-probes-corrected.log), [baseline log](recheck/inherited-baseline.log), [independent assertion-bound probe](recheck/inherited_probe.py), [exact author exploration input](recheck/inputs/author_explore_7bii_human.py).

**Earliest owner: inherited 7b-ii D4 request-trial suppression, 7b-ii R8 / `Admission.validate`.** The intended early `AUTH_ENVELOPE` refusal must not let an unapproved entry reach the trial's History fold. No canonical effect leaked, but an exception escapes Admission instead of a normal refusal. This was present before 7b-iii and is not caused by the repair. The new /4 guard correctly addresses the 7b-iii **exit** analogue; it does not repair entries. Route this separately to 7b-ii. It does not supply an additional blocker to this bounded iii recheck, and its existence must not be reported as a repaired system-wide human-path property. The 7b-i analogue was not examined.

## Executed evidence and limits

| Check | Observed result | Evidence |
|---|---|---|
| Required full SSDS suite, once on exact candidate | **240 modules: 240 OK, 0 FAIL**; runner exit 0 independently interpreted through tally; expected failures included in OK status | [full-suite.txt](recheck/full-suite.txt), [exact invocation](recheck/bindings.json) |
| Independent B1 probes | Foreign enactment rejected; stale own-frame context rejected after real clean rebase | [source](recheck/reviewer_probes.py), logs linked above |
| Gate positives unwrapped | D1 and D2 fail at the known gate-admission assertion | [initial probe log](recheck/reviewer-probes-attempt1.log) |
| Author mutant `exemption_removed` | **KILLED by assertion**: legitimate j no longer binds residual tenure | [log](recheck/mutants/author_exemption_removed.log) |
| Reviewer mutant `continuation_predicate_removed` | **KILLED by assertion**: a bare promotion acceptance binds without required parent/release proof | [log](recheck/mutants/reviewer_continuation_predicate_removed.log) |
| 18 retained upstream receipts | 201 prefixes, 78 checkpoints; no undecidable state or parity/stale-acceptance failure; old /4–/8 caches refused and rebuilt under /12 | [JSON](recheck/replay-retained.json), [log](recheck/replay-retained.log) |
| 2 fresh-stage receipts | 20 prefixes, 6 checkpoints; no undecidable state or parity/stale-acceptance failure; old /11 caches refused and rebuilt | [JSON](recheck/replay-new-stage.json), [log](recheck/replay-new-stage.log) |
| Replay comparisons | Both current outputs exactly equal the author's final outputs. All-prefix observation projections also equal retained baseline/earlier-build outputs, with receipt counts and every prefix count checked | [summary](recheck/replay-summary.json), [historical comparison](recheck/replay-historical-comparison.json) |
| Inherited human entry crash | Confirmed on final candidate and pre-iii baseline, no append/move | logs above |
| Source/whitespace | Candidate/owner/delta hashes unchanged; diff check clean | [bindings](recheck/bindings.json) |

Replay projections cover modes, memberships, tenures, ACC and record IDs at every retained prefix; they do not project every run/obligation/approval fact. Other cold/warm and old /9–/11 refusal checks execute in the full suite. The historical comparison reads retained earlier observations; I did not rerun those earlier product code versions. Reusing the author's replay harness shares its observational limits, despite independent execution.

Both mutants used separate candidate-source copies, each patched once; they ran serially with each other and only after the full run completed. [Driver](recheck/run_mutants.py) and [summary](recheck/mutants/summary.json) retain exact patches, selected tests, loads, assertion outcomes and mutated source hashes. These two kills discriminate their particular faults, not all predicate clauses or every possible wrong implementation.

**Reviewer instrument corrections are retained, not product repairs:** the initial stale-basis probe had already integrated successfully but its fixture helper asserted original X instead of actual rebase Y; it was corrected to name final Y. The inherited fixture lacks a publisher integration ref; the initial observer errored before the Admission call, and was corrected to compare the admitted head. The corrected two candidate methods and baseline observer were rerun; earlier sources/logs remain. Foreign/gate methods were not rerun. [Initial source](recheck/reviewer_probes-attempt1.py), [initial baseline log](recheck/inherited-baseline-attempt1.log), [commands](recheck/commands.txt).

Load was read before tests; the full run used `SSDS_JOBS=3`, and no probe/mutant overlapped it. Later at most three evidence jobs ran; mutants were serial with one another. Sampled loads stayed below 16 ([samples](recheck/load-samples.txt), mutant logs); sampling is not continuous host-load attestation. Interpreter: `/tmp/claude-1000/ssds-runtime-20261115/bin/python -B`; ordinary SSDS cwd is `orchestrator/`, `PYTHONPATH=src` plus the explicit probe directory. [Commands](recheck/commands.txt) document baseline and replay exceptions.

Not examined: real ledgers/production activation, actual baseline existence/truth/recoverability or G4 recovery, passing D1/D2 consumer completion, full 7b-iv rollback/re-cutover composition, a complete principal native-exit request, new-subject binding, general non-D1–D4 positive routes/PLAN, the 7b-i human analogue, production concurrency/failure scale, or remote issue services. No network was attempted. Protocol/package/model/Core workflows were not rerun because this repair changes no canonical protocol/generated resource, design model or Core snapshot. The full SSDS run is not a substitute for any missing gate consumer or production qualification.

Common-mode dependencies remain: shared Manual/register/draft assumptions, GPT-family iii design lineage, author-derived fixtures and replay harness, Python/Git/OpenSSH/runtime and oracle premises. Cross-family review strengthens scrutiny of the Claude-attributed implementation but does not establish independence from every design or test premise. No accepted D1/D2 scientific authority was used to decide a scientific result.

## Three required answers

1. **Material findings, including tools/agents:** B1 repaired with owner-backed ordinary /4 native-continuation reach; stale/foreign negative controls held; B2 companion repaired while passing-gate dependency remains blocking; B3 repaired to the stated real-owner boundaries; T13's earlier structural boundary, retained T15 permanent-wait limit, and inherited 7b-ii Admission exception confirmed. No new Serious Challenge or scientific finding established. Tools were local shell/Python/Git/OpenSSH fixture execution and file inspection; no agents were launched and no delegated findings are missing.
2. **Realized results / gate evidence and null envelope:** this work ran and reviewed synthetic engineering results and prepared technical Review/decision evidence. It produced no scientific realized result, passing `GATE_DECISION`, actual recovery or production qualification. Examined the bound repair and semantic owners, assembled full regression, binding/currentness negatives, gate refusal, two mutants, 20 receipt replays, and inherited crash across two assemblies. Materially unexamined areas are the preceding limits. Materiality basis: whether an omission could change acceptance binding/currentness/ACC, native-exit permission, signer/held-premise authority, membership/tenure/mode, refusal/merit/trial behavior, cache currency or F1. No product retention/projection change was made; raw review observations/logs and hashes are retained in this authorized scratch home.
3. **Variants and selection history:** one unmodified final product assembly plus archived `6ab050c2` for the inheritance check; **two deliberately wrong runtime mutants** (one author rerun, one new reviewer predicate mutation). Four reviewer method templates: foreign enactment, stale context, unwrapped gate checker (two fixed domain branches), and inherited crash. Initial final-candidate invocation ran all four; two affected methods were rerun after the disclosed instrument corrections. Baseline inherited observer ran once with its observer error, then once corrected. Thus **eight reviewer-method executions** over those templates/assemblies, including the two pre-observation baseline/candidate observer errors; the gate method covers D1 and D2, not independent product alternatives. The single full run overlaps these existing author cases and is not a new independent semantic variant. Replay used 20 fixed retained receipts (221 prefixes/84 checkpoints), selected by the supplied drivers, with no favorable receipt pruning. Selection was by handoff obligations and the weakest binding/authority boundaries, not favorable outcomes. Synthetic disposable signed histories/keys only; no scientific dataset or held-out reuse. Product lineage is `cf56e0a6` merged onto `6ab050c2`, then `be43c141 → 96e89904 → 29f8d9c1`; I selected no repaired product alternative. The author reports two B1 predicate candidates, two guard candidates and three mutants, plus seven exploration scripts; the earlier review reports its own preceding search. These are attributed upstream history, not extra reviewer runs or a whole-project total. Earlier unrecorded iteration counts and selection history are unknown; local counts are a lower bound and support only this bounded candidate/regime judgment.
