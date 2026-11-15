# L8l cross-family implementation review of 15ec4f3c

SSDP 7.2.1. Gate-lift plan revision 162 (blob `5399fa7d`), §4.10 L8l. Manual A1–A11 (blob `38f75696`). SD-191–196 and SD-200–205. The reviewer is Claude (Opus 5.5): a lead plus two Claude subagents. The candidate was implemented by the GPT family on `codex/l8-next`, so this is a cross-family review. The review was run on 2026-11-14 from fresh clones of `15ec4f3c6eb9b6fdc378b8d96cf13a758401fa9e`. Its scope is the delta `2036dbf3..15ec4f3c` (13 commits, 42 files). This record is AI-asserted review evidence. It is not stakeholder acceptance and it does not qualify G2.

## Verdict: NO-PASS

There is one SERIOUS CHALLENGE, routed to the §18.1/§4.3 owner, and three D4 blockers.

## SERIOUS CHALLENGE: named-offer dependency context is an unaccepted design choice

Manual §18.1 says only that the records that judge a named offer's content "take the conservative widening of §4.5 from the offer's base." The candidate settles several materially different readings that no SD or amendment accepts:

1. The widened context is pinned to the offer base's revisions, not to the judge's frame.
2. R is all five dependency classes.
3. The closure is seeded only at the entries the carrier takes exactly.
4. Each offer is compared independently.
5. A failed context gives the merit refusal `STALE_RETAINED`, which ends the iteration, rather than a wait or revalidation.
6. The context applies only to REVIEW, CONFORMANCE, ACCEPTANCE, LEGACY_ACCEPTANCE and GATE_DECISION.

The draft's own "Named-offer design counterexamples" section says these choices "can change admission and later currency and belong to the §18.1 and §4.3 owners." The L8l detailing is still headed "Proposed", and the plan records no L8l readings.

The consequence is evident from the code, though not probed. When no current COMPLETE judgment bounds every reached unit for all five classes, the basis is whole-tree (`offer_basis.py:34-35`). A PASS is then admissible only if the carrier's final tree exactly equals the offer base plus that offer's taken outputs, with the same declarations. Under that rule, a carrier cannot carry a named offer if it does any other work, names two offers with different outputs, or integrates after any tracked byte has moved since the offer's base. Its only route is a fresh re-offer.

N3 below shows that a transient blocking challenge on a bounding certificate also ends the iteration on its merits. The judge-frame reading would admit all of these cases.

A partial take is a counterexample in the other direction, and it is reasoned only. Suppose an offer changes `main.py` and `helper.py` and the carrier takes only `main.py`. The context holds against base plus `main.py`, a combination the offer's author never saw.

**Owner question.** Which reading does §18.1 intend? Specifically: the revision anchor (offer base or judge's frame), the class set R, and the failure route (merit refusal or wait/revalidation). The question is put to the stakeholder; it is not a D4 repair. Area A's collection path does not depend on the answer.

## Blockers (D4)

**B1. Offer-basis derivation depends on the hash seed.** Reproduced. The location is `derivation/offer_basis.py:136-148` with `s0.closure` (`s0.py:396`).

- `complete()` records a certificate as a side effect, inside `all(complete(scope, c) for c in classes)`, while iterating over a `frozenset` of class strings.
- Suppose a certificate's scope matches but it lacks one class. It is still collected whenever that missing class comes later in the iteration order. It bounds nothing, yet `basis_value` rechecks it.
- Probe `area-b/test_review_probe_area_b.py::test_probe_unused_partial_class_certificate_is_collected_and_stales_review` with `PROBE_B_MUTANT=missing:STRUCT` gives:

  | `PYTHONHASHSEED` | Review current | Probe result |
  |---|---|---|
  | 1 | 2 | OK |
  | 2 | 0 | FAIL |
  | 3 | 2 | OK |
  | 4 | 0 | FAIL |

  The lead reran this.
- This violates §5.1, which says derivation is a pure function. Witnesses and cold replays can disagree, and an unused certificate causes false staleness.
- Repair: collect certificates only for the scope that actually bounds, once all classes pass. Make the iteration order irrelevant.

**B2. Admission admits more than one Dispatcher offer for one collected result.** Reproduced. The locations are `admission/engine.py` `offer_code` (about lines 1527–1554) and `derivation/offers.py` `dispatcher_collection` (about lines 244–263).

- PROBE2b: a second Dispatcher-signed offer for the same result, with a different snapshot on another isolated ref, gets ACCEPT.
- PROBE2: delete the private `offer-completion` file and the scratch ref, then collect again through the CLI. The ledger then holds two `INTAKE_OFFER`s for that result.
- Only private operator state and a create-only ref prevent a duplicate. The detailing requires that "Retrying collection must reuse the same isolated snapshot identity", and §18.1 describes one collection per task. A duplicate records two different stopped-workspace claims for one task and opens a second INTAKE obligation.
- Repair: Admission refuses an `INTAKE_OFFER` whose proof names a result that already has an admitted collection.

**B3. A task cannot be handed out after any later ledger entry.** Reproduced. The location is `dispatcher/collection.py:56`.

- `handoff` requires the issue position to equal the held head. It checks this before reading the saved handoff record.
- PROBE1: issue the task, admit an unrelated human note, then run `--handoff-task`. The handoff is refused. The task stays open and its obligation stays blocked.
- `Journal.recover` never abandons a HANDED task, and nothing in the delta releases it.
- The same check also refuses a repeat handoff after the ledger has advanced.
- `head(position)` and `tree(position)` can be derived at any later position, so equality with the held head is not needed to bind the exact base.
- Repair: bind the workspace to the issue position itself, not to the current held head, and read the saved record first.

## Non-blocking findings

Each is reproduced, or marked reasoned only.

- **A-N3a.** A content-scan false positive permanently blocks collection, with no recorded refusal. An ordinary lockfile `sha512-…` SRI value trips the entropy test (PROBE5). The scan runs unconditionally, whereas §24.1 makes the diff scan policy-enabled. These are also refused by design with no route out:
  - a `.git` path component;
  - a hardlink;
  - a FIFO;
  - a removed gitlink directory.

  A refusal route needs an owner.
- **A-N3b.** Some filenames end in "internal error" instead of the JSON refusal: a backslash in a filename raises `ValueError`, and a non-UTF-8 filename raises `UnicodeEncodeError`. Neither is in `COLLECTION_REFUSALS` (`cli.py:38`). Reproduced.
- **A-N4.** A saved REJECT is permanent. A retry resubmits the same request, and the task stays open. Reasoned only.
- **A-N5.** Collection takes any client `--observed-ref`, bypassing the `observed-ref.jsonl` operator binding. The governed-repository guard trusts the client's `--governed-repository`. Exposure is fixture-only, since no `src/` caller enables `fixture_ruleset`. Reasoned only.
- **A-N6.** Admission accepts any in-force Dispatcher issue key for the offer. It does not bind the offer to the key that issued the task. Reasoned only.
- **B-N1.** For a manifest-changing offer, `context()` substitutes the whole historical structure (`offer_basis.py:44`). The detailing instead says the recheck runs "in the current frame with the offer's own output removed." The mechanism is reproduced. The consequence is permissive: a certificate can keep bounding after membership changes. Repair it with B1 unless the owner decision replaces the mechanism.
- **B-N2.** A deletion-only output has no region in the frame. Subject ACCEPTANCE, LEGACY_ACCEPTANCE and GATE_DECISION therefore skip the widening (`offer_basis.py:180-181`). The mechanism is reproduced. This is also in the permissive direction.
- **B-N3.** A blocking challenge on the bounding certificate, recorded between the review and integration, gives `REJECT ('STALE_RETAINED',)` and ends X. With the no-op control, the result is ACCEPT. Reproduced. This is part of the SERIOUS CHALLENGE's failure-route question.
- **B-N4.** A dead carrier's REVIEW(X) stays READY while its PASS is refused `STALE_BASIS`, so reviewers keep being dispatched. Reproduced.
- **B-N5.** Fail-closed reach, reasoned only:
  - One unreadable admitted offer marks every named-offer integration REF_INTAKE and every passing REVIEW REF_REVIEW (`offers.py:363-365`).
  - `bases_at`'s `lru_cache(256)` keeps History objects alive.
  - Naming an offer without taking any exact entry from it returns an unresolved basis.
- **L8k delta (lead).** These were read and found coherent:
  - `move_approval_code` and the `_integration_merits` route (`28dc4cb4`, `062aec7c`, `4de63049`);
  - the ruleset gating of `offers` (`engine.py:1140`).

  There is one minor note. `transition_problems` can admit a fresh approval for a changed endpoint on the same frame. That approval can never be used, because the older approval still produces REF_TARGET. This is harmless, because REF_TARGET routes a new iteration anyway.

## Found sound

- **Offer base.** With a candidate, the base is exactly the result's candidate. Without one, it is `head(issued_at)`.
- **Request signature.** It covers the records and the `{ledger, result, issued_at}` proof.
- **Cold replay.** It derives actor, obligation and lineage from retained linkage after the product objects are garbage-collected.
- **Retry after crashes.** Retry is correct after a crash before append and after a crash between append and close.
- **Moved branch.** A moved branch is refused twice.
- **Publisher.** `CollectionPublisher` is offer-only.
- **Snapshot shapes.** Symlinks, mode-only changes, renames and deletion-only changes are captured faithfully.
- **No client paths at completion.** Completion accepts no client workspace or base path.
- **F1 route.** The F1 observe-only route is preserved, and pre-/3 rulesets are refused. One behaviour changed: F1 refusals now print as JSON instead of "internal error".
- **Two-offer example.** The draft's example behaves correctly at unit level, both whole-tree and bounded.
- **Human offer position.** The human offer's historical position follows the latest-ancestor rule, and later certificates do not narrow the closure.
- **Unnamed copied content.** It still requires the review item, a human reviewer with a same-entry NON_AUTHORSHIP_ATTESTATION, and an independent standing ABSORB.
- **Unreadable comparison.** It never satisfies review.

## Evidence

| Check | Result |
|---|---|
| Full SSDS suite, rerun by the lead on a fresh clone | 3,381 tests across 178 modules, OK. Log: `full-15ec4f3c-review.log`, SHA-256 `ef7cde3f8e5bbb2753903ced07d36d1bfc0d66be57c1c97427503b240d81901e` |
| Protocol snapshot `--check` | Pass |
| `git diff --check 2036dbf3..15ec4f3c` | Clean |
| Core (395 tests) | Not rerun. The author's `d761c60d` result is reused: the only file changed since then is the L8l test file. |
| Area A probes | `area-a/test_review_probe_area_a.py`, SHA-256 `0b6a3359…f023`. The lead reran them; observations matched. |
| Area B probes | `area-b/test_review_probe_area_b.py`, SHA-256 `e5730ef2…bf884`. The lead reran B1 under four seeds. |

## Not examined

- Concurrent multi-process collectors.
- Crash windows beyond the two probed.
- Very large workspaces. There is no size bound, and `_read_back` reads every file whole.
- Whether Admission requires the result's candidate to descend from the issue base.
- REF_REVIEW for other-obligation Dispatcher offers.
- EQUIVALENCE paths satisfying widened context. `holds` is exact-only, while §4.4 lets equivalences satisfy content entries; this was reasoned only.
- Rebased Y for offers.
- `bases_at` cache invalidation against trial histories.
- The L8n human AMEND paths beyond the existing tests.

## Scientific-check answers

- **Realized results.** None were produced, run or reviewed, and no gate evidence was prepared. This is governance tooling, reviewed by fixture probes only.
- **Variants.** Only probe controls were run, no analysis variants:
  - Area B: the certificate probe's default, `first`, `full` and `missing:*` variants under seeds 1–4, plus two no-op controls.
  - Area A: one probe bug fixed after a run (PROBE2b's ref namespace), and PROBE8 added.

  Nothing was selected on results.

## Repair of B1–B3 (stakeholder instruction, 2026-11-14)

The stakeholder chose "Repair B1–B3 now". The repair was made by Claude on the local branch `claude/l8l-review-repair` from `15ec4f3c`, in the review clone. It is uncommitted. Patch `repair-B1-B3.patch`, SHA-256 `5f4e25a1fc997c3f4c5dde251d94833df75a02d59a812fc72742eb972bddc380`; 7 files, +206/−22.

- **B1.** `offer_basis.bases_at` memoizes `(scope, class) → certificate` purely. After the closure, it takes the certificates only from the smallest scope that bounds each reached unit for every class. The other `s0.closure` callers were checked: `execution.py` uses the same side-effect pattern, but with the single class `EXEC`, so it cannot short-circuit. Its regression test is `test_gate_lift_l8l_intake_merit.NamedOffer.test_partial_class_completeness_is_never_a_named_offer_premise`. With the repair it passes under `PYTHONHASHSEED` 1–4; without it, it fails under seeds 1 and 2.
- **B2.** A new `derivation.offers.collected_offer(state, task)` returns the accepted Dispatcher offer already collected from a task. `dispatcher_collection` refuses a second offer for that task, at Admission and on replay. Admission also refuses two Dispatcher offers for one task within a single request (`REF_TARGET`). `Collector.collect` returns no request when the ledger already holds the task's collection, so a lost completion record closes the task without a duplicate. Tests:
  - `DispatcherCollection.test_second_dispatcher_offer_for_a_collected_task_is_refused`
  - `test_two_dispatcher_offers_for_one_task_in_one_request_are_refused`. This one fails only when the in-request guard is reverted.
  - `test_lost_completion_record_reuses_the_ledger_collection`
- **B3.** `Collector.handoff` binds the workspace to the issue position itself. It requires `0 <= position <= n`, and the intent and head digest must match at that position. The issue position no longer has to equal the held head. The test is `DispatcherCollection.test_handoff_after_a_later_entry_binds_the_issue_position`: a human note between issue and handoff, a repeat handoff, collection ACCEPT, and the task closed.
- **Mutant checks.** Against the unrepaired source, all of the new tests fail.
- **Evidence:**
  - Full SSDS: 3,386 tests across 178 modules, OK. `full-repair.log`, SHA-256 `313ddb04…8506`.
  - Core: 395 tests, OK. `core-repair.log`, SHA-256 `edd3fe50…0fc`.
  - The snapshot check passes and `git diff --check` is clean.
- **Not repaired here.** The non-blocking findings and the SERIOUS CHALLENGE are unchanged. Per the review allocation, the repair is still owed a cross-family check by Codex.

## Recommended resolution of the SERIOUS CHALLENGE (proposed, not accepted)

Read §18.1's "conservative widening of §4.5 from the offer's base" as widening the dependency **set**, not as pinning **revisions**. §4.5 says widening "addresses dependency uncertainty only". The uncertainty here is which units the unrecorded author read. The offer's base fixes what the author changed. §4.1 already gives a stale premise of a pending candidate an ordinary route: "a revalidation of a pending candidate's result".

1. **Seed and classes.** Seed `closure(S, R)` at the units of the offered change (offer base → offered commit) that the carrier takes. Keep R = all five dependency classes, since unrecorded reads are unrestricted (S5).
2. **Revision anchor: the judge's frame.** Each record that judges named-offer content gets the widened units in its implicit content context, at the revisions **it judged**. These are its own frame and current completeness judgments, as for any §4.3 content entry. Later changes inside that closure make it non-current by ordinary currency (`STALE_BASIS` for a refused PASS).
3. **Disclosure instead of pinning.** The §16.5 review brief shows, per named offer:
   - the widened context's difference between the offer base and the judged frame;
   - any offer changes the carrier did not take;
   - any disagreement between two named offers' contexts.

   A PASS is then an informed revalidation of the author's possibly moved premises. Under §5.10, a PASS still needs independence and, for unknown authors, a human.
4. **Failure route.** A moved or challenged context leaves the carrier waiting on an unmet predicate for a fresh judgment, as ordinary stale review does. It does not end X with `STALE_RETAINED`. The merit refusal stays only for §8.3 step 7's judged-content mismatch.
5. **Scope.** The rule covers REVIEW and CONFORMANCE of the carrier, and subject judgments whose subject includes an offered path. A deletion is matched through the base regions (B-N2).

**Effect.** Named offers can be carried alongside other work and after unrelated movement, with a fresh review rather than a re-offer. The draft's two-offer and partial-take cases are handled by disclosure plus ordinary currency. B-N1 and B-N3 disappear. The B1 repair still applies if completeness is read for bounding.

**Authority.** This needs a stakeholder decision recorded as an SD, plus an L8l reading in the gate-lift plan. The Manual text can stand as written, since it does not specify a revision anchor. If the stakeholder prefers to keep the strict offer-base anchor, items 2 and 4 cannot be separated. Under that anchor a moved context can never become current again, so the implemented merit refusal is the consistent route, and the price is a re-offer. Only B-N3, the transient challenge, would still deserve a wait.

## Persistence

This record lives in the main checkout's untracked `scratch-l8l-review-2026-11-14/`. Its natural home is `qualification/ssds80/` on the continuation branch, but committing it there is left to the stakeholder.

## Repair commit (2026-11-14)

On the stakeholder's "Yes, commit it", the B1–B3 repair was committed as `338a1e5894034e7c4112a8ecf119d254cf17b0e3` (parent `15ec4f3c`). The commit was made in the review clone on branch `claude/l8l-review-repair`. The main repository's local `refs/heads/codex/l8-next` was then fast-forwarded to it. The commit's tree equals `15ec4f3c` plus `repair-B1-B3.patch` (diff SHA-256 `5f4e25a1…c380`), which is the exact tree that produced `full-repair.log` and `core-repair.log`.

`/tmp/ssds-l8-next/work` is read-only in Claude's sandbox and was not changed. Its origin is the main repository, so `git pull --ff-only` there picks up the commit.

Not pushed. Codex (Astra) still owes a cross-family check of `15ec4f3c..338a1e58`. The §18.1 SERIOUS CHALLENGE remains open, pending a stakeholder decision.

The user fast-forwarded `/tmp/ssds-l8-next/work` to `338a1e58` in their terminal (2026-11-14).

## Stakeholder decision on the SERIOUS CHALLENGE (2026-11-14)

The stakeholder replied "I accept your SC challenge." and then "I mean your recommendation." This accepts the recommended resolution above. It is recorded as item 128, **SD-206**, in `qualification/ssds80/STAKEHOLDER-DECISION-2026-10-13-SSDS-8.0-WORKFLOW-LAYER.md`. The L8l detailing draft's named-offer sections were rewritten to the SD-206 reading, and the signed controls the rebuild owes are listed there. The change is uncommitted, on top of `338a1e58` in the review clone; a durable copy is `sd206-record.patch`.

The code at `338a1e58` still implements the superseded offer-base reading, so L8l does not qualify until the rebuild. The open B1–B3 Codex check is still owed; it can be folded into the check of the SD-206 rebuild.

SD-206 and the draft rewrite were committed as `0eb94c41` (parent `338a1e58`, diff identical to `sd206-record.patch`), and the main repository's local `codex/l8-next` was fast-forwarded to it (2026-11-15). Not pushed.

## SERIOUS CHALLENGE against SD-206 (d), found while rebuilding (2026-11-15)

Claude (author of the SD-206 recommendation) found this while implementing it. SD-206 (d) says a moved or challenged context "leaves the carrier waiting on an unmet predicate for a fresh judgment, as an ordinary stale review does". The accepted Manual's routes contradict that premise.

- §10.3 (answered judgment obligations): "An answered obligation is never dispatched again". A fresh REVIEW of X is refused `OBLIGATION_ANSWERED`. Supersession is authorized only by the same author's reassessment or by the owner (§8.3 step 3, `authorize.py:353-381`). A task-bound agent reviewer is `agent:<task>/1`, so a newly issued reviewer cannot supersede. This was reproduced: the fresh review was refused `AUTH_SUPERSEDES`.
- §10.4 and the code's route statement (`items.py:1495-1540`): a passing `REVIEW(X)` that stops being current ends a principal's CONTRACT iteration ("4 review lost (no REVALIDATE for a principal, §10.3)"), and an item obligation's goes to REVALIDATE.
- The Manual names "a non-current judgment a current obligation depends on with no ready or waiting route" as a defect. Implemented literally, (d) creates exactly that: X stays pending, REVIEW(X) is answered but stale, and no one may re-answer.

(a), (b), (c) and (e) are implemented and unaffected. They were tested with signed controls: a bounded context with the taken outputs reverted for the completeness premise; movement before the review is judged and disclosed rather than refused; two-offer disagreement is disclosed; the context stays live after integration. WIP patch: `sd206-rebuild-wip.patch` (SHA-256 `77c92349…8195`), uncommitted, on `0eb94c41`.

**Proposed correction (needs a stakeholder decision).** Read (d) as the ordinary stale-review route, not as a new wait.
- A judgment whose named-offer context moved, or whose bounding certificate was revoked, is a lost review. That ends the principal's CONTRACT iteration through the item route, and for an item obligation it goes to REVALIDATE.
- A pending challenge on a bounding certificate (BLOCKED or PROVISIONAL) is a wait, as a pending challenge on the review itself is. This keeps the B-N3 fix.
- Admission's `STALE_RETAINED` offer refusal stays removed.

The SD-206 gain is kept: movement before the review no longer refuses anything. The alternative is a Manual §10.3 amendment allowing a fresh judgment of a stale passing answer, which would change every stale review, not only offers.

## SD-207 and rebuild paused (2026-11-15)

The stakeholder chose "Ordinary lost-review route". It is recorded as item 129, **SD-207**, in the decision register (uncommitted, in the WIP patch).

Paused at the stakeholder's request for a restart. The WIP patch `sd206-207-rebuild-wip.patch` applies on `0eb94c41`, the local `codex/l8-next`; `git apply` it in a fresh clone. It supersedes `sd206-rebuild-wip.patch`, which was removed.

Done:
- `offer_basis.py` rebuilt to the judge frame (SD-206 (a), (b), (c), (e)), with `context_lost` and `OfferBasis.lost`.
- `Support.judgment_lost` is the one reader of a lost review for both routes (`workflow._review_revalidations`, `items._extra_end`).
- The `STALE_RETAINED` offer route is removed from `engine.py` and `dispatcher/requests.py`.
- The brief section "Named-offer dependency context (judged in this frame)" is added in `render.py`.
- SD-207 is recorded.

`tests.ssds.test_gate_lift_l8l_intake_merit` passes 17 of 19.

Left:
1. `test_pending_challenge_on_the_bounding_certificate_waits` reached ACCEPT. This is correct, because nothing moved and the unchanged short-circuit holds. The test needs a movement outside the bounded units but inside the whole tree before the challenge, so that only the certificate bound keeps the review current.
2. `test_carrier_with_other_work_and_a_partial_take`: no REVIEW obligation is derived for that carrier. Investigate, probably write scope or the carrier's extra path.
3. Add a signed deletion-only offer control under a subject judgment.
4. Update the L8l detailing draft's Signed fixture implementation section for SD-207, replacing the wait wording.
5. Run the full suite with affected modules `test_conformance`, `test_phase_f_step4c` and `test_phase_f_step5d`, plus Core, snapshot and `git diff --check`.
6. Same-family check, then commit. The Codex check owed covers `15ec4f3c..` the new head.

## Rebuild frozen and under review (2026-11-15)

The rebuild was resumed after the restart. The clone and venv were rebuilt (`/tmp/claude-1000/ssds-runtime-20261115`). The two remaining tests were fixed, a subject-filter deletion test was added, and the draft was updated.

A same-family check (`SAME-FAMILY-CHECK-SD206-207.md`) returned NO-PASS with B1, B2, N1–N7 and a SERIOUS CHALLENGE. Repairs:
- **B1:** a frame judgment of an integrated X judges the admitted state at its anchor.
- **B2:** added a bounded moved-widened-unit control. Its certificate pins only the plan, so mutant m10 is killed.
- **N1:** an empty take widens nothing.
- **N3:** wording fixed.
- **N5:** RecursionError is re-raised.

**The SERIOUS CHALLENGE (brief-to-admission window) is left to the stakeholder.** Anchoring at the reviewer task's issue position was tried and reverted. Admission's frame supports cannot see the request's binding envelope object, so Admission anchored at n while replay anchored at the issue position. The review was admitted and then lost at once on replay, which a probe reproduced. The anchor stays at admission − 1, deterministic. A test pins that Admission and replay agree and that the window movement is recorded as judged.

The stakeholder then left, saying: "I'll leave for hours. Continue working with codex autonomously. Leave questions that you cannot decide to me in the end."

**Frozen candidate:** `dab2246c1fb57a30d8a933b4c8e84abcbb3bb860` on local `refs/heads/claude/l8l-sd206-rebuild` (parent `0eb94c41`); `codex/l8-next` is unchanged; not pushed.
- Full SSDS suite: 3,394 OK (`full-sd206-207-r2.log`).
- Core: 395 OK (`core-sd206-207-r2.log`). The wheel build needs PyPI reachable.
- Snapshot parity and `git diff --check` are clean.
- PYTHONHASHSEED 1–4 pass.
- Mutants m3 (`k − 1`), m10 and N1 are killed, and a no-op survives.

**Running:**
- Codex Astra cross-family review of `15ec4f3c..dab2246c`. The handoff is `CODEX-HANDOFF-L8L-SD206-207.md`; the log is `codex-l8l-sd206-207.log`; the report goes to `CODEX-REVIEW-L8L-SD206-207.md`.
- Same-family re-check of the repair, reporting to `SAME-FAMILY-RECHECK-DAB2246C.md`.

## Reviews of dab2246c and their disposition (2026-11-15)

**Same-family re-check:** `SAME-FAMILY-RECHECK-DAB2246C.md`, NO-PASS.
- **B-R1, accepted.** An edited take got an empty context and integrated without widening. Every offer-changed path the carrier also changed now seeds the context, and edited paths are disclosed separately (`offered_changes_edited_by_carrier`). The exact-take mutant is killed.
- B1, B2, N1, N3 and N5 were confirmed repaired.

**Codex Astra cross-family review:** `CODEX-REVIEW-L8L-SD206-207.md`, NO-PASS; 205,007 tokens; weekly use was about 20% before the run. All three blockers are accepted, and none is a stakeholder question.
- **C-B1:** the first named-offer judgment in a rebase frame X′ declared by its own request was refused, because a held lookup missed X′. The judged transformation now resolves from the caller's frame, and `_bases` takes the Transformation.
- **C-B2:** the unchanged-tree shortcut bypassed SD-207's pending-bound wait. A bounded context now holds only through standing bounds. This is the literal SD-207 reading and the ordinary premise-currency rule.
- **C-B3:** certificates were selected on the head support. They are now selected on the judged frame's own support at the anchor (`_judged_support`).

Codex's item-obligation `REVALIDATE`, PROVISIONAL, rebase, unchanged-bound and record-premise probes were ported as committed signed tests. The module now has 30 tests. Mutants reverting C-B1, C-B2 and C-B3 are each killed, and a no-op survives.

**Non-blocking, retained as disclosed:**
- Codex N2: pending status can mask an independent loss reason.
- Cost of the historical support: about 1.7 s at a 12-deep chain.
- The brief-to-admission window: still the open stakeholder question.

## 326305b3: both families PASS (2026-11-15)

`326305b3a04a7e67a2dfa997e58c63e3d2441062` sits on local `refs/heads/claude/l8l-sd206-rebuild`, parent `dab2246c`. It is not pushed, and `codex/l8-next` remains at `0eb94c41`. It passed SSDS 3,400, Core 395, snapshot parity, `git diff --check` and seeds 1–3.

**Codex Astra delta re-review: PASS** (`CODEX-REVIEW-L8L-326305B3.md`; 162,506 tokens). All four repairs hold. Codex added signed probes:
- a REVOKED bound with nothing moved, which loses the review and ends X;
- Y versus old-X replay;
- a carrier deletion;
- a 16-prefix chain, at about 2.9 s cold;
- a reverse premise.

No new blockers. Retained: Codex N2 (pending status can mask an independent loss) and the window question.

**Same-family check: PASS** (`SAME-FAMILY-CHECK-326305B3.md`).
- **N1:** the enactment fix at `offer_basis.py:188` (`x.rebases or x.id`) has no discriminating control (mutant M5 survives). The code is correct.
- **N2:** no control discriminates the `_judged_support` memo key (M6 survives). The key is correct.
- **N3, reproduced, a reading for the stakeholder:** a blocking challenge on a bounding certificate's *record premise* ends the principal's X even when nothing moved. `pending` reads only the certificate's own status. This matches the ordinary route for a review's own record premise.
- **N4, a reading for the stakeholder:** "takes" is now "carrier also changed". In the brief, "not taken" means left untouched, and deleted, reverted or independently edited paths appear as "edited by carrier". This fails closed.
- **N5, N6:** minor.

**Open for the stakeholder:**
1. The brief-to-admission window.
2. N3's reading.
3. N4's reading.
4. Whether to fast-forward `codex/l8-next` to `326305b3` and commit the review records to `qualification/ssds80/`.

## SD-208 and integration (2026-11-15)

Claude recommended an answer to each of the four open questions. The stakeholder replied "Yes, apply all four", and the replies are recorded as SD-208 (register item 130).

1. The issue-to-admission window stays judged. The §16.5 brief gains a "Named-offer judgment window" section saying so.
2. A blocking challenge on a bound's record premise fails the bound and loses the review. Only a pending challenge on the bound itself waits. A new signed control covers this, and a mutant that makes every failed bound a wait fails it.
3. "Takes" means any offer-changed path the carrier also changed.
4. The work is integrated on local `codex/l8-next` without a push, and these records are committed.

A same-family check of the delta was a PASS. Its three wording findings were repaired before commit (`SAME-FAMILY-CHECK-SD208.md`). No further Codex round was run, because the delta is one string constant, one test and record text (the review allocation runs Codex once per frozen candidate). Results: SSDS 3,401 OK and Core 395 OK, then the L8l and brief modules again after the wording repairs (58 OK).

**Known limits, not passed items:**
- No signed control covers a deletion-only or other-work carrier, or several simultaneous loss causes on one bound.
- No control discriminates the rebase-frame enactment branch (`x.rebases or x.id`) or the `_judged_support` memo key. Both are correct by reading.
- A pending status on a bound can mask an independent reason that bound fails (Codex N2).
- Historical-support cost is about 2.9 s cold at a 16-prefix chain. This was measured, not qualified.

**Committed copies in `qualification/ssds80/`:**

| Scratch file | Committed as |
|---|---|
| this record | `L8L-BUILD-REVIEW-SSDS-8.0-15EC4F3C-CLAUDE.md` |
| `SAME-FAMILY-CHECK-SD206-207.md` | `L8L-BUILD-CHECK-SSDS-8.0-SD206-WIP-CLAUDE.md` |
| `CODEX-REVIEW-L8L-SD206-207.md` | `L8L-BUILD-REVIEW-SSDS-8.0-DAB2246C-CODEX.md` |
| `SAME-FAMILY-RECHECK-DAB2246C.md` | `L8L-BUILD-RECHECK-SSDS-8.0-DAB2246C-CLAUDE.md` |
| `CODEX-REVIEW-L8L-326305B3.md` | `L8L-BUILD-REVIEW-SSDS-8.0-326305B3-CODEX.md` |
| `SAME-FAMILY-CHECK-326305B3.md` | `L8L-BUILD-CHECK-SSDS-8.0-326305B3-CLAUDE.md` |
| `SAME-FAMILY-CHECK-SD208.md` | `L8L-BUILD-CHECK-SSDS-8.0-SD208-CLAUDE.md` |

The reports cite scratch file names and `/tmp` probe paths. Those were working locations and are not committed. The patches duplicate the commits, the probes are ported as committed tests, and the logs stay in scratch.
