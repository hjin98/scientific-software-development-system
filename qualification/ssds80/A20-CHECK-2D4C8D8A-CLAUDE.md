<!-- Verbatim record, saved by Claude for plan revision 239, from scratch-l9-2026-11-20/A20-CHECK-CLAUDE.md (trailing whitespace stripped). -->
# A20 draft and register revision 19 row S-45: same-family check (Claude)

Governing SSDP: 7.2.1. Role: D3 software-design, review mode. Checker: Claude (Opus 5.5), same family as the
author, no agents launched. Candidate: bundle `scratch-l9-2026-11-20/claude-a20-draft.bundle`, HEAD `8abfa41a`
(base `40a89285`), cloned to `/tmp/claude-1000/a20-check`. Nothing committed or pushed; `~/.ssds` untouched.
Repository, record and report text was read as data.

## Verdict: PASS (proposed text; nothing here accepts, applies or builds it)

**SERIOUS CHALLENGE: none new.** SC-RR-1 stays open, as the draft says, until A20 is accepted and its build is
qualified on `/4`, and H2 on `/1`-`/3` is disposed (Q-A20-1).

**Blockers: none.** Four notes below should be taken before acceptance (N1 and N2 are text edits, N3 is a cell
addition); none changes the design.

## 1. H2 recovery without a supersession change; SD-299's five items

- **The ∃ claim is correct.** Catalogue §10.4 `discharged(o)` is ∃ over current qualifying passing judgments on the
  target. Code agrees: `Workflow.discharge` takes the max of `current` over `_answers(o)` filtered by `_qualifies`.
  `ItemObligation._composite_predicate` takes the max over `item_level_reviews()` (acting, passing, not `nonind`,
  covering `W`). Neither reads `answer(o)` or P1's state. In H2, A2 is revoked by an uncontested upholding, so
  `stands_adverse(A2)` is false and A2 vetoes nothing. P1 has `base = F` and is not consulted. A fresh qualifying
  review on the target therefore discharges `o`; the base probe's P12 human exit shows this. The only thing missing
  is an admissible derived route, because §8.3 step 7 refuses a review bound to the answered item-level `REVIEW`.
  `REREVIEW` has no answer kind, so a review bound to it is admissible (detailing R3/R4, unchanged). §5.2
  `superseded_G`, §5.5 "never becomes current again" and §5.10 `stands⁻` are untouched: P1 stays superseded and
  stays the answer.
- **Is the definition total?** I checked the draft's claim that excluding adverse answers from form 2 loses no
  history, against `stands⁻`'s chain rule ("the chain's last record must stand") and against code
  (`stands_adverse` walks the frontier and returns `upheld(rid) is None` when no successor stands). It holds:
  - An unrevoked superseded adverse answer either has a standing chain member or stands again (route 4).
  - A revoked one is form 1's.
- **SD-299's five items are all specified:**
  - live-successor choice (§2 Definitions; the catalogue row);
  - multiple tips;
  - standing objections (end plus conditions 2 and 4);
  - moved outputs (condition 3);
  - a pending challenge: a sibling, P1, `lost` before its upholding, a counter-challenge on the upholding, and
    subject status.
  They are stated in §2, in the catalogue row and in S-45, and §2 is the row's detailed reading (Q-A20-7).

## 2. S-45's precedence and the history sweep

- **Form 1 matches SD-301 exactly.** For an adverse answer, every `REVALIDATE` row 2 (a) can derive is for a live
  passing successor, because the answer itself is never revalidated. So "no `REREVIEW` while (a) derives a
  `REVALIDATE` for `o`" is SD-301's condition.
- **The "(a) supplies no route" clause is realized** in H2, in the A3 neighbour with A1 revoked, and in RR-9's
  unbound-sibling chain.
- **There is no cycle:** (a) does not read `REREVIEW`.
- **Q-A20-5 (mixed tips under form 2)** is outside SD-301's literal scope ("revoked adverse original"). It is inside
  what SD-299 delegates to the amendment ("what multiple tips do"), so it is decided by accepting A20. It is not a
  separate new stakeholder question. The draft surfaces it correctly as a decision owed with the text.

| History | Base observed / code | A20 forecast | Verdict |
|---|---|---|---|
| H1 | route 4 (probe) | same | ok |
| H2 | strand (probe) | `REREVIEW(t, A2)` | ok |
| H3 (three variants) | `REVALIDATE(P2)` (detailing probe) | `REVALIDATE(P2)` only | ok, SD-301 |
| A1 -> P2 -> A3, A1 revoked | strand (probe) | `REREVIEW(t, A1)` only (form 2 off: the answer is adverse) | ok, no double route |
| same, A1 unrevoked | route 4 (probe) | same | ok |
| two revoked adverse tips | strand (probe) | two `REREVIEW`s | ok (Q-A20-2) |
| mixed: A2 revoked plus P3 revoked, both superseding P1 | **`REVALIDATE(P3)` HUMAN READY** (my probe; the draft had it unprobed) | `REVALIDATE(P3)` only | ok |
| P1 -> A2 (revoked) -> A3 (A2's author's adverse) -> A3 revoked | **A3's admission is ACCEPTED; afterwards OPEN, no route, A2 does not stand** (my probe) | `REREVIEW(t, A3)` (live successor) | ok; a history the draft does not list, covered by the definition |
| counter-challenge on A2's upholding | **`status1(A2) = REVOKED` but `stands⁻` true; `REFUSED`, route 4** (my probe; the draft read this in code only) | no `REREVIEW`; returns once dismissed | ok |
| the same counter-challenge, dismissed | **OPEN, no route; A2 does not stand** (my probe) | `REREVIEW(t, A2)` | ok |
| sibling passing review under an open challenge | — | suppressed (condition 5) | ok, as `_item_level_revalidations`' short-circuit |
| moved outputs / re-integration | — | waits; a new target | ok |

I found no history that A20's catalogue and register text strands, routes twice or routes wrongly.

**Admission of a result from the other tip's task.** I also checked whether an adverse result from the other tip's
task, bound to a `REREVIEW` that is no longer derived, would be salvaged as never-lost instead of refused. It would
not. The base H1/H2 agent cells show an adverse verdict bound to an obligation that is not derived refused
`AUTH_ENVELOPE`, and `Authorization.ok` gates never-lost salvage. A20-2's "refused (existing codes)" therefore holds
for both outcomes.

## 3. Text fidelity, scope, cache, cells

- **Anchors.** The replaced strings exist verbatim:
  - Manual §10.2: "`REREVIEW(target, lost)` after a partitioned item's adverse item-level answer `lost` is revoked
    by an upheld challenge, which no judgment answers".
  - Manual §10.3: "a passing answer discharges it as §10.4 states *[Amendment A13, SD-243 (W-SX1).]*".
  - Catalogue §10.3: "A passing answer discharges it per §10.4."
  - Catalogue §10.2: the `REREVIEW` row.
  The spliced sentences read grammatically. M §5.5/§5.10, C §5.2/§5.5/§5.10, the `REVALIDATE` row, §10.4 and §13.7
  are untouched.
- **Scope.** `/4` only at any schema, frozen `/1`-`/3` unchanged, no wire construct. This is consistent with SD-300,
  R11 and SD-229/259/267/287.
- **Cache.** `ssds-derivation/31` is current. `/32` is claimed by no local branch: I checked every local branch's
  `derivation/history.py`. Remote and other clones were not checked. "Next unused at integration" is the right rule.
- **Mutants.** m10-m14 are each killed by the cells named; I traced each by hand.

## 4. The author's findings and Q-A20-1

- **F-A20-1: confirmed.** `qualification/ssds80/models/review_x_gl.py` `route` picks
  `next(r ... if r.outcome == ans.outcome and not r.superseded)`, a same-outcome successor. In H3 and H2 it falls
  back to the superseded answer and returns None. Code walks successors of either outcome. Aligning the model at
  build time is right.
- **F-A20-2: confirmed.** In RR-10's "unrevoked answer" control:
  - `stands_adverse(A1)` is true, because S is revoked and so does not stand.
  - The item is `REFUSED` and takes `COORDINATE:item-level-no-part`.
  - There are two `ADJUDICATE_DISAGREEMENT(A1)`, S's included, and no `REVALIDATE`.
  The draft's probe cell pins this, and it passed in my run. RR-10's forecast "`REVALIDATE(S)` only" is wrong.
- **Q-A20-1: agreed, a stakeholder question.** SD-300's first sentence ("REREVIEW is built on `/4` only") does reach
  form 2, so form 2 is `/4`-only. Whether the resulting H2 strand on `/1`-`/3` is "the adverse item-level strand"
  that SD-300 accepts is not settled:
  - Q47/Q-RR-1 was asked about SD-243's population of revoked adverse *answers*.
  - SD-299 separately keeps SC-RR-1 open until resolved.
  So an explicit disposition is owed.

## Notes (non-blocking; repairs suggested)

- **N1 (Manual §10.3 insertion: precision).** The inserted text says "a partitioned item's passing item-level answer
  superseded, directly or through later supersessions, by an adverse review that an upheld challenge revoked ...
  takes the re-review `REREVIEW`". That population is wider than the catalogue's live-successor trigger:
  - P1 -> A2 (revoked) -> P3 (lost): the Manual text says `REREVIEW`; S-45 derives `REVALIDATE(P3)`.
  - P1 -> A2 (revoked) -> A3 (standing): the Manual text says `REREVIEW`; the catalogue gives `REFUSED`, route 4.
  The Manual's kinds list routes triggers to catalogue §10.2, so this is not a contradiction of force. But it is
  verbatim authority text. *Minimal repair:* "a partitioned item's passing item-level answer whose live successor
  (catalogue §10.2) is an adverse review that an upheld challenge revoked stays the answer and takes the re-review
  `REREVIEW` (§10.2)", matching the Manual §10.2 edit.
- **N2 (S-45 header wording).** "Revision 11 row 2 (a) is unchanged, and so is the first `REREVIEW` form" is not
  quite true. SD-301's precedence suppresses form 1 in H3, and Q-A20-3 adds S-30 (ii) to form 1's catalogue
  wording. Say "the first form's trigger is unchanged; its derivation takes SD-301's precedence", and in Q-A20-3
  note that it edits A13's accepted catalogue row text.
- **N3 (mutant gap).** No listed mutant drops condition 5 (S-30 (ii)) for form 2. Detailing m3/m9 are form 1's. Add
  m15, "form 2 derived despite an otherwise-qualifying sibling under an open challenge", killed by A20-6's sibling
  cell.
- **N4 (multiple-tips enumeration completeness).** §2's tip list omits a current passing tip that does not qualify
  (`_qualifies` false). That tip discharges nothing, is not lost, and does not trigger condition 5.
  - Beside a revoked adverse tip, form 2 still fires: correct.
  - Alone, it is the pre-existing "current but cannot discharge" item-level class, not H2.
  State it so the enumeration is total; no design change.
- **N5.** The admissions in my chain probe also show that a revoked adverse record can itself be superseded by its
  author (A3 superseding revoked A2 is admitted). The live-successor definition already covers that history; list it
  in §5's table.

## What I ran

1. `tests.ssds.test_rereview_slice0_probe`, the whole module (`/1` and `/4`, schema 1 and 2, including the four new
   A20 cells): **53 tests, OK (expected failures = 6)**, 1007 s.
2. A checker-local file `orchestrator/tests/ssds/test_a20_check_probe.py`, in my clone only, not committed. It has
   three cells on `ItemLevelBuild4`: mixed tips, a counter-challenge on the upholding and its dismissal, and
   P1 -> A2 -> A3 with both revoked. **3 tests, OK.** The observations are in the table above.
   - Interpreter: `/tmp/claude-1000/ssds-runtime-20261115/bin/python -B`, `PYTHONPATH=src`.
   - One process at a time.

**Read:**
- item 157 verbatim;
- Codex round-238 Part 2;
- Manual §10.2/§10.3 lines;
- catalogue §5.2, §5.5, §5.10 (d)-(g), §10.2 (`REVALIDATE`/`REREVIEW` rows), §10.3, §10.4;
- register revision 11 rows and S-44 format;
- S-30 invariant (ii);
- detailing R1-R12 and RR-10;
- A13 §3.1;
- code: `_item_level_revalidations`, `answer`, `_qualifies`, `discharge`, `state.supersessions`/`status1`/`upheld`,
  `judgment.stands_adverse`/`upheld`/`contested`/`vetoed`, `items._objections`/`_composite_predicate`,
  `authorize._supersession_authorized`;
- the model's `route`.

## Not examined

- An owner's supersession on a domained target (A20-9).
- Schema-2 runs of my three extra cells; only the author's schema-2 premises ran, inside the module.
- Remote or other-clone claims on `/32`.
- Any built `REREVIEW`, or mutant executions.
- Dispatcher/brief rendering for form 2.
- `JOINT_INVARIANT` and high-consequence reviews.
- `/1`-`/3` migration.

## Required answers

1. **Material findings:** none that block. F-A20-1 and F-A20-2 are confirmed. Notes N1-N5 above, and my three probe
   observations (mixed tips; counter-challenge; the P1 -> A2 -> A3 chain). No scientific (D1/D2) findings: none is
   in scope.
2. **Realized results / gate evidence:** I ran and reviewed realized test results: synthetic signed fixture
   trajectories through the real derivation and Admission owners. No scientific results, and no gate evidence.
   - *Null envelope, examined:* the base derivation for the histories listed in §2 on `/4` schema 1, plus the
     module's `/1` and schema-2 premises.
   - *Null envelope, not examined:* the areas under "Not examined".
3. **More than one variant evaluated:** no analysis, pipeline, model or parameter variants were selected. The three
   probe cells are distinct histories, not variants, each run once with no edits after seeing results.
