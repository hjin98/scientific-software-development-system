---
kind: ssds-shadow-design
design_id: SSDS-8.0-G2-INTEGRATION-DESIGN
protocol_version: 7.2.1
target_system_version: 8.0.0
proposed_revision: 21
proposal_lifecycle: F5 case (b) only; accepted (SD-282, record item 149) after the Claude check and recheck at 0d706e50, with C-F5B-1 answered option A (end 10, execution partitioned); option A folded through with end-10 build detail; Claude check at 51487850 NO-PASS B1, detailing recheck at 0e618940 PASS; built at 0e98e8af, model at a07ffe78, test-only repair at 8f87c3b3; Codex build review NO-PASS B1, bounded recheck PASS; revision 20 checked as bookkeeping with notes at b70dfbab; revision 21 repairs those notes only and awaits its documentation recheck
level: D3 detailing under the gate-lift plan (its §4.5); proposes no Manual text except where §6 says so
status: "accepted for detailing at revision 10; revision 21: bounded repair of revision-20 bookkeeping after the Claude check, no semantic change; revision 20: end-10 build and qualification bookkeeping only; revision 18: end 9's place among the ends stated (read last at each head), the expected end of its `CONTRACT` member, the F5 member specified (a same-key item of a second plan; its bounded recheck) with its partition case kept owed, the reach cited to SD-274, a same-key churn disclosed in §10, and the lifecycle model's end 9 restored as an obligation and met (after the end 9 build check, NO-PASS B1 and B2, notes N1, N2 and N4, its bounded recheck, B2 still open, and the cross-family review of `26e9ed8c`, B1); checked: the second recheck PASS at `864f3e01` (B2 closed for this build, F5 case (b) owed), the model check PASS at `f37f7d8b`, and the Codex recheck PASS at `e16de9ea` (B1 closed), its precedence, the `CONTRACT` inheritance and the end-3 freeze exception then accepted by SD-278 (stakeholder record item 147; gate-lift plan revision 222), I1's end 3 now stating the exception; merged in round 220 with cache `ssds-derivation/19` (gate-lift plan revision 221); revision 17: I1 end 9 \"judged content moved\" and I6's bound list amended to match (SD-268 (b), stakeholder record item 145), written; its first check NO-PASS (B2), repaired; its rechecks PASS on this text, B3 and B4 of part (a) repaired; end 9 built on `ssds-rules/4` at `76c09c8b` (cache `ssds-derivation/18` at `55f67eaa`, branch `claude/end9`; SD-274 decides its reach); revision 16: I12 aligned to catalogue §11.3 (lint) and detailed at L7f (gate-lift plan R118-R127); revision 10: I10's late-revert coordination answered only by `AMEND` (SD-176, C30 (a), amending SD-168's table), the fence decision for a non-item admission (SD-177, C31 (a)) and its late revert (SD-178, C32 (a)); revision 9: I7's step-8 selector aligned to catalogue §8.3 step 8's wording (any admitted realization's reads) and its comparison to the gate-lift plan's R65 (L5's detailing re-check SC2); revision 8: I7's step-8 population amended by SD-172 (C28 (a), stakeholder record item 111, after L5's detailing check's SERIOUS CHALLENGE SC1); revision 7 (5efbdfc7): C18-C24 accepted as SD-164 to SD-170 (stakeholder record item 109); revision 7 repaired the bounded re-Review of 0ddd3ff4 (Codex NO-PASS on W1 only, a misstated residual; V1-V3 closed; no SERIOUS CHALLENGE; §11); revision 6 repaired revision 5's narrow re-check (NO-PASS RB2, a misstated pre-existing residual; §11); revision 5 repaired RB1; revision 4 repaired revision 3's re-check (NB1-NB2); revision 3 repaired revision 2's different-family Review (Codex NO-PASS V1-V3, no SERIOUS CHALLENGE); revision 0 (c630d616) NO-PASS (B1-B6), revision 1 (eb7c259a) narrow re-check NO-PASS (NB1-NB4), both repaired; revision 2 (2ec77409) narrow re-check PASS, D1-D6 carried to detailing (§11); not accepted"
created_date: 2026-11-06
governing_workplan: workplans/active/SSDS-8.0-G2-GATE-LIFT-PLAN.md (revision 32, §4.5; SD-163, stakeholder record item 108)
governing_architecture: orchestrator/docs/ssds-8.0-architecture.md (accepted at G1, SD-50; amendments A1-A11) and its catalogue orchestrator/docs/ssds-8.0-mechanism-catalogue.md
decision: "SD-163 (\"One design with L7\"): design L4 to L7 together before any is detailed or built"
d4: not authorized by this document; L4 to L7 are detailed and built from it only after its checks, its Review and the stakeholder's confirmations (§6)
---

# SSDS 8.0 G2 integration design (gate-lift steps L4 to L7)

**Revision 21 — bounded bookkeeping repair after the Claude check of revision 20; end-10 semantics remain accepted under SD-282 (stakeholder record item 149; C-F5B-1 option A).** On `ssds-rules/4`, an
admitted effective whole-item `PARTITION` ends the whole item's pending candidate at the partition's position:
end 10, **execution partitioned**, an irreversible latch keying no decision. For a whole candidate admitted later
while that partition is in force, the coordinator's reading of SD-282 latches at the candidate's own admission,
on the earlier partition record (I1); this is a reading, not a new stakeholder decision. Required parts, retained work,
objections and item-level review keep their routes; no further whole-item task is dispatched while execution
remains partitioned. A later R1 invalidation can reopen the decision (SD-175), but cannot revive this candidate.
I1 details the end and its build obligations; I4/I6 and §10 carry its consequences. Revision 18's accepted
precedence, `CONTRACT` inheritance and end-3 freeze exception are unchanged. The earlier scratch construction
establishes the historical pending-work window at the detailing baseline. The detailing recheck at `0e618940`
passed; end 10 is now built at `0e98e8af`, with the lifecycle model at `a07ffe78` and the test-only B1 repair at
`8f87c3b3`. The Codex build review was NO-PASS B1, followed by a bounded PASS recheck. Section 10 records the
qualified window closure and its limits; the evidence routes are in §6. Earlier end-10 “owed” statements in
the revision-19 build contract and historical account describe pre-build obligations; their present closure is
bounded by these receipts and §10's limits. This bookkeeping revision awaits its documentation check; it creates no new
semantic, D4, gate, integration or production acceptance.

```text
STATUS:      ACCEPTED FOR DETAILING, revision 9 (I7's step-8 selector to catalogue §8.3 step 8's wording); revision 8 (I7's step-8 population, SD-172, record item 111); revision 7 (C18-C24 as SD-164 to SD-170, record item 109). Drafted from the two read-only surveys and the four failed checks of
             gate-lift plan revisions 29-31. Revision 0's same-family check was NO-PASS (B1-B6); revision 1
             repairs each (§11); revision 1's re-check was NO-PASS
             (NB1-NB4), repaired in revision 2, whose re-check PASSED (D1-D6 carried to
             detailing). Revision 2's different-family Review was NO-PASS (V1-V3); revision 3 repairs
             each (§11); revision 3's re-check was NO-PASS (NB1-NB2), repaired in revision 4, whose
             re-check was NO-PASS (RB1), repaired in revision 5, whose re-check was NO-PASS (RB2, §10's
             statement of a pre-existing defect), repaired in revision 6. The bounded re-Review of
             revision 6 closed V1-V3 and was NO-PASS on W1 (§10's D7 overstated), repaired in revision
             7. No code changes.
GOVERNING:   SSDP 7.2.1. Release identities: PROTOCOL-RELEASE-STATE.yaml.
SCOPE:       Every mechanism an integration reaches: the pending candidate and its ends, the head moving
             under it, re-attestation, the rebase and the integration commit, the integrating request's
             validation, frame evidence and no collateral regression, the integration entry, the
             publisher, fences and settlement, adoption at integration.
SERIOUS CHALLENGE: none confirmed. Batch 7's B3 (catalogue §4.1 against §13.6 and SD-77) has a reading
             that reconciles the three texts (I3); it goes to the stakeholder as C20, with the
             SERIOUS CHALLENGE route as its alternative. S-14 stays open until A12 is accepted (I11).
CONFIRMATIONS: C18-C24 (§6), each accepted at (a) as SD-164 to SD-170. Each recommends one option and states the others fairly.
REAL LEDGERS: none reached. F1 (GR13) refuses every candidate and TASK_RESULT on a real ledger, and the
             production composition wires none of the writers this design adds (§8).
```

## 1. Why one design, and how to read it

Four same-family checks failed in a row on integration-time machinery (gate-lift plan §4.4): batch 6 revisions 0 and
1, L4's detailing (revision 30) and batch 7 (revision 31). Each repaired one layer and exposed the next, because the
mechanisms interact:
- structure (`Σ_n ⊕ Δ_Σ(X)`);
- contract resolution (SD-77, R24);
- conformance;
- the item's pending candidate;
- `REVIEW(X)`'s derivation;
- Admission's merit codes (F35);
- the commit that carries the merged tree.

This document designs them together, end to end. §3 walks one candidate through its life. §4 states each mechanism
(I1 to I11) with what it realizes, what it reads, where it departs from text, and which earlier blockers it closes.
§5 lists every accepted text it touches. §6 lists the decisions owed to the stakeholder. §7 maps the mechanisms onto
the plan's steps L4 to L7. §9 tracks every earlier blocker and note to its answer.

Conventions:
- `B`, `C` and `A` are the transformation's own base, candidate and adoption set (catalogue §7.1).
- `B_n` is entry `n`'s base, the observed head it is appended on (§22.1: "for an admission, `obs = B`").
- `E_n` and `T_n` are the expected head and observed tree (§5.2).
- "Frame structure" is `Σ_n ⊕ Δ_Σ(X)` (§7.2).

## 2. Inputs

**Accepted texts:**
- Manual §5.2, §5.10 (b), §7, §8.3, §8.6, §9.1, §10.4, §11.5, §18.1, §18.3-§18.5 and §22;
- catalogue §1.2 (write set), §1.8, §4.1, §4.3, §5.2, §6.3, §7, §8.1-§8.6, §9.1, §10.2-§10.4, §11.5, §12.2-§12.3, §13.4,
  §13.6, §13.7, §21 and §22;
- Phase F's rows 5e, 5f, 6f and 6g, and readings F33-F42 and F73;
- SD-26, SD-36 to SD-40, SD-69 to SD-73, SD-77, SD-106, SD-117, SD-159, SD-161, SD-162 and SD-163.

**Settlements and readings:**
- the round's S-8 (the adoption element and its rebase rule), S-11 and S-13 (decided by texts), S-12 (SD-162) and
  S-14 (SD-161);
- the gate-lift plan's R32 (a result's `A`) and R36 (C11 per record).

**Carried, not settled** (each is answered in §9):
- batch 7 (S-15 to S-17) and its check's B1-B5 and N1-N8;
- the withdrawn L4 detailing and its check's B1-B4 and N1-N10;
- the L4 survey at `1ac4ee3c`;
- the L5-L7 survey at `b17707c5`, with its twelve gaps.

**Also read:** the A12 draft, revision 1 at `4e08aa7e` on branch `claude/agitated-gould-7073dc`. It is not checked,
not Reviewed and not merged here. I11 states how it composes with this design.

## 3. The life of a candidate, in one walk

1. **Result.** An implementer's task ends with a `TASK_RESULT` `x` submitting `X = (B, C, A)` (§11.5 (1)). Admission
   admits it records-only, and `id(X)` and `X`'s enactment are fixed (§7.1, §5.2). The Dispatcher runs the contract's
   required executions on `C` through a designated runner (frame `X`). Conformance is derived.
2. **Review.** Once conformance is clean, `REVIEW(X)` is ready. A reviewer's judgments declare frame `id(X)` and name
   `x` in a `record` entry (§4.3).
3. **The head moves while `X` is pending** (I1). Derivation classifies each head move against `X`:
   - **An own-unit move** (I2) ends `X`. The item takes its next iteration. `REVIEW(X)` and its revalidations stop
     being derived.
   - **A context move** that leaves `x` or a review non-current derives `REVALIDATE`, the task result's first (I3, I4).
     A re-attestation `x2` of the same `X` becomes `X`'s current result, and the review is then revalidated naming `x2`.
   - **A contract tightening** (R1) also stales `x`. The re-attestation binds the tightened revision (I3).
   - **An unrelated move** changes nothing.
4. **Ready to integrate.** Once the claimed obligation's discharge would hold on `X` at head `n`, the Dispatcher works
   out the integration Admission would perform there (I5):
   - **If the merged change is empty,** the integration is of `X` itself and admits `C_n = E_n` (§10.4), whether
     or not the head moved.
   - **If `E_n = B`,** the integration is of `X` itself and admits `C`.
   - **Otherwise** it is of the rebase `X'_n = (E_n, C'_n, A)`, where `C'_n` is the one deterministic integration
     commit with tree `merge3(tree(B), T_n, tree(C)) = M_n(X)`.

   The rebase is in `X`'s enactment (§5.2) and counts `X`'s records where their entries hold in its frame (§7.6, F33).
   Where conformance or another obligation's evidence needs runs on the merged tree, the Dispatcher materializes
   `C'_n` and runs them there, in frame `X'_n` (I7). Those records carry the rebase frame, which Admission checks at
   step 2. For an empty change at a moved head the runs are on `E_n` itself, in frame `X` (I7).
5. **Integrating request** (I6). It names `X`, is bound to the producing task, claims its obligation and carries no
   records.
   - Admission first reconciles the integration head (step 9's observation, the pending publication, I9).
   - It then validates the integration of `X`'s enactment at the head it holds: itself if the change is empty or
     `B_n = B`, else the rebase onto `B_n`, computed by the same function.
   - A head move during validation is an absorption and a revalidation, so there is never a `HEAD_MOVED` (SD-162).
   - Merit failures end `X` (F35). Waits leave it pending.
6. **Integration entry** (I8). One entry carries `integrates` (the integrated transformation, from which derivation
   reads `X`, I5), `adopted_deltas`, `base_commit = B_n` and `admitted_commit = C_n`, the commit carrying `M_n(X)`.
7. **Publication** (I9). Once a witness quorum holds the entry, its incarnation compare-and-swaps `B_n -> C_n` at most
   once. Every other outcome follows §22.3: published, overtaken, or fenced after the takeover wait.
8. **Fence** (I10). A fenced admission is settled once some later entry observes a head other than `B_n`. The human's
   decision is admissible only then (`NOT_SETTLED`), and the item's route follows it (§10.4 route 1).

## 4. Mechanisms

### I1. The pending candidate and its ends

**Definition.** A pending candidate `X` of item obligation `o` is the candidate of a task result admitted for `o`
that has not ended (catalogue §10.4's definition, "neither integrated nor refused", with its ends made explicit).
`X` **ends** at the first of these, each a function of the ledger:
1. **Integration:** an admitted integration of `X`'s enactment (`OBLIGATION_REENACTED` thereafter, SD-26).
2. **Merit refusal:** an integrating request refused on merit codes only (F35, kept as built; I6 lists the codes).
3. **Own-unit move** (I2): at some admitted head from `x`'s admission on, the head changed a unit of `Δ(X)`.
   Under a live freeze (end 3a's `FREEZE_*` wait) `D_n[X]` does not exist and end 3 is not read. An own-unit move
   admitted under it is read at the first head after the lift where `D_n[X]` exists, as end 3 there, before end 9
   (SD-278, stakeholder record item 147). Since I2's predicate compares that head with `tree(B)`, a move reverted
   before the lift is not seen; the lifecycle model holds that event (`own_unit_reverted`, with the refuted
   reading `sees_reverted_move`).
3a. **No frame** (revision 1; check B1): at some admitted head from `x`'s admission on, `D_n[X]` does not exist with
   some structural finding other than `FREEZE_*` (so a freeze together with another finding is this end): the merge
   conflicts (anchor lines, ungoverned paths and every other both-sides change
   included), or `Δ_Σ(X)` is ill-formed there (§1.9, mode consistency, SDG integrity, relation and cycle legality).
   Catalogue §7.4: "Without a clean merge or well-formedness there is no frame, no record in it can be current, and §11
   routes a new iteration." A latch, as end 3.
4. **An iteration route of `X`'s current result** (I3): the current result's outcome is not `COMPLETE`; or `X`'s
   conformance has a `VIOLATION` or `DISCREPANCY` (in any template: `CONFORMANCE_FAILED` is a merit, F35) or a
   result-intrinsic `INCOMPLETE` (below); or a standing adverse review of `X`, or a standing adverse prospective
   acceptance in `X`'s frame of a subject its enactment condition needs (revision 2; re-check N-d), exists.
   Each takes §10.4's ordinary route: the next iteration within budget, else `COORDINATE(plan)`; a `DISCREPANCY` or
   an out-of-scope finding goes to `COORDINATE(plan)`; a `BLOCKED` result goes to its blocker report.
5. **Out of scope:** `X`'s effect-keyed write set at `n` (§1.2) is not within its item's current write scope, by
   whatever cause: an R1 tightening (§13.4: `write_scope` tightens by subset), or a head structural change (a rename,
   split or new unit) that changes how the scope or the write set resolves (check N4). Its next iteration follows.
6. **Gone:** the obligation is no longer derived. An R2 amendment derives a new obligation (§10.4), and the old
   candidate is refused at integration (step 7).
7. **Adoption lost** (only once A12 is accepted; check B2): a delta of `A` is no longer its key's current delta, or the
   adoption condition can no longer come to hold (A12's point 8: no independent `ABSORB` can still stand in `X`'s
   frame). The next iteration follows. Until A12, adopting integrations are refused outright (I11).
8. **Unbindable** (check N7): the producing task's envelope no longer verifies under an issue key in force (the key
   was retired or rotated). The integrating request must be bound to that envelope (§11.5 (3)), and a retired key
   authenticates only never-lost records (§8.3 step 3). So no integration of `X` can authenticate, and the next
   iteration follows. Its cost, work lost at each key retirement, is disclosed (§10).
9. **Judged content moved** (revision 17; SD-268 (b), stakeholder record item 145): at some admitted head `k` from
   `x`'s admission on, `D_k[X]` exists and the support check fails there. That is, the content the state at `k` gives
   `X`'s work in its scope is not `W` of `id(X)` when the two are compared by content and containment under one
   structure, the guard included (SD-268 (a); Manual §1.5, §5.10 (b); built as `Judgments.same_work_content`, which
   `supports_integration` reads on `ssds-rules/4`). The guard counts a head change that moves `X`'s bytes into a unit
   of another domain or kind as a change. It reads each judged byte's owner in `tree(C)` and in the state being
   integrated, `M_k(X)`, so an owner whose terms resolve only at the head (an anchor the head adds) is seen.
   **Reach** (SD-274, stakeholder record item 146: option A; check N1): the guard reads every byte of `W`, not only
   the bytes `X` wrote. So where `W` holds a composite that `X` changed (a subject with a prefix scope, say), any
   concurrent carve of another kind anywhere inside it ends `X`. Its churn is disclosed (§10). No passing review of
   `X` can then support an integration of it: Manual
   §5.10 (b) says that "the judgment does not support that integration, and the item takes a new iteration", and
   §8.3 step 7 says that such an integration "is refused as a new iteration". So the next iteration follows (catalogue
   §10.4). A latch, as end 3.
10. **Execution partitioned** (revision 19; SD-282, stakeholder record item 149): an admitted, counted, lint-valid
    whole-item `PARTITION` governs execution while a whole candidate `X` is present and has not already ended.
    End at the first such ledger position `p`, recording `("10 execution partitioned", p, partition_record_id)`:
    the partition's admission if `X` was already pending, or `x`'s own admission if a valid whole-item partition
    is already in force (the coordinator's reading of SD-282, detailed below). The record is the admitted
    `COORDINATION_DECISION` record with outcome `PARTITION`, not the decision obligation it answers, its task's
    result, a Git head or a part integration. No content move, review or frame is required. The whole obligation
    survives; the end keys no decision and gives no whole-item re-dispatch. Its per-position order, historical
    latch and consumers are detailed below. This end applies only on `ssds-rules/4`.

Ends 3, 3a, 5, 7, 8 and 9 are derivation's latches for merit refusals the integration would meet. End 10 adds
an execution-ending event, not a new F35 merit code. Each is read before the Dispatcher submits, so that no
candidate waits on an integration Admission must refuse (§10.3). Admission reads the same pending state at
step 7 (I6), so an integrating request that races an end is refused and no ended candidate integrates (check
N14). Never-lost records and their independently owed routes remain subject to their own admission rules.

**Partition window: decided, build owed (SD-282).** The as-built case (b) below leaves `X` pending after a
partition makes its integration permanently inadmissible under the unchanged contract. I1's latch purpose does
not justify that window. End 10 closes it at `p` once built and qualified, including under a live freeze; for a
late whole result, `p` is its own admission under the coordinator's reading below. The as-built behavior is
retained below as evidence, not as an accepted exception or an open choice.

**A freeze waits** (C19). A blocking challenge on a subject whose structure `Δ_Σ(X)` changes makes `D_n[X]`
not exist (§7.4 lists "source and destination challenge freezes" among the well-formedness checks). But the freeze
is the head's state, and it lifts when the challenge is resolved: a new iteration changing the same structure would
meet the same freeze. So, as F35 reads `FREEZE_*` for Admission, the freeze alone leaves `X` pending; an
independent end 10 still ends it. While it remains pending, `REVIEW(X)` and every `REVALIDATE` about `X` are
shown waiting on the challenge's `ADJUDICATE(c)`, and none is dispatched. Once the freeze
can no longer lift, because the subject's current revision is `REVOKED`, end 3a applies. This departs from
§7.4's "§11 routes a new iteration" for a freeze only. It goes to C19 with its alternative (end 3a covering freezes
too) and to the SD-120 batch.

**Waits, not ends.** Conformance that is `INCOMPLETE` because of the state, not because of the result, leaves `X`
pending, with its restoring route derived (§10.3):
- missing or stale required evidence, which takes `REALIZE`, `RERUN` or `READING`;
- a stale HAS, which takes `REVALIDATE` (I3);
- a check execution whose basis moved, which is rerun (I7).

Conformance's templates split into two kinds:
- **result-intrinsic**: the `HARD` templates that read only the result and its contract (`slots_filled`,
  `outcome_consistent`, `citations_support`; step 7). These are fixed facts of the result, so their `INCOMPLETE`
  takes the iteration route at the result's admission, as built.
- **state-dependent**: every other template.

**Realizes:** catalogue §10.3 (no stranded obligation), §10.4 (the ordinary routes, "never discarded by a
re-dispatch") and §11.5 (3).

**Reads:**
- End 3 is a latch over admitted history, not a state. A revert does not revive `X`, which would leave two live
  candidates once the next iteration's task is in flight. That is catalogue §10.4's "a rebase over a change to one
  of the candidate's own changed units ... is a new iteration", read as an event.
- End 5 is the `AUTH_WRITE_SCOPE` merit that the integration would meet, moved earlier so that no `REVALIDATE` is
  derived that no admissible answer can satisfy (§10.3).
- End 3a reads §7.4 as written. A freeze's wait is the one departure (above).
- Ends 7 and 8 are this design's: no text names them, and each prevents a strand the texts would otherwise leave.
- **End 9** (revision 17) is §5.10 (b)'s and §8.3 step 7's new iteration. It is moved earlier, as end 5 moves
  `AUTH_WRITE_SCOPE`: it is the `STALE_RETAINED` merit refusal the integration would meet (I6). So no `REVIEW(X)` or
  `REVALIDATE` about `X` is derived that no admissible answer can satisfy. Catalogue §10.4's last paragraph derives
  such an obligation "only while what it judged can still be current", and I4's "after `X` ends" stops each.
  - It reads no review: the support check is a fact of `id(X)` and the state at `k`, so the end fires whether or not
    a review of `X` exists.
  - It does not fire where the head only relabels `X`'s work: a byte-preserving refinement, a term-only rescope, a
    new unit over bytes `X` created, or a rename. There the old review supports `X`, or a re-review can answer its
    `REVALIDATE` (I2's bullets, I4; SD-268 (a)).
  - It is read where the repaired check is, on `ssds-rules/4`. `ssds-rules/1` to `/3` are frozen (7a-R1, SD-229):
    they keep the built label comparison, and with it SC-F-REBASE-REVIEW-1's unbounded wait, which this revision
    does not change. How that is disclosed at L10 is not decided here. **Proposal:** disclose it with F-REVAL-1's
    (SD-267).
  - **Precedence** (revision 18; accepted by SD-278, stakeholder record item 147, since SD-268 (b) decides no order;
    the build check's N1): the number 9 is
    a label only. At each admitted head `k`, end 9 is read **last**: after end 3a (a freeze that can no longer lift
    included), end 3, end 5, end 8 and end 4, a `CONTRACT` candidate's added ends (I12, read as end 4) included. Where
    any of them holds at `k`, that end is recorded and end 9 is not, so end 9 names only a move no other end names.
    The reasons:
    - End 4's routes key decisions: an adverse prospective acceptance's `COORDINATE(plan)` (R39), a spent revalidation
      budget's (I3). End 9 keys none: it takes the ordinary next iteration. Read before end 4, end 9 would pre-empt
      those routes on a same-head tie. The build check's probe P5 forced such a tie: with end 9 first it recorded
      `9 judged content moved` and route `re-dispatch`, in place of `4 adverse prospective acceptance` and
      `COORDINATE:acceptance:<rid>`. The iteration count is the same either way.
    - Against end 8 only the label differs: both take the next iteration, so one rule covers both.
    - Revision 17's "after ends 3 and 5" and "end 9 names only a move the earlier ends do not" already read this way.
      This revision states it for every end read per head. Ends 1, 2 and 6 are not read per head. End 7 is inert
      until A12 (I11); its order against end 9 is to be stated when A12 lands.
  - **Under a freeze** end 9 is not read: `D_k[X]` does not exist there (the definition's "`D_k[X]` exists"; C19's
    wait), even where the support check would fail. Once the freeze lifts, end 9 fires at the first head where the
    check fails, unless another end holds at that head first.

**End 10: historical latch and build contract (revision 19; SD-282).** This is a bounded extension of I1,
not a change to the content-support predicate, item identity, partition lint or composite routing.

- **Event and owner.** Extend the existing `PendingReading.candidate_end`/`_end_at` derivation owner
  (`derivation/items.py`) through the whole-item holder, with no independent consumer-side partition filter.
  Let `a` be `x`'s admission position. At each admitted position `k >= a`, resolve that same whole obligation
  in the historical state at `k`. Read its counted, lint-valid partitions there, through
  `ItemObligation.partitions` and the counting/lint owners it uses (`Items.counts_for`, `_valid_partition`,
  `Items.partition_spec`). A whole-item partition has `replaces is None`; a part's re-partition is not a
  whole-item partition. Read only `/4` states and partitions admitted under `/4` (Reach below). A qualifying
  partition's own admission position `q` may precede `k`: require `q <= k`, not `q == k` or `q >= a`.
  `p` is the first such `k` at which `X` has not already ended and no earlier same-position end wins.
  Thus for an already-pending `X`, `p` is the partition's admission; for a result admitted with a valid
  whole-item partition already in force, `p = a`, even when `q < a`. The latter is **the coordinator's reading
  of SD-282**, recorded in the repair handoff after Claude's `51487850` B1 and reported there as being conveyed
  to the stakeholder; it is not a new decision or acceptance by this detailing. It ends every whole candidate
  that the valid partition leaves unable to integrate, without inventing a pre-admission candidate lifetime
  or changing Admission to refuse the late result.
  If multiple whole-item partitions qualify at `p`, choose the first by `(partition admission position,
  partition record id)`, ascending; in one entry this selects the lexicographically smallest record id.
  This pins `ItemObligation._discover`'s existing `sorted(found, key=lambda p: (p.position, p.decision))`
  at `a80a8577`; owned case 3 below must qualify the tie through that real owner, not container order.
  `Partition.decision` is the partition **record id**, despite its field name. Preserve it in the end tuple
  for provenance only: it is not a new coordination key, task result or latest part-split id. Rejected,
  uncounted, lint-invalid, already-invalidated or another item's partitions do not qualify at `k`.
  Do not infer the event by parsing prose or by a Git-head change.
- **Historical, not current validity.** Read partition validity in the state at `p`, including when `p = a > q`,
  not merely at `q` and never under the latest contract or latest active partition. A partition invalidated
  before `a` cannot end a newly arriving candidate solely because it was once valid; one valid at `a` does end
  it, even if invalidated later. Preserve both ruleset bounds in Event and owner. The candidate scan must include
  records-only admitted positions. Once recorded, `("10 execution partitioned", p, record id)` survives
  re-partition, R1 invalidation, part progress and completion. Do not
  rediscover the origin solely through today's `partition` property: that can be absent after R1, or name a
  newer part's split. The historical read must not depend recursively on this candidate's `pending`, `route` or
  `candidate_end`; preserve one latch owner. This detail adds no new persisted ledger record.
- **Order and freeze.** Preserve any end at an earlier position. At one position keep the existing order:
  end 3a, end 3 when its frame exists, end 5 when its frame exists, end 8, end 4 (including I12's added ends),
  **then end 10, then end 9**. Thus existing same-position ends retain their labels and decision routes, and
  SD-278's end 9 remains last. A live `FREEZE_*` wait alone is not an end; end 10 is read even while it holds,
  because partition admission needs no candidate frame. End 3a still wins for a non-liftable freeze or another
  no-frame cause at that same position. A part integration at a later `k` cannot replace end 10 with end 3 or 9.
  Without a partition, revision 18's end-3/end-9 freeze and precedence behavior is unchanged. End 7 remains
  inert until A12; its activation and ordering stay with that owner.
- **Reach.** Only the whole item's candidate ends this way. Do not apply it to its surviving parts or to a
  principal's `CONTRACT` candidate merely because those share `PendingReading`. Superseded parts retain §13.7's
  existing required/not-required rule; I12's accepted inheritance of end 9 is unchanged. No end 10 on frozen
  `/1`–`/3` (7a-R1, SD-229); do not reinterpret their earlier partitions as `/4` events. This introduces no
  ruleset-adoption mechanism or retrospective migration.
- **Consumers.** `pending(X)` becomes absent at `p`. I4 stops pending-only `REVIEW(X)` and the result/review
  `REVALIDATE` routes. `Workflow._frame_evidence` stops selecting routes for `X`,
  `frame_evidence_population(X)` is `None` (not an empty live population), and `CheckExecutor.runs` selects no
  check run for `X`. `integration_due` fails its `pending` condition, so the Dispatcher submits no integration
  and issues no pending-only task for `X`. Candidate work already in flight is not erased; its later returns
  meet ordinary Admission rules, including never-lost salvage. End 10 grants no new admission permission.
  The existing step-7 pending check refuses a racing whole-`X` integration `OBLIGATION_PREDICATE_UNMET` while
  the whole remains open; other applicable refusal codes still accumulate. F35's merit list is unchanged.
- **Continuing work.** The whole obligation, work key, plan acceptance and scope survive. At the fixture's `p`
  the route is `partitioned:<partition_record_id>`; later it follows §13.7's composite route, including required
  parts, item-level review and eventual discharge, not a permanently frozen route string. Retained integrated
  work, discharged parts that later drift, objections and their independently owed decisions survive. A
  standing adverse answer keeps `REVIEW(X)` as `REFUSED` under R47, including a never-lost late answer; stopping
  pending work does not discard that record or its finding routes. Evidence/check work independently required
  at the admitted head, for parts or for other candidates continues under its own conditions. No extra whole
  iteration is charged by partition admission. If an R1 invalidates the partition, SD-175/C27(a) reopens the
  principal's decision and retains discharged parts; it does not revive `X`. Subsequent whole work under the
  amended contract needs a fresh candidate.
- **Cache.** The build bumps `DERIVATION_VERSION` (`derivation/history.py`) and its literal expectations to the
  next unused identity after the merged baseline (`ssds-derivation/19` at this detailing's `a80a8577`). Reserve
  no fixed successor while slice 2a is concurrent. Old cache identities must not reuse a pre-end-10 pending
  reading; qualify the existing cache rejection/rebuild path. No schema/ruleset version bump is implied.
- **Owned regression expectations.** The separately authorized F5(b) build owner adds signed-fixture tests in
  `orchestrator/tests/ssds/test_phase_g_judged_content_moved.py`, with expected values written from SD-282 and
  this I1 contract, not copied from the implementation's output. Correct its "owed, unestablished" docstring:
  construction and lifecycle acceptance are established; only tests actually added and passing are
  regression-covered. The model and production-consumer qualifications remain distinct. Required cases:
  1. **At `p`:** support still true, Git head unchanged, whole obligation still derived;
     `candidate_end == ("10 execution partitioned", p, partition_record_id)`, `pending is None`, route exactly
     `partitioned:<partition_record_id>`, unchanged required parts and iteration count. Exercise an unreviewed
     `X` and a reviewed `X`, with no attempted integration needed to latch. Negative controls: invalid/refused
     and unrelated partitions, a part re-partition, and an unaffected `CONTRACT` candidate.
  2. **Later heads:** outside-`Δ(X)` and inside-`Δ(X)` part integrations both leave the same complete end tuple;
     the separate case (a) controls still end at 9 and 3 respectively. Re-partition and an R1 invalidation before
     any part integration must preserve `p` and its record id, even with `partition is None` after invalidation;
     exercise retained discharged parts as well. Require the invalidation to leave `X` otherwise viable (no
     competing end 5), so the no-revival assertion actually distinguishes the latch from suspension. The
     decision reopens under SD-175; no old-`X` pending work returns. An R2 replacement keeps the old obligation
     gone. Later completion takes the composite to discharge without reviving or relabeling `X`.
  3. **Order/freeze:** partition under a live freeze ends at `p`; lifting it, with or without a reverted own-unit
     move, cannot revive `X`. Same-position ties with earlier ends keep their labels/record keys; a tie with end
     9 selects 10, including at a late result's admission. Retain revision 18's no-partition
     freeze/own-unit-revert and `CONTRACT` controls. Add two counted, lint-valid whole partitions admitted in
     one entry: expected end record is `min(record_ids)` at the common qualifying position, regardless of
     their supplied order; assert real `_discover` returns ascending `(position, decision)` and the latch
     selects the first whole partition, not the last/active split or a part's split. Reversing discovery input
     must not change the tuple. A forced tie may isolate the end owner, but cannot substitute for exercising
     real partition discovery or for real Admission of the records-only partition.
  4. **Consumers, positive before/absent after:** before `p`, actually derive an unanswered READY `REVIEW(X)`;
     in a companion reviewed trajectory stale the result and review by an admitted context move and derive
     result `REVALIDATE` READY and review `REVALIDATE` WAITING on it. At `p` those pending-only obligations are
     absent. Construct a non-empty frame-evidence population and a selectable evidence route through
     `Workflow._frame_evidence`, and a missing runner-read check selected by `CheckExecutor.runs` with its
     provider/key/budget conditions satisfied. After `p`, population is `None` and neither consumer selects
     `X`; a previously selected check is no longer runnable on the new support. Include positive part/other
     candidate or admitted-head controls so blanket evidence/check suppression fails. Pin `integration_due`
     with `pending` unmet and no whole-item issue/submit in the Dispatcher, while required part work remains
     eligible. Keep a standing adverse review as `REFUSED` and its still-owed finding route, including a late
     never-lost answer. **The positive frame-evidence and check-run routes are blocking build tests:** the
     earlier empty population and code reading do not cover them, nor does a model stand in for them.
  5. **Admission races:** in the unchanged construction, the whole integration at `p` is rejected with
     `{OBLIGATION_PREDICATE_UNMET}`; after either part integration the set is
     `{OBLIGATION_PREDICATE_UNMET, STALE_RETAINED}`. Use real Admission with no pending predicate mocked. Once
     every required part and item-level review discharge the whole, a further whole claim is refused
     `OBLIGATION_DISCHARGED` (with any independently applicable codes); completion is an owed test, not a
     previously executed probe. Neither refusals nor late passing returns reopen pending work.
     **Late whole result (B1):** issue a whole task before a valid partition is admitted at `q`, then admit its
     result `X2` at `a > q` through real signed Admission. With no competing end, expect `ACCEPT` and empty
     reasons/refusals, the result retained, and `candidate_end == ("10 execution partitioned", a, partition_record_id)`;
     `pending is None`, no pending-only `REVIEW(X2)` or revalidation/frame/check selection, `integration_due`
     has `pending` unmet, and the composite route/parts survive. Neither refusing the result nor reporting
     end position `q` passes this case. Include the realistic in-flight path: integrate `Z`, admit a separate
     change that makes whole-item drift re-dispatch eligible, issue its whole task while that route is READY,
     then admit the human's out-of-scope never-lost `NO_PASS(Z)`, the principal's partition, and finally the
     task's result. Pin the actual pre-objection route/readiness and issued envelope; issuing only while
     `COORDINATE:finding` holds (the checker's B1 fixture) does not qualify Dispatcher eligibility. Keep the
     result otherwise viable so end 3/9 cannot mask end 10. After a later R1 invalidation or part integration,
     keep the same complete end tuple. Conversely a partition invalidated before `a` must not cause end 10;
     other ends and eligibility remain governed by their existing rules.
  6. **History/cache and compatibility:** cold and warm derivations agree before/at `p`, before/at both part
     integrations, and before/after re-partition and R1 invalidation. Assert the whole tuple, pending state,
     routes and consumer populations, including a replay whose current split no longer names the original
     record. Include cold/warm reads before/at the late result's `a` and after later invalidation; there is no
     end for that candidate before its admission. Verify old-cache rejection and fresh-checkpoint parity.
     Pin `/1`–`/3` without end 10, preserving their as-built partition window and existing content/end behavior, not applying `/4` expectations to them.
- **Mutants owed to that build:** remove end 10; sample only Git-head moves; gate 10 on a frame (miss the freeze);
  read only partitions admitted at or after the candidate result (B1); backdate a late candidate's end to `q`;
  count a partition invalidated before `a`; choose the last/reverse-ordered same-entry partition (N2);
  read current rather than historical partition validity; replace its origin with a later partition's record;
  use A′ (revive after invalidation); apply it to parts/`CONTRACT` or `/1`–`/3`; put 10 before keyed end 4 or after
  9; dispatch a new whole iteration; retain pending-only frame/check selection or suppress legitimate part/head
  work and never-lost adverse routes. Each must fail an owned expectation above; record the mutation and the
  discriminating assertion. Existing end-9 mutants remain owed/covered on their own terms.
- **Model owed to that build:** extend `qualification/ssds80/models/lifecycle_l4.py` and `cases_gl_l4m.py`, run
  through `run_models.py`, and independently recheck. Add an explicit partition event with position/record
  provenance and whole-versus-part execution state: `support_fails` cannot represent `p` because support still
  holds there. Cases cover 10 at `p`, a result arriving after `q` and ending at its own admission `a` on that
  partition's record, the pre-`a` invalidation negative control, no whole pending work/dispatch, retained part
  and item-review routes, no-progress parts, later inside/outside part integrations, re-partition, R1 invalidation without revival,
  same-position precedence, freeze/lift and frozen systems. Retain existing end-9 and own-unit-revert cases.
  Keep a separate whole-integration-admissibility oracle (from the composite predicate and step 7), never
  infer admissibility from a READY review with an admissible answer. Model the as-built no-end window as a
  refuted reading for `/4`, with a repeatable no-part-progress trajectory; a generic no-strand result must not
  hide it. Refute drop/state/current-partition/wrong-route/wrong-order/freeze suppression readings. Bound and
  report enumeration coverage; the model remains design evidence and does not exercise real consumers.

**Build closure remains owed.** The coordinator assigns the F5(b) build and L10 roles (recheck N4). This
one-file detailing implements none of the above tests, mutants, cache or model changes. The build must be
separately authorized, completed and independently checked; until then §10 keeps the as-built disclosure.

**The build of end 9** (revision 17 stated it as owed; built on `ssds-rules/4` at `76c09c8b` under SD-274; revision
18 corrects its order and its tests, marked below):
- **Where:** `PendingReading._end_at` (`derivation/items.py`), at a head where `frame.no_frame is None`, last among
  the ends (the precedence above). When the system in force at `k` is `ssds-rules/4` and
  `not Judgments.same_work_content(X, k)`, the end returns `("9 judged content moved", k, None)`. The check has one
  owner: the function part (a) built, which the support check and the review minimum's coverage already read on
  `/4`. It depends only on `id(X)` and the history up to `k`, so the current state's judgments read it at `k`.
- **`CONTRACT` candidates** (I12): `ContractCandidate` inherits `PendingReading._end_at`, so end 9 built there also
  ends a principal's pending `CONTRACT` candidate. **Accepted** (SD-278, stakeholder record item 147, beyond SD-268
  (b)): that
  is intended. The candidate's later integration is not on the one-request path, so it reads `review_codes` and
  with it the same support check. Without end 9 it keeps the same strand. This adds end 9 to the ends I12 reads
  (revision 16: "I1's ends 2-6 and 8"). The one-request path is untouched, since no `REVIEW(X)` precedes it (R120).
  - **The expected end** (revision 18; the build check's B1). In the built member the head carve is a one-request
    `CONTRACT` integration of another item of the same plan (a principal's write scope is its plan's units, §12.3,
    R118). It declares a nested subject of another kind over plan bytes the pending `X` wrote. On `/4` that carve
    records **end 9**. The candidate's own end 4 ("result stale", "review lost", "state `INCOMPLETE`") does not hold
    at that head, because the carve keeps every revision that the result's and the review's basis entries name.
    Where a `CONTRACT` candidate's end 4 does hold at the same head, that end 4 is recorded and end 9 is not (the
    precedence above). In both cases `X` ends at the carve's position and `CONTRACT` is `READY` again.
  - I12's adoption of end 9 is accepted (SD-278); it is built as inherited.
- **No new Admission or Dispatcher code:**
  - step 7's pending-candidate check already refuses an ended candidate's request `OBLIGATION_PREDICATE_UNMET` (I6
    (3));
  - `integration_due` reads `pending`;
  - `REVIEW(X)` and `REVALIDATE` stop through I4's existing rule;
  - the item's route is the ordinary next iteration (`Item.route` falls through for an end that keys no decision).
- **Cache:** the next `DERIVATION_VERSION` after the one in force when end 9 is built, since derived ends change, with
  its literal tests updated. Part (a) sets `/16` on its branch; the merge sets the merged number.
- **Tests:** on `/4`, at real owners on signed scratch fixtures:
  - the guard members of part (a)'s module end `X` at end 9, at the carve's position, with no integration attempted:
    a file-scoped carve into a nested `EVIDENCE_RECORD` subject, an anchor-scoped one (check B1), a carve over
    composite bytes `X` did not write (the reach above), and deleted bytes carved into another kind;
  - in that member, neither `REVIEW(X)` nor any `REVALIDATE` about `X` is derived, and the item's next iteration is;
  - the latch holds: a later head that restores the kind revives nothing;
  - an integrating request that races the end is refused `OBLIGATION_PREDICATE_UNMET`;
  - V1 to V4 and the same-kind control do not end;
  - the head inserting, or removing, a section of another unit between two judged heading sections of one subject
    does not end `X` (part (a)'s `SpanCoalescing` members; the recheck's B3): the judged region coalesces differently
    in the two trees while no judged byte, revision or owner kind moves;
  - the head moving one judged section after another, whether both are terms of one unit or sections of two units of
    `W`, does not end `X` (part (a)'s `Reorder` members; the second recheck's B4): every judged term's content is
    unchanged and only where the judged bytes sit in the file differs;
  - the own-unit-move member records end 3, not 9;
  - (revision 18) the retained same-prose enactment member (the challenge check's F5), case (a) below: end 9 at
    `Y`'s integration, cold and warm from a checkpoint before it; and end 3 where `Y` writes inside `Δ(X)`;
  - **Case (b), revision 19 (SD-282):** the accepted expected end is 10 at `p`, not 9 or 3 at the later
    part integration. The end-10 build contract above owns its repository tests, positive consumer routes,
    docstring correction, cold/checkpoint and frozen-system expectations; all remain owed.
  - (revision 18) a pending `CONTRACT` candidate whose plan bytes the head carves into a unit of another kind ends at
    end 9 where no end of its own holds at that head (none does on the built member), and at that end 4 where one
    does (a tie forced at its owner); `CONTRACT` is then `READY`, a racing integrating request is refused, and a
    one-request principal integration is unchanged: it integrates in its own entry, with no pending reading, both as
    the carve and as the next `CONTRACT` task after the end;
  - (revision 18) the precedence: a same-head tie with a keyed end 4 records end 4 and its route, and a tie with
    end 8 records end 8 (each forced at its owner);
  - (revision 18) a freeze and a carve: while a live freeze holds, `X` stays pending with no end although the
    support check fails at the carve's head; the end is read only once the freeze lifts;
  - `/1` to `/3` are pinned with no end 9.
- **Mutants:** the end dropped; the end not latched (read at the head only); the end read on `/1` to `/3`; (revision
  18) the end read before ends 8 and 4 (the build check's `ma`); the end read under a freeze (its `mb`); `W`'s
  same-key integrations restricted to `X`'s own plan (the F5 member).
  - **Case (b), revision 19:** end 10's mutants are owned in its build contract above; no case-(b) mutant
    has been executed by this detailing.
- **Models:** the lifecycle model owed at detailing (§7) gains the end. (Revision 18: met by
  `qualification/ssds80/models/lifecycle_l4.py` with its cases in `cases_gl_l4m.py`, run by `run_models.py`.)
  - **Events:** a support failure at an admitted head without an own-unit move; a later head restoring the content;
    and one head at which end 3's, 5's, 8's or 4's condition holds together with end 9's.
  - **What it checks:** end 9 with its route (the next iteration, no `REVIEW(X)`); the latch; the freeze (not read
    under it; at the lift end 9, or end 3 where an own unit also moved, and end 3a where the freeze cannot lift);
    the precedence (proposed when the model was written, accepted by SD-278); and no stranded state to depth 8 with
    the new events.
  - **Wrong readings reproduced:** end 9 absent (it strands, SC-F-REBASE-REVIEW-1); end 9 a state; read under a
    freeze (the build check's `mb`); read before ends 8 and 4 (its `ma`); read first.
  - **As built, and stated in end 3's text (SD-278):** the model holds an own-unit move made under a live freeze and
    reads it at the lift, as `PendingReading._end_at` does (it reads end 3 only where a frame exists). I1's end 3 now
    states that exception, and the model holds the own-unit revert under a freeze (`own_unit_reverted`; the
    refuted reading `sees_reverted_move`).
  - **Case (b), revision 19:** the explicit partition event, separate integration-admissibility oracle,
    cases and refuted readings are owned in end 10's build contract above. They remain unimplemented here.
- **The retained same-prose enactment member** (the challenge check's F5; revision 18, after the build check's B2 and
  its bounded recheck, which built case (a)). Manual §5.10 (b): the work of a transformation is "every integrated
  enactment for an item revision with the same prose and fixed fields (§13.4), in any part, plan or partition,
  together with the transformation's own change". So `W` over `M_k(X)` reads the integrations of `X`'s work key
  through `k` (`Judgments._work_changes`), and an integration of the same key admitted after `X`'s base adds to the
  recomputed `W` a unit, or a revision, that `tree(C)` does not give. Content check 1 then fails at that head.
  - **Case (a), a second plan** (built): a plan `plan.aaa`, accepted after `X` is pending, holds an item with
    `plan.work.item`'s item id, prose and fixed fields. The work key names neither the plan nor the unit, so the
    two items share it; the copy's contract also has the same write scope. `X` writes `pkg/a.py` in `s1`, is reviewed, and is pending.
    The copy's enactment `Y` then writes `design.md` (inside `X`'s scope, outside `Δ(X)`), is reviewed and
    integrates at `k`. `W` of `id(X)` is `{s1}`; over `M_k(X)` it is `{design, s1}`.
    - **Expected end:** `("9 judged content moved", k, None)`. `X` takes its next iteration, and `REVIEW(X)` stops.
    - **Where `Y` writes inside `Δ(X)`** (`pkg/sub/u.py` in `s1`): end 3 at `k`, which is read before end 9.
  - **Case (b), the whole item's candidate across a `PARTITION` (revision 19): as-built construction on
    `ssds-rules/4` through real Admission and derivation, before end 10.** The construction below explains the
    defect SD-282 resolves; its no-end and later end-9/end-3 observations are historical behavior, not the
    accepted build expectations. End 10 instead records `("10 execution partitioned", p, partition_record_id)`
    at step 3 and preserves it through step 4. The fixture uses the same whole-item work key
    throughout (Manual §13.4), two disjoint part scopes, and no change of item prose, fixed fields, contract,
    structure or plan acceptance at the partition. Its sequence is:
    1. The whole item's enactment `Z` writes `pkg/a.py` in `s1`, is accepted and reviewed in its frame, and
       integrates. A second authenticated fixture human then admits a `NO_PASS` review of `Z` in `Z`'s frame.
       It states no findings, which the out-of-scope rule routes conservatively to a record-keyed finding
       decision ([Phase E plan, reading E30](SSDS-8.0-G2-PHASE-E-PLAN.md); catalogue §13.7;
       `ItemObligation.out_of_scope`). The earlier passing reviewer is neither this adverse author nor its
       policy owner, so that pass does not relieve the objection (Manual §5.10 (e)).
    2. The whole item's next candidate `X` changes `pkg/a.py` again, is accepted and reviewed in its frame,
       and remains pending. Its changed content is outside the old objection's content reach (§5.10 (b)-(c));
       the decision about `Z` remains open beside `pending-candidate`. Both `W` of `id(X)` and the work over the
       current merged tree contain `s1` only.
    3. A signed principal's `PARTITION`, with its complete result, answers that open decision. Its parts assign
       `o1` to scope `{design}` and `o2` to scope `{s1}`, with no order edges. Admission accepts both records.
       At that admitted position `p`, **as built, no end of `X` holds**: `candidate_end = None`, `X` is still pending,
       the whole obligation and `REVIEW(X)` remain derived, and the content-support check still passes.
       The route is now `partitioned:<PARTITION-record-id>` (the admitted partition record, not the decision
       obligation it answered). This is not end 6: §13.7 splits execution, never the item;
       the whole obligation and work key survive. The records-only partition adds no integrated work to `W`
       and moves no Git head, so it supplies neither end 3 nor end 9. **From `p` on, under this unchanged
       partitioned contract, no integration of `X` is admissible; this is permanent, not a wait for it to become
       due.** The whole now reads the composite
       predicate: `X`'s own integration discharges no part. While the composite is unmet, Admission step 7
       refuses `OBLIGATION_PREDICATE_UNMET`; once all required parts and item-level review discharge the whole,
       a further claim is refused `OBLIGATION_DISCHARGED`. A later partition keeps execution partitioned; an R2
       replacement removes the old obligation rather than restoring `X`. The completed-composite branch is
       source reasoning (`ItemObligation.predicate`, `_composite_predicate`, `Legality.request_codes`), not an
       executed full-completion probe. An attempted integration at `p` is executed and refused with
       `OBLIGATION_PREDICATE_UNMET` alone and leaves `X` pending. A refusal of that predicate is not itself a
       merit end (I6).
       **Scope of "permanent":** this is not a theorem over arbitrary later contract amendments. Gate-lift
       plan §4.7 C27(a) (accepted by **SD-175**, stakeholder record item 111) and
       `Items.partition_spec`/`ItemObligation.partition` allow an R1 tightening to invalidate
       a split and reopen its decision. Recovery of this `X` after such an amendment has not been constructed;
       neither possibility nor impossibility is established here. Ordinary part progress, re-partitioning and
       completion under the unchanged contract do not make whole-`X` integration due.
    4. The first part's enactment `Y` writes `design.md`, is reviewed, and integrates at `k`. This is inside
       the whole scope but outside `Δ(X)`. By §5.10 (b), the part's integrated enactment belongs to the same
       work; `W` of `id(X)` stays `{s1}`, while over `M_k(X)` it is `{design, s1}`. No earlier end holds at `k`,
       so **`("9 judged content moved", k, None)`** is recorded. `X` is no longer pending and `REVIEW(X)`
       stops. In the control, the second part instead writes `pkg/sub/u.py` inside `s1`: the merge is clean,
       but `s1` is an own-unit move, so **`("3 own-unit move", k, None)`** is recorded, although the
       content-support check also fails. This is SD-278's accepted order: end 9 is read last, not first.
       Both part integrations are accepted without refusal codes. A racing whole-`X` integration after either
       is refused with `OBLIGATION_PREDICATE_UNMET` and `STALE_RETAINED`; it does not replace the latched end.
    - **As-built window, not an intended reading:** with no other end, `X` stays pending until a part's
      integration ends it; if no part integrates (blocked work, spent budget or coordination), it can remain
      indefinitely. No partition-only end exists in the pinned build. An unreviewed `REVIEW(X)` stays READY,
      and a passing answer is admissible, yet `X` still cannot integrate. A context move can derive result and
      review `REVALIDATE`: the repair probe makes the result's READY and the review's WAITING on it. Thus the
      window can consume work without enabling integration; READY does not imply that work will be dispatched.
      `Workflow._frame_evidence` and `CheckExecutor.runs` also keep reading the pending `X`, with no
      partition exclusion. Required frame evidence and missing runner-read checks can still be selected under
      their usual currency, frame, provider, budget and scheduling conditions. This last positive-route claim
      is code reading: the probe only verifies a non-None, empty frame-evidence population, not a positive
      evidence run or check execution. Partitioning alone creates neither stale records nor missing evidence.
      I1's no-futile-integration purpose, end 9's no-futile-review/revalidation rationale, catalogue §10.4's
      "only while what it judged can still be current", and §13.7's dead superseded-part analogue all bear on
      whether this window is acceptable. Preserved item/work identity explains the absence of content ends;
      it does not decide the lifecycle policy. SD-278 left case (b) open; SD-282 now answers C-F5B-1 (§6) with
      end 10. This window is the pre-build behavior, not an intended exception.
    - **Part-integration reading (N1):** while `X` remains pending, the two ends at `k` follow §5.10 (b),
      §13.4 and SD-278's order. Under accepted C-F5B-1 option A (SD-282), `X` ends at `p` once end 10 is built,
      so neither is its later end. Ending the old whole candidate
      does **not** cancel the partition or dispatch another whole-item task: in these members the route
      remains `partitioned:<PARTITION-record-id>`, the integrated part is discharged, and the other part still needs
      work. I1's ordinary next-iteration consequence does not bypass §13.7's parts and item-level review.
      Sibling parts' disjoint scopes still filter their own `W`; this construction concerns the whole scope.
      SD-260's plan-mode cutover is not engaged: the partition changes neither plan membership nor mode.
    - **Evidence and limits:** pinned source `9dbe0e2f` (gate-lift plan revision 224), signed scratch fixtures;
      `scratch-l9-2026-11-20/7b0-slice2/CODEX-F5B.md` and `f5b-probe/` in that folder retain the construction,
      failed fixture attempts, exact identities, refusal codes and scripts. `CODEX-F5B-REPAIR.md` supersedes that
      report's intended-reading/no-new-question conclusion; the old report remains historical evidence. The
      repair's `f5b-probe/repair-01/` retains the unreviewed and context-staleness trajectory just described.
      Runs 07 and 08 check both heads
      cold and from checkpoints before/at the partition and before/at the part integration. These are
      construction evidence, not repository regression or gate acceptance; the concurrently built slice 2a's
      result-slot enforcement is outside this pinned build and this probe's qualification. Full part completion, item-level
      review, re-partitioning and frozen `/1`-`/3` behavior are not exercised here; existing requirements remain.
      The realized record is the fixture's requests, admitted/refused records, positions, content sets, end
      labels and routes, for the cross-family reviewer and stakeholder to check this reading. Inspectability
      for this draft is **answered through the scratch report only**; no product retention/projection change
      or additional product surface is requested. The Claude recheck at `0d706e50` passed the repaired design;
      SD-282 accepted it with option A. That recheck and acceptance do not execute end 10's build obligations;
      this fold-through still needs the Claude recheck.

**Replaces:** `Items.pending` (`derivation/items.py:452-466`). It requires clean conformance, so it ends a sound
candidate on any state-dependent `INCOMPLETE`; that is detailing N4.

**Closes:** detailing check B1 (the second gap), N3 and N4; batch 7 check B4; design check B1, B2 (with I11), N4, N7
and N14; with SD-268 (a), SC-F-REBASE-REVIEW-1's unbounded wait on `ssds-rules/4`, and its check's F1 (revision 17)
and F5 **case (a)** (revision 18, built). F5 **case (b)'s lifecycle choice is closed by SD-282**: revision 19
accepts A and details end 10. Its as-built construction is established; the repair after the Claude check's B1
at `51487850` adds the late-result latch under the coordinator's reading. The detailing recheck passed at
`0e618940`; end 10 is built and qualified within the build/model/repair receipts in §6 and the limits in §10.
Scratch construction and design acceptance alone do not retire the runtime window or close build qualification.

### I2. The own-unit move

**Predicate.** At admitted head `n`, with `F = Σ_n ⊕ Δ_Σ(X)`, the head has moved an own unit of `X` iff some
`u ∈ Δ_F(X)` has `rev_F(u, T_n) ≠ rev_F(u, tree(B))`. Here:
- `Δ_F(X) = {u ∈ units(F) : rev_F(u, tree(B)) ≠ rev_F(u, tree(C))}`;
- `rev_F(u, t)` is `u`'s revision in tree `t` read under `F` (§1.5), with `ABSENT` where `u`'s terms resolve to
  nothing in `t`.

End 3 (I1) fires at the first admitted head, from `x`'s admission on, where the predicate holds. The predicate compares
the head with `tree(B)`, not with the previous head, so a move made before `x` was admitted is caught at `x`'s
admission. An identical own change can let `x` pass step 6, because its output entries hold at the merged revision.

A conflict is not always an own-unit move: anchor lines the head adds beside a line `X` edits are normalized out of
`rev` (§1.5), yet their hunks overlap (design check B1, probe p2), and a conflict on an ungoverned path changes no
unit. Every conflict is I1's end 3a, whether or not it is also end 3.

**One structure, the frame's.** Every revision in a frame-`X` record's roles is read in `D_n[X]`, whose structure is
`F` (§7.2), so `B`, `C` and `T_n` are all read under `F`. This answers batch 7's B1:
- **A byte-preserving refinement** of the head (new parts `p1`, `p2` inside a subject `P` the candidate changed)
  changes no revision under `F` (R6, §19.3), so it is no move.
- **A new unit the head declares** over a file the candidate creates is `ABSENT` in both `tree(B)` and `T_n`, so it is
  no move. The review's entry on the unit that formerly owned those bytes changes its output revision, so the review
  takes `REVALIDATE` (I4), which a re-review can answer.
- **A head change to an own unit's regions,** where `X` changes the same unit's content: under `F` the regions are the
  head's (or `X`'s, where `Δ_Σ(X)` sets them). It is a move iff the bytes those regions read differ between `tree(B)`
  and `T_n`. Conflicting declaration changes are §7.2's key conflict.
- **`ssds.manifest`** is a unit (catalogue §1.8), so a head change to its bytes while `X` changes them is a move. That
  is the text as written. Its churn, any two concurrent structural changes forcing a new iteration, is disclosed (§10).
  Batch 7's per-key reading (N1) is weighed and not taken: it departs from §1.2 ("`ssds.manifest` is in it whenever the
  manifest's bytes change") and §1.8.
- **An identical change** by the head is a move (catalogue §10.4, S-13). The built `STALE_RETAINED` alone would leave
  `X` pending (batch 6's `content_equality`, refuted).
- **A unit the candidate deletes** (`ABSENT` in `tree(C)`), and the head changes, is a move. One the head deletes and
  the candidate changes is §7.2's delete-versus-modify conflict.

**Coverage reads witnessed containment on `/4` (SD-329).** A passing work review's exact output entries may
cover pieces directly. A containing entry at its recorded revision covers a present piece where its effective
resolved extent measures the judged extent. Declared membership can identify a candidate container. A deletion
requires a resolved before-image within the covering scope, a deletion attributable to the same work, and
verified absence across the selector's lookup domain. An ambiguous, malformed or unreadable lookup has no such
witness. Read initial coverage at the review's admission (SD-268(c)), including the existing one-structure
and kind/domain guard. Read the witness again at the evaluated frame or integrated state. A later state cannot
supply missing historical evidence. R6 retains byte-preserving refinements for which the witness still holds.
For deletion continuity, fold admitted rename history through the position being read. Read
`REPLACES` and `SUPERSEDES` from the tree that owns that view. The fixed admission check uses the
original admitting view and the current check uses the evaluated integrated view or the actual frame
being evaluated. An unrelated pending frame contributes no relations. See item 169's lineage follow-up.

Catalogue §5.5, as detailed by SD-330, applies this guard to current support and record dependencies. A missing
current witness follows existing recovery. See the coverage and replay qualification in
[SC-COVER-1](../../qualification/ssds80/PROPOSED-SC-COVER-1-I2-COVERAGE.md). The repair is accepted for build.
Independent review and signed repair qualification are owed before A22 freezes.

**No new Admission code.** Derivation ends `X` (I1 end 3), stops deriving `REVIEW(X)` and conformance for it ("derived
only while what it judged can still be current", §10.4), and routes the item's next iteration. So batch 7's B2 ("names
no code that exists") is answered by its option 2.

An integrating request that races the move is refused at step 7 by I6's check that its `X` is the claimed obligation's
pending candidate at the head (`OBLIGATION_PREDICATE_UNMET`). It is not left to a review's before-image: a review
carrying output entries only (all that the built `covers_outputs` requires) is current in `D_n[X']` after an identical
own change, since under F33 that unit is not in `Δ(X')` (design check N14).

**Realizes:** catalogue §10.4's first clause; Manual §8.3 step 7 with §5.10 (b); S-13's cases.

**Reads:**
- "One structure" (`F` for all three trees) and coverage by containment, under R6.
- **A confirmed D4 defect** (design check N1, probe p1): the built before-image check (`frames.role_sat`,
  `frames.py:241-251`) reads `T_n` under `Σ_n`, while the roles read `tree(B)` under `F`. With no head move, a
  before-image entry is `F` in the frame for a unit `X` creates and for a unit whose scope `X` widens. So a review
  carrying §4.3's before-image minimum would fail step 6 today. L4 repairs it under this reading (`T_n` under `F`).

**Closes:** detailing check B1, N6 (partitions: each part is its own enactment, §13.7, so the predicate applies per
part's `X`) and N10; batch 7 check B1, B2, N1, N2 and N3 (with I1); batch 6's B2 strand.

### I3. Re-attestation, and the contract it binds

**When.** A pending `X`'s current result `x` is no longer current in `D_n[X]`, and `X` has not ended. Examples:
- a context or `validity` entry fell at the head;
- the HAS went stale (§16.11 (f));
- an R1 tightening changed the item revision `x`'s `content (item, rev, EXACT)` entry names.

Derivation then derives `REVALIDATE(x)`, held by the implementer ("`REVALIDATE` of its own result", §12.3). The
review waits on it (I4).

**The contract it binds** (batch 7 B3). The task's envelope carries `{system: REVALIDATE, version}` as its
`contract_revision` (SD-77, R24, unchanged). SD-77 resolves that id to §13.6's `REVALIDATE` entry under the ruleset at
the envelope's `issued_at_position`: "the contract of the original record's task where it has one". This design reads
"the contract of the original record's task" as that task's item contract at its current revision at the
revalidating envelope's `issued_at_position`. That revision must be covered by a current plan acceptance there.
Under this reading:
- It is deterministic, which is what SD-77 asks: a function of the ledger at that position. It is resolved
  historically, at `issued_at_position`, never through the current binding index. `REVALIDATE(x)` ends when `x2` is
  admitted, so a later lookup would find no obligation (design check N5).
- It is the original task's contract: the obligation's identity is its item's prose and fixed fields (§10.4,
  SD-52), so the revisions that keep it are:
  - the accepted one;
  - an R1 tightening of it (§13.4);
  - under SD-52, an amendment that only loosens a tightenable field. The loosened item is not issuable until a new
    plan acceptance covers it (§11.2, §11.4).

  An R2 amendment derives a new obligation and ends `X` (I1 end 6).
- **A loosened, uncovered revision** (design check B6). `REVALIDATE(x)`'s readiness reads plan coverage like any
  item-bound obligation's (§10.3: "its plan item, if any, is covered by a current plan acceptance"). So
  `REVALIDATE(x)` is shown waiting on `PLAN_ACCEPT`, and is dispatched, and its contract resolved, only once a
  current plan acceptance covers the revision it would bind. No re-attestation binds an unaccepted contract.
- It realizes catalogue §4.1's "revalidated with the new checks run": a tightening's added `HARD` checks and slots
  apply to `x2`.
- F36 is untouched: `x2` binds the current revision, so it is not stale.

Built consequence: `Conformance.contract` (`derivation/conformance.py:215-239`) resolves a candidate-submitting result
bound to `{system: REVALIDATE}` through `REVALIDATE(x)` to `x`'s obligation's item at that revision. Today it returns
no contract there, which is batch 7's B3. Under the literal "the original task's revision" reading, an R1 tightening
would leave `x2` stale under F36 and the new checks unrun, so §4.1 and §13.6 would conflict. That is the SERIOUS
CHALLENGE alternative, put to the stakeholder as C20 (b).

**What counts as a re-attestation.** An admitted `TASK_RESULT` `x2` bound to `REVALIDATE(x)` whose transformation is
exactly `X`, with the same `B`, `C` and `A`. It joins `X`'s enactment (§5.2: "a later task resubmitting an identical
transformation joins that enactment"). It does not fix `id(X)`, which stays fixed by `x` (§7.1).
- **Producing context.** `REF_PRODUCING_CONTEXT` reads it as the obligation's `item_key` and `X`. The write scope is
  checked as for any result at step 3, against the resolved contract's `write_scope`, which may have narrowed. This
  changes a built reading: `checks.producing_context` compares `write_scope` too (Phase F 4c-iii, catalogue §7.1). It
  is listed in §5 (design check N6). A write set outside the narrowed scope cannot be re-attested; that is I1's
  end 5, derived before `REVALIDATE(x)`, so no `REVALIDATE` is ready whose answers step 3 must refuse.
- **A different candidate** (a content change) is refused `REF_TRANSFORMATION`, its never-lost records salvaged. The
  re-attesting role cannot change content. An implementer who finds that `X` must change returns a non-`COMPLETE`
  outcome, so the next iteration follows (I1 end 4). That is §4.1's "a content change is a new iteration", realized as
  a route.

**After `x2` is admitted.** `x2` is `X`'s **current result**, the latest admitted re-attestation (§4.3's `REVIEW` row:
"after a revalidation, the newest one for the same candidate").
- Conformance, the item's pending candidate, and the integration's checks read it.
- `x` is then no longer depended on, so `REVALIDATE(x)` ends (§10.2). No supersession of a `TASK_RESULT` is needed.
- `x2` is not an iteration of `o`, since it is bound to `REVALIDATE(x)` (§10.3 counts results bound to `o`).
- If `x2`'s outcome is not `COMPLETE`, or its conformance takes an iteration route, I1's end 4 applies to `X`.
- If `x2` later goes stale, `REVALIDATE(x2)` follows by the same rule.

**When re-attestation cannot restore `x`** (design check N3). `REVALIDATE(x)` is dispatched only while a
re-attestation with §4.3's `TASK_RESULT` minimum can hold at step 6 (§10.3). An entry that re-attestation cannot
restore can still hold `x` stale:
- a `validity` entry on a governing prerequisite that is not valid;
- a loss boundary withholding;
- a subject awaiting its acceptance.

Then `REVALIDATE(x)` is shown waiting on that entry, and the route that restores it is derived instead (§4.1, §10.3:
`ACCEPT`, `REVIEW(s, r)`, `REQUALIFY` or a wider closure). The same holds for an unanswered `REVIEW(X)` while `x` is
stale: it is shown waiting on `REVALIDATE(x)` or on that route, and is not dispatched.

**Budget.** The `REVALIDATE` task spends the resolved contract's budget (§13.6, §13.7) only while `REVALIDATE(x)` is
unanswered. When it is spent, the route is `COORDINATE(plan)`.

**The investigator.** Catalogue §12.3's investigator row lists no `REVALIDATE`, though §4.1 names the investigator.
Until the SD-120 batch settles it, a stale investigator result of a pending candidate ends `X` (I1 end 4, read as an
iteration route), so nothing waits on a task no role may hold. This fails closed toward redoing the work, and it is
disclosed.

**F73.** Its "a pending candidate derives `REVALIDATE` for the same task" is read as "for the same candidate", a new
task. C11 (SD-159) makes a second result of one task impossible. This is recorded as a change of F73's reading.

**Realizes:** catalogue §4.1's dependence paragraph, §4.3's `REVIEW` row, §10.2's `REVALIDATE` row, §10.3, §10.4
("the task result's first") and §12.3; SD-52; SD-77.

**Reads:**
- the contract resolution;
- the re-attestation's definition and producing context;
- the investigator interim;
- F73.

**Closes:** detailing check B4 and N1-N3; batch 7 check B3, B4, N4, N5, N7 and N8.

### I4. The review after the head moves

- **When `x` is non-current,** a review naming `x` in `record` is shown waiting on `REVALIDATE(x)` (§10.3). It is not
  dispatched, since any answer naming `x` would fail step 6.
- **Once `x2` is admitted,** the review, still naming `x`, is non-current, so `REVALIDATE(review)` is derived, held by a
  reviewer. Its answer names `x2`. That is "the task result's first" (§10.4).
- **A context move that stales only the review** derives its `REVALIDATE` directly.
- **After `X` ends** (I1), none of these pending-only revalidations is derived. End 10 (SD-282) also stops
  pending-only `REVIEW(X)` at the partition position, including under a live freeze. A standing adverse answer
  still keeps `REVIEW(X)` derived as `REFUSED` (catalogue §10.4, R47), and never-lost late adverse answers and
  their independently owed routes survive. The parts' and item-level review routes are not reviews of this
  ended whole candidate; they continue as §13.7 requires.
- **After integration,** none is derived either (SD-40).

`REVIEW(X)` itself is answered once (§10.3). A revalidated review is a separate obligation, and its answer is the
reviewer's re-review in frame `X`, or in frame `X'_n` when it is made against a rebase. It counts across the
enactment where its entries hold (I5).

**Realizes:** catalogue §10.2's `REVALIDATE` row, §10.3, §10.4 and §11.5 (3) ("review is re-requested only where the
review's basis no longer holds").

**Closes:** the "derives it then" defect (detailing B4's fourth reason).

### I5. The rebase and the integration commit

**One function.** For a pending `X` and an admitted head commit `H` with no own-unit move (I2), the integration
commit is:

```text
icommit(X, H) = H                              if merge3(tree(B), tree(H), tree(C)) = tree(H)
                                                 (an empty change, tested first: C_n = B_n, §10.4)
              = C                              if H = B            (no rebase)
              = commit(tree   = merge3(tree(B), tree(H), tree(C))   (§7.2's pinned merge)
                       parents = [H, C]
                       author = committer = the SSDS machinery identity, at a constant time (C23)
                       message = "ssds integrate <ledger_id> <id(X)> onto <H>")   otherwise
```

The object identity is a function of `(ledger_id, X, H)` and the three trees' contents alone (revision 2; re-check
NB3):
- **Constant metadata.** The identity, the time and the message are constants or ledger identities, never values
  read from the commits `H` and `C`.
- **Pure encoding.** The merged tree's blob, tree and commit object identities are computed by a pure encoder of
  Git's loose-object format over the paths, modes and bytes the tree view already holds. The object format is fixed
  by the system version: SHA-1, the format of this program's repositories. A repository of another object format is
  refused by the writers.

So Derivation computes `C'`'s identity from its own inputs (`chain`, `trees`, `ancestry`), with no reader of commit
metadata; the parent reader below serves only the copy guard's filter, never the identity. So every component that computes it for the same head
gets the same commit, and writing it twice is idempotent. The metadata is put as C23. The empty case is tested first,
so an empty drift candidate (`tree(C) = tree(B)`, `C ≠ B`) at `H = B` gives `C_n = B_n`, as §10.4 says, and not `C`
(design check N10).

**What each branch integrates** (revision 3; Review V1). Only the third branch makes a new transformation:
- **empty** (`icommit(X, H) = H`): the integration is of `Y = X` itself, with `C_n = B_n`. §10.4: an empty drift
  candidate "is reviewed and integrated as an empty transformation (`C_n = B_n`)". No commit is written and no rebase
  frame exists. This holds whether the head moved or not, so the no-move case `H = B`, `C ≠ B` is the same rule;
- **unmoved** (`icommit(X, H) = C`, so `H = B`): `Y = X`, with `C_n = C`;
- **merge** (otherwise): `Y = X'_H = (H, C', A)`, below.

So `integrates = id(Y)` is `id(X)` itself in the first two branches, and derivation reads `X` from it directly (I8).
A record declaring a rebase frame `X'_{B'}` is admitted only where `icommit(X, B')` is the merge branch (step 2): an
empty or unmoved candidate's frame evidence is in frame `X` (I7).

**The rebase it realizes.** Where `icommit(X, H)` is neither `C` nor `H`, it is `C'` of the rebase
`X'_H = (H, C', A)` (catalogue §7.6, §8.3 step 2). Its properties:
- `tree(C') = merge3(tree(B), tree(H), tree(C))`: step 2's pinned-merge check holds by construction.
- `A' = A`. S-8's currency rule (`A' = A` only while each delta is current) applies once A12 is accepted (I11). Until
  then `A ≠ ∅` rebases stay refused, as today.
- It is in `X`'s enactment, a "clean machinery rebase" (§5.2): R0 machinery makes it, and it belongs to the producing
  task.
- **Always rebased from `X`, never chained.** A rebase at a later head `H2` is `icommit(X, H2)`. That is step 2's "the
  pinned merge of that transformation onto `B'`" with "that transformation" read as the original `X`, so
  `rebases: id(X)` always names `X`. The batch 6 and batch 7 checks found chaining and the direct merge equal over
  899 and 617,400 two-move histories with the built merge, so nothing reachable changes. Fixing the direct form
  removes chain bookkeeping and the `B'`-ordering question (detailing N5).
- **Condition 1 read by enactment** (design check N11). A prospective acceptance made in rebase frame `X'_m` and
  integrated as a sibling `X'_n` counts under §7.6 condition 1 because `k` integrates "a clean rebase of" `X_0`, read
  as any transformation of `X_0`'s enactment (§5.2). That reading is the one "always from `X`" needs, and it is the
  one §5.2's acting rule already uses.

**Who materializes it: one pure function, two writers** (revision 1; design check B4). Catalogue §26.1 gives the
Dispatcher "execution effects, including designated-runner realizations and check executions", and Admission
"canonical publication effects". It also says that "Admission and the Dispatcher never depend on each other's
internals". So the commit is computed once and written in two places:
- **The pure part** is in Derivation, over the Content Model's built `merge3` (`content/merge.py:84`), which
  Derivation already imports: `icommit_spec(X, H)` returns the merged tree's entries and the commit's parents and
  metadata. Derivation writes nothing (§26.1). Admission and the Dispatcher reach it through Derivation, the
  dependency direction §26.1 allows; neither imports `content` (fitness F5).
- **The Dispatcher's writer** is a new module, `dispatcher.effects`, the execution-effects owner that prepares the
  trees runs execute on. It writes the spec's blobs, tree and commit before a rerun on the merged tree (I7), with an
  isolated ref (`refs/ssds/integration/<id(X')>`) that keeps the commit reachable until the ledger's entry commit does
  (§21). In G2 it writes to the scratch product repository of a fixture or seam, never a governed one. It needs a new
  `GIT_WRITERS` row and a `PROCESS_EXCEPTIONS` row for that module (`tests/ssds/fitness.py`; Phase F §2's rule;
  re-check N-a). The runner itself still writes nothing.
- **Admission's writer** is `admission.publish`, which Phase F 6g already gives "the merge commit for `C_n`". It
  writes the same spec at validation.

The two produce the same object, because Git objects are content-addressed and the spec is deterministic. Neither
imports the other. Neither moves a governed ref. Each refuses the governed product repository of a real ledger at
run time, as the fitness rule requires of every writer (Phase F plan §2), and F1 refuses candidates there first
anyway. Catalogue §26.1 and §26.2 are listed in §5, and the cost is stated in C18.

**Which records declare `X'`'s frame, and how derivation learns it:**
- **Before integration:** the rerun records (check executions, realizations and their assessments) that the
  Dispatcher and reviewers make on `C'` (I7). Their `frame` carries SD-69's `{transformation, base, candidate,
  adopts, rebases}`, and Admission's step 2 checks `tree(C') = merge3(...)`, `A' = A` and `rebases` naming a fixed
  `X`. It also checks `C' = icommit(X, B')`. That is a narrowing of step 2's text, listed in §5 (design check N9): it
  makes the commit identity unique.
- **At integration:** the integration entry, with no new field (revision 1; design check B5). In the merge branch its
  `integrates` is `id(X')`, its `base_commit` is `B'` and its `admitted_commit` is `C'`. In the empty and unmoved
  branches `integrates` is `id(X)` (above). Derivation identifies `X` as the submitted transformation (one a
  `TASK_RESULT` admitted before that entry, or in it (I12; revision 13), submitted, an S0 fact) for which either:
  - `id(X) = integrates` (the empty and unmoved branches); or
  - `icommit_spec(X, B').id = C'` and `id(B', C', A) = integrates` (the merge branch), read from the spec Derivation
    computes, never from the commit.

  **Each reading names at most one `X`.** The first because `id` hashes `(B, C, A)`. The second because the spec's
  message names `id(X)` and its parents are `[B', C]`, so distinct transformations give distinct commits (revision 3:
  the parents alone do not decide it, since two candidates can share `C` with different `A`).

  **The two readings never both match** (revisions 3 and 4; Review V1, re-check NB2). They could only if some
  submitted `X2` were itself the merge-branch rebase of a submitted `X` onto `X2`'s base: a candidate whose commit
  is the machinery's integration commit, whose message names this ledger and `id(X)`. That can happen honestly, for
  example a drift task that syncs to a published `C'` and reports an older issued base `B'`. Step 2 refuses a
  `TASK_RESULT` that would make that so, against **every** submitted transformation, whether pending, ended or
  integrated, and in either order (`REF_REBASE_IDENTITY`, a new member of the delegated `REF_*` family; catalogue
  §8.4 delegates "the exact member list of each `*` family", and SD-159 is the precedent):
  - its transformation `X2 = (B2, C2, A2)` has `id(X2) = id(X'_{B2})` for some submitted transformation `X`; or
  - its transformation is such an `X` for some submitted `X2`.

  So each entry matches exactly one submitted transformation, and the readback reads only S0 facts (the submissions
  and the spec), never derivation's pending state. The refusal ends nothing: the task's result is refused, and the
  obligation's next task submits another candidate (§10.3; a re-based drift result, for example).

  **Its filter and cost** (revision 5; re-check RB1). The ledger repository's ancestry reader cannot decide it: an
  unpublished candidate or `C'` is not in that repository, so it answers `None` (F119). The filter reads the product
  repository instead, the one Admission's tree reader already reads `tree(C2)` from (`cli.py:157-161`, the repository
  the ledger names). That reader is extended to return a commit's parents as well, which is no new boundary:
  - where `C2`'s parents read `[B2, C]`, the spec is computed for the submitted transformations with candidate `C`,
    and only those. The decision is still the spec's equality, never the parents or the message;
  - where they read anything else, no submitted `X` can match, since the spec's parents are `[B2, C]`, and nothing is
    computed;
  - where they cannot be read, the spec is computed against every submitted transformation. That is correct, and
    bounded by the ledger's submissions per refusal check.

  So bullet 1 costs one parent read of `C2`. Bullet 2 checks a new `X` against every submitted `X2`, which costs one
  parent read of each `X2`'s candidate, immutable and so cacheable, with the spec computed only on a match.
  Derivation's reading 2 uses the same filter on `admitted_commit`'s parents at a merge-branch entry, with the same
  fallback (re-check note 3).

  **The parent reader** (revision 6). A separate injected callable beside `trees`, not a widened tree reader, since
  `Publication` compares `trees(...)` results for equality. It lives in `content/git.py`, is wired by
  `cli.Composition` over the repository the ledger names, and is a new `DERIVATION_IO_NAMES` entry. It, and
  `read_tree`, run with replace objects disabled (`GIT_NO_REPLACE_OBJECTS=1`): a `refs/replace` entry would otherwise
  change the parents `cat-file` reports, so the filter's "anything else" branch would skip the spec. The same
  exposure in `read_tree` predates this design, so it is carried as D8.

Derivation learns `X'` from the first of these (`transformation_of` extended): its enactment is `X`'s, and its roles
are computed from `(B', C')` (F33). The ledger schema is unchanged: record frames already carry `rebases` (SD-69), and
the admission section already carries `integrates` (`ledger/schema.py:709-714`).

**Counting across the enactment.** A record of any frame of `X`'s enactment acts in every frame of it (§5.2). It counts
for `X'_H` only where every entry holds in its role in `D_n[X'_H]` (§7.6, F33). A structural record also needs
`Δ_Σ(X'_H) = Δ_Σ(X)`, and a frame-`X` failing assessment counts in every frame of the lineage (§7.6, §6.4). Where no
own-unit move has occurred:
- every `u ∈ Δ(X)` has `rev(u, B') = rev(u, B)` and `rev(u, C') = rev(u, C)`, so before-image and output entries keep
  their roles;
- context entries hold exactly where the head did not change what they read;
- `Δ_Σ(X') = Δ_Σ(X)`, except where the head made one of `X`'s declaration changes itself, which is an own-unit move
  of `ssds.manifest` (I2) and so cannot arise.

The before-image entries of a frame-`X'` record hold "while the live head still has it" (§7.3), read under `F` (I2).

**Realizes:**
- catalogue §5.2 and Manual §5.2 ("with its clean machinery rebases");
- catalogue §7.6 and Manual §7.6's rebase paragraphs, and condition 1 ("or a clean rebase of it");
- catalogue and Manual §8.3 step 2;
- §11.5 (3) ("the candidate is rebased"; "a clean rebase has its conformance re-derived");
- SD-69's `rebases` field;
- F33;
- Phase F 5e, whose "producing `C'` is step 8's machinery" is this function, called for step 8's reruns;
- batch 6's S-11 and the accepted L4 row, kept rather than reversed.

**Reads:**
- "always from `X`";
- `C' = icommit(X, B')` as step 2's identity check;
- the commit metadata (C23).

**Departs:** none from the texts. It **narrows** step 2 by `C' = icommit(X, B')` (design check N9), by admitting a
rebase frame only in the merge branch, and by `REF_REBASE_IDENTITY` (revision 3). The Dispatcher's
writer is a new `GIT_WRITERS` row and `admission.publish`'s purpose widens (C18). The deterministic metadata is a D4
choice the texts leave open (C23).

**Closes:** detailing check B2; batch 7 check B5 (the realization is no longer a choice between two options that
leave texts unrealized: C18 states what the rejected alternative would leave unrealized); survey gaps 1 and 8.

### I6. The integrating request and its validation

**The request** (`dispatcher/requests.py:integration_request`):
- `candidates: [C]` names `X`;
- `claims: [o]` claims the producing task's item obligation, as §11.5 (3) says ("claiming its obligation"). Today
  `claims` is empty, which is survey gap 9.
- `base_commit` is the head the Dispatcher read;
- it carries no record (§11.5 (3)), only the references §8.1 allows.

It is bound to the producing task, the task whose result first submitted `X`, and that binding fixes the enactment.
C11 does not bar it, since it carries no task-bound record.

**Its contract revision** (revision 2; re-check NB1). Catalogue §8.3 step 7 routes "a task result or discharge claim
bound to ... a non-current contract revision" to revalidation, and §8.1 says the binding fixes the contract revision.
After an R1 tightening or a covered loosening, the producing envelope still names `r0`, while `X`'s current result
`x2` re-attests under the current `r1` (I3). Read literally, every integrating request would be routed to
revalidation, with nothing able to re-bind it. So this design reads step 7's "contract revision" for an integrating
request as the revision `X`'s current result is bound to, resolved as I3 resolves it. Under that reading:
- the request is current exactly when `x2`, or `x` before any re-attestation, is current;
- a contract change that `X` has not yet been re-attested under is the wait for `REVALIDATE(x)` (I3), which has its
  route.

The reading is listed in §5 and among C20's costs.

**When the Dispatcher submits.** It submits once the discharge predicate would hold on the integration Admission would
perform at the head it read: clean conformance in `D_n[Y]`, current review judgments, the required gates, the
claimed obligation's evidence holding with any reruns (I7), and step 8 holding (I7). Under A12 the adoption condition
also counts (I11).

**Admission's validation:**
1. **Reconcile the integration head** (§8.3: Admission validates "against the admitted head it holds after reconciling
   the integration head (step 9)"):
   - read `L`;
   - if `pub(head)` is `PENDING`, run the publisher's procedure first (I9);
   - accept `L` if it is `E`, or an equivalent publication of the head entry's admission effect equal to `L`
     (§22.2's second row). A fence effect has no equivalent publication (I9);
   - otherwise append an absorption.

   `B_n` is the head so reconciled.
2. **Compute the integration** `C_n = icommit(X, B_n)` and `Y` (I5): `Y = X` when `C_n` is `B_n` (empty) or `C`
   (unmoved), else `Y = X'_{B_n}`.
3. **Run steps 1-8 on `Y` in `D_n[Y]`.** The request is evaluated as a frame record of its own transformation
   (step 6). Step 7 also requires that `X` is the claimed obligation's pending candidate at the head, that is, not
   ended by any of I1's ends. Otherwise the request is refused `OBLIGATION_PREDICATE_UNMET`. That refusal is
   non-merit, but `X` has already ended in derivation, so nothing waits on it (design check N14).
4. **Step 9's compare-and-swap.** If `L` moved meanwhile, append an absorption and repeat from (1) at the new head:
   catalogue §9.1's "rebased, re-derived ... never rejected outright". `HEAD_MOVED` is never emitted (SD-162).

**Merit codes F35 reads, kept as built.** A REJECT names `X`, ending it, only when the request authenticated and every
reason judges the candidate itself:
- `STRUCT_*`, a conflict included (no frame, §7.4);
- `RELATION_*`;
- `CONFORMANCE_FAILED`;
- `AUTH_WRITE_SCOPE` and `AUTH_PROTECTED`;
- `CYCLE_*`;
- `STALE_RETAINED`;
- `OBLIGATION_REENACTED`;
- `REGRESSION`.

These **wait**, leaving `X` pending:
- `CONFORMANCE_INCOMPLETE` and `OBLIGATION_PREDICATE_UNMET`, unless an independent I1 end has already latched
  (in particular end 10 at I1's first coexistence position `p`: the non-merit refusal cannot revive `X`);
- I7's `OBLIGATION_EVIDENCE_UNRERUN`;
- `FREEZE_*` (I1's freeze wait, C19) and `ENACTMENT_MISSING`;
- under A12, the adoption condition's refusals.

**Every wait has a bound** (revision 1; design check B1, B2). Each refusal that leaves `X` pending is either
answerable by a derived route, or matched by a derivation latch that ends `X` once it can no longer be answered:
- a wait on evidence has `REALIZE`, `RERUN`, `READING` or `ASSESS` derived;
- a wait on a review has its `REVALIDATE` or `REVIEW(X)`:
  - **on `ssds-rules/4`**, only while `X` is pending under all I1 ends. A support failure at an eligible head
    ends `X` at end 9 (SD-268 (b)), read last under SD-278; a whole-item partition instead ends it at end 10
    at I1's `p` (SD-282 and the coordinator's late-result reading), even with support still true or a live
    freeze. Neither a later restored support check nor partition invalidation revives the candidate. End 10's pending-only work stops through the consumers in I1;
  - **on `ssds-rules/1` to `/3`** (frozen, 7a-R1, SD-229) there is no end 9. A candidate whose labels the head
    changed, whether or not its bytes moved into a unit of another kind, waits with no bound unless another end
    (end 5, say) ends it (SC-F-REBASE-REVIEW-1). They also have no end 10 and retain the as-built partition
    window. These frozen-system exceptions are disclosed in §10;
- a freeze has the challenge's `ADJUDICATE(c)`;
- a missing enactment acceptance has its prospective acceptance, and an adverse one is I1's end 4 (re-check N-d);
- an adoption condition that can still hold has the human's `ABSORB` (A12) waiting to be answered, and one that can
  no longer hold is I1's end 7;
- **before A12 is accepted** (re-check N-b), a candidate with `A ≠ ∅` meets `SCHEMA_UNSUPPORTED` on every
  integration. It is not ended, since its work may integrate once A12 is accepted. Its item is shown waiting on "an
  adopting integration: unsupported until A12" and is not dispatched. This is the one wait whose bound lies outside
  the ledger (a stakeholder decision). It is disclosed at L10.

So F35's list stays as built. No refused integration of an ended candidate is needed to end it, because derivation
ended it first. That differs from A12 revision 1's "the refused integration is a new iteration", which goes to the
A12 session (I11).

`REGRESSION` is emitted only for a demonstrated fall: a frame realization's passing-to-failing assessment, or a fall of
`ev` or `qual` the frame computes from existing records, such as a retired failure the candidate revives (revision 8,
SD-172), never for a rerun that has not happened (I7). That is survey gap 2.

**Lifting `gated`** (`admission/engine.py:1196-1210`). The `candidates` and item-claim terms are lifted together at
L7's last part. The adoption-with-candidate term (`engine.py:811-813`) stays until A12 (I11).

**Realizes:** catalogue §8.1, §8.3 steps 1-9, §9.1 and §11.5 (3); F35; SD-162.

**Reads:** Admission performs the rebase at validation (§9.1's "rebased" read as Admission's own machinery step, via
I5's one function).

**Closes:** batch 7 check B2 (no new merit code for S-16); survey gaps 2 and 9; detailing check B2's "no consumer of
`X'`" (Admission's integration consumes it).

### I7. Frame evidence and no collateral regression (step 8)

**Frame evidence.** In `D_n[Y]`, evidence obligations are derived as in any state (§7.5: "Obligations in `D_n[X]` are
derived in that state like any other"; §10.2's `REALIZE` is "without a current admissible realization in the frame").
SD-70's interim rule, "a frame derives none" (`workflow.py:310-314`, `admission/evidence.py:43-47`), is lifted for
frames of pending candidates at L5. Then:
- a `REALIZE` in `D_n[Y]` is run by the Dispatcher's designated runner on `C_n = icommit(X, B_n)`, in frame `Y`, with
  `tree(o) = C_n` (§6.3: "the commit the execution ran on");
- `ASSESS` of it is a reviewer's task in frame `Y`;
- a realization made at head `m` counts at a later head `n` where its execution entries hold in their roles in
  `D_n[Y_n]` (§7.3: "every unit entry of an execution entry has exactly one role"). A head move that changes nothing
  it read leaves it current, so reruns are bounded by what moved.

The Dispatcher's `CHECK_EXECUTION` producer (plan §6: "L5 takes it") runs the contract's required executions:
- on `C` for `X`;
- on `C_n` for a rebase, only where an execution of `C` no longer holds in `D_n[X'_n]`. That is §11.5 (3)'s "a clean
  rebase has its conformance re-derived";
- on `C_n = B_n` for an empty integration at a moved head, in frame `X`, only where an execution of `C` no longer
  holds in `D_n[X]` (revision 3; Review V1).

**The claimed obligation's own evidence** (step 7: "with affected evidence rerun on the merged tree") is read in
`D_n[Y]`. Unrealized, it is `OBLIGATION_PREDICATE_UNMET` (a wait).

**Step 8.** The affected set is every obligation `o' ≠ o` and evidence obligation `e` of `o'` such that some realization
of `e` admitted at the head has an execution basis or reading that reads a unit in the request's write set (§1.2,
effect-keyed, computed at `n`): catalogue §8.3 step 8's "its realizations' execution bases or readings read a unit
the request changes" (revision 9: revision 7 read "current for `e` at the head", which excludes a failure whose
disposition the candidate makes stale, a demonstrated fall; L5's detailing re-check, SC2). An evidence obligation of
`o'` is every one that `ev` or `qual` of `o'`'s subjects reads, retired ones included (revision 8; SD-172, C28 (a):
`qual` counts failures across retired evidence, so a candidate reviving a retired failure falls `qual` from `T` to
`P`, a `REGRESSION`). For each `(o', term)`, `term ∈ {ev, qual}`, whose head value is `T` or `P`, in the order the
gate-lift plan's R65 states:
- exempt (below): met;
- no fall (the frame value is at least the head value; a fall from `T` to `P` counts as failing, §8.3 step 8): met;
- a demonstrated fall, a frame realization of `e` whose assessment fails or a fall of either term the frame computes
  from existing records: the request is refused `REGRESSION` (a merit code);
- a fall only for want of a frame realization or its assessment yet, the request waits: `OBLIGATION_EVIDENCE_UNRERUN`, a new
  member of the delegated `OBLIGATION_*` family (catalogue §8.4: "the exact member list of each `*` family" is
  delegated, closed per schema version; SD-159 is the precedent for adding a member). It is non-merit, and the frame
  derives the `REALIZE` and `ASSESS` that answer it.

  The cost is stated: §8.4 groups codes "by step", and `OBLIGATION_*` is step 7's family, so a step-8 wait in it
  strains that grouping (design check N8). C21's alternative (b) is the honest other choice.

The exemption: a request that carries or references in its frame a current prospective acceptance, and every required
gate decision, of the D1-D3 revision it integrates. It is exempt for the `o'` whose subjects depend on that authority
(`s0.closure`, `prerequisites`).

**A records-only adoption keeps F42** (revision 1; design check N8). A records-only adoption `X = (B, B, A)` is fixed
by its own request, so no record can declare its frame before that request is admitted. Its affected evidence
therefore cannot be rerun in its frame first, and a step-8 wait would have no route. Until a route exists, F42's
refusal stays for records-only adoptions: `SCHEMA_UNSUPPORTED` while an admitted realization reads a unit in the
adoption's write set. That is SD-72's wording. Today's built rule refuses on any admitted `REALIZATION`, which is
stricter than the wording (survey gap 12), and L5 narrows it to the wording; that is not a loosening of the accepted
rule. Step 8 replaces F42 for integrating requests only. Disclosed at L10.

**Realizes:** catalogue and Manual §8.3 step 8 (R15), step 7's "affected evidence rerun on the merged tree", §9.1's
"after merge (evidence)" row, §9.4 and §17.5 ("the Dispatcher runs the execution on the exact candidate or merged
tree"); Phase F 5f.

**Reads:** `OBLIGATION_EVIDENCE_UNRERUN` (C21); the bound on reruns (by role, §7.3).

**Closes:** survey gaps 2, 3 and 12; the plan §6 line on the `CHECK_EXECUTION` producer.

### I8. The integration entry and what derivation reads back

The entry (`admission_entry`, `engine.py:525-540`):
- `base_commit = B_n`;
- `admitted_commit = C_n`;
- `integrates = id(Y)`: `id(X)` in the empty and unmoved branches, read directly; `id(X')` in the merge branch, where
  derivation recovers `X` from `integrates`, `base_commit` and `admitted_commit` (I5). So the entry needs no frame
  field and schema 1's admission section is unchanged (design check B5). An empty integration has `admitted_commit =
  base_commit` and no publication effect (§22.2, I9);
- `adopted_deltas = frame.entry_deltas()`, `AUTHORED` and, under A12, `ADOPTED` keys. History reads `Σ` only from
  them (`history.py:110-131`), so an integration must carry them;
- `obs = B_n`.

Today an accepted integration would record `admitted_commit = expected`, `integrates = None` and no deltas (survey
gap 8).

The trial (`derivation/extension.py:42-60`) uses `C_n` itself, a real commit, in place of the pseudo-commit
`"trial:merged"`. So Phase F 6c's "the committed entry equals the trial entry" holds for integrations.

The ledger's entry commit lists `C_n` and the rerun trees among its parents (§21), which keeps them reachable once the
isolated ref is dropped.

**Derivation reads back:**
- `History` registers the integration;
- `State.integrated` maps `X`'s enactment to its first integrating position, whatever `pub(n)` is (§5.2's "an
  integration is permanent"; SD-26). So an `OVERTAKEN` or fenced integration still counts as integrated, and its
  re-application is a new task.
- `Items.out(o)` reads the tree of `C_n`, so drift re-dispatch follows an overtaken one.

`foreign_changes`' diff against a never-observed `C_n` (`state.py:484-486`) is GR14's and stays with L8.

**Closes:** survey gaps 7 and 8.

### I9. The publisher

**Owner.** A component of Admission, `admission.publish`, holding this incarnation's identity (built, F4) and its
attempted set in memory only (§22.3: "No durable attempt log exists"). It is wired only by an explicit composition over
a scratch product repository (§8). The production composition root wires none, as with `fixture_witnesses` today
(`engine.py:136-152`).

**Effects** (revision 1; design check B3). An entry has a publication effect `(B, C)` when it is:
- an admission with `C_n ≠ B_n`: `(B_n, C_n)`;
- a fencing absorption `k` of `n`: `(B_n, F_k)`.

`pub` classifies each effect by §22.2's table, read with that `(B, C)`. Today's `Publication` classifies admissions,
and L7 extends it to fencing absorptions, with one difference (revision 2; re-check NB2): **a fence effect has no
equivalent publication**. `F_k` has `tree(B_n)` and the built ancestry is reflexive, so `B_n` itself would count as
"descending from `B_n` with `F_k`'s tree" (probe p4). So for a fence effect only `F_k` itself counts:
- `pub(k) = PUBLISHED` iff some later `obs` equals `F_k` or reaches it;
- "the fence landed" (I10) is derived from `F_k` being reached, never from `pub(k)` alone.

A paused fence publisher thus leaves `k`'s effect `PENDING`. The next
incarnation that finds `L = B_n` is not `k`'s publisher, so it fences again after the takeover wait with a new fence
commit `F_{k'}`. That is §22.3's failure point "Fence publisher paused: another incarnation fences again with a new
fence commit." Without this, the next Admission would append a plain absorption of `B_n`, and `n`'s paused publisher
could still apply `B_n -> C_n`: a `LATE_PUBLICATION` the procedure is meant to prevent.

**When it runs.** After an entry with an effect is admitted (quorum, §22.4) and before the next append, whenever that
effect's `pub` is `PENDING`. It replaces F39's halt (`engine.py:218-244`). It applies §22.3's procedure exactly,
written here for an admission `n`; a fencing absorption's effect `(B_n, F_k)` takes it with `F_k` in place of `C_n`
and `k` in place of `n`:
- `L = B_n`, and this incarnation is `n`'s publisher and has not attempted `n`: compare-and-swap `B_n -> C_n`, mark
  `n` attempted, then read `L` again;
- `L = B_n` otherwise: after the takeover wait, append a fencing absorption `k` (I10); once `k` is admitted, its own
  publisher compare-and-swaps `B_n -> F_k`;
- `L = C_n`, or (for an admission's effect only) an equivalent publication equal to `L`: the next entry is appended
  with `obs = L`;
- anything else: an absorption of `L`, classified `PUBLISHED` or `OVERTAKEN` by reachability (built in
  `Publication`, with F43's limit below).

**Equivalence below `obs`** (revision 3; Review V2). §22.2's third row counts "`C_n` or an equivalent publication"
reachable from `obs`, and `late(n)` does too. The built `Publication._reaches` (`derivation/publication.py:40-47`)
tests whether `C_n` is reachable from `obs`, or `obs` itself is an equivalent publication. It does not search the
commits between `B_n` and `obs`. Phase F's F43 states this conservative class: "a deeper equivalent publication,
below an `obs` that neither is nor reaches `C_n`, is not searched, so such an admission reads `OVERTAKEN`", and plan
row 10a defers it. Before integrations the class was vacuous, since a records-only admission has no effect. With
integrations it is not, so C24 puts it:
- **Unaffected:** the table's second row and step 9's acceptance, which need an equivalent publication equal to `L`
  or `obs`. The built test decides that exactly.
- **What a false `OVERTAKEN` costs** (revision 4; re-check NB1). Only what depends on the class:
  - `pub(n)` is mislabelled;
  - a later `obs` reaching `C_n`, or itself an equivalent publication, raises a false `CRITICAL` `LATE_PUBLICATION`,
    with I10's human decision.

  The rest of §22.2's `OVERTAKEN` consequences do not follow here. The admission's records are re-evaluated against
  the new head `obs` whatever the class (§5.2's `E_k`). No new run starts, since a subject's run changes only when its
  current revision changes (§10.2), and the absorbed tree keeps `n`'s revisions where `obs` leaves `n`'s units alone.
  Its item obligation's predicate then still holds, since the absorbed tree carries `n`'s outputs, so a
  re-application, the source of §22.2's new runs, is refused as a duplicate discharge. Where `obs` changes `n`'s
  units, any new run or drift is the absorption's, whatever the class.
- **Where it can arise:** only where an actor other than this publisher puts `C_n`'s tree on the ref, and another
  commit lands above it before Admission observes. In G2 no governed ref is published (§8), so only fixtures reach it.

**Takeover wait.** A policy key `publication.takeover_wait_seconds` with the proposed default 300 (Manual §0.6 gives the
value and no name, so the name is a delegated policy-schema detail: C23). The clock is injected, so fixtures control
it.

**ABA.** Every `L = B_n` that is not this incarnation's first attempt is fenced (§22.3). A foreign return to exactly
`B_n` after a fence is detected as `LATE_PUBLICATION`, the disclosed residual.

**Step 9's acceptance.** The strict `obs == expected` test (`_admit_once`, `engine.py:434-516`) becomes "`obs` is `E` or
an equivalent publication of it equal to `obs`" (§22.2's second row). An equivalent publication is a commit reachable
from `obs` (or equal to it) that descends from `B_n` and has `C_n`'s tree (§22.1); the second row needs the one equal
to `obs`. When `obs ≠ E` is accepted, `E` becomes `obs` for that entry's
expected head (§22.2: "`E` becomes `obs` (same tree)"). `History._fold` is changed to read it so.

**The observe-only pass.** `cli._pass` (`cli.py:232-248`) refuses any `obs` that does not descend from the expected head.
It is the real shadow ledger's pass and is unchanged (F1). The publisher's fixtures use their own composition.

**Fitness.** `admission.publish` holds the integration ref's compare-and-swap and the fence commits as its stated
purpose (fitness sensor, `tests/ssds/fitness.py:115-121`). It also writes `C_n` from I5's spec, as Phase F 6g lists
("the merge commit for `C_n`"). Its stated purpose is widened to say so. The Dispatcher's rerun commits are its own
execution-effects writer's (I5).

**SD-162** ("an absorption needed while a publication is pending halts under §22.3") is realized by this procedure.
The halt becomes the procedure's own steps, not a refusal (design check N13).

**Realizes:** catalogue and Manual §22.1-§22.4, the failure-point table included, with F43's conservative class for
§22.2's third row and `late(n)` (C24); Phase F 6g; SD-162.

**Closes:** survey gaps 5 and 6; design check B3 and N13.

### I10. Fences and settlement

**Derived facts** (S0, from the ledger alone):
- **Fence commit** `F_k`: tree `tree(B_n)`, parent `B_n`, message `ssds fence <ledger_id> #<n> by #<k>` (§22.3,
  specified). Written by `k`'s publisher.
- **Fencing absorption** `k`: an absorption with `obs_k = B_n`, which classifies `n` as `OVERTAKEN`, and fence section
  `{base: B_n, fence_commit: F_k}` (schema built). `E_k = F_k` (built, `history.py:130-131`).
- **`settled(n)`:** some later admitted entry's `obs` is not `B_n` (§22.3). Across a chain of fences only an
  observation away from `B_n` settles.

**The fence attention.** When the first fencing absorption of `n` is admitted, derivation raises a `CRITICAL`
`HUMAN_ATTENTION(fence, n)` (§15: "raised when the fence is admitted, decidable once it settles"). It is shown waiting
until `settled(n)`.

**The human's decision.** A `HUMAN_DECISION` naming the attention that the outcome below names. R30's restriction
(`legality.py:105-107`) is widened for these targets only. The outcomes map onto the existing closed set
(catalogue §3: `ACCEPT`, `REJECT`, among others). `ACCEPT` means `n`'s effect should stand, and `REJECT` that it
should not.

**One event, one decision** (design check N12):
- **A landed fence:** the decision answers the fence attention.
- **A late publication:** settlement shows that `C_n` landed after all. The `LATE_PUBLICATION` integrity finding
  raises its own `CRITICAL` `HUMAN_ATTENTION` (§15.4, §22.2), and the decision answers that attention (revision 2;
  re-check NB4: catalogue §3.4 closes `HUMAN_DECISION`'s target to "a human-attention obligation").
  - **`INTEGRITY(f)`** for that finding is answered by the same decision: its human part is that decision. Its
    standing principal's part is the `COORDINATE(plan)` that a `REJECT` derives. So no separate principal answer is
    admitted for it.
  - **The fence attention** is no longer derived once `late(n)` holds, so the event is not decided twice.
  - **An earlier decision stands** (re-check N-e). A fence decision already admitted before an ABA return reaches
    `C_n` keeps its consequences, as ordinary work: a re-dispatched task proceeds, and its integration meets
    `OBLIGATION_REENACTED` or drift as usual. The late publication is a new event with its own decision.

| What landed | Decision answers | `ACCEPT` | `REJECT` |
|---|---|---|---|
| the fence `F_k` | `HUMAN_ATTENTION(fence, n)` | re-apply `n`: the item is re-dispatched as a new task and enactment, an ordinary revalidated admission onto the fence (§22.2, §22.3, R12) | keep the fence: §10.4 route 1's kept fence, `COORDINATE(plan)` until a coordination decision answers it (`AMEND` or `DECLINE`) |
| `C_n`, late (`late(n)`) | the `LATE_PUBLICATION` finding's `CRITICAL` `HUMAN_ATTENTION` | accept the late publication: the product keeps `C_n`, and the absorption reaching `C_n` derives `JOINT_INVARIANT` (§10.2's row) | revert: `COORDINATE(plan)` (only `AMEND`: it adds the revert item and withdraws or amends `n`'s item; revision 10, SD-176). The revert is "an ordinary admission" (§22.3), and this routes it through the item's principal |

Every other outcome on these targets (`ACKNOWLEDGE`, `ANSWER`, `REDIRECT`, `MOOT`) stays `SCHEMA_UNSUPPORTED` (R30),
since it would answer the attention without making §22.3's choice.

**`NOT_SETTLED`.** Step 7 refuses a human decision on a fenced admission while `n` is unsettled. Under F41 that is a
human record of a decision kind that names `n`'s records or integration or answers its fence attention. Never-lost
records stay exempt (step 6, step 7: "Never-lost records are admitted whatever the state of their task"), as F41
states. That is the one reading under which the two step 7 sentences both hold.

**The item route.** §10.4 route 1 reads the attention and its decision. A kept fence routes `COORDINATE(plan)`, and the
built `DECLINE` for condition `"kept-fence"` (`items.py:806`, `briefing.py:438`) becomes reachable. `items.py:34`'s "no
fence route" is replaced.

**An admission that is not an item's integration** (a principal's plan change, a `CONTRACT` task; revision 10): a
fence `ACCEPT` derives `COORDINATE(plan)` for the principal to re-submit the change (SD-177); a fence `REJECT` keeps the
fence; a late `REJECT` derives `COORDINATE(plan)` answered only by an `AMEND` reverting the change (SD-178). The
gate-lift plan's R91 and R86 detail both.

**Re-application** is a new task and enactment. So every `NATIVE` D1/D2 subject it changes needs a new run and a new
revising review, acceptance and gate (§22.3), with `OBLIGATION_REENACTED` refusing the old enactment's second
integration (SD-26).

**Realizes:** catalogue §8.3 step 7, §10.4 route 1, §15 and §22.3; Phase F 6f with F41; SD-73; §31's case "Human
decision while a fence is pending: rejected (`NOT_SETTLED`)".

**Reads:** the outcome mapping and the late-revert route (C22).

**Closes:** survey gap 4.

### I11. Adoption at integration (A12)

An integration with `A ≠ ∅` stays `SCHEMA_UNSUPPORTED` (`engine.py:811-813`) until A12 is accepted (SD-161). So do
rebase frames with `A ≠ ∅`, which detailing check B3 requires: §6's line "with `A ≠ ∅` until S-8 and L4" is kept,
not dropped. Once A12 is accepted:
- its frame `ABSORB` declares frame `id(X)` and acts in every frame of `X`'s enactment, `X'_H` included (§5.2);
- the adoption condition is read at the integration of `Y`;
- S-8's rebase rule (`A' = A` only while each delta is current, else `REF_TRANSFORMATION`) is checked at step 4 of
  that integration;
- the Dispatcher's wait rule (A12 point 8) joins I6's "when the Dispatcher submits".

**A12 needs two alignments** (revision 1; design check B2). Both go to the A12 session as inputs once C18 and C19
are decided. Neither is applied here.
1. **R38.** A12 revision 1 (§4.6) says S-8's rule is read "at the integration, where R38 integrates `X` itself at the
   moved head". R38 was withdrawn (gate-lift plan §4.4), and under C18 the integration at a moved head is of the
   rebase `X'`, in the same enactment. It should read "at the integration of `X`'s enactment (itself or its rebase,
   I5)".
2. **The refused integration.** A12 revision 1 relies on "that refusal, like every refused integration of a pending
   candidate, is a new iteration (§10.4)" (§4.4), and its point 8 has the Dispatcher submit once the condition can no
   longer hold "and the refused integration is a new iteration". Under F35, as built and as kept here, neither S-8's
   stale-delta `REF_TRANSFORMATION` nor the adoption condition's refusal is a merit code. Such a refusal leaves `X`
   pending, which would strand it. This design ends `X` in derivation instead (I1 end 7), so the Dispatcher never
   submits a doomed integration. A12's point 8 and its §4.4 sentence should say so: "the candidate is a new
   iteration once the condition can no longer hold".

   The alternative, making both codes merit codes in F35, is weighed and not taken: a merit refusal needs the
   Dispatcher to submit a request it knows Admission must refuse.

### I12. The principal's candidate (revision 11)

**Why it is here.** I1 and I6 define a pending candidate, its ends and its integrating request for an item
obligation only. A principal's plan-unit candidate has none of these:
- an `AMEND`'s plan change (C8, SD-156; and the late-revert and re-apply coordinations of SD-176 to SD-178);
- a `CONTRACT` task's contract.

L6 left the `AMEND`-only coordinations waiting on "the principal's candidate contract" (gate-lift plan §4.8, K4).
L7f builds this mechanism.

**The texts.**
- **§15.5:** "An `AMEND` decision is followed by a plan-unit change authored by the principal in the same
  coordination request; Admission checks binding and role, runs lint with the plan invariants, and integrates the
  plan-unit change, which enacts nothing by itself. Whether each changed item stays issuable is derived from its plan
  acceptance and the computed amendment class (§13.4)."
- **§13.1:** a work contract is "plan content authored by the plan's principal ... accepted by the item's
  `PLAN_ACCEPTANCE`".
- **§13.6:** the `COORDINATE` and `CONTRACT` system contract is "write scope the plan's units; slots `claims`".
- **§12.3:** the Principal's write-scope rule is "its plan's units only".
- **§12.4:** R1 is recorded as "coordination decision or plan-unit change; challengeable; never acceptance".

**The contract.** A candidate-submitting result bound to a `COORDINATE` or `CONTRACT` task resolves the §13.6 system
contract, not conformance's refusal "names its item's contract revision":
- **write scope:** the units of the bound obligation's plan (`o.plan`; for an event-keyed coordination, R91's
  admission plan), as `Σ` holds them at the frame;
- **required slot:** `claims`.

A result with no plan (gate-lift plan N2: a coordination that fell back to the human) resolves no plan. Its candidate
is refused `AUTH_WRITE_SCOPE`, so the coordination stays with its disclosed human fallback.

**One request, no pending candidate.** A principal's candidate integrates in the request that fixes it, or not at
all, when that request's result is clean and its decision (for an `AMEND`) is admitted in the same entry. A result
stating a memory uncertainty is clean only when a standing human decision accepts it and the result cites it
(§16.11 (g)(2)); otherwise it is C33 (ii) on route 2, or (iii) on route 1. Only an `AMEND` carries a plan change
(§15.5): a candidate whose request carries another decision (`DECLINE`, `RESOLVE_LOCAL`, ...) is refused
`AUTH_WRITE_SCOPE` with it. Admission refuses the integration whenever the request's `AMEND` is
refused, alone or not (§8.3 step 7 refuses every principal decision of a non-clean result), so a plan change never
integrates without its decision (§15.5's coupling; third same-family re-check B7).
- **`AMEND` (§15.5, as the text says):** the request carries the `COORDINATION_DECISION` `AMEND`, the same task's
  `TASK_RESULT` submitting `X`, and `candidates: [C]`, with `claims: []`. Admission:
  - checks binding and role, and C8;
  - runs plan lint with the plan invariants on `D_n[Y]`. A plan that fails is admitted as content and its changed
    items are not issuable (catalogue §11.3; revision 16 corrects "a lint error refuses");
  - checks the write set against the plan's units (`AUTH_WRITE_SCOPE`);
  - integrates `Y` by I5, I6 (steps 1-8, with step 6's frame record), I8 and I9. `X` is read back from the entry's
    own result (gate-lift plan R97).

  **`claims: []` is a reading.** §11.5's last paragraph has a coordination request claim "discharge of the decision
  obligations it resolves". As built and as Phase E's E31 reads it, a decision answers its `COORDINATE` by naming it,
  and is not a discharge claim, so the integration claims nothing.
- **`CONTRACT`:** C33 (i).
- **A refused request admits neither the decision nor the result** (a conflict, the write scope, C8). The one
  exception is §8.3 step 7's result-caused refusals, decided records-only (revision 16; gate-lift plan R121). The
  coordination stays owed, and the principal can resubmit a corrected candidate at the new head, so this is not a
  strand.

**What follows from that:**
- There is no pending reading, no ends and no step 7 pending check, and no `REVIEW(X)` precedes it. Acceptance
  follows integration, as the texts place it:
  - an R2 amendment (§13.4), or a new contract, makes the item revision's `PLAN_ACCEPT` owed, and the item is not
    issuable until it is accepted;
  - an R1 tightening stays issuable and challengeable.
- `REVIEW(X)` for a non-item candidate is never derived for a candidate integrated this way, since its task is
  integrated.
- **A head move** is I6's: Admission rebases (I5's merge branch). A conflict refuses the request
  (`STRUCT_MERGE_CONFLICT`), and the principal resubmits.
- **Publication, fences and late publication** are I9's and I10's, as for any effect. SD-177 and SD-178 already
  route a principal's fenced or late admission.

**A result stating a memory uncertainty: C33 (ii).** §8.3 step 7: a result stating an uncertainty no standing human
decision accepts "refuses every passing judgment and principal decision in the request while its never-lost records
and the result are admitted". C7 (SD-155) then makes that candidate's `REVIEW(X)` wait on the attention, and admits
a passing review only with its standing citation. So on route 2 the principal's `X` is admitted alone, and its
decision refused. On route 1 (a `CONTRACT` result, or any principal result submitted without its decision) its
uncertainty is accepted only through `REVIEW(X)`'s template 5 (R28). Neither is the one-request path: C33 (ii) and (iii).

**L3's refusal 3** (plan units in an integration's write set, `AUTH_WRITE_SCOPE`) is replaced, for a principal-bound
integration only, by the plan's-units write scope above. An implementer's write scope never holds plan units
(§12.3), so for every other binding it is the ordinary write-scope rule.

**L6's staged wait** on the `AMEND`-only coordinations is removed: an `AMEND` carrying its plan change is now
admissible. R86's "pending" `AMEND` state (a plan change neither integrated nor refused) is unreachable on ledgers
Admission writes, where the plan change integrates with its `AMEND` or neither is admitted. It is kept for fixture
ledgers.

**Realizes:** catalogue §12.3, §13.1, §13.6, §15.5; SD-156's plan change, now integrated; the gate-lift plan's L3
refusal 3 and K4.

**Inputs** (gate-lift plan R112): catalogue and architecture §15.5; §11.5's last paragraph; SD-156; Phase E's E31;
SD-177 and SD-178's "re-submit ... as a new request"; §12.3, §13.1, §13.4, §13.6; R27 and C7.

**Reads:** `claims: []` (§11.5); C33 (i) and (ii).

## 5. The accepted texts this design touches

| Text | Disposition | Where |
|---|---|---|
| catalogue §5.2, Manual §5.2 (enactment with clean machinery rebases) | realized | I5 |
| catalogue §7.2 (frame structure), §7.3 (roles; unit entries of executions) | realized; read under one structure | I2, I5, I7 |
| catalogue §7.3's "otherwise rebase or re-review", "judged at its merged revision" (detailing N8) | read: "rebase" is I5's, which needs no own-unit move; "re-review" is I4's. No conflict remains on a reachable history, but the wording goes to SD-120 | I2, I4 |
| catalogue §7.4 (no frame without a clean merge or well-formedness; §11 routes a new iteration) | realized by end 3a for conflicts and ill-formedness; **departed from for a freeze**, which waits on its challenge (C19; SD-120) | I1, I2 |
| catalogue §7.6, Manual §7.6 (rebase, condition 1, failing assessment across the lineage) | realized | I5 |
| catalogue §8.1, §8.3 steps 2, 6, 7, 8, 9, §8.4, §8.6 | realized; `OBLIGATION_EVIDENCE_UNRERUN` added within a delegated family (straining §8.4's "by step", C21); step 2 **narrowed** by `C' = icommit(X, B')`, a rebase frame only in the merge branch, and `REF_REBASE_IDENTITY`, a new member of the delegated `REF_*` family; step 7 adds "`X` is the obligation's pending candidate" | I5-I9 |
| catalogue §8.3 step 3 (retired keys authenticate only never-lost records) | realized; end 8 follows from it | I1 |
| catalogue §26.1 (components; "never depend on each other's internals"), §26.2 (fitness) | realized: one pure spec in Derivation, two writers (the Dispatcher's execution effects, Admission's publication effects); a new `GIT_WRITERS` row; `admission.publish`'s purpose widened to `C_n` | I5, I9 |
| catalogue §21.2, ledger schema 1's admission section | unchanged: `integrates` names `X` itself for an empty or unmoved integration; `X'` recovered from `integrates`, `base_commit`, `admitted_commit` in the merge branch | I5, I8 |
| catalogue §10.4 (an empty drift candidate "integrated as an empty transformation (`C_n = B_n`)") | realized: the empty branch integrates `X` itself, at any head | I5, I8 |
| Phase F 4c-iii's producing context (`write_scope` compared) | **changed**: a re-attestation's producing context is `item_key` and `X`; scope checked at step 3 | I3 |
| SD-52 (a loosening keeps the obligation; plan acceptance needed) | realized: `REVALIDATE(x)` waits on `PLAN_ACCEPT` | I3 |
| catalogue §8.3 step 7 ("a non-current contract revision") and §8.1 (the binding fixes the contract revision), for an integrating request | read: the revision `X`'s current result is bound to (C20) | I6 |
| catalogue §3.4 (`HUMAN_DECISION` targets a human-attention obligation), §10.2 (`INTEGRITY`), §15.4 | realized: the late-publication decision answers the finding's attention and, through it, `INTEGRITY(f)` | I10 |
| catalogue §22.1-§22.2's equivalent publication | realized for admissions' effects where it equals `obs` (the second row, step 9); **narrowed** for the third row and `late(n)` by F43's conservative class, kept through G2 under C24 (a), realized under C24 (b); none for a fence effect (reflexive ancestry) | I9 |
| catalogue §9.1 ("rebased, re-derived, ... never rejected outright") | realized by Admission's rebase at validation | I6 |
| catalogue §1.2 and §1.8 (`ssds.manifest` a unit) | realized as written; churn disclosed | I2 |
| catalogue §4.1 (dependence paragraph) and §4.3 (`REVIEW` row: newest result for the same candidate) | realized | I3, I4 |
| catalogue §10.2 (`REVALIDATE`, `REALIZE` "in the frame"), §10.3, §10.4 (routes) | realized | I1-I4, I7, I10 |
| catalogue §11.5 (3), Manual §11.5 | realized; the request claims its obligation | I5, I6 |
| catalogue §12.3 (no investigator `REVALIDATE`) | interim: ends `X`; to SD-120 | I3 |
| catalogue §13.6, SD-77 | read: the original task's item contract at its current, plan-covered revision at `issued_at_position` (C20); §13.6's wording to SD-120 | I3 |
| catalogue §13.4 (R1 by subset) | realized: end 5 | I1 |
| catalogue §6.3 (`tree(o)` a commit), §17.5, §21 (reachability) | realized | I5, I7, I8 |
| catalogue and Manual §22.1-§22.4 (a fencing absorption's own effect included) | realized, with F43's narrowing above (C24) | I9, I10 |
| catalogue §7.6 condition 1 ("or a clean rebase of it") | read by enactment, so a sibling rebase counts | I5 |
| Phase F 5e, 5f, 6f, 6g; F33, F35, F38, F39, F41, F42, F43 | 5e-6g realized; F33, F35, F41 kept; F43 kept through G2 under C24 (a), now reachable by integrations; F38 kept (SD-162); F39 replaced by I9; F42 replaced by I7 for integrating requests, kept at SD-72's wording for records-only adoptions, which **extends SD-72** beyond "until step 8 is built" (C21) | I5-I10 |
| SD-162 (the halt under §22.3) | realized by the publisher's procedure | I9 |
| F36 | unchanged; the re-attestation binds the current revision | I3 |
| F73 | its "for the same task" re-read as "for the same candidate" | I3 |
| SD-70 ("a frame derives none") | lifted for frames of pending candidates at L5 | I7 |
| SD-161 (A12) | composed; A12 needs two alignments (R38; the refused integration) | I11 |
| Manual §5.10 (b) and §8.3 step 7 (judged content that no longer matches: a new iteration); catalogue §10.4 (an integration refused for stale retained units is a new iteration; `REVIEW(X)` derived only while what it judged can still be current) | realized by end 9 (revision 17, SD-268 (b)), read through SD-268 (a)'s support check on `ssds-rules/4`; `/1` to `/3` frozen | I1, I6 |
| SD-282; catalogue §10.4 (pending routes and never-lost judgments); Manual/catalogue §13.7 (partitioned execution) | accepted end 10, built and qualified on `/4` within §6/§10's bounded receipts; preserves composite routing and objections; Manual/catalogue edits, if any: none identified (§6) | I1, I4, I6 |

## 6. Confirmations owed to the stakeholder

Each recommends (a).

**C18, how the rebase is realized (S-15).**
- **(a) Materialized by one deterministic function (I5).** The integration commit `icommit(X, H)` is `C'` of the
  rebase `X'_H` whenever the head moved and the merged change is not empty (I5's merge branch). The Dispatcher
  materializes it for reruns and Admission at validation. Every text in the rebase family is realized (§5's I5
  rows). Costs:
  - a new writer of product-repository commit objects in the Dispatcher's execution-effects owner, a new
    `GIT_WRITERS` row with the governed-repository refusal;
  - `admission.publish`'s stated purpose widened to write `C_n` (Phase F 6g already lists it);
  - one pure spec in Derivation that both writers call, so they never depend on each other (§26.1);
  - derivation recovering `X'` from the entry by computing `icommit` in the merge branch, with no schema change, and
    step 2's `REF_REBASE_IDENTITY` so that the recovery is unambiguous (Review V1);
  - deterministic commit metadata (C23);
  - Admission computing a merge at validation;
  - step 2 narrowed to `C' = icommit(X, B')`.
- **(b) Merged, no `X'`.** The integration of `X` at a moved head admits `M_n(X)`, and Admission still writes a commit
  carrying it, since `C_n` and `tree(o)` must be commits (§5.2, §6.3, §22.2). No record declares a rebase frame. This
  leaves unrealized: catalogue and Manual §5.2's "with its clean machinery rebases", catalogue §7.6's rebase paragraph
  and condition 1's "or a clean rebase of it", Manual §7.6's rebase sentence, catalogue and Manual §8.3 step 2,
  SD-69's `rebases` field, F33 and Phase F 5e. It reverses batch 6's S-11 ("decided by the accepted texts") and the
  accepted L4 row, so it needs Manual text, not only the SD-120 batch. It still needs a commit writer for `C_n` and
  the reruns, so it saves no writer. **Its merit** (Review note): the integration's identity is `X`'s, so there are
  no rebase identities, no recovery of `X'` from the entry, no step-2 identity check, no `REF_REBASE_IDENTITY`, and
  no frame-`X'` counting. Equal writer count is not equal total complexity: V1 found (a)'s defect in exactly that
  recovery machinery.

  Recommended: (a). It realizes the texts as written, where (b) needs Manual text reversing an accepted reading. The
  price is the recovery machinery above.

**C19, the own-unit move and the pending candidate's ends (S-16, I1, I2).**
- **(a)** As I1 and I2 state:
  - one structure, the frame's;
  - latches over admitted history: own-unit move, no frame, out of scope, adoption lost, unbindable;
  - a freeze waits on its challenge (a departure from §7.4's "routes a new iteration" for a freeze only);
  - `ssds.manifest` a unit by its bytes;
  - coverage by containment (R6);
  - derivation routes the new iteration, and Admission adds only step 7's pending-candidate check;
  - a state-dependent `INCOMPLETE` waits; a result-intrinsic one is the iteration route.

  Costs of (a):
  - a revert never revives an ended candidate, so its work is redone;
  - every latch spends an iteration of the budget (§10.3), so head races alone can reach `COORDINATE(plan)` (§10);
  - two concurrent manifest changes force a new iteration;
  - each issue-key retirement ends every pending candidate it bound (end 8).
- **(b)** A state rather than a latch: a revert revives `X`. That needs a rule for two live candidates of one
  obligation, which no text gives.
- **(c)** The manifest per declaration key (batch 7 N1), which departs from catalogue §1.2 and §1.8.
- **(d)** A freeze as end 3a too, as §7.4 reads literally: the candidate ends. Its merits: no departure from §7.4,
  and no pending candidate held across an adjudication. What follows while the freeze stands (revision 3; Review V3):
  - a new task's candidate making the same structural change has no frame (§7.4), so its `TASK_RESULT` is refused at
    admission and never enters S0 (F37);
  - a refused result is not an iteration: `iterations` counts admitted `TASK_RESULT` records only
    (`derivation/items.py:247-263`), so refused retries spend no budget and never reach `COORDINATE(plan)` by
    themselves;
  - what bounds them is the task's own answer: an admitted `BLOCKED` result (which counts), a report, or a candidate
    that avoids the frozen structure. Otherwise the obligation is re-dispatched and the work refused again. Holding
    the item's dispatch until `ADJUDICATE(c)`, as (a) holds `X`'s, would need a rule no text gives.

  Its costs: the candidate's work is lost even when the challenge is resolved in its favour, and either repeated
  refused work or a new dispatch-wait rule.

**C20, the contract a re-attestation binds (batch 7 B3).**
- **(a)** I3's reading of SD-77 and §13.6: the original task's item contract at its current revision at the
  `REVALIDATE` envelope's `issued_at_position`, resolved historically there, and bound only once a current plan
  acceptance covers it (SD-52). This reconciles catalogue §4.1 ("revalidated with the new checks run"), §13.6 and
  SD-77, and leaves F36 unchanged.

  Costs of (a):
  - it is a reading of SD-77's "the contract of the original record's task", so §13.6's wording goes to SD-120;
  - it changes Phase F 4c-iii's producing context for a re-attestation (`write_scope` no longer compared);
  - it reads step 7's "contract revision" for an integrating request as the revision `X`'s current result is bound
    to (I6), not the producing envelope's;
  - F73's "for the same task" is re-read as "for the same candidate";
  - an investigator's stale result ends the candidate until SD-120 (I3).
- **(b)** The literal reading, the original task's revision. Then an R1 tightening leaves every re-attestation stale
  (F36) and the new checks unrun, against §4.1. That is a SERIOUS CHALLENGE to catalogue §4.1 against §13.6 and SD-77,
  owned by the catalogue's §13.6 with SD-77 at the stakeholder. Under (b), until it is settled, an R1 tightening of a
  pending candidate's item ends `X` (a new iteration).

  With (a): the investigator interim (I3) and F73's re-reading are confirmed with it.

**C21, waiting for reruns, and frame evidence (I7).**
- **(a)** `OBLIGATION_EVIDENCE_UNRERUN`, a non-merit member of the delegated `OBLIGATION_*` family, for affected
  evidence not yet rerun and assessed on the merged tree. SD-70's "a frame derives none" is lifted at L5 for frames of
  pending candidates, so the frame derives `REALIZE` and `ASSESS`, and an assessor judges reruns before integration.
  Records-only adoptions keep F42 at SD-72's wording. SD-72 bounded F42 "until step 8 is built", so keeping it
  after L5 extends that decision, and is the stakeholder's to confirm. With `M = T_n` an adoption's realizations
  often still hold, so this refuses some adoptions that step 8 would admit (re-check N-c).

  Costs of (a):
  - a step-8 code in step 7's family strains §8.4's "grouped by step";
  - assessor work before every integration whose change touches evidenced units;
  - records-only adoptions stay refused while a realization reads their write set (I7), which extends SD-72's
    "until step 8 is built".
- **(b)** Refuse `REGRESSION` whenever affected evidence is unrerun. A merit code would discard every candidate that
  touches evidenced code (F35), which strands sound work.

**C22, the fence decision (I10).**
- **(a)** `HUMAN_DECISION` `ACCEPT` or `REJECT`, mapped as I10's table:
  - on `HUMAN_ATTENTION(fence, n)`: re-apply or keep a landed fence;
  - on the `LATE_PUBLICATION` finding's `CRITICAL` `HUMAN_ATTENTION`, which also answers its `INTEGRITY(f)`: accept
    a late publication, or revert it through
    `COORDINATE(plan)`.

  One event, one decision. R30 is widened for these targets only, and the other outcomes stay refused.

  Costs of (a):
  - a revert takes a coordination round through the principal, not a direct human change;
  - the outcome names carry the meaning "the effect stands" or "the effect does not stand", which no text states.
- **(b)** A dedicated decision record kind. That needs catalogue text (§3.6's closed schema), and the existing outcomes
  already distinguish the two choices.

**C23, the D4 details the texts leave open (I5, I9).**
- **(a)** The integration commit:
  - parents `[H, C]`, which descends from `B_n`, as an equivalent publication needs (§22.1);
  - author and committer a fixed SSDS machinery identity, with no person's name or address;
  - a constant time (`0 +0000`), so the commit is a function of trees and ledger identities only;
  - the SHA-1 object format, fixed by the system version, with other formats refused;
  - message `ssds integrate <ledger_id> <id(X)> onto <H>`;
  - an empty merged change gives `C_n = B_n`, integrating `X` itself (I5).

  The policy key `publication.takeover_wait_seconds`, default 300.
- **(b)** Name other choices. Only determinism and descent from `B_n` are required by the texts.

**C24, equivalent publications below `obs` (I9; Review V2).**
- **(a)** Keep Phase F's F43 conservative class through G2. An equivalent publication counts where it is `obs`
  itself; otherwise `C_n` must be reachable from `obs`. A deeper one reads `OVERTAKEN`.

  Costs of (a):
  - catalogue §22.2's third row and `late(n)` are narrowed, disclosed at L10;
  - a false `OVERTAKEN` mislabels `pub(n)`, and a later observation reaching `C_n`, or itself equivalent, raises a
    false `CRITICAL` `LATE_PUBLICATION` with its human decision (I9). No new run or re-application follows;
  - it must be reopened before a publisher is wired for a governed ledger.

  In G2 (§8) no governed ref is published, so no governed publication is exposed. Scratch and fixture cases are
  still misclassified, and can cost debugging effort and a human decision on a false `LATE_PUBLICATION`.
- **(b)** Realize the full rule at L7. Derivation takes an injected reader of the commits between `B_n` and `obs`
  (an ancestry-path walk over the ledger repository, composed like `content.ancestry`). The third row and `late(n)`
  test each for `C_n`'s tree. Its costs: a new reader in `content` and in the composition root, and a walk per
  classification bounded by the commits between `B_n` and `obs`.

  Recommended: (a), for G2. (b) is the realization a governed publisher needs.

**C33, the principal's candidate beyond §15.5's ordinary `AMEND` (I12; revisions 11-14).** The cases:
- **A, clean:** the result states no memory uncertainty, or a route-2 one that a standing human decision accepts
  and the result cites (§16.11 (g)(2)). For an `AMEND` the path is I12's one request, which §15.5 settles. For a
  `CONTRACT` task it is (i) below.
- **B, route 2, not validly cited:** an `AMEND` whose result states an uncertainty, where the request does not
  cite a standing human `ACCEPT` of it in both the result and the decision. That is the complement of case A's
  route-2 condition (Codex re-check M1). It holds whether no acceptance stands yet, or one stands but the request
  omits the citation. §8.3 step 7 admits the result `X` and refuses the decision, and the `pem.unavailable` attention
  is derived unless an acceptance already stands. That is (ii) below.
- **C, route 1:** a `CONTRACT` result stating an uncertainty. No human attention is derived, and §16.11 (g)(1)
  accepts the uncertainty only through an independent review (`REVIEW(X)`'s template 5, R28). That is (iii) below.
- **Not a case:** a `COORDINATE`-bound candidate whose request carries no `AMEND`. Either it carries no decision
  (route 1) or it carries another decision (route 2). It is refused `AUTH_WRITE_SCOPE`, since only an `AMEND`
  carries a plan change (§15.5) and a plan change never integrates without its decision (I12).

Every later principal task submits its own `TASK_RESULT` with its decision (§8.3 step 7; C11, SD-159). No option
reuses an earlier task's result in place of it (Codex re-check M1).

**(i) A `CONTRACT` task's candidate in case A.** No text gives it a path to integration. `CONTRACT` has no discharge
predicate: as built, the obligation is keyed on the item revision and stops being derived when its §10.2 trigger
("an accepted item revision lacking a lint-clean contract") stops holding.
- **(a)** The same one-request shape as §15.5: the result and the integration of its candidate in one request,
  with `claims: []`. The obligation ends when its trigger stops holding at the new item revision. Acceptance follows
  by that revision's `PLAN_ACCEPT` (§13.1: "accepted by the item's `PLAN_ACCEPTANCE`").

  Its cost: a principal's contract is integrated before any reviewer reads it. Only the item's issuability waits on
  acceptance, as for every R2 amendment under §15.5.
- **(b)** I6's two-request path: the result first, a pending candidate, a `REVIEW(X)` by a reviewer, then the
  Dispatcher's integrating request bound to the producing task with `claims: []`.

  Its costs:
  - a review of plan content before `PLAN_ACCEPT`'s, which §13.1 does not name;
  - (iii)'s pending reading and ends, for every contract.

**(ii) Case B, once an acceptance stands.** If one stood already (the citation was missing), no second human answer is
needed. Otherwise it is the human's `ACCEPT` of the derived attention.
- **(a)** Once the `ACCEPT` stands, the coordination's next principal task submits, in one request, its own result citing the
  standing `ACCEPT`, its `AMEND`, and its candidate. That is case A. Its candidate is a new commit,
  with an identity distinct from the earlier `X`'s (a task-distinguished candidate, as §10's D7 describes).
  Re-submitting the same `(B, C, A)` would keep `X`'s first submitter, the earlier ended task, as its enactment,
  submitting result and makers, since derivation takes the first (fourth same-family re-check B4).

  The earlier `X` never integrates by itself. Since the human's acceptance and the new result's citation are what
  (g)(2) requires, no `REVIEW(X)` is derived for a principal's case-B candidate. After `REJECT`, the coordination
  waits for a readable reader (S-10 item 9).

  Its costs:
  - C7 (SD-155) wrote a waiting `REVIEW(X)` for this case, which then never arises for a principal's candidate. C7's
    rule, that a passing review needs the citation, stays true, since no review exists;
  - a second principal task.
- **(b)** Keep C7 as written. The earlier `X`'s `REVIEW(X)` waits on the attention and, after `ACCEPT`, is
  dispatched and passes only with its citation. The next principal task's request, its own result re-submitting the
  same `X` (citing the `ACCEPT`), with its `AMEND`, integrates `X` only once that review has passed.

  Its costs:
  - a reviewer's review that §15.5 does not ask for;
  - a pending reading for the earlier `X`, which ends when the coordination is answered otherwise;
  - an Admission check that the integrated candidate's review passed;
  - `X`'s enactment, submitting result and makers stay the earlier, ended task's, since derivation takes the
    first submitter. Its run identity, enactment frame and `OBLIGATION_REENACTED` follow that task, not the one
    whose `AMEND` integrates it.

**(iii) Case C** (`CONTRACT` only). §16.11 (g)(1) accepts the uncertainty through the independent review.
- **(a)** The reviewed two-request path:
  - the result `X` is admitted alone;
  - its `REVIEW(X)` carries `memory_uncertainty` (template 5);
  - once that review passes, the Dispatcher submits an integrating request for `X`, bound to the producing task,
    with `claims: []` and step 7's pending check reading the pending reading below;
  - `X`'s pending reading ends when the `CONTRACT` trigger stops holding, when its merge conflicts at the head (I1
    end 3a's analogue), or when a merit refusal names it.

  Its costs: a pending reading and ends for this case, and the Dispatcher's integrating request for it.
- **(b)** Keep case C from integrating: `X` is admitted and never integrates, and the `CONTRACT` obligation waits
  for a readable reader (§10.3 allows the wait). (g)(1) says how a review accepts an uncertainty, not that the work
  must integrate, so this is a stricter reading, not a contradiction.

  Its cost: a `CONTRACT` task with unreadable memory waits for the reader, however long that takes.

Recommended: (i) (a), (ii) (a), (iii) (a).

**C34, a plan change that leaves its plan without an Objective (gate-lift plan R122; L7f's same-family re-check B7).**
Catalogue §11.3 admits a failing plan as content. But `PLAN_ACCEPT` is derived only for a plan whose Objective
resolves, and coverage reads the Objective's revision. So after a principal's change that leaves no single Objective
part, or no parseable plan, no obligation restores the plan. The amendment floor's human attention cannot repair it
before L8. L7f refuses such a change `SCHEMA_UNSUPPORTED`, fail closed, until this is decided.
- **(a)** Keep the refusal: a narrow departure from §11.3 for a plan that would have no restoring route.
- **(b)** A new trigger: `COORDINATE(plan)` for a plan whose Objective does not resolve, held by the plan's
  principal.

Recommended: (a).

**C35, the adverse plan-acceptance coordination (gate-lift plan R129; L7f's last re-checks M9, M10, N14).** Catalogue
§10.2 derives `COORDINATE(plan)` on an adverse answer to a plan-acceptance obligation of its items. It was never
built: no derivation reads a `REJECTED` `PLAN_ACCEPTANCE`. Its lifecycle against §5.10's veto (one rejection
reaching several item revisions, per-target relief, tightenings that keep the veto) did not converge in L7f's
detailing. Until this is decided, the plan's uncovered items wait, named and fail closed, as before L7f.
- **(a)** A condition-keyed coordination on the rejection and the current revisions it reaches, read from the
  existing veto owner after relief. It is answered only by an `AMEND` that changes a reached revision, and derived
  again on the new key while the rejection still reaches.
- **(b)** A record-keyed coordination closing on its `AMEND`. A rejection that still reaches afterwards waits on the
  rejecter's relief or the owner's adjudication.

Recommended: (a).

**C-F5B-1 — the whole candidate after a partition (revision 19; answered A by SD-282, record item 149).**
The Claude recheck at `0d706e50` passed the repaired proposal; SD-282 accepted it and option A. The alternatives
below retain the choice and cost history. They are not open implementation options.

- **(A) End the whole item's pending candidate at `p` — accepted.** End 10, **execution partitioned**, is an
  irreversible `/4` latch keying no decision. I1's end-10 contract is the detailed owner: original position and
  partition record, existing ends before it and end 9 last, no frame prerequisite, no later relabeling or revival.
  For a candidate admitted while a valid whole-item partition is already in force, I1 records the coordinator's
  reading of SD-282: latch at the candidate's admission on that earlier partition record, not a new decision.
  It stops pending-only review, revalidation, frame evidence, checks and dispatch while preserving §13.7's
  partition route, required parts, retained work, objections and item-level review. An R1 invalidation may
  reopen the decision under SD-175/C27(a), but subsequent whole work needs a fresh candidate.

  **Cost and next work:** a new lifecycle end, cache identity, real-consumer regression, mutants, model event
  and independent check, all owned in I1. The coordinator assigns the F5(b) build and L10 roles (N4); this
  detailing does not perform or authorize their work. The lost reuse case is the narrow case described under
  B, explicitly given up by SD-282. §10 discloses the old window until build qualification and its retirement
  afterward; scratch construction and design acceptance alone do not retire it.

  **Manual/catalogue reconciliation, if any (N2):** none is identified as owed by this detailing. End 10 is a
  design-only early latch, as ends 7 and 8 are; catalogue §10.4's pending routes and never-lost exception remain,
  and Manual/catalogue §13.7 already separate execution from item identity, require parts and item-level
  review, and reject a superseded part's in-flight integration. SD-282 supplies the whole-candidate end;
  neither preserved item identity nor these analogues alone supplied that policy. I1/I4/I6 now state it without
  changing those owners' routes or judgment semantics. If build or recheck exposes an actual incompatible
  text, return it to its D3 owner and reconcile **if any** change is needed through that owner's acceptance
  process; do not invent a required amendment or silently edit the Manual/catalogue. Accepted text shown
  contradictory or unrealizable requires a Serious Challenge at that earliest owner.
- **(B) Keep no end at `p` and expressly accept the window — not selected.** This would preserve the as-built
  whole candidate although its integration is permanently unavailable under the unchanged partitioned
  contract, with conditional review/revalidation/frame-evidence/check work and potentially unbounded cost if
  parts do not progress. It would need an explicit exception to I1's purpose and reconciliation at catalogue
  §10.4, plus L10 disclosure; no timeout or consumer suppression followed from B. Its positive regression,
  docstring correction, mutants and model would have had to show both the no-progress window and later
  outside-`Δ(X)` end 9/inside-`Δ(X)` end 3, with integration admissibility separate from review readiness.

  **The narrow reuse benefit (N3):** gate-lift plan §4.7 C27(a), accepted by **SD-175** (record item 111),
  permits an R1 tightening to invalidate a partition and reopen its decision. B might then reuse `X` only if
  invalidation precedes any work-changing part integration (otherwise end 9 or 3 already latches), and no other
  end such as 5 intervenes. Even then the principal must re-decide and that `X` competes with the new decision.
  This recovery was not constructed; no possibility/impossibility proof is claimed. SD-282 gives up that reuse.
- **(A′) Suspend while partitioned, revive on invalidation — rejected (N1).** This would be a state rather than
  I1's latch. Reviving `X` after the principal's new decision is in flight can leave two live candidates, the
  same reason I1's end-3 "Reads" rejects revival after a revert. It would also need coordinated suspension and
  revival across every pending consumer. A's irreversible end avoids those obligations and matches SD-282's
  explicit surrender of B's reuse case; A′ is not an admissible build of A.

**Decision rationale:** A stops work that cannot make `X` integrable under the partition while keeping the parts'
legitimate work. The earlier GPT-family recommendation is now the stakeholder's recorded selection, not an open
question. No new design question is raised here. Frozen `/1`–`/3` are unchanged. The detailing repair after the
Claude check at `51487850` (B1)
passed its recheck at `0e618940` (`qualification/ssds80/END10-RECHECK-0E618940-CLAUDE.md`). The separately
authorized end-10 build is `0e98e8af`, the lifecycle model extension `a07ffe78`, and the test-only freeze/reverted-
own-unit-move repair `8f87c3b3`. The positive frame-evidence and check-run obligations (N5), repository tests,
mutants and model cases are covered within the recorded build/review envelopes:

- `qualification/ssds80/END10-BUILD-8F87C3B3-CLAUDE.md` (build and B1 repair);
- `qualification/ssds80/END10-BUILD-REVIEW-A07FFE78-CODEX.md` (NO-PASS B1; other examined paths conform);
- `qualification/ssds80/END10-BUILD-RECHECK-8F87C3B3-CODEX.md` (bounded PASS; B1 closed).

These are reused qualification records, not fresh executions by this revision's drafter. Their limits, including
N1's forced-ruleset check and the late-return adapter residual, remain disclosed; they grant no gate or production
acceptance. The accepted latch, precedence and freeze exception, the coordinator's recorded reading, and
frozen-system semantics are unchanged. The reading is recorded as not a new decision in gate-lift plan
revision 226 (lines 7400–7403 at `47b8a479`); this bookkeeping does not promote it into one.

## 7. Build parts, in order

Integrations stay `gated` until L7's last part. So L4 to L6 are reached through fixtures, frames, conformance and
`integration_codes`, never through an accepted integration on any ledger.

| Step | Mechanisms | Owners | Fitness |
|---|---|---|---|
| **L4** the pending candidate under head moves | I1 (every end and wait), I2, I3, I4; I5's pure spec and its three branches; step 2's check of a record declaring `X'` (merge branch only) and `REF_REBASE_IDENTITY`; F33's counting; `role_sat`'s structure repaired | `derivation/items.py` (`pending`, ends, latches), `derivation/frames.py` (the predicate, no-frame end, coverage, `transformation_of`, `role_sat`, `icommit_spec`), `content/git.py` (the parent reader; replace objects disabled), `cli.Composition` (wiring it), a `DERIVATION_IO_NAMES` entry, `derivation/conformance.py` (historical contract resolution), `derivation/workflow.py` (`_revalidations`, waits on `PLAN_ACCEPT`, `ADJUDICATE(c)` and restoring routes, `REVIEW(X)` stopping), `admission/engine.py` (step 2, re-attestation producing context), `admission/checks.py` (`producing_context`) | none |
| **L5** frame evidence and step 8 | I7: frame `REALIZE` and `ASSESS`, the Dispatcher's rerun-commit writer, the runner on `C_n`, the `CHECK_EXECUTION` producer, step 8, F42 narrowed to SD-72's wording for records-only adoptions, `OBLIGATION_EVIDENCE_UNRERUN` | `derivation/workflow.py`, `admission/evidence.py`, `admission/engine.py` (step 8; `UNREALIZED_STEPS` emptied), `dispatcher/realize.py`, the Dispatcher's execution-effects module (the writer), `dispatcher/runner.py` (runs on the written commit, writes nothing) | one new `GIT_WRITERS` row (C18 (a)) |
| **L6** fences and settlement | I10, on hand-built fixture ledgers carrying fencing absorptions | `derivation/state.py` (`settled`), `derivation/items.py` (route 1), `derivation/workflow.py` (the fence attention; none once `late(n)`), `admission/legality.py` (`NOT_SETTLED`, R30's widening for the two targets) | none |
| **L7** integration and publication | I6, I8, I9 (the effects of admissions and fencing absorptions); lifting `gated`'s `candidates` and item-claim terms last, with the adoption term kept until A12 (I11) | `dispatcher/requests.py`, `admission/engine.py` (reconcile, validate `Y`, step 7's pending check, the entry, step 9's equivalence), `admission/publish.py` (new: compare-and-swap, fences, `C_n`), `derivation/publication.py` (fencing effects; F43's class kept, C24), `derivation/history.py` (`E` becomes `obs`; `X'` from the entry), `derivation/extension.py` (trial on `C_n`) | `admission.publish`, its stated purpose widened to `C_n` |

Each step is detailed from this design (tests citing their texts, mutants, the full suite, the frozen-profile tests,
`tests.test_layout_and_fitness` and the design models), checked same-family, and built in parts, as for L1-L3.

**Models owed at detailing.** Not here:
- a lifecycle model of I1-I4: every event sequence over a pending candidate (unrelated, context, own-unit, conflicting,
  anchor-line, ill-forming, freezing and tightening head moves; loosening amendments; clean, unclean and out-of-scope
  re-attestations; reviews; key retirements; integration attempts), checking
  that every reachable state has a ready or waiting route some admissible answer can satisfy (§10.3; the strand every
  failed round found);
- I2's structure cases on the built merge and structure: a refinement, a new unit, a deleted unit, a unit the
  candidate deletes, a region change, a manifest change, an identical change;
- I5's direct-against-chained equivalence over richer histories than batch 7's toy;
- I5's branches and I8's readback (Review V1's discriminators): two simultaneous pending empty candidates of different
  tasks at a moved head; the no-move empty case `C ≠ B`; a candidate equal to another transformation's merge
  commit, submitted in either order, with the other pending, ended or integrated (re-check NB2), and with its
  parents unreadable (RB1); readback, acting records, the trial's equality, discharge and SD-26's permanence for
  each;
- C24's case: an equivalent publication below `obs` (Review V2's `deep_equivalent` graph), `OVERTAKEN` under (a);
- I9 and I10's §22.3 failure-point table as cases, "Fence publisher paused" included.

## 8. Real ledgers and boundaries

- F1 (GR13), frozen: on a real ledger every candidate and every `TASK_RESULT` is refused at entry
  (`shadow_boundary`, `engine.py:84-96`). No pending candidate, rebase, rerun, integration, publication or fence
  arises there.
- The production composition root wires no integration-commit writer, no publisher and no fence capability. Each is
  constructed only in tests, or in an explicitly composed seam over a scratch product repository. Each refuses the
  governed product repository at run time.
- G2 §5.1 item 2 (no SSDS process holds a credential that can move a governed ref or write a governed file) holds. The
  publisher moves the integration ref only of a scratch repository.
- The test, at each step: an independent dump over fixture copies of today's digest and `SHADOW_3`'s is byte-identical
  across the step, as at L3.
- No `ssdp-shadow-3` access, no live model calls, no push and no `ssdp.protocol` import is needed for any of it.

## 9. Earlier blockers and notes, and their answers

| Item | Answer |
|---|---|
| Detailing check B1 (R37's premise; S-13's route unbuilt) | I1 end 3, I2's predicate, I2 "no Admission code" |
| Detailing check B2 (R38; no producer of `C'`; no consumer of `X'`) | I5's pure spec and its two writers; I6 consumes `X'`; C18 stated with both sides |
| Detailing check B3 (S-8's rebase rule dropped; `A ≠ ∅`) | I11: `A ≠ ∅` rebase frames and integrations stay refused until A12; S-8's rule is then checked at step 4 |
| Detailing check B4 (re-attestation unrealizable) | I3 (binding, producing context, current result, end of `REVALIDATE(x)`), I4 (the review's route, shown waiting) |
| Detailing N1, N4 of batch 7 (investigator) | I3's interim; SD-120 |
| Detailing N2, batch 7 N7 (R1 clause) | I3: built through the contract resolution |
| Detailing N3 (route 3 after integration) | I1 applies to a pending candidate after integration too (§10.4 route 3); a case at L4 |
| Detailing N4 (`pending` and `INCOMPLETE`) | I1's wait/end split |
| Detailing N5 (a second rebase; `B'` order) | I5: always from `X`; `B'` is an admitted head after `x`'s admission |
| Detailing N6 (the step-2 "no own unit" refusal is not text) | I5: step 2 checks the pinned merge and `C' = icommit(X, B')`; the own-unit end is derivation's (I2), not a step-2 refusal |
| Detailing N7 (failing assessment across the lineage) | I5's counting paragraph |
| Detailing N8 (§7.3's wording) | §5's row; SD-120 |
| Detailing N9 (pins: `test_frames.py:131-138`, `engine.py:1226`, the l3a docstring) | restated at L4's detailing |
| Detailing N10 (roles under `Σ_n ⊕ Δ_Σ(X)`) | I2's one structure; `role_sat`'s defect, confirmed, repaired at L4 |
| Batch 7 B1 (structure) | I2 |
| Batch 7 B2 (no merit code; `REVIEW(X)` ready with every answer refused) | I2 "no Admission code"; I1 end 3 stops `REVIEW(X)` |
| Batch 7 B3 (contract binding) | I3; C20 |
| Batch 7 B4 (non-clean re-attestation) | I3 "what counts", I1 end 4, the budget rule |
| Batch 7 B5 (C16 unfair) | C18 restated: both options' unrealized texts and costs, and (b)'s writer need |
| Batch 7 N1 (manifest per key; weak cases) | I2 (as written; disclosed); the models owed at L4 |
| Batch 7 N2 (state or latch) | I1: latch (C19) |
| Batch 7 N3 (own move before the result is admitted) | where `x`'s entries fail, step 6 refuses it as stale; the task ended without an admitted result, so the obligation is re-dispatched (§10.3). Where they hold (an identical change), `x` is admitted and I2's predicate ends `X` at once |
| Batch 7 N5 (F73) | I3 |
| Batch 7 N6 (partitions) | I2: per part's `X` |
| Batch 7 N8 (consistency with C11, §4.3, §5.2) | I3 relies on it |
| Survey gaps 1-12 | gap 1: I5, I8; 2: I6, I7; 3: I7; 4: I10; 5: I9; 6: I9, C23; 7: I8; 8: I8; 9: I6; 10: I3, C20; 11: I11; 12: I7 |
| Design check B1 (no frame: neither end nor wait) | I1 end 3a; the freeze wait; I2's conflict paragraph |
| Design check B2 (A12 strands adopting candidates) | I1 end 7; I6 "every wait has a bound"; I11's second alignment |
| Design check B3 (fence publisher paused) | I9's effects of fencing absorptions |
| Design check B4 (no place for the writer) | I5's pure spec and two writers; §5's §26 row; C18's costs |
| Design check B5 (entry frame field) | I5 and I8: `X'` recovered from the entry; schema unchanged |
| Design check B6 (SD-52 loosening) | I3: `REVALIDATE(x)` waits on `PLAN_ACCEPT`; C20 restated |
| Design check N1 | I2: `role_sat` confirmed, repaired at L4 |
| Design check N2 | citations corrected to catalogue §4.1 |
| Design check N3 | I3 "when re-attestation cannot restore `x`" |
| Design check N4 | I1 end 5 generalized |
| Design check N5 | I3: historical resolution |
| Design check N6 | I3, §5: producing context listed as a change |
| Design check N7 | I1 end 8 |
| Design check N8 | I7: records-only adoptions keep F42; the §8.4 strain stated |
| Design check N9 | I5, §5: step 2 narrowing |
| Design check N10 | I5: empty case first |
| Design check N11 | I5: condition 1 by enactment |
| Design check N12 | I10: one event, one decision; other outcomes refused |
| Design check N13 | I9, §5: SD-162 realized |
| Design check N14 | I6 step 7's pending-candidate check |
| Design check N15 | C18-C22 now state their option (a)'s costs |
| Re-check NB1 (integrating request bound to a non-current contract) | I6 "its contract revision"; §5; C20's costs |
| Re-check NB2 (a fence that never landed classified `PUBLISHED`) | I9: no equivalent publication for a fence effect; "landed" from `F_k` reached; I6 step 1 |
| Re-check NB3 (Derivation cannot compute `icommit`) | I5: constant metadata, pure encoding over the SHA-1 object format; recovery from the spec alone; C23 |
| Re-check NB4 (late decision's target) | I10: the finding's `HUMAN_ATTENTION`, answering `INTEGRITY(f)` with it |
| Re-check N-a | I5: `dispatcher.effects`, `GIT_WRITERS` and `PROCESS_EXCEPTIONS` rows, scratch store |
| Re-check N-b | I6: the adopting candidate's wait before A12, disclosed |
| Re-check N-c | I7, C21, §5: F42's keeping extends SD-72 |
| Re-check N-d | I1 end 4: an adverse prospective acceptance |
| Re-check N-e | I10: an earlier decision stands |
| Re-check: end 3a's wording | I1: "some structural finding other than `FREEZE_*`" |
| Review V1 (an empty integration's recovery of `X` ambiguous) | I5 "what each branch integrates": `Y = X` for empty and unmoved; the two readings; `REF_REBASE_IDENTITY`; I6 step 2; I7; I8; §5; the models owed |
| Review V2 (F43's limit dropped) | I9 "equivalence below `obs`"; §5 rows; C24 |
| Review V3 (C19 (d)'s budget claim) | C19 (d) restated: refused retries spend no budget |
| Review notes (C18 (b)'s merit; D6's attribution) | C18 (b); D6 |
| Re-check NB1 (a false `OVERTAKEN`'s cost overstated) | I9 "what a false `OVERTAKEN` costs"; C24 (a)'s costs |
| Re-check NB2 (`REF_REBASE_IDENTITY` only over pending pairs) | I5: the guard against every submitted transformation; readback over submissions (S0); the models owed |
| Re-check notes 1-6 | C18 (a)'s wording; §3 steps 4 and 6; I5 "its cost" without ancestry; D7 with RR-2; §5's C24 wording |
| Re-Review W1 (D7 called a retry hazard a strand; `C ≠ B` overstated) | §10 restated: an admissible same-head answer exists; the cure is a task-distinguished candidate, convention or obligation, at D7 |
| Re-Review notes (status label; C24 "costs nothing") | the STATUS block; C24 (a)'s G2 sentence |
| Re-check RB2 (§10's identical-transformation case misstated) | §10 restated: the built `REF_PRODUCING_CONTEXT` strand, D7's route `C ≠ B` |
| Revision 5's re-check notes 1-4 | I5 bullet 2's cost; "the parent reader" (separate callable, replace objects disabled, D8); I5's metadata sentence; §7's L4 owners |
| Re-check RB1 (the guard's filter undecidable by the ledger's ancestry) | I5 "its filter and cost": parents read from the product repository, the fallback stated |
| Revision 4's re-check notes 1-5 | I9 and C24 `late(n)` wording; I9 where `obs` changes `n`'s units; reading 2's filter; D7 in §10 with its scoping; wrapping |

## 10. What this design does not settle, and its residual risks

- **Manifest churn** (I2): any two concurrent changes to `ssds.manifest` force a new iteration of the later candidate.
  This is the text as written. It is disclosed at L10, and C19 (c) is the alternative.
- **Budget spent by head races:** an own-unit move spends an iteration (§10.3 counts results). §13.7 gives no
  exemption, so a hot unit can send an item to `COORDINATE(plan)` through races alone. Disclosed at L10. A text
  change, if wanted, is the stakeholder's.
- **Reruns cost assessor time before integration** (I7). That is what the texts require (`ev` needs a passing
  assessment). Bounded by I7's role rule.
- **The `role_sat` defect** (I2) is confirmed by the check's probe. It touches no real ledger (F1 refuses every
  candidate there) and is repaired at L4.
- **End 9 until it was built** (revision 17): **retired on `ssds-rules/4`**, where end 9 is built (`76c09c8b`), and
  **standing on `/1` to `/3`** (below). Before that build, on `ssds-rules/4`, with part (a) as repaired after its check
  (B1), Admission refused `STALE_RETAINED` for an integration whose judged content moved. So on the members probed, no
  such candidate integrated with its old review. But it was not ended either:
  - **No attempt is made.** In the Dispatcher-driven flow `integration_due` shows `review` unmet, so no integrating
    request is submitted and no merit refusal (end 2) ever occurs. The wait is unbounded in practice.
  - **How it can end:** only by an integrating request submitted by hand (refused on merit, end 2), by another latch
    firing by chance (ends 3, 3a, 5, 6 or 8), or by an adverse human judgment.
  - **What waits meanwhile:** `REVIEW(X)` stays derived. Where the old review's basis went stale, an open
    `REVALIDATE(review)` is derived, held by a reviewer, that no answer can satisfy: a renewed review is admissible
    but cannot support `X`. Where the old review stays current, nothing is open, a silent strand (the challenge
    check's F1).
  - **The adverse-judgment escape** (a `NO_PASS` review, or an `ACCEPTANCE` `FAIL` in `X`'s frame) is recorded on
    work that may be sound, and it is never lost. A `NO_PASS` review's content reach (§5.10 (c)) vetoes a passing
    review of the same bytes in the next iteration until relieved; an `ACCEPTANCE` `FAIL` stays on its subject triple
    (the challenge check's F8).
  - **On `/1` to `/3`**, frozen (7a-R1, SD-229):
    - the same unbounded wait applies to a candidate whose labels the head changed, whether or not its bytes moved
      into a unit of another kind, unless another end (end 5, say) ends it (SC-F-REBASE-REVIEW-1). Executed on `/2`
      for a file-scoped carve of `X`'s bytes into a nested `EVIDENCE_RECORD` subject (the second recheck's
      `FrozenCarve`): support false, `integration_due` shows `review`, the candidate stays pending, and no end fires;
    - the label comparison carries the old review across a head change that keeps every label but moves `X`'s bytes
      into an anchor-scoped unit of another kind, so such a candidate **does** integrate there. That is by reading
      (the labels are equal), not executed; the check's B1 probe P1 executed it on `/4` before part (a)'s repair.

    Both are frozen behaviour, disclosed, not repaired: the residual stands on those systems.
  - **On `/4`, retired by the build:** a candidate ends at end 9 at the first admitted head where the support check
    fails, so the item takes its next iteration, `REVIEW(X)` and every `REVALIDATE` about `X` stop, and an integrating
    request racing the end is refused `OBLIGATION_PREDICATE_UNMET`
    (`orchestrator/tests/ssds/test_phase_g_judged_content_moved.py`). No adverse judgment is needed to end it.
- **End 9's reach** (I1, the reading taken): any concurrent carve of another kind anywhere inside a composite `X`
  changed ends `X`, though `X` did not write those bytes. That is a re-iteration per such carve while `X` is
  pending. Disclosed at L10. SD-274 (stakeholder record item 146) decided this reach (option A) and accepted its
  cost; the narrower reading B, the bytes `X` wrote, remains a possible later decision.
- **Same-key churn** (I1 end 9; revision 18, the F5 member): every integration of `X`'s work key (an item with the
  same prose and fixed fields, in any part, plan or partition, Manual §5.10 (b)) that changes a unit inside `X`'s
  scope after `X`'s base ends a pending `X`: end 3 where it changes a unit of `Δ(X)`, else end 9. That is a
  re-iteration per such integration while `X` is pending. It follows the Manual's definition of the work, and it is
  disclosed at L10. For F5 case (b), ending the whole candidate keeps the partition route, not a new whole-item
  task. Under accepted SD-282 and the qualified end-10 build, that candidate ends at `p`, so later part
  integrations do not end it again; the general rule still applies to candidates that remain pending.
- **Whole-candidate partition window** (revisions 20–21 bookkeeping; C-F5B-1 **decided A**, SD-282): the
  detailing-baseline `a80a8577` window is **closed on `/4` within the qualified end-10 build's scope** (§6):
  the whole candidate ends at I1's `p`, including at a late result's own admission under the coordinator's
  reading. Positive frame-evidence/check-run routes and the freeze/reverted-own-unit-move trajectory have
  their recorded receipts; later part integrations do not end that candidate again. Frozen `/1`–`/3` retain
  their as-built window, with no retrospective fix or unmeasured time bound.
  **N1 crossover remains unqualified:** a whole candidate admitted under `/4` on an item partitioned under
  `/3` is pinned only at the owner with `History.ruleset` forced (`EndTenFrozenSystems.`
  `test_n1_a_whole_result_on_an_item_partitioned_under_3_keeps_the_window`). That control keeps the window;
  it is not a real `/3` -> `/4` trajectory. No ruleset-adoption owner exists to qualify that trajectory.
  **Other bounded residuals:** an unforced trajectory where a retained part's re-partition is the only partition
  in force remains unqualified (m20 is killed only by the forced owner pin). A real partitioned `CONTRACT`
  trajectory is structurally absent: its item has no contract for a lint-valid split; m12 is killed by the hook
  identity pin only. See the build record's “Owed” (190–193) and build review's “Residuals” (68), both in §6.
  L10 must retain all three limits. The build review's F1 disposition also leaves adapter coverage open: at an
  agent's applicable issue base its late adverse verdict is admitted, **the task result is not** (request
  `REJECT`, `OBLIGATION_NOT_DERIVED`); a post-end base fails its envelope. Whether every execution adapter
  preserves that issue base was not qualified. None of these residuals changes I1.
- **A12's two alignments** (I11) are owed by the A12 session. Until A12 is accepted, adopting integrations stay
  refused.
- **Key retirement** (I1 end 8) ends every pending candidate bound to the retired key's envelopes. A re-issue path
  for an integration's binding would need text, and none is proposed.
- **Records-only adoptions** stay refused while a realization reads their write set (F42 at SD-72's wording), until a
  route for their frame evidence exists.
- **The freeze wait** departs from §7.4's wording (C19); it is disclosed at L10 and sent to SD-120.
- **F43's conservative class** (C24 (a)): a deeper equivalent publication reads `OVERTAKEN`. Disclosed at L10, and
  reopened before a publisher is wired for a governed ledger.
- **A machinery commit submitted as a candidate** is refused (`REF_REBASE_IDENTITY`), against every submitted
  transformation (I5). A task that reports a published integration commit over an older base is refused, and its
  obligation's next task submits again.
- **Identical transformations across items: a pre-existing retry hazard** (revisions 6 and 7; re-check RB2 and
  re-Review W1, correcting revision 4's and revision 6's statements). Catalogue register RR-2 leaves open "two producing tasks proposing the same `(B, C, A)` ... must
  resolve to one producing context or be prevented from reuse". The built Admission already refuses a second
  producing context `(write_scope, item_key)` for one transformation (`REF_PRODUCING_CONTEXT`,
  `admission/engine.py:700-704, 778-783`). If a task result may submit `C = B` (`history.py:112` anticipates it):
  1. items `o1` and `o2` are both drift-dispatched at head `B`, and each finds its contract already met and submits
     `(B, B, ∅)`;
  2. `o1`'s result is admitted, and `o2`'s is refused `REF_PRODUCING_CONTEXT`. A refused result never enters S0 (F37)
     and is not an iteration (`items.py:247-263`);
  3. `o1`'s empty integration leaves the head at `B`. If `o2`'s re-dispatch submits `(B, B, ∅)` again, it is refused
     again and spends no budget.

  This is **not** a §10.3 strand (re-Review W1): `o2` has an admissible answer at the same head. A fresh immutable
  commit `C2 ≠ B` with `tree(C2) = tree(B)` gives `(B, C2, ∅)`, a different identity, with no producing-context
  collision and no copy collision (an ordinary one-parent commit). I5's empty branch integrates it with `C_n = B`
  and `integrates = id(B, C2, ∅)` (design check N10). The hazard is a loop of refused retries, spending no budget,
  while a producer keeps resubmitting a colliding identity; it is bounded only by the producer.

  Nor does requiring `C ≠ B` alone cure it, as revision 6 said: two tasks can still submit the same non-base
  same-tree commit `C1`, and the producing-context collision remains. What does cure it is a **task-distinguished
  candidate**: the producer makes each task's candidate its own commit (for example, a commit whose metadata names
  the task's envelope), so no two producing contexts share an identity. Carried to L4's detailing as D7, with RR-2's
  owner, which decides whether that is:
  - a producer convention of the Dispatcher's drift and implementer tasks, with the refusal as the backstop; or
  - an Admission obligation, which would need a rule that reads a candidate's metadata, and text.

  It predates this design; I5's empty branch makes the hazard reachable at L4.
- **Replace objects** (D8, re-check note 2): `content.git` reads trees without `GIT_NO_REPLACE_OBJECTS`, so a
  `refs/replace` entry in the product repository changes what is read. Pre-existing; the parent reader and
  `read_tree` disable replace objects (I5).
- **Not designed here, by scope:** human-produced candidates (L8); GR14's `foreign_changes` (L8); template 5 on
  integrated reviews (L9); the Codex exit round (L10).

## 11. Revisions

**Revision 21 (bookkeeping repair; documentation recheck owed).** Repairs the Claude check of `b70dfbab`
notes A1–A5: status follows the accepted-for-detailing prefix; I1 “Closes” and §5 route to the completed bounded
receipts; §6 distinguishes the coordinator's recorded reading from accepted decisions; §10 retains the unforced
retained-part re-partition and partitioned `CONTRACT` limits and distinguishes admitted verdict from rejected
task result. No accepted semantics or qualification obligation changes.

**Revision 20 (bookkeeping only; Claude check at `b70dfbab` passes task A with notes, repaired above).** Front matter, banner, §6 and §10 now record the
passed detailing recheck, end-10 build/model and bounded B1 repair/recheck. Section 10 separates qualified `/4`
window closure from N1's forced-ruleset-only crossover control and the F1 adapter residual. The front-matter
status and decision strings are quoted so their existing colons parse as YAML. No accepted semantics, test obligation,
precedence, authority boundary or frozen-system behavior changes; historical revision-19 obligations below
remain recoverable with their original context and are read with the receipts in §6.

**Revision 19 (accepted by SD-282, C-F5B-1 option A; bounded repair after Claude's NO-PASS on `3f609ecb`, B1/B2;
recheck PASS at `0d706e50`).** I1 establishes F5 case (b)'s as-built construction and its whole-integration
refusal/window. SD-282 closes the lifecycle choice: end 10 at the partition position, an irreversible `/4` latch
keying no decision; partition work and objections remain. This fold-through details the original record, order
before end 9 with earlier ends preserved, freeze behavior, stopped/continuing consumers, historical replay,
cache, repository tests and their docstring, mutants and explicit partition model event. I4/I6 carry the same
rule. §6 retains A/B as decision history, rejects suspension-and-revival A′, cites SD-175 beside C27(a), states
Manual/catalogue cost as "if any" (none identified), and keeps positive frame/check routes blocking. §10 retains
the as-built disclosure until build qualification and records the accepted way it closes.

**Repair after the Claude check at `51487850` (NO-PASS B1; no Serious Challenge).** B1: I1 now reads a valid
whole-item partition already in force at a late result's admission and latches there on that partition record.
This is the coordinator's reading of SD-282, not a new stakeholder decision; the repair changes no Admission
refusal rule. I1 owns the signed late-result and realistic drift-in-flight qualification, historical controls,
model coverage and the after-result-only scan mutant. N2: I1 pins the existing `_discover` ordering and owns
the same-entry tie test and wrong-order mutant. These details await the Claude recheck; they are not a build.

**Older accepted sentences reworded by the fold-through (check N1):**

- I1's N14 sentence formerly said "nothing is admitted for a candidate derivation has ended". It now requires
  that no ended candidate **integrates**, while never-lost records keep their own admission rules. The old
  blanket admission claim would conflict with in-flight returns and catalogue §10.4's never-lost adverse
  judgments; end 10 removes pending work, not record admissibility. This lists and explains the narrowing;
  it does not claim to have retrospectively tested the old N14 sentence for ends 3–9.
- I6's `/4` bound formerly equated pending with "that is, while the support check (SD-268 (a)) has held at every
  admitted head from `x`'s admission on". The replacement says "only while `X` is pending under all I1 ends",
  then states the eligible-head end-9 and end-10 rules separately. The support check is read only where
  a frame exists (with the accepted freeze exception), and partitioning can end `X` while support still holds.
  Removing the imprecise "that is" makes neither that check nor its restoration sufficient for pending status.

Revision 18's accepted precedence, `CONTRACT` inheritance and end-3 freeze exception are unchanged. Its entries
below saying "owed and unestablished" or "open" describe that historical state: construction and lifecycle
acceptance are now established, but this fold-through awaits the Claude recheck, and repository regression,
mutants, cache and model qualification remain owed to the separately authorized F5(b) build. No new acceptance,
D4 authorization or runtime/gate qualification is conferred by recording this revision.

**Revision 10 (gate-lift plan revision 80, L6's detailing; survey A1).** I10's table offered `DECLINE` on the late
revert's `COORDINATE(plan)`. The human's `REJECT` there is an R3 decision on a §15.4 `CRITICAL` floor, catalogue
§15.5 restricts `DECLINE` to non-floor items, and SD-168 (C22 (a)) names no `DECLINE`: a principal's `DECLINE` would
overturn the human's revert. Revision 10 first read `AMEND` or `ESCALATE`, and first claimed this changed no accepted
rule; L6's detailing checks showed SD-168 had accepted I10's table with `DECLINE` (a SERIOUS CHALLENGE). The
stakeholder decided C30 (a), SD-176: only `AMEND` answers the late revert's coordination, adding the revert item and
withdrawing or amending the late admission's item; `ESCALATE` does not answer it. C31 (a), SD-177, adds the fence
decision for an admission that is not an item's integration (gate-lift plan R91); C32 (a), SD-178, its late revert (R86).

**Revision 0** (`c630d616`). Drafted from the two surveys and the four failed checks. Its same-family check (fresh
context) was NO-PASS on B1-B6, with notes N1-N15. No SERIOUS CHALLENGE was confirmed. The checker's three probes are
at `/tmp/claude-1000/probe/`:
- p1: `role_sat`'s structure;
- p2: an anchor-line conflict with no own-unit move;
- p3: a freeze with no own-unit move.

The blockers:
- **B1:** a pending candidate with no frame (a conflict that is not an own-unit move, ill-formedness, a freeze) had
  neither an end nor a wait.
- **B2:** under F35, A12's refused integrations would leave adopting candidates pending forever.
- **B3:** §22.3's "fence publisher paused" was unhandled.
- **B4:** the integration-commit writer had no place under catalogue §26.1-§26.2.
- **B5:** the entry `frame` field was an unlisted schema change.
- **B6:** C20's premise was false under SD-52.

**Revision 1** repairs each, as §9's design-check rows record:
- I1 gains ends 3a (no frame), 7 (adoption lost) and 8 (unbindable), a generalized end 5, and a freeze wait;
- I3 gains the plan-coverage wait, historical resolution, and waits for unrestorable entries;
- I5 splits the commit into one pure spec and two writers, and recovers `X'` from the entry with no new field;
- I6 gains step 7's pending-candidate check and the bound on every wait;
- I7 keeps F42 for records-only adoptions;
- I9 covers fencing absorptions' effects;
- I10 gives one decision per event;
- I11 names A12's second alignment;
- C18-C22 state their costs.

Revision 1 is not re-checked.

**Revision 1's narrow re-check** (same checker): NO-PASS. B1, B2 and B6 were closed, and B3-B5 only partly. Four
blockers:
- **NB1,** present since revision 0: the integrating request was bound to a non-current contract after a tightening.
- **NB2:** reflexive ancestry made an unlanded fence `PUBLISHED`.
- **NB3:** Derivation could not compute `icommit`'s commit time or parents.
- **NB4:** the late-publication decision targeted `INTEGRITY(f)`, which is not a human-attention obligation.

Notes N-a to N-e. Probe p4 is at `/tmp/claude-1000/probe/p4.py`.

**Revision 2** repairs each, as §9's re-check rows record. Not re-checked.

**Revision 2's narrow re-check** (same checker): **PASS.** NB1-NB4 are closed and there is no new blocker. No
SERIOUS CHALLENGE is confirmed. Its probes:
- p5: a pure SHA-1 encoder over the built `read_tree` reproduced Git's tree and commit ids, on a scratch repository
  with executables, symlinks, gitlinks, binary and CRLF bytes, and Git's special name ordering;
- p6: I9's fence rule as written gives `B_n` and a sibling fence `False`, and `F_k` and its descendants `True`;
- p4, re-run: the built `Publication` still shows NB2's defect, which stays until L7 builds the rule.

**Carried to L4-L7's detailing** (the checker's D1-D6, none a strand or a contradiction needing the stakeholder now):
- **D1:** I1 end 4's adverse prospective acceptance should route as §10.2 does (`COORDINATE(plan)`, "an adverse
  answer to an acceptance obligation"), not as an iteration. Otherwise it is listed in §5 as a departure.
- **D2:** an integrating request's step 3 write-scope check reads the same resolved contract as step 7 (`X`'s current
  result), so that end 5 and step 3 agree after a covered loosening.
- **D3:** Git refuses `0 +0000` as date input. The writers pass `@0 +0000` (or write with `hash-object -w`), and the
  stored object reads `0 +0000`.
- **D4:** the built code accepts 64-hex object ids, while the design fixes SHA-1. SHA-1 is stated as a genesis or
  deployment precondition, or an end is added for a SHA-256 product repository.
- **D5:** "no separate principal answer for `INTEGRITY(f)`" gets a concrete Admission refusal.
- **D6:** whether the extended `Publication` raises `LATE_PUBLICATION` for a late-landing fence effect (its tree is
  `B_n`'s), and the fence rule added to the built `Publication` at L7. The Review adds: a late-landing fence effect
  is attributed to the original ambiguous admission `n` with a checked decision route, and extending `pub` to fence
  effects never conflates a sibling fence with the one that landed.

The design is frozen at this revision for its different-family Review (gate-lift plan §4.5, order step 3).

**Revision 2's different-family Review** (OpenAI Codex, GPT-6 family, 2026-11-06, on the handoff at `1e704082`;
record `qualification/ssds80/INTEGRATION-DESIGN-REVIEW-SSDS-8.0-2EC77409-DIFFERENT-FAMILY.md`): **NO-PASS** on
V1-V3. No SERIOUS CHALLENGE is confirmed: the Review finds I3's reading of §4.1, §13.6 and SD-77 coherent, a
substantive reading for C20, not a forced contradiction. The author checked each blocker against the code:
- **V1** (I5, I8): confirmed. I5 defines `X'` only where `icommit(X, H)` is neither `C` nor `H`, so a moved-head
  empty integration (`C_n = H = B_n`, `H ≠ B`) has no defined `Y`. Read as `X' = (H, H, A)`, two pending empty
  candidates of different tasks give the same `base_commit`, `admitted_commit` and `integrates`, and the inverse
  matches both; the uniqueness argument rests on parents `[H, C]`, which the empty branch never builds. The no-move
  empty case (`H = B`, `C ≠ B`, `C_n = B`) needs its own stated rule. Probe `empty_recovery.py`.
- **V2** (I9, §5): confirmed. The built `Publication._reaches` (`derivation/publication.py:40-47`) tests only whether
  `obs` itself is equivalent or reaches `C_n`, as Phase F's F43 discloses (a deeper equivalent publication reads
  `OVERTAKEN`). I9 and §5 claim §22.1-§22.4 realized without carrying F43. Probe `deep_equivalent.py`.
- **V3** (C19): confirmed. `ItemObligation.iterations` counts admitted `TASK_RESULT` records only
  (`derivation/items.py:247-263`), and a result refused for a missing frame is not admitted (F37). So option (d)'s
  "the budget is spent until `COORDINATE(plan)`" is false as stated.

Its notes: D1-D6 stay carried; C18 (b) has a merit to state (no rebase identities, recovery or counting machinery),
which V1 makes material; D6's late fence effect needs attribution to the original admission. Not checked: lifecycle
enumeration, the pure encoder's parity, runtime integration, crash and ABA execution.

**Revision 3** repairs the Review:
- **V1:** I5 states what each branch integrates. The empty branch integrates `X` itself, with `C_n = B_n`, at any
  head (catalogue §10.4); the unmoved branch integrates `X`; only the merge branch makes `X'`. So `integrates` names
  `X` directly except in the merge branch, where the inverse is unique because the spec's message names `id(X)`.
  `REF_REBASE_IDENTITY` refuses, in either order, a candidate that copies a pending transformation's merge commit,
  so the two readings never both match. I6 step 2, I7, I8, §5, C18, C23 and the models owed follow.
- **V2:** I9 carries F43's conservative class for §22.2's third row and `late(n)`, with its cost and where it can
  arise. Step 9's acceptance and the second row need only equality, which the built test decides. C24 puts (a) keep
  F43 through G2 against (b) build the search at L7.
- **V3:** C19 (d) states what follows a freeze end: a refused result is not an iteration, so refused retries spend no
  budget, and only the task's own answer or a new dispatch-wait rule bounds them.
- **Notes:** C18 (b)'s merit is stated; D6 carries the Review's attribution point.

Not re-checked.

**Revision 3's narrow re-check** (fresh context): **NO-PASS** on NB1-NB2. V3 is closed; V1's counterexample is
closed, and the merge inverse, the rebase-frame narrowing, the consumers and frame-`X` evidence at a moved head were
found sound; V2's statement of F43 is accurate. No SERIOUS CHALLENGE.
- **NB1:** I9 and C24 (a) overstated a false `OVERTAKEN`'s cost. The records are re-evaluated against `obs` whatever
  the class, no run changes, and the re-application that would start new runs is refused as a duplicate. The real
  cost is a mislabelled `pub(n)` and a possible false `LATE_PUBLICATION`. This biased C24 against its recommendation.
- **NB2:** `REF_REBASE_IDENTITY` covered pending pairs only. A later honest result submitting an integrated `X'`'s
  commit over its older base was admitted, and both readings then matched the earlier entry.
- **Notes:** C18 (a)'s "whenever the head moved"; §3 steps 4 and 6; the guard without ancestry; identical
  transformations across tasks (RR-2, pre-existing); §5's C24 wording. Probe
  `/tmp/claude-1000/ssds80-rev3-check/rev3_branches.py`.

**Revision 4** repairs each: I9's and C24's costs restated to what depends on the class; `REF_REBASE_IDENTITY`
against every submitted transformation, so readback is over S0 submissions; the notes as §9's rows say, with note 5
carried as D7. Not re-checked.

**Revision 4's narrow re-check** (same checker): **NO-PASS** on RB1. NB1 is closed. NB2's logic is closed: each
entry matches exactly one submitted transformation from S0 facts, and the refusals strand nothing.
- **RB1:** the guard's filter named Admission's ancestry reader, which is over the ledger repository. An unpublished
  candidate or `C'` is absent there, so it answers `None`, and the design said neither that `None` means "compute"
  nor what that costs. Probe `/tmp/claude-1000/ssds80-rev3-check/rev4_ancestry.py`.
- **Notes:** D7's "refuse a repeated identity under a different producing task" would refuse I3's re-attestation;
  `late(n)` also fires for an equivalent `obs`; "keeps `n`'s revisions" holds only where `obs` leaves `n`'s units
  alone; reading 2's cost; D7's placement; wrapping.

**Revision 5** repairs RB1 with a filter on `C2`'s parents, read from the product repository Admission already reads
trees from, the spec's equality still deciding, and a stated fallback where the parents cannot be read. The notes
are repaired as §9's last row says, and D7 is now carried in §10 with its options scoped. Not re-checked.

**Revision 5's narrow re-check** (same checker): **NO-PASS** on RB2. RB1 is closed: the filter's three cases are
complete and correct, the parent read is no new boundary, and reading 2's filter is realizable.
- **RB2:** §10 (revision 4) said a second item's identical `(B, B, ∅)` joins the first enactment and ends at
  `COORDINATE(plan)`. The built `REF_PRODUCING_CONTEXT` refuses it instead, a refused result spends no budget, and
  the obligation is stranded. The option revision 4 listed is the built rule that causes it.
- **Notes:** bullet 2's cost; replace refs can falsify a parent read (probe
  `/tmp/claude-1000/ssds80-rev3-check/replprobe`; pre-existing for `read_tree` too); I5's metadata sentence; §7's
  owners for the parent reader.

**Revision 6** restates §10's residual as the pre-existing strand it is, with `C ≠ B` as D7's route, and repairs the
notes (the parent reader as a separate callable with replace objects disabled; D8). Not re-checked: RB2 was a
statement of a pre-existing defect outside the mechanisms, and its repair changes no mechanism.

**Revision 6's bounded different-family re-Review** (OpenAI Codex, GPT-6 family, 2026-11-06, on the handoff at
`712fe3fa`; record `qualification/ssds80/INTEGRATION-DESIGN-REREVIEW-SSDS-8.0-0DDD3FF4-DIFFERENT-FAMILY.md`):
**NO-PASS** on W1 only. **V1, V2 and V3 are closed.** No SERIOUS CHALLENGE. Its probe (14 assertions over I5's
model on the production merge and identity leaves, the `deep_equivalent` classifier case, and D8's replace-object
case) passed. Not checked: lifecycle enumeration, the pure encoder, assembled consumers, runtime publication.
- **W1:** D7 called a pre-existing retry hazard a §10.3 strand. A same-head answer `(B, C2, ∅)` with a fresh
  same-tree commit `C2 ≠ B` is admissible, and `C ≠ B` alone does not make candidates unique. The author checked it
  against `ledger/schema.py:594-620`, `admission/checks.py:377-387` and I5's empty branch: confirmed.
- **Notes:** the STATUS block said "revision 3"; C24 (a)'s "costs nothing in G2" was too strong.

**Revision 7** restates D7 as a retry hazard, with a task-distinguished candidate as its cure and the convention or
obligation choice left to RR-2's owner at L4, and repairs the two notes. Its change is §10 prose about a pre-existing
residual and two wording notes; no mechanism changes.

**Accepted for detailing** (2026-11-06; stakeholder record item 109: "Accept all seven"). C18-C24 are accepted at
their option (a) as SD-164 to SD-170. L4 to L7 are detailed and built from this design under gate-lift plan §4.5,
with D1-D8 carried to their detailing; D7 goes with register RR-2's owner. The A12 session owes I11's two alignments.

**Revision 8 (2026-11-07)** amends I7's step-8 population. L5's detailing check (gate-lift plan §4.7; Codex
`gpt-6-astra`, SERIOUS CHALLENGE SC1) showed that "evidence obligation `e` of `o'`", read as required evidence,
omits the retired evidence `qual` counts, so a candidate reviving a retired failure would integrate with `qual`
falling. The stakeholder accepted C28 (a) (SD-172, record item 111): the population includes every evidence
obligation `ev` or `qual` of `o'`'s subjects reads, retired ones included. Nothing else in I7 changes.

**Revision 9 (2026-11-07)** aligns I7's step-8 selector with its owner's text. L5's detailing re-check (Codex
`gpt-6-astra`, SC2) showed that "some realization current for `e` at the head" omits a failure whose immaterial
disposition the candidate makes stale (a demonstrated `qual` fall with no realization current at the head).
Catalogue §8.3 step 8 reads "its realizations' execution bases or readings read a unit the request changes", with no
currency restriction, so the selector reads every realization admitted at the head, and the comparison's bullets
restate the gate-lift plan's R65 order (both terms, a `T`-to-`P` fall failing). This corrects the design toward the
accepted catalogue and SD-172; it is disclosed to the stakeholder with revision 8.

**Revision 11 (gate-lift plan revision 94, L7's detailing; survey G3).** I12 added: the principal's candidate
integrates in the request that fixes it (§15.5 for an `AMEND`; C33 (a), recommended, for a `CONTRACT` task), under
§13.6's system contract with the plan's units as its write scope. It has no pending reading, ends or prior
`REVIEW(X)`, since acceptance follows integration (§13.1, §13.4). It replaces L3's refusal 3 for principal-bound
integrations, and it removes L6's staged wait. C33 added to §6. No other mechanism changes.

**Revision 12 (gate-lift plan revision 95; the re-checks of revision 94).** I12's one-request path is limited to a
result stating no memory uncertainty. A route-2 result is admitted while its decision is refused (§8.3 step 7), and
its continuation goes to C33 (ii) with C7. C33 (i)'s `CONTRACT` path claims nothing, since `CONTRACT` has no discharge
predicate. I12 names `claims: []` as a reading of §11.5. `X` is read back from the entry's own result.

**Revision 13 (gate-lift plan revision 96; the third re-checks).**
- **I5's readback** includes a result admitted in the integrating entry itself (I12).
- **I12's one-request path** needs a clean result whose decision is admitted in the same entry. An accepted, cited
  route-2 uncertainty is clean.
- **C33** is restated over three cases:
  - **A, clean;**
  - **B, route 2 not yet accepted:** the next task's own result (C11), and C7's fate stated;
  - **C, route 1:** the reviewed two-request path that §16.11 (g)(1) requires.

**Revision 14 (gate-lift plan revision 97; the fourth same-family re-check).** C33:
- case C (route 1) is a `CONTRACT` result only;
- a `COORDINATE`-bound candidate without an `AMEND` is refused (I12's coupling);
- (ii)(a)'s next candidate has its own identity, and (ii)(b)'s costs state that a re-submitted identity stays the
  earlier task's;
- (iii) gains a (b).

I12's references point to (ii) and (iii).

**Revision 15 (gate-lift plan revision 98; Codex's re-check of revision 97, M1).** C33's case B is the complement of
case A's route-2 condition: an `AMEND` whose result states an uncertainty and whose request does not cite a standing
acceptance in both the result and the decision, whether or not one stands. An already-standing acceptance needs no
second human answer.

**Revision 18 (2026-11-28; after the end 9 build check, Claude, independent, on `500994d0`: NO-PASS on B1 and B2,
with notes N1, N2 and N4; amended in place after its bounded recheck on `e8f63f57`, which closed N1, B1, N2 and N4
and kept B2 open, the F5 member being reachable).** A bounded amendment of I1 and §10; no other mechanism changes.
- **N1, precedence:** end 9 is read last at each head, after ends 3a, 3, 5, 8 and 4 (a `CONTRACT` candidate's added
  ends included), with the reason stated in I1. The check's probe P5 showed the order matters: read earlier, end 9
  pre-empts end 4's decision-keyed routes. It remains a proposal: SD-268 (b) decides no order. Under a freeze end 9
  is not read (N2). Tests pin both.
- **B1, the `CONTRACT` member:** its expected end is stated from the member as built on `/4`. The carve records end 9,
  since no end 4 of the candidate's own holds there. Where one does hold, that end 4 is recorded. Revision 17's test
  line is corrected to match. I12's adoption of end 9 stays a proposal for its owner.
- **B2, the F5 member:** specified with case (a), the history the bounded recheck built (a same-key item in a second
  plan; end 9, or end 3 where its enactment writes inside `Δ(X)`), and built. Case (b), the whole item's candidate
  across a `PARTITION`, stays owed and unestablished. §10 discloses the same-key churn. I1's "Closes" line says
  which part of F5 is closed.
- **N4:** I1's reach and §10's disclosure cite SD-274 (option A decided; B possible later). The build heading now says
  the end is built. End 7's order against end 9 is left to A12.
- **The lifecycle model** (after the cross-family review of the merged candidate `26e9ed8c`, B1: revision 17's
  "Models" bullet had been deleted without disposition): the bullet is restored in I1, and the obligation is met by
  extending `lifecycle_l4.py` with end 9.
- **Checks** (gate-lift plan revision 221; records in `qualification/ssds80/END9-*` and `ROUND220-*`): the second
  bounded recheck (Claude) passed `864f3e01`, B2 closed for this build with case (b) owed; the model check (Claude)
  passed `f37f7d8b`; the Codex review of `26e9ed8c` was NO-PASS on B1 only, and its recheck passed `e16de9ea`. Open
  for this design's owner: the precedence and I12's `CONTRACT` inheritance (proposals); F5 case (b); end 3 not read
  under a live freeze, which I1's end-3 text does not state; and the model's lack of an own-unit-revert-under-freeze
  event.
- **Settled** (SD-278, stakeholder record item 147, "Accept all three"; gate-lift plan revision 222): the precedence
  (end 9 read last at each head), I12's `CONTRACT` inheritance of end 9, and end 3 not read under a live freeze but at
  the lift, are accepted as stated, with no behaviour change; I1's end 3 now states the freeze exception, and the
  live text above reads "accepted" where it read "proposal". Still open: F5 case (b) and the model's
  own-unit-revert-under-freeze event.
- **Model event added** (`claude/cleanup-223`, `fc0926be` and `eac60ba1`; no design change): the lifecycle model
  holds the own-unit revert under a freeze (`own_unit_reverted`, refuted reading `sees_reverted_move`), and end 9's
  precedence case is settled. I1's end 3 and the models bullet above now say so. F5 case (b) stays open.

**Revision 17 (2026-11-27; SD-268 (b), stakeholder record item 145, after SC-F-REBASE-REVIEW-1 and its check).**
- **I1 gains end 9, "judged content moved".** It is a latch, like ends 3, 3a, 5, 7 and 8: read before the Dispatcher
  submits, and read by Admission at step 7. It fires when SD-268 (a)'s repaired support check still fails at an
  admitted head, and sends the item to its next iteration, as Manual §5.10 (b), §8.3 step 7 and catalogue §10.4 state.
- **I6's bound list** is amended to match: a wait on a review is bounded by its `REVALIDATE` or `REVIEW(X)` while the
  support check holds, and by end 9 once it does not.
- **The repair it rests on** is SD-268 (a), a D4 repair built separately on `ssds-rules/4` (`c777835a`). Content and containment
  are compared under one structure in `supports_integration` and in the review minimum's coverage, with the guard,
  and coverage is read in the state the review is admitted in (SD-268 (c)). It realizes I2's bullets 1-2 and I4's
  "a re-review can answer" as written, so no I2 text changes.
- **Other changes:** §5 gains a row and §10 an interim residual. I1 states the build owed (where the end is derived,
  the cache version, tests, mutants).
- **What is decided and what is proposed:** SD-268 (b) decides only the end and I6's amendment. The end's number,
  its precedence among simultaneous ends, and the L10 disclosure of the frozen systems' strand are marked as
  proposals.
- **Status:** written and checked (the checks below) before it was built (SD-268 (b): "written and checked before it
  is built"). End 9 is built on `ssds-rules/4` at `76c09c8b`, cache `ssds-derivation/18` at `55f67eaa` (branch
  `claude/end9`), with its reach as SD-274 decides it (stakeholder record item 146: every byte of `W`).
- **Its first check** (Claude, independent, on `d60c87da`) was **NO-PASS** on two blockers:
  - B1, part (a): the guard read ownership only in `tree(C)`, never in `M_n(X)`, so an anchor-scoped carve of
    another kind integrated. Repaired in part (a): the guard reads `M_n(X)` too, mapping bytes by content, and
    deleted content is read in `tree(B)` (N2).
  - B2: §10's residual misstated the interim. It is restated above.

  Its notes are answered in place: N1 (end 9's reach, stated as the reading taken, with its churn disclosed), N3
  (the build location `PendingReading._end_at`, and `CONTRACT` candidates as a proposal) and N4 (I6's wording).
- **Its recheck** (Claude, independent, on `08f9ab98`) passed this text and was NO-PASS on part (a) for B3: the
  guard's owner runs were keyed by span index, so a head change between two coalescing judged regions refused
  unmoved work. Part (a) now keys runs by path. This text gains:
  - B3's member and its reverse in end 9's tests;
  - I6's review bullet scoped to `/4`, with the frozen systems' unbounded wait named (the recheck's N4 residue).

  N1's reach is unchanged: it remains the reading taken, for the owner to confirm.
- **Its second recheck** (Claude, independent, on `028ac28a`) passed this text and was NO-PASS on part (a) for B4: the
  path-keyed runs compared where judged bytes sit in a file, so a head that reorders judged sections refused unmoved
  work.
  - **Part (a)'s repair:** across trees the guard now reads each judged byte where its content identity puts it,
    per term of the unit in term order (Manual §1.5), so neither coalescing nor file position is compared.
  - **This text gains:**
    - B4's members in end 9's tests;
    - note R-b1: the frozen systems' unbounded wait covers any change of labels, whether or not the bytes moved into
      a unit of another kind (executed on `/2`).

  N1's reach is unchanged.
- **Its third recheck** (Claude, independent, on `d6fdc743`) passed this text and part (a): B4 closed, B3 still closed
  both ways. Its one note: no module test pins the cross-tree reach over composite bytes `X` did not write (its probe
  P2a), owed with end 9. **The Codex Sol code Review** of `d6fdc743` passed part (a) and this text, with end 9 not
  built and N1's reach left to the owner. Records: `qualification/ssds80/SC-F-REBASE-REVIEW-1-REPAIR-RECHECK3-D6FDC743-CLAUDE.md`,
  `qualification/ssds80/CODE218-REVIEW-CADA46D9-D6FDC743-CODEX.md` (gate-lift plan revision 219).

**Revision 16 (gate-lift plan revision 110, L7f's detailing).**
- **Lint:** I12's "a lint error refuses" is corrected to catalogue §11.3: "A plan that fails is admitted as content
  ... but its changed items are not issuable" (gate-lift plan R122).
- **Refusals:** a principal's one-request candidate integrates only with its admitted `AMEND`, or with a clean
  `COMPLETE` `CONTRACT` result. Steps 1-6 reject the whole request. Step 7's result-caused refusals (a result-only
  template, a memory uncertainty, a non-`COMPLETE` outcome) are decided records-only: `ACCEPT`, `integrates` null,
  the `AMEND` refused alone and the result admitted. Any later refusal rejects the whole request (R121).
- **A failing plan's route:** Phase E's `PLAN_ACCEPT` wait on lint is removed, so an acceptance derives `CONTRACT`
  (R122). A rejection's `COORDINATE(plan)` is C35, and a plan left without its Objective is refused until C34 is
  decided.
- **C8:** C8 is coupled to the request's `candidates` (R119).
- **Review:** no `REVIEW(X)` is derived for a `COORDINATE`-bound candidate (R123).
- **SD-181's ends:** they are read through I1's ends 2-6 and 8, with staleness as an end, since no principal
  `REVALIDATE` exists (R124).
- **The route:** S-10 item 8's route reads the request as submitted (R128).
- **Adverse plan acceptance:** §10.2's `COORDINATE(plan)` trigger is put to the stakeholder as C35 (R129). C34 and
  C35 are added to §6.
