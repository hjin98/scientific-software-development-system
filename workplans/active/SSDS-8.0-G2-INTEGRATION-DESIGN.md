---
kind: ssds-shadow-design
design_id: SSDS-8.0-G2-INTEGRATION-DESIGN
protocol_version: 7.2.1
target_system_version: 8.0.0
level: D3 detailing under the gate-lift plan (its §4.5); proposes no Manual text except where §6 says so
status: proposed, revision 0; not checked, not Reviewed, not accepted
created_date: 2026-11-06
governing_workplan: workplans/active/SSDS-8.0-G2-GATE-LIFT-PLAN.md (revision 32, §4.5; SD-163, stakeholder record item 108)
governing_architecture: orchestrator/docs/ssds-8.0-architecture.md (accepted at G1, SD-50; amendments A1-A11) and its catalogue orchestrator/docs/ssds-8.0-mechanism-catalogue.md
decision: SD-163 ("One design with L7"): design L4 to L7 together before any is detailed or built
d4: not authorized by this document; L4 to L7 are detailed and built from it only after its checks, its Review and the stakeholder's confirmations (§6)
---

# SSDS 8.0 G2 integration design (gate-lift steps L4 to L7)

```text
STATUS:      PROPOSED, revision 0. Drafted from the two read-only surveys and the four failed checks of
             gate-lift plan revisions 29-31. Not checked, not Reviewed, not accepted. No code changes.
GOVERNING:   SSDP 7.2.1. Release identities: PROTOCOL-RELEASE-STATE.yaml.
SCOPE:       Every mechanism an integration reaches: the pending candidate and its ends, the head moving
             under it, re-attestation, the rebase and the integration commit, the integrating request's
             validation, frame evidence and no collateral regression, the integration entry, the
             publisher, fences and settlement, adoption at integration.
SERIOUS CHALLENGE: none confirmed. Batch 7's B3 (catalogue §4.3 against §13.6 and SD-77) has a reading
             that reconciles the three texts (I3); it goes to the stakeholder as C20, with the
             SERIOUS CHALLENGE route as its alternative. S-14 stays open until A12 is accepted (I11).
CONFIRMATIONS OWED: C18-C23 (§6). Each recommends one option and states the others fairly.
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
- catalogue §1.2 (write set), §1.8, §4.3, §5.2, §6.3, §7, §8.1-§8.6, §9.1, §10.2-§10.4, §11.5, §12.2-§12.3, §13.4,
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
   - **If `E_n = B`,** the integration is of `X` itself and admits `C`.
   - **Otherwise** it is of the rebase `X'_n = (E_n, C'_n, A)`, where `C'_n` is the one deterministic integration
     commit with tree `merge3(tree(B), T_n, tree(C)) = M_n(X)`.

   The rebase is in `X`'s enactment (§5.2) and counts `X`'s records where their entries hold in its frame (§7.6, F33).
   Where conformance or another obligation's evidence needs runs on the merged tree, the Dispatcher materializes
   `C'_n` and runs them there, in frame `X'_n` (I7). Those records carry the rebase frame, which Admission checks at
   step 2.
5. **Integrating request** (I6). It names `X`, is bound to the producing task, claims its obligation and carries no
   records.
   - Admission first reconciles the integration head (step 9's observation, the pending publication, I9).
   - It then validates the integration of `X`'s enactment at the head it holds: itself if `B_n = B`, else the rebase
     onto `B_n`, computed by the same function.
   - A head move during validation is an absorption and a revalidation, so there is never a `HEAD_MOVED` (SD-162).
   - Merit failures end `X` (F35). Waits leave it pending.
6. **Integration entry** (I8). One entry carries `integrates` (the integrated transformation), its rebase frame when
   there is one, `adopted_deltas`, `base_commit = B_n` and `admitted_commit = C_n`, the commit carrying `M_n(X)`.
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
3. **Own-unit move** (I2): at some admitted head after `x`'s admission, the head changed a unit of `Δ(X)`.
4. **An iteration route of `X`'s current result** (I3): the current result's outcome is not `COMPLETE`; or `X`'s
   conformance has a `VIOLATION` or `DISCREPANCY` (in any template: `CONFORMANCE_FAILED` is a merit, F35) or a
   result-intrinsic `INCOMPLETE` (below); or a standing adverse review of `X` exists.
   Each takes §10.4's ordinary route: the next iteration within budget, else `COORDINATE(plan)`; a `DISCREPANCY` or
   an out-of-scope finding goes to `COORDINATE(plan)`; a `BLOCKED` result goes to its blocker report.
5. **Out of scope:** `X`'s write set is no longer within its item's current write scope after an R1 tightening
   (§13.4: `write_scope` tightens by subset). Its next iteration follows.
6. **Gone:** the obligation is no longer derived. An R2 amendment derives a new obligation (§10.4), and the old
   candidate is refused at integration (step 7).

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

**Replaces:** `Items.pending` (`derivation/items.py:452-466`). It requires clean conformance, so it ends a sound
candidate on any state-dependent `INCOMPLETE`; that is detailing N4.

**Closes:** detailing check B1 (the second gap), N3 and N4; batch 7 check B4.

### I2. The own-unit move

**Predicate.** At admitted head `n`, with `F = Σ_n ⊕ Δ_Σ(X)`, the head has moved an own unit of `X` iff some
`u ∈ Δ_F(X)` has `rev_F(u, T_n) ≠ rev_F(u, tree(B))`. Here:
- `Δ_F(X) = {u ∈ units(F) : rev_F(u, tree(B)) ≠ rev_F(u, tree(C))}`;
- `rev_F(u, t)` is `u`'s revision in tree `t` read under `F` (§1.5), with `ABSENT` where `u`'s terms resolve to
  nothing in `t`.

End 3 (I1) fires at the first admitted head, from `x`'s admission on, where the predicate holds. The predicate compares
the head with `tree(B)`, not with the previous head, so a move made before `x` was admitted is caught at `x`'s
admission. An identical own change can let `x` pass step 6, because its output entries hold at the merged revision. A head change that the
three-way merge cannot apply is a conflict, so the frame does not exist (§7.4). That is also end 3, since a conflict
needs a change on both sides.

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

**Coverage reads containment.** A review's coverage of `Δ(X)` (§4.3's output entries) is read by scope containment: an
output entry on a unit covers every unit of `Δ_F(X)` whose region it contains, at its recorded revision. So a
byte-preserving refinement leaves a review's coverage and currency unchanged (R6), and batch 7 B1's second horn
(`covers_outputs` failing on a new part with no route) does not arise.

**No Admission code.** Derivation ends `X` (I1 end 3), stops deriving `REVIEW(X)` and conformance for it ("derived only
while what it judged can still be current", §10.4), and routes the item's next iteration. An integrating request that
races the move fails at step 6 or 7 on the review's before-image, a wait, and the latch has already ended `X`. So
batch 7's B2 ("names no code that exists") is answered by removing the Admission clause, its option 2.

**Realizes:** catalogue §10.4's first clause; Manual §8.3 step 7 with §5.10 (b); S-13's cases.

**Reads:**
- "One structure" (`F` for all three trees) and coverage by containment, under R6.
- Detailing point (to check at L4's detailing, not decided here): the built before-image check
  (`frames.role_sat`, `frames.py:241-251`) reads `T_n` under `Σ_n`, while the roles read `tree(B)` under `F`. For a
  unit whose declaration `X` changes, these differ even with no head change. If the probe confirms it, that is a D4
  defect repaired at L4 under this reading.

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
revalidating envelope's `issued_at_position`. Under this reading:
- It is deterministic, which is what SD-77 asks: a function of the ledger at that position.
- It is the original task's contract: the obligation's identity is its item's prose and fixed fields (§10.4), and
  every revision `X` can still meet is the accepted one or an R1 tightening of it. An R2 amendment derives a new
  obligation and ends `X` (I1 end 6).
- It realizes catalogue §4.3's "revalidated with the new checks run": a tightening's added `HARD` checks and slots
  apply to `x2`.
- F36 is untouched: `x2` binds the current revision, so it is not stale.

Built consequence: `Conformance.contract` (`derivation/conformance.py:215-239`) resolves a candidate-submitting result
bound to `{system: REVALIDATE}` through `REVALIDATE(x)` to `x`'s obligation's item at that revision. Today it returns
no contract there, which is batch 7's B3. Under the literal "the original task's revision" reading, an R1 tightening
would leave `x2` stale under F36 and the new checks unrun, so §4.3 and §13.6 would conflict. That is the SERIOUS
CHALLENGE alternative, put to the stakeholder as C20 (b).

**What counts as a re-attestation.** An admitted `TASK_RESULT` `x2` bound to `REVALIDATE(x)` whose transformation is
exactly `X`, with the same `B`, `C` and `A`. It joins `X`'s enactment (§5.2: "a later task resubmitting an identical
transformation joins that enactment"). It does not fix `id(X)`, which stays fixed by `x` (§7.1).
- **Producing context.** `REF_PRODUCING_CONTEXT` reads it as the obligation's `item_key` and `X`. The write scope is
  checked as for any result at step 3, against the resolved contract's `write_scope`, which may have narrowed.
- **A different candidate** (a content change) is refused `REF_TRANSFORMATION`, its never-lost records salvaged. The
  re-attesting role cannot change content. An implementer who finds that `X` must change returns a non-`COMPLETE`
  outcome, so the next iteration follows (I1 end 4). That is §4.3's "a content change is a new iteration", realized as
  a route.

**After `x2` is admitted.** `x2` is `X`'s **current result**, the latest admitted re-attestation (§4.3's `REVIEW` row:
"after a revalidation, the newest one for the same candidate").
- Conformance, the item's pending candidate, and the integration's checks read it.
- `x` is then no longer depended on, so `REVALIDATE(x)` ends (§10.2). No supersession of a `TASK_RESULT` is needed.
- `x2` is not an iteration of `o`, since it is bound to `REVALIDATE(x)` (§10.3 counts results bound to `o`).
- If `x2`'s outcome is not `COMPLETE`, or its conformance takes an iteration route, I1's end 4 applies to `X`.
- If `x2` later goes stale, `REVALIDATE(x2)` follows by the same rule.

**Budget.** The `REVALIDATE` task spends the resolved contract's budget (§13.6, §13.7) only while `REVALIDATE(x)` is
unanswered. When it is spent, the route is `COORDINATE(plan)`.

**The investigator.** Catalogue §12.3's investigator row lists no `REVALIDATE`, though §4.3 names the investigator.
Until the SD-120 batch settles it, a stale investigator result of a pending candidate ends `X` (I1 end 4, read as an
iteration route), so nothing waits on a task no role may hold. This fails closed toward redoing the work, and it is
disclosed.

**F73.** Its "a pending candidate derives `REVALIDATE` for the same task" is read as "for the same candidate", a new
task. C11 (SD-159) makes a second result of one task impossible. This is recorded as a change of F73's reading.

**Realizes:** catalogue §4.3's dependence paragraph and `REVIEW` row, §10.2's `REVALIDATE` row, §10.3, §10.4 ("the task
result's first") and §12.3; SD-77.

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
- **After `X` ends** (I1), none of these is derived.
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
icommit(X, H) = C                              if H = B            (no rebase)
              = H                              if the merged tree equals tree(H)  (an empty change; C_n = B_n)
              = commit(tree   = merge3(tree(B), tree(H), tree(C))   (§7.2's pinned merge)
                       parents = [H, C]
                       author = committer = the SSDS machinery identity, at a fixed time derived from H and C
                       message = "ssds integrate <ledger_id> <id(X)> onto <H>")   otherwise
```

The object identity is a function of `(ledger_id, X, H)` alone. So every component that computes it for the same head
gets the same commit, and writing it twice is idempotent. The metadata is put as C23.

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

**Who materializes it.** The Dispatcher and Admission both call the one function, from one module, the only new writer
of product-repository commit objects:
- The Dispatcher calls it before integrating, when runs are needed on the merged tree (I7).
- Admission calls it at validation.

It writes the commit object and an isolated ref (`refs/ssds/integration/<id(X')>`) that keeps it reachable until the
ledger's entry commit does (§21: entry parents include candidate and realization trees). It never moves a governed
ref. A run-time check refuses the governed product repository of a real ledger as its target, as the fitness rule
requires of every writer (Phase F plan §2). F1 refuses candidates there first anyway.

**Which records declare `X'`'s frame, and how derivation learns it:**
- **Before integration:** the rerun records (check executions, realizations and their assessments) that the
  Dispatcher and reviewers make on `C'` (I7). Their `frame` carries SD-69's `{transformation, base, candidate,
  adopts, rebases}`, and Admission's step 2 checks `tree(C') = merge3(...)`, `A' = A` and `rebases` naming a fixed
  `X`. It also checks `C' = icommit(X, B')`, which is stronger than the text and makes the commit identity unique.
- **At integration:** the integration entry itself (I8), which records the rebase frame.

Derivation learns `X'` from the first of these (`transformation_of` extended): its enactment is `X`'s, and its roles
are computed from `(B', C')` (F33).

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

**Departs:** none from the texts. The new writer is a fitness edge (C18), and the deterministic metadata is a D4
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

**When the Dispatcher submits.** It submits once the discharge predicate would hold on the integration Admission would
perform at the head it read: clean conformance in `D_n[X'_n]`, current review judgments, the required gates, the
claimed obligation's evidence holding with any reruns (I7), and step 8 holding (I7). Under A12 the adoption condition
also counts (I11).

**Admission's validation:**
1. **Reconcile the integration head** (§8.3: Admission validates "against the admitted head it holds after reconciling
   the integration head (step 9)"):
   - read `L`;
   - if `pub(head)` is `PENDING`, run the publisher's procedure first (I9);
   - accept `L` if it is `E` or an equivalent publication of it (§22.1);
   - otherwise append an absorption.

   `B_n` is the head so reconciled.
2. **Compute the integration** `Y = X` or `Y = X'_{B_n}`, with `C_n = icommit(X, B_n)` (I5).
3. **Run steps 1-8 on `Y` in `D_n[Y]`.** The request is evaluated as a frame record of its own transformation
   (step 6).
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
- `CONFORMANCE_INCOMPLETE` and `OBLIGATION_PREDICATE_UNMET`;
- I7's `OBLIGATION_EVIDENCE_UNRERUN`;
- `FREEZE_*` and `ENACTMENT_MISSING`;
- under A12, the adoption condition's waits.

`REGRESSION` is emitted only for a fall that a frame realization's passing-to-failing assessment shows, never for a
rerun that has not happened (I7). That is survey gap 2.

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
  rebase has its conformance re-derived".

**The claimed obligation's own evidence** (step 7: "with affected evidence rerun on the merged tree") is read in
`D_n[Y]`. Unrealized, it is `OBLIGATION_PREDICATE_UNMET` (a wait).

**Step 8.** The affected set is every obligation `o' ≠ o` and evidence obligation `e` of `o'` such that some realization
current for `e` at the head has an execution basis or reading that reads a unit in the request's write set (§1.2,
effect-keyed, computed at `n`). For each `(o', e)` whose `ev` or `qual` passes at the head (`T` or `P`):
- if it passes in `D_n[Y]`, the requirement is met;
- if a frame realization of `e` exists and its assessment fails, or `ev` falls from `T` to `P`, the request is refused
  `REGRESSION` (a merit code);
- if no frame realization or no assessment of it exists yet, the request waits: `OBLIGATION_EVIDENCE_UNRERUN`, a new
  member of the delegated `OBLIGATION_*` family (catalogue §8.4: "the exact member list of each `*` family" is
  delegated). It is non-merit, and the frame derives the `REALIZE` and `ASSESS` that answer it.

The exemption: a request that carries or references in its frame a current prospective acceptance, and every required
gate decision, of the D1-D3 revision it integrates. It is exempt for the `o'` whose subjects depend on that authority
(`s0.closure`, `prerequisites`).

**A records-only adoption** (`X = (B, B, A)`) has `M = T_n`, so its reruns run on the admitted head `E_n`, a commit
already, in its frame. Step 8 thus replaces F42 for adoptions too. F42 as built (any admitted `REALIZATION`) is
stricter than SD-72's wording (one that reads the write set). Replacing it with step 8 is the accepted rule, not a
loosening of it (survey gap 12).

**Realizes:** catalogue and Manual §8.3 step 8 (R15), step 7's "affected evidence rerun on the merged tree", §9.1's
"after merge (evidence)" row, §9.4 and §17.5 ("the Dispatcher runs the execution on the exact candidate or merged
tree"); Phase F 5f.

**Reads:** `OBLIGATION_EVIDENCE_UNRERUN` (C21); the bound on reruns (by role, §7.3).

**Closes:** survey gaps 2, 3 and 12; the plan §6 line on the `CHECK_EXECUTION` producer.

### I8. The integration entry and what derivation reads back

The entry (`admission_entry`, `engine.py:525-540`):
- `base_commit = B_n`;
- `admitted_commit = C_n`;
- `integrates = id(Y)`;
- `frame`: the rebase frame when `Y = X'` (`{transformation, base, candidate, adopts, rebases}`, SD-69's shape),
  else none;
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

**When it runs.** After entry `n` is admitted (quorum, §22.4) and before the next append, whenever `pub(n) = PENDING`
and `C_n ≠ B_n`. It replaces F39's halt (`engine.py:218-244`). It applies §22.3's procedure exactly:
- `L = B_n`, and this incarnation is `n`'s publisher and has not attempted `n`: compare-and-swap `B_n -> C_n`, mark
  `n` attempted, then read `L` again;
- `L = B_n` otherwise: after the takeover wait, append a fencing absorption `k` (I10); once `k` is admitted, its own
  publisher compare-and-swaps `B_n -> F_k`;
- `L = C_n`, or an equivalent publication equal to `L`: the next entry is appended with `obs = L`;
- anything else: an absorption of `L`, classified `PUBLISHED` or `OVERTAKEN` by reachability (built in
  `Publication`).

**Takeover wait.** A policy key `publication.takeover_wait_seconds` with the proposed default 300 (Manual §0.6 gives the
value and no name, so the name is a delegated policy-schema detail: C23). The clock is injected, so fixtures control
it.

**ABA.** Every `L = B_n` that is not this incarnation's first attempt is fenced (§22.3). A foreign return to exactly
`B_n` after a fence is detected as `LATE_PUBLICATION`, the disclosed residual.

**Step 9's acceptance.** The strict `obs == expected` test (`_admit_once`, `engine.py:434-516`) becomes "`obs` is `E` or
an equivalent publication of it". An equivalent publication is a commit reachable from `obs` (or equal to it) that
descends from `B_n` and has `C_n`'s tree (§22.1). When `obs ≠ E` is accepted, `E` becomes `obs` for that entry's
expected head (§22.2: "`E` becomes `obs` (same tree)"). `History._fold` is changed to read it so.

**The observe-only pass.** `cli._pass` (`cli.py:232-248`) refuses any `obs` that does not descend from the expected head.
It is the real shadow ledger's pass and is unchanged (F1). The publisher's fixtures use their own composition.

**Fitness.** `admission.publish` already holds the integration ref's compare-and-swap and the fence commits as its
stated purpose (fitness sensor, `tests/ssds/fitness.py:115-121`). I5's integration-commit writer is a separate module
(C18), so `admission.publish` writes only the ref and fences.

**Realizes:** catalogue and Manual §22.1-§22.4; Phase F 6g.

**Closes:** survey gaps 5 and 6.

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

**The human's decision.** A `HUMAN_DECISION` naming that attention. R30's restriction (`legality.py:105-107`) is widened
for this target only. The outcomes map onto the existing closed set (catalogue §3: `ACCEPT`, `REJECT`, among others).
`ACCEPT` means `n`'s effect should stand, and `REJECT` that it should not:

| What landed | `ACCEPT` | `REJECT` |
|---|---|---|
| the fence `F_k` | re-apply `n`: the item is re-dispatched as a new task and enactment, an ordinary revalidated admission onto the fence (§22.2, §22.3, R12) | keep the fence: §10.4 route 1's kept fence, `COORDINATE(plan)` until a coordination decision answers it (`AMEND` or `DECLINE`) |
| `C_n`, late (`late(n)`) | accept the late publication: the product keeps `C_n`, and the absorption reaching `C_n` derives `JOINT_INVARIANT` (§10.2's row) | revert: `COORDINATE(plan)` (`AMEND` adds the revert item, or `DECLINE`). The revert is "an ordinary admission" (§22.3), and this routes it through the item's principal |

**`NOT_SETTLED`.** Step 7 refuses a human decision on a fenced admission while `n` is unsettled. Under F41 that is a
human record of a decision kind that names `n`'s records or integration or answers its fence attention. Never-lost
records stay exempt (step 6, step 7: "Never-lost records are admitted whatever the state of their task"), as F41
states. That is the one reading under which the two step 7 sentences both hold.

**The item route.** §10.4 route 1 reads the attention and its decision. A kept fence routes `COORDINATE(plan)`, and the
built `DECLINE` for condition `"kept-fence"` (`items.py:806`, `briefing.py:438`) becomes reachable. `items.py:34`'s "no
fence route" is replaced.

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

**A12 needs one alignment.** Its revision 1 (§4.6) says S-8's rule is read "at the integration, where R38 integrates
`X` itself at the moved head". R38 was withdrawn (gate-lift plan §4.4), and under C18 the integration at a moved head is
of the rebase `X'`, in the same enactment. A12's revision 2 should say "at the integration of `X`'s enactment (itself
or its rebase, I5)". A12's decisions are otherwise unaffected. This goes to the A12 session as an input. It is not
applied here.

## 5. The accepted texts this design touches

| Text | Disposition | Where |
|---|---|---|
| catalogue §5.2, Manual §5.2 (enactment with clean machinery rebases) | realized | I5 |
| catalogue §7.2 (frame structure), §7.3 (roles; unit entries of executions) | realized; read under one structure | I2, I5, I7 |
| catalogue §7.3's "otherwise rebase or re-review", "judged at its merged revision" (detailing N8) | read: "rebase" is I5's, which needs no own-unit move; "re-review" is I4's. No conflict remains on a reachable history, but the wording goes to SD-120 | I2, I4 |
| catalogue §7.4 (no frame without a clean merge) | realized (a conflict ends `X`) | I1, I2 |
| catalogue §7.6, Manual §7.6 (rebase, condition 1, failing assessment across the lineage) | realized | I5 |
| catalogue §8.1, §8.3 steps 2, 6, 7, 8, 9, §8.4, §8.6 | realized; `OBLIGATION_EVIDENCE_UNRERUN` added within a delegated family | I5-I9 |
| catalogue §9.1 ("rebased, re-derived, ... never rejected outright") | realized by Admission's rebase at validation | I6 |
| catalogue §1.2 and §1.8 (`ssds.manifest` a unit) | realized as written; churn disclosed | I2 |
| catalogue §4.3 (`REVIEW` row: newest result for the same candidate; dependence paragraph) | realized | I3, I4 |
| catalogue §10.2 (`REVALIDATE`, `REALIZE` "in the frame"), §10.3, §10.4 (routes) | realized | I1-I4, I7, I10 |
| catalogue §11.5 (3), Manual §11.5 | realized; the request claims its obligation | I5, I6 |
| catalogue §12.3 (no investigator `REVALIDATE`) | interim: ends `X`; to SD-120 | I3 |
| catalogue §13.6, SD-77 | read: the original task's item contract at its current revision (C20) | I3 |
| catalogue §13.4 (R1 by subset) | realized: end 5 | I1 |
| catalogue §6.3 (`tree(o)` a commit), §17.5, §21 (reachability) | realized | I5, I7, I8 |
| catalogue and Manual §22.1-§22.4 | realized | I9, I10 |
| Phase F 5e, 5f, 6f, 6g; F33, F35, F38, F39, F41, F42 | 5e-6g realized; F33, F35, F41 kept; F38 kept (SD-162); F39 replaced by I9; F42 replaced by I7 | I5-I10 |
| F36 | unchanged; the re-attestation binds the current revision | I3 |
| F73 | its "for the same task" re-read as "for the same candidate" | I3 |
| SD-70 ("a frame derives none") | lifted for frames of pending candidates at L5 | I7 |
| SD-161 (A12) | composed; A12 needs one alignment | I11 |

## 6. Confirmations owed to the stakeholder

Each recommends (a).

**C18, how the rebase is realized (S-15).**
- **(a) Materialized by one deterministic function (I5).** The integration commit `icommit(X, H)` is `C'` of the
  rebase `X'_H` whenever the head moved. The Dispatcher materializes it for reruns and Admission at validation. Every
  text in the rebase family is realized (§5's I5 rows). Costs:
  - one new product-repository commit writer, a fitness edge with the governed-repository refusal;
  - deterministic commit metadata (C23);
  - Admission computing a merge at validation.
- **(b) Merged, no `X'`.** The integration of `X` at a moved head admits `M_n(X)`, and Admission still writes a commit
  carrying it, since `C_n` and `tree(o)` must be commits (§5.2, §6.3, §22.2). No record declares a rebase frame. This
  leaves unrealized: catalogue and Manual §5.2's "with its clean machinery rebases", catalogue §7.6's rebase paragraph
  and condition 1's "or a clean rebase of it", Manual §7.6's rebase sentence, catalogue and Manual §8.3 step 2,
  SD-69's `rebases` field, F33 and Phase F 5e. It reverses batch 6's S-11 ("decided by the accepted texts") and the
  accepted L4 row, so it needs Manual text, not only the SD-120 batch. It still needs a commit writer for `C_n` and
  the reruns, so it saves no writer.

  Recommended: (a). It realizes the texts as written for the same writer cost.

**C19, the own-unit move and the pending candidate's ends (S-16, I1, I2).**
- **(a)** As I1 and I2 state:
  - one structure, the frame's;
  - a latch over admitted history;
  - `ssds.manifest` a unit by its bytes;
  - coverage by containment (R6);
  - derivation routes the new iteration, and Admission needs no new code;
  - a state-dependent `INCOMPLETE` waits; a result-intrinsic one is the iteration route.
- **(b)** A state rather than a latch: a revert revives `X`. That needs a rule for two live candidates of one
  obligation, which no text gives.
- **(c)** The manifest per declaration key (batch 7 N1), which departs from catalogue §1.2 and §1.8.

**C20, the contract a re-attestation binds (batch 7 B3).**
- **(a)** I3's reading of SD-77 and §13.6: the original task's item contract at its current revision at the
  `REVALIDATE` envelope's `issued_at_position`. This reconciles catalogue §4.3 ("revalidated with the new checks run"),
  §13.6 and SD-77, and leaves F36 unchanged.
- **(b)** The literal reading, the original task's revision. Then an R1 tightening leaves every re-attestation stale
  (F36) and the new checks unrun, against §4.3. That is a SERIOUS CHALLENGE to catalogue §4.3 against §13.6 and SD-77,
  owned by the catalogue's §13.6 with SD-77 at the stakeholder. Under (b), until it is settled, an R1 tightening of a
  pending candidate's item ends `X` (a new iteration).

  With (a): the investigator interim (I3) and F73's re-reading are confirmed with it.

**C21, waiting for reruns, and frame evidence (I7).**
- **(a)** `OBLIGATION_EVIDENCE_UNRERUN`, a non-merit member of the delegated `OBLIGATION_*` family, for affected
  evidence not yet rerun and assessed on the merged tree. SD-70's "a frame derives none" is lifted at L5 for frames of
  pending candidates, so the frame derives `REALIZE` and `ASSESS`, and an assessor judges reruns before integration.
- **(b)** Refuse `REGRESSION` whenever affected evidence is unrerun. A merit code would discard every candidate that
  touches evidenced code (F35), which strands sound work.

**C22, the fence decision (I10).**
- **(a)** `HUMAN_DECISION` `ACCEPT` or `REJECT` on `HUMAN_ATTENTION(fence, n)`, mapped as I10's table: re-apply or keep
  a landed fence; accept a late publication, or revert it through `COORDINATE(plan)`. R30 is widened for this target
  only.
- **(b)** A dedicated decision record kind. That needs catalogue text (§3.6's closed schema), and the existing outcomes
  already distinguish the two choices.

**C23, the D4 details the texts leave open (I5, I9).**
- **(a)** The integration commit:
  - parents `[H, C]`, which descends from `B_n`, as an equivalent publication needs (§22.1);
  - author and committer a fixed SSDS machinery identity, with no person's name or address;
  - time `max(time(H), time(C))` in UTC;
  - message `ssds integrate <ledger_id> <id(X)> onto <H>`;
  - an empty merged change gives `C_n = B_n`.

  The policy key `publication.takeover_wait_seconds`, default 300.
- **(b)** Name other choices. Only determinism and descent from `B_n` are required by the texts.

## 7. Build parts, in order

Integrations stay `gated` until L7's last part. So L4 to L6 are reached through fixtures, frames, conformance and
`integration_codes`, never through an accepted integration on any ledger.

| Step | Mechanisms | Owners | Fitness |
|---|---|---|---|
| **L4** the pending candidate under head moves | I1, I2, I3, I4; I5's function and its writer; step 2's check of a record declaring `X'`; F33's counting | `derivation/items.py` (`pending`, ends), `derivation/frames.py` (the predicate, coverage, `transformation_of`, `role_sat` per I2's detailing point), `derivation/conformance.py` (contract resolution), `derivation/workflow.py` (`_revalidations`, waits, `REVIEW(X)` stopping), `admission/engine.py` (step 2, re-attestation producing context), the new integration-commit module | one new Git writer (C18 (a)) |
| **L5** frame evidence and step 8 | I7: frame `REALIZE` and `ASSESS`, the runner on `C_n`, the `CHECK_EXECUTION` producer, step 8, F42's replacement, `OBLIGATION_EVIDENCE_UNRERUN` | `derivation/workflow.py`, `admission/evidence.py`, `admission/engine.py` (step 8; `UNREALIZED_STEPS` emptied), `dispatcher/realize.py`, `dispatcher/runner.py` (calls the integration-commit module) | the runner calls the writer, never writes itself |
| **L6** fences and settlement | I10, on hand-built fixture ledgers carrying fencing absorptions | `derivation/state.py` (`settled`), `derivation/items.py` (route 1), `derivation/workflow.py` (the attention), `admission/legality.py` (`NOT_SETTLED`, R30's widening) | none |
| **L7** integration and publication | I6, I8, I9; lifting `gated`'s `candidates` and item-claim terms last, with the adoption term kept until A12 (I11) | `dispatcher/requests.py`, `admission/engine.py` (reconcile, validate `Y`, the entry, step 9's equivalence), `admission/publish.py` (new), `derivation/history.py` (`E` becomes `obs`), `derivation/extension.py` (trial on `C_n`) | `admission.publish`, its stated purpose |

Each step is detailed from this design (tests citing their texts, mutants, the full suite, the frozen-profile tests,
`tests.test_layout_and_fitness` and the design models), checked same-family, and built in parts, as for L1-L3.

**Models owed at detailing.** Not here:
- a lifecycle model of I1-I4: every event sequence over a pending candidate (unrelated, context, own-unit, conflicting
  and tightening head moves; clean, unclean and out-of-scope re-attestations; reviews; integration attempts), checking
  that every reachable state has a ready or waiting route some admissible answer can satisfy (§10.3; the strand every
  failed round found);
- I2's structure cases on the built merge and structure: a refinement, a new unit, a deleted unit, a unit the
  candidate deletes, a region change, a manifest change, an identical change;
- I5's direct-against-chained equivalence over richer histories than batch 7's toy;
- I9 and I10's §22.3 failure-point table as cases.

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
| Detailing check B2 (R38; no producer of `C'`; no consumer of `X'`) | I5's function and its two callers; I6 consumes `X'`; C18 stated with both sides |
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
| Detailing N10 (roles under `Σ_n ⊕ Δ_Σ(X)`) | I2's one structure, and its detailing point on `role_sat` |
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

## 10. What this design does not settle, and its residual risks

- **Manifest churn** (I2): any two concurrent changes to `ssds.manifest` force a new iteration of the later candidate.
  This is the text as written. It is disclosed at L10, and C19 (c) is the alternative.
- **Budget spent by head races:** an own-unit move spends an iteration (§10.3 counts results). §13.7 gives no
  exemption, so a hot unit can send an item to `COORDINATE(plan)` through races alone. Disclosed at L10. A text
  change, if wanted, is the stakeholder's.
- **Reruns cost assessor time before integration** (I7). That is what the texts require (`ev` needs a passing
  assessment). Bounded by I7's role rule.
- **The `role_sat` structure point** (I2) is a suspected built defect, to be probed at L4's detailing, not asserted
  here.
- **A12's alignment** (I11) is owed by the A12 session. Until A12 is accepted, adopting integrations stay refused.
- **Not designed here, by scope:** human-produced candidates (L8); GR14's `foreign_changes` (L8); template 5 on
  integrated reviews (L9); the Codex exit round (L10).
