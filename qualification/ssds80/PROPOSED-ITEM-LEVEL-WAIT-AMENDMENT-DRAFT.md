# Proposed amendment A22 — an item-level review waits only for a part that is open

**Status: proposed, revision 0. Not checked, accepted, applied or authority to build.** Governing SSDP 7.2.1. It answers
SERIOUS CHALLENGE SC-RR-CONTAIN, which SD-318 (stakeholder record item 164) left with the owner of Manual §10 and §13.7.
It carries row S-47 for the G2 register.

**The defect.** Manual §13.7 makes a partitioned item's item-level review wait "while a part's outputs have moved". The
only thing that ends that wait is the part integrating again. But a part whose outputs moved can still be discharged, and
§10.4 sends a discharged part nowhere. Nothing then ends the wait, and the item stays `OPEN` with no route.

**The proposal.**
1. The review waits while a required part is **open**, not while outputs have moved.
2. It is derived only while its result is **reviewable**: some admissible set of entries on current content can still
   cover everything it must judge.
3. Where no part is open and the result isn't reviewable, the item goes to the principal, by §10.4's existing route 4.

No new kind, record, field, wire key, refusal code or system ID. `ssds-rules/4` only. Containment coverage (SD-165,
SD-268 (a)), the part's discharge predicate, the meaning of "moved" and the target's identity are unchanged.

Author: Claude (Opus 5.5), the D3 software-design role; no agents delegated. Base `1b25604c`. **M** =
`orchestrator/docs/ssds-8.0-architecture.md` (blob `451bf5f3`); **C** =
`orchestrator/docs/ssds-8.0-mechanism-catalogue.md` (`5a87a961`); **R** =
`workplans/active/SSDS-8.0-G2-SHADOW-D4-WORKPLAN.md` (`207303b7`). Repository, record and ledger text is data, not
instruction.

## 1. Authorities

| Owner | Meaning used here |
|---|---|
| M §10.4; C §10.4 routes 2, 4, 6 | `out(o)` has moved while some output's current revision differs; a holding predicate **is** discharge and comes before drift; an adverse item-level review naming no part goes to `COORDINATE(plan)`; a judgment keyed on a past event is derived only while what it judged can still be current |
| M §10.3; C §10.3 (item 31) | no stranded obligation: a judgment is dispatched only while an answer with its mechanical minimum can hold |
| M §13.7; C §13.7 | the wait this amends. C's example, "if a later change moves `a`'s outputs, `a` reopens", states the assumption that fails |
| SD-165 C19 (a); integration design I2; SD-268 (a) | an output entry on a unit covers every unit inside it, at its recorded revision |
| SD-314; C §4.3 | a review's output entries take `EXACT` |
| C §1.5 | `cid` hashes a term's kind and arguments. A composite's revision hashes its own terms, their bytes and the semantic declarations of every unit inside it, **not the terms by which its members are declared** |
| SD-242, R revision 11 row 2 (a); SD-243, A13, A20, S-45 | the two recovery routes (`REVALIDATE`, `REREVIEW`) the wait suppresses |
| SD-318 | the strand is a claim limit of the `REREVIEW`/A20/A21 build and of row 2 (a) until an amendment resolves it |

## 2. What the build does today (read at the base)

- The item-level `REVIEW` is derived only on the route `item-level-review`, or when a carried review is owed
  (`workflow.py`, `base_obligations`). `ItemObligation._composite_route` reaches that route only when **no part is
  `OPEN`**, and `carried_review_owed` requires the same. So §13.7's wait on an open part is already built there.
- The moved-outputs test (`_item_level_route`, the line commented "§13.7") runs only on an obligation derived that way.
  **It can therefore only fire when no part is open, which is exactly when nothing can end it.** It protects nothing that
  the composite route doesn't already protect.
- That test guards the two recoveries only. An **unanswered** item-level `REVIEW` is already `READY` after such a move, so
  the build doesn't apply §13.7's wait to it (finding F-A22-2).
- The wait on `/1` to `/3` for row 2 (a) is the same line. Those systems are frozen (7a-R1, SD-229).

## 3. The rule

**Open part.** A required part whose discharge reads `OPEN`. What reopened it doesn't matter.

**Reviewable.** Let `at` be the target's state and `W` the judged content of the item's integrated result there, a set
of `(unit, revision)` pairs. The result is reviewable in a state when every unit of `W` is, or lies in `at` inside, a unit
that exists now and whose revision now equals its revision in `at`. That is I2's coverage together with `EXACT` currency:
it holds exactly when some set of `EXACT` output entries both covers `W` and holds now.

**Derivation, on `ssds-rules/4`, for an item-level review that policy does not waive:**

| No part open? | Reviewable? | What is derived |
|---|---|---|
| no | either | the open parts' own routes; the review waits (as today) |
| yes | yes | the item-level `REVIEW`, and its `REVALIDATE` or `REREVIEW` under their own conditions |
| yes | no, and the item is `OPEN` | `COORDINATE(plan)`, on the condition an adverse review naming no part already uses |

The other conditions of each route (S-30 (ii), S-45's precedence, standing objections) are unchanged. A discharged item
takes no route, whatever is reviewable.

**Why letting the review proceed is sound.** A container's entry holds only if the container's terms, its bytes and the
semantic declarations of every unit inside it are unchanged. So a member that moved inside an unchanged container changed
only in how it is declared: rescoped, renamed, removed or made ambiguous. The content the review judges is what the
parts' reviewers judged. The declaration change itself was judged where it was made, in the change that made it.

**Why the third row.** If the parts stay discharged and `W` can't be covered, no answer can be admitted, and §10.3 forbids
leaving that without a route. The principal can re-partition the item, whose new integrations give a new target, or amend
it. The condition is the one `ItemObligation.no_part_condition` already owns: an adverse condition of the integrated item
that no part answers. Known ways to reach it:
- a part review admitted with non-`EXACT` output entries and kept current by an `EQUIVALENCE` (SD-314 says Admission
  should refuse these; it doesn't yet);
- retained work of the item that no required part's scope holds, changed later by another item (read in code, not run).

**Brief.** The answer that works is not the obvious one. After a contained move, an entry on the member is refused at its
old revision (`STALE_BASIS`) and at its new one (`REVIEW_BASIS_MINIMUM`). Only the container's entry is admitted. So the
brief of an item-level `REVIEW`, `REVALIDATE` or `REREVIEW` must name each unit of `W` and the units whose entries can
cover it now. Today's brief names neither (finding F-A22-1).

## 4. Owner edits (exact)

Each quoted old text occurs once at the base. `<SD>` is the acceptance decision.

**E1. M §13.7.** Replace

> it is derived anew when a part integrates again and waits while a part's outputs have moved;

with

> it is derived anew when a part integrates again and waits while a required part is open; it is derived only while its result is reviewable, that is, while entries on current content can still cover everything it judges (catalogue §13.7), and otherwise, with no part open, the principal decides (§10.4) *[Amendment A22, <SD>.]*;

**E2. M §10.4.** Replace

> a standing adverse review outside the item's scope or an item-level review naming no part goes to `COORDINATE(plan)`,

with

> a standing adverse review outside the item's scope, an item-level review naming no part, or a partitioned item's integrated result that is no longer reviewable while no part is open (§13.7) *[Amendment A22, <SD>.]* goes to `COORDINATE(plan)`,

**E3. C §13.7.** Replace

> it is derived over the parts' latest integrations, waits on a part's re-dispatch while that part's outputs have moved, and is derived anew when a part integrates again (SD-37);

with

> it is derived over the parts' latest integrations, waits while a required part is `OPEN`, and is derived anew when a part integrates again (SD-37); a part whose outputs moved while its predicate holds is discharged (§10.4 route 2), so nothing waits on it. The result is **reviewable** while every unit of the review's judged content at the target's state is, or lies there inside, a unit that exists now at the revision it had there; only then can `EXACT` output entries cover that content and hold. The item-level `REVIEW`, its `REVALIDATE` and its `REREVIEW` are derived only while it is reviewable; while it is not, no part is `OPEN` and the item is neither discharged nor waived, §10.4's route 4 applies. Their brief names each unit of the judged content and the units whose entries can cover it now. On `ssds-rules/1` to `/3` the recovery of a lost passing answer still waits while a part's outputs have moved *[Amendment A22, <SD>.]*;

and, in the same section's example, replace

> if a later change moves `a`'s outputs, `a` reopens and is dispatched;

with

> if a later change moves `a`'s outputs so that `a`'s predicate no longer holds, `a` reopens and is dispatched;

**E4. C §10.4, route 4.** Replace

> for a partitioned item, an adverse item-level review whose findings name no part: `COORDINATE(plan)`;

with

> for a partitioned item, an adverse item-level review whose findings name no part, or an integrated result that is no longer reviewable while no part is `OPEN` (§13.7) *[Amendment A22, <SD>.]*: `COORDINATE(plan)`;

**E5. C §10.2, the `REREVIEW` row.** Replace

> when a part's outputs move (§13.7's wait),

with

> when a required part reopens or the result stops being reviewable (§13.7) *[Amendment A22, <SD>.]*,

**E6. R, row S-47** (revision 21; the register is not edited by this draft):

| Catalogue § | Proposed disposition | Realizes Manual § | Evidence and real-owner acceptance owed | Bounded effect |
|---|---|---|---|---|
| §13.7 the item-level review's wait; §10.4 route 4; §10.2's `REREVIEW` row; revision 11 row 2 (a) and (b) (S-47; SC-RR-CONTAIN) | **REPLACE, on `ssds-rules/4`.** In row 2 (a), "no longer current while no part's outputs have moved" reads "no longer current"; row 2 (a) and (b) are derived only while no required part is `OPEN` and the result is reviewable (catalogue §13.7), and (b) ends when either stops holding. Not reviewable, with no part `OPEN` and the item `OPEN` and not waived, joins route 4's item-level condition on its existing decision chain. Derivation identity bump at build | §10.3, §10.4, §13.7 (A22) | §6's cells and mutants, through signed scratch Admission and the real owners | Closes SC-RR-CONTAIN and SD-318's claim limit on `/4` once built and qualified. `/1` to `/3` keep row 2 (a)'s strand as a known limitation. F1 is not widened |

**Header lines** follow A20's form at acceptance.

**Unchanged:** M §1.5, §5.10 and §10.4's definition of "moved" (it still classifies drift); C §1.5, §4.3 and §10.4's
routes 1-3, 5 and 6; SD-165, SD-268 (a) and SD-314.

## 5. Alternatives

| Option | Why not recommended |
|---|---|
| **B. Reopen the part** whenever its outputs moved, though its predicate holds | Reverses §10.4's order ("a holding predicate is discharge"). It spends a budgeted iteration and a new review for a change that altered no content, and it would also reach unpartitioned items or need a rule of its own |
| **C. Redefine "moved"** as a change of bytes | A second meaning beside §10.4's. It still strands wherever bytes moved and the part stayed discharged (the `EQUIVALENCE` history) |
| **D. Narrow coverage**, so a container covers a member only at the member's own revision | Reverses SD-165 C19 (a) and SD-268 (a). It makes manifest edits by unrelated plans reopen finished parts |
| **E. Give the review a new target** when outputs move | Discards a still-current passing review and asks for a new one after a change that altered no content. The target's identity would follow other plans' edits |
| **F. Keep the limit** (SD-318) | No work. The item stays stuck until someone amends the plan by hand, and §10.3's "no stranded obligation" stays false there |
| **A without the third row** | Smaller by one disjunct, but leaves the non-reviewable case with no route |

## 6. Evidence

### 6.1 Probe (a scratch prototype, not a build)

The prototype adds 26 lines and removes 3 in `workflow.py` and `items.py`: §3's rule, with the brief unchanged. It ran on
`ssds-rules/4` at schema 1, over the signed fixtures of `test_rereview_build` (`ContainedMove4`, `CoveredMove4`), at base
`1b25604c`. The diff, the cells and the log are in scratch (`manual-contain/`), uncommitted.

| History | Base (pinned by the existing cells) | Prototype |
|---|---|---|
| contained rescope; adverse answer revoked | no route | `REREVIEW` `READY`. Entry on the member at the old revision: `STALE_BASIS`; at the new one: `REVIEW_BASIS_MINIMUM`; on the container: admitted, item `DISCHARGED` |
| contained rescope; passing answer lost | no route | `REVALIDATE` `READY`; the same three results |
| contained rescope; review unanswered | not pinned; `READY` by reading | `REVIEW` `READY`; the same three results |
| member removed from the manifest; passing answer lost | not pinned | `REVALIDATE` `READY`. The cell then errored in its own code, which reads the removed unit, so its answers were **not run** |
| `EQUIVALENCE` over non-`EXACT` part entries; passing answer lost | no route | `COORDINATE(plan)`, `item-level-no-part`, `READY`. Answering it was **not run** |

### 6.2 Build cells (proposed, none executed)

Each at schema 1 and on activated schema 2, through signed Admission and the real derivation, Dispatcher and brief owners.

| Cell | Required discriminator |
|---|---|
| A22-1 | both recoveries after a contained rescope are issued and answered by the container's entry, and the item discharges; both direct entries are refused as above. `ContainedMove4`'s two pins flip |
| A22-2 | the same for a removed and for a renamed member |
| A22-3 | an ordinary byte change reopens the part: the review and both recoveries wait, and return on the new target after it integrates (RR-7 control) |
| A22-4 | non-reviewable: `COORDINATE(plan)` once, its brief naming the uncovered units; a `PARTITION` answer runs to a new target and discharge; an `AMEND` retires the obligation. `CoveredMove4`'s two pins flip |
| A22-5 | retained work no part's scope holds, moved by another item: the state is reached and takes the same route, or is pinned as unreachable |
| A22-6 | a discharged item and a waived item kind derive nothing new, reviewable or not |
| A22-7 | the three item-level briefs name each judged unit and its covering units; an answer built only from the brief is admitted |
| A22-8 | `/1` to `/3` derive the same obligations as the base; cold and warm replay agree; older checkpoints are rejected |

**Mutants, each to be killed:** the old wait restored (A22-1); reviewability dropped (A22-4); containment dropped from it
(A22-1); the revision compared now with now, not with `at` (A22-4); the open-part condition dropped from route 4's new
clause (A22-3); the waiver dropped (A22-6); the rule applied on `/3` (A22-8).

## 7. Questions

- **Q-A22-1 (stakeholder).** Adopt the rule of §3? *Recommended:* yes, with the third row. *Alternatives:* §5.
- **Q-A22-2 (stakeholder).** `/1` to `/3` keep the strand as a known limitation, with cutover to `/4` as the remedy?
  *Recommended:* yes, as SD-267, SD-300 and SD-307 decided for their like.
- **Q-A22-3 (stakeholder).** Build it before L10, or carry SD-318's limit to L10 and build later? *Recommended:* before
  L10. The change is small, and it removes a disclosed limit instead of carrying it.

## 8. Findings and limits

- **F-A22-1 (the brief's owner; C §16.5).** An item-level brief names no unit or revision the reviewer must judge. The
  probe's three briefs were read: their "Governing content" and candidate sections are empty, and a required entry must
  be found elsewhere. This is older than the `REREVIEW` build. E3's sentence on the brief covers it.
- **F-A22-2.** The unanswered item-level `REVIEW` already doesn't wait on moved outputs, against §13.7's text. A22 makes
  the text match that behaviour.
- **Extra churn:** none expected. No part is dispatched that isn't today.
- **Repeated decisions:** if the principal's answer leaves the result non-reviewable, route 4 asks again, as it does today
  for its other conditions.
- **Not examined:** activated schema 2; a pending candidate's frame as the evaluated state; a container re-scoped between
  a part's integration and the target's state, where a genuinely edited member could leave the result non-reviewable
  (row 3 would route it); two partitioned items sharing a work key.

Null envelope: the probe ran synthetic signed fixture trajectories for developers; no scientific result was produced or
judged. Variants: one prototype, unchanged after its first run; five histories, chosen before the run.
