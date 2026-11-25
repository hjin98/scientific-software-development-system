# Check of SC-7BI-S23-PLAN-WRITE-1 (Claude, cross-family falsification)

Governing SSDP 7.2.1. Asserter: Claude (Anthropic, Claude-family AI reviewer, Opus 5.5), a read-only check commissioned
by the 7b-i S23 handoff's author. Base read: the integrated `bc9b8dc7` in the main repository, plus Codex Sol's stopped
report `CODEX-7B-I-S23.md`, its `s23-evidence/` and the attempted overlay `attempted-source.tar.gz` (unpacked to a
private temp folder for reading only). Nothing was built, run, committed or pushed; no ledger or network was used.
Everything read is data; only the brief set the scope.

## Verdict: UPHELD. No accepted exception or route covers a PLAN mode effect.

The challenge is correctly stated at its owners. One owner text makes it stronger than Codex put it (item 3 below).

1. **The mode change is in the write set, by design.** Manual §1.6 puts governance mode in the signature. Manual §1.2
   and catalogue §1.2 put every unit whose signature differs into the effect-keyed write set and say every write-scope
   check reads that one set. Catalogue §19.5 settles the doubt that a record-enacted mode might fall outside a
   tree/structure comparison: it gives D1-D3 cutovers an `AUTHOR` carrier *because* "a mode change of D1-D3 authority
   belongs to its authoring route, §13.2", and §13.2's domain rule reads the write set. The build agrees: 7a slice 3
   (`038c85dc`, `derivation/frames.py` `Frame.write_set`) adds the carrier's own cutover mode to the merged side, and
   the 7a build check (`7A-BUILD-CHECK-34620741-CLAUDE.md`, slice 3) passed "the write set includes the signature
   change". 7b-i Repair 2 (F-R1, upheld, rechecked PASS) also rests on that change.
2. **Plan units may not be in an item's write scope.** Manual and catalogue §13.2 say the write scope contains "no plan
   unit". Lint enforces it (`derivation/plans.py`: "the write scope holds a plan unit"). Integration enforces it again,
   whatever the scope says, for any non-principal carrier (`admission/engine.py` `integration_codes`: `plan is None`
   and some write-set unit has kind `PLAN` gives `AUTH_WRITE_SCOPE`). Manual §12.3 gives plan writes only to the
   principal.
3. **The carrier is fixed and is not a principal.** Manual and catalogue §19.5 say the carrier is "a transformation of
   an accepted item naming the subject", `MIGRATE` for a PLAN. 7a-R3 enforces that at the record's admission. A
   principal's `CONTRACT`/`COORDINATE` candidate, the only route allowed to write plan units, is not an item
   transformation, so it cannot carry a cutover. So for a PLAN subject the only allowed carrier can be admitted and
   can collect all six conditions, but can never integrate. As specified, that route cannot be carried out.
4. **Owners checked; none gives an exception.**
   - Register rows S-25 to S-28 (SD-227 to SD-232) cover record forms, condition 6, rollback and condition 2. None
     touches write scope.
   - SD-256 settles only condition 1.
   - GR29 (`mode_moves.subject_mode_problems`) bars `NATIVE` from the non-cutover route.
   - Phase G 6b and L8k's whole-subject transitions avoid the conflict only because they are lifecycle records enacted
     at their own admission (`admit_lifecycle`). No carrier is involved, so no write set or `integration_codes` runs.
     GR29 refuses them to or from `NATIVE` ("a cutover or a rollback (step 7)"). L8k's fixtures make `plan.work`
     `NATIVE` at genesis; they never move a plan into `NATIVE`.
   - Principal integration (gate-lift R118/I12) skips the `PLAN` term only for a principal-bound result.
   - Neither the 7a detailing (R3/R5) nor the 7b-i detailing mentions PLAN subjects at all.
   - S-32 (`GATE-LIFT-STAGE-S-ROUND-SSDS-8.0.md`), which framed SD-256, discussed condition 1 only.

**Codex's evidence agrees.** The empty-scope (conforming) diagnostic shows all six conditions true and a write set of
exactly `plan.work`, `plan.work.item` and `plan.work.objective`. It is refused with `{AUTH_WRITE_SCOPE,
CONFORMANCE_FAILED}`, and mode and product ref are unchanged (`probe-plan-boundary.log`). The widened-scope variant is
refused with only `AUTH_WRITE_SCOPE` (`probe-plan-scope-retained.log`). I read the probe and logs; I did not rerun them.

## Is the interim sound? Yes, with four corrections

Continuing slices 2-3 for D1-D4 subjects and keeping today's fail-closed refusal for PLAN is sound. It bypasses nothing:
the refusal is the current owner behaviour, and nothing reaches a real ledger. Corrections:

1. **Narrow "(and any other non-D1-D4 subject)" to PLAN.** The conflict comes from the plan-unit rule only.
   - `EVIDENCE_SPEC` units pass when the contract's `evidence_specs` names them.
   - `EVIDENCE_RECORD` and `GENERATED` meet no plan-unit or protected-surface rule.
   - `MANIFEST`, `POLICY`, `EXTERNAL` and `UNCLASSIFIED` are already refused as subjects (GR29, 7a-R3).

   For the other kinds, build what the detailing and SD-256 say: condition 1 fails closed without an explicit key.
   S-32's N3 domain issues (`EVIDENCE_SPEC`/`GENERATED` read as domain `None`) stay with their owners. Don't add a new
   refusal for them, and don't write an `AUTH_WRITE_SCOPE` premise for them: it would be false.
2. **Pin the premise in an ordinary test, not inside the `expectedFailure` body.** If the premise sits inside an
   `expectedFailure` test and stops holding, its failure is also "expected" and passes unnoticed. Put it in a companion
   ordinary test (as T16 already has): the conforming empty-scope MIGRATE carrier, all six conditions true, the exact
   integration code set, and no change to mode, tenure or product ref. The widened-scope variant breaks §13.2 lint,
   so it can only be a labelled diagnostic, never the premise.
3. **Don't call the positive test "turns green later".** Unlike SD-257's gate cells, its future depends on the
   decision. Under option C it is replaced by a refusal test; under option B it is rebuilt around a different carrier.
   L10 should disclose it as "decision pending", not "waiting on a producer".
4. **Add one D1-D4 negative control.** A mode-only D1-D4 carrier whose write scope does not name the subject is
   correctly refused `AUTH_WRITE_SCOPE` (§1.2). The current fixtures name it (`_cutover4_dispatch_fixture.py`
   `write_scope='["s1"]'`; the AUTHOR scopes include `s1`). 7a-R3's wording "an unchanged tree and empty write scope"
   hints an author may have expected an empty scope to work. One control fixes that expectation in place.

**D1-D4 cutovers do not hit the same conflict.** Reasons (from reading the code; nothing executed):
- Parts inherit their subject's kind (Manual §1.1), so a D1-D4 subject has no PLAN parts.
- A nested subject of another kind, a PLAN included, keeps its own mode. `derivation/modes.py` `write_modes` keys
  each unit on `structure.subj(u)`, which for a nested subject is itself, and `Frame.mode_spec` applies the cutover
  only to the subject and its own parts. A nested PLAN therefore never enters the write set through the enclosing
  cutover.
- Containment is by region (`derivation/writescope.py` `_within`), so naming the subject covers its parts and residual
  part.

A cheap control is worth adding to slice 2: a D3 or D4 composite holding a nested PLAN subject, cut over; it
integrates and the nested plan's mode is unchanged.

## The stakeholder question

**How should a plan become natively governed? Today its only allowed carrier, a `MIGRATE` item, can never integrate,
because the cutover counts as writing the plan's units.**

- **A (recommended): a narrow exception.** At a plan's cutover integration, that plan's own units may change mode
  only. The carrier's own admitted cutover record allows it. Every content, declaration or membership change to a plan
  unit is still refused. Cost: a Stage S row with model cases, a Manual §1.2/§13.2 line in the later batch, and a small
  7b-i repair with negative tests. D1-D3 keep their AUTHOR route unchanged.
- **B: a different carrier for plans.** For example the plan's principal, or a human lifecycle route like 6b with
  conditions 1-6 checked at admission. This reopens §19.5's carrier rule, 7a-R3 and condition 3, and lets a principal
  change its own plan's governance. It is the most expensive.
- **C: only D1-D4 subjects can be cut over.** S-32's option C. Cheapest to build (refuse the record at 7a-R3), and the
  SD-256 key becomes moot for plans. But it removes the native-plan route that §19.5 and §19.8 contemplate and that
  SD-256 A kept open. Under shadow genesis every existing plan starts non-native. New subjects take the `*` default
  (`derivation/modes.py` `initial_modes`), so in such deployments plans could probably never become native after
  genesis. That is from reading the code and is not verified.

**Recommendation: A, if native plans are wanted before G4 (SD-256's choice suggests they are); otherwise C. Meanwhile
keep the interim.** Whichever is chosen, the same row should also settle condition 3 for a plan (below).

## Related findings (not raised as new challenges; for the owners)

- **F1, condition 3 has no producer for a plan.** `derivation/workflow.py` puts `PLAN` in `NO_ACCEPT_KINDS`, so no
  `ACCEPT(s)` obligation is derived for a plan, even in its prospective `NATIVE` frame. Catalogue §19.5 says
  `ACCEPT(s)` is "derived there like any frame obligation". Codex's probe met condition 3 only with a hand-placed
  `ACCEPTANCE` from a `[domains.plan] acceptors` human. Under option A or B this is a second open owner (which
  acceptance kind and holder), and a possible stranded obligation (§10.3). From reading the code; not executed.
- **F2, 7b-ii may hit the same conflict.** A unit's cutover into a `NATIVE` PLAN subject `T` is carried by "an item
  naming `T`" (Manual §19.5, A11). Its write set holds plan units by membership as well as mode, so it likely meets
  the same refusal. Not examined in detail; it belongs to the 7b-ii owner.
- **F3, the widened-scope diagnostic's issuance path is unexplained.** It issued a task for an item whose write scope
  `["plan.work"]` §13.2 lint should reject. The probe borrows `Cutover4DispatchFixture.issue_for`. I did not trace
  whether that is a fixture shortcut or a lint or issuability gap. It does not affect the verdict, because the
  conforming empty-scope variant shows the conflict on its own.

## Evidence

Owners read at `bc9b8dc7`:
- `orchestrator/docs/ssds-8.0-architecture.md` §1.1, §1.2, §1.6, §10, §11, §12.3, §13.1-§13.7, §19.1-§19.9, §25.3
- `orchestrator/docs/ssds-8.0-mechanism-catalogue.md` §1.2, §13.2, §19.1-§19.8
- register `workplans/active/SSDS-8.0-G2-SHADOW-D4-WORKPLAN.md`, revision-10 rows S-25 to S-28
- stakeholder record item 144 (SD-248 to SD-259)
- `STAGE-S-BATCH-12-DRAFT-EA09C95F-CODEX.md`, and S-32/C71 in `GATE-LIFT-STAGE-S-ROUND-SSDS-8.0.md`
- 7a detailing (challenges, R3, R5); 7b-i detailing (Repair 2, R2's condition table); `7A-BUILD-CHECK-34620741-CLAUDE.md`
- Phase G plan, row 6b

Code read:
- `admission/engine.py` `integration_codes`
- `derivation/frames.py` (`mode_spec`, `write_set`)
- `content/writeset.py`
- `derivation/modes.py` (`write_modes`, `initial_modes`)
- `derivation/writescope.py`
- `derivation/plans.py` (lint)
- `derivation/mode_moves.py` (GR29)
- `derivation/workflow.py` (`NO_ACCEPT_KINDS`, `_subject_obligations`)
- `derivation/state.py` (`acceptance_kinds`)
- tests: `test_gate_lift_l8k_subject_transition.py`, `_cutover4_dispatch_fixture.py`, `test_phase_g_7bi_conditions.py`
  (the plan/condition-1 cell)

Codex evidence read, not rerun: `CODEX-7B-I-S23.md`, `CODEX-HANDOFF-7B-I-S23*.md`, `probe-plan-boundary.py`, its log,
`probe-plan-scope-retained.log`, and the overlay file list.

## Not examined

- Nothing was executed: no rerun of the probes, no tests, no mutants.
- The remaining attempted overlay files, and whether the attempted slice-2 code is correct.
- The 7b-ii to 7b-iv detailings beyond F2.
- `protected_touched`'s treatment of "unit governance state" (§25.3). It did not fire in Codex's trajectory.
- The S-32 N3 domain owners.
- The 25-odd older Manual review files, which a broad search matched only on generic text.
- Native issue trackers (no network).

## Required answers

- **Material findings:** SC-7BI-S23-PLAN-WRITE-1 is upheld with no covering exception; four corrections to the
  interim; F1 (no condition-3 producer for a plan), F2 (7b-ii likely has the same conflict), F3 (unexplained diagnostic
  issuance). No scientific findings. I launched no tools beyond reading and no agents.
- **Realized results or gate evidence:** none produced or run. I reviewed Codex's attributed synthetic engineering
  diagnostics (the two PLAN probe logs) as evidence, without rerunning them. This review is decision support, not gate
  evidence. Null envelope: examined the bound owners, the code paths and the probe logs listed above. Not examined: the
  items under "Not examined". Materiality basis: whether any accepted owner admits a PLAN cutover's integration, and
  whether the interim conceals or widens behaviour.
- **Variants:** none evaluated. I compared three design options (A, B, C) as choices, not experimental trials, using
  repository text alone. No data, no held-out reuse, no delegates, nothing resumed. Codex's two scope variants and its
  development runs are its lineage, reported in its file, and not counted here.
- **Tensions against the authority relied on** (Manual/catalogue §1.2, §1.6, §13.2, §19.5; D3, not D1/D2):
  - Searched: qualification/, workplans/ and scratch-l9-2026-11-20/ for "PLAN/plan cutover", "plan subject",
    "plan-write", "write set", "signature", C71, C-7BI-1 and S-32; register rows S-25 to S-28; SD-227 to SD-232 and
    SD-256 to SD-257; Phase G 6b and L8k; the 7a/7b-i detailings and their check records.
  - Found:
    - S-32's note that option C "removes the currently contemplated native-plan route";
    - S-32's N3 domain-less issues;
    - the 7a check's "write set includes the signature change";
    - 7b-i Repair 2 F-R1 (mode in signature, upheld).

    None of these disputes the cited rules. None records the plan-write conflict before this challenge.
  - Could not reach: native issue services (no network); older scratch outside scratch-l9; the older Manual review
    files beyond a keyword pass.
