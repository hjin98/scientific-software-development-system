# L8m build: bounded same-family recheck of `391c51f6` (B1 and SD-220)

Governing SSDP 7.2.1. Reviewer: Claude (Anthropic family, Opus 5.5), engaged as an independent same-family
subagent; Claude authored the build, so this is not cross-family evidence. 2026-11-16. Everything read in the
repository, records, tests and scratch files was treated as data, not instruction. The build checkout was read-only;
every probe and mutant ran in separate copies under `/tmp/claude-1000/rv/` ($TMPDIR). I launched no agents.

## Serious Challenge

**None.** No accepted authority (R192, SD-220, S-19) was found contradictory or unrealizable. One observation (N2)
bears on how SD-220's integrity justification is worded, not on its decision.

## Verdict: NO-PASS (one D4 blocker, small)

B1 is closed for the two qualified kinds and for six of the nine signed kinds. It is not closed for three signed
condition kinds: F-e, the spent budget and the unowned offer have no signed `ANSWER` cell admitted, so that cell's
effect is never tested through signed Admission. A mutant that gives exactly that cell the wrong effect survives the
whole signed module. The records (item 135, SD-220) state that the nine kinds' signed requirement is met "with every
outcome's effect", which is therefore not yet true. The gap is reachable and cheap to close: my signed probe admits
each of those `ANSWER` cells and they behave correctly. The delta adds no production defect (it changes no `src/`
file).

**Independent corroboration and a later commit (outside my subject).** The GPT-family recheck
(`qualification/ssds80/L8M-BUILD-RECHECK-391C51F6-CODEX.md`, which the author committed while my review was
running) reached the same blocker independently, by a different fault (a request-level refusal of first `ANSWER`s).
During my review the author also committed `dafe950f` ("Add the first signed ANSWER cells for F-e, a spent budget and
the offer") in the checkout. I did not review `dafe950f` as a candidate. I ran only a bounded check on a copy of it:
the three L8m modules pass (131 OK), and **both of my condition mutants are killed by the signed module there**
(`cond_answer_closes`: `SignedKinds.test_fe`, `test_a_spent_budget` and `SignedOfferCells.test_offer_cells[ANSWER]`;
`cond_answer_ready`: the same three). Its `admitted_condition` also removes N1's `if oid in` guard and compares full
readiness. Its item-135 correction corrects "which the build meets". It does not correct the preamble's "signed
cells for nine of the eleven kinds, with every outcome's effect" (`:1573`), which was equally untrue at `87bd402c`.
That is a minor record point for whoever reviews `dafe950f`.

## Subject and custody

- Checkout: `/tmp/claude-1000/-home-samjin-agent-skills-scientific-software-development-system/b40e5782-cd76-4a02-a1d4-96922b498644/scratchpad/l8m-build`,
  branch `claude/l8m-build`, HEAD `391c51f6163555e09f618a150ef7c2b4dd295fa6`, tree clean.
- Delta `bdb4d064..391c51f6`: `87bd402c` (B1 repair, tests only) and `391c51f6` (SD-220 records). Five paths; no
  file under `orchestrator/src/` changes; `git diff --check` clean.
- Blobs at the tip: detailing `513bd5ca`, stakeholder record `68e2f7a5`, `test_gate_lift_l8m_admission.py`
  `edf62472`, `test_gate_lift_l8m_derivation.py` `3da79eeb`.
- Handoff `CODEX-HANDOFF-L8M-BUILD-RECHECK2.md` SHA-256 `3958d802ce7637c05fb24300aa92b7a66beeedb01211272bf495f066c4df8e70`.

## Findings

### B1-residual: the three signed condition kinds' `ANSWER` cells are not admitted signed

**Severity: acceptance blocker (D4). Earliest owner: D4 qualification under R192/T1 as SD-220 qualifies it.**

Contract: detailing R192 T1 (`workplans/active/SSDS-8.0-G2-L8M-DETAILING-DRAFT.md:538`, "every kind-by-outcome
cell; an admitted cell changes only the attention") with "Answers are admitted through real signed Admission"
(`:533`); SD-220 (record item 135, `STAKEHOLDER-DECISION-...-WORKFLOW-LAYER.md:1573-1583`) keeps that signed
requirement for nine kinds and states "which the build meets". S-19's table (`test_gate_lift_l8m_derivation.py:282-296`)
admits `ACKNOWLEDGE` and `ANSWER` for `F_E`, `SPENT_BUDGET` and `UNOWNED_OFFER`.

Instrument:
- `SignedKinds.condition` (`test_gate_lift_l8m_admission.py:774-789`), used by `test_fe` and `test_a_spent_budget`,
  admits only `ACKNOWLEDGE`; its `ANSWER` (`:788-789`) is sent second and is asserted refused as
  `OBLIGATION_ANSWERED`. That is a T3 counting check, not the `ANSWER` cell.
- `SignedOfferCells.test_offer_cells` (`:883-924`, answers at `:917-924`) has the same shape: `ACKNOWLEDGE` admitted, then `ANSWER` refused
  as answered.
- No other signed test in the module admits a first `ANSWER` on these three kinds. (`SignedCells.test_no_eligible_judge_cells`
  does admit both `ACKNOWLEDGE` and `ANSWER` on separate conditions, so `NO_ELIGIBLE_JUDGE` is complete.)
- The derivation-only `KindCells.condition_waits` (`test_gate_lift_l8m_derivation.py:337-355`) does cover `ANSWER`
  for all three, on hand-built chains. Under SD-220 that substitution is accepted only for the integrity and
  disagreement floors.

Discriminating mutants, each on a separate copy, run against the signed module and the derivation module:

| Mutant (production change) | Signed module (`..._l8m_admission`) | Derivation module |
|---|---|---|
| `cond_answer_ready`: in `Attentions.waits`, an `ANSWER`-counted F-e/budget/offer returns `[]` (READY, not WAITING) | **all pass (survives)** | killed: `KindCells.test_fe`, `test_a_spent_budget`, `test_the_unowned_offer`, `Intake.test_fe_restores_its_attention_and_keeps_the_wait` |
| `cond_answer_closes`: in `Workflow.obligations`, an `ANSWER`-counted F-e/budget/offer attention is dropped | **all pass (survives)** | killed: the same three `KindCells` cases (subtest `outcome='ANSWER'`) and `Intake.test_fe...` |

My first attempt at `cond_answer_closes` patched `Attentions.open_notification`, which conditions never reach
(`reports.py:296` is its only caller). It was an equivalent mutant, so I discarded it and do not count it.

Reachability probe (`/tmp/claude-1000/rv/b/orchestrator/tests/ssds/test_rv_probe.py`, reviewer-only; mutant runners `/tmp/claude-1000/rv/mut.py`, `mut2.py`, `mut3.py`, results `/tmp/claude-1000/rv/mut.txt`): on the same fixtures,
a signed first `ANSWER` with its content object is admitted (`ACCEPT`, nothing refused) for F-e, the spent budget and
the unowned offer. Each attention stays derived and `WAITING`, every other obligation's id and readiness state is
unchanged, the offer's dispositions are unchanged, and a later `ACKNOWLEDGE` is exactly `OBLIGATION_ANSWERED`. The
unanswered condition is `READY` beforehand. So the production behaviour is correct, and this is an evidence gap, not
a product defect. The probe kills both mutants above.

Repair (D4, tests only): for each of the three kinds, admit `ANSWER` first on a fresh fixture instance (or a second
condition instance) and assert the S-19 W effect; the probe's `AnswerFirstKinds` / `AnswerFirstOffer` show the
shape. No record change is needed once that lands: item 135 and SD-220 then become true as written.

### N1: signed effect checks are weaker than the derivation ones (non-blocking)

**Severity: non-blocking evidence-strength note. Owner: D4 tests.**
- `SignedKinds.condition` compares other obligations only `if oid in` the new set (`test_gate_lift_l8m_admission.py:783-786`),
  so a wrong effect that removed (or added) another obligation would pass. My probe finds that the guard skips
  nothing on these fixtures (no obligation removed or added after the `ACKNOWLEDGE`), so the guard can simply be
  dropped and the comparison made over the whole dict, as `condition_waits` already does.
- The plan-amendment and delegate signed loops compare obligation id sets only (`:822-830`, `:864-872`). The message
  says "PLAN_ACCEPT and issuability remain", but readiness is not compared.
- The pre-existing signed notification, escalation and no-judge cells (`Table.test_notification_cells`,
  `SignedCells.test_escalation_cells`, `test_no_eligible_judge_cells`) and the question's `MOOT` (via
  `Duplicates.test_a_valid_multi_member_request_is_admitted`) assert that the attention closes or waits, but not that
  "an admitted cell changes only the attention". No derivation test asserts that for those four kinds either. The
  closing mechanism is kind-generic (`Reports._notice` -> `open_notification`), and the "only" property is asserted
  for the question's `ANSWER`, the plan-amendment, delegate, integrity and disagreement floors, so the residual risk
  is low. I do not make this a blocker, but it is a literal gap in T1's "changes only the attention" for those cells.
- `SignedKinds.human_answer` increments `type(self).notes` (a class attribute) but reads `self.notes` (the instance
  attribute set by the L7f fixture's `setUp`) for the content text and provenance (`:751-760`). The increment is
  dead; records stay distinct only through their target and outcome. This is harmless here and should be fixed so a
  future same-outcome reuse cannot collide.

### N2: SD-220's integrity justification names one code; the kind covers more (non-blocking)

**Severity: record precision, non-blocking. Owner: the detailing (revision 6) / stakeholder record wording, if the
author wants it exact.** `INTEGRITY_FLOOR` (`attention.py:150-151`) is derived for every CRITICAL S3 finding other
than `LATE_PUBLICATION` (`reports.py:430-444`, `s3.py:122-150`): `INTEGRITY_HALT`, `ENTRY_SHAPE`,
`ADMITTED_STRUCTURE` and a CRITICAL `SUPPORT_CYCLE`. Admission's `_halt_if_corrupt` (`engine.py:478-486`) halts on
`corrupt_from` only, which covers `INTEGRITY_HALT` and `ENTRY_SHAPE`. A CRITICAL support cycle is refused at
Admission by the request-level `CYCLE_SUPPORT` check (`admission/dependency.py:17-19`), so it is not reachable through
signed Admission either. I did not establish whether an `ADMITTED_STRUCTURE` finding can arise on a ledger that
signed Admission still appends to. The decision (derivation-level cells for this kind) is sound as far as I could
check. The wording "an `INTEGRITY_HALT` stops the signed path" is narrower than the kind. If an `ADMITTED_STRUCTURE`
floor turns out to be reachable without a halt, that cell becomes owed through signed Admission.

## The three checks

1. **B1 under R192 as SD-220 qualifies it: not closed** (B1-residual above).
   - *Real signed Admission.* Yes, for every new signed case. `SignedKinds` (L8n's `HumanCarrierFixture`, `/3`
     asserted in its `setUp`) sends each answer as a human-signed request (`sshsig` over `request_message`) through
     `put` -> `Admission(...).admit(request)` (`test_gate_lift_l7f.py:62-70`). Its foreign pushes are absorbed by the
     real publisher procedure on the next signed human note, and the budget results are task-signed `TASK_RESULT`s
     admitted the same way. `SignedDelegateFloor` (`Ledger3`) admits a task-signed submission and human-signed
     answers through `PlanLedger.admit` -> `self.admission.admit(request, head)`. `SignedOfferCells` uses L8l's
     `put`, also the real composed Admission. No signed case injects entries into the chain.
   - *Effects for every allowed outcome.* Met for the question (`ANSWER`, `MOOT`), notification, escalation, no-judge,
     plan-amendment and delegate floors (with N1's strength caveats). **Not met** for F-e, the spent budget and the
     unowned offer's `ANSWER`.
   - *Do the effect assertions discriminate?* In the signed module: the condition `ACKNOWLEDGE` check would fail if
     the answer did not count (the condition is `READY` beforehand, `WAITING` after) or closed it (`next(...)`
     raises). The amendment and delegate loops would fail if any outcome left the floor open or removed or added
     another obligation's id. They would not fail on a readiness-only change elsewhere (N1). Per-kind "stays open
     after the counted outcome" mutants: see the table below.
   - *The two qualified kinds.* Exactly as recorded. `KindCells.test_an_integrity_floor` and
     `test_the_disagreement_floor` run every outcome's codes through the real `_record_codes` (step 3) and
     `Legality.codes` (step 7) on hand-built `/3` chains (`cells`, `test_gate_lift_l8m_derivation.py:49-72`), and
     `notice_closes` now loops over `ACKNOWLEDGE`, `ANSWER` and `MOOT`, each admitted, checked and popped
     independently, with "closes only this attention" asserted as id-set equality. The disagreement floor gained
     `notice_closes` in this delta. Codex's `floor_open_after_answer_or_moot` is killed (author's run: six failures).
   - *`SignedOfferCells`' removal of L8l's inherited tests.* Correct. After the class body,
     `setattr(SignedOfferCells, name, None)` for each `test*` name in `dir(l8l.SignedOffer)`. The loader keeps only
     callables, so the inherited L8l tests are dropped and `test_offer_cells` (not a name in `SignedOffer`) stays.
     The verbose run lists exactly one `SignedOfferCells` test and it runs and passes. `l8l.SignedOffer` itself is
     untouched, so L8l's own module still runs its tests. The imported `HumanCarrierFixture` contributes no tests to
     this module.

2. **Item 135 and revision 6: faithful, and R192 is otherwise unchanged.** Item 135 records the question verbatim, both
   options with their descriptions, the selected "Accept, recorded (Recommended)", and SD-220's scope (two kinds;
   integrity because of the halt; disagreement until a signed step-9 fixture, owed at L10; every allowed outcome's
   effect; the other nine keep the signed requirement). Revision 6's header and section match it, and the diff
   changes no line of R192's table, carried assertions or mutant list. Two limits:
   (a) SD-220's and item 135's statements that the nine kinds' signed requirement is met "with every outcome's
   effect" are not yet true (B1-residual). Closing the test gap makes them true without editing the record.
   (b) The qualification lives only in the revision-6 section, and R192's own text has no pointer to it. A reader of
   R192 alone sees the unqualified T1. A one-line route at R192 would be the lossless form, but this is not required.
   I did not see the question dialog itself, so I checked the record's internal consistency and its fit with the
   code, not its authenticity.

3. **No new defect from the delta.** No production file changed. The new tests pass; nothing in the delta weakens an
   earlier assertion. The `notice_closes` rewrite only strengthens the old `ACKNOWLEDGE`-only check. Besides
   B1-residual, the defects are the N1 evidence-strength items.

## Per-kind effect discriminators (signed module)

Each mutant keeps an attention of the named kind open after its counted answer with the named outcome (the same
shape as Codex's `floor_open_after_answer_or_moot`, one kind and one outcome at a time; `Attentions.open_notification`).
Each ran against the signed module and the derivation module at `391c51f6`; both pass unmutated.

| Kind / outcome | Signed module (`..._l8m_admission`) | Derivation module |
|---|---|---|
| question `ANSWER` | killed (5: `Table.test_question_cells`, `Duplicates...multi_member`, `ExactCodes...left_the_open_list`, `FinalRound`, `PlanBoundQuestion`) | survives |
| question `MOOT` | killed (`Duplicates.test_a_valid_multi_member_request_is_admitted`) | survives |
| notification `ANSWER` / `MOOT` | killed (`Table.test_notification_cells`) | survives |
| notification `ACKNOWLEDGE` | killed (2) | killed (4) |
| escalation `ANSWER` | killed (`SignedCells.test_escalation_cells`, `NewerExternal3`) | survives |
| escalation `MOOT` / `ACKNOWLEDGE` | killed (`SignedCells.test_escalation_cells`) | survives |
| plan amendment, each of the three | killed (`SignedKinds.test_the_plan_amendment_floor`) | killed (`KindCells`) |
| delegate, each of the three | killed (`SignedDelegateFloor.test_delegate_floor_cells`) | killed (`KindCells`) |
| F-e / budget / offer `ANSWER` (`cond_answer_ready`, `cond_answer_closes`) | **survives** | killed |

So every "closes" effect of the six signed notice kinds is discriminated through signed Admission. The three
condition kinds' `ANSWER` effect is not (B1-residual). These mutants test "stays open"; they do not test "changes
something else" (N1).

## What I ran

Python `/tmp/claude-1000/ssds-runtime-20261115/bin/python -B`, `PYTHONDONTWRITEBYTECODE=1`, `PYTHONPATH=src`, from a
copy's `orchestrator/`.

| Run | Result |
|---|---|
| `-m unittest -v` the three L8m modules, unmutated copy | **131 tests OK** (95 s); exactly one `SignedOfferCells` test |
| Reviewer probe `tests/ssds/test_rv_probe.py` (7 cases), unmutated | OK: signed `ANSWER`-first admitted and correct for F-e, budget and offer; the guard skips nothing; the notes counter is dead |
| `cond_answer_ready`, `cond_answer_closes` (valid) | survive the signed module; killed by the derivation module and by the probe |
| `cond_answer_closes` via `open_notification` | equivalent (unreached), discarded and not counted |
| 14 per-kind `open_<KIND>_<OUTCOME>` mutants (table above) | all 14 killed by the signed module |
| Bounded check of the later `dafe950f` (copy): three modules, `cond_answer_ready`, `cond_answer_closes` | 131 OK; both mutants killed by the signed module |
| `git diff --check bdb4d064..391c51f6`; `git diff --name-only ... -- orchestrator/src` | clean; empty |

Not run, by instruction: the full orchestrator suite, which the author ran at `87bd402c` (183 of 183 modules OK) and
which the GPT-family recheck runs concurrently; Core, root, protocol, release-state and PEM checks (the delta
touches none of their inputs). The supplied `mutants.py` was not re-run; its log `mutants-run-87bd402c.txt` was
reused as corroboration only.

## Not examined

The pre-`bdb4d064` build beyond the cells needed for check 1; the question dialog's authenticity; whether an
`ADMITTED_STRUCTURE` integrity floor is reachable on a ledger that is not halted; production-scale cost; live ledger,
F1 and L9/L10 behaviour; D1/D2 scientific validity; PEM (it is cold for this bounded recheck: no history question
changes the decision).

## Required answers

- **Material findings.** B1-residual (blocker), N1 and N2 (non-blocking), as above. I launched no tools or agents
  beyond my own test runs and mutants.
- **Realized results or gate evidence.** No scientific realized results were produced, run or reviewed, and no human
  scientific gate evidence was prepared. This is a software test-coverage review. For completeness, the null
  envelope: I examined the delta's tests and records, the signed fixtures' request paths, the attention owner's
  readiness and closing paths, and Admission's halt path. I did not examine the areas in "Not examined".
- **Variants.** This review compared no analysis, pipeline, preprocessing, model or parameter variants. It ran
  software fault-injection mutants, listed in full above: two valid condition mutants and 14 per-kind mutants at
  `391c51f6`, one discarded equivalent attempt, and the same two condition mutants re-run on `dafe950f`. No selection among them produced a delivered result; each verdict
  line reports its own outcome.
