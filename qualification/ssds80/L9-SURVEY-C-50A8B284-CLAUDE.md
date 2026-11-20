# L9 survey C: design and D4 items carried to L9 by L8's parts, C39 and the F-S24 repairs

Read-only survey at HEAD `50a8b284` (branch `ssds-8.0-graph-native-architecture`, which contains F-S24c's
`derivation/context.py`). Governing protocol: SSDP 7.2.1. No tracked file was changed. Repository text was read as
data. Paths are relative to the repository root. `src/` means `orchestrator/src/ssds/`, and `tests/` means
`orchestrator/tests/ssds/`. "Plan" means `workplans/active/SSDS-8.0-G2-GATE-LIFT-PLAN.md`, and "SD record" means
`qualification/ssds80/STAKEHOLDER-DECISION-2026-10-13-SSDS-8.0-WORKFLOW-LAYER.md`.

**Search.** I grepped "L9" in the plan (53 hits), in `qualification/ssds80/*.md` (115 hits across 50 files), in
every `SSDS-8.0-G2-L8*-DETAILING-DRAFT.md`, and in the integration design and handoffs. I also grepped
"revision 168", "to L9", "N1", "_own_units", "template 5", "integrated" and "provisional". I then read the code
each item names.

**Tests.** None were run. The prescribed interpreter `/tmp/claude-1000/ssds-runtime-20261115/bin/python` no longer
exists; per the user's memory it is rebuilt after a reboot. System `python3` (3.10) errored on import in all three
modules I tried, before any test ran. So every code-state claim below comes from reading code, not from running it.

---

## Headline finding (C9-G1): no Admission path accepts an item-level or integrated-result review

This is wider than the L9 list's "template 5 on item-level and integrated-result reviews".
- `_ACCEPTED["REVIEW"] = {"triple", "transformation"}` (`src/admission/engine.py:2003`).
- `_shape` has no `integrated` shape (`engine.py:2100-2119`), so `supported_target` is false and `gated` refuses
  any `REVIEW` whose target is `{integrated: ITEM | JOINT_INVARIANT | HIGH_CONSEQUENCE, ...}`
  (`engine.py:2231-2267`).
- A test pins this: `tests/test_phase_f_step6c.py:242-245` asserts that `("REVIEW", {"integrated": "ITEM", ...})`
  is gated.
- Derivation still issues the obligation. `Workflow.obligations` derives `REVIEW(item.item_level_target)` for a
  partitioned item (`route == "item-level-review"`) or one with `carried_review_owed`
  (`src/derivation/workflow.py:764-766`; the target is built at `src/derivation/items.py:1020-1035`).
- **Consequence:** on every system, such an item's item-level review obligation can be derived but never answered.
- **The plan's stated reason is stale.** Plan §6 (line 6843) and L3's fail-closed paragraph (line 1226) say
  template 5 is "unreachable until L9 (each needs an integration)". Since L7e, integrations exist on scratch
  ledgers. What actually blocks these reviews is the gated record shape, and §6 has no line for it.
- **Every other integrated-target item below depends on this one.** N1, the scope grammar, `_own_units` and
  template 5 matter only once such a `REVIEW` can be admitted.

---

## Items

Each item gives:
- **Source**: where it is carried;
- **Owed**: what is owed;
- **Decision**: its decision status;
- **Code**: the current code;
- **Tests**: the current tests;
- **Authority**: whether accepted authority already fixes it;
- **Depends**: what it depends on.

Items marked **[disclosure-only]** are owed to L10's disclosures unless L9 evidence triggers a revisit.

### A. Integrated-result reviews (F-S24b/F-S24c's N1 and the L9 list's template 5)

**C9-G1. Admitting item-level and integrated-result `REVIEW`s.** (The headline above.)
- **Source:** plan L9 list, lines 971-975 ("template 5 on item-level and integrated-result reviews (each needs an
  integration)"); plan §6, line 6843; plan line 1226; integration design lines 1486-1487 ("Not designed here, by
  scope: ... template 5 on integrated reviews (L9)").
- **Owed:**
  - Admit the `integrated` target shape for `REVIEW`.
  - Add step-2 references: `of` is the item's work key, `at` and `changes` equal the derived target
    (`items.py:1034-1035`), and `JOINT_INVARIANT`'s `of`/`at` are checked (`workflow.py:1350-1351`).
  - Correct §6's line.
- **Decision:** none. Only the L9 list names this, and only through template 5.
- **Code:** as in the headline. The obligation's answer must equal the derived target exactly
  (`workflow.py:1344-1345`). The authors are the parts' output authors (`workflow.py:1702-1708`).
- **Tests:** only the gate (`test_phase_f_step6c.py:242-245`). The judgment-level tests use hand-built `History`
  fixtures that skip Admission (`tests/test_judgment.py:113`, `185-195`, `248`; `tests/test_gate_lift_f_s24b.py`,
  for example lines 34, 89-175, 235).
- **Authority:** catalogue §3.4 target type 3 and Manual §5.10 (b) fix the record and its `W`. This is D4 work.
- **F1 caution:** `REVIEW` is in `_BOUNDARY_KINDS`, and F1 does not read a `REVIEW`'s target (plan lines 981-983).
  L9 must give the R25-style argument that a real ledger cannot admit one: no integration exists there, so the
  step-2 references must refuse. That argument has to be built and tested, not assumed.
- **Depends:** nothing upstream. G2-G5 depend on it. §5's item-level cases (survey A) need it.

**C9-G2. N1: an integrated target's `scope` is not checked against the item revision's write scope.**
- **Source:**
  - plan line 7021 ("N1, to L9");
  - plan lines 4865, 6954-6955 and 6986;
  - `qualification/ssds80/F-S24B-REPAIR-SSDS-8.0.md:166-168` ("L9 owes the check, or a disclosure");
  - `F-S24C-REPAIR-SSDS-8.0.md:66-68`;
  - `F-S24B-REVIEW-3EDC764B-CODEX.md:137` (listed there as not examined).
- **Owed:** a check, or a disclosure.
- **Decision:** none. It is a D4 carry.
- **Code:**
  - `Judgment._target_work` reads `target.get("scope")` unchecked for every integrated target
    (`src/derivation/judgment.py:709-718`).
  - The derived item-level target carries no `scope` (`items.py:1034-1035`), and an answering `REVIEW` must equal
    it (`workflow.py:1344-1345`). So the scope can only come from a non-answering `REVIEW` that carries one. That
    scope still feeds reach, independence and `judged_units`.
  - Without a scope, `W` is every unit of the item's same-key work (`judgment.py:83-84`). That is close to the write
    scope, except for unowned content (SC-F1).
- **Tests:** `test_gate_lift_f_s24b.py:89-175` sets a scope by hand on the `History` path. No test compares it with
  the item's write scope.
- **Authority:** §5.10 (b) fixes equality. This is D4: refuse a mismatch at step 2, for example `REF_TARGET`, or read
  "absent for `ITEM`" and refuse any scope given (that reading meets G3).
- **Depends:** G1 and G3. It also meets SC-F1's interim, because `W` under a scope decides unowned-content authorship
  (`judgment.py:69-97`).

**C9-G3. The integrated target's `scope` grammar.**
- **Source:**
  - plan line 6969 ("The integrated target's `scope` grammar goes to L9 with N1");
  - `F-S24C-REPAIR-SSDS-8.0.md:62-66`;
  - `F-S24C-REPAIR-CHECK-DCCBB149-CLAUDE.md:50-57` (N3);
  - `F-S24B-REPAIR-SSDS-8.0.md:293-300`.
- **Owed:** a grammar decision.
- **Decision:** open. Widening is an in-place schema-1 change, which needs the stakeholder's confirmation (precedent:
  SD-146, SD-187).
- **Code:** `INTEGRATED = shape({...}, {"scope": list_of(is_unit)})` (`src/ledger/schema.py:145-146`). A contract's
  write scope may hold prefixes or nested paths, but this field takes only unit names.
- **Tests:** none.
- **Authority:** it fixes that the scope equals the write scope, not this grammar. Two choices:
  - (a) Widen the grammar. This needs the stakeholder.
  - (b) Recommended reading: as F-S24c did for the binding, `ITEM` targets omit `scope` and `W` is derived. This
    needs no schema change, provided G2 then refuses any scope given. If refusing a present optional member counts
    as a schema narrowing, that is itself a confirmation question.
  - The scope's meaning on `JOINT_INVARIANT` and `HIGH_CONSEQUENCE` targets still needs a reading.
- **Depends:** G1. It decides G2's form.

**C9-G4. `_own_units` adds an integrated target's raw `scope` entries.**
- **Source:** `F-S24B-REPAIR-SSDS-8.0.md:303-304`; `F-S24C-REPAIR-SSDS-8.0.md:66-68`;
  `F-S24B-RECHECK-5C9376F6-CLAUDE.md:58`.
- **Owed:** carried "to L9 with N1". It currently fails closed.
- **Decision:** none.
- **Code:** `judgment.py:507-528`; the raw `target.get("scope", target.get("units"))` is read at lines 522-524. It
  fails closed through `_about_d1_d2` (`judgment.py:899`).
- **Tests:** none specific.
- **Authority:** D4. Read the scope through G2/G3's derived scope and the containment rule.
- **Depends:** G2 and G3. Low priority.

**C9-G5. Template 5 on item-level and integrated-result reviews.**
- **Source:** plan line 972; plan line 6843; the accepted L2e reading at plan lines 798-800 ("An item-level review
  carries each enactment's uncertainty, unless a passing review of that transformation records the same ...
  Joint-invariant and high-consequence reviews do not carry it"); S-10 item 5
  (`qualification/ssds80/GATE-LIFT-STAGE-S-S10-DRAFT.md:325-327`: "naming that result's cause", singular).
- **Owed:** Admission's template-5 check for these reviews.
- **Decision:** the L2e reading is accepted plan text. SD-146 fixes `memory_uncertainty` as one `{obligation, cause}`
  object.
- **Code:**
  - `memory_refusals` checks only `"transformation"` targets (`src/admission/legality.py:438-441`).
  - `Briefing.memory_uncertainties` already lists several items for an `ITEM` brief
    (`src/derivation/briefing.py:440-478`).
  - The schema member is a single object (`schema.py:377-379`, `427`).
- **Tests:** none at Admission. Briefing coverage is in the L2e tests.
- **Authority:** it fixes which uncertainties are owed. It does not fix how one record carries more than one. That
  case is unrealizable unless at most one is outstanding. See **candidate SERIOUS CHALLENGE SC-C9-1** below.
- **Depends:** G1, and SC-C9-1's routing.

### B. The conformance scope observation (F-S24c)

**C9-G6. Conformance derives a change's contract scope from the evaluating state's part share, not from the share at
issue.**
- **Source:** `F-S24C-REPAIR-SSDS-8.0.md:100-102`; `F-S24C-REPAIR-CHECK-DCCBB149-CLAUDE.md:102-107` ("Whether it
  can diverge from the owner's issue-time share after a later partition is unexamined"); plan lines 6972-6973.
- **Owed:** examine, then test or repair.
- **Decision:** none.
- **Code:**
  - `Conformance.contract` restricts to `self.w.items.of(obligation).share` in the workflow it is evaluated in
    (`src/derivation/conformance.py:322-337`).
  - R41's owner derives the scope at the envelope's issue position (`Workflow.historical`;
    `src/derivation/context.py:84-109`).
  - The two can diverge after a re-partition of the part between issue and evaluation.
- **Tests:** none target the divergence. `tests/test_gate_lift_f_s24c.py` covers R41's readers only.
- **Authority:** probably D4. The docstring reads "the contract at the task's basis", and Manual §14.1/§13.7 name the
  basis. If the Manual leaves "basis" open for a re-partitioned part, a Stage S case is needed. Start with a probe.
- **Related, not owed at L9:** the check's N5, that `context._issue_position` duplicates
  `conformance.envelope_position` (`conformance.py:139`), is a "later cleanup". Doing it with G6 is natural.
- **Depends:** nothing. Independent and small.

### C. The Dispatcher's blocking-report runtime (L8m R189, SD-218, revision 168's L9 list)

Revision 168's L9 list (plan line 7076) has the suspension trigger and new-attempt execution. Revision 169 (plan
line 7070, draft line 647) adds re-suspension after an answer's loss. SD-218 (SD record line 1557): "go to L9's
Dispatcher real-owner work, disclosed at L10. Until then, SD-212's resumption clause is not reported as realized end
to end." R189 (plan line 7095; `SSDS-8.0-G2-L8M-DETAILING-DRAFT.md:411-449`, 581, 593) records that no production
path suspends a task on a blocking report.

**C9-G7. The suspension trigger.**
- **Owed:** the Manual §15.3 row "any blocking report suspends the raising task", at the Dispatcher.
- **Decision:** SD-218 carries it, and SD-219 widens "blocking" to every acting serious `CHALLENGE`.
- **Code:**
  - `Journal.suspend` exists (`src/dispatcher/journal.py:70-76`), but nothing in `src/` calls it (grep: no callers).
  - Its docstring (reading F67) says "on a `BLOCKER` its coordination decision answers". That is narrower than R189's
    blocking set in `resumption_blockers` (`src/derivation/attention.py:557-590`), so a D4 alignment is owed.
  - Natural sites are `Collector.complete` (`src/dispatcher/collection.py:122-138`) or the serve pass
    (`src/cli.py:294`), which is observe-only under F1.
- **Tests:** a directly journaled suspension only (`tests/test_phase_f_step8c.py:114`;
  `tests/test_gate_lift_l8m_routes.py:233-395`, `ResumeGate`, `ResumeGateChallenge`, `ResumeGate1`).
- **Authority:** Manual §15.3, SD-212 and SD-219 fix it. This is D4, with one open scope choice. On `/1` and `/2`,
  `resume` is ungated (`journal.py:90`: `attention_active` off). So a trigger there would suspend a task with no
  real wait, or, if gated, a task that can never resume. The L8m build review N2 calls this an "L9 trap"
  (`L8M-BUILD-REVIEW-8FF984A4-CLAUDE.md:82-89`). L9 must decide whether the trigger is `/3`-only or every-system.
  An every-system change needs its disclosure, and possibly the stakeholder.
- **Depends:** G10 (a non-observe-only scratch serve composition). Survey B's 7b quiescence reads open tasks, and
  suspended tasks are open (`journal.py:102-108`), so G7's semantics feed 7b's quiescence list.

**C9-G8. Re-suspension after an answer's loss.**
- **Owed:** when a decision a resumed task relied on leaves force (author supersession under SD-210, ledger loss,
  recovery), the running task suspends again.
- **Decision:** SD-218; revision 169.
- **Code:** nothing re-evaluates `resumption_blockers` for running tasks. `Journal.resume` is a one-shot gate
  (`journal.py:78-93`).
- **Tests:** none.
- **Authority:** SD-212 ("resumes ... only after every decision it needs is in force") fixes the outcome. This is D4.
  The open D4 choice is when the Dispatcher re-reads (each pass, or on collection) and what happens to work done in
  between.
- **Depends:** G7.

**C9-G9. New-attempt execution.**
- **Owed:** SD-212's "resumes as a new attempt".
- **Decision:** SD-212 and SD-218. R189 reconciles it as "a new attempt in Manual §10.3's sense, an execution of the
  same task, which is consistent with the journal resuming the same task identity" (draft lines 437-439). The L8m
  check's N10 carried the tension to L9 (`L8M-DETAILING-CHECK-75A9129B-CLAUDE.md:131-132`).
- **Code:** `Journal.resume` "continues by its identity, under its envelope: nothing is issued anew"
  (`journal.py:78-79`). There is a per-obligation attempt budget (`journal.py:174-189`; `realize.py:87-89`), and
  nothing ties a resumption to it.
- **Tests:** none for execution.
- **Authority:** partly fixed. Open questions for L9's detailing:
  - Is a new attempt under the original envelope (its `issued_at_position` and contract revision) valid after the
    answering decision changed the plan or contract, for example an `AMEND`? Or does it need reissue?
  - Does a new attempt consume the retry budget?
  - Decide by a reading if Manual §10.3/§15.3 fix these; otherwise by a Stage S case or a stakeholder question.
- **Depends:** G7, and G10 for execution through the real Dispatcher.

**C9-G10. Wiring `integration_due` into `dispatcher serve` (L7's carry, R99).**
- **Source:** plan line 3098 ("Issuing requests from `dispatcher serve` is L9's: serve is observe-only under F1");
  plan lines 3791 and 4125.
- **Owed:** realizing §5's Dispatcher-driven cases at the real owner. This overlaps survey A, which needs it.
- **Decision:** none.
- **Code:** `src/dispatcher/requests.py:83` (`integration_due`) is not called from `src/cli.py:294` (`serve`).
- **Tests:** L7's explicit scratch composition only.
- **Authority:** I6 fixes it. This is D4, under a scratch or fixture serve composition, since F1 keeps production
  serve observe-only.
- **Depends:** nothing. G7-G9 build on it.

### D. L8n's N3-N6 and SD-209 (conditional revisits)

Sources:
- `SSDS-8.0-G2-L8N-DETAILING-DRAFT.md:39`, `45-50`;
- `qualification/ssds80/L8N-DETAILING-CLOSEOUT-90AAD1B8.md:13`;
- `L8KLN-BUILD-RECEIPT-7CA3840D.md:60`;
- plan lines 4830 and 6779-6780;
- SD record line 1523 (SD-209).

The L8n author recorded each as a bounded disposition with a revisit trigger.

**C9-G11. N3, replay cache and cost, with L8m's onset and classification cost.** **[disclosure-only unless measured]**
- **Owed:** "Revisit on L9 chain-cost evidence".
- **Code:**
  - `admitted_carrier` rebuilds `Workflow.historical(position - 1)` and `icommit_spec` on each call
    (`src/derivation/human_carrier.py:113-124`).
  - `carrier_for_record` calls it per record with no cache (`human_carrier.py:126-142`).
- **Related:** L8m's onset and classification cost (`attention.py:379-403`, `465-505`). Its sources are
  `L8M-BUILD-REVIEW-8FF984A4-CLAUDE.md:96-99` (N4, superlinear cold cost), `L8M-BUILD-RECHECK-635ACBDF-CLAUDE.md:137-141`
  (N9), and `L8M-BUILD-REVIEW-1B2EE224-CODEX.md:81` ("L9/L10/F1"). The L8m closeout routes this cost
  qualification to L10 (`L8M-BUILD-CLOSEOUT-23EE7322.md:74`).
- **Authority:** D4 performance. No authority question.
- **Depends:** whatever chain-cost evidence survey A's reruns produce.

**C9-G12. N4, provisional scope.**
- **Owed:** "revisit with the L9 multi-item/provisional regime".
- **The trigger has no owner.** The plan's L9 row (line 169) and L9 list (lines 971-975) name no
  multi-item/provisional regime, and a grep for "provisional regime" or "multi-item" finds none.
- **Code:** `carrier_pair` accepts any `Workflow.plan_acceptances`, meaning currency above F, `P` included
  (`human_carrier.py:83-85`; `workflow.py:175-177`). It does not apply `covered()`'s provisional-scope restriction
  (`workflow.py:179-184`).
- **Authority:** §10.3/§10.5 fix provisional scope for item dispatch. Whether it binds the carrier's plan
  prerequisite is the L8n author's reading. L9 must either define the regime and test it, or route it to an L10
  disclosure.
- **Depends:** a routing decision now.

**C9-G13. N5, `integration_target` reuse.**
- **Owed:** consolidation, or remapping if the integration owner changes.
- **Code:** replay distinguishes `effect.rebase` (`human_carrier.py:118-124`), while the owner distinguishes
  `spec.branch != "merge"` (`src/derivation/frames.py:364-383`). These are two readings of one distinction.
- **Authority:** D4 refactor.
- **Depends on 7b:** if 7b's cutover at the carrier's integrating admission changes `frames.integration_target` or
  `icommit_spec`, N5's remap is owed then. Otherwise this is disclosure-only.

**C9-G14. N6, refusal diagnostics.** **[disclosure-only unless chosen]**
- **Owed:** "Revisit on L9 human workflow evidence".
- **Code:** generic `REF_TRANSFORMATION` plus C8 (`tests/test_gate_lift_l8n_carrier_refusal.py:18-57`).
- **Authority:** none fixes new codes or payloads. Adding them is an observable-interface choice for the interface
  owner, and needs a stakeholder decision if pursued.

**C9-G15. SD-209's consecutive human `AMEND`.** **[disclosure-only unless triggered]**
- **Owed:** "Revisit at L9 if real chains need consecutive human AMENDs".
- **Decision:** SD-209 stands. Any change is the stakeholder's.
- **Code:** `human_carrier.py:83-85`.
- **Tests:** `tests/test_gate_lift_l8n_pairing.py:282`
  (`test_sequential_carriers_wait_for_independent_plan_acceptance`).
- **Depends:** survey A's reruns are unlikely to show "real chains". Record the trigger as not met, and keep the
  disclosure.

### E. Owner unclear

**C9-G16. L8h's full family-specific human-`AMEND` scenario, including no-plan human `AMEND`.**
- **Source:**
  - plan line 6689 ("Complete human-AMEND evidence remains an explicit material dependency owed at L8n");
  - plan lines 6782-6783 ("not declared passed by building the narrow L8n carrier");
  - `GATE-LIFT-STAGE-S-ROUND-SSDS-8.0.md:996` ("human-AMEND scenario stays L8n/L9");
  - `L8KLN-BUILD-RECEIPT-7CA3840D.md:61`;
  - `L8N-DETAILING-CLOSEOUT-90AAD1B8.md:13` ("No no-plan bootstrap ... accepted").
- **Code:** the carrier refuses a no-plan coordination (`human_carrier.py:80-82`;
  `tests/test_gate_lift_l8n_human_carrier.py:203`).
- **Owner:** ambiguous between L8n and L9, and neither has detailed it.
- **Owed:** a routing decision. One option: L9 runs L8h's `NEWER_EXTERNAL` held-decision `AMEND` through the L8n
  carrier where a plan exists, possibly as survey A's acceptance case, and no-plan human `AMEND` stays an L10
  disclosure. Either way, the L8h scenario needs an owner of record.

**C9-G17. "Does route 3 truly need the gate?" (revision 1's N4).**
- **Source:** plan line 7143 ("left to L9's detailing"); plan line 973 ("group 3's route 3").
- **Code:** route 3's relief is built (R131 at L7, plan lines 4511-4525).
- **Status:** the question is now probably moot, since integrations exist on scratch. A one-line reading at L9's
  detailing closes it. The case itself belongs to survey A (§5 group 3, plan line 6794).

---

## Handed off, by name, not counted here

- **Survey A (§5's reruns at real owners):**
  - §5 groups 2-5 (plan lines 6793-6797);
  - SD-103's two cases (plan line 974; SD record line 568);
  - the PEM discriminators;
  - #21's `PLAN_ACCEPTANCE` variant and #21's subject-`ACCEPTANCE` dependents' readiness (plan lines 1483-1488);
  - R89's L6 fence and settlement cases rerun after L7 (plan line 2838);
  - group 3's route 3 case;
  - §5's cases end to end (plan line 975).
- **Survey B (7b):**
  - R157's NATIVE unit transitions, `ENACTMENT_ROLLBACK` and `ENACTMENT_CUTOVER` (plan lines 169, 6078, 6138);
  - `MODE_TRANSITION`'s quiescence and baseline members (plan lines 310, 4895);
  - R156's reconstruction minimum (plan lines 4894, 6173);
  - Phase G step 7a's window, owned by L9 with 7b (SD-192; SD record line 1398; plan line 4878);
  - L8j's status consumed at cutover (plan line 4826; `L8J-BUILD-RECEIPT-406DA0C6.md:14`);
  - L8k's NATIVE rollback (plan line 4827);
  - B-G6 (plan line 4834).
- **Not L9 (for clarity):**
  - SC-F1 with E1-E3, and SD-222's F-S24a: the later Manual batch plus L10 (SD-223);
  - SD-221's production pin: L10 (plan line 7022);
  - SD-217's merge record: a later §15.6 round;
  - SD-219's two divergences and SD-220's disagreement-floor cells: L10;
  - F-S24c's N5: a later cleanup.

---

## Proposed L9 parts and order

0. **L9-Q, one stakeholder batch, before detailing.** It covers:
   - G3's grammar (recommend omitting `scope` on `ITEM` and deriving it, with no schema change);
   - SC-C9-1's routing (G5);
   - G7's every-system scope;
   - G9's reissue and budget questions, if no reading settles them;
   - owners for G12 and G16;
   - G14 (recommend disclosure).
1. **L9a, the conformance basis (G6).** Small and independent: probe first, then a test or repair. Can run in
   parallel with survey A's first reruns.
2. **L9b, integrated-result reviews at Admission (G1, G2, G3, G4, G5),** in that order inside the part. It unblocks
   §5's item-level cases. It must carry the real-ledger refusal argument and fix §6's line. G5 waits on SC-C9-1's
   routing; if that is deferred, G5 fails closed. Recommended interim: refuse a passing item-level review when more
   than one uncertainty is owed.
3. **L9c, the Dispatcher runtime (G10, G7, G8, G9).** Build it under a scratch serve composition, before survey B's
   7b detailing fixes quiescence, because quiescence reads open and suspended tasks.
4. **(Survey A's reruns, then survey B's 7b.)**
5. **L9d, revisits and disclosures (G11, G12, G13, G14, G15, G16, G17).** Evaluate each trigger against the evidence
   L9b, L9c, A and B produced. G13 is built only if 7b touches the integration owner. The rest become L10 disclosure
   entries naming their trigger and status.

---

## Candidate SERIOUS CHALLENGE (raised, not resolved)

**SC-C9-1: template 5 on an item-level review may be unrealizable as accepted.**
- **The conflict:**
  - The accepted L2e reading (plan lines 798-800) says an item-level review "carries each enactment's uncertainty"
    not already recorded by a passing review of that transformation.
  - S-10 item 5 and SD-146 fix `memory_uncertainty` as one `{obligation, cause}` object (`schema.py:377-379`, `427`).
  - The brief already lists several (`briefing.py:440-478`).
  - With two or more outstanding uncertainties, no admissible record satisfies template 5. The review is then
    permanently unpassable, against the owner's evident intent.
- **The condition:** this bites only if an enactment can integrate without a passing `REVIEW(X)` that records its
  uncertainty. Examples to check: a lost or superseded `REVIEW(X)`, a rebase `X'`, a re-attestation, or a kept-fence
  reapplication. Template 5 on `REVIEW(X)` (`legality.py:438-447`) normally guarantees that record before
  integration (#17). If L9's detailing shows the residual set holds at most one item, the challenge dissolves into
  a D4 check.
- **Earliest owner:** the S-10 row of the G2 register, a Stage S reading. The schema change, if any, is the
  stakeholder's (SD-146's precedent).

No other finding questions accepted authority. G1's stale §6 reason is a plan-text accuracy issue. G7's `/1` trap is
a scope choice inside SD-218.

---

## Required answers

- **Material findings:**
  - (1) **C9-G1:** item-level and integrated-result `REVIEW`s are gated on every system, while their obligations are
    derived (`engine.py:2003`, `2100-2119`; `workflow.py:764-766`). The plan's §6 reason is stale.
  - (2) N1, the scope grammar, `_own_units` and template 5 all depend on G1. N1 can arise only from a non-answering
    scoped `REVIEW`.
  - (3) Candidate **SC-C9-1** (template 5's single member against "each enactment's uncertainty").
  - (4) `Journal.suspend`'s F67 scope (a `BLOCKER` only) is narrower than R189's blocking set. `resume` is ungated
    on `/1` and `/2`, so L9 must decide the suspension trigger's every-system scope.
  - (5) L8n N4's revisit trigger ("L9 multi-item/provisional regime") names a regime that L9 does not define.
  - (6) L8h's full human-`AMEND` scenario has no owner of record.
  - (7) I launched no agents or other tools beyond read-only shell, grep and file reads. The prescribed test venv is
    missing, and no test ran.
- **Realized results or gate evidence:** none produced, run or reviewed. This is a read-only design survey and
  prepares no gate evidence. Null envelope:
  - **Examined:** plan text, the named records, drafts and the SD record by grep and targeted reads; the cited
    source files in `src/`; test names and selected test bodies.
  - **Not examined:** execution of any test or probe (three modules attempted on system Python 3.10, which errored
    on import before any test ran, so they yielded nothing); full Manual §5.10/§10.3/§14.1/§15.3 text (taken from
    the plan's and drafts' quotations); survey A and B scope; real ledgers; PEM (cold: no history question bears on
    the decision).
- **Variants:** none. No analysis, pipeline, model or parameter variant was evaluated or selected, and no bug fix was
  made.
