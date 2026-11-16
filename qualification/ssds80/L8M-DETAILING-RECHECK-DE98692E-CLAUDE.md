*Copied unchanged from the same-family (Claude subagent) report in the session scratchpad, below this line. Claude repaired B1 and N1-N3 in the draft's revision 3.*

# L8m detailing recheck: `de98692e` (Claude, same family)

Subject: `git diff 68ba14ed..de98692e` in the clone `scratchpad/l8m-detail` (branch `claude/l8m-detailing`). That
covers draft revision 2 (`workplans/active/SSDS-8.0-G2-L8M-DETAILING-DRAFT.md`), gate-lift plan revision 169, the
option descriptions added to stakeholder item 133, and the two copied recheck reports. Governing SSDP 7.2.1.

This is an independent same-family check of a repair another Claude context wrote. It was read-only. The only file
written is this report. `orchestrator/`, `source/`, `PROTOCOL-RELEASE-STATE.yaml` and `PROJECT-ENGINEERING-MEMORY.md`
are byte-identical across the interval, so every code locator below is the baseline's (`c90581eb`). Draft line
numbers are at `de98692e`.

## SERIOUS CHALLENGE

None. Nothing I read shows SD-210 to SD-218, batch 8's S-19 to S-22, or the Manual owners to be false,
contradictory or unrealizable. The blocker below is in the detailing and goes back to it.

## Verdict: NO-PASS (B1)

Every listed finding is closed except one boundary case of the new R186 dispatch. That case re-creates, for the
control families, the defect same-family B1 found for notifications. It is a one-sentence repair, and the request is
still refused in every case. Only the refusal code set is wrong, but R186 and T3/T11 now promise exact code sets.

## Blocker

**B1. R186 says the control families keep the R30 branch, but its parenthetical defines them as "the ids R30 and R81
already resolve". R81 resolves fence and late attentions only while they are derived. So on `/3`, an answered (or
ended) fence or late attention, and an ended PEM attention, fall into "every other target" and lose R30's codes.
That contradicts R186's "unchanged" statements.**

Location: draft `:255-256` (control-family bullet), against `:257-260`, `:303` ("On `/3`, the control families keep
R30's outcome and supersession refusals"), `:35-36`, `:201`, T3 `:479` ("a control-family HD keeps R30's codes") and
T11 `:487`. The earliest owner is the L8m detailing (R186).

- **The ids R30 and R81 resolve.** That set is `Workflow.decision_attentions`: PEM attentions derived or answered
  (`pem_attentions`, `derivation/workflow.py:334-339`), plus fence and late attentions **intersected with the derived
  set** (`workflow.py:284-295`).
- **Answered ones leave the derived set.**
  - A fence attention is derived "until its decision counts" (`derivation/reports.py:1207-1218`).
  - A late floor is dropped once `late_answer(n)` is not None (`reports.py:405-410`).
  - A fence attention also ends unanswered when the admission becomes late (`:1213`).
  - A PEM attention whose obligation stops waiting is no longer derived or answered either.
- **What the baseline gives.** Today the R30 branch (`admission/authorize.py:161-167`) applies to every HD. So on
  any system, a second answer, an author's correction or a non-ACCEPT/REJECT outcome naming an answered fence or late
  attention gets the R30 codes plus `Legality`'s `OBLIGATION_NOT_DERIVED` (`admission/legality.py:150-153`). For
  example:
  - `{AUTH_SUPERSEDES, OBLIGATION_NOT_DERIVED}` for a correction;
  - `{SCHEMA_UNSUPPORTED, OBLIGATION_NOT_DERIVED}` for an `ANSWER`.
- **What R186's parenthetical gives instead.** Those targets are not in the resolved set, so they fall under "Every
  other target … an unknown id". `authorize` then skips R30, and the generic supersession check passes an author's
  same-target correction (`authorize.py:353-381`: HD is support-tier, `supersession_target` is non-None and HD has no
  independence requirement). The record gets `{OBLIGATION_NOT_DERIVED}` alone.
- **What breaks.** The request is still refused, but three statements are false for these inputs:
  - "keep R30's outcome and supersession refusals" on `/3`;
  - T3's "a control-family HD keeps R30's codes";
  - the "What does not change" bullet on control-family supersession.

  An implementation that follows the parenthetical, which is the obvious reading because it names existing code,
  diverges from the stated contract silently. T11 cannot catch this unless it tests answered or ended
  control-family targets.
- **The two definitions disagree.** R182 (`:92-93`) defines the control families by target **shape**. The
  parenthetical narrows them to **resolved ids**, and R186 picks the narrower one.
- **Repair.**
  - Classify a control-family attention by family membership enumerated from its owners, whether it is derived,
    answered or ended: fences from `s.fences`, late from the publication's `late` set, PEM from the route-2
    unavailable history. Then R30's branch and `Legality`'s existing R30/R82 gate apply to every such id.
  - Alternatively, state that answered or ended control-family ids take the "other target" path, and give their
    exact code sets as a disclosed `/3` change.
  - Either way, add exact-code-set cases to T3/T11 on `/3`: a second fence answer, an author correction of a counted
    fence answer, and an HD naming an answered late attention. Each should equal the baseline's codes.

## Closure of the recheck findings

| Finding | State at `de98692e` |
|---|---|
| Codex B1 / same-family N4 (resumption owner) | Closed. R189 `:360-378` composes `Reports.obligations` (`{report: r}`: attention, and `COORDINATE` except for `CHALLENGE`, `reports.py:296-307`) with `Workflow._challenge_obligations` (`{record: r}`, `workflow.py:849-855`) and the escalation attention. "Blocking report" means `fields.blocking`, the report and challenge field (`ledger/schema.py:206`, `:473-475`). I found no other report-keyed or challenge-keyed routing obligation (`grep` for `{"report"` and `{"record"` producers: the only other `{record}` producers are `ADJUDICATE_DISAGREEMENT` and `REVALIDATE` on judgments). T9 has the Codex counterexample and the escalation case. See question (c) for the escalation's admissibility. |
| Codex B2 / same-family B1 (authorize dispatch) | Closed for nine-kind, unknown and non-attention targets; open for answered or ended control families (B1 above). Realizability: `authorize` is called only from `Engine.authorized` (`engine.py:1769`), whose three callers (`:1390`, `:1425`, `:1500`) all have the held head `support` in scope, the same object `Legality(support, …)` receives (`:1386`, `:1498`; `legality.py:81-84`). So a held-head classification can be computed once and passed into `authorize`. The salvage call at `:1425` sees only never-lost records, never an HD. |
| Codex N1 / same-family N1 (atomicity premise) | Closed. `:235-243` now rests on the real classifications: `blocking` subtracts only `alone` (`engine.py:117-123`), and `never_lost`/`adverse` exclude HDs (`admission/request.py:214-222`, `derivation/outcomes.py:20-25`). |
| Same-family B2 (onset recursion) | Closed: see question (b). There are two notes: N1 (`binding_index`) and N2 (cost). |
| N2 (unanswered notification left the set) | Closed (`:286-290`, T3). |
| N3 (digest exception) | Closed (`:411`). T5's golden comparison is over inspector text, not the digest, so it stays consistent. |
| N5 (F-e run identity) | Closed, flagged as a D4 choice with its alternative (`:107-110`). |
| N6 (option descriptions) | Closed: see question 3. |
| N7 (re-suspension on the L9 list) | Closed through revision 169's sentence. Its wording ("SD-218 also adds") reads as if SD-218 had changed, when only the plan's summary was short. This is cosmetic. |
| N8 (revision label) | Closed (`:3-5`). |

## Answers to question 1

**(a) Can `authorize` get a held-head classification?** Yes, see the table above. The classification is fixed per
request: it does not change between authorization rounds, which rebuild only the trial. The generic `_record_codes`
checks still run on every HD (`authorize.py:139-188`): role, `qualified`, the generic supersession check and
`_supersession_unbuilt`. So "the codes come only from the table" (`:258-259`) is slightly too strong (N3). For the
cases T3 lists, the generic checks add nothing.

**(b) Does moving onset-bearing attentions out of `base_obligations` break a reader, and does it remove recursion?**

*Readers.* Nothing breaks.
- The only same-state readers of `base_obligations` (`grep`) are:
  - `Workflow.obligations` (`workflow.py:214-215`);
  - `rejection_coordinations` (`reports.py:1459`, `PLAN_ACCEPT` only);
  - `_refused_reviews` (`:1519`, `JOINT_INVARIANT`/`SPEC_REVIEW` only);
  - `_revalidations` (`workflow.py:1166`, `ACCEPT`/`GATE`/`PLAN_ACCEPT` only).

  None of them reads a `HUMAN_ATTENTION`.
- The offer attention's other readers read `Workflow.obligations`, which still contains it:
  - the readiness text at `workflow.py:1467` (on `/3` replaced by R188);
  - `Legality._derived`;
  - `render` and `Briefing`.
- One reader the draft does not name: `binding_index` calls `_disagreement_obligations` and `_intake_obligations`
  directly (`workflow.py:998-1000`). So the move also takes the offer attention out of the `/3` binding index. That
  is harmless, because `Conformance.bound` falls back to `issued_obligation`'s historical `obligations`
  (`conformance.py:383-386`). It should still be stated (N1).

*Recursion.* It is removed as specified, with one premise the draft leaves implicit.
- **Readiness.** The no-judge predicate's `readiness(o)` (`workflow.py:1440-1528`) deliberately avoids the same
  state's `obligations` (`items.py:445`'s comment). Its same-state reads are:
  - `base_obligations` (through `rejection_coordinations`);
  - `binding_index` (through `memory_waits`, then `Workflow.unavailable`, then `Reports.unavailable`, which reads
    `c.bound`; `reports.py:1086-1090`).
- **`binding_index` stays clean.** Because the offer attention leaves `_disagreement_obligations` itself, and the F-e
  and budget attentions are never put in `_intake_obligations` (`:124-126`), `binding_index` holds no onset-bearing
  attention. `Reports.identities`, which `binding_index` also includes, holds only notifications
  (`reports.py:349-363`).
- **Historical reads terminate.** `readiness` can read a strictly earlier state's full `obligations` through
  `issued_obligation` (`conformance.py:155-169`). The issue position precedes the result's admission, so the scan
  ends.
- **The intake queries** read no obligations: `Consequences.intake`, `intake_classifications`,
  `intake_dispositions`, `offer_dispositions` (`workflow.py:384-472`, `offers.py:292`).
- **The offer condition.** Its restated predicate (`:128, 137-138`) matches `_disagreement_obligations`' logic
  (`workflow.py:857-873`).

**(c) Is R189's composed set complete, and is the escalation attention admissible under SD-212?**
- **Complete.** It is complete with respect to the routing owners (see the table).
- **Admissible.** SD-212 says the task resumes "only after every decision it needs is in force". S-20 (round file
  `:871-899`) says a report `COORDINATE` answered `ESCALATE` leaves an escalation attention that "owes human
  response". So counting that attention as needed is a reading within SD-212's text. It keeps the gate closed longer,
  never shorter, and it is flagged as a D4 choice with its alternative (`:369-372`). R187's S-1 exception (no
  escalation attention for a realignment) keeps it from requiring an attention that is never derived.

## Question 2: new semantics

No semantics beyond SD-210 to SD-218, apart from B1's unintended code-set change. The F-e reading, the escalation
inclusion and the `content_ref` shape are each flagged as D4 choices with their alternatives.

## Question 3: item 133 and the plan

- **The addition is verbatim.** I extracted the session's `AskUserQuestion` call and its result from the parent
  session transcript, read-only. The two added paragraphs reproduce the four option labels and descriptions
  verbatim. The recorded answers ("Defer the merge (Recommended)", "Carry to L9 (Recommended)") match the tool
  result.
- **It agrees with the draft's table.** The descriptions match the draft's "Questions for the stakeholder" table in
  substance. That table is byte-identical to its pre-answer text at `48edb5ee`. The dialog wording differs slightly
  ("shared-outcome display" for "intersection display", "directly recorded" for "journaled"), and that is the
  dialog's own text.
- **The decision is unchanged.** The diff adds only those 4 lines: SD-217, SD-218 and the questions are untouched.
- **Plan.**
  - The front matter parses with `yaml.safe_load` at both revisions, with `7.2.1`.
  - Revision 168's status text is kept verbatim after the new head.
  - Revision 169 is added above the earlier history, and §4.10's row is updated.
  - `git diff --check 68ba14ed..de98692e` is clean.
  - Both copied reports are byte-identical to their sources below the provenance line.

## Notes

- **N1.** State the invariant as "no onset-bearing attention in any same-state fact the predicates read:
  `base_obligations` and `binding_index`". Say that on `/3` the offer attention leaves the binding index. Extend T8's
  "not in `base_obligations`" check to `binding_index`. An implementation that keeps today's binding-index
  membership would recurse through `readiness`, `memory_waits`, `unavailable` and `Conformance.bound`.
- **N2.** The cost sentence (`:146-149`) understates the work. A prefix's non-attention facts can pull a strictly
  earlier state's full obligations, with their own onsets, through `Conformance` and `issued_obligation`. This is
  bounded and covered by the stop rule. A cost claim only.
- **N3.** "The codes come only from the table" (`:258-259`) omits the generic `_record_codes` checks, which still
  apply. One example: an HD superseding a `PLAN_ACCEPTANCE` gets `SCHEMA_UNSUPPORTED` from `_supersession_unbuilt`.
  Say "the R30 branch's codes are replaced by the table's; the generic authorization checks stay".

## What I ran

- **git:** `log`, `diff` (including `-U0`, `--stat` and `--check`), `show` of the plan and draft at `68ba14ed`,
  `48edb5ee` and `de98692e`, and checks that the code, source, release-state and PEM paths are unchanged.
- **Python (`-I`):** parsed the plan's YAML front matter at both revisions and checked that the status suffix is
  kept. Extracted the `AskUserQuestion` input and result from the parent session transcript, read-only.
- **diff:** compared both copied reports with their sources.
- **Reading and grep** over `orchestrator/src/ssds`:
  - `admission/engine.py`, `authorize.py`, `legality.py` and `request.py`;
  - `derivation/workflow.py` (obligations, `base_obligations`, `binding_index`, intake, disagreement, `readiness`);
  - `derivation/reports.py` (obligations, identities, escalations, `waiting_attention`, floors, fence and late,
    `unavailable`);
  - `derivation/conformance.py`, `judgment.py`, `outcomes.py` and `offers.py`;
  - `interface/render.py` and `derivation/briefing.py` for the digest;
  - the S-20 text in the Stage S round file and SD-210 to SD-218 in the register.

## What I did not examine

- I ran no tests, probes, models or Admission fixtures. B1 and the answers above rest on reading the code.
- I did not trace every `readiness` branch for a hidden same-state `obligations` read beyond those listed. I relied
  on `items.py:445` and on the baseline's non-looping `waiting_attention`.
- I did not check PEM-attention enumerability after its result is superseded, the Dispatcher journal's task
  identity for "binding names `t`", frame-state onset, or the Manual §§15.2-15.6 text in full.
- I did not read the Codex recheck of `de98692e` (`scratch-l8m-detailing-2026-11-15/codex-l8m-detailing-recheck2.log`),
  to stay independent.

## Required answers

- **"Report your material findings, including from any tools or agents you launched, or state that you have
  none."** B1 is the material finding, and N1 to N3 are notes. I launched no agents. The only tool outputs were the
  read-only commands listed above.
- **"Did your work, including any tools or agents you launched, produce, run or review realized results or prepare
  gate evidence? If so, give your null envelope."** No realized scientific results were produced or reviewed, and no
  gate evidence was prepared. This is a design-review record.
  - *Examined:* the subject diff, the production owners above, and the dialog provenance.
  - *Not examined:* everything under "What I did not examine".
- **"Did your work … evaluate more than one analysis, pipeline, preprocessing, model or parameter variant …?"** No.
  I reviewed one fixed candidate (`de98692e`) against its predecessor (`68ba14ed`, with `48edb5ee` for the table).
  I selected nothing and changed nothing after seeing results. No delegated or resumed work.
