# GPT-family bounded recheck — Stage S batch 11, revision 4

## SERIOUS CHALLENGES first

**SC-SX-1 and SC-SX-2 remain open at their existing owners.** SC-SX-1 concerns the accepted catalogue §10.4/I4 routing contract and its restricting clauses; SC-SX-2 concerns catalogue §13.7 with §10.4's composite route, including the ambiguity for a lost passing item-level review and the absent route for a lost adverse answer. The relevant Manual, catalogue, register and I4 bytes are unchanged. Their conflicting/restricting clauses remain as quoted in the batch and the prior review. This recheck neither adjudicates them nor makes the proposed rows binding.

**No new Serious Challenge is established.** The new counterexample below is a defect in the proposal's executable evidence, under coherent stated proposal semantics and the existing supersession owner. F-W1 remains a separate D4 coverage defect under coherent Manual §5.10(b)/register §4.3 authority.

## Verdict: NO-PASS

**NO-PASS for the bounded proposal/evidence recheck `2a7b6087..f427d6a7`.** The four original corrections are substantially faithful, but the newly modeled supersession state is not propagated through the wait predicate. A reachable superseded, blocked first answer suppresses the live revoked successor's revalidation in the model, contrary to the revised wait guard and B-i's successor rule. This is finding **R1**, a medium-severity evidence-model blocker. It requires a bounded model correction, not a new architecture mechanism or an expansion into production repair.

C's source-level minimum now correctly comes from `W`, retained work included. **B1's proposal defect is closed; F-W1's production defect is not closed by this candidate or this report.** A2's Manual route is correctly disclosed. D's replay fixes the prior invented latch. The specific SD-227 mixed-loss counterexample is also fixed. The passing 50-case suite does not discriminate R1.

This is technical review evidence only: no stakeholder acceptance, Manual amendment, D4 authorization, integration approval, release, L10 closure, F1 lift or production qualification is granted.

## Findings

### R1 — A superseded blocked review still suppresses the live review's route

**Severity:** medium, blocking this evidence-package recheck. **Earliest affected owner:** the D3 proposal's executable model concretization, not accepted D3 authority. **Locations:** `qualification/ssds80/models/review_x_gl.py:190–195` (`_waits`), consumed at `:257–258` before the successor selection at `:269–290`; `cases_gl_review_x.py:200` and `:429` (new successor case/table). Governing proposal locations: batch `:2009–2017`, `:2051–2059`, `:2064–2068`, `:2105–2106`, and row 1 at `:2261`.

The revised text makes an open challenge a suppressing wait only when it is the review's **sole defect**; B's exact short-circuit is "another passing, unsuperseded review of `X` that qualifies (independent, covering W, recording the current uncertainty) and is not lost" (`:2055–2057`), also carried into row 1. Manual §5.5 independently says a superseded record has base F and never becomes current again in that state. Catalogue §10.2 ends revalidation of a superseded target. B-i therefore selects the unsuperseded lost successor, as the N1 correction says.

`current()` and `_revalidations()` now respect `superseded`; `_waits()` does not. It accepts any covering independent PASS with `basis_ok=True` and `BLOCKED` status, including a superseded record. `route()` returns that wait before it reaches B-i's corrected successor selection.

**Reachable signed scratch history, executed through real Admission:**

1. Integrate both parts and obtain their item-level review target.
2. Admit authenticated human H's covering PASS R1.
3. Admit H's covering PASS R2 superseding R1. The review discharges.
4. Admit a blocking challenge of R1. R1 is superseded and BLOCKED; R2 still discharges.
5. Revoke R2 through an admitted challenge and upheld adjudication.

All admissions succeeded. The final real state was:

```text
R1 superseded = True; R1 status = BLOCKED; R1 currency = F
R2 status = REVOKED; original answer = R1; REVIEW discharge = OPEN
```

This signed execution establishes **reachability of the input**, not behavior of unbuilt B-i. Evaluating that state in the unmodified candidate model yields:

| State | `evaluate(..., "proposed")` route | `complete` |
|---|---|---|
| N1's R1 superseded and CLEAR; R2 revoked | `REVALIDATE(R2)` | `DISCHARGED` |
| Same state, R1 also BLOCKED | `WAIT(ADJUDICATE)` | `OPEN` |

The proposal requires the first route in both states: adjudication of the superseded R1 may remain an independent obligation, but R1 cannot suppress revalidation of R2. Its challenge's removal cannot restore R1's support. The same abstract sibling state for `item` and `part` exposes an internal inconsistency: `revalidate_targets` returns `('live',)`, yet `evaluate` hides it behind `WAIT`.

**Decision consequence:** C66(a)'s offered completing routes, and the B4 claim that only otherwise qualifying reviews suppress, are modeled with an extra wait that their text does not impose. This is not merely an omitted remote feature: `superseded` is newly introduced by this delta, and the failure composes its N1 member with the challenge guard explicitly revised for B4. The current pinned table cells remain correct; they do not qualify the combined feature.

**Minimum closure:** make the model's suppressor match the same unsuperseded/otherwise-qualifying condition as the text, and add the combined history with the existing CLEAR-superseded and unsuperseded-BLOCKED controls. Preserve the open challenge's own obligation; do not delete it or weaken the accepted supersession rule. No production change was attempted here.

### N4 — Named partial components and the scope helper retain delta-only coverage

**Severity:** low, nonblocking by itself. **Owner:** model configuration/representation. **Locations:** `review_x_gl.py:92–94`, `:117–138`, `:406–409`; batch C at `:2111–2117` and model description at `:2273–2275`.

The completed offered configurations correctly include `W_full`. However, `DESIGNS['C']` and `DESIGNS['A2']` still omit it, and `c_refuses` tests only `r.covers`. On the committed F-W1 state (`covers=True`, `covers_retained=False`):

```text
built, C, C_delta: admitted; DISCHARGED
proposed: refused; READY
A2: admitted; ANSWERED; DISCHARGED
A2_only: admitted; READY; OPEN
c_refuses('transformation', Review(..., covers_retained=False)): False
```

Thus the named current component `C` does not compute the C described in revision 4, whereas the explicit historical `C_delta` already exists for that purpose. The scope-only helper likewise must not be cited as full-W refusal evidence. This does **not** undo B1's corrected prose or the completed C67 table: their full-W branches work. Align these component labels/helper with their declared purpose, or mark their narrower domain explicitly; do not present the old minimum under the current design's name.

### N5 — D's explanatory sentence omits restoration in the no-end history

**Severity:** low, nonblocking clarification. **Owner:** proposal wording, batch `:2147–2151`.

The sentence saying a revocation beside another current review ends nothing “even after that other review later goes stale” needs the restoration step from the cited Codex trajectory. If R1 remains REVOKED when R2 becomes stale, a state now meets D's stated end condition, and the corrected model properly returns END. If R1 was restored first, no state meets it, and the model properly returns no end. Add that distinction to the sentence; retain the statewise latch rule and the two existing controls. This is not a refutation of D or a recurrence of B3's invented latch.

## B1–B4 and N1–N3 dispositions

All batch line references below identify `qualification/ssds80/GATE-LIFT-STAGE-S-ROUND-SSDS-8.0.md` at the candidate.

| Prior finding | Recheck disposition |
|---|---|
| **B1** | **Closed at the proposal source level.** C `:2111–2144` and row 3 `:2263` now require content entries for every unit of the target's W, including retained work; helper choice is delegated and discharge consumers must read the same state/set. Empty and partial re-dispatch discriminators plus full-W controls are owed. The committed complete-design model refuses the deficient review, admits the full-W control, and withholds discharge from a pre-C deficient review. N4 limits the partial-component labels. |
| **F-W1 routing within B1** | **Honest separation, still open here.** `:1916–1923` and `:2118–2138` explicitly distinguish wrong discharge from SD-237's strand family. The erroneous fixture generalization is corrected. `orchestrator/` is byte-identical to the executable baseline; no repair is present. “Being repaired separately” is a routing/status claim, not verified closure of that other branch. This report neither reviews nor accepts that repair. |
| **B2** | **Closed.** The decision boundary `:1908–1913`, A2 `:2035–2037`, C67 `:2215–2232`, row 3 and “When rows bind” `:1831–1838` identify Manual §10.3, the new exclusion, amendment cost and delayed binding. Fixed admission-time coverage proves monotonicity under A2's rule, not identity with the old rule. |
| **B3** | **Closed for the specified defect.** `_d_latched` now replays snapshots, including the current one. The four-state counterexample returns no end; a real earlier end survives restoration and later loss of a present qualification term. `D_flag` reproduces the old invented end. N5 is a bounded explanatory omission. |
| **B4** | **Original prose/formula conflict closed.** Invariant (ii), B and row 1 distinguish challenge-only waits from independently failed basis/context/SD-227 terms. Nine reviewer comparisons across CLEAR/BLOCKED/PROVISIONAL and no defect/basis loss/missing uncertainty match that rule. **New-field interaction remains defective under R1**: superseded is a separate disqualifier not propagated into `_waits`. |
| **N1** | **Specific CLEAR-superseded member faithfully added** at `:1988`, B-i, owed tests and model table. The answer remains R1, and revalidation targets R2. Row 2's evidence names the member and its generic lost-review rule is read with B-i's explicit live-successor rule. **Combined supersession/challenge behavior remains open under R1.** No general successor graph is qualified by the simple reverse-list lookup. |
| **N2** | **Closed.** C68 `:2238–2242` now correctly leaves stale R1's judge eligible/preferred while excluding revoked R2's judge where another eligible judge exists; the table pins the R1/R2 choice. Eligibility exclusion remains a separate Manual option. |
| **N3** | **Closed.** Front status and batch head distinguish revision 3's same-family PASS, the prior GPT-family NO-PASS and unreviewed revision 4. RN6's “cannot pass by any derived route” wording is used in the recommendation and C66(b). This recheck does not edit those historical status lines. |

## Authority, decisions and remaining closure

The governing protocol is **SSDP 7.2.1**, independently resolved from `PROTOCOL-RELEASE-STATE.yaml`: accepted-current 7.2.1, public source `aaeaf8b6b2121b9fb8aba31917c8265649c43954`, recovery `efdd1b59a7592b1cecef0a0013c35b54a7a6315d`. Candidate `source/` matches that public source. The installed software-design skill and corresponding source role were read, with the kernel, architecture, workflow, definitions, evidence, testing, convergence and triggered PEM owners. No D1/D2 scientific authority is needed for these deterministic routing conclusions.

SD-237 authorizes Stage S reconsideration under I4 before further additive repair. The accepted G2 register §0 cannot change a Manual decision. **No C65–C69 answer or proposed revision-11 row becomes accepted through this report.** The decision boundary remains coherent after A2's routing:

- The stakeholder must answer the questions; the chosen rows must be applied to revision 11 and their application must pass the bounded GPT-family check.
- C66(b)'s recommended new `REREVIEW` kind additionally waits for the Manual §10.2 amendment and kinds-table row. Its interim remains a disclosed fail-closed strand; an authenticated human's unbound covering PASS is still a legitimate non-derived exit.
- C67's A2 alternatives additionally wait for a Manual §10.3 amendment. C alone does not silently adopt the A2 skip.
- C68's exclusion alternative additionally waits for Manual §5.10(f); the recommended Dispatcher preference changes no eligibility rule.
- “One recommended branch” requiring a Manual amendment remains accurate: A2 and eligibility exclusion are alternatives, not further recommended branches.
- C69 remains a stakeholder sequencing decision, not a semantic row or blanket claim that every review minimum at L9c is safe. Its bounded NF premise is explicitly limited in light of F-W1. No real ledger was inspected; SD-234's operator inventory remains owed, and the “none persists” claim remains limited to the stated fixture/F1 environment.

The two stopped expected-failure cells, L10 disclosures, later Manual amendment, and real Dispatcher/signed Admission/completing-route build checks remain outstanding at their owning stages. A successful model cannot substitute for them. This bounded recheck does not rerun or enlarge C69's separate NF review, or accept a production F-W1 repair.

## Identity, custody and independence

Review date: **2026-11-22**. Asserter: **Codex AI reviewer, GPT family**. Execution was configured as **`gpt-6-astra`** by the review delegation; this reports configuration, not independent provider attestation of the executed model. This reviewer did not author the candidate and launched no subagents or external model calls. Shared source documents, prior review inputs, model fixtures and Python/toolchain are common-mode dependencies; a separate context/model label is not empirical independence.

Both handoffs and `CODEX-BATCH-11.md` were read. The concurrent `recheck-f427d6a7.md` was **not read**. The source repository was cloned without hardlinks into `/tmp/ssds-b11-astra-recheck-dbZQbC/repo`; the prescribed prerequisite bundle and r4 bundle were fetched only there, then the candidate was checked out detached. All probes, ledger histories and logs are under that `/tmp` home. My only source-repository write was this report. I changed no source refs, tracked source files, ledgers, authority, release state or PEM, and made no commit, push, integration or network fetch. The coordinating agent's custody check observed concurrent changes to other review/log artifacts in that directory; I neither read nor modified those concurrent artifacts. This is an action-scoped custody statement, not a claim that other concurrent work left the entire scratch directory unchanged.

| Object | Exact identity |
|---|---|
| Source repository checkout | `78f5097fe333f0a85d81ec3840bf8901b6ff4f44` |
| Recheck baseline | `2a7b608785be57abed598bafdf1d8d4f9f9c5ff3` |
| Candidate | `f427d6a711e5501a3b6d8ed650a8b03fbcdbc236` |
| Candidate tree | `12498a07c44aae3fbfccca220e3b45b6f945839a` |
| Model change commit | `e70619a7864e576b9d91c4b7734af2ebd52da246` |
| Unchanged executable baseline | `b81769b0460ee2b4f6a31221738c213da21bf080` |
| Batch blob | `9f9d2de53b0fd07dff0719e5abfce6246c388fe2` |
| `review_x_gl.py` blob | `d4a9498af93a8cd1a3bafc470e2e47d86d2ce997` |
| `cases_gl_review_x.py` blob | `5ed178f449f189ca16b6652db68f9c6054c554e8` |
| Manual blob | `38f75696a94a3eb8565fccb3f09f2eba6bbc09c9` |
| Catalogue blob | `90bf3eae031966bc7f2324082428ef33c381fd46` |
| Integration design blob | `c05e3980c0594c2bc6d04a3e600d8f661c1c8582` |
| G2 register revision 10 blob | `6de907eeffcf19ffe651489f2230712af9ea643e` |
| r4 bundle SHA-256 | `f5529b5e61b55291f37d580306f4e925d25f481fc8a7303b02523d3c864a3a50` |
| L9c bundle SHA-256 | `da6029cebf9f8071aa2a04be2aba0e0feb587ccf0d2330f951f4f34255ab8b9a` |
| Recheck handoff SHA-256 | `bdcbcbfb23f005ab824cfbe966ad8919d00a3f3cc918b6e9f78218932b6d6b9f` |
| Original handoff SHA-256 | `673e5a548988cd9a801bc77b75c6ee584268b219f4eae047720f8e9a01a5d632` |
| Prior GPT review SHA-256 | `e942d781f7667020f1070c1d4cd795787bffc5818bda1f54307f4eddb184f39b` |

## Executed and reused evidence

| Evidence | Result and limit |
|---|---|
| `run_models.py --seeds` | Exit 0; batch 50 cases, 19 settled/31 proposed; zero asserted misses and zero unreproduced refutations; seeds OK. Earlier deliberately refuted readings print their expected misses. |
| `finding_inventory_check.py` | Exit 0; zero indexed-heading omissions. This is not substantive finding completeness. |
| Reviewer `adversarial.py` | 27 printed comparisons/observations, including exact B3 controls, historical-latch control, full-W/component comparisons, B4 nine-cell challenge/loss matrix, N1 plus blocked-superseded interaction and item/part siblings. These overlap and are not 27 independent histories. R1 and N4/N5 observations above are preserved in `adversarial.log`. |
| Signed `probe_recheck_superseded.RecheckHistory` | One test/history, 12.233 s, OK. Assertions establish admission and the exact R1 premises. “OK” means the diagnostic succeeded, not that the proposed model conforms. Log: `signed-superseded.log`. |
| Bundle/identity/preservation | r4 bundle verified; prescribed prerequisite present; three-file delta only; `git diff --check` clean. `orchestrator/`, source, dist, release state and PEM unchanged across recheck. Executable bytes also match `b81769b0`. |
| Accepted PEM validation | Exact exported accepted bytes validate: schema 1, five families, zero notices. Log: `pem-validation.log`. |

Reproduction commands (in the isolated clone unless otherwise stated):

```bash
# qualification/ssds80/models
/home/samjin/miniconda3/bin/python -B -I run_models.py --seeds
/home/samjin/miniconda3/bin/python -B -I finding_inventory_check.py

# standalone reviewer model probe
/home/samjin/miniconda3/bin/python -B -I /tmp/ssds-b11-astra-recheck-dbZQbC/adversarial.py

# orchestrator
PYTHONPATH=src /tmp/claude-1000/ssds-runtime-20261115/bin/python -B -m unittest tests.ssds.probe_recheck_superseded.RecheckHistory
```

The signed probe reuses `probe_sx.py` and `probe_sx3.py` from the prior review's `/tmp/ssds-batch11-review-E23kXZ/repo/orchestrator/tests/ssds/`; only scratch copies were made. The new probe is at `repo/orchestrator/tests/ssds/probe_recheck_superseded.py` under this review's `/tmp` home. No product implementation or model was patched to obtain these observations.

The prior report's F-W1 and original N1 signed observations are **reused bounded evidence**, applicable because their real executable owner bytes are unchanged; F-W1 was not freshly rerun here. The original broad supplied probes, stopped tests and author mutation campaign were not rerun. The claimed 45-mutant/42-kill result is author-reported evidence, not a fresh independent result in this report. No protocol/package/build acceptance is claimed or needed for this read-only three-file proposal recheck; its later implementation still owes its own acceptance.

## Bounded historical applicability

Recurring-family reconsideration and the memory-bound workplan trigger a bounded PEM check. The project-designated integrated publication line resolves to `main` at `af02a1ac6236e51e99fec3b981f88c0fa3317699`; SD-144 binds its accepted PEM blob `e389eea6f0820760d7fe8e0b9ea1d7e4b923b621`. This matches the prior review's basis. Candidate PEM is the older inherited protocol-project blob, not a validated overlay on that publication, and was not composed over it. Schema validation and metadata search covered all five families, independent of temperature. The project's own coverage remains UNINITIALIZED; absence cannot establish no relevant history.

```yaml
pem_basis:
  accepted_project_state: af02a1ac6236e51e99fec3b981f88c0fa3317699
  accepted_pem: "af02a1ac6236e51e99fec3b981f88c0fa3317699:PROJECT-ENGINEERING-MEMORY.md (blob e389eea6f0820760d7fe8e0b9ea1d7e4b923b621)"
  candidate_overlay_semantic_candidate: NONE
has:
  - id: DS-001
    disposition: APPLICABLE
    reason: external evidence-only proxy-qualification warning; owner and reachable-state checks independently performed
  - id: PC-001
    disposition: NOT_APPLICABLE
    reason: no protocol successor or frozen-resource mutation
  - id: SP-001
    disposition: NOT_APPLICABLE
    reason: no source-router or package repair
  - id: SP-002
    disposition: NOT_APPLICABLE
    reason: no publication
  - id: FF-001
    disposition: NOT_APPLICABLE
    reason: no immutable bootstrap publication
```

Historical intake is limited to the two handoffs, prior GPT review, the candidate's disposition/history sections, SD-237/SD-144 and directly material owners. No exhaustive issue/history search or external-memory corroboration is claimed. Nothing was admitted into PEM.

## Required three answers and coverage limits

**1. Material findings:** R1 is the new medium-severity model blocker; N4 and N5 are low-severity model/wording findings. B1–B4 and N1–N3 have the exact dispositions above. SC-SX-1/2 remain unresolved; F-W1 remains outside this repair. No new empirical scientific finding, numerical defect or D1/D2 tension was established. No subagents were launched, so there are no delegated findings or unanswered delegate questions.

**2. Realized results / gate evidence and null envelope:** yes. This work ran deterministic design diagnostics and a signed scratch history, and prepares evidence for a D3/stakeholder decision. Materiality was whether a reachable state or permissible reading changes authority sequencing, admissible coverage, answering/discharge, route availability or an offered alternative's consequence. Examined: the exact three-file delta; applicable owner definitions; original findings' dispositions; full-W versus delta coverage; genuine versus invented D latches; challenge-only versus independent-loss guards; supersession's interaction with waits; A2 amendment sequencing; and custody. The out-of-matrix pass produced R1 and its signed reachability witness.

Materially unexamined: the separate F-W1 repair branch; live ledgers and SD-234 inventory; production B/C/D implementations; real Dispatcher completion of their proposed routes; later Manual amendments; full coordination chains; arbitrary successor graphs/outcome-changing supersessions; loss/requalification and rebase/refinement combinations; JOINT_INVARIANT/HIGH_CONSEQUENCE; provisional-continuation policy beyond the modeled override; performance, usability and production qualification. No null or closure is claimed there. This review introduces no product inspectability or retention/projection change; its findings are delivered through this authorized report and scratch evidence. Any product scope beyond the requested deliverable still requires stakeholder/task acceptance.

**3. Variants, selection and lineage:** one frozen candidate delta against one frozen prior proposal was reviewed; no repair candidate was produced or selected. The batch now declares **21 named model configurations** (the prior 18 plus `C_delta`, `D_flag`, `Bi_first`) and three judge policies. The full existing model/seed suite evaluates overlapping cases/configurations, including older families; this is not an exhaustive Cartesian search. The reviewer probe emitted 27 overlapping comparisons/observations, and one new signed history ran once. The new signed history was selected after the exploratory model observation to test reachability, using the prior N1 fixture lineage; it is not held-out confirmation of model correctness. Selection targeted the cheapest counterexample to claims introduced by retained coverage, historical replay and supersession. No held-out data, empirical sample, accuracy estimate or stochastic tuning was used. Existing fixtures and prior findings were deliberately reused. The author's earlier revisions 0–4 and prior review/mutation history are documented but their total exploratory/abandoned attempts are unavailable; these are local counts and a known lower bound on the broader lineage, with an unknown earlier interval. No claim of independent replications or complete search history follows.

## Closure for the next bounded recheck

Repair R1's model suppressor and pin the combined history with its controls; reconcile N4's component/helper labels and N5's omitted restoration step. Preserve the accepted `W` definition, A2's Manual dependence, genuine D latch, SD-227 guards, successor selection and all outstanding authority/build boundaries. A bounded recheck can then assess the revised evidence; this report does not authorize implementation or acceptance.
