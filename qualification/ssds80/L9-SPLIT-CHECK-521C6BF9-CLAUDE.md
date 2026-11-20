# Same-family check of gate-lift plan revision 179 (L9 surveyed and split)

Reviewer: an independent Claude subagent, under governing SSDP 7.2.1. Read-only. Clone `l9`, branch `claude/l9-split`,
subject `git diff 50a8b284 521c6bf9`: the plan `workplans/active/SSDS-8.0-G2-GATE-LIFT-PLAN.md` (P below) §4.11
(P:6787-6924), the L9 row (P:169), §6's template-5 line (P:6983-6985), the status prefix (P:6) and §9's revision 179
entry (P:7090-7107). The three surveys (`qualification/ssds80/L9-SURVEY-{A,B,C}-50A8B284-CLAUDE.md`, SA/SB/SC below)
were read only as evidence for the plan's claims.

## SERIOUS CHALLENGE

None. None of the five survey candidates is a SERIOUS CHALLENGE that routing wrongly bypasses (item 4 below). B1 is
a defect in R193's premise and in its reconciliation with accepted text. It is not a challenge to accepted authority.

## Verdict: NO-PASS

One blocker (B1). The rest of the revision holds. Every one of the 66 gap IDs is assigned, answered or withdrawn,
and the headline facts (C9-G1, the A9-G14 withdrawal, R198's code discrepancy, §6's corrected line, "66 gaps") check
out against the code. The repair is a text change to R193 and to its L9e consumer. It needs no new survey.

## Blockers

**B1. R193 rests on a false premise and drops an accepted reading (F67).** P:6828-6833; consumed by L9e (P:6861).
Earliest owner: the plan author, in R193's text, before L9e is detailed.
- **The premise.** R193 says that on `/1` and `/2` "suspension there would suspend for good", because no
  `HUMAN_DECISION` can answer a blocking report's attention.
  - The resume gate built at L8m is `/3`-only. `orchestrator/src/ssds/dispatcher/journal.py:90` reads
    `blockers = resumption_blockers(...) if attention_active(workflow.s) else ()`. Its docstring (`:79-84`) says:
    "under `/1` and `/2` resuming is as at the baseline".
  - `tests/ssds/test_gate_lift_l8m_routes.py:385-407` (`ResumeGate1`, run here: OK) suspends a task on `/1`. The
    predicate names a blocking `HUMAN_QUESTION`, and the task still resumes.
  - So a `/1` suspension is not "for good" as built.
- **Where the premise came from.** Survey A's SC-A1 (SA:126, SA:174-183) cites L8m build review N2
  (`L8M-BUILD-REVIEW-8FF984A4-CLAUDE.md:82-89`, "applies `resumption_blockers` on every system"). Repair `635acbdf`
  fixed that, so the citation is stale at `50a8b284`. Survey C states the code correctly (SC:190-194: "On `/1` and
  `/2`, `resume` is ungated ... a trigger there would suspend a task with no real wait, or, if gated, a task that can
  never resume").
  - §4.11's "Corrections to the surveys" (P:6804-6816) corrects A9-G14 but not this.
  - R193's "not a SERIOUS CHALLENGE" argument ("§15.3, SD-212, SD-218 and R30 are each coherent") answers the
    joint-unrealizability claim with individual coherence, and relies on the stale horn.
- **The accepted text R193 omits.** Phase F reading F67 (`workplans/active/SSDS-8.0-G2-PHASE-F-PLAN.md:686`):
  "A `BLOCKER` suspends a task, whose journal entry is resumed by identity once its coordination decision is
  admitted." `Journal.suspend`'s docstring still cites it (`journal.py:71`).
  - On `/1`, a `BLOCKER`'s resumption by coordination decision is realizable, so F67's trigger is not unrealizable
    there.
  - R193's "the Dispatcher keeps today's behaviour" on `/1` and `/2` leaves F67's accepted trigger unbuilt for good.
    It neither cites F67 nor says it is superseded.
- **Why this blocks.** L9e builds "the suspension trigger under R193", and L10 would disclose the `/1` and `/2` gap
  on this wrong ground.
- **The repair.** Restate R193 on the built gate (`/1` and `/2` resume ungated). Then either:
  - realize F67's `BLOCKER` suspension on `/1` and `/2`, resumed on its coordination decision; or
  - state why SD-212 and R189 displace F67 there.

  Either way, disclose the result. A `/3`-only trigger stays a legitimate D4 interim if it is argued on the true
  premise: R181's system gating, and F1 keeping `serve` observe-only. It does not need the stakeholder unless the
  author chooses to narrow F67.

## Notes

- **N1. R193's not-a-challenge sentence** (P:6832-6833). Argue that `/1` and `/2` deliberately lack the
  attention-answer path (R181, R30, R82, SD-202's system gating). Saying each rule "is coherent" does not answer
  "jointly unrealizable". This folds into B1's repair. Owner: the plan author.
- **N2. B9-G19 is mis-assigned to 7b-ii** (P:6865, P:6850).
  - B9-G19 is "add `ENACTMENT_CUTOVER` and `ENACTMENT_ROLLBACK` at their boundaries".
  - 7b-i already emits `ENACTMENT_CUTOVER` (P:6864), and 7b-iii emits `ENACTMENT_ROLLBACK` (P:6866). R198's "with
    7b-ii, beside `ENACTMENT_CUTOVER` and `ENACTMENT_ROLLBACK`" reads as if those two land at 7b-ii too.
  - Fix: assign each token to the part that first emits it. Owner: the plan author (L9a).
- **N3. R198's deferral is sound but has an unstated consequence** (P:6845-6850).
  - The claims check out:
    - L8k's detailing (`SSDS-8.0-G2-L8K-DETAILING-DRAFT.md:17`) and R160 (P:~6136) allocate `ENACTMENT_FRAME`,
      `ENACTMENT_RELEASE` and `REF_MODE` to L8k;
    - none of the three occurs in `src/` or `tests/`;
    - no L8k or L8KLN record notes the change.
  - "Nothing admitted wrongly" rests on code reading, not a negative test. The refusals come from
    `transition_problems` (`mode_moves.py:120-155`, lifecycle `EntryInvalid`) and `move_approval_code` (`:170-196`).
    R198 cites only the latter. A NATIVE-sided form is `SCHEMA_RECORD` (`schema.py:818-819`), per R157's interim.
  - Deferring to 7b-ii is not an L8k blocker: everything fails closed and nothing reaches a real ledger. But:
    - L9a's index cites each settled Stage S case's expected value (A9-G26). S-5's non-NATIVE cases that expect
      these tokens, such as `cases_a11_model.py` `frame_checked_whatever_the_modes`, will then not match until 7b-ii.
      §4.11 should say they are reported unmatched until then.
    - It should also say when L8k's receipt note is written: now, or at 7b-ii.
    - Repairing it now through the repair pattern would be cheaper than waiting behind 7a and 7b-i.
  - Owner: the plan author (L9a).
- **N4. A §5 case and a PEM row are not named in any part.** Owner: L9a (the index).
  - §5 group 4's `8a75346` N2: SA:66 owes "the PENDING-before-restart element is not asserted ... L9 (assert)". L9d's
    group-4 list omits it.
  - PEM #9: SA:94 asks L9 to cite "refused while READABLE" as a reading, an admitted `INCOMPLETE`. L9d's PEM list
    skips #9, and only template 5 reaches L9c.
  - L9a's index will probably catch both, but neither is assigned.
- **N5. The §5 rerun through `serve`'s submitter was dropped.**
  - Survey A's L9e step (SA:168) says: "Then rerun §5's integrating cases through `serve`'s submitter where that
    changes the owner". C9-G10's "Owed: realizing §5's Dispatcher-driven cases at the real owner" (SC:229) says the
    same.
  - L9d runs before L9e, and nothing after L9e reruns them.
  - State whether explicit compositions are the real owner for those cases (A9-G1's reading), or add the rerun.
    Owner: L9a (A9-G1) or L9e.
- **N6. Survey B's 7b closure conditions are not carried in §4.11.** Each is reachable only through the gap ID or the
  survey. Owner: the plan author; L9g's disclosure list.
  - SB:499-502: after a cutover, cases whose expected value depends on SC-G2's `P` are reported unexecuted, and L10
    discloses them.
  - SB:446-449: B9-G15's "stop Admission for the affected scope" reading may go to the Manual owner. P:6920 lists
    only S-25, S-26 and S-28 as sources of Manual questions.
  - Lesser items: B9-G8's GR29 ruleset constraint and `rid_G(s)`, and survey A's "A10 line 314 labels A10-R4 case
    21" text finding.
- **N7. L9c's wait serializes more than it needs to** (P:6859, P:6908).
  - C52 is asked only "after batch 10's cases", and L9c waits on C52. So the type-3 admission and the real-ledger
    argument (C9-G1), which need neither, wait on all of batch 10. L9d's item-level cases then wait as well.
  - Asking C52 early, or splitting L9c, would cost less. This is a scheduling choice, not an error.
- **N8. §6's line is imprecise for template 5** (P:6983-6985). It says type-3 reviews "and template 5 on them" are
  refused "until L9c". L9c's row says template 5 waits on S-28 and "fails closed meanwhile". The line should say
  "until L9c, and template 5 until S-28".
- **N9. Independence claim** (P:6870-6871). "L9d's group 4 and PEM halves" leaves out L9d's third group (groups 2, 3
  and 5). It does not say whether that group needs L9c. Chain class needs an upholding on some judgment, so name its
  target type. Otherwise L9a, L9b and L9f starting together holds: none reads another's output. L9e before 7a is
  conservative but sound.
- **N10. Status prefix** (P:6). It does not say that revision 179's same-family check is owed. §9 (P:7106) says so.

## The six checks, in brief

1. **Completeness.**
   - Gap IDs expanded from the table: A9-G1..G27, B9-G1..G22 and C9-G1..G17 all appear. Only A9-G14 is withdrawn,
     with its reason, and its definition half moved into L9a.
   - A9-G10, G13 and G22 appear twice (an L9a text fix and an L9d run), which is consistent.
   - Earlier L9 obligations in P (P:109, 169, 971-975, 1172, 1483-1488, 2838, 3098, 3791, 4125, 4800, 4827, 4834,
     4865, 4878, 4894-4895, 5911, 6056, 6078, 6138, 6778-6784, 7180, 7229, 7302, 9127) are all covered, except as in
     N4-N6.
   - P:109 and P:4930 still say "L9 hands back only 7b". That is the B9-G21 residue, which L9a owns.
2. **Facts.**
   - C9-G1: `engine.py:2003` holds only `triple` and `transformation`. `gated` is system-independent (`:2239-2265`).
     `test_phase_f_step6c.py:244-245` asserts the refusal (run: OK). `workflow.py:764-766` and `items.py:1020-1035`
     derive the obligation. Confirmed.
   - A9-G14: `test_gate_lift_l7e.py:795-848` `Seventeen` reviews `x` through `reviewer_request(x, ...)` before
     integration (run: OK). The withdrawal is correct.
   - R198: confirmed, see N3.
   - §6's line: correct, see N8.
   - 66 = 27 + 22 + 17, the gaps the surveys found. Five candidates: SC-A1, SC-A2, SC-C9-1, SC-cand-1 and SC-cand-2.
3. **Readings.**
   - R193 fails as written (B1).
   - R194 is faithful: SR:1316-1322, "Unchanged: route 3 for transformation `REVIEW` ... goes to that batch as a
     question".
   - R195 is faithful to SC:261-270 and `human_carrier.py:83-85`. Converting the trigger to a disclosure is within
     D4 authority.
   - R196 gives an owner of record (L9d), and keeps the no-plan refusal (`:80-82`) as a disclosure. Within D4.
   - R197: moot, as stated.
   - R198: sound, with N3.
   - None claims beyond evidence, except R193's premise and R198's code-reading claim.
4. **SERIOUS CHALLENGE routing.**
   - SC-A1: its premise is stale (B1). On the true premise it is a scope choice inside SD-218, not a challenge.
   - SC-A2: already the stakeholder's in the SD-120 batch. Routing it there is correct.
   - SC-C9-1: conditional. Whether two uncertainties can be outstanding is undetermined. S-28 tests that first,
     template 5 fails closed meanwhile, and the stakeholder's SD-146 ownership is named. This is proportionate, not
     a bypass.
   - SC-cand-1 and SC-cand-2: catalogue and register-row ambiguity. G2 workplan §5.6 sends "a register row that
     fails at its real owner, or a needed behaviour with no row" to Stage S. A Manual question is conditional,
     correctly.
5. **Order.** Sound, except for N2 (token placement) and N7 (over-serialization). 7a after L9f and L9e, then
   7b-i, 7b-ii, 7b-iii and 7b-iv, match SB §5 and its dependencies (B9-G13 on G3, G5, G7 and G9; 7b-iii on S-25).
6. **Representation.**
   - No mandatory blocker or decision from the surveys is lost, except as in N4-N6.
   - The survey records are linked, so each gap ID resolves.
   - B1's stale premise is the one misleading statement.

## What I ran and did not examine

- **Ran** read-only from the clone's `orchestrator/` with the named interpreter:
  - `tests.ssds.test_gate_lift_l7e.Seventeen` (1 test, OK);
  - `tests.ssds.test_phase_f_step6c.Gate.test_what_phase_f_does_not_yet_accept` (OK);
  - `tests.ssds.test_gate_lift_l8m_routes.ResumeGate1` (1 test, OK).
  - The clone's `git status` was clean before and after.
- **Read:** the whole subject diff; all three surveys; the cited code (`engine.py` `_ACCEPTED` and `gated`, the
  MODE_TRANSITION branch; `workflow.py:170-186, 320-340, 755-770, 1528-1537`; `items.py:1012-1037`;
  `journal.py:60-110`; `attention.py:102-106, 555-590`; `mode_moves.py:120-200`; `human_carrier.py:74-90`); R160;
  F67; G2 §5.6; SD-185, SD-212 and SD-218; the L8k detailing line 17; L8m review N2; and P's §5, §6 and L3 L9 list.
- **Not examined:**
  - the Manual and catalogue §19 text directly (I relied on the surveys' quotations);
  - the Phase G plan's step 7a and 7b text;
  - each survey line citation beyond those listed;
  - whether a `/1` `BLOCKER` actually derives an answerable `COORDINATE` (inferred from F67 and
    `resumption_blockers`, not probed);
  - whether R198's "every such request is still refused" holds for each case (not probed);
  - real ledgers;
  - the full suite.

## Required answers

- **Report your material findings, including from any tools or agents you launched, or state that you have none.**
  - B1: R193's premise is false at `50a8b284`. `/1` and `/2` resume is ungated (`journal.py:90`, `ResumeGate1`).
    R193 also omits Phase F reading F67, whose `BLOCKER` suspension is realizable on `/1`.
  - Notes N1-N10 as above.
  - No agents were launched.
- **Did your work, including any tools or agents you launched, produce, run or review realized results or prepare
  gate evidence? If so, give your null envelope: what you examined and what material areas you did not.**
  - I ran three existing committed tests read-only, all OK, to confirm code-state claims. That is not gate evidence,
    and I prepared none.
  - The envelope is the "What I ran and did not examine" section above. Not examined there: Manual and catalogue text
    directly, the Phase G plan's step 7 text, probes of F67 on `/1` and of R198's refusals, real ledgers, and the
    full suite.
- **Did your work, including any tools or agents you launched, evaluate more than one analysis, pipeline,
  preprocessing, model or parameter variant, including changes made after seeing results, even bug fixes? If so,
  give count and kind, selection criterion and data including held-out reuse, and lineage including delegated or
  resumed work, without double-counting overlapping trials; where earlier history is unavailable, a known lower
  bound, unknown interval and claim limit.**
  - No. It was one read-only review pass, with no variants, selection, fixes, or delegated or resumed work.
