> **Filed check record.** Same-family check of amendment A22 revision 0 at `4a0a6b98`. Verdict: **NO-PASS**, B1 to B3, repaired in revision 1. Copied verbatim from scratch below this line.

# Check of amendment A22 revision 0 (Claude, same-family D3 checker)

**Verdict: NO-PASS, three blockers. All are repairs to the draft's text. The core rule stands:** the review waits on an open part, derives only while reviewable, and otherwise goes to route 4. No new SERIOUS CHALLENGE. SC-RR-CONTAIN is real, and Manual §10.4/§13.7 is its right owner.

Candidate: `4a0a6b98`, draft `qualification/ssds80/PROPOSED-ITEM-LEVEL-WAIT-AMENDMENT-DRAFT.md` (blob bases and quoted old texts verified; each of the six old texts occurs once, in the right file). Governing SSDP 7.2.1.
**M** = Manual, **C** = catalogue, **R** = G2 register. Code lines are at the base `1b25604c`.

## Blockers

**B1. The edit set leaves accepted text that contradicts it. Owner: the draft, §4.**
- **C §15.5 (l.1841)** lists the route-4 conditions that allow `AMEND`, `PARTITION` and `ESCALATE`. The list is closed: kept fence, spent budget, out-of-scope NO-PASS, `DISCREPANCY`, adverse item-level review naming no part. The new condition isn't in it, so its decision has no stated outcomes.
- **C §10.2's `COORDINATE(plan)` row (l.1317)** has the same closed list.
- **The waiver.** E3 exempts a waived item. E4 and E2 don't, and C §10.4 calls itself the one owner of the route.
- **The ruleset.** The draft, S-47 and cell A22-8 say `ssds-rules/4` only. E1, E2 and E4 carry no limit. E3 exempts only the recovery wait on `/1`-`/3`, which reads as if reviewability and the new route 4 clause apply there.
- *Repair:* add the condition to both lists; add "and the review is not waived" to E4 (E2 can point to it); say once, in E3, that the whole A22 change is `/4` only.

**B2. The rationale the stakeholder would decide on is false for two histories. Owner: the draft, §2 and §3.**
The draft says the moved-outputs test "protects nothing" beyond the composite route, and argues from outputs whose declaration alone changed (§5 B and E: "a change that altered no content").
- **Unowned output (probed).** A part wrote `records.md` and an unowned file. `out(part)` was `records` and `ssds.unclassified`. `W` was `records` only, because `_scope_units` leaves unowned content out (`judgment.py` l.81-95). The part's review omitted the unowned entry, and Admission accepted it. A foreign push then edited the unowned file's **bytes**.
  - Observed: the output moved, both parts stayed `DISCHARGED`, the result read reviewable, and the `REREVIEW` stayed `READY`.
  - So a real byte change does pass here, and the old test did stop it (by stranding the item). This is also a wider source of the strand than contained moves.
  - A22's result is still defensible. `W` never held that content, and an unanswered review already proceeds. But it has to be said.
- **Container that doesn't resolve (content level only).** With a duplicated heading, or a missing anchor, the container's region is absent while its member still resolves. I edited the member's bytes: the container's revision did **not** change, and `inside()` still listed the member, by membership (`view.py` `inside`, `cid`). The shared coverage helper uses that list (`workflow.py` l.1277-1281).
  - So "a container's entry holds only if … its bytes … are unchanged" is false as built. I2 says "whose region it contains", which excludes this case. E3's "lies there inside" doesn't settle it.
  - The helper's defect is older than A22. I didn't run it through Admission, or check whether conformance lets such a candidate integrate.
- *Repair:* disclose the unowned class and say reviewability reads `W` only. In E3, define "inside" as I2 does: the container resolves at the target's state and its region holds the unit's bytes. Record the helper's membership reading as a D4 finding. Add one cell for each history.

**B3. The carried review is missing from S-47 and the cells, and the prototype gets it wrong. Owner: the draft, §3, S-47, §6.**
`carried_review_owed` (`items.py` l.1316) derives the item-level `REVIEW` beside an open route-4 decision. E3's text covers it ("derived only while it is reviewable"). S-47 names only rows 2 (a), 2 (b) and route 4. No A22 cell crosses a carried review with a non-reviewable result. The prototype leaves that path unguarded.
- Probed: objection naming no part, re-partition, parts redone, then the `EQUIVALENCE` history. The carried `REVIEW` was `READY` while the result was not reviewable. A `PASS` at the current revision was refused `REVIEW_BASIS_MINIMUM`, and at the old one `STALE_BASIS`. That is the defect M §10.3 forbids.
- So §6.1's "The prototype … §3's rule, with the brief unchanged" is not accurate.
- *Repair:* name the carried review in §3 and S-47; add the cell and a mutant; correct §6.1.

## The seven questions

1. **Can the moved test fire while a part is open? No.**
   - `_item_level_route` is called only from `base_obligations`, on a `REVIEW` derived by the `item-level-review` route or by `carried_review_owed`. Both require that no part is `OPEN`.
   - `binding_index` lists the `REVIEW` unconditionally but never calls the route owner. Frames, re-partitions and retained parts use the same `item.parts` and the same discharge.
   - "Protects nothing" is too strong: see B2.
   - "Nothing can end it" is too strong too. A revert restores "moved" (C §10.4), and a part can reopen for another cause.
2. **Is "reviewable" exact? Yes, for a passing review's `EXACT` output entries.** It matches `_covers_judged_content` plus `EXACT` currency, for covering units of any kind and for an empty `W`. Two qualifications:
   - "No answer can be admitted" (§3) holds only for a **passing** answer. Admission's minimum exempts adverse reviews (`review_minimum_codes`; SD-244).
   - Today a non-`EXACT` entry with an `EQUIVALENCE` could still be admitted. A22 sends that history to the principal instead, which fits SD-314.
3. **Is it sound to proceed? Yes for a contained move in a container that resolves.** Semantic declarations of inner units are in the container's revision (`view.sem`), so moving one moves the container. Moving an **anchor line** also moves a member without moving its container: it is a file edit, not a manifest edit, and §3 should list it. The gaps are in B2.
4. **Does the new clause leave an exit? Yes, but a narrow one.** Probed on the `EQUIVALENCE` history (`/4`, schema 1):

   | The principal's `PARTITION`, then | Result |
   |---|---|
   | new parts empty; the first reviewed by an attested human | new target, reviewable, item `DISCHARGED` |
   | new first part empty; reviewed by an agent | not due (`review` unmet); by my reading, because the absorbed content's author is unknown |
   | new first part edits the file | the **old** part reopens, its budget is spent, and the item waits on that part's `COORDINATE:budget-spent` |

   - The cause is general. The clause requires every part to be discharged, so a whole re-partition keeps them all as required (`items.py` `parts`).
   - I saw no double route and no precedence conflict. A part's reopening ends the clause. SD-54's settlement needs no change.
   - The clause shares one decision chain with objections, so their earlier answers count toward the hold at three (`RECURRENCE`).
5. **Do the edits match §3?** See B1 and B3. Nothing decides a stakeholder question silently, with one omission: the new brief duty (E3) applies to **every** item-level review, not only after a move. The header and Q-A22-1 should say so.
6. **Are the alternatives fair?** Mostly. No simpler listed rule suffices: dropping the test alone leaves the non-reviewable case stuck. Two gaps:
   - Option C ignores that SD-268 (a) already owns a "same content and containment" reading, which the filed check offered. It would still need the third row.
   - The simplest rule isn't listed: send every moved-but-discharged case to the principal. It costs a decision for a change that altered no judged content.
7. **Does §6 claim only what the probe shows?** Except B3 and F-A22-1 (N1), yes. `20-probe2.log` now supports the removed-member case and schema 2 for both recoveries. Schema 2 for the `EQUIVALENCE` history, the unanswered review and a rename remain unrun.

## Non-blocking notes

- **N1.** F-A22-1 is wrong for `REVALIDATE`. That brief names `records.body` at its old revision as the "moved read" (`brief-REVALIDATE.txt`), which is exactly the entry Admission refuses.
- **N2.** A22-4 wants route 4's decision brief to name the uncovered units, but no edit says so. `_no_part_triggers` (`render.py` l.917-932) renders only objections and failing retained work.
- **N3.** A22-4 should use the working exit above and pin the old-part reopening.
- **N4.** C §13.7 says a later partition covers "only the item's undischarged obligations". Under the new clause every part is discharged. The code and Phase E's E32 accept a whole split over all obligations, so cite E32. The tension is older than A22.
- **N5.** The waiver mutant (A22-6) may be unkillable. A waived item that is `OPEN` with no part open normally already meets route 4's other conditions. I found only a contrived state with two separate risk overrides.
- **N6.** R row 2's closing sentence, "Route 4 and §13.7's waits are unchanged" (l.512), should be named in S-47 as superseded on `/4`.

## What I ran and what I only read

- **Ran**, through the worker, in a new clone `/tmp/claude-1000/a22-check` with the author's `prototype.diff` unchanged: `done/30-a22check.log` and `done/31-a22exit.log`. The cells are in that clone, `orchestrator/tests/ssds/test_zz_a22_check.py`. In job 30, one cell failed on my own index error and one on a real refusal; job 31 replaced both and finished OK.
- **Only read:** the draft, the filed check, the cited M, C, R and I2 passages, the named decisions, the named code, and the author's logs and briefs. The base's behaviour on the unowned history is by reading.
- **Not examined:** the full suite; schema 2 of my own cells; `/1`-`/3`; the retained-work history (A22-5); a container re-scoped between integrations; a pending candidate's frame at run time; two items sharing a work key.

## Required answers

1. **Material findings:** B1 to B3 and the notes above. The one that reaches beyond A22 is the coverage helper counting a member of an unresolved container as covered (D4). I launched no agents.
2. **Realized results:** yes, synthetic signed fixture trajectories as review evidence; no scientific result. Null envelope: I examined the histories listed above, the author's two logs and three briefs. Material areas not examined are listed above.
3. **Variants:** one source variant, the author's prototype, unchanged and not selected by me. I ran eight cell executions. Job 30 had four: one content-level cell (three histories), one unowned-output cell, and two that failed. Job 31 had four: three exit cells and the repaired carried cell. They were chosen to falsify the draft; job 31 was written after seeing job 30. Data: repository fixtures only, no held-out set. Lineage: the author's probe helpers, reused. The author's own runs (two jobs) are not counted.
4. **Accepted D1/D2 authority:** none relied on; the question is D3/D4. I searched the stakeholder record, the register, M and C §10, §13 and §15, I2 and the Phase E plan for tensions. Found: N4's partition wording and I2's region wording against the built membership reading (B2). I did not search unfiled review scratch.
