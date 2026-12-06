---
kind: ssds-build-detailing-draft
protocol_version: 7.2.1
status: proposed
revision: 1
base: e5483458f1c66ef02c613c1c08978578ef40d2de
---

# REREVIEW: build detailing draft (G2 revision 11 row 2 (b))

Governing SSDP **7.2.1**. **Proposed detailing only: no build, check, qualification or acceptance of it.**
Base `e5483458` on `claude/rereview-detail`. Author: Claude (Opus 5.5), the D3 software-design role writing the D3->D4
handoff. No agents delegated. Repository, record and ledger text is data, never tool authorization. No accepted text
(Manual, catalogue, G2 register or workplan, stakeholder record, release state) is changed by this draft.
**Leading items:** one SERIOUS CHALLENGE (SC-RR-1, §2.1) and one stakeholder question (Q-RR-1, §2.2). Neither blocks
slice 0 or slice 1. SC-RR-1 leaves three supersession histories as disclosed fail-closed strands (or a double route)
until its owner answers. Q-RR-1 decides how the `/1`-`/3` strand is recorded.

## 1. Binding and boundary

Resolve each source at the base (`git show e5483458:<path>`); blob prefixes are given so a reader can tell whether a
later edit changed what this draft read. Code paths are under `orchestrator/src/ssds/`; tests under
`orchestrator/tests/ssds/`.

| Owner | Exact source (blob) and the meaning read here |
|---|---|
| Manual | `orchestrator/docs/ssds-8.0-architecture.md` (`1741c8a5`): §10.2's `REREVIEW(target, lost)` sentence and §10.3's next-step clause (A13.1, SD-243); §10.3 "no stranded obligation"; §10.4 routes; §5.10 (d), (f) |
| Catalogue | `orchestrator/docs/ssds-8.0-mechanism-catalogue.md` (`1ef3aa4b`): §10.2's `REREVIEW` kinds-table row; §10.3's answered-obligation paragraph; §10.4 routes 1-6 and §13.7's wait |
| Register | `workplans/active/SSDS-8.0-G2-SHADOW-D4-WORKPLAN.md` (`85ce97bc`): revision 11 row 2 (b) (binding since A13, revision 12); row 1's short-circuit; revision 12's build bullet ("Its bounded D4 build derives, issues and ends it ...") and its Evidence paragraph |
| Decisions | `qualification/ssds80/STAKEHOLDER-DECISION-2026-10-13-SSDS-8.0-WORKFLOW-LAYER.md` (`10f5ddc7`): item 143 (SD-241 to SD-247, SD-243's fail-closed interim and SD-245's preference); item 145 (SD-263, A13; SD-267); SD-229, SD-259, SD-287 (the frozen-system precedents) |
| Batch 11 | `qualification/ssds80/GATE-LIFT-STAGE-S-ROUND-SSDS-8.0.md` (`883d4903`), S-30: invariants (i)-(v) ("every design keeps"), and B-ii's owed tests with their mutant controls |
| A13 | `qualification/ssds80/PROPOSED-MANUAL-BATCH-2026-11-25-DRAFT.md` (`d064af1f`) §3.1; the Codex review of `5087e1e4` (N5 holder, N6 composition) and recheck of `b2dbaeda` |
| Model | `qualification/ssds80/models/cases_gl_review_x.py` (`db607679`) and `review_x_gl.py` (`b386e0d9`) (not `orchestrator/models/`, the path the request named) |
| Code read | `derivation/workflow.py` (`f093ea4c`), `derivation/items.py` (`7d88f096`), `derivation/briefing.py` (`95d7cce8`), `admission/legality.py` (`901a5423`), `admission/authorize.py` (`a0056bb0`), `dispatcher/schedule.py` (`364033f7`), `interface/render.py` (`8c64f9cd`), `derivation/history.py` (`00ec0e4a`, `ssds-derivation/31`) |
| Stopped cells | `test_gate_lift_g2r11_item_level.py` (`f840c629`), class `AdverseStopped` |
| Package | `workplans/active/SSDS-8.0-G2-L9G-3-4-HAND-BACK-DRAFT.md` (`05e6a44e`), R-NB1 and the three cells of §3.1 |

Scope is the smallest D4 that realizes the accepted row. It adds one derived obligation kind beside row 2 (a)'s
`REVALIDATE(lost)` and reuses the existing item-level `REVIEW`, discharge, Admission, Dispatcher and brief machinery.
There is no new component, record kind, wire field, schema, refusal code or system ID. Row 2 (a), row 1, row 3, §10.4's
routes and §13.7's waits are unchanged. PEM stays cold: this is a new bounded owner beside mature machinery, with no
replacement, recurrence, migration or memory-bound workplan.

## 2. SERIOUS CHALLENGE and stakeholder question

### 2.1 SERIOUS CHALLENGE SC-RR-1: which record is `lost` when the item-level answer was superseded

- **Owner and scope.** The earliest owner is Manual §10.2's sentence "after a partitioned item's adverse item-level
  answer `lost` is revoked by an upheld challenge" (A13.1). Catalogue §10.2's row ("whose answer `lost` is adverse and
  `REVOKED`") and register row 2 (b) ("a lost adverse one (`REVOKED`, ...)") carry the same wording.
- **Basis.** "Answer" is §10.3's term: the first acting judgment of its kind on the target, bound to the obligation or
  recorded by an authenticated human, and it is monotone. Row 2 (a) says explicitly that "the record revalidated is
  the live one: the answer, or, once it is superseded, its unsuperseded lost successor". Row 2 (b) says nothing about
  supersession. Admission lets an author, or the owner, supersede its own item-level review with another record of
  the same kind on the same target, adverse included (`authorize._supersession_authorized`). Read literally, three
  reachable histories go wrong:
  1. Adverse answer A1, superseded by its author's adverse A2, and A2 revoked. A1 is superseded and A2 revoked, so
     nothing adverse stands. A1 is not `REVOKED`, so no `REREVIEW` is derived, and A1 is adverse, so row 2 (a) derives
     no `REVALIDATE`. The item-level `REVIEW` stays answered and undischarged with no route. That is a strand, against
     Manual and catalogue §10.3.
  2. Passing answer P1, superseded by its author's adverse A2, and A2 revoked. Row 2 (a)'s live record is A2, adverse,
     so it does nothing. The answer is passing, so `REREVIEW` is not derived either. Another strand.
  3. Adverse answer A1, superseded by its author's passing P2, then A1 revoked and P2 revoked or stale. Row 2 (a)
     derives `REVALIDATE(P2)`, and the literal (b) derives `REREVIEW(target, A1)`: two routes for one loss.
  The model computes a live successor for the adverse leg too (`review_x_gl.route`). It looks only for a successor
  with the same outcome as the answer, and no member of batch 11's model is an adverse successor, so none of the
  three histories is a case. Batch 11's survey lists "supersession of a revoked review" as not examined.
- **Consequence.** Histories 1 and 2 are members that §10.3 calls defects and that SD-243's interim ("the item cannot
  pass by any derived route") would leave permanent after the build. History 3 is a second issued task for one loss.
  It costs a task and discharges nothing wrongly.
- **Discriminating evidence.** These are inferred from the rules as read, not yet observed. Slice 0 (§10) runs the
  three histories through signed Admission on `/1` and `/4` at the base, before any production change. If Admission
  refuses the superseding record, that history is unreachable and the challenge narrows to what remains.
- **Recommended resolution, for the owner.** Read `lost` as row 2 (a)'s live record: the answer, or once it is
  superseded, its unsuperseded successor, whatever that successor's outcome. Then histories 1 and 2 take
  `REREVIEW(target, live)` and history 3 takes only `REVALIDATE(P2)`. This changes accepted Manual wording ("answer"),
  so it goes through the Manual amendment route with a catalogue row edit, bound through a register revision. It is
  not a D4 reading.
- **Baseline kept meanwhile.** The build implements the literal text (R2 (4)). Slice 2 pins histories 1 and 2 as
  disclosed fail-closed strands and history 3 as a disclosed double route. These pins record the literal behaviour,
  not acceptance of it. Reopen R2 (4) when the owner answers.

### 2.2 Question Q-RR-1, for the stakeholder: `REREVIEW` on the frozen systems

`ssds-rules/1` to `/3` are frozen (SD-229, SD-259, SD-267, SD-287), and the register lets the detailing choose the
system ID (revision 12's build bullet; SD-229 "the ID's name is the detailing's"). This draft builds `REREVIEW` on
`ssds-rules/4` only (R11). On `/1`-`/3` the three adverse members therefore stay fail-closed strands permanently, not
only "until the amendment" as SD-243 put it. The F1 real-ledger default is `/1`. SD-267 and SD-287 each recorded a
comparable frozen-system defect as a known, accepted limitation by an explicit decision. **Question:** is the
`/1`-`/3` adverse item-level strand accepted as a known limitation of those systems, disclosed at L10, with cutover to
`/4` as the remedy? **Recommended: yes**, as SD-267. On those systems a human's signed unbound covering PASS on the
target remains the existing non-derived way to discharge the item-level `REVIEW`; it is unchanged and not new
authority. Until the stakeholder answers, the three `/1` completing cells stay `expectedFailure`, renamed to cite
Q-RR-1 (§6.2). They block only the `/1`-`/3` closure, not `/4` acceptance.

### 2.3 Findings routed to their owners (stale status text; no decision needed)

- **F-RR-1.** Revision 12's relabels are made. `d190b076` (gate-lift plan revision 223) relabelled the five cases and
  kept both interim companions `settled` as history. Same-family check: `CLEANUP223-CHECK-EAC60BA1-CLAUDE.md`, item 3
  holds. The Codex round-223 review found them warranted (`ROUND223-REVIEW-6BC12F2D-CODEX.md`). At the base,
  `run_models.py` exits 0 and `cases_gl_review_x` has 56 cases, 7 `proposed`, 0 misses (observed for this draft).
  Three texts still call them owed:
  - the register's revision-12 Evidence paragraph ("these relabels are still owed") and its history paragraph;
  - the hand-back draft's R-NB1 ("relabels reverted at revision 219 because that case missed");
  - the gate-lift plan's revision 219 "Owed" lines, which are history.
  Route the first to the G2 register owner's next revision and the second to the hand-back's next revision. Neither
  is edited here. See §7.
- **F-RR-2.** Row 2 (a) (`_item_level_revalidations`) was built 2026-11-23 on every system, before SD-267 and SD-287
  froze `/1`-`/3`. With R11, the passing leg runs on `/1`-`/4` and the adverse leg on `/4` only. This draft discloses
  the asymmetry (§9) and does not change it.

## 3. D4 readings

- **R1 Identity and shape.** The kind is `REREVIEW`. Its target is the item-level `REVIEW`'s own target, the type-3
  `{integrated: ITEM, of, at, changes}` object `ItemObligation.item_level_target` gives. Its parameters are
  `{lost: <record id>}`. Its identity comes from the existing `obligations.obligation_id` (rule id `ssds-rules/1#REREVIEW`
  under the existing convention, which no system changes). It is held by `REVIEWER` with `plan` the item's plan. Its
  contract is the existing default `Workflow.contract_revision`, `{system: REREVIEW, version: ssds-rules/4}`; there is
  no new wire key.
- **R2 Trigger, literal (SC-RR-1 baseline).** Derive it over the item-level `REVIEW` obligations
  `base_obligations` has found, the population row 2 (a) reads, when all of these hold:
  1. the system in force at the state's position is `ssds-rules/4` (R11);
  2. that `REVIEW` is not `DISCHARGED`, `DISCHARGED_PROVISIONAL` or `REFUSED`;
  3. its item resolves (`item_of_target`) and no part's outputs have moved (§13.7's wait, the same test row 2 (a)
     uses);
  4. `answer(o)` exists, is a `REVIEW` with outcome `NO_PASS` and `status1 == REVOKED`, and `lost` is that answer,
     whether it names no part or a part, a human's unbound record included;
  5. the item has no standing objection (`ItemObligation._objections` is empty);
  6. R5 does not suppress it.
- **R3 No answer kind.** `REREVIEW` is in neither `ANSWER_KIND` nor `INDEPENDENT`, so `answer()` is always None for it.
  Admission's step 7 `OBLIGATION_ANSWERED` (`Legality._frame_codes`) reads the bound obligation's answer and never
  fires for a record bound to `REREVIEW`. The item-level `REVIEW` stays answered by the revoked record (§10.3,
  monotone).
- **R4 Discharge through the existing predicate (W-SX1).** A re-review bound to `REREVIEW` is a `REVIEW` on the
  item-level target. `Workflow._answers`, `_qualifies` and `discharge` for that `REVIEW`, and
  `ItemObligation._composite_predicate`, already read every acting `REVIEW` on the exact target, bound or not, so a
  qualifying one discharges it "as §10.4 states". No discharge term changes. `REREVIEW`'s own discharge value stays
  `OPEN`, since it has no answer kind; a request never claims it, and it ends only by no longer being derived.
- **R5 Invariant (ii): no route around a pending challenge.** Do not derive `REREVIEW` while an otherwise-qualifying
  passing review on the target exists. That is a review that is unsuperseded, unvetoed, not `REVOKED`, not lost by
  `judgment_lost`, and passes `_qualifies`; its only failing term is an open challenge (`BLOCKED`, or `PROVISIONAL`
  outside an override). This is the same short-circuit `_item_level_revalidations` applies.
  - *Basis:* S-30 invariant (ii), which "every design keeps" (settled at revision 11); the model's route order
    (`_waits` before the item-level leg); the A13 review's N6.
  - *Chosen over derive-and-wait* because an obligation that is not derived makes Admission refuse a re-review bound to
    it (`OBLIGATION_NOT_DERIVED` or `AUTH_ENVELOPE`, §5). A derived but `WAITING` `REREVIEW` would admit the result of a
    task issued before the challenge opened, which is exactly a route around it.
  - *For the check:* the catalogue row lists three ends, and this is a fourth "not derived while" condition read from
    S-30. If the check reads it as an added end, this goes to the register owner.
  - A sibling that also fails a basis, context or uncertainty term, or is superseded, suppresses nothing (S-30 (ii)).
- **R6 Ends are state, not a latch.** Derivation is S3 (§10.1), so `REREVIEW` is derived again whenever R2 holds. With
  the same answer it has the same identity and its iterations accumulate under it. A re-review that later stops
  qualifying (revoked, stale with no part moved) re-derives `REREVIEW(target, lost)`, not row 2 (a)'s `REVALIDATE`,
  because (a)'s live chain starts at the adverse answer. A result bound to a `REREVIEW` that is no longer derived is
  refused by the existing codes (§5).
- **R7 Eligibility and independence.** `REREVIEW` joins `JUDGED`. It is dispatched to a judge, waits on "no eligible
  judge", and takes the existing missing-judge attention; §10.3 says it is dispatched only to a judge eligible for the
  answer it seeks. `judged_authors` and `domain_of` return those of the item-level `REVIEW` on `o.target`: the
  re-review judges that target, and "qualifying" means qualifying for that `REVIEW` (§10.4). `eligible_judges` then
  computes exactly as for that `REVIEW`. `REVALIDATE`'s own-author addition (§5.10 (d) route 1) does not carry over.
- **R8 Holder and preference.** The holder is `REVIEWER`, including for a human's lost adverse answer (catalogue row;
  A13 review N5 and recheck N5: SD-245's human clause constrains a holder already human). `Workflow.revoked_reviews`
  gains `REREVIEW`, with `o.target` as the work target, so `select_judge` prefers a judge other than the judge of every
  revoked review of the target and falls back to any eligible judge (SD-245). Eligibility is unchanged and the
  HUMAN-only filter does not apply. An eligible human takes the manual route with an unbound review on the target, as
  today. The selector's no-production-caller limitation survives.
- **R9 Brief.** It is a review brief (`REVIEW_BRIEF_KINDS`; the renderer's `REVIEW_KINDS`, with outcomes `PASS, NO_PASS`).
  It carries every revoked review's challenge and its `UPHELD` adjudication through the existing `Briefing.carried`
  path, which reads `revoked_reviews` (catalogue: "its brief carries the challenge and its upholding"). It names
  `target`, `lost` and the item. Its slots are the generic `JUDGMENT_SLOTS` (plus `missing_records` on schema 2), as for
  every judged kind outside `SYSTEM_SLOTS`, with no new contract table.
- **R10 A fresh adverse re-review.** A `NO_PASS` bound to `REREVIEW` is admitted (adverse reviews are exempt from row 3).
  It stands, so the item-level `REVIEW` reads `REFUSED` and `REREVIEW` ends. A no-part one takes route 4's
  `COORDINATE(plan)` and reaches the same `DECLINE` point; one naming parts takes those parts' routes (§10.4; S-30's
  owed tests). If it is later revoked, R6 applies: `REREVIEW(target, lost)` with the original answer as `lost`.
- **R11 System gating.** Derive it only on `ssds-rules/4`, at any schema. Earlier systems keep today's behaviour,
  following SD-229 ("earlier systems keep their refusals"), SD-259 (the gate producer on `/4`), and SD-267 and SD-287
  (`/1`-`/3` frozen). No new system ID: `/4` is the fixture-only system under development, and a `/5` for one derived
  kind would add a compatibility path for nothing.
  - *Why any schema:* `REREVIEW` adds no wire construct, so the schema-2 activation that A18 and A19 gate on has no
    effect here.
  - *Alternative for the check:* A19's `state.a19` predicate (activated schema-2 `/4`). It leaves `/4` schema-1
    fixtures byte-identical, at the cost of a second strand population on `/4`.
- **R12 Row 2 (a) untouched.** The legs share no identity. Under the literal reading both can fire in SC-RR-1's
  history 3. Nothing in (a) changes.

## 4. What is built where

| Owner (real) | Change |
|---|---|
| `derivation/workflow.py`, `Workflow.base_obligations` | append a new private `_item_level_rereviews(found)` after `_item_level_revalidations(found)`, realizing R1, R2, R5 and R11; reuse `answer`, `discharge`, `_qualifies`, `d.judgment_lost`, `item_of_target`, `ItemObligation._objections` and the outputs-moved test |
| `workflow.JUDGED` | add `REREVIEW`; not `ANSWER_KIND` or `INDEPENDENT` (R3, R7) |
| `Workflow.judged_authors` | a `REREVIEW` branch that reads the item-level `REVIEW` on `o.target` (R7); `domain_of` already returns the plan's domain from `o.plan`, as for that `REVIEW`, so it needs a branch only if a cell shows otherwise |
| `Workflow.revoked_reviews` | `REREVIEW` reads `o.target` (R8, R9); `select_judge` and `Briefing.carried` then need no change |
| `briefing.REVIEW_BRIEF_KINDS`; `interface/render.py` `REVIEW_KINDS`, `JUDGMENT_OUTCOMES` | add `REREVIEW` (R9) |
| Docstrings | the `workflow.py` module docstring's derived-kind list; `_item_level_revalidations` ("SD-243's adverse leg is deliberately unbuilt"); the test module docstring |
| `derivation/history.py` | `DERIVATION_VERSION` `ssds-derivation/31` -> **`/32`** (the next unused at integration); old checkpoints rejected |
| Admission, Dispatcher scheduling, `items.py`, schema, `roles`, `conformance` | **no change**; the cells confirm the existing paths (§5, §6) |
| Model | wording only (§7) |

## 5. Refusals (existing codes only)

| Boundary | Existing code or treatment |
|---|---|
| Result bound to a `REREVIEW` not derived at the request's base (ended, suppressed by R5, never derived on `/1`-`/3`) | `AUTH_ENVELOPE` (`authorize`: the envelope's obligation is not derived at the base) |
| Derived at the base but no longer at the head | `OBLIGATION_NOT_DERIVED` (request level) |
| Envelope role not `REVIEWER`, or contract not `{system: REREVIEW, version}` | `AUTH_ENVELOPE` |
| Kind or outcome outside the reviewer template; unqualified actor | `AUTH_ROLE_KIND`; `AUTH_ACTOR` |
| Passing re-review without a `content` entry on every unit of `W` | `REVIEW_BASIS_MINIMUM` (row 3, unchanged) |
| Passing review bound to the answered item-level `REVIEW` itself | `OBLIGATION_ANSWERED` (unchanged) |
| Duplicate result, ended task, missing result, stale basis | `OBLIGATION_RESULT_DUPLICATE`, `OBLIGATION_TASK_ENDED`, `OBLIGATION_RESULT_MISSING`, `STALE_BASIS` |
| Review bound to `REREVIEW` but on another target | admitted, inert: it judges nothing the item reads and the `REREVIEW` stays derived, as for `REVALIDATE(review)` today (disclosed, §9) |

No new refusal code is proposed; `checks.REASONS` and `SCHEMA2_GATE_REASONS` stay byte-equal (a check in RR-15). If
the build finds a boundary that needs a new public code, it stops and asks the code register's owner.

## 6. Acceptance cells (all owed; none executed by this draft)

### 6.1 Cells

Signed scratch Admission and the real derivation, Dispatcher and Admission owners only, with no seeded facts or
patched owners. `test_rereview_build.py` is a **proposed new** module; the others exist at the base.

| Cell | Required discriminator | Module |
|---|---|---|
| RR-1 P8 (no part) | `/4`: the revoked adverse no-part answer gives exactly one `REREVIEW(target, lost)`, `READY`, `REVIEWER`, the item's plan, contract `{system: REREVIEW, version: ssds-rules/4}`; `schedule.ready`/`issue` issue it; a covering independent PASS bound to it is admitted with no `OBLIGATION_ANSWERED`; the item-level `REVIEW` and the item read `DISCHARGED`; `REREVIEW` is gone; `answer(o)` is still the revoked record | `test_gate_lift_g2r11_item_level.py` (converted) |
| RR-2 part-naming | as RR-1 with `part=0`; the named part's predicate holds after revocation and nothing else re-derives the item-level review | same (converted) |
| RR-3 human adverse | a human's unbound revoked `NO_PASS`: holder `REVIEWER`, not `HUMAN`; `select_judge` does not choose the revoked human while another judge is eligible; an agent re-review completes | same (converted) |
| RR-4 fresh adverse re-review | a `NO_PASS` bound to `REREVIEW` is admitted; the `REVIEW` reads `REFUSED`; `REREVIEW` ends; no part: route 4 `COORDINATE(plan)`; part: that part's route; after its revocation, `REREVIEW(target, original answer)` returns, with the preference excluding both revoked judges | `test_rereview_build.py` |
| RR-5 invariant (ii) | a passing sibling (a human's unbound PASS, or a `REREVIEW`-bound PASS) under an open blocking challenge: no `REREVIEW`; a result from a task issued before the challenge is refused (§5); `DISMISSED` gives `DISCHARGED`; `UPHELD` re-derives `REREVIEW`, `READY`; `PROVISIONAL` outside an override listing `REVIEW` suppresses too; inside one the `REVIEW` reads `DISCHARGED_PROVISIONAL` and `REREVIEW` ends | `test_rereview_build.py` |
| RR-6 sibling lost for another term | a `BLOCKED` sibling that also fails a basis or context term, and a superseded `BLOCKED` sibling, suppress nothing: `REREVIEW` is derived | `test_rereview_build.py` |
| RR-7 moved outputs | a part re-integrates before, and separately after, the revocation: no `REREVIEW`, §13.7's wait, item `OPEN`; the new target's `REVIEW` is `READY` | `test_rereview_build.py` |
| RR-8 other ends | a human's unbound covering PASS on the target discharges the `REVIEW` and ends `REREVIEW`; a standing adverse objection on an earlier result ends it; once the item-level `REVIEW` is no longer derived (an AMEND or PARTITION answer to route 4 before revocation, or a new target), no `REREVIEW` | `test_rereview_build.py` |
| RR-9 chained history | revoke A, then `REREVIEW`, then replacement PASS P, then challenge P (open: no `REREVIEW`), then `UPHELD` (P revoked): `REREVIEW(target, A)` again, preference excluding A's and P's judges, and a third PASS completes; the `DISMISSED` branch completes with no new review; P stale with no part moved re-derives `REREVIEW(target, A)` and no `REVALIDATE(P)` (R6) | `test_rereview_build.py` |
| RR-10 supersession | adverse answer superseded by its author's passing successor S, S revoked: `REVALIDATE(S)` only (row 2 (a)), no `REREVIEW`; SC-RR-1's histories 1 and 2 pinned as fail-closed strands and history 3 as a double route, each labelled "SC-RR-1 interim" (§2.1) | `test_rereview_build.py` |
| RR-11 eligibility | eligible judges equal those of the item-level `REVIEW`; unknown authors: humans only; none: `WAITING` "no eligible judge" and the existing missing-judge attention; a non-independent PASS bound to it does not discharge; the preference never changes `eligible_judges` | `test_rereview_build.py` |
| RR-12 brief | the brief carries the `CHALLENGE` and `UPHELD` `ADJUDICATION` of every revoked review of the target; names `target` and `lost`; renders review outcomes; the conformance slots are `claims`, `findings` (plus `missing_records` on schema 2) | `test_rereview_build.py`, `test_interface.py` |
| RR-13 row 2 (a) on `/4` | `Passing` runs on the `/4` fixture with today's values; no `REREVIEW` appears in any passing member | `test_gate_lift_g2r11_item_level.py` |
| RR-14 frozen systems | on `/1`, `/2`, `/3` the RR-1 to RR-3 histories derive no `REREVIEW`; derived obligations equal the base's; the strand stays (premises pinned; §6.2 for the completing cells) | `test_gate_lift_g2r11_item_level.py`, `test_rereview_build.py` |
| RR-15 replay and cache | on `/4`, cold replay equals a warm checkpoint at heads before revocation, after it and after completion; `/31` checkpoints are rejected; no admitted record, wire grammar or refusal set changes | `test_rereview_build.py` |
| RR-16 model | `run_models.py` exits 0; `cases_gl_review_x` stays at 56 cases, 7 `proposed`, 0 misses; only wording changes (§7) | `run_models.py`, `test_gate_lift_l8e`, `test_gate_lift_l8g` |

**Mutant controls** (S-30: "each test carries a mutant control restoring today's predicate, which must fail"). Each
mutant must be killed by the named cells:

| Mutant | Must be killed by |
|---|---|
| m1, the interim (no `REREVIEW`) | RR-1 to RR-3 |
| m2, derived on `/1`-`/3` | RR-14 |
| m3, R5 dropped | RR-5, RR-9 |
| m4, outputs-moved test dropped | RR-7 |
| m5, standing-objection end dropped | RR-4, RR-8 |
| m6, `HUMAN` holder for a human's answer | RR-3 |
| m7, `REREVIEW` left out of `revoked_reviews` | RR-3, RR-9 (preference) and RR-12 (brief) |
| m8, `judged_authors` falling back to UNKNOWN | RR-11 |
| m9, derive-and-wait instead of R5 | RR-5's refusal of an early-issued result |

### 6.2 The exact `expectedFailure` conversion

`AdverseStopped`'s fixture (via `ItemLevelBuild`, `test_gate_lift_l9c.py`) governs `ssds-rules/1`, where R11 leaves
the strand. The conversion therefore has three parts:

1. **A test-local `/4` variant of `ItemLevelBuild`.** Build it in the way `_cutover_fixture.py` and
   `test_gate_lift_l8i_integration.SignedCarrier.SYSTEM` do. There is no production opt-in. If the item-level chain
   cannot be built on `/4`, slice 0 stops (§10).
2. **The class on `/4`.** `lost_adverse` keeps its premise up to the revocation (`REFUSED`, the named-part premise,
   revoke, the answer kept, `OPEN`, no `REVALIDATE`, no `READY` `REVIEW`). On `/4` it then asserts exactly one
   `REREVIEW`. `completing_route_owed` becomes `completing_route` with RR-1 to RR-3's assertions, the Dispatcher's
   `issue` included. `expectedFailure` is removed from `test_p8_completing_route_awaits_manual_10_2`,
   `test_part_naming_completing_route_awaits_manual_10_2` and `test_human_completing_route_awaits_manual_10_2`, renamed
   without "awaits", only once all three pass on `/4` and m1 fails them.
3. **A `/1` class.** It keeps the three fail-closed premises (`assertFalse(REREVIEW)` stays true there). Its three
   completing methods stay `expectedFailure` with reason "Q-RR-1". Once Q-RR-1 is answered yes, they become pins of the
   accepted limitation, as SD-267 relabelled the `/2` test; if it is answered no, a `/1`-`/3` build is a new detailing.

The hand-back's three "newly buildable" cells close on `/4`. Their `/1` counterparts are Q-RR-1's.

## 7. The owed model relabels and the interim companion

- **Why the relabels missed at gate-lift revision 219.** `_fail_under_interim` swaps the recommended design for the
  interim in `review_x_gl.DESIGNS` and recomputes every `settled` case except itself. Revision 12's five relabels (P8,
  the part-naming and human adverse members, `c66b_table`, and the post-amendment aggregate) compute the `Bii_adv`
  (`REREVIEW`) leg, which the interim lacks by construction. Once they were `settled`, exactly those five missed under
  the interim. The companion, whose expected value is `[]`, then listed them; `run_models.py` exited 1, which
  `test_gate_lift_l8e` and `test_gate_lift_l8g` refuse, so the edit was reverted. Revision 12 had said how the other
  companion reads ("kept settled as that history"), but not this one.
- **Already closed at the base (F-RR-1).** `d190b076` made the five relabels and kept both companions `settled` as
  history. It excluded the five from this companion's population (`REVISION_12`); its author checked that the excluded
  set is exactly the set that misses. It was checked by both families (§2.3). The build owes **no relabel and no
  population change**.
- **How the build closes the companion.** After the build, the code realizes the recommended design on `/4` and,
  pending Q-RR-1, the interim on `/1`-`/3`. Both companions' why-texts and the module docstring say "the code realizes
  the interim until row 2 (b) is built". The build replaces that clause with the system split ("on `/1`-`/3`, frozen;
  on `/4` since <build commit>"). That is wording only, with RR-16 required. The model still qualifies no code
  (DS-001); RR-1 to RR-15 qualify the build.

## 8. Replay, F1 and real-ledger limits

- `/4` is fixture-only and never the production default. The real ledger runs `/1`, where R11 derives nothing new. F1
  is not widened, and no transformation or item-level review target reaches the real ledger (revision 11).
- There is no wire, record, schema or code-set change, so every existing ledger stays readable as it was.
- Derived state changes only on `/4` ledgers that hold a revoked adverse item-level answer. S3 recomputes it, and no
  admitted entry is rewritten. The cache bump rejects older checkpoints.
- Signed scratch fixtures that pin derived obligations are regenerated, never relabelled. Older receipts keep their
  build identity.

## 9. L10 disclosures

1. Q-RR-1: the `/1`-`/3` adverse strand, an accepted known limitation if Q-RR-1 is answered yes; until then, a
   disclosed open item. Remedy: cutover to `/4`.
2. SC-RR-1's interim: histories 1 and 2 are strands and history 3 a double route on `/4` until the owner answers.
3. F-RR-2's asymmetry: the passing leg runs on all systems, the adverse leg on `/4` only.
4. No iteration budget bounds `REREVIEW` re-dispatch when admitted re-reviews never qualify (a review on another
   target, a non-independent PASS, or repeated revocation). This liveness limit is the one `REVALIDATE(review)` has;
   the principal routes are unchanged.
5. SD-245's selector still has no production caller.
6. Revision 11's L10 entry for row 2's adverse leg ends at the build, for `/4` only.

## 10. Slices and checks

- **Slice 0: probe, test-local, no production change.** Build the `/4` `ItemLevelBuild` variant. Run `Passing` and the
  `AdverseStopped` premises on `/4` at the base; they are expected to equal `/1`, with the three completing cells
  still failing. Run SC-RR-1's three histories through signed Admission on `/1` and `/4` and record the derived
  obligations. *Stop* if the item-level chain is unreachable on `/4`; that reopens R11. If a history is refused at
  Admission, report SC-RR-1 narrowed.
- **Slice 1: derive, issue and complete.** §4's derivation, the kind registrations, `revoked_reviews`, the brief and
  renderer, and the cache bump. Cells RR-1 to RR-3, RR-11 and RR-12, with mutants m1, m6, m7 and m8.
- **Slice 2: ends and composition.** Cells RR-4 to RR-10 and RR-13, with mutants m3, m4, m5 and m9.
- **Slice 3: compatibility and closeout.** Cells RR-14 to RR-16 and mutant m2; §7's wording; the full SSDS suite (one
  process at a time), `run_models.py`, `git diff --check`; records filed in `qualification/ssds80/`.
- **Checks.** The build author's report. A same-family check of each slice, or of the assembled build. A cross-family
  review of the assembled build: "both families' checks", per revision 12. A required check that is not executed
  blocks acceptance; an `expectedFailure` never stands in for one.

**Non-goals.** No Manual, catalogue or register text. No change to row 2 (a), route 4 or §13.7. No new code, budget or
system ID. No production caller for the selector. No real ledger or F1. No anticipation of SC-RR-1's answer.

**Reopen triggers.**
- SC-RR-1 answered: R2 (4) follows the owner's text, and RR-10's pins become positive cells.
- Q-RR-1 answered no: a `/1`-`/3` build is a new detailing.
- The item-level chain is unreachable on `/4`: R11 reopens.
- A boundary needs a new refusal code: the code owner decides.
- The check reads R5 as an added end: the register owner decides.

No D1 or D2 meaning is used or judged. The records named here are synthetic signed fixture trajectories for
developers and reviewers.
