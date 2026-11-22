# Stage S survey: `REVIEW(X)` answered by a review that cannot discharge it (SD-237)

Same-family (Claude) design survey for SD-237 (record item 142), governed by SSDP 7.2.1 and entered as D3 under
`source/roles/software-design/SKILL.md`. This is a read-only survey. It is data for the Stage S item. It is not a
decision, a repair or gate evidence, and it changes no accepted text.

- Candidate read: a fresh clone of local `claude/l9c-build` at `b4cf6171`. Interpreter:
  `/tmp/claude-1000/ssds-runtime-20261115/bin/python`. Run from `orchestrator/` as
  `PYTHONPATH=src <py> -B -m unittest tests.ssds.<module>`.
- Probes: three temporary modules, run from the clone's `tests/ssds/` and then moved out of the tree. They are
  `/tmp/claude-1000/stage-s-probes/probe_sx.py`, `probe_sx2.py` and `probe_sx3.py`. To rerun one, copy it back into
  `tests/ssds/` of a clone. They use only the existing fixtures, signed Admission and scratch ledgers. No real ledger
  was read and no network was used.
- PEM stays cold. The family has already been admitted to Stage S by SD-237, and its history is the cited records.
  No memory question changes this survey's decision.

---

## 0. SERIOUS CHALLENGE and new findings, first

**SERIOUS CHALLENGE SC-SX-1 (proposed): the accepted texts give no route after a pending candidate's review loses
currency for a cause other than its basis, and they disagree on whether one may be derived.**

- Catalogue §10.3 (line 1325): "A passing answer that later stops being current derives `REVALIDATE`, a separate
  obligation."
- Catalogue §4.1 (line 569): "a non-current judgment that a current obligation depends on derives `REVALIDATE`".
- Catalogue §10.2's `REVALIDATE` row (line 1287) has the general trigger: acting, no longer current, depended on,
  and not vetoed. That trigger covers a review revoked by an upheld challenge.
- The same row then restricts it: "for an item obligation's review or task result, only where §10.4's routes give
  it".
- §10.4's pending-candidate routes (line 1347) give a review's `REVALIDATE` only for "a clean rebase that makes the
  candidate's task result or review non-current".
- Integration design I4 widens that to "a context move that stales only the review". It is silent on revocation.
- So under the restricted reading a revoked review of a pending candidate has no `REVALIDATE`. Manual and catalogue
  §10.3 call exactly that a defect: "a non-current judgment that a current obligation depends on with neither a
  ready nor a waiting route".
- The code follows the narrower reading: `_review_revalidations` reads `judgment_lost`, which covers the basis and
  the offer context only. B1 and its part variant are the result.
- **Earliest owner:** catalogue §10.4, "Routes of an item obligation", the pending-candidate ordinary routes. §10.4
  calls itself "the one owner of an item obligation's route", and I4 realizes it. Manual §10.4 needs no change if it
  is read as the summary.

**SERIOUS CHALLENGE SC-SX-2 (proposed): an item-level review that loses currency, or an adverse item-level answer
whose objection ends, has no route in any accepted text.**

- Catalogue §13.7 (line 1573) derives the item-level review "anew when a part integrates again".
- §10.4 and SD-40 forbid revalidating an integrated enactment's review. An item-level review is not an enactment's
  review. The §10.2 restriction ("only where §10.4's routes give it") still leaves it with no route.
- §10.3's adverse closure lists "a new target, the adverse judgment's own author's reassessment, or the owner's
  adjudication" as the next step. None applies once an upheld challenge ended the objection: the target is
  unchanged, and nothing derives either of the other two.
- Probes P8 and P9 below show both strands at the tip.
- **Earliest owner:** catalogue §13.7 with §10.4's composite route. This is the register row "§10.4 route 4 for an
  item-level review naming no part; §13.7 partition", a REPLACE row.

**New D4 findings outside the stranding family, owners L9c and Admission.** These matter before L9c is
integrated, which plan revision 194 says waits only on the stakeholder's yes.

- **NF-1 (high), the item-level minimum is not enforced.** An item-level `PASS` with an **empty basis** is admitted
  and **discharges the item**. Probe P8's premise shows `stored_basis: []`, and the item reads `DISCHARGED`.
  - Catalogue §4.3 (line 590) makes the item-level review's mechanical minimum "output `content` on every unit the
    parts' latest integrated enactments changed". §13.7 says the same.
  - Manual §4.2 (line 436) says "An actor can add to the mechanical minimum, never remove from it".
  - Nothing enforces it. `_composite_predicate` (`derivation/items.py:1181-1191`) reads only `d.current`. `_qualifies`
    applies `covers_outputs` only to transformation targets. Admission does not check the minimum.
  - An empty basis can never go stale, so such a review also never loses currency through a moved output.
  - This is F1's converse. F1 is an answer that discharge rejects; NF-1 is a discharge that the owner's minimum
    rejects. L9c's T1 asserts this discharge with an empty-basis verdict.
- **NF-2 (medium), the answered refusal misses item-level obligations.** Step 7's `OBLIGATION_ANSWERED` never fires
  for an item-level `REVIEW`. The item-level obligation is not in `Workflow.binding_index`, so
  `admission/legality.py:360-364` finds no bound obligation.
  - Probe P8's continuation: a second bound passing review, on a fixture-issued envelope, of an item-level `REVIEW`
    that a revoked review answers is admitted with no refusal. It then discharges.
  - Manual §8.3 step 7 says: "An answered judgment obligation refuses a later passing judgment bound to it".
  - The real Dispatcher issues no task for an `ANSWERED` obligation, so this is reachable only through an issued
    envelope. It also applies while the answer is `BLOCKED`.

---

## 1. The owners' accepted meaning

### 1.1 "Answer"

- **Manual §10.3, "Answered judgment obligations" (`ssds-8.0-architecture.md:733`; refinement R9):**
  - An obligation is answered by "the first judgment acting there of its kind on its exact target that is bound to
    it or recorded on its target by an authenticated human".
  - "a non-independent passing judgment does not answer an obligation that requires independence".
  - "An answered obligation is never dispatched again: a passing answer discharges it (§10.4); an adverse answer
    closes it undischarged".
  - "It stays unanswered, and may be dispatched again within budget, only when its task ended with no admitted
    judgment."
- **Catalogue §10.3 (line 1325) says the same, and adds:**
  - "so a judgment in a pending or abandoned candidate's frame answers nothing in the admitted state";
  - "A passing answer discharges it per §10.4";
  - "A passing answer that later stops being current derives `REVALIDATE`, a separate obligation".
- **§5.10 (g) (line 551)** repeats the non-independence exclusion.
- **What answering does not require:** no text makes an answer depend on currency, status, coverage or uncertainty.
  - Acting (§5.2) is frame membership, not S1 status. A revoked judgment still acts.
  - So under the accepted texts the revoked review in B1, the non-covering review in F1 and a stale review all
    remain the answer. `Workflow.answer` (`workflow.py:1401-1413`) and `_answers` (`:1381-1399`) implement exactly
    that.
- **Whether "answered" is monotone:** the texts imply it ("never dispatched again"). The only exception they allow
  is "its task ended with no admitted judgment". Integration design I4 (line 376) says: "`REVIEW(X)` itself is
  answered once (§10.3)."
- **Conflict.** Manual §10.3's "a passing answer discharges it" is false as a universal statement. A passing answer
  can be:
  - non-covering (F1);
  - stale;
  - revoked or blocked;
  - lacking the current uncertainty (SD-227).

  The catalogue's "per §10.4" softens this. For a passing answer that is current but can never discharge, which is
  F1's class, both texts are silent.

### 1.2 "Discharge"

- **Manual §10.4 (line 737)** gives the predicate: "some current judgment of its kind on its subject, by a qualified
  and, where required, independent actor, has a passing outcome; its subject's revision is neither blocked nor
  revoked; …".
  - `REFUSED` is "an answered judgment obligation whose target carries a standing, unrelieved adverse judgment in its
    reach".
  - Discharge is not latched (SD-36).
- **Catalogue §10.4 (line 1329)** gives the formal predicate. It reads all judgments ("∃ current judgment j"), not
  the answer. Discharge therefore never reads which record is "the" answer, except for `REFUSED`'s "answered".
- **Current** is §5.5's: base ≠ F and every basis entry satisfied. Base is F when the record:
  - does not act, or is superseded;
  - is `REVOKED` or `BLOCKED` (`P` when `PROVISIONAL`);
  - fails `cont` or `tgt`;
  - is vetoed or non-independent.

  `Support.base` (`derivation/support.py:47-52`) is the code.
- **Coverage is not a currency term.** It enters through the mechanical minimum of §4.2 and §4.3: "a judgment about
  work carries a `content` entry on every unit of its judged content" (Manual line 440). Derivation realizes it only
  as `covers_outputs` inside `_qualifies`, for transformation targets (`workflow.py:1473`) and the item predicate's
  review term (`items.py:824-826`). It does not apply to item-level targets (NF-1).
- **Fixed at admission:** independence. §5.10 (f): "The classification is fixed at admission." `review_records_
  uncertainty` is not fixed: the cause is read in the evaluated state (SD-225, SD-227).

### 1.3 "Current", and the waits

- **Manual §5.3 (line 476):** "an open blocking challenge suspends …, an upheld one removes its force permanently,
  and repair of a revoked triple needs a new revision or a successful challenge of the upholding."
  - A record's S1 status is `REVOKED`, `BLOCKED`, `PROVISIONAL` or `CLEAR` (`State.status1`, `state.py:948-959`).
  - `PROVISIONAL` means blocked but risk-overridden. §10.5: `P` discharges only inside an override's scope or where
    policy permits.
- **What follows for the routes:**
  - `BLOCKED` and `PROVISIONAL` are waits on the challenge's `ADJUDICATE(c)`, which is derived for every open
    challenge.
  - `REVOKED` is permanent unless the upholding is itself successfully challenged. Then `Judgments.upheld`
    (`judgment.py:194-207`) stops counting it, because it reads `contested`.

### 1.4 "Route after loss"

- **The general rule** is in Manual and catalogue §10.3: no stranded obligation. Being dispatched only while an
  answer can hold, or waiting with the restoring route derived, is the invariant. A strand is "a defect" in two
  cases:
  - a ready obligation whose every answer Admission must refuse;
  - a non-current depended-on judgment with neither a ready nor a waiting route.
- **For a pending candidate's review:**
  - Catalogue §10.4 (line 1347) gives "a clean rebase that makes the candidate's task result or review non-current
    derives its `REVALIDATE` (the task result's first)".
  - Manual §11.5 (3) gives "review being re-requested only by the routes §10.4 gives a pending candidate".
  - I4 (lines 363-380) gives three cases:
    - while `x` is non-current, the review waits on `REVALIDATE(x)`;
    - once `x2` is admitted, `REVALIDATE(review)`;
    - "A context move that stales only the review derives its `REVALIDATE` directly".

    After an end (I1) or integration, nothing is derived.
  - Register row SD-227 (G2 register line 382) adds a passing review that no longer records the current
    uncertainty. It "neither discharges `REVIEW(X)` nor stays current". For an item, `REVALIDATE(review)` follows;
    for a principal, `X` ends "4 review lost" once every passing review is lost. **This settled row is the nearest
    precedent for treating a dynamic non-discharge as a loss of currency with a route.**
- **For a principal's candidate:** catalogue §10.3 limits `REVALIDATE` to an item obligation's review or result. The
  `ContractCandidate` docstring (`items.py:1526-1540`) and O1 read that a lost review ends `X`. That reading counts
  `REVOKED` explicitly as a loss (`items.py:1573-1578`).
- **After integration:** "No revalidation is derived for an integrated enactment's review or task result" (Manual
  line 741; catalogue line 1345). The item takes §10.4's routes 1-6, and route 6 re-dispatches when the predicate
  fails.
- **For the item-level review:** §13.7 says it "waits on a part's re-dispatch while that part's outputs have moved,
  and is derived anew when a part integrates again". After a loss of currency with no part moving, it says nothing
  (SC-SX-2).
- **What is silent or in conflict:**
  - revocation of a pending candidate's review (SC-SX-1);
  - an item-level review's loss, and an adverse item-level answer whose objection ended (SC-SX-2);
  - a current passing answer that cannot discharge (F1). Here §4.2's "never remove from [the minimum]" is the owner
    if it is read as an Admission refusal. That reading is not explicit: `admission/checks.py:36-37` calls step 2's
    `BASIS_MINIMUM` "a reading", because "catalogue §10's minimum basis is a step-6 notion".

---

## 2. Member table (observed at `b4cf6171`)

Commands:
- From `orchestrator/` of the clone: `PYTHONPATH=src <py> -B -m unittest tests.ssds.test_gate_lift_l9_review_family`
  gives `Ran 4 tests … OK (expected failures=2)`.
- Then the same command with `tests.ssds.probe_sx`, `tests.ssds.probe_sx2` and `tests.ssds.probe_sx3` (after copying
  them back in).

Each probe prints `obs()`, which reports, for the `REVIEW` obligation, holder and state:
- `derived`;
- `answer` and its S1 status and outcome;
- `readiness`, `discharge`;
- the `REVALIDATE` targets;
- the counts of `ADJUDICATE` and `COORDINATE`;
- the holder's `candidate_end`, `pending`, `route`, readiness and discharge.

Every history uses signed Admission on scratch ledgers. "Revoke" means a human's blocking `CHALLENGE`, then an
attested human `ADJUDICATION UPHELD`, as `test_gate_lift_l9_review_family.Revocation` does.

| # | History (how built) | Observed derived state | Misbehaviour | Owner text violated |
|---|---|---|---|---|
| P1 **B1 alone** | `RevokedAloneBuild`: L9e `Pass`, a covering independent `PASS` discharges `REVIEW(X)`, then revoke it | status `REVOKED`, outcome PASS, answer = it; readiness `ANSWERED`; discharge `OPEN`; `REVALIDATE` none; `ADJUDICATE` 0; end none; pending; item route `pending-candidate`, `WAITING`. The stopped premise also shows a fresh bound review refused `OBLIGATION_ANSWERED` and integration `REJECT/OBLIGATION_PREDICATE_UNMET` | stranded | Manual/cat. §10.3 (no stranded obligation; "a passing answer that later stops being current derives `REVALIDATE`"); cat. §10.2 `REVALIDATE` trigger |
| P2 **B1 beside stale** | `RevokedBesideStaleBuild`: L9d drift; R1 stale, `REVALIDATE(R1)` → R2 bound to it discharges; revoke R2 | answer = R1 (`CLEAR`, stale); `ANSWERED`, `OPEN`; `REVALIDATE` none (N3's short-circuit counts the revoked R2: `_qualifies` reads no status); end none; pending | stranded; former `REVALIDATE(R1)` envelope refused `AUTH_ENVELOPE` (Codex) | as P1; I4 ("a context move that stales only the review derives its `REVALIDATE`" for R1) |
| P3 **F1, item** | l9b `UncertaintyDrift`: independent `HARNESS` review bound to `REVIEW(X)`, basis one unrelated unit | admitted; `covers` False, `nonind` False, `qualifies` False, frame-current `T`; answer = it, `CLEAR`; `ANSWERED`, `OPEN`; no `REVALIDATE`; no end; pending; fresh covering review refused `OBLIGATION_ANSWERED` | stranded (nothing is lost, so no loss route can fire) | §10.3; Manual §4.2 "never remove from [the minimum]"; cat. §4.3 `REVIEW` row |
| P4 **F1, principal** | l7f `Ends` / `PrincipalNonQualifyingCurrentReview`: as P3 on a `CONTRACT` candidate (basis `numerics` only) | admitted; `covers` False, `nonind` False, `qualifies` False; `ANSWERED`, `OPEN`; `CONTRACT` `WAITING`, `candidate_end` None; fresh covering refused `OBLIGATION_ANSWERED` | stranded (O1's end needs a lost review) | as P3 |
| P5 **Part, revoked** (new) | L9c `ItemLevelBuild`: `partition_spent`; part 0 submits, a covering review discharges its `REVIEW(X)`, no integration; revoke it | `REVOKED` answer; `ANSWERED`, `OPEN`; no `REVALIDATE`; part end none, pending, route `pending-candidate`; item route `partitioned:<decision>` | stranded, as P1 (the part takes the same `_review_revalidations` path) | as P1 |
| P6 **Part, non-covering** (new) | as P5, the review's basis `plan.work.item` only | admitted, `covers` False; `ANSWERED`, `OPEN`; no `REVALIDATE`; part pending, no end | stranded, as P3 | as P3 |
| P7 **Item-level, revoked PASS** (new) | L9c: both parts integrated; an independent `PASS` of the item-level target (fixture basis **empty**) discharges the item; revoke it | the obligation is derived again (route `item-level-review`), answer = revoked PASS; `ANSWERED`, `OPEN`; no `REVALIDATE`; item `WAITING`, parts both `DISCHARGED` | stranded. NF-2: a second bound PASS on a fixture-issued envelope is admitted (`ACCEPT`, no refusal; obligation not in `binding_index`) and discharges | §10.3; SC-SX-2 (§13.7 silent); Manual §8.3 step 7 (NF-2) |
| P8 **Item-level, revoked NO_PASS naming no part** (new) | L9c: an item-level `NO_PASS` whose finding has no `part` selector. Before: `REFUSED`, route `COORDINATE:item-level-no-part` (the obligation not derived). Then revoke it | the objection gone (`_objections` empty), the `COORDINATE` decision gone; the item-level `REVIEW` derived again, answer = revoked NO_PASS; `ANSWERED`, `OPEN` (no longer `REFUSED`); route `item-level-review` | stranded: adverse closure ended by route 4, no next step | §10.3 adverse closure ("a new target, … reassessment, or … adjudication": none derived); SC-SX-2 |
| P9 **Revoked in-scope NO_PASS, item path** (control) | L9e `Finishing.nopass_in_scope`, then revoke the NO_PASS | before: `REFUSED`, end `4 adverse review`, route `re-dispatch` `READY`. After: end still `4 adverse review` (latched, I1/R48), `REVIEW(X)` no longer derived, item `re-dispatch` `READY` | **not stranded** (the next iteration follows; X's work is not revived, by I1's latch) | — |
| P10 **BLOCKED review** (control, transformation) | L9e: the covering PASS, then a human blocking `CHALLENGE`, never adjudicated | status `BLOCKED`; `ANSWERED`, `OPEN`; `ADJUDICATE` 1; no `REVALIDATE`; pending | **wait kept** (route = `ADJUDICATE(c)`); readiness reads `ANSWERED` and does not name the wait (a presentation gap only) | — |
| P11 **BLOCKED item-level review** (control) | L9c: item-level PASS, then a blocking challenge | `BLOCKED`; `ANSWERED`, `OPEN`; `ADJUDICATE` 1; route `item-level-review` | wait kept | — |
| P12 **Human route after B1** (exit check) | P1, then an authenticated human's **unbound** covering PASS in frame X | admitted; `nonind` False; `REVIEW(X)` `DISCHARGED` (answer still the revoked review) | shows an exit outside derivation, not a derived route: nothing derives or names a human task | §10.3 requires a derived route |

**What `answer` accepts and `_qualifies`/`discharge` reject.** This is the full list from `_qualifies`
(`workflow.py:1462-1478`) and `discharge` (`:1480-1521`):
- An adverse outcome. This is by design: it is `REFUSED` while it stands, and when it stops standing it becomes P8
  (item-level) or P9 (latched, not stranded).
- A non-covering passing review: F1 (P3, P4, P6). This also arises for a human's **unbound** non-covering PASS,
  which answers as "recorded on its target by an authenticated human". Not probed; it follows from `answer`'s second
  clause and the same `OBLIGATION_ANSWERED` refusal.
- A passing review that no longer records the current uncertainty. Admission's template 5 refuses it at admission,
  so it arises only when the cause changes afterwards. SD-227's route applies (stale → `REVALIDATE` for an item, end
  for a principal). It is not a member.
- An unqualified actor. This does not arise for `REVIEW`: `Support.qualified` (`support.py:460-471`) returns True
  for `REVIEW`.
- A non-current one, by S2 status or basis:

  | Cause | Route | Member? |
  |---|---|---|
  | `REVOKED` | none | **member** (P1, P2, P5, P7) |
  | `BLOCKED`, `PROVISIONAL` | the `ADJUDICATE(c)` wait | no |
  | stale basis or context | I4 `REVALIDATE` | no |
  | vetoed | `REFUSED` → end 4 adverse, plus `ADJUDICATE_DISAGREEMENT` | no |
  | superseded | the superseding record is itself an answer candidate | no new member found |
  | `cont` false at a loss boundary | `REQUALIFY` (`s3.py:245`) | not examined |

- At item level, `_qualifies` checks neither coverage nor uncertainty, so the gap there is currency alone (P7, P8).

**Loss of currency after discharge, with no route:**
- `REVOKED`, on every pending path except the principal's (P1, P2, P5), and at item level (P7).
- An item-level review that goes stale with no part moving. Inferred, not probed: fixture item-level reviews carry
  an empty basis (NF-1), and a governing move usually also stales the parts' reviews, which re-dispatch the parts.

**The principal path closes revocation already.** O1's `lost` includes `REVOKED`, so `X` ends "4 review lost". Its
open member is F1 (P4).

---

## 3. Candidate designs

These invariants hold in every design. Each has a control in §3.6.
- (i) An adverse answer closes `REVIEW(X)` and stays `REFUSED` while it stands (§10.3, §10.4, §5.10 (g)).
- (ii) `BLOCKED` and `PROVISIONAL` stay waits on `ADJUDICATE(c)`, with no route around a pending challenge.
- (iii) The independence classification stays fixed at admission (§5.10 (f)).
- (iv) I1's latches revive nothing (P9).
- (v) "Answered" stays monotone (§10.3, I4).

### (A) One predicate for answering and discharging

- **Versions considered:**
  - A1: `answer` requires the whole `_qualifies` (or an adverse outcome).
  - A3: as A1, and `answer` also requires currency or status.
  - **A2: `answer` requires the admission-fixed part of `_qualifies`:** a passing answer must cover `X`'s outputs
    and be independent (already so). An adverse answer needs no coverage (§5.10 (d): it objects by existence).
- **A1 and A3 rejected:**
  - They make "answered" depend on state, through the uncertainty term in A1 and through currency in A3. That
    contradicts §10.3 ("never dispatched again"), I4 ("answered once") and SD-227's settled route.
  - Under A1, a review whose cause changed would make `REVIEW(X)` ready again beside the `REVALIDATE(review)` that
    SD-227 derives: two routes for one loss.
  - A3 re-dispatches `REVIEW(X)` after revocation. The catalogue's stated route for that is `REVALIDATE`, "a separate
    obligation".
- **A2 changes** `Workflow.answer` for `REVIEW` of a transformation: skip a passing answer whose basis does not
  cover. `covers_outputs` is a function of `id(X)` and the record. The one exception is I2's containment, read
  through the frame structure, which a structural change could alter: that needs a check.
- **A2 closes** F1 at P3, P4 and P6. `REVIEW(X)` stays unanswered and dispatchable, and a covering review is
  admitted with no `OBLIGATION_ANSWERED`.
- **A2 does not close** B1 (P1, P2, P5) or item level (P7, P8).
- **A2 keeps** (i) to (v).
- **Real-ledger consequence under F1:** none.
  - `REVIEW` passes `shadow_boundary` by kind (`admission/engine.py:149`, `_BOUNDARY_KINDS = frozenset(_ACCEPTED)`).
  - A transformation-target review needs an `X`, and every candidate and `TASK_RESULT` is refused at the boundary.
    No `REVIEW(X)` is derived on the real ledger.
  - **A2 must be scoped to transformation targets.** Applied globally, it would change `Workflow.answer` for
    `ACCEPT` and subject-triple `REVIEW`. Those are boundary kinds, and `answer` feeds Admission's
    `OBLIGATION_ANSWERED` (`legality.py:363`) and `HUMAN_ATTENTION` `_open` (`workflow.py:232-242`).
- **Tests:** for P3, P4 and P6, after the non-covering review, `REVIEW(X)` reads `READY` with an eligible reviewer.
  The Dispatcher's own issue (not a fixture envelope) issues it. A covering review bound to it is admitted and
  `DISCHARGED`, and the integrating request is `ACCEPT`ed. For the principal: the integration, or `CONTRACT` ready
  again.

### (B) Keep the answer; add the route after loss

**Changes:**

1. The loss predicate of `_review_revalidations` (`workflow.py:1279-1310`), for an item's or a part's pending
   candidate: `judgment_lost ∨ ¬review_records_uncertainty ∨ status1 = REVOKED`.
   - The short-circuit's "another current" must also exclude `REVOKED`.
   - A `BLOCKED` or `PROVISIONAL` qualifying review still counts as present. It keeps the wait and derives no
     `REVALIDATE` of a stale sibling while its challenge is open.
   - This aligns the review path with the general `_revalidations` (`workflow.py:1216-1235`), which already derives
     `REVALIDATE` for a revoked `ACCEPT`/`GATE`/`PLAN_ACCEPT` answer (its test is `current == F`, not superseded,
     not vetoed).
   - It answers SC-SX-1 by reading I4's "context move" list as including revocation.
2. For the item-level `REVIEW`: a route after loss.
   - B-i: `REVALIDATE(item-level review)`, held by a reviewer. This needs §10.2's restriction read to allow it for an
     integrated-result review.
   - B-ii: a re-keyed item-level `REVIEW` after the loss. Its identity carries the lost answer, as SD-54's chain keys
     a decision "on the answer it follows". It is then dispatchable, and its brief carries the challenge and the
     upholding.
   - B-ii also covers the revoked adverse answer (P8), which `REVALIDATE` cannot: `REVALIDATE` is for passing
     judgments. Both need SC-SX-2's owner.

**What B closes and keeps:**
- **Closes** P1, P2, P5, and P7 and P8 with change 2.
- **Does not close** F1 (P3, P4, P6). A non-covering review is current and not lost. Deriving `REVALIDATE` for it
  would stretch §10.2's "no longer current" trigger, so B needs A2 or C beside it.
- **Keeps** (i): adverse answers are untouched and P9's latch stays. It keeps (ii): `BLOCKED` and `PROVISIONAL`
  derive no `REVALIDATE`. It keeps (iii) and (v), since the answer is unchanged.
  - A later successful counter-challenge of the upholding makes the review current again, and its `REVALIDATE` ends
    ("current again", §10.2). Nothing latches.

**Real-ledger consequence:** none for change 1, since there is no pending candidate on the real ledger.
- Change 2 touches only integrated items, and there is no integration on the real ledger.
- SD-234's owed operator check, for an admitted `REVIEW` with an `integrated` target through rejection salvage,
  stays relevant. A salvaged record is never-lost (adverse), so a B-ii keyed on an adverse answer could derive on
  such a record only if it named an item. With no integrations, `owns_target` is False, so nothing derives. This
  needs confirming in that check.

**D4 details for the owner:**
- The `REVALIDATE(revoked review)` brief must carry the challenge and its upholding.
- Whether the revoked review's own judge is eligible (stakeholder question Q3).
- Several stale or revoked reviews each derive one `REVALIDATE`. The first re-review that qualifies ends the others
  ("no longer depended on").

**Tests (Codex's oracle limit):**
- P1, P2, P5: `REVALIDATE(<revoked>)` (and `REVALIDATE(R1)` in P2) is derived and `READY` with an eligible judge.
  The Dispatcher issues it. A re-review bound to it is admitted through signed Admission, `REVIEW(X)` reads
  `DISCHARGED`, and the integrating request is `ACCEPT`ed. The integration entry is the completing route.
- P7, P8: the re-keyed obligation (B-ii) or `REVALIDATE` (B-i) is `READY`. A fresh review is admitted, and the item
  reads `DISCHARGED` (or `REFUSED` → its `COORDINATE` chain for a fresh `NO_PASS`).
- Each test carries a mutant control that restores the current predicate and fails.

### (C) Enforce the review's mechanical minimum at Admission

- **Changes:** a passing `REVIEW` of a transformation or `ITEM` target whose basis lacks §4.3's output `content`
  entries is refused at step 6, or at step 2 by the existing `BASIS_MINIMUM` reading. The test is the same coverage
  `covers_outputs` reads (I2 containment). Adverse reviews are exempt, as §5.10 (d) has them object by existence.
  Admission must also read the same test again at integration if a structural change can flip coverage. That needs
  checking.
- **Closes:** F1 (P3, P4, P6) at its source, for bound and human unbound reviews alike, and **NF-1**.
- **Keeps:** (i) to (v).
- **This is §4.2's reading made explicit:** "An actor can add to the mechanical minimum, never remove from it". The
  open question is whether the owner reads that rule as an Admission refusal (`checks.py:36-37` calls it "a
  reading").
- **Real-ledger consequence:** none. Neither target type can pass step 2 on the real ledger. Scope it away from
  subject-triple `REVIEW` and `ACCEPTANCE`, which do reach the real ledger.
- **Fixture consequence:** L9c's T1 and similar tests that admit empty-basis item-level reviews must carry the
  minimum. That is a test-data correction, not a behaviour regression.
- **Tests:** the non-covering review is refused with the named code. Then the ordinary route completes: `REVIEW(X)`
  is still `READY`, a covering review discharges it, and the integration is `ACCEPT`ed. For item level, the empty
  basis is refused and a covering review discharges.

### (D) A revoked review ends `X` (an iteration route), everywhere

- **Changes:** extend I1's end 4 with "the review on which `REVIEW(X)` rests revoked, with no other current
  qualifying review". This is O1's principal rule applied to items and parts. For item level, the parallel is
  `COORDINATE(plan)` or a part re-dispatch.
- **Closes:** P1, P2 and P5 uniformly. P7 and P8 only through a heavier route.
- **Keeps:** (i) to (v), and it latches like R56's "4 current result revoked".
- **Cost:** it discards a candidate whose review, not whose work, was found wrong. It spends iteration budget, and
  when the budget is spent it goes to `COORDINATE(plan)`. R56's reason ("a re-attestation would bypass the ruling")
  does not carry over, because a fresh review does not bypass a ruling on the old review.
- **Real-ledger consequence:** none. **Tests:** after revocation, the end is latched, the next iteration's task is
  issuable through `would_issue`, and its result is admitted.

### (E) Considered and rejected: re-dispatch `REVIEW(X)` itself after loss

This is A3 by another route. It breaks "answered once". It would also re-dispatch while a `BLOCKED` answer waits,
unless it duplicated (ii)'s exception.

### 3.6 Controls every design's tests must keep

- A standing in-scope `NO_PASS` stays `REFUSED` and ends `X` (P9's "before" state).
- After revocation of a `NO_PASS`, P9's latch stays.
- `BLOCKED` (P10, P11): `ADJUDICATE(c)` is derived and no `REVALIDATE` is derived. `REVIEW(X)` is not re-dispatched.
  A `DISMISSED` adjudication then makes the review current and `DISCHARGED`.
- `PROVISIONAL` under an override whose scope lists `REVIEW`: `DISCHARGED_PROVISIONAL`; without the kind, `OPEN`
  with the `ADJUDICATE` wait. Not probed here.
- A non-independent review still does not answer, and its classification does not change after admission.
- The real-ledger entry policy (`shadow_boundary`) still refuses candidates and `TASK_RESULT`s.

---

## 4. Recommendation, and the stakeholder's questions

**Recommendation: (C) + (A2) + (B), with (B)'s item-level half as B-ii.**

- (C) closes F1 and NF-1 where the owner text places the duty: the record's basis.
- (A2) is defence in depth for any record admitted before (C): fixture ledgers and human unbound reviews. It is
  scoped to transformation targets, and it gives "one predicate" its sound meaning: answer and discharge share
  admission-fixed eligibility, and currency stays discharge's alone.
- (B) gives the route after loss, using the existing `REVALIDATE` that catalogue §10.3 and §4.1 name. It also aligns
  the review path with the general `_revalidations`, which already handles a revoked acceptance.
- B-ii handles the item-level revoked passing and adverse answers. `REVALIDATE` cannot handle the adverse one.
- Fix NF-2 at L9c: put the item-level `REVIEW` in the binding index, or give step 7 its own lookup.
- **(D) is the conservative fallback** if the stakeholder prefers no new route.

The one-predicate proposal alone (A1 or A2) does not close the family, as Codex said. A3 contradicts accepted text.

**Questions only the stakeholder can answer:**
1. **SC-SX-1.** May a revoked review of a pending candidate derive `REVALIDATE(review)` (option B)? This reads
   catalogue §10.4's pending-candidate route, and I4's "context move", as covering revocation. Or does revocation
   end `X` (option D), as it already does for a principal's candidate?
2. **SC-SX-2.** After an item-level review loses currency (revocation, or staleness with no part moved), or after an
   adverse item-level answer's objection ends, which route applies?
   - B-ii: a fresh item-level review, re-keyed on the lost answer.
   - B-i: `REVALIDATE` of an integrated-result review, a reading of §10.2's restriction and SD-40.
   - `COORDINATE(plan)` to the principal.
3. **F1 and NF-1.** Is Manual §4.2's "never remove from [the minimum]" to be enforced as an Admission refusal of a
   passing transformation or item-level review that lacks its §4.3 output `content` entries (option C)? Or does the
   minimum stay a derivation-side test only (A2 alone), leaving the item-level discharge at NF-1's state until
   another owner decides?
4. **NF-1 before L9c integrates.** Should L9c's integration wait for (C), or for an item-level `covers_outputs` term
   in `_composite_predicate`? Or is L9c integrated with NF-1 disclosed as an open defect? This is the author's
   recommendation to surface: it is high consequence, because a passing item-level review with no content entries
   discharges the whole item and can never go stale.
5. **The judge after revocation (D4 under B, for confirmation).** Is a revoked review's own judge excluded from its
   `REVALIDATE`? The recommendation is yes, and that the brief carries the challenge and its upholding.

---

## 5. What I could not examine

- **`PROVISIONAL`, under a `RISK_OVERRIDE` with and without `REVIEW` in scope.** Not probed; reasoned from
  `Support.base` and `discharge`.
- **Counter-challenge.** A counter-challenge that un-revokes the review was not probed.
- **`LEDGER_LOSS`.** `cont` false and `REQUALIFY` were not probed.
- **Supersession.** A revoked review's supersession, by its author or the owner, and a human's unbound
  **non-covering** PASS were not probed.
- **Item level, further cases:**
  - a stale item-level review whose basis carries real content, with no part moved;
  - a revoked item-level `NO_PASS` that names a part. Inferred to strand like P8 once the part's predicate returns
    to `T`; not built.
- **Rebase frames (`X'`) and their reviews.**
- **`JOINT_INVARIANT` and `HIGH_CONSEQUENCE`.** Not built (SD-235).
- **Real ledger.** No real ledger was read (F1). The real-ledger claims rest on `shadow_boundary` and
  `_BOUNDARY_KINDS` code reading, not on the ledger's contents. SD-234's operator check stays owed.
- **Exhaustive search.** No exhaustive search of other obligation kinds (`ACCEPT`, `GATE`, `PLAN_ACCEPT`,
  `SPEC_REVIEW`) for analogous answer and discharge gaps. Only the observation that `_revalidations` already covers
  revocation for `ACCEPT`/`GATE`/`PLAN_ACCEPT`, which is a code reading and was not probed.
- **Mutation qualification.** No candidate design was implemented or mutation-qualified. The tests in §3 are
  specifications, not evidence.
- **Correlation.** The probes share their fixtures and governing prose with the code under study, so they confirm
  behaviour on those fixtures only. P2 printed twice per run because a fixture test ran twice; the two outputs had
  the same shape and different record identities, and this does not affect the reading.
