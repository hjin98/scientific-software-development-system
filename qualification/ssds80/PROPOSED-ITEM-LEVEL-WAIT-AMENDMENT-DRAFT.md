# Proposed amendment A22 — an item-level review waits only for a part that is open

**Accepted as amendment A22 (SD-325 to SD-328, record item 168 and its follow-up), with G2 register revision 21's S-47.** E1–E10 were applied to the Manual and catalogue. The follow-up resolves the Step 1 text findings by preserving the old-target route-4 behavior and the shared decision chain. The build and qualification are owed. SC-RR-CONTAIN closure remains provisional pending SC-COVER-1.

**Status: accepted, revision 5 with the item 168 follow-up.** Governing SSDP 7.2.1.

**Revision 1** repairs the same-family check of revision 0 (`A22-CHECK-4A0A6B98-CLAUDE.md`, NO-PASS; the core rule stood):
B1, the new condition joins the catalogue's two closed lists (E6, E7), and the waiver and the `/4` limit are stated where they
bind; B2, two histories the rationale left out are stated (§3); B3, the carried review is covered (§3, S-47, §6). Notes N1
to N6 are applied.

**Revision 2** repairs the recheck of revision 1 (`A22-RECHECK-5178E2B9-CLAUDE.md`, NO-PASS on one blocker). R1-B1: "inside"
now says what it means for a unit the work deleted (§3, E3, F-A22-3, cell A22-12; all withdrawn in
revision 3). Its notes N1 to N4 are applied, and Q-A22-1
states the costs in full. The blocker's repair is the recheck's own wording; no further same-family check was made.

**Revision 3** repairs Codex's review of revision 2 (`A22-REVIEW-BABA1298-CODEX.md`, NO-PASS, three blockers; the core rule
stood). B1: revisions 1 and 2 had begun to redefine what an entry covers, a rule Admission and discharge also read and
another owner holds. A22 now uses that owner's reading unchanged, and the older defect leaves this draft as
SC-COVER-1 (§8). B2: the re-partition this route relies on is now stated in both owners (E9, E10). B3: the Manual
delegates the rule to the catalogue, so the two can't differ (E1).

**Revision 4** repairs the recheck of revision 3 (`A22-RECHECK-0672C816-CLAUDE.md`, NO-PASS, two blockers in the supporting
edits; §3's rule stood). R3-B1: E9 and E10 state the split rule as built, by what the decision is on. R3-B2: E8 no longer keeps
a list that register §4.3's row (SD-46) replaced, and E3 corrects the same phrase in catalogue §13.7. Notes N1 to N5 are applied.

**Revision 5** repairs Codex's recheck of revision 4 (`A22-RECHECK-B4BBA369-CODEX.md`, NO-PASS on text; it found §3's rule and the
split of SC-COVER-1 sound). The claim that A22 closes SC-RR-CONTAIN is now conditional on SC-COVER-1 (§7, S-47). E9 and E10
replace the older lint clauses instead of qualifying them. E8 also replaces the old judged-scope clause. These are Codex's own
minimal repairs, and no review has read them since.

It answers
SERIOUS CHALLENGE SC-RR-CONTAIN, which SD-318 (stakeholder record item 164) left with the owner of Manual §10 and §13.7.
It carries row S-47 for the G2 register.

**The defect.** Manual §13.7 makes a partitioned item's item-level review wait "while a part's outputs have moved". The
only thing that ends that wait is the part integrating again. But a part whose outputs moved can still be discharged, and
§10.4 sends a discharged part nowhere. No derived route then ends the wait, and the item stays `OPEN`. Only an unrelated later
change can free it: a revert, or one that reopens a part for another cause.

**The proposal.**
1. The review waits while a required part is **open**, not while outputs have moved.
2. It is derived only while its result is **reviewable**: some admissible set of entries on current content can still
   cover everything it must judge. The reviewer's brief names that content and the entries that can cover it. This brief duty
   applies to **every** item-level review, not only after a move.
3. Where no part is open and the result isn't reviewable, the item goes to the principal, by §10.4's existing route 4.

No new kind, record, field, wire key, refusal code or system ID. `ssds-rules/4` only. Containment coverage (SD-165,
SD-268 (a)), the part's discharge predicate, the meaning of "moved" and
the target's identity are unchanged.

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
  **It can therefore only fire when no part is open, when no route of a part can end it.** The waiting §13.7 intends, for a
  part to integrate again, is already done by the composite route. What the test adds is to hold the recoveries back after a
  move that left every part discharged, and it does that only by stranding the item.
- That test guards the two recoveries only. An **unanswered** item-level `REVIEW` is already `READY` after such a move, so
  the build doesn't apply §13.7's wait to it (finding F-A22-2).
- The wait on `/1` to `/3` for row 2 (a) is the same line. Those systems are frozen (7a-R1, SD-229).

## 3. The rule

**Open part.** A required part whose discharge reads `OPEN`. What reopened it doesn't matter.

**Reviewable.** Let `at` be the target's state and `W` the judged content of the item's integrated result there, a set
of `(unit, revision)` pairs. The result is reviewable in a state when entries on units that exist now, at a revision that
they had in `at` and still have, cover `W`. "Cover" is the one coverage rule that Admission's review minimum and discharge
already read (I2, SD-244, SD-268 (a)), in `at`. **A22 neither restates nor changes that rule**, and the build must call its
owner, not copy it. So the result is reviewable exactly when some set of `EXACT` output entries would pass Admission's
minimum and hold now. An adverse review needs no such basis (SD-244), so "reviewable" is about passing answers.

**Derivation, on `ssds-rules/4`, for an item-level review that policy does not waive:**

| No part open? | Reviewable? | What is derived |
|---|---|---|
| no | either | the open parts' own routes; the review waits (as today) |
| yes | yes | the item-level `REVIEW`, and its `REVALIDATE` or `REREVIEW` under their own conditions |
| yes | no, and the item is `OPEN` | `COORDINATE(plan)`, on the condition an adverse review naming no part already uses. Its brief names the units that can't be covered |

**The carried review.** A review carrying an objection that names no part is derived beside that objection's decision
(`carried_review_owed`). It follows the same rule: it is derived only while the result is reviewable. Otherwise the decision
already open is the item's route.

The other conditions of each route (S-30 (ii), S-45's precedence, standing objections) are unchanged. A discharged item
takes no route, whatever is reviewable. When the standing adverse answer takes the item to route 4, the old item-level
`REVIEW` reads `REFUSED` on query and is absent from the derived set. The item's route 4 and any disagreement obligation
carry the standing objection. The item 168 follow-up reconciles Manual §10.4 and catalogue §§10.4 and 13.7 with this
existing behavior (`test_rereview_slice0_probe`).

**Why letting the review proceed is sound.** A container's entry holds only if the container's terms, its bytes and the
semantic declarations of every unit inside it are unchanged. So a member that moved inside an unchanged container changed
only in how it is delimited: rescoped, renamed, removed, made ambiguous, or its anchor lines moved. The content the review
judges is what the parts' reviewers judged. The change that delimited it anew was judged where it was made.

**Where more than that can have changed.**
- **An output outside every unit (probed by the check).** A part may also write unowned content. That content is in `out(o)`
  (as `ssds.unclassified`) but not in `W` unless the write scope names `ssds.unclassified`, and Admission accepts the part's review without an entry on it. If its bytes
  change later, the part stays discharged as today, and under A22 the recovery proceeds. The old test stopped it there, by
  stranding the item. A22 takes nothing from the review, since `W` doesn't hold that content and an unanswered review already
  proceeds. It does mean that a real byte change the review never covered no longer holds the item.
- **A container that doesn't fully resolve (source reading; not run through Admission).** Its revision can stay the same while
  a member's bytes change. That is a defect of the coverage rule, older than A22 (SC-COVER-1, §8). It could already let a
  part stay discharged and an unanswered item-level review proceed. A22 extends its reach to the two recoveries and to
  route 4's decision, and says so in Q-A22-1.

**Why the third row.** If the parts stay discharged and `W` can't be covered, no passing answer can be admitted, and §10.3
forbids leaving that without a route. The principal can re-partition the item, whose new integrations give a new target, or
amend it. The re-partition exit is narrow. Every old part is discharged, so every one stays required. The check ran three
cases on the `EQUIVALENCE` history:
- new parts that change nothing, the first reviewed by an attested human, who also answered the new item-level review: the item
  reached `DISCHARGED`;
- the same, reviewed by an agent: integration was not due, its `review` condition unmet. The check's reading, not
  observed, is that the absorbed content's author is unknown;
- a new part that edits the file: the **old** part reopened with its budget spent, and the item took that part's
  `COORDINATE(plan)`.

Both owners' text reads a later split as one of undischarged obligations only, and here there are none. The build, on every
rules system, reads it by what the decision is on: a split of the whole item covers the whole obligation set, whether or not
a part is open, and a split of one part covers that part's (`_valid_partition`, `partition_violations`; the Phase E plan's
reading E32). E9 and E10 state that reading.

The condition is the one `ItemObligation.no_part_condition` already owns: an adverse condition of the integrated item
that no part answers. Known ways to reach it:
- a part review admitted with non-`EXACT` output entries and kept current by an `EQUIVALENCE` (SD-314 says Admission
  should refuse these; it doesn't yet);
- retained work of the item that no required part's scope holds, changed later by another item (read in code, not run).

**Brief.** The answer that works is not the obvious one. After a contained move, an entry on the member is refused at its
old revision (`STALE_BASIS`) and at its new one (`REVIEW_BASIS_MINIMUM`). Only the container's entry is admitted. So the
brief of an item-level `REVIEW`, `REVALIDATE` or `REREVIEW` must name each unit of `W` and the units whose entries can
cover it now. Today's briefs don't (finding F-A22-1).

## 4. Owner edits (exact)

Each quoted old text occurs once at the base. `<SD>` is the acceptance decision. E3 is the one owner of the rule, its waiver, its
`REFUSED` case and its `/4` limit; the others point to it.

**E1. M §13.7.** Replace

> it is derived anew when a part integrates again and waits while a part's outputs have moved;

with

> it is derived anew when a part integrates again; on `ssds-rules/4` it waits while a required part is open; when else it waits, when its result can no longer be reviewed, what is then derived instead, and the rules systems each reading binds are catalogue §13.7's *[Amendment A22, <SD>.]*;

**E2. M §10.4.** Replace

> a standing adverse review outside the item's scope or an item-level review naming no part goes to `COORDINATE(plan)`,

with

> a standing adverse review outside the item's scope, an item-level review naming no part, or a partitioned item's integrated result that is no longer reviewable, as §13.7 conditions it *[Amendment A22, <SD>.]*, goes to `COORDINATE(plan)`,

**E3. C §13.7.** Replace

> it is derived over the parts' latest integrations, waits on a part's re-dispatch while that part's outputs have moved, and is derived anew when a part integrates again (SD-37);

with

> it is derived over the parts' latest integrations, waits while a required part is `OPEN`, and is derived anew when a part integrates again (SD-37); a part whose outputs moved while its predicate holds is discharged (§10.4 route 2), so nothing waits on it. The result is **reviewable** while entries on units that exist now, at a revision they had at the target's state and still have, cover the review's judged content there, read by the coverage rule of the review's mechanical minimum (§4.3) and no other; only then can `EXACT` output entries meet that minimum and hold. The item-level `REVIEW`, one carrying an earlier objection included, its `REVALIDATE` and its `REREVIEW` are derived only while it is reviewable (when a standing adverse answer takes the item to route 4, querying its old `REVIEW` reads `REFUSED` while the old obligation is absent from the derived set, §10.4). While it is not, no required part is `OPEN`, the item is not discharged and policy does not waive the review, §10.4's route 4 applies, and that decision's brief names the units that cannot be covered. The brief of every item-level `REVIEW`, `REVALIDATE` and `REREVIEW` names each unit of the judged content and the units whose entries can cover it now. All of this paragraph's rule on open parts and reviewability binds on `ssds-rules/4`; on `ssds-rules/1` to `/3` nothing changes, and the recovery of a lost passing answer still waits while a part's outputs have moved *[Amendment A22, <SD>.]*;

in the sentence before it, replace

> its output `content` entries naming the parts' latest integrated outputs,

with

> its output `content` entries covering its judged content (§4.3),

and, in the same section's example, replace

> if a later change moves `a`'s outputs, `a` reopens and is dispatched;

with

> if a later change moves `a`'s outputs so that `a`'s predicate no longer holds, `a` reopens and is dispatched;

**E4. C §10.4, route 4.** Replace

> for a partitioned item, an adverse item-level review whose findings name no part: `COORDINATE(plan)`;

with

> for a partitioned item, an adverse item-level review whose findings name no part, or an integrated result that is no longer reviewable, under §13.7's conditions and system limit *[Amendment A22, <SD>.]*: `COORDINATE(plan)`;

**E5. C §10.2, the `REREVIEW` row.** Replace

> when a part's outputs move (§13.7's wait),

with

> when a required part reopens or the result stops being reviewable (§13.7) *[Amendment A22, <SD>.]*,

**E6. C §10.2, the `COORDINATE(plan)` row.** Replace

> a spent budget, an out-of-scope NO-PASS finding or a `DISCREPANCY`, an adverse item-level review naming no part),

with

> a spent budget, an out-of-scope NO-PASS finding or a `DISCREPANCY`, an adverse item-level review naming no part, an integrated result no longer reviewable (§13.7) *[Amendment A22, <SD>.]*),

The item 168 follow-up clarifies in §10.2 that the two item-level reasons share the existing chain and its three-answer limit.

**E7. C §15.5.** Replace

> a spent budget, an out-of-scope NO-PASS, a `DISCREPANCY`, an adverse item-level review naming no part),

with

> a spent budget, an out-of-scope NO-PASS, a `DISCREPANCY`, an adverse item-level review naming no part, an integrated result no longer reviewable (§13.7) *[Amendment A22, <SD>.]*),

so its decision allows `AMEND`, `PARTITION` and `ESCALATE`.

**E8. C §4.3, the `REVIEW`, `CONFORMANCE` row.** Replace

> for an item-level review of a partitioned item (§13.7), output `content` on every unit the parts' latest integrated enactments changed;

with

> for an item-level review of a partitioned item (§13.7), output `content` covering every unit of its judged content `W` (Manual §5.10 (b)), retained work included, coverage being read as integration design I2 and SD-268 (a) state it; Admission refuses a passing review that lacks it, and an adverse one is exempt (SD-244);

and, in the same row, replace

> the output entries and these retained-unit entries carry its judged scope `J`, the other entries of this row do not;

with

> what the judgment judged, and the authors its independence is measured over, are read from `W` (Manual §5.10 (b), (f)), never from the entries, so a covering entry on a container widens neither;

This records what is already accepted: register §4.3's row (SD-46) put `W` in place of this list and of `J`, and SD-244 made it a refusal.
The catalogue's other text on `J` (§5.10) is still governed by the register's own rows and isn't edited here.

**E9. M §13.7.** Two replacements. Replace

> the parts' obligation sets partition the item's (for a re-partition, its undischarged ones),

with

> the parts' obligation sets partition the item's (for a later partition, the set catalogue §13.7 states) *[Amendment A22, <SD>.]*,

and replace

> A later partition supersedes an earlier one only for undischarged obligations; discharged part obligations stay required.

with

> A later partition of the whole item replaces only the parts then undischarged, and one of a single part replaces only that part; discharged part obligations stay required *[Amendment A22, <SD>.]*.

**E10. C §13.7.** Three replacements; the second states the rule. Replace

> their obligation sets partition the item's obligations exactly (for a re-partition, its undischarged obligations);

with

> their obligation sets partition the item's obligations exactly (for a later partition, the set its lint reads, below);

and replace

> Lint checks all three, a re-partition against the item's obligations undischarged at its admission;

with

> Lint checks all three. A later `PARTITION` is linted by what its decision is on: one on the item as a whole against the item's whole obligation set, whether or not a part is open, and one on a single part against that part's obligations, replacing only that part (reading E32) *[Amendment A22, <SD>.]*. Under a later partition of the whole item,

and replace

> A later partition supersedes an earlier one only for obligations not yet discharged: it partitions only the item's undischarged obligations, and the superseded `PARTITION`'s discharged part obligations stay as they are.

with

> A later partition of the whole item thus replaces only the earlier parts undischarged at its admission; the discharged ones stay required, and one whose predicate later stops holding reopens (§10.4).

E9 and E10 change no behaviour on any rules system. They are not limited to `/4`.

**E11. R, row S-47** (revision 21; the register is not edited by this draft):

| Catalogue § | Proposed disposition | Realizes Manual § | Evidence and real-owner acceptance owed | Bounded effect |
|---|---|---|---|---|
| §13.7 the item-level review's wait; §10.4 route 4; §10.2's `REREVIEW` and `COORDINATE(plan)` rows; §15.5's answers; revision 11 row 2 (a) and (b) (S-47; SC-RR-CONTAIN) | **REPLACE, on `ssds-rules/4`.** In row 2 (a), "no longer current while no part's outputs have moved" reads "no longer current"; row 2 (a) and (b) are derived only while no required part is `OPEN` and the result is reviewable (catalogue §13.7, by the coverage owner's own predicate), and (b) ends when either stops holding. The carried item-level `REVIEW` (an objection naming no part, every part done) is derived only while the result is reviewable. Row 2's closing "Route 4 and §13.7's waits are unchanged" is superseded on `/4`. Not reviewable, with no part `OPEN` and the item `OPEN` and not waived, joins route 4's item-level condition on its existing decision chain. Derivation identity bump at build | §10.3, §10.4, §13.7 (A22) | §6's cells and mutants, through signed scratch Admission and the real owners | Closes SC-RR-CONTAIN and SD-318's claim limit on `/4` once built, qualified, **and** SC-COVER-1 is resolved by the coverage owner, with both its histories run through signed Admission. Until then the closure is provisional: it excludes items whose containers don't fully resolve. `/1` to `/3` keep row 2 (a)'s strand as a known limitation. F1 is not widened. Separately, and on every rules system, the register's §13.7 partition row (ACCEPT) is read as E10 states it, which is what is built |

**Header lines** follow A20's form at acceptance.

**Unchanged:** M §1.5, §5.10 and §10.4's definition of "moved" (it still classifies drift); C §1.5, what an entry covers, and
§10.4's routes 1-3, 5 and 6; SD-165, SD-244, SD-268 (a) and SD-314.

## 5. Alternatives

| Option | Why not recommended |
|---|---|
| **B. Reopen the part** whenever its outputs moved, though its predicate holds | Reverses §10.4's order ("a holding predicate is discharge"). It spends a budgeted iteration and a new review for a change that altered no content, and it would also reach unpartitioned items or need a rule of its own |
| **C. Redefine "moved"** as a change of content and containment, the reading SD-268 (a) already uses for a pending candidate | A fair alternative for contained moves. But it gives "moved" a second meaning beside §10.4's, and it still strands wherever content moved and the part stayed discharged (the `EQUIVALENCE` and unowned histories). It would need the third row too |
| **D. Narrow coverage**, so a container covers a member only at the member's own revision | Reverses SD-165 C19 (a) and SD-268 (a). It makes manifest edits by unrelated plans reopen finished parts |
| **E. Give the review a new target** when outputs move | Discards a still-current passing review and asks for a new one after a change that altered no content. The target's identity would follow other plans' edits |
| **G. Ask the principal** in every case where outputs moved and no part is open | The simplest rule: no test of reviewability. It costs a decision, and often a re-partition, after changes that altered no judged content |
| **F. Keep the limit** (SD-318) | No work. The item stays stuck until someone amends the plan by hand, and §10.3's "no stranded obligation" stays false there |
| **A without the third row** | Smaller by one disjunct, but leaves the non-reviewable case with no route |

## 6. Evidence

### 6.1 Probe (a scratch prototype, not a build)

The prototype adds 26 lines and removes 3 in `workflow.py` and `items.py`: §3's rule for the two recoveries and route 4. It leaves out the
briefs and the carried review, and it copies the coverage rule where the build must call it. It ran on
`ssds-rules/4` at schema 1, over the signed fixtures of `test_rereview_build` (`ContainedMove4`, `CoveredMove4`), at base
`1b25604c`, and for the two contained recoveries also on activated schema 2, with the same results. The diff, the cells and the log are in scratch (`manual-contain/`), uncommitted.

| History | Base (pinned by the existing cells) | Prototype |
|---|---|---|
| contained rescope; adverse answer revoked | no route | `REREVIEW` `READY`. Entry on the member at the old revision: `STALE_BASIS`; at the new one: `REVIEW_BASIS_MINIMUM`; on the container: admitted, item `DISCHARGED` |
| contained rescope; passing answer lost | no route | `REVALIDATE` `READY`; the same three results |
| contained rescope; review unanswered | not pinned; `READY` by reading | `REVIEW` `READY`; the same three results |
| member removed from the manifest; passing answer lost | not pinned | `REVALIDATE` `READY`; an entry on the member: `STALE_BASIS`; on the container: admitted, item `DISCHARGED`. (The first run of this cell errored in its own code; the second is reported) |
| `EQUIVALENCE` over non-`EXACT` part entries; passing answer lost | no route | `COORDINATE(plan)`, `item-level-no-part`, `READY`. The check ran three `PARTITION` answers (§3) |
| the same, with an objection naming no part carried (the check) | not run | the carried `REVIEW` was `READY` though not reviewable, and both `PASS` answers were refused. The prototype lacks §3's rule there |
| an unowned output's bytes changed by a foreign push; adverse answer revoked (the check) | no route, by reading | `REREVIEW` `READY` |

### 6.2 Build cells (proposed, none executed)

Each at schema 1 and on activated schema 2, through signed Admission and the real derivation, Dispatcher and brief owners.

| Cell | Required discriminator |
|---|---|
| A22-1 | both recoveries after a contained rescope are issued and answered by the container's entry, and the item discharges; both direct entries are refused as above. `ContainedMove4`'s two pins flip |
| A22-2 | the same for a removed and for a renamed member |
| A22-3 | an ordinary byte change reopens the part: the review and both recoveries wait, and return on the new target after it integrates (RR-7 control) |
| A22-4 | non-reviewable: `COORDINATE(plan)` once, its brief naming the uncovered units; a `PARTITION` into parts that change nothing, the first and the new item-level review answered by an attested human, runs to a new target and discharge; one whose new part edits the file reopens the old part; an `AMEND` of the item's prose retires the obligation. `CoveredMove4`'s two pins flip |
| A22-5 | retained work no part's scope holds, moved by another item: the state is reached and takes the same route, or is pinned as unreachable |
| A22-6 | a discharged item and a waived item kind derive nothing new, reviewable or not |
| A22-7 | the three item-level briefs name each judged unit and its covering units; an answer built only from the brief is admitted |
| A22-8 | `/1` to `/3` derive the same obligations as the base; cold and warm replay agree; older checkpoints are rejected |
| A22-9 | an objection naming no part carried to a newer result: its `REVIEW` is derived while reviewable, and not while not reviewable, when only the decision is; on the old target, the route-4 case reads `REFUSED` on query and the old `REVIEW` is absent from the derived set, as in the base |
| A22-10 | an unowned output's bytes change: the parts stay discharged and the recovery is answered; the pin states that `W` excludes it where the write scope doesn't name `ssds.unclassified` |
| A22-11 | one coverage owner: over A22-1, A22-2, A22-4 and a part that deleted a member whose dead declaration another plan then removes, "reviewable" and Admission's answer on the covering entries agree. Agreement doesn't show that the coverage is right: the histories with an unresolved container are SC-COVER-1's |

**Mutants, each to be killed:** the old wait restored (A22-1); reviewability dropped (A22-4); containment dropped from it
(A22-1); the revision compared now with now, not with `at` (A22-4); the open-part condition dropped from route 4's new
clause (A22-3); the carried review left unguarded (A22-9); a private copy of the coverage rule that reads regions only (A22-11); the waiver dropped (A22-6;
the check found it may be unkillable, and then it is recorded as equivalent); the rule applied on `/3` (A22-8).

## 7. Questions

- **Q-A22-1 (stakeholder).** Adopt the rule of §3? It includes the third row, and a brief duty for every
  item-level review. *Recommended:* yes. *Alternatives:* §5. Its costs:
  - if a part also wrote content outside every unit, a later byte change to that content no longer holds the item, and no
    review covers it, unless the write scope named `ssds.unclassified`;
  - where the result isn't reviewable, the principal must re-partition or amend. The one re-partition seen to complete the
    item changed nothing and had an attested human reviewer. One that edits the content reopens the old part.
    This condition shares its decision chain with objections that name no part, so if those were already answered three
    times, it goes straight to the hold for a person;
  - until SC-COVER-1 is settled, its coverage defect reaches further. A result wrongly read as reviewable would keep the
    principal's decision from being derived, and a recovery answered on such an entry could discharge the item.

  *What a yes means.* The rule is adopted and may be built. The claim that it closes SC-RR-CONTAIN stays provisional, excluding
  items whose containers don't fully resolve, until SC-COVER-1 is resolved.
- **Q-A22-2 (stakeholder).** `/1` to `/3` keep the strand as a known limitation, with cutover to `/4` as the remedy?
  *Recommended:* yes, as SD-267, SD-300 and SD-307 decided for their like.
- **Q-A22-3 (stakeholder).** Build it before L10, or carry SD-318's limit to L10 and build later? *Recommended:* before
  L10. The change is small, and it removes a disclosed limit instead of carrying it.
- **Q-A22-4 (stakeholder).** Take SC-COVER-1 (§8) as its own small round, before L10? *Recommended:* yes. It
  starts by running both histories through signed Admission, which shows whether the state can be reached at all. If L10 comes
  first, L10 carries Q-A22-1's provisional limit. It touches what
  Admission accepts and when a part is discharged, so it needs its own decision and probes, not a clause in A22.

## 8. Findings and limits

- **F-A22-1 (the brief's owner; C §16.5).** No item-level brief tells the reviewer which entries can be admitted. The briefs of
  `REVIEW` and `REREVIEW` name no unit or revision to judge: their "Governing content" and candidate sections are empty. The
  brief of `REVALIDATE` names the moved member at its old revision, which is the entry Admission refuses. This is older than
  the `REREVIEW` build. E3's sentence on the brief covers it.
- **F-A22-2.** The unanswered item-level `REVIEW` already doesn't wait on moved outputs, against §13.7's text. A22 makes
  the text match that behaviour.
- **SERIOUS CHALLENGE SC-COVER-1 (owners: integration design I2 and SD-268 (a); older than A22).** A review's entry on a
  container can stand for content that the container's revision doesn't measure.
  - *Where.* I2 says an entry covers a unit "whose region it contains". The built rule (`TreeView.inside`, read by
    `_covers_judged_content`) also counts members by membership, whether or not the container resolves. I2 says nothing about a unit
    the work deleted, which has no region, and the build accepts those.
  - *Histories.* The check found at content level that, under a duplicated heading or a missing anchor, the container's revision held while
    its member's bytes changed. Codex found by source reading that a composite with one term resolved and one ambiguous can
    stand for a deleted child, which is later restored without moving the composite's revision.
  - *Effect.* Where Admission lets such a state in, a part could stay discharged after its content changed.
    **Whether it does is not shown:** nobody has run either history through signed Admission.
  - *Why it isn't repaired here.* It governs every review, not only item-level ones, and the two readings tried in this draft
    each opened another gap.
- **Older text, now stated.** Both owners restricted a later split to undischarged obligations, and catalogue §4.3 and §13.7 kept
  a list the register had replaced. E3, E8, E9 and E10 record the accepted or built readings.
- **Extra churn:** none expected. No part is dispatched that isn't today.
- **Repeated decisions:** if the principal's answer leaves the result non-reviewable, route 4 asks again, as it does today
  for its other conditions. They share one decision chain, so earlier answers count toward its limit of three.
- **Not examined:** activated schema 2 beyond the two contained recoveries; a renamed member; `/1` to `/3`; a pending candidate's frame as the evaluated state; a container re-scoped between
  a part's integration and the target's state, where a genuinely edited member could leave the result non-reviewable
  (row 3 would route it); two partitioned items sharing a work key.

Null envelope: the probe ran synthetic signed fixture trajectories for developers; no scientific result was produced or
judged. Variants: one prototype, unchanged throughout. The author ran seven cells in nine
executions (one cell was collected twice, one was rerun after a fix to the cell). The check ran eight more cell executions;
two failed (one on the cell's own error, one on a real refusal) and were replaced.
