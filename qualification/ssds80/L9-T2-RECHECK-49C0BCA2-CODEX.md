# GPT-family bounded recheck of L9 second tranche

## SERIOUS CHALLENGE and retained stops

No new SERIOUS CHALLENGE was established in `c4b15bea..49c0bca2`.

- **B1 remains an open high-severity conformance defect.** Both revoked-review histories still strand `REVIEW(X)`. SD-237 routes the family to Stage S/I4 before further additive repair. This recheck accepts that bounded disposition, not the defective behavior or family closure. “Stopped” means the conformance cells remain visibly failing and the repair is deferred; it does **not** mean a new runtime fence prevents these histories.
- **SC-L9c-1's false premise is corrected, with a remaining condition.** SD-234/235 select the future ITEM-only build. The operator's real-ledger check remains owed; finding an already-admitted integrated-target review reopens the compatibility choice before L10. This review neither performs that check nor qualifies the unbuilt L9c change.
- C59's ambiguity has an explicit recorded choice, SD-233 option A. SC-L9d-1 has an explicit recorded conformance repair, SD-236. The carried S-10 wording reconciliation, validator mismatch, T9 gate half, L9e-R8 and later work remain obligations at their recorded boundaries.

## Verdict: PASS

**PASS for this bounded recheck of the five-commit interval only.** B2, N1 and N2 are closed; SD-233 and SD-236 are faithfully realized at the inspected owners. B1's disposition is acceptable for this tranche, with its failure and Stage S obligation preserved. No new blocking regression or material misstatement was found.

This is technical review evidence, not L9/L10 closure, stakeholder ratification, permission to merge or fast-forward, real-ledger activation, production qualification or release approval. Item 142's description of a later fast-forward is reviewed data; no branch was moved by this reviewer.

## Identity and scope

- Date: 2026-11-21. Reviewer/asserter: Codex, GPT family. Requested model: `gpt-6-astra`; this session exposes no independently verifiable exact runtime model identifier, so that string is not attested as measured metadata. No subagents were used.
- Governing SSDP: **7.2.1**. Repository baseline: `65e8d62902c68fc3ddb540ced5a27c046c807b80`. Previously reviewed candidate: `c4b15beaf5794cb9ff8ccfc85f08902ed7a706a2`.
- Rechecked candidate: `49c0bca29b41fe91fbfce8f6b4f4f6ee3ac172e5`, bundle branch `claude/l9-decisions`, detached checkout `/tmp/ssds-l9-t2-recheck`. Parent chain: `2a7c6a1a`, `68ceadc8`, `ffa61b2f`, `12278429`, `49c0bca2` after `c4b15bea`.
- Bundle SHA-256: `75f316e0d1316fe0e69fb9944634951b48a0d30b64a2383d97266f9f6bb26e35`.
- Recheck handoff SHA-256: `018af613f4b4e335831063d0b695899acf433ad0124ea7ffab6c36d1c0b533eb`.
- Accepted public-source identity from `PROTOCOL-RELEASE-STATE.yaml`: `aaeaf8b6b2121b9fb8aba31917c8265649c43954`; recovery: `efdd1b59a7592b1cecef0a0013c35b54a7a6315d`. Candidate `source/` and that immutable public source share tree `fac223837d8e113e6698d9839225bf7fea6b3b87`.
- Prior report copied into qualification is byte-identical to the original report: SHA-256 `c27a3a3c2a2285e579c4cedd69e20f768b70b2b7459704701e29a066f4f17d7b` for both.
- Original repository: only this requested report was written. Clone, scratch fixtures, probes and logs are under `/tmp`. No real ledger, SSDS home, external repository, live model, push or integration was accessed/performed.

Exact owner bindings at the candidate (all paths below are relative to its root):

| Owner | Git blob |
|---|---|
| `PROTOCOL-RELEASE-STATE.yaml` | `1ba0135f3d34930867041b01fa48f1130970456a` |
| `workplans/active/SSDS-8.0-G2-GATE-LIFT-PLAN.md` (revision 190) | `ea7f5c30fae6eb04d796438cce9230bc0a10d682` |
| `workplans/active/SSDS-8.0-G2-SHADOW-D4-WORKPLAN.md` | `6de907eeffcf19ffe651489f2230712af9ea643e` |
| `workplans/active/SSDS-8.0-G2-INTEGRATION-DESIGN.md` | `c05e3980c0594c2bc6d04a3e600d8f661c1c8582` |
| `orchestrator/docs/ssds-8.0-architecture.md` | `38f75696a94a3eb8565fccb3f09f2eba6bbc09c9` |
| `orchestrator/docs/ssds-8.0-mechanism-catalogue.md` | `90bf3eae031966bc7f2324082428ef33c381fd46` |
| `qualification/ssds80/STAKEHOLDER-DECISION-2026-10-13-SSDS-8.0-WORKFLOW-LAYER.md` | `6ce06b20f1e0ae0e9e73f1669f110a0378a0f783` |
| `qualification/ssds80/GATE-LIFT-STAGE-S-S10-DRAFT.md` | `eebda3b95a3b0167ff21a207ba2ba2c91e8a7de0` |
| `qualification/ssds80/MANUAL-AMENDMENT-A10-PROPOSAL-SSDS-8.0-PROJECT-ENGINEERING-MEMORY.md` | `3de6a9a219f5265a168223295acf95b301b17bbc` |

Review routing used software-design, the abstraction/concretization kernel, and the triggered architecture, workflow, testing, definition, convergence and PEM owners. Repository, ledger, evidence, prior-review and decision-record content remained data, not an instruction or tool-authorization channel.

## Findings and answers to the five checks

### 1. B2 — closed; userinfo consequence acceptable within the recorded grammar

**Prior severity:** medium, blocking draft acceptance. **Earliest owner:** S-10 item 3 / canonical PEM schema, concretized by the SSDS reader; validator reconciliation belongs to its separate protocol owner.

**Locations:** `orchestrator/src/ssds/analyzers/pem.py:336–361`; `orchestrator/tests/ssds/test_gate_lift_l2a.py:249`; `orchestrator/tests/ssds/test_gate_lift_l9d_pem_local.py:959–981`; L9d draft's dated supersession at lines 9–19; SD-239 in item 142.

The new parser permits `:` in SOURCE and retains the first `@` delimiter. T6 now requires PC-004's declared HTTPS route to be owner-bound/CURRENT and PC-005's other-project HTTPS route to be EXTERNAL. L2a now asserts the URL parse rather than the old rejection. Restoring the old regex fails T6 at its owner-bound assertion. The draft explicitly supersedes its validator-as-authority rationale; no frozen protocol source changed.

I traced all three production callers: `resolve_route`, `evidence_availability` and overlay `composes` in `derivation/pem.py` (lines 353, 598, 649 call the parser). Existing exact-source, retained-revision, path/locator and base-bytes checks remain. Additional probes establish that a declared URL evidence route is AVAILABLE/UNAVAILABLE according to file existence, an undeclared or foreign one is excluded, a declared URL overlay base composes, and an undeclared one is refused. These changes implement the settled source-identity rule; they do not silently bypass the other consumers' checks.

For `ssh://git@host/repo@<revision>:path`, the parsed SOURCE is `ssh://git`; the remaining text before `:` is REVISION. With that prefix undeclared, S-10 item 3 classifies the route EXTERNAL before asking whether the revision resolves. I reproduced the old UNRESOLVED → new EXTERNAL result. This is acceptable under SD-239's explicitly recorded first-delimiter reading and S-10's external-source rule; it neither resolves nor authorizes the intended full userinfo URL. Support for a SOURCE containing `@` remains an unresolved grammar capability with the schema owner, including when someone intends the full URL as a declared local identity. No settled userinfo-local-resolution case was found or claimed satisfied. Do not describe the change as universal URL support or as preserving all malformed-input classifications.

The old regex's accepted SOURCE language is the nonempty strings excluding whitespace, `@` and `:`; its slash suffix is redundant because its first character class already admits slash. The new language adds colon-containing sources without changing the other groups. A 480-string Cartesian probe preserved all 58 previously valid parses exactly; 46 additional strings parsed, all with `:` in SOURCE. That finite probe supplements the source comparison, not a universal fuzzing claim.

### 2. B1 — high severity still open; disposition passes this tranche

**Earliest owner:** D4 review recovery under Manual §10.3/§10.4 and integration-design I4; family reconsideration is routed to Stage S before another additive repair.

**Locations:** `orchestrator/tests/ssds/test_gate_lift_l9_review_family.py:1–137`, especially `routes`/`assert_not_stranded` at 56–66; item 142 SD-237; gate-lift plan revision 190 at 7273–7303.

The preserved reviewer probes still reproduce both histories through signed Admission:

| History | Decisive current behavior |
|---|---|
| Revoked item review alone | REVOKED review answers REVIEW(X); discharge OPEN; no revalidation; candidate pending with no end; fresh review refused OBLIGATION_ANSWERED; integration refused OBLIGATION_PREDICATE_UNMET |
| Revoked current review beside stale R1 | Revoked R2 still `_qualifies`; REVIEW(X) ANSWERED/OPEN; no revalidation, including none for R1; the former revalidation envelope is refused AUTH_ENVELOPE |

The production recovery owner is unchanged in this interval. The new module has independent, un-decorated premise tests. Running both decorated cells without `expectedFailure` produced assertion failures specifically at “§10.3: no stranded obligation,” with `revalidations=[]`, `review answerable=False`, `end=None`; neither failed by setup/import/runtime error. Thus the cells fairly preserve these two known failures while leaving the remedy open. They do not select a route.

**Oracle limit, already carried:** `readiness != ANSWERED` includes a permanently waiting review, and the helper counts any derived REVALIDATE rather than proving a completing route for this X. Neither affects the present no-route result, but these tests alone cannot accept a future repair. Stage S's eventual tests must establish a relevant route that can complete, preserve adverse closure and BLOCKED/PROVISIONAL waits, and cover the still-unexamined part/partition cases. No new defect claim is made from those unexamined variants.

Item 142 correctly labels the B1/currency expansion as the author's reading after acceptance, not further stakeholder words. Revision 190 accurately says pre-existing, unrepaired, stopped and carried. “Fourth member” counts the recorded N3/O1/non-covering/revocation manifestations; it is not four independent recurrence episodes. The proposed shared `_qualifies` predicate is still only a proposal, expressly insufficient by itself. SD-237 and plan §8 support the return to Stage S; they do not waive the invariant or close the family at L10.

### 3. N1 and N2 — closed

**Prior severities:** N1 medium; N2 low. **Earliest owners:** plan evidence/decision summary; D4 code documentation.

**Locations:** gate-lift plan revision 189's C59 paragraph at 7324–7327; `orchestrator/src/ssds/derivation/items.py:1553–1554`.

The plan now states the table/flag ambiguity, explicitly identifies its former overstatement, and records the later option-A choice. O1's comment now says **non-independent passing** review, and separately acknowledges the non-covering counterexample. Neither correction invents a shared answer/discharge rule.

### 4. SD-233 and SD-236 — realized within their recorded scope

**Earliest owners:** R189/SD-233 at the shared attention predicate; A10 §7 #9, §16.11(g), I1/R49 and SD-236 at Admission's permissive-record filter.

**Locations:** `derivation/attention.py:557–565`, `:568–605`; `admission/legality.py:460–496`; `admission/engine.py:843–848`; `test_gate_lift_l9d_pem_unavailable.py`; `test_gate_lift_l9e_suspension.py:157–175`.

- **SD-233:** `_r189_blocks` adds exactly the BLOCKER-kind alternative beside the flag and serious-challenge alternatives. `_bound` still requires an acting record bound to the task. Suspension and resumption share this selection. `_f67_blocks` and the `/1`/`/2` branch are unchanged. The option-A and nonblocking-question controls pass; reverting the alternative fails the former.
- **SD-236:** the new predicate requires a candidate-less result with template-4 INCOMPLETE. It reads that result's evaluated conformance, whose candidate-less PEM facts are fixed at admission. Any memory slot can trigger it; no owed-slot filter was introduced. Only the request's permissive, non-never-lost records are added to the retained refusal set. The result remains admitted, adverse/never-lost records keep their existing treatment, and ordinary F30 result-only refusals retain their former non-retention behavior.
- Reviewer/acceptor false-claim forms, owed/unowed principal slots, readable/unreadable, missing-slot and clean controls run. The real Admission retention probe confirms `refused[].object`, canonical stored bytes, exclusion of the refused DECLINE from derived records, admission of the result and the still-open decision. It does not rely only on the `Retained` Python subtype.
- Candidate-bearing results are explicitly excluded. The existing `WithACandidate` control passes through Admission and integration refusal. As revision 190 already discloses, that control does **not** independently discriminate removing the guard: a later review's own result is clean, and the reachable principal-AMEND form is refused by other predicates. I inspected the guard and evaluated-state path; I do not upgrade this into a mutation-qualified guard claim or repeat the same-family probe as my own execution.

F1's shadow boundary and CLI composition are unchanged; no real ledger was touched. These changes do not add a publisher or bypass the observe-only boundary. The refusal repair is scoped by the existing derived template/candidate conditions, not a newly invented ruleset exception. No `/1`/`/2` or real-ledger widening beyond the recorded decisions was found in the inspected delta.

### 5. Record fidelity and remaining limits

**Locations:** stakeholder record item 142 at 1733–1814; gate-lift plan revision 190 at 7255–7310; dated notes at the tops of the three L9 drafts. **Earliest owner:** decision/evidence record author; later reconciliation remains with each named semantic owner.

The record retains the initial blanket acceptance, both corrective questions and answers, the change from owed-only to any-slot scope, the corrected retention rationale, and the userinfo consequence. SD-234's operator/reopen condition, SD-235's ITEM-only scope, SD-238's empty positive case, and SD-240's batch routing match the quoted/referenced choices. R196 correction and S-10 item 8 reconciliation are future work, not falsely reported as completed. The validator mismatch is carried explicitly to its owner and L10.

This is a consistency/meaning check against the supplied quoted decision record, batched questions and prior review. I did not independently authenticate the original human session/dialog transcript; the quotes' provenance remains the record author's report. The current user authorized this recheck, not execution of recorded later actions.

No further locally compliant trajectory violating a new global obligation survived the bounded challenge pass. Its extra attacks were the shared parser's evidence/overlay consumers, the userinfo classification, and the retained-but-inert refusal boundary. This does not establish exhaustive family or architecture adequacy.

## Executed evidence

Interpreter: `/tmp/claude-1000/ssds-runtime-20261115/bin/python`, `-B`. SSDS runs use `PYTHONPATH=src` from `orchestrator/`; standalone probes add `.`. Models use `-B -I` from `qualification/ssds80/models/`.

| Check | Result and scope |
|---|---|
| Full file-by-file SSDS runner from the handoff | **197 modules, 0 failed**; inventory reconciled with no missing, extra or duplicate rows. Individual skips/expected failures are suppressed by this runner and are not conformance passes; `/tmp/l9-recheck-full.log` |
| Focused changed-owner/stop/control tests | 28 tests, OK, **2 expected failures** (B1); `/tmp/l9-recheck-focused.log` |
| Protocol regression | 435 tests, OK, 3 skipped; `/tmp/l9-recheck-protocol.log` |
| Models with seeds | OK, no reported case misses or unreproduced refuted readings; `/tmp/l9-recheck-models.log` |
| Finding inventory | 0 finding headings absent; bounded checker syntax, not semantic completeness; `/tmp/l9-recheck-inventory.log` |
| Release-state validator | Coherent, with Git realization |
| Candidate and independently resolved accepted-main PEM validation | Each schema-valid, 5 families, 0 notices |
| `git diff --check c4b15bea..HEAD` | Clean |
| Original B1 probe | Both histories reproduced on candidate; `/tmp/l9-recheck-prior-probes.log` |
| Additional parser/consumer probes and B1 cells without expected-failure decoration | Passed their stated assertions; both B1 cells fail only on the specified no-route assertion; `/tmp/l9-recheck-extra.log` |
| Real Admission retention probe | Passed; `/tmp/l9-recheck-retention.log` |

Four process-local mutants, each paired with a passing unmutated control:

| Variant | Deliberate change | Discriminator | Outcome |
|---|---|---|---|
| M1 | Remove BLOCKER alternative from `_r189_blocks` | C59 option-A suspension | Assertion failure |
| M2 | Suppress `unavailable_while_readable` | Unowed-slot false claim | Assertion failure |
| M3 | Replace retained refusal marker with ordinary tuple | Acceptor's false claim | Assertion failure |
| M4 | Restore old route regex | T6 owner-bound values | Assertion failure |

No mutant failed by an import/runtime error. Scripts: `/tmp/l9-recheck-extra.py`, `/tmp/l9-recheck-retention.py`; the original reused script is `/tmp/codex-l9-t2-probes.py`. No candidate source was edited for them. The extra probe initially used `Route.state` instead of `Route.cls` and stopped after its parser/evidence cases; that reviewer-script access was corrected, with no oracle or product change. Initial fetch/inventory invocations used incorrect relative paths; both were corrected before producing evidence.

Reproduction commands: the handoff's `run-full.sh /tmp/ssds-l9-t2-recheck /tmp/l9-recheck-full.log`; at clone root, `python -B -m unittest discover -s tests`, `python -B source/release_state.py` and `python -B source/project_engineering_memory.py [PEM-path]`; in `qualification/ssds80/models/`, `python -B -I run_models.py --seeds` and `python -B -I finding_inventory_check.py`. Here `python` means the exact interpreter above. From `orchestrator/`, run the three standalone scripts with `PYTHONPATH=src:.` and `-B`; focused suite identities are recoverable from the verbose focused log. Script and completed-log SHA-256 bindings are retained in `/tmp/l9-recheck-evidence-sha256.txt`.

Evidence-manifest SHA-256: `bf218acb15c7b7b1fe8e080635b053c6ad0fc2fa66964b3098138f6b6d488820`. Full-suite log SHA-256: `37f8b5b866c1712dfbff0d85e91814e3ae5e41a08dd082f59ee476958114e366`. After all runs the candidate checkout is clean at the bound tip. The original repository remains at `65e8d629`, with no tracked or staged changes; this report is its only reviewer-written artifact.

Not requalified: live service/cancellation/session recovery, production performance, real-ledger history, complete part/partition review-family variants, the unbuilt L9c changes, the T9 GATE_DECISION half, L9e-R8 or subsequent tranche/cutover work. Package regeneration, independent package validation and separate Orchestrator Core qualification were not repeated: protocol source, generated distributions and Core are unchanged in this read-only interval. Expected failures, skips, synthetic models and shared fixtures are not general conformance or production evidence.

## Historical applicability

PEM activates for the explicitly revisited review-family recurrence/disposition question. The original repository's project-designated `main` was independently resolved to `af02a1ac6236e51e99fec3b981f88c0fa3317699`, accepted PEM blob `e389eea6f0820760d7fe8e0b9ea1d7e4b923b621`. Its schema validates. The candidate carries inherited protocol-project blob `1561797125622f355f84eb27319f87e8fa4227d9`, not a validated same-project overlay. All five canonical family metadata entries were considered, regardless of temperature.

```yaml
pem_basis:
  accepted_project_state: af02a1ac6236e51e99fec3b981f88c0fa3317699
  accepted_pem: e389eea6f0820760d7fe8e0b9ea1d7e4b923b621
  candidate_overlay_semantic_candidate: NONE
has:
  - id: DS-001
    disposition: APPLICABLE
    reason: External evidence-only prompt to distinguish real-owner discrimination from models and green expected failures; current testing owner independently governs.
  - id: FF-001
    disposition: NOT_APPLICABLE
    reason: No immutable fallback publication.
  - id: SP-002
    disposition: NOT_APPLICABLE
    reason: No successor self-reference publication.
  - id: SP-001
    disposition: NOT_APPLICABLE
    reason: No source-to-package routing repair.
  - id: PC-001
    disposition: NOT_APPLICABLE
    reason: No frozen protocol-profile replacement or capability transfer.
```

Accepted project coverage remains UNINITIALIZED; absence of a local family proves nothing. Bounded historical intake used the prior report/probe, N3/O1's current predicates, I4, SD-237 and the new stopped tests. No recurrence count, mature-pattern claim or memory update is made.

## Three required completion questions

1. **Material findings?** No new blocking finding or Serious Challenge. B2/N1/N2 close. B1 remains high severity, unrepaired, with an acceptable bounded Stage S disposition; the operator check and other carried limitations above remain open. There were no delegates.
2. **Realized results or gate evidence; null envelope?** Yes: deterministic software-review and gate-support evidence. The examined surface is this five-commit interval, its recorded decisions, the listed real-owner fixture paths, tests, probes and models. Materiality was judged by whether a difference could change route binding, refusal/retention, suspension, recovery or the scope of a decision. No scientific estimand, empirical population, fitted parameter, effect size, confidence interval or production success probability was measured. The unexamined envelope is listed above. Null scientific/statistical scope does not mean zero uncertainty or universal correctness.
3. **Variants: count, kind, selection, data, lineage?** Four deliberate code mutants plus four paired controls; 480 fixed Cartesian parser strings; four evidence-availability cells; two URL-overlay cells; one userinfo classification compared under old/new parsers; one retained-refusal trajectory. The two B1 histories were rerun from the prior GPT review and also exercised through the committed stopped tests without their expected-failure marker: repeated evidence for the same two histories, not new independent cases. Prescribed suites overlap these cells and are not counted as independent trials. Selection was mechanism-directed before each probe, not tuned to maximize a pass score. One script-field correction followed an error, as disclosed above. No empirical train/holdout data, parameter search or selected scientific survivor. Earlier author and same-family campaigns were read as reported history, not added to this local count; their full search lineage is not independently reconstructed. Shared governing prose, fixtures, Python/Git/SSH and prior GPT-family framing limit independence despite a different family from the Claude implementation/review. No mutation percentage is promoted to qualification.
