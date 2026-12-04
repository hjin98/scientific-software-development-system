# SC-7B0S2-W1: bounded GPT-family check of the slice 2b widening

**SERIOUS CHALLENGE retained; the builder's explanation needs correction.** The accepted mechanism lacks a generally issuable, exact-target coverage task after the existing duties are answered, and its available agent reviews cannot witness unknown-author content. But coverage does **not** universally require independence: A14 expressly admits investigation results. An on-request investigation is a credible direction for both witness gaps, not an already accepted route or a guarantee of an UNQUALIFIED gate. Recommend amended **A**, with an explicit rule excluding known author lineages from the new coverage duty and disclosing unknown authorship. The rule is a proposal, not a reading that silently changes A14.

This is a bounded challenge/options check, not acceptance of the slice 2b build, an amendment, a gate lift, G2/G3/G4 closure, or a stakeholder decision. Q41 remains owed.

## Identity and scope

- Reviewer: Codex, GPT-family AI, engaged as `gpt-6-astra`. This session does not expose an independently attestable model suffix; this report does not certify that exact model identity. No subagents were launched. I did not author the candidate; the handoff disclosed Claude's hypothesis, which I checked against the owners and implementation.
- Candidate: `013fc966303dee2aa13098280fcded65dd773adf`, local `claude/2b-build`, reviewed in detached local clone `/tmp/codex-w1u`. The build report names `92d8cf5b1aa4acf3d3372f6d8ab15d6dd0b34206`, verified to be its ancestor, not the exact reviewed commit.
- Main checkout: `e5383ffef79f5aeda88c26be7d14cc63ad9c42ee`; it is not the candidate. Existing untracked work was preserved. The only main-repository write is this report.
- Governing protocol: **SSDP 7.2.1**, verified in the clone's `source/PROTOCOL_VERSION` and root release state. Release-state public source: `aaeaf8b6b2121b9fb8aba31917c8265649c43954`; recovery: `efdd1b59a7592b1cecef0a0013c35b54a7a6315d`. SSDS 8.0 is the reviewed system.
- Handoff SHA-256: `354ec0d29cec5c3d576b14faf8f74b5bb3a063ab7c476b19fe261307f8815957`.
- Scratch build-report SHA-256: `a918338a0fe872b92c1711cda837d3833600eeffff2c5fc12d6947fd6a18870e` (`2B-BUILD-REPORT-CLAUDE.md`, first section is the widening under review).

All following source locators resolve at **013fc966**, using `git show 013fc966:<path>`. Aliases:

| Alias | Path | Git blob |
|---|---|---|
| M | `orchestrator/docs/ssds-8.0-architecture.md` | `008927f030dfa10e45789a45510c947b10ea2169` |
| C | `orchestrator/docs/ssds-8.0-mechanism-catalogue.md` | `316b11bf94f1455de2850dc920ccce3c58e12e2a` |
| W | `workplans/active/SSDS-8.0-G2-GATE-LIFT-PLAN.md` | `b93e603c2a7e3e55697aeacc3cc24465f6b51424` |
| D | `workplans/active/SSDS-8.0-G2-7B0-SLICE2-DETAILING-DRAFT.md` | `183d5df2f2cd19b3e14d260860984e562a9d1f29` |
| SC | `workplans/active/SSDS-8.0-G2-7B0-SLICE2-W1-CHALLENGE-DRAFT.md` | `4f75516db915dd4c2c4d5e21e639532b469f7498` |
| SD | `qualification/ssds80/STAKEHOLDER-DECISION-2026-10-13-SSDS-8.0-WORKFLOW-LAYER.md` | `20d78a97f756a1e932196510d9b080359700b8f8` |

M is the architecture owner. C's general proposed/non-authoritative header does not independently grant authority; the relevant A14 text is accepted through SD-272 (SD:2032–2036), M's A14 lifecycle and W's application record (W:7695–7709). SD-289 (SD:2261–2272) and D §12.1 preserve exact-target binding and explicitly do not decide a new witness obligation. None of these records was treated as permission to operate a ledger or implement a proposal.

The software-design entrypoint and applicable kernel, architecture, workflow, versioning, definition and testing references supplied the review method. Project PEM stayed cold: this check does not perform a restoration or mature replacement, and no project-history lesson was needed to decide the bounded question. Personal review memory supplied scope/provenance discipline only; no older verdict was reused as current evidence. The earlier W1 check was read as historical evidence, not rerun or adopted wholesale.

## 1. Is the builder right in every domain and for every unknown-author case?

**Right about the observed failures and the currently available review route; wrong about the universal witness premise and about all restores.**

**The domain-independent obstruction is conditional.** Where a gate requires A14 coverage of an exact triple `T = (subject, scope_id, revision)`, an agent's subject review cannot be independent when any judged content has unknown authors. This does not depend on D1 versus D4. M §5.10(b),(f) (M:553–589) supplies that rule; `derivation/judgment.py:1238–1285` and `missing_records.py:748–754` apply it. A fresh model, fresh agent identity, or `HUMAN_ATTESTED_FRESH` agent lineage does not establish disjointness from unknown content authors. A human non-authorship attestation can support the human's eligible judgment; it does not create an agent task result.

This is not a claim that every subject has a gate, every gate is presently ready, every LEGACY gate reaches this check, or every non-UNQUALIFIED decision is admissible. D1/D2 have their human acceptance floor and revision-assessment/run requirements. D3/D4 need the relevant policy gate and an eligible duty/actor. Other refusals may precede coverage. At genuinely unknown-author `T`, however, the agent-review independence obstruction is the same wherever that route is used.

**The premise “every witness must be independent” is false.** C §13.5 (C:1630–1634) admits `INVESTIGATE`, subject-triple `REVIEW`, and revalidation of an eligible task's result. It explicitly separates witnessing from permission to relax a gap. `_witness_rows` at `orchestrator/src/ssds/derivation/missing_records.py:722–776` tests subject independence only for original bound kinds `REVIEW`, `REVIEW_REVISION`, and `ACCEPT`; it does not apply that test to `INVESTIGATE`. The “their own conformance/independence checks” wording preserves checks applicable to each kind; it does not add an independence requirement to every kind.

**That permission is not an overlooked issuable escape today.** I found no accepted general exact-`T` investigation trigger:

| Suggested route | Why it does or does not help |
|---|---|
| Accepted investigation plan item | Its obligation targets `{item}` (and optional partition), not `T`: `derivation/items.py:667–675`; D §12.1 explicitly says `WRONG_TARGET`. Mentioning `T` in findings, affected units or the contract cannot change that binding. |
| Intake investigation/classification | C §10.2 names the intake need; implemented intake duties target the absorption/delta or observed object and have kind `INTAKE`: `derivation/workflow.py:399–417`. They are not a free exact-`T` investigation. |
| Reviewer `ACCEPT(T)` plus co-submitted subject `REVIEW` | Accepted by D §12.1 while the duty remains issuable and its reviewer is eligible. This is the real D3 repeat control, but unknown authors still defeat the review's independence. A human ACCEPT is not this reviewer task. |
| Human review/acceptance or A14 gap answer | May supply its own authorized judgment or gap relief, but no eligible typed task-result coverage witness is thereby created. M §§12.3,13.5; C §§12.3,13.5. Gate-holder status is not gap-clearance permission. |
| `REVALIDATE` or another review kind | Inherits its original eligible target/contract and lifecycle; cannot invent a new investigation. Transformation, integrated-result, specification or item targets do not become `T` through overlapping content. |

**Restoration is a provenance question, not a blanket UNKNOWN label.** M §5.10(b) includes the recorded restorer among the authors, and says authorship is unknown where a piece lacks an admitted producing record. A properly recorded restore of wholly recorded content need not introduce UNKNOWN. An unrecorded restore, absorption or fence return without such a producer can introduce it, even when the same bytes were agent-authored earlier. Previously unknown content does not become wholly known merely because a later recorded task reproduces it: the history retains that unknown production.

The real `History.produced/authors` fold (`derivation/history.py:438–467,670–676`) distinguishes these cases. A separate three-case helper probe confirmed known recorded restore → `{original author, restorer}`; unrecorded restore of earlier known content → `{original author, UNKNOWN}`; recorded restore of genesis content → `{restorer, UNKNOWN}`. This is helper-level evidence with synthetic histories, not signed restoration qualification. The signed D1/D2 fence test separately reproduces the builder's actual third-exit refusal. Thus its specific fence finding survives; “restores always add an unknown author” does not.

## 2. Is Claude's investigation reading right, including self-examination?

**Yes about witness eligibility; no new issuance authority follows from it.** M §5.10(f) lists independence-bearing judgments; an investigation's typed result is not one. M §13.5 distinguishes coverage, immutable gap assertions and dispositions. C §13.5 explicitly permits an investigation witness without permission to clear a gap. The code agrees at the predicate inspected above. No contradiction with the reviewer prohibition was found: an investigator is not thereby making an independent review or acceptance judgment.

Under an otherwise properly issued investigation, accepted text does not generally forbid examining sources concerning one's own authored content or one's earlier records. More precisely, executions end with one task result and later launched tasks use fresh contexts (M §12.3; C §§12.2–12.3). This is not permission to reuse the finished authoring task or issue a second result. A later investigation may nevertheless share the author's lineage; fresh execution identity alone is not disjointness. The on-request exact-`T` duty itself remains proposed.

**This matters even without gap-clearance power.** A coverage witness contributes to the UNQUALIFIED eligibility check; its claim to have read sources is not machine-proved. An author-related investigator can miss an omission or initially classify it too weakly. Machinery checks enumeration and preserves existing roots, not the semantic adequacy of that search. Therefore “cannot clear an existing gap” is not a proof that self-examination is harmless. Conversely, that risk is not evidence that A14 already forbids it. C:1630–1632 and M:879–889 establish the distinction.

**Recommended new rule, requiring an explicit owner decision:** issue the coverage investigation in a fresh, attributable context and exclude the recorded authors of `T` and their known author lineages. Do not reject solely because some authors are unknown; disclose that uncertainty and do not label the investigation an independent review under §5.10(f). A mere actor-id inequality is insufficient. If the available lineage cannot establish the proposed separation from known authors, wait for an eligible reader or another authorized route. This bounded exclusion should be defined for the new duty, not installed by weakening the independence predicate shared by actual judgments.

This is a tradeoff: it reduces avoidable self-examination while allowing unknown-author content to be read, but cannot prove independence from an unknown author. The stakeholder could instead accept unrestricted investigative coverage with that risk explicit. Neither choice changes the following existing boundaries:

- Investigators may enumerate sources, retain assertions and propose dispositions; their result alone cannot lower, clear or omit a live root.
- Review-route relief still requires an eligible independent subject review and independence from the original gap asserter. Unknown subject authorship continues to bar an agent from that relief.
- Human relief still requires the separately policy-authorized eligible owner/stakeholder, exact root/question/answer binding and earlier separate request. The holder's gate decision alone supplies none of that authority.
- Required-evidence availability, currency, disputes/failures, standing objections, revision assessments, acting frame/run, holder authority and adequacy retain their own checks. COMPLETE enumeration is not scientific completeness or UNQUALIFIED acceptance.

Locators: M §§13.5–13.6 (M:889–910), §16.6; C §13.5 (C:1610–1648), §16.6 (C:1910); implementation `missing_records.py:_resolution_rows`, `_witness_rows`, `project`.

## 3. What do A–D now need, and which is recommended?

**Recommend A changed from review to investigation, with the eligibility decision above.** It can address both missing-witness opportunities: no remaining duty, and inability to use an agent review on unknown-author content. This is a conditional feasibility conclusion. It closes neither an existing material gap nor all reasons coverage or a gate may remain incomplete. In particular carried roots requiring an effective target-local disposition still need the existing relief route; unreadable sources still make coverage unknown.

The proposed trajectory is: admit a request for exact `T` in its evaluated frame/run; issue the authorized investigation; read the finite source population and the earlier request; return a current conformant typed result; evaluate coverage and then all independent gate conditions. A later source can be handled by another request, even after earlier review/acceptance duties were answered. For unknown-author content this does not demand an impossible independent agent review merely to supply the reading witness. No such trajectory was implemented or qualified here.

| Option | What the widening changes | Remaining decision/design work |
|---|---|---|
| **A: on-request investigation** | Original A's `REVIEW(T)` still fails for unknown authors. `INVESTIGATE(T)` uses an already admitted witness category, but requires a new trigger and exact-target obligation binding. | Request authority and typed identity; new system contract and holder eligibility; prefix/frame/scope/run binding; answer, retry and repeat identity/budgets; changes, rebase, abandonment and integration; availability and currency; eligibility loss; coverage of the trigger itself and the existing request/task exemption. Preserve S3/S2 separation and effective gap-relief rules. |
| **B: human coverage statement** | Can avoid the agent-review obstruction and supply later coverage, but the existing human gap answer is not such a statement. | Explicit authority for this new coverage function, typed exact-target examined population, currency/frame/run rules and a bounded self-examination exemption. Separate reading from gap adjudication. Who may act, and whether a known author may act, must be decided rather than inferred from holder status. It costs a human reading/statement after each material source addition. |
| **C: automatic coverage task** | An automatic independent review alone still fails on unknown authors. Use an investigation with A's eligibility rule, or explicitly choose a human route. | All A bindings, plus acyclic coverage/obligation derivation, finite progress, failure/retry/budget and duplicate rules. Defining it only for an *owed* gate misses a new decision on an already answered gate unless that later-decision demand is covered. Repeated generated records must not cause endless self-triggering. The earlier W1 recursion diagnostic is historical evidence, not a new run here. |
| **D: restrict the product** | Must give up more than author-assessed D1/D2 gates: also affected unknown-author baseline/cutover/fence-return gates in any gated domain, and later decisions without an available witness duty. | Explicit stakeholder acceptance of the capability loss; reconcile T9/T24 and the detailing's repeated-decision expectations and visible waiting. Existing admissible gates remain possible. QUALIFIED never counts as GATE discharge. Do not relabel blocked positive cells as fulfilled or require meaningless byte edits as a workaround. |

A uses a deliberate request rather than coverage state as its trigger, avoiding the specific direct self-call pattern in the prior check without claiming all dependency cycles solved. It also retains the useful separation between machine-assisted source reading and human gate judgment. B is viable if the stakeholder prefers direct human reading costs; C adds work not needed to establish the initial route; D relinquishes intended capabilities. This is not authority to build A before its amendment/design, cross-family check and stakeholder acceptance.

**Candidate/evidence update:** SC revision 3's “both ACCEPT stops are in place / positive decisions not run” wording describes the earlier evidence boundary, not this built candidate. The slice 2b report says both fixture stops were lifted together. Do not carry that old sentence into a current problem statement, or treat this bounded check as the missing full build review.

## 4. Replacement problem statement and options table (stakeholder draft)

The following block is the proposed replacement only; it is not amendment text.

```markdown
## SC-7B0S2-W1: a gate can lack a task that can supply its coverage

An UNQUALIFIED gate needs current task results showing that every required source for the exact subject revision was examined.
Two situations prevent that reading from being supplied:

1. The review and acceptance duties are already answered, or an author's revision assessment means no revising review is issued.
2. The content has unknown authors, so an agent's review cannot qualify as a witness, even while a review duty exists.

The second situation includes genesis content and unrecorded imports or restores, including the tested D1/D2 fence returns.
A recorded restore of wholly recorded content need not have unknown authors.
These problems affect whichever domains have the relevant gates and duties; they do not make every gate impossible.

The accepted text also allows an investigation result to witness coverage without making an independent review judgment.
But current investigation duties target a plan item or intake object, not the exact subject revision needed here.
A human's existing answer can resolve eligible named gaps; it does not itself witness coverage.
QUALIFIED acceptance remains possible when its own conditions hold, but never discharges the gate.

| Option | Change | Cost and work still to design |
|---|---|---|
| **A — recommended** | **Investigation on request.** A request for the exact subject revision issues a coverage investigation. Another request can handle later sources. This can serve content with unknown authors. | Decide who may request and investigate. Recommended: a fresh reader outside known author lineages, with unknown authorship disclosed. Design target/frame/run binding, the contract, repeat/retry rules and what survives rebase, abandonment or integration. The request itself must be examined or have a justified exemption. |
| **B** | **Human coverage statement.** An authorized human separately records the sources they examined before the gate. | Define that authority, the typed statement, its validity and a narrow exemption from examining itself. The human repeats the work after new sources arrive. This is a new coverage route, not the existing gap answer. |
| **C** | **Automatic coverage investigation.** SSDS issues the reading task when a gate decision needs it. An automatic review alone would still fail on unknown authors. | A's rules, plus a design that avoids circular derivation and endless repeats, bounds retries, and covers later decisions on an already answered gate. |
| **D** | **Restrict the product.** Keep the affected gates waiting and give up the promised cases that require them to discharge. | Explicitly accept losses for author-assessed revisions, unknown-author baselines and fence returns, and later decisions without a witness duty. Reconcile the affected requirements and positive tests. |

A supplies a reading opportunity; it does not promise that the gate will pass.
An investigator cannot clear an existing gap by omitting it or returning an empty inventory.
Gap relief still requires the existing eligible review or human answer; all other gate conditions remain.
The chosen direction needs design/amendment text, a cross-family check and stakeholder acceptance before implementation.
This choice does not accept the slice 2b build or grant production authority.
```

## Executed evidence and boundaries

Read-only source/record inspection, local clone and detached checkout, Git identity/ancestry/status checks and SHA-256 checks were performed. No network, install, production CLI, real-ledger command, project commit or push was run. Tests used disposable local fixture Git histories and scratch ledger stores; those fixture histories are not project commits. No `~/.ssds` operation was performed. One test/probe process ran at a time. The clone's tracked/untracked status and `git diff --check` were clean after execution.

From `/tmp/codex-w1u/orchestrator`, the exact focused command was:

```bash
PYTHONPATH=src /tmp/claude-1000/ssds-runtime-20261115/bin/python -B -m unittest -v \
  tests.ssds.test_gate_slice2b.Admitted.test_w1_content_of_unknown_authors_has_no_witness \
  tests.ssds.test_gate_slice2b.AuthorAssessed.test_w1_an_author_assessed_revision_has_no_witness \
  tests.ssds.test_gate_slice2b.Native.test_w1_coverage_cannot_be_refreshed_after_the_acceptance \
  tests.ssds.test_gate_slice2b.NativeD2.test_w1_coverage_cannot_be_refreshed_after_the_acceptance \
  tests.ssds.test_gate_slice2b_readings.AcceptBoundWitness.test_n9_accept_task_with_a_subject_review_witnesses_and_repeats \
  tests.ssds.test_phase_g_7biv_fence.GateBound.test_t9_t24_third_exit_gate_fails_closed_sc_7b0s2_w1 \
  > /tmp/codex-w1u-focused.log 2>&1
```

**Result: 6 tests passed in 90.865 seconds; no skipped/expected-failure substitute.** The final test contains both D1 and D2 subcases. They establish the named refusal/control trajectories, not universal liveness, gate adequacy or success of proposed A. The separately marked positive third-exit tests were read but not run; their successful closure remains unproved.

Then, from the same directory:

```bash
PYTHONPATH=src /tmp/claude-1000/ssds-runtime-20261115/bin/python -B \
  /tmp/codex-w1u-authorship-probe.py > /tmp/codex-w1u-authorship-probe.log 2>&1
```

**Result: 3/3 predeclared provenance cases passed.** The script executes the real `History.produced` and `History.authors` with synthetic views, integration identifiers and maker records; offered-content attribution is replaced by an empty fixture. It tests the fold's distinction, not Admission, signatures, complete restore histories or witness issuance. No production code was patched.

| Local evidence | SHA-256 |
|---|---|
| `/tmp/codex-w1u-focused.log` | `10fa8ce9b662f19a9d82b802dc2a6c7c761428fb659a713642a161551b4398ac` |
| `/tmp/codex-w1u-authorship-probe.py` | `561b2b4db66ea7c278f7135894d7a9913790edf49ddbfc57d419b96b1cf7c5f0` |
| `/tmp/codex-w1u-authorship-probe.log` | `679c4c8bbc140d333908984f9029b24edb36bb3b9d06bce9199ab703ab64872f` |

The helper's complete discriminating inputs/results are: revisions `G,A,B,A`, recorded producers at 1/2/3 = author-a/author-b/restorer-c → authors(A) `{author-a,restorer-c}`; the same revisions without producer 3 → `{UNKNOWN,author-a}`; revisions `A,B,A`, recorded producers at 1/2 = author-b/restorer-c → `{UNKNOWN,restorer-c}`. Temporary artifacts may be removed by environment cleanup; the candidate locators, exact command and these inputs preserve the bounded result in this report.

## Required answers

1. **Material findings:** the retained W1 issuance/lifecycle Serious Challenge; the builder's overbroad universal-independence premise; the recorded/unrecorded restore distinction; A/C review-only proposals fail for unknown authors; investigation coverage is distinct from effective gap relief; self-examination is not generally forbidden for investigations but needs an explicit risk/eligibility decision; and the old draft's stop-status sentence is historical. All material tool results are reported above. No agents were launched. No full-build PASS or amendment approval is given.

2. **Realized results or gate evidence:** **yes**—software test/probe results were run and reviewed, and this report prepares evidence for a human architectural choice. No scientific experiment or scientific-result qualification was performed. **Null envelope:** examined the pinned Manual/A14/catalogue/SD-289 owners, SC revision 3, relevant build-report claims, exact-target witness filter and derivation routes, authorship fold and independence predicate, six signed fixture checks, and three provenance-helper cases. Materiality was whether a route really exists, whether its evidence/permission is being overstated, and whether the options preserve intended gate boundaries. **Not examined/qualified:** complete slice 2b acceptance, full/model/protocol/package suites, every D4/LEGACY/policy configuration, all restore/import/offer histories, production ledgers, scale/performance, multi-host behavior, slice 3 consumers, general source-population completeness, or any implemented option A–D. The proposed known-author-lineage filter and request lifecycle have no executable qualification. Shared Claude-authored fixtures, repository semantics, Python/Git and common target/predicate owners limit independence; cross-family review is not an independent semantic oracle. These omissions limit the claim to the requested choice, and remain blocking for any later claim that needs them.

3. **Multiple variants:** **yes**. Conceptually compared four lettered options, with **seven configurations**: original review A; investigation A without an added author exclusion; investigation A with the recommended exclusion; human B; original automatic-review C; automatic-investigation C; restricted-product D. Selection criterion: address both demonstrated witness gaps without weakening judgment/gap authority, with minimum justified mechanism and human cost. Inputs were the same pinned owners, disclosed histories, current code and observed tests; no held-out dataset or independent predictive validation was used. Executable evidence used **one unchanged product candidate**, six existing test methods (including the D1/D2 fence subcases), and **one new probe with three predeclared provenance histories**. The probe ran once with no repair, mutant, tuned threshold or result-driven variant selection. The recommendation was refined through source inspection; it is not an empirically selected implementation. Lineage is the Claude candidate at 013fc966 and its existing fixtures, plus this GPT-authored helper/report; the older W1 diagnostic and builder's other probes were read/reported as such, not silently included in the fresh execution count.
