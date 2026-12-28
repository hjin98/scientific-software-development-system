# L9e the Dispatcher's runtime on scratch compositions

Proposed detailing under SSDP 7.2.1, revision 2. Claude (Anthropic family) drafted it. Draft 1 (`02fe465b`) was
NO-PASS at its same-family check on B1 and B2, with notes N1-N9 and SC-L9e-1's fairness notes. Revision 1 (`803a0165`)
repaired them. Its recheck closed B1 and B2 and was NO-PASS on R-B1, with R-N1 to R-N4, which revision 2 repairs (last
two sections). Readings are labelled provisionally `L9e-R1` to `L9e-R9` and are renumbered when merged into the plan.
Baseline `5bd71a21` (`claude/g2-rev10`); gate-lift plan §4.11, row L9e (C9-G7 to C9-G10, A9-G24, A9-G25).

**Decided after revision 2 (gate-lift plan revision 190; stakeholder decision record item 142).** C59: option A
(SD-233). R189's blocking report counts every acting `BLOCKER`, whatever its flag, and the flag is inert on a
`BLOCKER` (L10 discloses it). Built in `_r189_blocks`; the option-A cell runs. This was a choice between two readings
of §15.1, as this draft's SC-L9e-1 sets them out. The text below is unchanged.

**L9e-R8 built (gate-lift plan revision 197), with one reading recorded.** Codex Sol built the reruns. A Claude-family
review and recheck passed them, and the records are `qualification/ssds80/L9E-R8-*`. The build raised a question
about §L9e-R8's selection: some original tests submit while `integration_due` is false, or for a finished or ended
enactment, and the pass is built to withhold exactly those (I6, R99; L9e-R2, R7). The author's reading is that R8's
purpose, "the pass submits what the explicit composition would", decides it:
- **A negative submission** is an Admission control, not an I6-produced submission. It stays in its original module
  and is not rerun. The rerun module asserts that the pass withholds it.
- **A due submission in the same history** is rerun through the pass.
- **The exclusion applies per submission, not per test**, so no due submission is dropped.

The reviewer judged this a faithful D4 reading, so no SERIOUS CHALLENGE is needed.

## SERIOUS CHALLENGE SC-L9e-1: a `BLOCKER` without `blocking: true` is not a blocking report on `/3`

- **What is wrong.** Manual §15.1's table says a `BLOCKER` "can block" "the raising task". The table qualifies
  `AMENDMENT_REQUEST` and `HUMAN_QUESTION` with "(if blocking)", and the challenge row with "(if blocking; serious
  always)". It gives the `BLOCKER` no such qualifier.
  - R189, as SD-219 amended it, defines a blocking report as a record bound to `t` "whose `fields.blocking` is true,
    or an acting `CHALLENGE` ... whose `fields.serious` is true".
  - The schema makes `blocking` optional on every report kind (`ledger/schema.py:206`, `:458`; only `materiality`
    is required). A `BLOCKER` that omits the flag, or sets it false, passes `record_violations` (probe P1).
  - Such a `BLOCKER` is outside R189's set. `resumption_blockers` names nothing for it, on `/3` and on `/1`, while its
    `COORDINATE` is derived and open (probe P1).
- **The consequence for L9e.** R193 gives `/3` R189's set and `/1`/`/2` F67's "A `BLOCKER` suspends a task", which
  has no flag. Built as written:
  - on `/1`, every `BLOCKER` suspends its task;
  - on `/3`, the system that widens the semantics, a `BLOCKER` without the flag suspends nothing, and its task runs on
    while its `COORDINATE` waits.
- **Why it is material, and its precedent.** This has the structure of SC1, which SD-219 decided. SC1 was §15.1's
  "serious always" against a flag-only set. Here it is §15.1's unqualified `BLOCKER` row against the same set. L8m's
  same-family recheck of `68ba14ed` asked (N4) whether "blocking report" meant the field or the kind `BLOCKER`.
  Revision 2 answered "the field" without weighing the `BLOCKER` row.
- **Text that leans the other way** (revision 1, the check's N-SC3). The column heading is "Can block", a word of
  capability. §15.1's prose gives every report a blocking flag. Catalogue §3's kinds row gives the `BLOCKER` a
  "blocking flag" with no "always", unlike the `CHALLENGE` row's "`serious` (always blocking)". §15.3 says "any
  blocking report". So the Manual's table leans to "always", and other text supports SD-219's literal set. That is
  why this is the stakeholder's question and not a reading.
- **Earliest owner.** R189's definition as SD-219 fixed it, a stakeholder decision. A detailing cannot widen it. It is
  asked as C59 below.
- **What waits on the answer.** Only L9e-R3's `/3` set and the T2 cells marked "per C59". Everything else in this
  draft holds under either answer.

## Authority

The decisions are already made. This draft only realizes them.
- **Manual (blob at `5bd71a21`):** §10.3 (iterations and attempts), §11.2, §11.5 (3), §12.2, §12.4's R0 row,
  §15.1-§15.3, §16.8 ("suspended tasks resume").
- **Catalogue:** §3.1 (operational facts in the journal), §8.3 step 7, §9.1, §10.3, §12.2, §13's budgets,
  §15.3, §25.1's `AGENT` identity row.
- **The G2 register's S-20 row (SD-212).** Its text is batch 8's "PC-4 and resumption" paragraph in the round record,
  adopted as a register reading: "enables a new attempt (subject to current eligibility and other waits)" and
  "Reopened decisions suspend dependent work again; no existing attempt's execution is rewritten".
- **The stakeholder record:** SD-212, SD-218, SD-219.
- **Accepted plan readings:**
  - from the integration design: I6 and I11;
  - from L7: R98, R99, R109, R125;
  - from L8m: R181 and R189, as revision 5 amended it;
  - from §4.11: R193;
  - from Phase F: F8, F65, F67, F69, F73 and F95.
- **G2 workplan revision 10 (SD-227 to SD-232).** It binds only after the bounded GPT-family check now running.
  L9e-R9 uses one of its readings: S-25 (b)'s, that the quiescence list names legacy-process runs (SD-228). Nothing
  else here depends on batch 10.

**Survey corrections and premises used.**
- Survey C's "`resume` is ungated on `/1`" (C9-G7) is current. Survey A's SC-A1 premise is stale since `635acbdf`,
  as R193 says.
- C9-G9's "nothing ties a resumption to [the retry budget]" is right. The budget it cites is F95's `Budget`
  (`dispatcher/realize.py:85-93`). That budget bounds the Executor's runs for `REALIZE` and `RERUN`, and the
  `CheckExecutor`'s attempts (`checks.py:131-135`, `:223`: "interrupted attempts ... consume budget"). It is
  not a budget for agent tasks (L9e-R6).

## What does not change

- **F1 (GR13).** Every real ledger keeps `serve` observe-only:
  - `cli.Composition.serve` (`cli.py:294-304`) and `dispatcher serve` → `observe` (`cli.py:509-533`,
    `dispatcher/schedule.py:173-186`) are untouched;
  - `engine.shadow_boundary` still refuses every candidate (`admission/engine.py:145-146`).
  - **One CLI route's behaviour changes, disclosed (revision 1, N6).** `dispatcher serve --handoff-task` calls
    `Collector.handoff` (`cli.py:405`). With L9e-R3's handoff refusal, that `/3` fixture route refuses a suspended
    task, though `cli.py` is untouched. The case arises only on a signed `/3` fixture whose journal the pass or a test
    wrote. No real ledger is affected (`fixture_collection_admission` refuses any other genesis,
    `admission/request.py:88-89`).
- **R109.** The CLI composition root constructs no publisher, ref reader or clock (`test_gate_lift_l7a.py:211-222`,
  `NoProductionWiring`, unchanged). GR9's lifecycle opt-in is unchanged.
- **Derivation outputs.** Derived obligations, readiness, refusal codes and inspector text stay byte for byte on
  every system. L9e adds two read-only queries (L9e-R3, L9e-R4) and changes no existing output.
  - The one exception is answer A of C59. It widens `resumption_blockers`' output by the `BLOCKER`s without the flag.
    Since that query is system-independent and shares L9e-R3's helper, it widens on `/1` fixtures too. Behaviour on
    `/1` is unchanged: the journal's only call there goes through `resumption_waits`' `/1` branch (L9e-R4), and the
    `/1` trigger already counts every `BLOCKER`.
- **Admission is untouched**, since it never reads the journal (catalogue §3.1, F67's leases rule). So are the
  schema, the Manual, the catalogue, release state and PEM.
- **No live harness.** Only the stub routes exist (F8). A route's execution of a new attempt is the composition's;
  L9e builds what the Dispatcher records and hands out.

## Readings

#### L9e-R1: what "`serve` submitting" is, and its real owner (A9-G1, A9-G24; F1, R109, F8)

**Owner text.** R99: "Issuing requests from `dispatcher serve` is L9's: serve is observe-only under F1, and L9 runs §5's
cases at their real owners". The integration design, I6: the Dispatcher submits. Survey A's A9-G1 gives the scratch
reading of "real owner": the production function, on a scratch or fixture ledger, with the CLI root observe-only.

**Choice.**
- **The pass.** "`serve`" here is one Dispatcher pass, a production function in a new module, `ssds.dispatcher.serve`.
  Its class is `ServePass`. It is built like the Executor (`dispatcher/realize.py:105-121`): a scratch composition
  injects
  - `chain` (Admission's held head),
  - `trees`, `ancestry`, `parents` (R15, R113),
  - `held` (the qualification reader `rerequest` needs, F73),
  - `submit` (that composition's `Admission.admit`, composed with a real `Publisher`, as L7e's compositions are),
  - `issued(task_id)` (the `Issued` the composition holds for a task it launched, or None; L9e-R2).
- **The CLI.** It composes no pass. `dispatcher serve` stays `observe`.
- **Real owner.** So "the real owner" of a Dispatcher-submitted integration is `ServePass.run` through a scratch
  composition. That holds for the explicit compositions too, which call `integration_request` and `admit` directly,
  until L9e's rerun (L9e-R8).
- **Disclosure.** Every such case stays unexecuted on a real ledger, with F1, C3 and R109 as its owners. L10
  discloses it.

**Alternative, not taken.** A CLI fixture route like L8l's `--handoff-task` (`cli.py:378-410`). An integration needs
a real `Publisher` (the compare-and-swap `B_n -> C_n`). R109 and `NoProductionWiring` forbid constructing one in
`src`. L8l's `CollectionPublisher` has, by its own docstring, "no integration publication capability"
(`admission/request.py:73-95`).

**Carried assertion that changes.** `test_gate_lift_l7d.py:878-884`'s `NotWired` expects `integration_due` named only in
`dispatcher/__init__.py` and `dispatcher/requests.py`. It gains `dispatcher/serve.py`, and asserts that `cli.py`
names neither `integration_due` nor `ServePass`. The stale docstrings are updated as R110's were:
- `requests.py:9-10` ("`dispatcher serve` issues none ... L9");
- `requests.py:113`.

#### L9e-R2: the submitter (C9-G10; I6, R99, R125, §11.5 (3), catalogue §9.1, §22.4, F73)

**Owner text.**
- I6, as `integration_due`'s docstring quotes it: it submits "once the discharge predicate would hold on the
  integration Admission would perform at the head it read".
- R99: `integration_request` claims `[o]`, and `base_commit` is the head the Dispatcher read.
- F73: "The Dispatcher acts only on Admission's outcome ... Once it is known, the old task is finished and
  derivation's own route at the new head governs".
- Catalogue §22.4 and the journal's own docstring (`dispatcher/journal.py:3-6`): a request is written ahead and
  resubmitted by identity.

**Choice.** Each `run()` does, in order:
1. **Recovery.**
   - Every undecided journaled integrating request (`Journal.undecided()` entries with `candidates` non-empty and a
     task binding) is resubmitted by identity, in identical bytes.
   - `PublicationWaiting` leaves it undecided for the next pass.
   - Any decision is recorded `DECIDED`, and its producing task is finished through `rerequest`.
2. **Derivation.** The workflow is derived at `chain()`'s held head.
3. **Suspension, resumption and finishing**, before any submission, so a task suspended in this pass submits
   nothing. Each open task `t` is taken in `task_id` order (revision 1, B2; restated in revision 2, R-N1):
   - (i) and (ii) are exclusive;
   - (iii) also acts on a task that (i) suspended in this pass;
   - (iv) acts only on a task that none of (i) to (iii) touched.
   - **(i) Trigger (L9e-R3).** If `t` is running and `blocking_reports(t)` has a member that no earlier `SUSPENDED`
     or `RESUMED` entry of `t` covers, `t` is suspended, covering every such member.
   - **(ii) Re-suspension (L9e-R5).** Only when (i) did not act: if `t` is running, has been resumed before, and
     `resumption_waits(t)` is non-empty, `t` is suspended again, covering nothing new.
   - **(iii) Eligibility and resumption (L9e-R6).** If `t` is suspended, including by (i) in this pass, and
     `resumption_waits(t)` is empty, L9e-R6 (b)'s table finishes it, keeps it suspended, or resumes it. A resumption's
     `RESUMED` entry covers every member of `blocking_reports(t)` at that head.
   - **(iv) Finishing (L9e-R7).** Only for a running task that (i) to (iii) did not touch in this pass. A task
     suspended or resumed in this pass is never finished by (iv) in the same pass.

   **Why the order matters (the check's trajectory).** Take a task resumed as attempt 2 that raises a new blocking
   report r2.
   - **This order.** The next pass's (i) finds r2 uncovered and suspends `t`, covering r2; (ii) is not reached. Once r2
     is resolved, (iii) resumes `t` as attempt 3, covering r1 and r2. In the pass after that, (i) finds nothing
     uncovered and (ii) finds no wait, so nothing happens.
   - **The other order.** If (ii) ran first, it would suspend `t` covering nothing, and `Journal.suspend` refuses a
     task already suspended (`journal.py:74-75`), so (i) could not then cover r2. After r2's resolution, `t` resumes
     as attempt 3, and the next pass's (i) finds r2 uncovered and suspends and resumes it as attempt 4. That is a
     spurious attempt, and attempt numbers reach the records' actors and `provenance.attempt`.
   - **A report raised while suspended** is covered by the `RESUMED` entry, so it does not re-trigger either.
4. **Submission.** At most one integrating request per pass, in `task_id` order. The next pass re-derives; this is the
   simplest choice, since a request moves the head. For each open task `t` that is not suspended:
   - **Find `X`.** `X` is the pending candidate (R98) of `t`'s obligation, from `Items.pending` over items and parts,
     or `contract_pending` for a `CONTRACT` task (R125). `Workflow.submitting_result(X)`'s binding must name `t`. A
     task with no such `X` submits nothing. No new derivation reader is needed.
   - **Due.** If `integration_due(workflow, X).due`, the request is
     `integration_request(issued(t), X, s.n, due.head)`.
   - **Journal and admit.** It is journaled (`Journal.submitted`), sent through `submit`, and recorded `DECIDED` on a
     decision.
   - **Finish.** `rerequest(journal, task, decision, chain, trees, held, ancestry, parents)` finishes `t`. The next
     task it returns for `t`'s obligation, if any, is reported and not issued. Issuing stays `schedule.issue`'s.
   - **No `Issued`.** If `issued(t)` is None, the task is reported "not submittable: no task binding held". No secret
     is journaled (SD-59). A credential lost to a restart is the live route's (F8), and is disclosed.
5. **Report.** It names the unmet conditions of each task that is not due (`IntegrationDue.unmet`, `DUE_CONDITIONS`
   order), and every suspension, resumption and finish.

**Recovery ownership (a D4 choice).** The Executor's `recover` today resubmits every undecided request
(`realize.py:402-404`). The `CheckExecutor` resubmits only its own (`checks.py:227-229`). With one journal shared, the
Executor would resubmit an integrating request and mark it decided without finishing its task. So `Executor.recover`
gains the `CheckExecutor`'s pattern: it skips integrating requests (`candidates` non-empty). Each recovery then owns
its own requests.
- **Alternative:** leave `realize.py` alone, and have the pass also finish any open task whose integrating request is
  already decided. That is a second path for one fact.

**Real ledger.** A pass composed with `shadow_boundary` as its entry policy refuses with `BoundaryRefused`, and the
ledger gains nothing (T1). The production root never composes the pass (L9e-R1).

#### L9e-R3: the suspension trigger (C9-G7, A9-G25; Manual §15.3, R189/SD-219 on `/3`, F67 on `/1` and `/2`, R193)

**Owner text.**
- Manual §15.3: "any blocking report | the raising task is suspended, workspace and basis preserved; it resumes as a
  new attempt after the decision | Dispatcher".
- R193: on `/3` R189's blocking set; on `/1` and `/2` F67's "A `BLOCKER` suspends a task".
- Catalogue §11.5: "a mid-task report is bound to its task ... (a blocking report suspends that task, §15)".

**The blocking set: one derivation query, `blocking_reports(workflow, task)`, in `derivation/attention.py`.** It holds
acting records (`s.acts`) whose `binding.task` is `task`. The system choice is read through R181's one predicate,
`attention_active`:
- **on `/3`:** R189's records, as `resumption_blockers` selects them (`derivation/attention.py:569-574`). That is a
  report or challenge with `fields.blocking` true, or a `CHALLENGE` with `fields.serious` true. Under C59's answer A,
  every `BLOCKER` is added whatever its flag. The selection is factored into one private helper that
  `resumption_blockers` also uses, so the two never disagree;
- **on `/1` and `/2`:** every `BLOCKER`, whatever its flag. F67 names the kind, and Manual §15.1 gives the `BLOCKER`
  no "(if blocking)". This is not a widening of R193: it is F67 as written.

`resumption_blockers` stays system-independent and keeps its output. `ResumeGate1` asserts that it names a blocking
question on `/1` (`test_gate_lift_l8m_routes.py:385-411`).

**The trigger is per report, recorded in the journal.**
- `Journal.suspend(task_id, reason, reports=())` records the report ids it covers.
- `Journal.resume` records, in its `RESUMED` entry, the members of `blocking_reports(t)` at that head as covered
  (revision 1, B2).
- Its docstring widens: on `/3` it names R189's set (SD-219), on `/1` and `/2` F67's `BLOCKER`.
- In step 3 (i) of each pass, an open, running task `t` is suspended once for the members of `blocking_reports(t)`
  that no earlier `SUSPENDED` or `RESUMED` entry of `t` covers. L9e-R2's step 3 gives the order against re-suspension.
- This holds even when their decisions are already in force by the time of the pass. The task is then resumed in the
  same pass as a new attempt (L9e-R6), so the attempt that runs has seen the decision. §15.3's "resumes as a new
  attempt after the decision" is not skipped by a fast decision.
- **Alternative:** trigger only on unresolved decisions. It is a single predicate, but a decision admitted between two
  passes would leave the running attempt unaware of it.

**What suspension holds (a D4 choice).**
- A suspended task stays open. It keeps its obligation and surfaces (F67; `journal.py:70-76`, `:102-108`;
  `issuable`).
- The Dispatcher submits nothing bound to it. Its integrating request is held, even where `integration_due` holds
  (L9e-R2's step 4 skips it).
- `Collector.handoff` refuses a suspended task (`dispatcher/collection.py:42-76`), so no workspace is handed out for
  an execution while it waits.
- The trigger applies to every open journal task, including one whose `TASK_RESULT` is admitted. Its resumption then
  only releases the held integration (L9e-R6).
- **Alternative:** a task whose result is admitted is outside the trigger. That would integrate a candidate whose
  raiser declared it blocked, before the principal decides.

**R193's `/1` reach, disclosed and not changed.** On `/1` and `/2`, a blocking `AMENDMENT_REQUEST`, a blocking
`HUMAN_QUESTION` and a blocking or serious `CHALLENGE` suspend nothing (F67 names only the `BLOCKER`). A
`ROUTINE` amendment request's `COORDINATE` and a non-serious challenge's `ADJUDICATE` would be answerable there. So
R193's `/1` reading is narrower than §15.3 for those kinds. R193 is the author's reading for the stakeholder's end
review, so this draft builds it as written and lists it for L10.

#### L9e-R4: the resume condition on each system (R193's "how F67's resume condition is read on `/1` and `/2`")

**Owner text.**
- F67: "resumed by identity once its coordination decision is admitted".
- SD-212: "only after every decision it needs is in force".
- Manual §15.2: an obligation from a report closes "only when a resolving record ... stays in force".
- R30 and R82 refuse every human answer to a report's attention on `/1` and `/2`.

**Choice.** One derivation query, `resumption_waits(workflow, task)`, in `derivation/attention.py`:
- **on `/3`:** `resumption_blockers(workflow, task)`, unchanged (R189, SD-212, SD-219);
- **on `/1` and `/2`:** for each `BLOCKER` in `blocking_reports(task)`, its `COORDINATE` obligations keyed
  `{report: r}` that are still derived. "Its coordination decision is admitted" is read as that obligation closed by
  a resolving record in force. That is §15.2's closing rule, the same "in force" as SD-212's.

The report's attention and any escalation attention are not in the `/1` set. No record on `/1` and `/2` can answer
them (R30, R82). Gating on them would suspend a `MATERIAL` `BLOCKER`'s task for good: probe P2 shows its
`HUMAN_ATTENTION` still derived after a `RESOLVE_LOCAL`. That is survey A's SC-A1 trap.

**The outcomes, per catalogue §15.5** (revision 1, N2):
- **`RESOLVE_LOCAL`:** "the raising task resumes", on every system.
- **`AMEND`:** the task resumes or is finished by L9e-R6 (b)'s table, which reads whether `t`'s item changed.
- **`DECLINE`: "the raising task resumes or ends".** It is read through the same table: the task resumes when it is
  still eligible, and ends (is finished) when its obligation is gone, answered, discharged or non-current. No reason
  code is read to choose. §15.5 names no code that ends a task, so reading one would add meaning.
- **`CHALLENGE`:** the principal's challenge is a record of its own, against the earliest affected owner. Its
  `ADJUDICATE` is keyed on that new record, not on the report, so it is in neither system's wait set, and the task
  resumes on every system. §15.5 says no "resumes" for it either.
  - On `/3` this is R189's existing set, not a new choice.
  - On `/1` and `/2` it is part of the D4 choice below, with the same alternatives.
- **`ESCALATE` (and `CHALLENGE`) on `/1` and `/2`: a D4 choice.** It closes the `COORDINATE` (probe P2), so under F67's "once its
  coordination decision is admitted", read literally, the task resumes. On `/3` an `ESCALATE` keeps the task waiting
  for its escalation attention (R189). §15.5 gives `ESCALATE` only "human attention", and no "resumes". On `/1` that
  attention can never be answered (R30, R82). So the literal reading lets the task proceed while the human it was
  escalated to never decides.
  - **Chosen: resume** (F67 as written). It is the only option that neither strands the obligation nor discards the
    task's preserved work.
  - **Alternative 1: stay suspended until the escalation attention is answered.** On `/1` that is never, so the task
    and its obligation are stranded (§10.3).
  - **Alternative 2: finish the task**, as `DECLINE`'s "or ends". This frees the obligation, but the next task also
    proceeds without the human, and the workspace is lost.
  - It is listed for L10 beside R193's `/1` reach (L9e-R3).

`Journal.resume(task_id, workflow)` (`journal.py:78-93`) refuses while `resumption_waits` names anything, on every
system. The `attention_active` branch at `:90` is removed, and the docstring names both readings.

**Carried tests.**
- `ResumeGate1` still resumes on `/1`: its report is a `HUMAN_QUESTION`, not a `BLOCKER`. Its docstring ("the gate
  does not apply") is corrected.
- `test_phase_f_step8c.py:114-130` has no report and is unchanged.

**Alternative:** keep `/1` ungated (today). F67's "once its coordination decision is admitted" would then go
unrealized.

#### L9e-R5: re-suspension when a relied-on decision leaves force (C9-G8; SD-218, S-20, Manual §15.2)

**Owner text.**
- S-20 (SD-212): "Reopened decisions suspend dependent work again; no existing attempt's execution is rewritten".
- §15.2: a resolving record superseded, `REVOKED`, `BLOCKED` or "withheld by a later loss boundary" no longer closes
  the obligation, "so the obligation reopens".

**Choice.** In step 3 (ii) of each pass, a running task that has been resumed at least once is suspended again when
`resumption_waits(t)` is non-empty, and only when step 3 (i) found no uncovered report for it (L9e-R2's order). The reason is "re-suspended", with no new reports covered. These are the
decisions its resumption relied on, read through the same query that gated it, so the gate and re-suspension cannot
disagree.
- **When it is read.** At each pass, at the held head: the one place the Dispatcher reads derived state. C9-G8's open
  question ("each pass, or on collection") is answered "each pass".
- **What happens in between.** Records the attempt already admitted stay as admitted. Nothing is withdrawn or
  rewritten (S-20). Their later currency is derivation's own.
- **`/1`.** The same rule applies with the `/1` set. A challenge upheld against the `COORDINATION_DECISION`, for
  example, reopens the `COORDINATE` (`test_reports.py:123-131`). This is a D4 choice. The alternative, a one-shot gate
  on `/1` reading F67's "admitted" literally, would leave a task running whose decision §15.2 has reopened.

#### L9e-R6: the new attempt (C9-G9; Manual §10.3, §11.2, §15.3; catalogue §8.3 step 7, §10.3, §12.2, §13; S-20)

**The question the row puts**, with the reading's answer: are reissue after an `AMEND`, and the retry budget,
settled by Manual §10.3 and §15.3? **Yes**, read with the texts those sections rest on. S-29 is not drafted.

**(a) Identity.**
- §15.3: "workspace and basis preserved; it resumes as a new attempt".
- Catalogue §10.3: "An attempt is one execution of one task, `(task, j)`, recorded only in the operator journal".
- §12.2: one launch attestation "for the task", and the credential to "that session alone".

So a new attempt is the same task under its one envelope and binding:
- no new `ISSUED`, no new attestation and no `REISSUE`;
- `REISSUE` is §25.2's route for a retired key's refusal only (`requests.py:18-22`).

`Journal.resume` records `RESUMED` with `attempt: j`, where `j` is 2 plus the task's earlier `RESUMED` entries
(revision 1, N1). Attempt 1 is the hand-out, so the first resumption is attempt 2 and the second is attempt 3, as T2
and T4 expect. The journal's accessor for the current attempt returns that `j`, and the pass's report hands it to
the route with the task. The attempt's records carry:
- actor `agent:<task id>/<j>` (catalogue §25.1's `AGENT` row). Admission accepts any `[0-9]{1,9}` there
  (`admission/authenticate.py:78`, `:402-404`) and never reads the journal, so the number is an audit fact;
- `provenance.attempt` `j` (catalogue §3.2's `provenance` row; `ledger/schema.py:593`).

The basis is the envelope's `issued_at_position`, at which `open(task)` still answers (F69). The decision reaches the
attempt through `ask(changed)` since that basis, and the brief stays the envelope's (F69).

The workspace is the one bound to the envelope. `Collector.handoff` returns the stored workspace for that envelope
(`collection.py:62-65`).

**"Same session" is a D4 reading, deferred with F8** (revision 1, N3). No owner settles what session a new attempt
runs in.
- **Text for one session.** §12.2 binds the credential to "that session alone", and issues one launch attestation
  "for the task".
- **Text for a fresh one.** §12.3: "Every execution the Dispatcher launches runs in a fresh context for one task".
  The catalogue's adapter row (line 2422) has "one active execution per attempt", and line 2444 has "Dispatcher start
  idempotent per attempt". A fresh session per attempt would need its own attestation and credential, which the
  closed envelope (§12.2) cannot express without a re-issue.
- **What this draft builds.** Only the stub routes exist, so L9e builds the journal level: the same envelope, no new
  `ISSUED` entry, no new attestation recorded. T5's "no new attestation" is a journal-level assertion only.
- **What is deferred.** Which session a live harness's attempt runs in is the adapter's, with F8, and is disclosed at
  L10. If a live adapter needs a fresh session, it is a Stage S or Manual question then.

**(b) After an `AMEND`: no reissue; a non-current task with no admitted result is finished, not resumed.**
- §11.2: "tasks whose basis names a changed item become non-current ... Running tasks remain bound to their basis;
  no revision pretends an old task saw new requirements". A task reissued under the amended item would pretend
  exactly that.
- **The refusal (revision 1, N7).** F36 refuses a result bound to a non-current contract revision, built as
  `OBLIGATION_CONTRACT_STALE` (`admission/legality.py:186-191`). F37 reads catalogue §8.3 step 7's "routed to
  revalidation": "A refused record is recorded by identity and reason, and never enters `S0`. The obligation it
  would have answered stays derived and open". So a result of a non-current task can never be admitted, and its
  obligation stays waiting for another task.
- S-20 conditions the new attempt on "current eligibility and other waits". Model case `resolved_but_other_wait_remains`
  (`cases_gl_attention.py:173`, expected `False`) says a response alone is not eligibility.

**The eligibility table (revision 1, B1).** Once `resumption_waits(t)` is empty (step 3 (iii)), the pass applies the
first row that holds, reading `o`, `t`'s obligation, at the held head:

| # | Condition at the held head | Outcome |
|---|---|---|
| 1 | `o` is no longer derived | **finished** (F73's pattern) |
| 2 | `Workflow.readiness(o)` is `ANSWERED` (`derivation/workflow.py:1526-1527`, `:1529-1530`), or `Workflow.discharge(o)` is `DISCHARGED` or `DISCHARGED_PROVISIONAL` | **finished** |
| 3 | `t`'s `TASK_RESULT` is admitted | **resumed** (journal only): no attempt is handed out, and its held integration is released (L9e-R3) |
| 4 | `Workflow.contract_revision(o)` differs from the envelope's `contract_revision` (an `AMEND` changing `t`'s item; an R1 tightening) | **finished** |
| 5 | readiness is `READY` or `READY_PROVISIONAL` | **resumed as attempt `j`** |
| 6 | otherwise (`WAITING`) | **stays suspended**, rechecked each pass |

Notes on the table:
- **Row 2, the defect it repairs (B1).** An answered judgment obligation stays derived but is never `READY` again.
  Draft 1 kept such a task suspended for good, holding its envelope outstanding for key retirement
  (`journal.py:220-232`). Two reachable cases:
  - while a review task waits, an authenticated human records the judgment on its target (Manual §10.3: "recorded on
    its target by an authenticated human");
  - while an adjudication task waits, a human's `ADJUDICATION` answers its `ADJUDICATE`.
- **A coordination task (revision 2, R-N2).** `COORDINATE` is not an answered kind (`ANSWER_KIND`,
  `workflow.py:45-46`). A report's `COORDINATE` resolved by a decision in force is no longer derived
  (`reports.py:325-330`). So a coordination task whose `COORDINATE` is answered by a human's decision is finished by
  row 1, not row 2.
- **Row 3.** Every task ends in exactly one result (catalogue §8.3 step 7), so a task whose result is admitted is
  never handed a new attempt.
- **Why row 3 precedes row 4 (revision 2, R-N3).** A task with an admitted result and a held integration is not
  finished on a contract-revision change; it is resumed, releasing its integration.
  - Whether its `X`, produced under the earlier revision, may still integrate is derivation's and Admission's:
    `integration_due` and steps 1-9 (§11.2: "Running tasks remain bound to their basis"). The owners that make this
    legitimate are the integration design's I1 (none of its ends closes a pending `X` on an R1 tightening), I3
    (`REVALIDATE(x)` derived, the re-attestation binding the tightened revision) and I6 (the integrating request
    reads the revision `X`'s current result is bound to); Admission's stale-result refusal reads only `TASK_RESULT`s
    (`admission/legality.py:180-191`).
  - Finishing the task would leave `X` pending with nobody to submit it. That would strand the item obligation, whose
    pending candidate "keeps its own routes" (§10.4).
  - Once `X` stops being pending, L9e-R7 (a) finishes the task.
  - Row 4 then applies only to a task with no admitted result, whose next result F36 would refuse.
- **Row 6, disclosed.** A `WAITING` can recover (a judge becomes eligible, a plan acceptance is admitted). It may also
  never recover: an upheld blocking challenge of `t`'s own, for example, leaves the target `BLOCKED` until a new
  revision or candidate, and a new one derives a new obligation (so row 1 then finishes `t`). Derivation cannot say
  which `WAITING` is permanent. Meanwhile `t` holds its obligation, which derivation shows waiting with its route.
  This is listed for L10. The alternative, finishing on any `WAITING`, would discard the preserved workspace of a
  task whose wait clears.

Derivation's route at the new head then issues a new task where `o`, or its successor, is `READY`. For an amended
item that is after its plan acceptance (§11.2, §11.4).

An `AMEND` that changes only another item leaves `t`'s revision current, so `t` resumes. §11.2: "tasks on unchanged
items continue".

Finishing is forced as the simplest admissible realization:
- keeping a non-current task suspended would hold its obligation (`issuable`: "its obligation has a task open")
  while no attempt of it can be admitted. That is a stranded obligation (§10.3);
- resuming it would spend an attempt whose result Admission must refuse.

**(c) No budget is spent.**
- Manual §10.3: "a failed attempt spends no iteration". Catalogue §10.3: an iteration counts admitted `TASK_RESULT`s,
  and an attempt "spends no iteration budget".
- Catalogue §13's budgets: "An operational failure is a Dispatcher retry and spends no iteration".
- Manual §12.4's R0 row lists "suspension, resumption" apart from "iteration retry within budget".
- §15.3's resumption is "after the decision", with no "within budget", unlike §10.3's "may be dispatched again within
  its budget".

The one retry budget built, F95's, bounds the Executor's `REALIZE` and `RERUN` runs (`realize.py:85-93`, `:181-185`)
and the `CheckExecutor`'s check attempts (`checks.py:131-135`, `:223`). Those runs raise no reports, so a task that can
be suspended is never one of them. So a resumption writes no
`ATTEMPT` entry and changes no `(o, k)`. An operational failure of the new attempt itself would be a Dispatcher retry,
as for any attempt. No agent-task retry budget exists to spend.

**S-29 is not drafted.** If the check finds (b) or (c) unsettled, S-29 would carry these cases:
- reissue after an item-changing `AMEND`: finished, no `REISSUE`;
- after an `AMEND` of another item: resumed;
- a resumption's effect on `(o, k)` and on F95's attempts: none;
- a resumed attempt failing operationally: a Dispatcher retry.

Its proposed register row would be "§15.3 new attempt: the same task's attempt `(task, j)`, no reissue, finished when
non-current, no budget spent". The answers above are the reading's, not a Stage S settlement.

#### L9e-R7: finishing a task whose Dispatcher work is done (a gap the row does not name)

**Finding.** The journal finishes a task only through:
- `rerequest` (`requests.py:169-180`);
- `close_reading` (`journal.py:193-199`);
- `Collector.complete` (`collection.py:122-139`).

A task whose `TASK_RESULT` is admitted with no candidate, or whose candidate stops being pending without an
integrating request, is never finished. It holds its obligation in `issuable`. An implementer obligation's next
iteration `(o, k+1)` keeps `o`'s identity, so after a NO-PASS review it would never be issued again. F73's mechanical
retry starts "when a task finishes".

**Authority.** Finishing after an admitted `TASK_RESULT` realizes catalogue §8.3 step 7 ("every task ... ends with
exactly one request carrying its one `TASK_RESULT`") and F73's "when a task finishes". FINISHED is F67's "the task's
outcome is decided: it holds nothing more". It adds no new semantics.

**Proposed (D4), stated exactly (revision 1, N5).** In step 3 (iv), a running task `t` that steps (i) to (iii) did not
touch in this pass is finished when (a) or (b) holds, and (c) does not:
- **(a) Its work is done.** All three hold:
  - a `TASK_RESULT` bound to `t` (`binding.task == t`) is admitted;
  - no `X` exists such that `Items.pending` over items and parts (or `contract_pending`, R125) names `X` for `t`'s
    obligation and `Workflow.submitting_result(X)`'s binding names `t`;
  - no journaled integrating request of `t` is undecided.
- **(b) It is non-current while running.** L9e-R6's rows 1 or 2 hold for it (its obligation is gone, answered or
  discharged), or it has no admitted `TASK_RESULT` and row 4 holds (its contract revision is no longer the envelope's).
  A task with an admitted result and a pending `X` is left to (a), for row 3's reason (revision 2, R-N3).
  - This covers a task whose only `TASK_RESULT` was refused, for example `OBLIGATION_CONTRACT_STALE` (F36, F37), on
    every system and route, `/3` harness tasks included ((c) restricts (a) only).
    Today such a task is never finished. Under an R1 tightening it keeps its obligation, so it is never issued again.
    L9e-R6's stranding argument applies to running non-current tasks as well as suspended ones.
  - On a live route, the adapter cancels the session (the harness SPI's `cancel`, catalogue line 2422; F8). Any
    result that arrives later is refused (F36), as it would be anyway.
  - **Built since (Phase H plan, row D5; H9g, 2026-12-27; F73):** such a task stays open while an integrating request of
    it is undecided. The pass reports it under `recovered` and finishes it once the request is decided.
  - **Alternative:** finish only once Admission has refused a result of the task. A manual task might never submit
    one, which strands its obligation.
- **(c) An exclusion from (a) only (revision 2, R-B1).** (a) does not finish a `HARNESS` task on any ledger where
  `collection_system(state)` holds.
  - **Its reach.** That predicate is `state.h.ruleset(state.n)["system"] == "ssds-rules/3"` (`derivation/offers.py:24-25`,
    `ledger/schema.py:24`), so (c) covers every `HARNESS` task on every `/3` ledger, not only the signed collection
    fixture.
  - **Its reason.** For such a task, "its work is done" is `Collector.complete`'s to decide: it finishes the task after
    an `ACCEPT` or an empty collection (`collection.py:122-139`). The pass must not free the obligation between the
    result's admission and the collection.
  - **(b) still applies to these tasks.** A `/3` harness task made non-current while running is finished by (b),
    including one whose only result was refused `OBLIGATION_CONTRACT_STALE`. `Collector.complete` cannot finish it:
    it needs an admitted result (`collection.py:126-128`).
  - **Disclosed (revision 2, R-N4; pre-existing).** `Collector.complete` leaves a task open after a `REJECT`
    collection (`collection.py:136-138`). Such a `/3` harness task, still current, has no finisher. It is listed for
    L10 with the Collector as its owner. (b) finishes it if it later becomes non-current.

**Alternative.** Leave it, disclosed at L10 as unbuilt mechanical retry through the journal. It is outside C9-G7 to
C9-G10. The check of draft 1 agreed it belongs in L9e, since the pass is its only natural owner, within these limits.

#### L9e-R8: §5's integrating cases rerun through `serve`'s submitter (A9-G1, the row's last clause)

**Selection.** Every test L9d builds (and, for §5 rows that are already RA through them, L7e, L7f, L9b and L9c's)
that submits an integrating request by calling `integration_request` and `admit` itself is rerun with that submission
made by one `ServePass.run`. That covers §5 groups:
- 2 and 3: chain class and `unknown_lineage_owner_agent`, with their known-author integrations;
- 4: re-application with its `OVERTAKEN` form, the kept fence with D1/D2 re-gating, 730490d's fence form,
  `NOT_SETTLED` with `X'`, and 8a75346 N2's crash after the compare-and-swap;
- 5's S3 kept-fence cases;
- the PEM discriminators with an integrating half (#5, #16, A10-R1, and any L9d gives one).

Group 7 joins at L9g after 7b. Excluded, since their producer is not I6's:
- records-only cases (route 3's transformation-review form, S5 §8's records-only requests);
- L8n's human `AMEND` carrier (a human-produced candidate);
- PEM cases at the reader, derivation or interface owners.

The exact test list is L9d's index (L9a's §5 rows with L9d's tests), so it is fixed when L9d's build closes.

**Precondition (revision 1, N4).** Today's integrating tests do not journal their producing task:
`test_gate_lift_l7d`, `l7e`, `l7f_contract`, `l8c`, `l9b` and `l3e` construct no `Journal` and call no
`schedule.issue`; only `test_phase_f_step8g_i` does. The pass reads open tasks from the journal, and so does
`rerequest`. So each rerun first issues its producing task through the journal (`schedule.issue` with an `Issuer`).
- That changes the task id (`task-<position>-...`, `schedule.py:37-40`), and with it the identities of the records
  bound to the task.
- So a rerun's records are not byte-equal to the L9d test's. The rerun changes two things: the journal-issued task,
  and the pass as submitter.

**What a rerun asserts.**
- **The same request, within the rerun.** The pass's request is byte-equal to `integration_request(issued, X, n, head)`
  computed in the same rerun, from the same `Issued`, `X` and head. That shows the pass submits what the explicit
  composition would.
- **The same outcome.** The decision, reason codes and publication outcome class are those the L9d test expects,
  with the same cited expected values (§5's rows, the register and the Stage S cases). Identities that depend on the
  task id are not compared. No expected value is taken from the pass.
- **Failure points.** Where the case interposes at a failure point (a pause, a crash, a hooked publisher), the hook
  stays on the composition's `Publisher`.

**Sequencing.** The reruns follow L9d's build. L9e-R1 to L9e-R7 need only L9a and L9b, and can be built first, as
L9e's first commit. The reruns are its second.

#### L9e-R9: owned surface, order and what is deferred

**Owned surface.**
- `dispatcher/serve.py`, new: `ServePass`;
- `dispatcher/journal.py`:
  - `suspend`'s `reports` and docstring;
  - `resume`'s gate through `resumption_waits`;
  - `RESUMED`'s `attempt` and covered reports, and an accessor for the current attempt;
- `dispatcher/collection.py`: `handoff` refuses a suspended task;
- `dispatcher/realize.py`: `recover`'s filter (L9e-R2);
- `dispatcher/requests.py`: docstrings only;
- `dispatcher/__init__.py`: the export;
- `derivation/attention.py`: `blocking_reports` and `resumption_waits`, the shared selection helper, and C59's answer
  if A;
- `derivation/__init__.py`: the exports;
- the tests:
  - new `test_gate_lift_l9e*.py`;
  - `NotWired`'s expected list;
  - `ResumeGate1`'s docstring.

Nothing else. In particular:
- not `cli.py`, Admission, the schema or `publish.py`;
- not the Manual, the catalogue, release state or PEM;
- not the design models.

**Order against 7a.** The row's reason to precede 7a ("suspended tasks are open tasks for the quiescence list") falls
away under S-25 (b), which says the list names legacy-process runs bound to `p` and that "SSDS's own open or suspended
tasks are governed by derivation" (round record, batch 10, S-25 (b); SD-228). That reading binds once G2 workplan
revision 10 passes its check. L9e has no other reason to precede 7a:
- 7a "needs no integration" (Phase G plan §3, line 149);
- 7a reads no Dispatcher state;
- its owned surface (Admission's window, derivation's frames and history) does not meet L9e's.

**Proposed parts-table change.**
- L9e's "Waits on" becomes: C59 for the `/3` trigger's `BLOCKER` cell; L9d's build for L9e-R8.
- 7a's "Waits on" drops "L9e".
- L9g waits on L9e-R8, since group 7's integrating cases at their real owner go through the pass.

**Deferred, not claimed.**
- **F1 and L10:**
  - every case on a real ledger;
  - a live harness's continuation of an attested session, and a credential that survives a restart (F8);
  - R193's `/1` reach (L9e-R3), and the `/1` resumption after `ESCALATE` or `CHALLENGE` (L9e-R4);
  - which session a live attempt runs in (L9e-R6 (a), with F8);
  - a suspended task whose `WAITING` never recovers (L9e-R6, row 6);
  - a `/3` harness task left open by `Collector.complete` after a `REJECT` collection (L9e-R7 (c), R-N4; pre-existing);
  - the `--handoff-task` route's refusal of a suspended task (What does not change);
  - the `/1`-`/3` asymmetry, if C59 is answered B or B-interim.

## Tests owed

The tests are signed and run through the real Admission and the real `Publisher` on scratch ledgers, with the pass as
the submitter. Derivation-only cells are marked FX. Expected values come from the cited texts and the model cases,
never from the code under test.

| # | What | Includes; expected values cited |
|---|---|---|
| T1 | the submitter (L9e-R2) | **due:** one pass submits exactly `integration_request(issued, X, n, head)` (byte-equal), Admission accepts, `B_n -> C_n` lands, the journal has `REQUEST` then `DECIDED`, the task is `FINISHED` (I6, R99, F73). **Not due:** with `REVIEW(X)` open, no `REQUEST` is journaled and the report names `review`. **Adopting `X`:** never submitted, `adoption` (I11). **`CONTRACT` task:** `claims: []` (R125). **Order:** two tasks due, one submission per pass, the second on the next pass after re-derivation. **`PublicationWaiting`:** undecided, then resubmitted in identical bytes (§22.4). **Crash:** after `submitted` and before `admit`, recovery resubmits identical bytes. **Merit `REJECT`:** finished, and `rerequest`'s next task reported, not issued (F73). **No `Issued` held:** not submitted, reported. **Real ledger:** `shadow_boundary` as entry policy gives `BoundaryRefused` and the ledger is unchanged (F1). **Recovery:** `Executor.recover` leaves an integrating request alone. `NotWired` updated; `NoProductionWiring` unchanged |
| T2 | the `/3` trigger (L9e-R3) | Each record is admitted through signed Admission as a mid-task report bound to an open task. **Suspends:** a blocking `HUMAN_QUESTION`; a `serious: true, blocking: false` `CHALLENGE` (SD-219). **Suspends nothing:** a `blocking: false` `AMENDMENT_REQUEST`; a report bound to another task; a report that does not act. **Per C59:** a `BLOCKER` without the flag suspends (A, C) or not (B, B-interim). **Two reports in one pass:** one `SUSPENDED` entry covering both. **Decided before the pass:** suspended and resumed in the same pass as attempt 2 (§15.3). **Raised while suspended:** covered by the `RESUMED` entry; the next pass does not re-trigger. **While suspended:** obligation not re-issued (`issuable`); integration held although `integration_due` holds; `Collector.handoff` refused |
| T3 | the `/1` trigger and gate (L9e-R3, L9e-R4) | On a scratch `/1` ledger. **Suspends:** a `BLOCKER`, with the flag true, false or absent (F67). **Suspends nothing:** a blocking `HUMAN_QUESTION`, `AMENDMENT_REQUEST` or serious `CHALLENGE` (R193). **Resume after the decision:** a `MATERIAL` `BLOCKER` resumes after an admitted `RESOLVE_LOCAL`, with its attention still derived; likewise after `ESCALATE` and after a `CHALLENGE` outcome (L9e-R4's D4 choice). **`DECLINE`:** the task resumes when still eligible, and is finished when its obligation is gone (catalogue §15.5's "resumes or ends", read through L9e-R6's table). **Waits:** the journal refuses to resume while the `COORDINATE` is open. **Carried:** `ResumeGate1` unchanged |
| T4 | re-suspension (L9e-R5) | **On `/3`:** resumed after `ANSWER`, then re-suspended when the answer is withheld by a loss boundary and when it is revoked; the earlier attempt's admitted records unchanged (S-20); resumed again after a new answer as attempt 3. **Order (B2):** a task resumed as attempt 2 that raises a new blocking report r2 is suspended once, by the trigger, covering r2; after r2's resolution it resumes as attempt 3; the following pass records nothing, and no attempt 4 exists. **On `/1`:** a `COORDINATION_DECISION` challenged and upheld re-suspends (§15.2) |
| T5 | the new attempt (L9e-R6) | **Same task:** no new `ISSUED` or attestation; `journal.envelope(t)` unchanged; no `REISSUE` derived. **Attempt `j`:** the journal's attempt accessor gives 2 after the first resumption and 3 after the second, and the pass's report hands that `j` to the route (Admission accepts any digits, so the admitted actor `agent:<t>/<j>` is not the discriminating assertion). **Workspace:** the same one returned on the `/3` collection fixture. **Journal level only (N3):** no new attestation is recorded. **No budget:** `(o, k)` and `journal.attempts(o)` unchanged by a resumption (§10.3, catalogue §13). **Item-changing `AMEND`** (through L7f's principal route): finished, not resumed, no `REISSUE`, and the new task issued at the new head once `READY`. **`AMEND` of another item:** resumed. **Answered while waiting (B1):** a suspended review task whose `REVIEW` is answered by an authenticated human's judgment on its target is finished; a suspended adjudication task whose `ADJUDICATE` is answered by a human's `ADJUDICATION` is finished (row 2); a suspended coordination task whose `COORDINATE` is resolved by a human's decision is finished (row 1, R-N2). **Result admitted, revision changed (R-N3):** a suspended task with an admitted result and a pending `X`, after an R1 tightening, is resumed journal-only, not finished; `REVALIDATE(x)` is derived, no integrating request is due until the re-attestation `x2` exists, and then exactly one request is submitted, bound to the task's envelope (I3, I6). **Discharged:** finished. **Not `READY`** (a review task with no eligible judge): stays suspended, then resumes when a judge is eligible. **A task whose result is admitted:** resumption hands no attempt and releases its integration |
| T6 | finishing (L9e-R7) | A NO-PASS review of `X` leaves the implementer task finished, and `would_issue` gives iteration `k+1`'s task (F73); a records-only result's task finished; a task with a submittable `X` not finished; a task with an undecided journaled integrating request not finished. **Refused result (N5):** a running task whose result was refused `OBLIGATION_CONTRACT_STALE` after an R1 tightening is finished, and a new task under the new revision is issued once `READY`. **Harness exclusion (N5, R-B1):** on the `/3` collection fixture, a `HARNESS` task whose result is admitted is not finished by (a) before `Collector.complete`, which finishes it. **A `/3` harness task made non-current (R-B1):** one whose only result was refused `OBLIGATION_CONTRACT_STALE` after an R1 tightening is finished by (b) |
| T7 | the model cases at the pass, on `/3` (N8: `attention_alone_does_not_resume_blocker` holds only under `/3`'s set) | `cases_gl_attention.py:166-173`: `question_answer_resumes` (`True`), `attention_alone_does_not_resume_blocker` (`False`), `all_blocking_reports_must_resolve` (`False`), `resolved_but_other_wait_remains` (`False`). L9a's index rows 134-137 move from "waits L9e" to RA |
| T8 | the reruns (L9e-R8) | each selected L9d test, its task issued through the journal, run through the pass; the request byte-equal to `integration_request` from the same `Issued` within the rerun; the same decision, reason codes and outcome class as the L9d test expects |

**Mutants**, each killed by a named test:
- the trigger misses a non-blocking serious challenge;
- the `/1` trigger counts a `HUMAN_QUESTION`;
- the `/1` gate reads R189's full set (a `MATERIAL` `BLOCKER` never resumes);
- the trigger only on unresolved decisions (a decision admitted between passes is skipped);
- a one-shot gate (no re-suspension);
- resumption issues a new envelope;
- resumption writes an `ATTEMPT`;
- a non-current task resumed;
- a suspended task's integration submitted;
- the pass submits with `unmet` non-empty;
- two submissions in one pass;
- recovery changes the request's bytes;
- `Executor.recover` resubmits an integrating request;
- an answered obligation's suspended task stays suspended (B1);
- re-suspension before the trigger (B2);
- `handoff` not refused while suspended;
- R7 finishes a task with a submittable candidate;
- the `/1` trigger skips a `BLOCKER` whose flag is false or absent;
- the attempt number counted from 1 at the first resumption (N1);
- (c) applied to (b): a `/3` harness task made non-current is never finished (R-B1);
- the contract-revision row before the admitted-result row: a task holding an integration is finished and its `X` never submitted (R-N3).

**Regression.**
- the SSDS and Core suites;
- the protocol suite;
- `run_models.py --seeds`, with no model changed;
- R109's dump digest, unchanged.

## Questions for the stakeholder

| Question | Recommended answer | Alternatives and their cost |
|---|---|---|
| **C59 (SC-L9e-1): a `BLOCKER` without `blocking: true`.** Manual §15.1's table gives the `BLOCKER` "the raising task" under "Can block", with no "(if blocking)", unlike its siblings. R189 as SD-219 decided counts only the flag and serious challenges, and the schema lets a `BLOCKER` omit the flag. On `/3` such a `BLOCKER` suspends nothing, while on `/1` F67 suspends on every `BLOCKER`. | **A: amend R189.** A blocking report of `t` also includes every acting `BLOCKER` bound to `t`, whatever its flag (§15.1's table). It is built in the shared selection that `resumption_blockers` and the `/3` trigger read, with a signed counterexample test and a Codex recheck, as SD-219 was. The schema's acceptance of a `BLOCKER` with the flag false or absent is disclosed at L10 as a pre-existing divergence. `State.status1` reads only challenges (`derivation/state.py:948-957`), so it is unaffected. **Cost:** the flag becomes inert on a `BLOCKER`. An agent can no longer raise a non-blocking blocker, such as an environment problem it works around; it would raise a `FINDING` or a non-blocking `AMENDMENT_REQUEST` instead. **Reach:** `resumption_blockers` is system-independent, so its output widens on `/1` fixtures too. Behaviour there is unchanged, since the journal's `/1` call goes through `resumption_waits`' `/1` branch and the `/1` trigger already counts every `BLOCKER` | **B-interim: keep R189 literal now, and send §15.1's wording to the later Manual amendment batch.** SD-212 anticipates "a Manual wording clarification ... with a later amendment batch", and SD-222/SD-223 set the precedent. The `/1`-`/3` asymmetry is disclosed until that batch decides. **B: keep R189 literal for good.** Its best arguments: "Can block" is a heading of capability; §15.1's prose gives every report a blocking flag; catalogue §3's kinds row gives the `BLOCKER` a "blocking flag" with no "always", unlike the challenge row's "`serious` (always blocking)"; §15.3 says "any blocking report"; and L8m recheck N4 put this question and was answered "the field". Its cost is the `/1`-`/3` asymmetry, disclosed at L10. **C: A plus an every-system Admission refusal** of a `BLOCKER` without `blocking: true`. That is a new refusal outside L9e's surface, needing its own detailing and checks |

## Notes for the check

- **N1, L9e-R6's sufficiency.** Draft 1's check agreed that S-20's "subject to current eligibility" with F36
  owns finishing a non-current task, so S-29 stays undrafted. The table's rows 2 to 4 (revision 2's order) and row 6 are to be checked.
- **N2, L9e-R7.** The check agreed it belongs in L9e. Its exact rule (revision 1) is to be checked.
- **N3, L9e-R3's held-work choices.** The integration is held for a suspended task, and `Collector.handoff` refuses one,
  which also changes `--handoff-task` (disclosed). These are D4 choices with alternatives stated.
- **N4, R193's `/1` reach and L9e-R4's `/1` `ESCALATE`/`CHALLENGE` choice.** They are recorded for L10 and the end
  review, not changed.
- **N5, the order in step 3 (L9e-R2).** It is to be checked against T4's B2 cell.

## Evidence state, memory and scientific checks

**Basis.** The readings rest on these sources:
- the baseline's production owners, read with line citations;
- the Manual and catalogue text quoted above;
- the round record's batch 8 S-20 and batch 10 S-25 (b) text;
- SD-212, SD-218, SD-219;
- the plan's §4.11, its revisions 179-186, and L8m's R189;
- surveys A and C, and L9a's index.

**Probes**, read-only and derivation-level (FX, `_scenario.Scenario`), on the baseline:
- **P1:** a `BLOCKER` bound to a task with `blocking` true, false or absent, on `/3` and on `/1`.
  - `record_violations` accepts all three. The script calls it on each record before admission since revision 1
    (N9), and its rerun printed `[]` for all six.
  - `resumption_blockers` names one obligation only with the flag true.
  - Its `COORDINATE` is derived in every case.
- **P2:** on `/1`, a `BLOCKER` bound to a task, `ROUTINE` and `MATERIAL`, answered `RESOLVE_LOCAL`, `ESCALATE` or
  `DECLINE` by a human `COORDINATION_DECISION`.
  - The `COORDINATE` closes in every case.
  - A `MATERIAL` one's `HUMAN_ATTENTION` stays.
  - An `ESCALATE` adds an escalation attention.

The probes ran through no signed Admission. T2 to T5 owe that.

The existing modules `test_gate_lift_l8m_routes`, `test_phase_f_step8c` and `test_phase_f_step8g_i`, and the
classes `NotWired` and `NoProductionWiring`, pass at the baseline. No orchestrator code or test was changed, and no
real or live ledger was touched.

**Project memory.** PEM was checked because SC-L9e-1 has SC1's structure (a suspected recurrence). The accepted base
on `main` lists the families FF-001, PC-001, SP-001, SP-002 and DS-001.
- **Historical applicability set:** DS-001 applies as a caution (a scratch composition qualifies only mechanical
  properties; the real ledger stays unexecuted). The other four are not applicable: they concern publication and
  profiles.
- No PEM is modified.

**Scientific checks.**
- **Findings:** SC-L9e-1, L9e-R7's gap, R193's `/1` reach and L9e-R4's `/1` choice. There is no scientific finding.
- **Realized results:** none were produced or reviewed, and no gate evidence was prepared.
- **Variants:** none were selected.

**Stop conditions.**
- **Owner unrealizable.** A build finding that a decision cannot be realized as decided: stop and route it to its
  owner.
- **Rerun differs.** A rerun whose pass-made request differs from the explicit composition's: stop. The producer
  changed.
- **Forbidden construction.** Any need to construct a `Publisher` in `src` or wire the pass into `cli.py`: stop. That
  is R109's and F1's.

## Revision 1: repairs after the same-family check of `02fe465b`

The check (Claude, `scratch-l9-2026-11-20/l9e/check-02fe465b.md`) was NO-PASS on B1 and B2, with N1-N9 and SC-L9e-1's
fairness notes N-SC1 to N-SC4. It raised no new SERIOUS CHALLENGE and confirmed SC-L9e-1's routing.

**Blockers.**
- **B1, an answered or discharged obligation.** L9e-R6 (b) now has an ordered eligibility table. Row 3 (row 2 since revision 2)
  finishes a task whose obligation is `ANSWERED` or discharged. Row 6 keeps only a `WAITING` suspended, disclosing that it may never
  recover. T5 gains the answered-while-waiting cells, and the mutants list gains B1's mutant.
- **B2, the order in step 3.** L9e-R2's step 3 now states the order: (i) trigger, (ii) re-suspension only when (i) did
  not act, (iii) eligibility and resumption, (iv) finishing only for a task (i) to (iii) did not touch.
  - It shows that the check's trajectory now ends at attempt 3, and why the other order gives attempt 4.
  - `RESUMED` now covers the reports present at resumption, so a report raised while the task was suspended does not
    re-trigger.
  - L9e-R3 and L9e-R5 cite the order. T2 and T4 gain cells, and the mutants list gains B2's mutant.

**Notes.**
- **N1, the attempt formula.** `j` is now 2 plus the earlier `RESUMED` entries, matching T2 and T4.
- **N2, `/1` resumption.** Resuming after `ESCALATE` or a `CHALLENGE` outcome on `/1` and `/2` is now a D4 choice with
  two alternatives (stay suspended, which strands; finish, as `DECLINE`'s "or ends"), listed for L10. Catalogue
  §15.5's outcomes are each read, and `DECLINE`'s "resumes or ends" is modelled through L9e-R6's table.
- **N3, the session.** "Same session" is a D4 reading deferred with F8, with both texts cited. T5's "no new
  attestation" is a journal-level assertion only.
- **N4, the reruns.** L9e-R8 now states that each rerun first issues its task through the journal, which changes task
  and record identities. The byte-equal comparison is within the rerun, from the same `Issued`, and "the pass is the
  only change" is withdrawn.
- **N5, finishing.** L9e-R7's rule is now exact:
  - (a) the work is done (a result admitted, no submittable `X`, no undecided request);
  - (b) the task is non-current while running, covering a refused `OBLIGATION_CONTRACT_STALE` result;
  - (c) a `HARNESS` task on the `/3` collection fixture is excluded, being `Collector.complete`'s.
  T6 gains those cases.
- **N6, `--handoff-task`.** The route's refusal of a suspended task is disclosed under "What does not change" and in
  the deferred list.
- **N7, citations.**
  - F36 and F37 are cited for the refusal and its routing.
  - F95's budget is stated to also bound the `CheckExecutor`'s attempts.
  - Line ranges are corrected: `realize.py:85-93` and `:402-404`, `engine.py:145-146`.
- **N8, tests.**
  - T5's attempt cell asserts the journal's accessor and what the pass hands out.
  - T7 is marked `/3`.
  - Five mutants are added: B1's, B2's, `handoff` not refused, R7 finishing a submittable task, and the `/1` trigger
    skipping a flagless `BLOCKER`. A sixth, the off-by-one attempt number (N1), is added too.
- **N9, P1.** The probe script now calls `record_violations` and was rerun: `[]` in all six cases, with R189's set and
  the `COORDINATE` as before.

**C59's fairness notes.**
- **N-SC1.** Option A no longer names `State.status1`, which reads only challenges.
- **N-SC2.** A's cost is stated: the flag becomes inert on a `BLOCKER`.
- **N-SC3.** B's best arguments are given, and the B-interim option is added (literal now, §15.1's wording to the later
  Manual amendment batch). The SERIOUS CHALLENGE section gains the text that leans toward B.
- **N-SC4.** A's widening of `resumption_blockers` on `/1` fixtures is stated, with behaviour unchanged.
- The recommendation stays A.

## Revision 2: repairs after the recheck of `803a0165`

The recheck (Claude, `scratch-l9-2026-11-20/l9e/recheck-803a0165.md`) closed B1 and B2. It was NO-PASS on R-B1, which
revision 1 introduced, with notes R-N1 to R-N4. It raised no new SERIOUS CHALLENGE.
- **R-B1, repaired.** L9e-R7 (c) now restricts (a) only, and states its true reach: every `HARNESS` task on every `/3`
  ledger, since `collection_system` is "the ruleset is `ssds-rules/3`". (b) finishes a `/3` harness task made
  non-current, including after a refused stale result; draft text claiming otherwise is corrected. T6 gains the cell
  and the mutants list gains "(c) applied to (b)".
- **R-N1, applied.** Step 3's ordering sentence now says exactly which rules can act together.
- **R-N2, applied.** Row 2's examples are a review answered by a human's judgment and an `ADJUDICATE` answered by a
  human's `ADJUDICATION`. A resolved `COORDINATE` is attributed to row 1. T5 is updated.
- **R-N3, reordered.** The admitted-result row now precedes the contract-revision row, with the reason: a task's
  admitted `X` stays derivation's and Admission's to integrate or refuse, and finishing the task would strand the
  pending candidate. L9e-R7 (b) is aligned. T5 gains the cell and the mutants list gains the reversed order.
- **R-N4, disclosed.** `Collector.complete` leaves a task open after a `REJECT` collection (pre-existing). It is
  listed for L10 with the Collector as its owner.
