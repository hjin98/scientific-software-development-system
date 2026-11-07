Governing SSDP version: 7.2.1.

# Independent integration-design review at 2ec77409

**Overall verdict: NO-PASS.** V1 blocks the proposed integration/readback contract; V2 blocks its fidelity claim; V3 requires correction before the stakeholder weighs C19. C18-C23 remain stakeholder decisions. This record accepts no design, amendment or implementation and authorizes no build, publication or adoption.

Reviewer: OpenAI Codex, GPT-6 family; exact served model identifier unavailable. This is a separate GPT-family review of the handoff's same-family checks, with no author/checker conversation supplied beyond repository evidence. Their exact served models and context isolation were not independently authenticated. Shared texts, tools and conceptual assumptions still create common-mode limits. No sub-reviewers were used.

## Serious Challenges

**No new SERIOUS CHALLENGE confirmed.** V1-V3 concern the proposed design, not an impossibility established in accepted architecture. S-14 remains open at the A12/§18.4 owner until its separate acceptance.

For **I3/C20**, the current, plan-covered item contract at the *new revalidation task's* issue position is a coherent proposed resolution: the old envelope/result stays bound to its old revision; the new task runs the tightened checks; historical resolution avoids looking up an obligation that its own answer removes. SD-52's uncovered loosening waits for `PLAN_ACCEPT`. SD-77 fixes the system contract/table and ruleset at issue, but does not expressly say that the inherited item contract must forever use the original task's item revision. Consequently the literal-old-revision reading is not forced strongly enough to establish an unavoidable contradiction with §4.1.

This is a substantive reading requiring C20, including I6's separate integrating-request revision rule and the producing-context change. It is not already accepted merely because it is coherent. Preserve the historical r0/r1 bindings and implement the new-check requirement at the actual conformance consumer. If the stakeholder requires §13.6 to mean the original *revision*, C20(b)'s conflict must return to §13.6/SD-77; a silent fallback to r0 would not satisfy §4.1.

## Blockers

### V1 — Empty integrations erase the original enactment from the proposed recovery key

**Owner:** proposed D3 I5/I8; affected consumers `derivation/frames.py`, `derivation/history.py`, `State.integrated`, item discharge and Admission's trial. **Candidate locations:** I5 lines 380-405 and 449-458; I8 lines 646-668. Line numbers throughout refer to the design blob at `2ec77409`.

Two distinct pending transformations `X1=(B,C1,[])` and `X2=(B,C2,[])` belong to different producing tasks/items. `C1 != C2`, but both candidate trees equal `tree(B)`. Empty drift work is explicitly legal (catalogue §10.4). An unrelated admitted head move gives `H != B`. Neither candidate has an own-unit move, conflict, structural failure, adverse review or other I1 end; their conformance/reviews can remain clean/current.

For either candidate, I5's first branch returns `icommit(X,H)=H`. Under the moved-head rebase, both therefore produce `(H,H,[])`, with identical:

```text
base_commit = H
admitted_commit = H
integrates = id(H,H,[])
```

I5's inverse matches both pending originals. The uniqueness proof at lines 453-454 relies on parents `[H,C]`, which the first branch never constructs. The built recordless integration entry stores neither its request binding nor request bytes: `admission_entry` stores `request_id` only, and `_admit_once` stores authentication objects only when records are admitted (`engine.py:476-479`, outside the re-issue exception). An opaque request digest does not implement the proposed inverse.

Selecting both originals permanently integrates an enactment never requested; selecting by enumeration can activate the wrong records and leave the producing obligation open. Failing closed blocks valid empty drift. This violates catalogue §5.2/SD-26's task-specific permanent integration and §10.4's empty-work route. There is also an explicit definition gap: line 404 defines `X'` only when `icommit` is neither `C` nor `H`, excluding this moved-head empty case even though I6 requires a rebased `Y`.

The no-move variant also needs a rule: with `H=B`, `tree(C)=tree(B)` and `C!=B`, empty-first gives `C_n=B`, while I6 chooses `Y=X`. The original `id(B,C,[])` then differs from the recovery expression `id(B,C_n,[])`. Keeping original `integrates` can preserve identity, but it is an explicit exception to the proposed generic recovery rule.

**Evidence:** `empty_recovery.py` in the authorized probe directory executes the unchanged production merge and transformation-id functions with supplied trees/abstract commit identities; two distinct originals give the same recovery fields. This is a counterexample to the design, not execution of its unbuilt recovery implementation.

**Minimum repair:** preserve an unambiguous original/enactment identity in every empty case; define the empty rebased frame; reconcile readback, acting records, trial equality, discharge and SD-26 replay. Do not select a winner by order or infer that every matching original integrated. Discriminators must include two simultaneous empty candidates and no-move empty `C!=B`.

### V2 — The full equivalent-publication claim drops Phase F's F43 limitation

**Owner:** proposed D3 I9/§5 and the publication classification capability in `derivation/publication.py`. **Candidate locations:** I9 lines 686-710 and 719-735; §5 lines 844 and 854-856; §7 line 983.

Construct distinct commits `C` and `Q`, each descending from `B`, with `tree(Q)=tree(C)`. Let `R` descend from `Q`, add unrelated content, and not reach `C`. The first observation after admission `B -> C` is `R`. Catalogue §22.1-§22.2 requires `PUBLISHED`: an equivalent publication `Q` is reachable from `R`.

The built `Publication._reaches` checks only whether `obs` itself is equivalent, or reaches `C`. Thus it reports `OVERTAKEN`. **F43 explicitly discloses this conservative approximation**: deeper equivalent publications are not searched. I9 refers to classification by reachability as built, lists only fencing effects as the extension, and nevertheless claims §22.1-§22.4 realized. §5 omits F43 and does not disclose this narrowing. Merely restating the full definition at line 720 does not specify how the proposed owner will obtain the missing ancestry candidates; its existing inputs are a tree reader and a Boolean ancestry oracle, not an ancestor enumerator.

**Evidence:** `deep_equivalent.py` executes the real `Publication` class over the above graph: catalogue expectation `PUBLISHED`, built result `OVERTAKEN`. No ledger, Git graph, signatures or live ref are replaced in a claimed runtime qualification; this is a bounded classifier discriminator with supplied inputs.

**Minimum repair:** either carry F43's still-applicable limitation explicitly in §5/§10 and narrow the realization claim, or specify the additional pure graph/query capability and owning changes that actually realize the full rule. Reconcile the `late`/entry-shape consumers and distinguish admission equivalence from fence reachability. Do not silently turn the accepted disclosed approximation into an exact-realization claim.

### V3 — C19(d)'s asserted budget consequence does not follow from admitted-result counting

**Owner:** proposed D3 decision presentation, C19/I1; relevant real owners are catalogue §7.4, §8.3 step 6, §10.3 and `ItemObligation.iterations`. **Candidate locations:** C19 lines 907-908, contrasted with I1 lines 160-167.

Let `x` already be admitted for a candidate whose structural change is subsequently frozen. Under option (d), end 3a ends that candidate. A new task returns a candidate making the same frozen structural change while the challenge remains open. Its frame does not exist (§7.4), so its support-tier `TASK_RESULT`, with the required item/content basis, is refused at step 6. The refusal does not enter S0 (F37); `ItemObligation.enactments` counts admitted task-result records only (`items.py:247-263`). Repeating this refusal does **not** increment the iteration count and therefore does not mechanically reach `COORDINATE(plan)` by budget exhaustion.

C19(d) instead asserts that each new iteration meets the freeze and the budget is spent until coordination. That confuses a dispatched/refused task with an admitted iteration, and biases a stakeholder choice between preserving and ending the candidate. A task may separately return an admitted `BLOCKED` result/report, or wait for adjudication, but those are different routes and must be stated.

**Minimum repair:** describe option (d)'s actual rejected-result/wait/blocker possibilities under §10.3, including that retrying refused results need not spend the iteration budget. If automatic budget expenditure is intended, identify and obtain acceptance for the changed counting/admission rule. The recommended freeze wait can remain a proposal, with its acknowledged departure and lost/reusable-work costs compared fairly.

## Binding and governing inputs

Review date: 2026-11-06. Branch: `ssds-8.0-graph-native-architecture`; inspected checkout `1e704082f0b807c952e79433931b8e7b1009c0e8`.

| Input | Immutable identity |
|---|---|
| Candidate commit | `2ec774090c9789e8691d55c2afe4976f2530e957` |
| Candidate design blob | `2c4fb21d32118895a2a0091bf85dfd9b3243b814` |
| Handoff blob | `74e685deaadfa1af45126103906eb077c99c6406` |
| Accepted Manual, A1-A11 | `38f75696a94a3eb8565fccb3f09f2eba6bbc09c9` |
| Catalogue | `90bf3eae031966bc7f2324082428ef33c381fd46` |
| Gate-lift plan, inspected revision 33 | `51552d2006dcd49888c8308b954abfdef0a6e3fa` |
| Phase F plan | `b5e2b2b57c3ae65df324ccbdc896d4d051c0b22b` |
| Stakeholder decision record | `402b22b04253d822d66dd7bfe2e8c9e5e1ddae98` |
| Stage S round | `7831afcd9d2607fa54d181683f024c4b2df50e9e` |
| A12 revision 1, read with `git show 4e08aa7e` | `2d7e389342b291d39cd133413bad5a69082a1138` |

`PROTOCOL-RELEASE-STATE.yaml` resolves accepted-current SSDP 7.2.1, public/semantic source `aaeaf8b6b2121b9fb8aba31917c8265649c43954`, recovery `efdd1b59a7592b1cecef0a0013c35b54a7a6315d`. The entered software-design skill, abstraction kernel, architecture and workflow owner files match that accepted source ref. Conditional definition, evidence and testing owners were consulted. Project PEM was kept cold under this workplan's explicit §1/P1 limitation; historical review notes were orientation only, not authority or reused PASS evidence.

The only tracked differences from candidate commit to inspected HEAD are the handoff, gate-lift plan and design status/re-check record, as the handoff states. Findings use the pinned design, not later status text. A12 was not checked out and remains unaccepted input.

## Bounded review results and non-blocking notes

- **Strands (I1-I4/I6):** traced own-unit/identical-change termination, no-frame conflicts, freeze-only waiting, state-dependent incompleteness, R1 tightening, uncovered/covered loosening, restoring prerequisite routes, key retirement, and the pre-A12 external wait. No additional concrete strand established in those proposed routes. This is targeted trajectory inspection, not exhaustive lifecycle coverage. V1 prevents the intended integrated-state identity/discharge from being realized consistently.
- **Fidelity:** §5 prominently distinguishes the freeze departure, step-2 narrowing, producing-context change, request-revision reading, investigator interim and SD-72 extension. Those disclosures are useful. The adverse prospective acceptance's ordinary-iteration wording (I1 lines 139-141) still needs the catalogue §10.2 `COORDINATE(plan)` route; the later re-check already carries this as D1. V2 is an additional omitted accepted reading.
- **Realizability:** read the named frame/item/workflow/conformance/publication owners, engine/legality/checks, dispatcher requests, merge/Git readers and fitness rules. A pure SHA-1 object encoder fits Derivation's pure `hashlib` inputs; two external writers can materialize its spec without an Admission/Dispatcher dependency. The new Dispatcher writer requires both fitness allowlist rows and runtime repository confinement, as disclosed. This does not cure V1's empty-case inverse. No new writer or classifier has been built or qualified by this review.
- **C18:** (a)'s writer, deterministic-spec, metadata and narrowing costs are visible. (b) still needs a commit writer and requires text changes; it also has a merit worth stating: eliminating additional rebase identities and recovery/counting machinery. Equal writer count is not equal total complexity. V1 makes that comparison particularly material.
- **C19:** the recommended latches, manifest churn and key-retirement costs are visible. Correct (d) per V3 before presenting it as settled cost. Keeping a pending candidate through a resolvable freeze remains a stakeholder choice, not an accepted consequence of F35 alone.
- **C20:** conditional coherence and authority boundary are stated in the Serious Challenges section. Its changes to producing context, F73, investigator handling and integration revision checks are disclosed.
- **C21-C23:** the frame-evidence/assessor cost, non-merit wait code, SD-72 extension, fence-decision mapping and deterministic metadata choices are stated. Keep the later checker notes D2-D6 bound to detailing: the same resolved current contract at both write-scope checks; Git's `@0 +0000` command input versus stored `0 +0000`; an enforced SHA-1 deployment precondition; concrete refusal of a separate principal answer; late fence-effect classification. These notes are not fresh executed evidence here.
- **Publication failure points:** I9/I10 cover, at the prose level, crash before CAS (takeover fence); CAS losing to foreign movement (absorption); successful CAS then crash (observe/reconcile); provisional successor (finish anchoring or prove never-admitted loss); lost response (request idempotency); two hosts (ledger CAS loser re-derives); paused original publisher (fence prevents CAS absent foreign ABA); paused fence publisher (another fence effect). Settlement remains an observation away from the original base. ABA after foreign return to that exact base stays detected, not prevented. No runtime crash matrix was executed. In particular, D6's late-landing fence effect still needs explicit attribution to the original ambiguous admission and a checked decision route; extending `pub` to fence effects must not conflate a sibling fence with one that actually landed.
- **A12:** I11 identifies the withdrawn-R38 wording and non-merit-refusal mismatch. Its two alignments are necessary inputs to A12, not automatic acceptance of that amendment. Until then its integration/rebase gates and the disclosed external wait remain in force.

## Executed evidence, limits and mutation boundary

Executed probe command pattern:

```text
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=orchestrator/src \
/home/samjin/.local/share/uv/python/cpython-3.11-linux-x86_64-gnu/bin/python \
/tmp/ssds80-integration-design-2ec77409/<probe>.py
```

Both final probes pass their counterexample assertions. `empty_recovery.py` uses unchanged production leaf modules (`content/tree.py`, `content/manifest.py`, `content/merge.py`, `core/jcs.py`, `ledger/schema.py`), loaded directly to avoid unrelated facade initialization. Its tiny API shim exports the real `canonical_json` function; it replaces no tested merge/identity function. Initial normal imports failed first under system Python 3.10 (`tomllib` absent), then under 3.11 on unavailable/mismatched eager dependencies (`yaml`, `packaging`, `pydantic_core`). These are environment limits, not candidate failures. No dependencies were installed. The successful probe uses Python 3.11 and no facade shim is claimed as full-product evidence.

Not checked: exhaustive lifecycle or direct/chained-merge models; rerun/assessment execution or designated-runner custody; new pure Git encoder parity across modes/object formats; production Admission/Derivation/Dispatcher integration and restart; witness quorum/crash/ABA execution; full regression, package/distribution/snapshot acceptance; A12's independent review; independent authentication of checker isolation. Existing same-family probe claims were read as hypotheses, not rerun or reused as fresh evidence. Those unexecuted areas are not claimed as coverage; NO-PASS rests on V1-V3, not on requiring future implementation tests at this design gate. No runtime qualification is claimed. Further broad exploration stops because V1 already falsifies the proposed integration contract.

The record was written before substantive review and refined in place. Repository writes are limited to this file; probes are under `/tmp/ssds80-integration-design-2ec77409/`. No network, commit, push, checkout, SSDS home or ledger access, or reads of `~/.ssh` or `~/.ssds` were performed. Unrelated pre-existing untracked workspace entries were left alone. Final readback completed; `git diff --check` and `git diff --no-index --check /dev/null <record>` passed. `git status --short` shows only this new record in addition to the original untracked entries; tracked diff is empty and HEAD is unchanged.

Probe provenance (Python 3.11.15; final successful runs):

| Probe | SHA-256 | Result |
|---|---|---|
| `empty_recovery.py` | `3b223df1eaec3406f16f4d24528a56a9fe36c66827c8cd1312c4c951bfeb56e8` | original identities differ; proposed entry recovery fields collide |
| `deep_equivalent.py` | `2a4c71a1d779bf12161c26c5bfb559f5a1d9a0be43f7e6923a355c145ef9f058` | full-rule `PUBLISHED` case is built `OVERTAKEN` |
