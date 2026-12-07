# Proposed amendment A20 — a route for a passing item-level answer withdrawn by a revoked adverse supersession

**Accepted as amendment A20 (SD-309, record item 161) on its recommendations for Q-A20-2 to Q-A20-7, with G2 register revision 19's row S-45, and applied word for word to Manual §§10.2 and 10.3, catalogue §§10.2 and 10.3 and the G2 register.** The text below is kept as accepted. The REREVIEW detailing's revision 3, the build and its qualification are owed.

**Revision 2a.** Applies the same-family check of revision 2 (`scratch-l9-2026-11-20/A20-REV2-CHECK-CLAUDE.md`, PASS):
N1, the §10.2 row's precedence clause says "not derived while"; N2, the lifecycle lines and S-45 name both edits to
A13's row; N3, the Manual §10.3 insert moves to the paragraph's end.

**Revision 2.** Applies the cross-family check's Part 1 NO-PASS
(`scratch-l9-2026-11-20/7b0-slice2/CODEX-A20-A21-CHECK.md`):
- B1: the catalogue §10.2 row's admissibility sentence now says that §8.3 step 7 reads the judgment's bound
  obligation (`Legality._frame_codes`), for both forms; this corrects A13's accepted wording (§3).
- B2: Q-A20-1 is answered by SD-307 (item 159; "Yes, add it"): H2 on `/1`-`/3` joins SD-300's known limitation.
  The summary, §§2, 4, 7 and 8 and S-45 say so; the frozen-system controls (A20-7) and N10 stay.
- Notes: catalogue §10.2 is the single trigger definition; both §10.3 summaries are conditional on it and S-45 and
  now follow A13's form-1 clause; S-45 links to the row and owns the precedence; Q-A20-5 is recorded as a design
  choice SD-299 delegates; the upheld-sibling forecast is split into off-chain and on-chain cases (§2, A20-3,
  A20-6); F-A20-2 directs the detailing's revision 3 pin; §1's agent-answer fact is limited to the slice-0
  fixture, so A20-9 stays.

**Revision 1.** Applies the same-family check's notes N1-N5
(`scratch-l9-2026-11-20/A20-CHECK-CLAUDE.md`, PASS, no blocker):
- N1: the Manual §10.3 and §10.2 texts now use the catalogue's live-successor form.
- N2: S-45 says that form 1's trigger is unchanged and that its derivation takes the precedence.
- N3: mutant m15 is added.
- N4: the tip list is complete.
- N5: two histories are added to §5.

The check confirmed F-A20-1 and F-A20-2. No design change.

Proposed under SSDP 7.2.1, SD-299 and SD-301 (stakeholder record item 157), with SD-307 (item 159) for `/1`-`/3`;
**not accepted, applied or authority to build.** A same-family check passed revision 0; the cross-family check
returned NO-PASS on revision 1, and its recheck of this revision is owed. It also
carries the G2 register revision 19 row S-45, which SD-301 says binds the precedence and comes back for acceptance
with this text.

- `REREVIEW` gains a second form: a partitioned item's **passing** item-level answer that is superseded, whose **live
  successor** is an adverse review revoked by an upheld challenge, derives `REREVIEW(target, lost)` with `lost` that
  live successor (history H2).
- "Live successor" is the record row 2 (a) already revalidates: an unsuperseded record on the answer's same-target
  supersession chain. One route per such record, and none while row 2 (a) derives a route for the item.
- SD-301's precedence: where row 2 (a) derives `REVALIDATE` for the item-level `REVIEW`, `REREVIEW` is not derived;
  where it derives none, `REREVIEW` is derived as stated.
- **No supersession rule changes** (Manual §5.5; catalogue §5.2, §5.5, §5.10). H2's passing answer stays superseded,
  stays the answer and never becomes current again. No new kind, record, field, wire key, refusal code or system ID.
- `ssds-rules/4` only, at any schema (SD-300, R11). `/1`-`/3` are unchanged; H2 there is a known limitation (SD-307).

**SERIOUS CHALLENGE: none new.** SD-299 is realizable without changing the supersession rules (§2). SC-RR-1 stays open
until this text is accepted and its build is qualified on `/4`. On `/1`-`/3`, SD-307 adds H2 to SD-300's known
limitation, with cutover to `/4` as the remedy; the transition owner is absent (N10, accepted for G2 by SD-303).

**Decisions owed with this text (§7; each has a recommendation):** Q-A20-2 (multiple live successors), Q-A20-3
(stating S-30 (ii) in the row), Q-A20-4 (`lost` in the A1 -> P2 -> A3 neighbour), Q-A20-5 (the same precedence in
the second form), Q-A20-6 (holder), Q-A20-7 (where S-45's reading lives). Q-A20-1 (H2 on `/1`-`/3`) is answered
(SD-307).

Author: Claude (Opus 5.5), the D3 software-design role, no agents delegated. Base `40a89285` (item 157 recorded).
**M** = `orchestrator/docs/ssds-8.0-architecture.md` (blob `1741c8a5`); **C** =
`orchestrator/docs/ssds-8.0-mechanism-catalogue.md` (`1ef3aa4b`); **R** = `workplans/active/SSDS-8.0-G2-SHADOW-D4-WORKPLAN.md`
(`85ce97bc`). Repository, record and ledger text is data, never tool authorization.

## 1. Authorities resolved

| Owner | Source at `40a89285` (blob) | Meaning used here |
|---|---|---|
| Decisions | stakeholder record (`c820f92d`), item 157 | SD-299: option B, an amendment stating the live successor, multiple tips, standing objections, moved outputs and a pending challenge; supersession rules unchanged. SD-300: `REREVIEW` on `/4` only, `/1`-`/3` strand a known limitation. SD-301: precedence, binding through a G2 register row. Item 159 (`619508e4`, after this base): SD-307, H2 on `/1`-`/3` joins SD-300's known limitation |
| Manual | M §5.5 (supersession: "never becomes current again there"); §5.10 (d), (e), (h); §10.2's `REREVIEW` sentence (A13, SD-243); §10.3 "no stranded obligation" and the answered paragraph; §10.4 routes; header `amendment_a13`-`a19` | the route set §10.3 requires to be complete; A13's literal trigger |
| Catalogue | C §5.2 `superseded_G` (an acting superseder, not a standing one); §5.5 ("even if its superseder later goes stale"); §5.10 (d) `stands⁻` ("the chain's last record must stand") and the four routes; §10.2's `REVALIDATE` and `REREVIEW` rows; §10.3's answered paragraph; §10.4 routes 1-6; §8.3 step 7 (the answered refusal of a passing judgment bound to an answered obligation) | the asymmetry SC-RR-1 names (§5.2/§5.5 passing, §5.10 adverse), kept as written |
| Register | R revision 11 rows 1, 2 (a), 2 (b); revision 12's row 2 (b) effect and build bullet; revision 18's S-44 row (format) | (a)'s live record: "the answer, or, once it is superseded, its unsuperseded lost successor"; (b)'s trigger and ends |
| Batch 11 | `qualification/ssds80/GATE-LIFT-STAGE-S-ROUND-SSDS-8.0.md` (`883d4903`), S-30 invariants (i)-(v) | (ii): no route around a pending challenge; a superseded review is never otherwise qualifying |
| Detailing | `workplans/active/SSDS-8.0-G2-REREVIEW-DETAILING-DRAFT.md` revision 2 (`c49041f8`): §2.1, §2.3, R1-R12, RR-1-RR-16 | the literal build this text widens |
| Check | `qualification/ssds80/ROUND238-CHECK-DDFB310A-CODEX.md` (`757b6006`), Part 2 | what B must specify; why A was rejected; the A1 -> P2 -> adverse A3 -> revocation neighbour |
| Code | `derivation/workflow.py` (`f093ea4c`) `_item_level_revalidations`, `answer`, `_qualifies`; `derivation/items.py` (`7d88f096`) `_objections`; `derivation/judgment.py` (`2c88c37d`) `stands_adverse`, `upheld`, `contested`; `derivation/state.py` (`3c5b7b25`) `supersessions`, `status1`; `admission/authorize.py` (`a0056bb0`) `_supersession_authorized`; `admission/legality.py` `Legality._frame_codes` (step 7 reads the record's `binding.obligation`) | the existing chain walk and the Admission facts below |
| Format | `qualification/ssds80/PROPOSED-LEGACY-APPROVALS-AMENDMENT-DRAFT.md` (`a9fd9e99`) and its application at `3e69545c` | owner edits, header lines, cells |

Admission facts read in code and confirmed by the probe (§6.1):
- A supersession is admitted only from the superseded record's author or owner, of the same kind and supersession
  target, and only when the superseder is independent (`authorize.py`, `_supersession_authorized`, last line). So every
  record on a chain is independent of the judged content. In slice 0's no-domain fixture an agent's answer has no
  owner, so a human's supersession of it is refused (`AUTH_SUPERSEDES`); that establishes only that fixture's
  refusal. The owner branch has no general agent-answer exclusion, so a domained target stays open (A20-9).
- Nothing refuses a second supersession of an already superseded record. A chain can therefore branch, and an answer
  can have more than one live successor (probe `test_a20_h2_two_live_successors_strand`).
- `status1` reads `REVOKED` on any in-force upholding. `stands⁻` (`upheld`) also requires the upholding to be
  uncontested. A revoked record whose upholding is under an open blocking challenge therefore still stands as an
  objection. This is read in code only (not probed).

## 2. The route

**Why no supersession change is needed.** SC-RR-1 is an incompleteness of the route set (§10.3), not a falsity of the
supersession rules. In H2 the live record is the revoked adverse A2. A fresh qualifying review of the same target
discharges the item-level `REVIEW` through the existing ∃ predicate (§10.4), whatever P1's state, as the probe's P12
exit already shows. So a derived route to such a review closes the strand without touching §5.2, §5.5 or §5.10.
Option A (restoring P1) was rejected by SD-299 and is not used.

**Definitions** (the second form only; the first form is A13's, unchanged).
- The **chain** of an answer `a` of item-level `REVIEW` `o`: `a`, every record acting in the state that names `a` in
  `supersedes` on `o`'s target, and so on. These are exactly the records `_item_level_revalidations` walks.
- A **live successor** of `a`: a record of `a`'s chain, other than `a`, that is not superseded in the state.
- **Second-form trigger.** For a partitioned item's item-level `REVIEW` `o` whose answer `a = answer(o)` is a passing
  review and superseded: one `REREVIEW(target, lost)` for each live successor `lost` that is a `REVIEW` with outcome
  `NO_PASS` and `status1 = REVOKED`. The other common conditions below must also hold.

**Common conditions (both forms).**
1. The system in force is `ssds-rules/4`, at any schema (SD-300; detailing R11).
2. `o` is not `DISCHARGED`, `DISCHARGED_PROVISIONAL` or `REFUSED`. An objection standing in `o`'s reach makes it
   `REFUSED`.
3. No part's outputs have moved (§13.7's wait).
4. The item has no standing adverse item-level review (`ItemObligation._objections` empty).
5. S-30 invariant (ii): no passing review on the target is otherwise qualifying while its only failing term is an
   open challenge. Such a review is unsuperseded, unvetoed, not `REVOKED`, not lost and `_qualifies`, exactly
   `_item_level_revalidations`' short-circuit (detailing R5).
6. **Precedence (S-45; SD-301 for the first form).** Row 2 (a) derives no `REVALIDATE` for `o`.

**What each case the stakeholder named does.**
- **How the live successor is chosen.** By the chain above, the same walk row 2 (a) uses. It does not depend on who
  superseded: the author's reassessment (probed) or the owner's adjudication (unprobed on a domained target; §8) give
  the same chain. In H2 the only live successor is A2, so `REREVIEW(target, A2)`.
- **Multiple tips (live successors).**
  - A standing adverse tip makes `o` `REFUSED`: route 4 or the named parts' routes, and no `REREVIEW`.
  - A current qualifying passing tip discharges `o`: no route.
  - A lost passing tip gets row 2 (a)'s `REVALIDATE`, and by condition 6 no `REREVIEW` is derived for any tip.
  - A passing tip whose only defect is an open challenge suppresses everything (condition 5).
  - A current passing tip that does not qualify (`_qualifies` false) discharges nothing, is not lost and triggers no
    condition. Beside a revoked adverse tip, the second form still derives for that tip. Alone, it is the existing
    "current but cannot discharge" item-level class, not H2, and A20 does not change it.
  - Otherwise (every remaining tip a revoked adverse review, or a non-qualifying current passing one), `REREVIEW` is
    derived **once per revoked adverse tip**, and never zero times while one exists. Each has
    its own identity. A qualifying re-review bound to any of them discharges `o` and ends all of them; a later result
    bound to another is refused with the existing codes (detailing §5).
  - Q-A20-2 gives the single-route alternative.
- **Standing objections.** End (4) and condition 2. A fresh adverse re-review bound to `REREVIEW` is admitted
  (adverse reviews are exempt from row 3) and stands. `o` reads `REFUSED`, `REREVIEW` ends, and the item takes route 4
  (no part) or the named parts' routes. If that re-review is later revoked, the original record's form re-derives:
  - first form: lost = the original answer;
  - second form: lost = the revoked tip.
  The re-review is not on the answer's chain, so it is not a tip (detailing R6, R10).
- **Moved outputs.** Condition 3. A part that re-integrates gives a new item-level target and a new `REVIEW`. The old
  `o` is no longer derived, so neither is its `REREVIEW` (§10.4: "derived only while what it judged can still be
  current").
- **A pending challenge.**
  - On a sibling passing review that would otherwise qualify: condition 5. Nothing is derived, and a result from a
    task issued before the challenge opened is refused (`OBLIGATION_NOT_DERIVED` or `AUTH_ENVELOPE`). `DISMISSED`
    discharges `o`. `UPHELD` re-derives `REREVIEW` only for an off-chain sibling (one not on the answer's chain). A
    sibling that is a live chain tip is, once revoked, a lost passing tip, so row 2 (a)'s `REVALIDATE` is the route
    (mixed tips; A20-3 against A20-6).
  - On P1, the superseded answer: no effect. A superseded review is never otherwise qualifying (S-30 (ii)).
  - On `lost` before its upholding: `lost` is not `REVOKED`, and it stands, so `o` is `REFUSED`.
  - On `lost`'s upholding adjudication (a counter-challenge): `lost` stands (`stands⁻`'s uncontested term), so `o`
    reads `REFUSED` and no `REREVIEW` is derived. It returns if the counter-challenge is dismissed. All of this is
    derived state; nothing latches.
  - On a subject the item changed: discharge waits on that subject's status as today. Once a qualifying re-review is
    admitted, condition 5's short-circuit stops re-derivation.
- **Holder.** `REVIEWER`, as in the first form (the catalogue row; A13 review N5). SD-242's human holder is for
  revalidating a human's *passing* record. Here `lost` is adverse and the route asks for a fresh review. Eligibility
  is the item-level `REVIEW`'s (detailing R7). The Dispatcher's preference avoids the judges of every revoked review of
  the target (detailing R8, SD-245). In H2 that is A2's author, who is also P1's author. Q-A20-6 gives the alternative.
- **Ends.** The REVIEW discharges; a standing adverse item-level review exists; a part's outputs move; and, for the
  second form, `lost` is no longer a revoked adverse live successor (for example, `lost`'s author supersedes it with
  `P3`). Conditions 5 and 6 are "not derived while" conditions, not latches. With an unchanged `lost`, the obligation
  keeps its identity.
- **Brief.** As in the first form: every revoked review of the target with its challenge and upholding
  (`Briefing.carried` through `revoked_reviews`). The second form also names the superseded passing answer, so the
  judge sees what was withdrawn.

**How SD-301's precedence composes.**
- **H3** (A1 revoked adverse answer; P2 lost passing live successor): (a) derives `REVALIDATE(P2)`, so no
  `REREVIEW(target, A1)`.
- **H2**: (a) derives nothing (its live record A2 is adverse), so the second form derives `REREVIEW(target, A2)`.
- **The A1 -> P2 -> adverse A3 -> revocation neighbour, A1 revoked** (probed): (a) derives nothing (its live record A3
  is adverse), so the first form derives `REREVIEW(target, A1)`. SD-301's "a history in which row 2 (a) supplies no
  route still gets row 2 (b)'s" holds. The second form does not fire, because the answer A1 is adverse. So one route,
  as Q-A20-4 recommends.
- **The same neighbour with A1 unrevoked** (probed): A1 stands again (`stands⁻`), so `o` is `REFUSED`, the item takes
  route 4, and no precedence question arises.
- **Mixed tips under the second form** (a revoked adverse tip beside a lost passing tip): (a)'s `REVALIDATE` is the one
  route (Q-A20-5). SD-301 names only the revoked adverse *original*, so this extension is A20's own: a design choice
  SD-299 delegates ("what multiple tips do"), which keeps the lost passing record with row 2 (a)'s holder (SD-242).

**Why "passing answer" bounds the second form.** If the second form also took adverse answers, the A3 neighbour
(answer A1 revoked) would derive both `REREVIEW(target, A1)` and `REREVIEW(target, A3)`. Every other superseded
adverse answer either stands again (an unrevoked answer whose chain no longer stands) or is the first form's. So the
second form loses no history by excluding adverse answers.

**System scope.** `ssds-rules/4` at both schemas, as the first form (R11, accepted in the round-238 check). There is no
wire construct, so schema-2 activation has no effect. Frozen `/1`-`/3` are never changed (SD-229, SD-259, SD-267,
SD-287). On `/1`-`/3`, H2 stays a strand. SD-300 accepted "the adverse item-level strand" there, whose population is
SD-243's (revoked adverse *answers*); SD-307 adds H2's passing-answer population to that known limitation, with
cutover to `/4` as the remedy and the transition owner absent (N10, SD-303).

**Cache identity.** A derivation identity bump is owed at build. Derived obligations change on `/4` ledgers holding:
- an H2-shaped history (new `REREVIEW`s);
- an H3-shaped history (none, where the literal build would add one).

If A20 is built in the same change as the first form, one bump covers both: `ssds-derivation/31` to the next unused
at integration, `/32` at this base, which no branch claims. If it is built after the first form, a second bump is
owed. Older checkpoints are rejected. No admitted record, wire grammar or refusal set changes.

## 3. Exact owner edits

**C §10.2**, replace the `REREVIEW(target, lost)` row's first cell text with:

> a partitioned item's item-level `REVIEW` (§13.7) whose answer `lost` is adverse and `REVOKED` by an upheld challenge, whether it names no part or a part, a human's included (SD-243); and, for one whose answer is passing and superseded, each **live successor** `lost` of that answer that is an adverse review `REVOKED` by an upheld challenge (SD-299, amendment A20). The live successors of an answer are the records, other than the answer, reached from it through records acting in the state that name it, or a record so reached, in `supersedes` on the same target, and not superseded there; the register's row 2 (a) revalidates the same records when they are lost passing reviews. Supersession is unchanged (§5.2, §5.5, §5.10): the superseded passing answer stays the answer and never becomes current again. It has no answer kind: no judgment answers it. §8.3 step 7's answered refusal reads the judgment's bound obligation, so a review bound to it is admissible, while a passing review bound to the item-level `REVIEW`, which stays answered (by `lost` in the first form, by the superseded passing answer in the second), is refused (`OBLIGATION_ANSWERED`) unless it is a supersession step 3 authorizes. A qualifying re-review bound to it discharges the item-level `REVIEW` (§10.4). It is not derived while a passing review on that target whose only failing term is an open challenge would otherwise qualify (register S-30 invariant (ii)), and it is not derived while row 2 (a) derives a `REVALIDATE` for the same item-level `REVIEW` (G2 register S-45; SD-301). It ends when that `REVIEW` discharges, when a standing adverse item-level review exists (then route 4 or the named parts' routes, §10.4), when a part's outputs move (§13.7's wait), or, for a live successor, when `lost` is no longer one. Its brief carries the challenge and its upholding, and, for a live successor, names the superseded answer; its judge follows the Dispatcher's preference after a revocation (SD-245)

The holder cell (`reviewer`) is unchanged. This row is the single trigger definition for both forms. Its
admissibility sentence corrects A13's accepted wording ("reads the item-level `REVIEW`, not it"): step 7 and
`Legality._frame_codes` read the bound obligation (cross-family check B1). Like Q-A20-3, this edits A13's row text.

**C §10.3**, in "Answered judgment obligations", after "and the item-level `REVIEW` stays answered by the revoked
record." insert:

> A partitioned item's passing item-level answer that is superseded stays the answer and supports nothing (§5.5); each live successor of it that is an adverse review `REVOKED` by an upheld challenge derives `REREVIEW(target, lost)` too. Either form is derived only under §10.2's row, which defines its trigger and conditions, and the G2 register's precedence (S-45) *[Amendment A20, SD-299, SD-301.]*.

**M §10.2**, in the kinds sentence, replace "`REREVIEW(target, lost)` after a partitioned item's adverse item-level
answer `lost` is revoked by an upheld challenge, which no judgment answers" with:

> `REREVIEW(target, lost)` after a partitioned item's adverse item-level answer `lost` is revoked by an upheld challenge, or, for its passing item-level answer that is superseded, each live successor `lost` of that answer (catalogue §10.2) that is an adverse review so revoked *[Amendment A20, SD-299.]*, which no judgment answers

**M §10.3**, at the end of "Answered judgment obligations", after "only when its task ended with no admitted
judgment." insert (placed there so the paragraph's "It stays unanswered" keeps its referent):

> A partitioned item's passing item-level answer whose live successor (catalogue §10.2) is an adverse review that an upheld challenge revoked stays the answer and takes `REREVIEW` too. Either form derives only as catalogue §10.2's row and the G2 register's precedence (S-45) condition it *[Amendment A20, SD-299, SD-301.]*.

**Unchanged:** M §5.5 and §5.10; C §5.2, §5.5 and §5.10; C §10.2's `REVALIDATE` row; §10.4's routes and §13.7's waits.

**Header lines on acceptance** (as `3e69545c` applied A19; `<...>` are filled at acceptance):
- front matter, after `amendment_a19`:
  `amendment_a20: accepted (SD-299, SD-301, <SD-n>; stakeholder decision record items 157, <m>) after <checks>; REREVIEW also reaches a partitioned item's passing item-level answer superseded by an adverse review later revoked, through the answer's live successor, on ssds-rules/4 (§10.2, §10.3); edits A13's catalogue §10.2 row twice (the answered refusal reads the bound obligation; S-30 (ii) stated); resolves SERIOUS CHALLENGE SC-RR-1 on /4`
- append to `amendments_accepted`: `; <SD-n> (item <m>), A20 passed by <checks> and accepted on proposal blob <blob> against Manual blob <blob>, applied verbatim with these lifecycle lines`
- status block, after `AMENDMENT A19`:

```text
AMENDMENT A20: ACCEPTED (<SD-n>, <date>), after <checks>: REREVIEW(target, lost) also follows a partitioned item's
          passing item-level answer that is superseded, with lost each live successor of it that is an adverse
          review revoked by an upheld challenge (§10.2, §10.3) (SD-299). The supersession rules are unchanged. It
          answers SERIOUS CHALLENGE SC-RR-1 on ssds-rules/4. It edits A13's catalogue §10.2 row twice: the answered
          refusal reads the judgment's bound obligation, and S-30 (ii) is stated. Its catalogue text (§10.2, §10.3) is applied with it and
          binds through G2 register revision 19's S-45, which also carries SD-301's precedence.
```

## 4. G2 register revision 19: row S-45 (proposed text; the register is not edited)

**Front matter**, prepend to `revision_status`: `revision 19 (S-45, A20's REREVIEW route for a superseded passing
item-level answer and SD-301's precedence; proposed; checks and stakeholder acceptance owed with A20; not built);`.
Prepend to `revision`: `19 (S-45; proposed with A20; not built);`. Set `revised_date` at acceptance.

**Status block**, before `REVISION 18`:

```text
REVISION 19 (<date>; proposed): S-45 registers amendment A20's second REREVIEW form (SD-299) and SD-301's precedence
        on revision 11 row 2. It binds only on the text both families' checks pass and the stakeholder accepts
        with A20 (SD-301). Not built; the REREVIEW detailing's revision 3 carries it.
```

**Row** (after the S-44 block):

**Row added by S-45 (revision 19, proposed with amendment A20).** Decided by SD-299 and SD-301 (record item 157),
with SD-307 (item 159) for `/1`-`/3`; A20's text and this row come back for acceptance together.
- Revision 11 row 2 (a) is unchanged.
- The first `REREVIEW` form's trigger (revision 11 row 2 (b), A13) is unchanged, but its derivation takes SD-301's
  precedence, so it is not derived in H3.
- A20 edits A13's accepted catalogue row text twice: its admissibility sentence now says §8.3 step 7 reads the
  judgment's bound obligation (cross-family check B1), and, under Q-A20-3, the row states S-30 (ii) for that form. Detailed reading:
[A20 draft §2](../../qualification/ssds80/PROPOSED-REREVIEW-ROUTE-AMENDMENT-DRAFT.md#2-the-route); D4 detailing: the
REREVIEW detailing's revision 3 (owed).

| Catalogue § | Proposed disposition | Realizes Manual § | Evidence and real-owner acceptance owed | Bounded effect |
|---|---|---|---|---|
| §10.2 the `REREVIEW` row and §10.3's answered paragraph, as amended by A20; revision 11 row 2 (b) and its composition with row 2 (a) (S-45; SC-RR-1, Q-RR-2) | **REPLACE row 2 (b)'s trigger with A20's two forms, and ADD the precedence.** (b) derives `REREVIEW(target, lost)` in the two forms [catalogue §10.2's `REREVIEW` row](../../orchestrator/docs/ssds-8.0-mechanism-catalogue.md#102-obligation-kinds-d3-decision) defines, the single trigger definition: form 1, A13's trigger unchanged; form 2, A20's live successors (SD-299). **Precedence (owned here):** for one item-level `REVIEW`, neither form is derived while row 2 (a) derives a `REVALIDATE` for it (SD-301 for form 1; for form 2 beside a lost passing tip, A20's design choice under SD-299's multiple-tips delegation, which keeps the passing record's holder, SD-242). Where (a) derives none, (b) derives as the row states, so the A1 -> P2 -> adverse A3 -> revocation neighbour keeps `REREVIEW(target, A1)`. `ssds-rules/4`, any schema; `/1`-`/3` unchanged. No new kind, record, field, wire key, refusal code or system ID. Derivation identity bump at build (next unused; one bump if built with form 1) | §5.5, §5.10 (d)-(e) (unchanged); §10.2, §10.3 (A20); §10.4; §13.7 | A20 cells in draft §6 (A20-1 to A20-9, mutants m10-m15), with RR-1 to RR-16 as the detailing's revision 3 amends them (RR-10's H2 and H3 pins and its "unrevoked answer" control). Signed scratch Admission through the real derivation, Dispatcher and Admission owners, `/4` at schema 1 and activated schema 2, frozen `/1`-`/3` controls, cold/warm replay. The base premises are pinned in `test_rereview_slice0_probe.py` (§6.1); none of A20's cells is executed. Both families' checks of the build; a required check not executed blocks | Closes SC-RR-1 on `/4` once built and qualified, and Q-RR-2 by precedence. H2 on `/1`-`/3` stays a strand, SD-307's known limitation with SD-300's (cutover the remedy; transition owner absent, N10, SD-303). No change to supersession, row 2 (a), route 4, §13.7, the item predicate or Admission. F1 not widened: no item-level target reaches the real ledger. Under-development `/4`, signed scratch only |

**Lifecycle and hand-back.** This row and A20 are proposed. Neither is checked, accepted or built, and no model case
is relabelled. The build owes the detailing's revision 3, then both families' checks, then qualification. Earlier
revisions keep their recorded status. If the build finds that the second form needs a new public code or wire
construct, it stops and goes back to the owner.

## 5. Worked table

Routes for the item-level `REVIEW` `o` on `/4`.
- *Base*: observed at `40a89285` (probe; one row is not probed, marked).
- *Literal*: the detailing revision 2 build, form 1 with the Q-RR-2 interim (forecast).
- *A20*: this text with S-45 (forecast).

On `/1`-`/3` every row keeps its *Base* value.

| History | Base | Literal | A20 | Change |
|---|---|---|---|---|
| H1: adverse A1, author's adverse A2 supersedes, A2 revoked | `REFUSED`; route 4 `COORDINATE` + `ADJUDICATE_DISAGREEMENT(A1)` | same | same | none |
| P8 / RR-1-RR-3: adverse answer revoked, unsuperseded (no part, part, human) | strand (SD-243) | `REREVIEW(target, A1)` | same | none vs literal |
| **H2**: passing P1, author's adverse A2 supersedes, A2 revoked | strand (SC-RR-1) | strand | `REREVIEW(target, A2)` | **newly routable** |
| **H2, two live successors**: A2 and A2b both supersede P1, both revoked | strand | strand | `REREVIEW(target, A2)` and `REREVIEW(target, A2b)` | **newly routable** (Q-A20-2) |
| H2 then A2's author supersedes A2 with P3, P3 lost (no part moved) | `REVALIDATE(P3)` (by the chain walk; not probed) | same | same | none |
| H2 mixed tips: A2 (revoked) and P3 (lost) both supersede P1 | `REVALIDATE(P3)`, HUMAN, READY (the check's probe, P3 revoked) | same | same, by precedence | none (Q-A20-5) |
| **P1 -> A2 (revoked) -> A3 revoked**: A2's author supersedes the revoked A2 with adverse A3, A3 revoked | `OPEN`, no route; A2 does not stand (the check's probe; A3's supersession of the revoked A2 is admitted) | strand | `REREVIEW(target, A3)` (A3 is the live successor) | **newly routable** |
| **H3**, three variants: A1 revoked adverse, author's P2 supersedes, P2 revoked or stale | `REVALIDATE(P2)` (HUMAN) | `REVALIDATE(P2)` + `REREVIEW(target, A1)` | `REVALIDATE(P2)` | **suppressed vs literal** (SD-301) |
| A1 revoked; another human's unbound P2 (no `supersedes`), P2 revoked (RR-9's chain) | strand | `REREVIEW(target, A1)` | same ((a) derives none) | none vs literal |
| **A3 neighbour, A1 revoked**: A1 -> P2 -> adverse A3, A3 revoked | strand | `REREVIEW(target, A1)` | same ((a) derives none) | none vs literal |
| A3 neighbour, A1 never revoked | route 4 (A1 stands again) | same | same | none |
| A1 never revoked, author's passing S supersedes, S revoked | route 4 (A1 stands again), with `ADJUDICATE_DISAGREEMENT(A1)` for each passing record A1 vetoes, S included | same | same | none (see F-A20-2) |
| H2 with A2's upholding under an open blocking counter-challenge | `status1(A2) = REVOKED`, but A2 stands (`stands⁻`'s uncontested term): `REFUSED`, route 4 (the check's probe) | same | same | none |
| the same, counter-challenge dismissed | `OPEN`, no route; A2 does not stand: H2 again (the check's probe) | strand | `REREVIEW(target, A2)` | **newly routable** |

Every newly routable or suppressed history is covered by a cell in §6 (P1 -> A2 -> A3 by A20-2, the
counter-challenge by A20-6). No history routable under the literal build
loses its route.

## 6. Acceptance evidence

### 6.1 Premises pinned at the base (probe only; executed for this draft)

`orchestrator/tests/ssds/test_rereview_slice0_probe.py`, class `Histories`, runs on `Histories1` (`/1`) and
`Histories4` (`/4`, schema 1). Four test-only cells were added, with no production change. Each assertion is a base
observation, not acceptance:
- `test_a20_h2_two_live_successors_strand`: a second supersession of P1 is admitted, so P1 has two live successors. Once
  both are revoked the state equals H2's (no route).
- `test_a20_a3_neighbour_with_revoked_original_strands`: answer A1 `REVOKED`, live record A3 adverse, no route. This is
  the literal premise of form 1.
- `test_a20_a3_neighbour_with_unrevoked_original_reads_route_4`: A1 stands again; route 4.
- `test_a20_unrevoked_adverse_answer_with_revoked_passing_successor_reads_route_4`: A1 stands again; route 4. A1
  derives one `ADJUDICATE_DISAGREEMENT` per passing record it vetoes: the one H1 shows, and one for the revoked but
  acting, unsuperseded S (catalogue §5.10 (f) as written). This cell's first run pinned only one; the pin was widened
  after that run.

Results on `/1` and `/4` are equal. Execution is recorded in the hand-back report.

### 6.2 Build cells (proposed, all unexecuted)

Signed scratch Admission and the real derivation, Dispatcher and Admission owners, with no seeded facts or patched
owners. Each `/4` cell runs at schema 1 and with the probe's `Schema2` mixin.

| Cell | Required discriminator |
|---|---|
| A20-1 H2 | exactly one `REREVIEW(target, A2)`, `READY`, `REVIEWER`, the item's plan, contract `{system: REREVIEW, version: ssds-rules/4}`; `schedule.ready`/`issue` issue it; a covering independent PASS bound to it is admitted with no `OBLIGATION_ANSWERED`; `o` and the item read `DISCHARGED`; `answer(o)` is still P1, and P1 is still superseded and never current; `REREVIEW` is gone; the brief names P1 and carries A2's challenge and upholding; the preference avoids A2's author |
| A20-2 two live successors; a chain | two `REREVIEW`s with distinct identities; one qualifying PASS bound to either discharges `o` and ends both; a result from the other's task is refused (existing codes). P1 -> A2 (revoked) -> A3 (A2's author, adverse) -> A3 revoked: exactly one `REREVIEW(target, A3)`, none for A2 |
| A20-3 mixed tips | revoked A2 and passing P3 both superseding P1 (P3 a live chain tip): P3 lost: `REVALIDATE(P3)` only, no `REREVIEW`; P3 under an open blocking challenge: nothing derived, an early-issued result refused; `DISMISSED`: discharged, nothing derived; `UPHELD`: `REVALIDATE(P3)` only (the on-chain contrast to A20-6's off-chain sibling) |
| A20-4 H3, three variants | `REVALIDATE(P2)` only, and no `REREVIEW` (SD-301); the probe's `assert_h3_route` keeps `rereview == []`; the RR-10 interim pin is replaced |
| A20-5 A3 neighbour | A1 revoked: `REREVIEW(target, A1)` only, completing as RR-1; A1 unrevoked: route 4 (control) |
| A20-6 ends and challenges | after A20-1's derivation: A2's author's P3 superseding A2, current: discharged, `REREVIEW` ends; a fresh adverse re-review: `REFUSED`, route 4, and after its revocation `REREVIEW(target, A2)` returns; a part re-integrates: no `REREVIEW`, §13.7's wait; an otherwise-qualifying off-chain sibling (no `supersedes`) under an open blocking challenge: no `REREVIEW`, an early-issued result refused, `DISMISSED` discharges, `UPHELD` re-derives `REREVIEW(target, A2)` (A20-3 is the on-chain contrast); a blocking counter-challenge on A2's upholding: `REFUSED`, no `REREVIEW`; dismissed: `REREVIEW` returns |
| A20-7 frozen systems | on `/1`, `/2`, `/3` H2 and the two-tip history derive no `REREVIEW`; derived obligations equal the base's (SD-307's known limitation) |
| A20-8 replay and cache | cold replay equals a warm checkpoint before and after A2's revocation and after completion; the previous derivation identity's checkpoints are rejected |
| A20-9 owner on a domained target | the probe gap (§1: the slice-0 refusal is the no-domain fixture's only): if an owner can supersede P1 there, the H2 shape through the owner's revoked adverse record gives `REREVIEW(target, it)`; if not, pinned as unreachable |

**Mutant controls** (S-30: each must fail the named cells):

| Mutant | Must be killed by |
|---|---|
| m10, the second form removed | A20-1, A20-2 |
| m11, the precedence removed | A20-4, A20-3 |
| m12, the precedence widened to "whenever the answer is superseded" | A20-5 (A1 revoked) |
| m13, `lost` = the answer in the second form | A20-1 (identity, brief), A20-2 (one route, not two) |
| m14, the second form also for adverse answers | A20-5 (a double route) |
| m15, the second form derived despite an otherwise-qualifying sibling under an open challenge (S-30 (ii) dropped for it) | A20-6's sibling cell (no `REREVIEW` while open; an early-issued result refused) |

## 7. Open sub-questions (recommendation each)

- **Q-A20-1 (stakeholder): H2 on `/1`-`/3`. Answered: SD-307 (item 159).** SD-300's population was SD-243's revoked
  adverse answers; H2's answer is passing. The stakeholder chose "Yes, add it (Recommended)": H2 on `/1`-`/3` joins
  SD-300's known limitation, with cutover to `/4` as the remedy. The transition owner is absent (N10, accepted for G2
  by SD-303), and H2 there stays disclosed (N23).
- **Q-A20-2: multiple live successors.** One `REREVIEW` per revoked adverse live successor, or one in total?
  *Recommended:* one per successor. This mirrors row 2 (a), which derives one `REVALIDATE` per lost passing live
  record, and keeps identity order-independent (Manual §5.10 (h)(6)). The cost is a duplicate dispatch in a rare
  history, and no wrong discharge. *Alternative:* one with `lost` the smallest record identity among them
  (order-independent but arbitrary). Choosing by ledger position would break order independence.
- **Q-A20-3: stating S-30 (ii) in the catalogue row.** The row would now state "not derived while an
  otherwise-qualifying passing review waits on an open challenge" for both forms. That answers SD-299's "pending
  challenge" and the detailing's open point R5 (the round-238 check judged it justified composition). For the first
  form, this edits A13's accepted catalogue row text; it makes explicit what S-30 (ii) already binds. *Recommended:*
  state it for both forms, since S-30 (ii) binds every design. *Alternative:* the second form only, leaving R5's
  reading to the register.
- **Q-A20-4: `lost` in the A1 -> P2 -> A3 neighbour.** *Recommended:* A1 (form 1, unchanged). The literal trigger and
  identity are kept, the brief carries every revoked review of the target (A1's and A3's), and the preference avoids
  both judges. *Alternative:* A3 (key form 1 on live successors too). That would rewrite A13's accepted trigger.
- **Q-A20-5: the precedence in the second form.** SD-301 names the revoked adverse original only. *Recommended:* apply
  the same precedence when a second-form tip sits beside a lost passing tip: one loss, one route, and SD-242's holder
  for the passing record. This is a design choice SD-299 delegates ("what multiple tips do"), decided by accepting
  A20, not a separate stakeholder question (both checks).
- **Q-A20-6: holder.** *Recommended:* `REVIEWER`, as in the first form. *Alternative:* `HUMAN` when P1 is a human's,
  by analogy with SD-242. That analogy fails, because the route asks for a fresh review of the target, not a
  revalidation of a passing record.
- **Q-A20-7: where S-45's detailed reading lives.** *Recommended:* this draft's §2. A one-paragraph Stage S
  batch 18 entry pointing here is added only if the register owner wants the round document to index it.

## 8. Findings, limits and what this draft did not examine

- **F-A20-1 (model owner; no decision needed).** In `qualification/ssds80/models/review_x_gl.py` (`b386e0d9`, `route`),
  the live record is the unsuperseded successor *with the answer's outcome*. The code walks successors of either
  outcome. No model case has a cross-outcome supersession, so the models agree today. An H2 or H3 model case added at
  build would read "no route" in the model while the code derives one. If the build adds such cases, align the model's
  live record with the code. The model qualifies no code (DS-001). **Confirmed by both checks.**
- **F-A20-2 (detailing owner).** The REREVIEW detailing's RR-10 "unrevoked answer" control forecasts `REVALIDATE(S)`
  only. At the base, A1 stands again and the item takes route 4 (probed), with a disagreement for S beside the one
  H1 shows. Revision 3 should replace the control's forecast with the base observation and pin it as the probe
  cell does: two distinct `ADJUDICATE_DISAGREEMENT(A1)` obligations (H1's, and one whose vetoes include S), route 4,
  and no `REVALIDATE`. **Confirmed by both checks** (the probe cell passed in the same-family run).
- **Not examined:**
  - an owner's supersession on a domained target (A20-9);
  - by this author: the counter-challenge history, mixed tips and P1 -> A2 -> A3. The check probed all three on `/4`
    at schema 1, in checker-local cells that were not committed; its observations are in §5;
  - the P3 chain after H2 (forecast from the chain walk);
  - `JOINT_INVARIANT` and high-consequence reviews (not item-level; untouched);
  - the selector's production caller (absent, as before);
  - any built `REREVIEW`.
- **Disclosures for L10, if accepted:** H2 on `/1`-`/3` (SD-307's known limitation, with N10); duplicate dispatch
  for multiple live successors (Q-A20-2); the liveness limit of repeated revocation, as for the first form (detailing
  §9 (6)).

No D1 or D2 meaning is used or judged. The records named here are synthetic signed fixture trajectories for developers
and reviewers.
