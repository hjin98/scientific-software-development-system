*Copied unchanged from the same-family (Claude subagent) report in the session scratchpad, below this line. Claude repaired B1, B2 and the notes in the draft's revision 2.*

# L8m detailing recheck: `68ba14ed` (Claude, same family)

Subject: `git diff 75a9129b..68ba14ed` in the clone `scratchpad/l8m-detail` (branch `claude/l8m-detailing`). It covers
the detailing draft (revision 1, then SD-217 and SD-218 applied), gate-lift plan revisions 167 and 168, stakeholder
record item 133, and the two copied check reports. Governing SSDP 7.2.1. This was an independent same-family check
of a repair another Claude context wrote. It was read-only, and the only file written is this report.
`orchestrator/src` is byte-identical between `c90581eb` and `68ba14ed`, so every code locator below is the baseline's.

## SERIOUS CHALLENGE

None. Nothing I read shows SD-210 to SD-218, batch 8's S-19 to S-22, or Manual §§5.2, 5.3, 10.3, 15.3 and 23.6 to be
false, contradictory or unrealizable. Both blockers are in the detailing and route back to it.

## Verdict: NO-PASS (B1, B2)

Most of the earlier findings are closed. Two defects remain:
- B1 was introduced by revision 1's new `authorize` sentence.
- B2 is a false premise in the repair that is meant to close Codex B4 and same-family N1.

Both are small text repairs.

## Blockers

**B1. R186 keys `authorize`'s R30 exemption on "a derived nine-kind attention". So every author correction of a
notification, and every second answer to one, still gets R30's codes. This contradicts R186's own paragraph on
answered notifications, S-19 and T3.**

Location: `workplans/active/SSDS-8.0-G2-L8M-DETAILING-DRAFT.md:226-228`, against `:249-253`, `:244` and T3 at `:435`.
The earliest owner is the L8m detailing (R186).

- **What R186 says.** `authorize` "stops applying its R30 outcome and supersession branch to an HD whose target is a
  derived nine-kind attention, and keeps it unchanged for everything else".
- **The R30 branch.** It adds `SCHEMA_UNSUPPORTED` for any outcome other than `ACCEPT` or `REJECT`, and
  `AUTH_SUPERSEDES` for any `supersedes` (`admission/authorize.py:161-167`).
- **A counted answer takes the notification out of the derived set.** That is the point of R187, and the baseline
  does it at `derivation/reports.py:293-295`.
- **So the exemption misses exactly the answered notifications.** R186 itself says these are "enumerated historically"
  so that a second answer gets `OBLIGATION_ANSWERED` and the author's correction is admissible.
- **Codes are unioned.** `authorize`'s codes and `Legality.codes` are unioned per record in each round
  (`admission/engine.py:1768-1777`). As written:
  - the author's correction of a counted notification answer is refused `{AUTH_SUPERSEDES, SCHEMA_UNSUPPORTED}`;
  - a second answer gets `SCHEMA_UNSUPPORTED` plus `OBLIGATION_ANSWERED`.
- **Two authorities break.** S-19 says the author's exception "resolves the historical target even after a
  notification leaves the open list". T3's "a correction after a notification leaves the open list" can then never
  pass.
- **Other targets get R30 codes too.** An unknown or other-shaped target, and the correction of an ended condition,
  also pick up R30's codes on top of the table's `OBLIGATION_NOT_DERIVED`. That contradicts the revision log's claim
  that "an unknown target is `OBLIGATION_NOT_DERIVED`".
- **The state is still unspecified (same-family N9 left open).** R186 does not say in which state `authorize`
  classifies the target. `authorize` receives only the trial and the request's base workflow
  (`engine.py:1768`; `authorize.py:62-67`). It does not receive the held head that R186 gives `Legality`.
  - In the trial, the HD under check has already answered its notification. Even a valid **first** answer would
    then miss the exemption and get `SCHEMA_UNSUPPORTED`.
  - At the signed base, a notification raised after the base would be missed in the same way.
- **Repair.** Key the exemption on the attention owner's classification, read at the held head, of every target that
  is not a control family. That covers derived nine-kind attentions, historically enumerated answered notifications,
  and unknown or ended targets, which `Legality` then refuses with R186's table alone. Keep R30's branch only for the
  control families, and on `/1` and `/2`. Add exact-code-set assertions to T3 for:
  - the first answer;
  - the second answer;
  - the correction after the notification leaves the open list;
  - the unknown target;
  - the ended-condition correction.

  A membership-only assertion would not catch the union.

**B2. R183 says the onset predicate reads only facts that are not attentions, "the base obligations" among them.
At the baseline, `base_obligations` itself derives one of the four condition attentions. The scan, as stated,
recurses through onset-bearing attentions.**

Location: draft `:112-114` (also `:120`, `:128-131`, and R188's `:304-307`). The earliest owner is the L8m detailing
(R183), as Codex B4 and same-family N1 found.

- **Where the offer attention is built today.** The unowned-offer attention `{offer, adverse, vetoes}` is constructed
  inside `Workflow._disagreement_obligations` (`derivation/workflow.py:857-873`). That function is part of
  `base_obligations` (`workflow.py:717-724`).
- **Why that recurses.** On `/3`, R183 adds `onset` to that attention's `params`, and so to its id. Building
  `at(k).base_obligations` then computes the offer attention's onset at `k`, which scans `at(k-1).base_obligations`,
  and so on.
  - The depth equals the condition's uninterrupted duration, so it can reach Python's recursion limit.
  - It hits every `/3` derivation that holds a standing offer pair. Two of the stated predicates read
    `base_obligations` ("`o` is derived there" and "a step … is derived there"), and so does `Legality.__init__`.
- **The F-e and spent-budget attentions are exposed too.** R188 does not say where they are derived. Deriving them
  next to the step in `_intake_obligations` (`workflow.py:385-405`), which also feeds `base_obligations`, would
  recurse the same way.
- **What is fine.** The other premises hold: readiness of a judged obligation, `intake_discharged`, the intake
  queries and R145's count. `waiting_attention` already calls `readiness` from inside `obligations` without looping
  (`reports.py:383-393`; `workflow.py:207-214`).
- **Exact onset is still realizable.** Make the premise true.
  - Either derive every onset-bearing attention outside `base_obligations`, at `Reports`' layer, and on `/3` move the
    offer attention out of `_disagreement_obligations`.
  - Or have the predicates read a non-attention base set.

  Say which, add the offer and intake attentions' module to the owned surface (it is already there), and keep the
  stop rule. T8's "cold versus reused history" should include a long standing-offer duration that would exceed the
  recursion limit under the mutant.

## Closure of the earlier findings

| Finding | State at `68ba14ed` |
|---|---|
| Codex B1 (ADMITTED-only acting) | Closed. R184 uses `State.acts`, Manual §5.2 (`state.py:573-579`); T6 pairs integrated-frame and nonacting cases; mutant named. |
| Codex B2 (supersession reviving) | Closed. R184 `:159-174`. It agrees with Manual §5.3 and §23.6 ("supersessions are unchanged") and with `State.supersessions` (`state.py:581-594`), which records acting superseders whatever their later S1 status or `cont`. T6 has the chain, the replacement then blocked or revoked, and continuity holding only the original. |
| Codex B3 (resumption set) | Closed for L8m. R189 reads the set from the routing owner. The plan-bound `HUMAN_QUESTION` case is right: `CRITICAL` by floor (`reports.py:173-183`) and `COORDINATE` when `plan_of` is non-null (`reports.py:300-305`). T9 has it. Suspension and new-attempt execution are moved by SD-218; "new attempt" matches Manual §10.3's definition (line 731). See N4. |
| Codex B4 (onset existence) | Partly open. Existence, F-e run identity, the cost wording and the T8 boundaries are closed; the non-recursion premise is B2. |
| Codex B5 (C-G5 deferral) | Closed by SD-217, an explicit stakeholder scope decision. Annotation and upgrade are kept separately visible at L10. |
| Codex B6 (step prerequisites and precedence) | Closed in substance: earlier steps refuse first, `Legality` codes accumulate, R84's ordering is kept, and the duplicate rule sits at `request_codes`. T4 covers it. B1 compromises the table's code sets. |
| Same-family B1 (batch mechanism) | Closed. Revision 1 uses the existing whole-request rejection, with no sibling entries and no entry-schema change. See N1. |
| Same-family B2 (second answer) | Closed in text (`:249-253`); B1 undoes it in practice. |
| Same-family B3 | Closed (as Codex B3). |
| Same-family B4 (decision-brief materiality) | Closed. R191's row and both quote styles are in. I re-ran the search: the only `params.get(…materiality…)` readers are `render.py:851`, `1058` and `1110`, all listed. |
| N1 | Partly open (B2). |
| N2, N3, N5, N6, N8, N10, N11, N12, N13 | Closed. All 23 model countermodels are named (`:455-459`). |
| N4 | Closed (`:150-157`, `:169-172`). |
| N7 | Closed in "What does not change"; one residue remains, N3 below. |
| N9 | Partly open. The unknown-target code is stated, but the state `authorize` classifies in is not (B1). |

## Code claims verified (question 2)

**R186, atomicity.**
- **The conclusion holds; the premise is too broad.** The draft's premise is that "any refusal of a record that is
  not never-lost rejects the whole request". `engine.py:790` rejects on `reasons or blocking(refused, alone)`, and
  `blocking` (`engine.py:117-123`) removes refusals made **alone**. Those are:
  - an ineligible `ADJUDICATION` (`authorize.py:91-92`);
  - step 7's `CONFORMANCE_RESULT` or `RETAINED` refusals of passing judgments and `PRINCIPAL_DECISIONS`
    (`legality.py:402-454`, `engine.py:1446-1480`).

  None of these can be an HD:
  - `PRINCIPAL_DECISIONS` is `{COORDINATION_DECISION, MATERIALITY_RECLASSIFICATION}`;
  - `passing()` is False for every HD outcome;
  - `authorize`'s alone list holds only `ADJUDICATION`.

  So for HDs the conclusion holds: any refused HD rejects the request, and no HD is admitted on rejection, because
  salvage admits only never-lost passing records (`engine.py:801-810`).
- **HUMAN_DECISION and `adverse`.** `adverse()` (`derivation/outcomes.py:20-25`) is
  `ADVERSE.get("HUMAN_DECISION") == outcome`, and `HUMAN_DECISION` is not in `ADVERSE`. My probe gives
  `never_lost` = False for all six HD outcomes. It is True for `outcome: null`, since `None == None`, but schema
  refuses a null outcome first (`ledger/schema.py:706`), so that record is never in `passing`.

  Answer: a schema-valid HD is never never-lost.

**R81's duplicate code.** It lives in `Legality.request_codes` (`admission/legality.py:115-120`). It is called over the
records still passing, only when `ok` (`engine.py:1396`). R186's "two HDs that reach `request_codes`" is accurate.

**R184, supersession.** Confirmed, as in the closure table above.

**R189, the resumption set.**
- `Reports.obligations` (`reports.py:274-322`) is the routing owner. It emits only the **unresolved** obligations,
  so "not yet resolved in force" is that list restricted to the task's reports. Its `COORDINATE` excludes
  `CHALLENGE` (`:306`), which the draft's "and for a challenge its `ADJUDICATE`" respects.
- Nothing calls `Journal.suspend` or `Journal.resume` (`grep` over `src`). `resume` "continues by its identity"
  (`dispatcher/journal.py:78-83`).

**R183, onset.**
- The existence repair is right: `intake_iterations` and `intake_discharged` give values for an absent step
  (`workflow.py:454-472`).
- `Workflow.historical` caches per history (`:1740-1753`), and trial histories are new objects.
- Onset can be computed exactly without recursion **only** if B2's premise is made true.

## Fidelity of item 133, SD-217 and SD-218 (question 4)

- **The record is added, not rewritten.** The diff adds item 133 and changes no earlier item. Its questions and
  answer labels are quoted. Its account of the checks, `48edb5ee` and the NO-PASS outcomes is accurate.
- **The option texts were not changed after the answer.** The draft's "Questions for the stakeholder" table is
  unchanged between `48edb5ee` (when the questions were asked) and `68ba14ed`.
- **SD-217** matches the C49 recommended cell. It adds one descriptive clause, "per-kind outcomes and effects are
  shown", which comes from R190's text at `48edb5ee`. That is no new semantics.
- **SD-218** matches the C50 recommended cell. It adds "Until then, SD-212's resumption clause is not reported as
  realized end to end", carried from R189 at `48edb5ee`. It limits claims only.
- **The draft applies exactly these two decisions:**
  - R189 at `:337-347`;
  - R190 at `:369-382`;
  - the deferred list at `:472-479`;
  - the owned surface at `:422`.

  The only stop condition removed is "C49 and C50 unanswered".
- **The plan.** Revision 167's text is kept unchanged in `68ba14ed`. Revision 168 is added above it. The status
  scalar keeps revision 167's and 166's text after the new head, and the §4.10 row is updated. The front matter
  parses with `yaml.safe_load`, and `git diff --check 75a9129b..68ba14ed` is clean.

## Notes

- **N1.** Restate R186's premise as "any refusal not made alone", and say why no HD is ever refused alone (the
  `ADJUDICATION`-only alone list; `PRINCIPAL_DECISIONS`; `passing`).
- **N2.** A notification can leave the derived set unanswered: a non-floor report withdrawn to the digest, or a
  `MATERIAL` report reclassified `ROUTINE`. An HD naming it falls outside the sentence "`OBLIGATION_NOT_DERIVED` is
  reserved for a target that never existed, and for a condition that is no longer derived" (`:251-253`). It falls
  inside the table's row only on a broad reading. State it.
  Also, refusing a correction of an ended condition was already in `75a9129b`. It reads S-22's "(except the exact
  authorized replacement)" narrowly, so name it as a D4 reading.
- **N3.** R190 says "Under `/1` and `/2`, all inspector and brief text stays byte-identical" (`:366`). That
  contradicts R191's every-system `unfloored_failures` correction, which is rendered in the digest and tested on an
  injected `/1` fixture (T10). T5's golden comparison must exclude that fixture class.
- **N4.** R189 does not say:
  - whether the escalation attention derived after a report `COORDINATE` is answered `ESCALATE` belongs to the
    resumption set (S-20 says it "owes human response");
  - what "blocking report" means: the report field `blocking`, `ledger/schema.py:206`, or the kind `BLOCKER`.
- **N5.** S-19's C48 says F-e keys "name the intake object's exact run". R183 states that F-e has no run, so key and
  onset identify the occurrence. That is defensible, and Codex B4 accepted the direction, but it is not flagged as a
  D4 choice with its alternative, as `:15-16` promises.
- **N6.** Item 133 quotes only the option labels. The text shown in the dialog cannot be checked from the
  repository; I relied on the draft's unchanged table.
- **N7.** Plan revision 168's L9 list (`GATE-LIFT-PLAN.md:6924-6926`) omits "re-suspension after an answer's loss",
  which SD-218 and the draft include. This is a lossless-representation gap.
- **N8.** The draft still calls itself "revision 1" (`:3`), but `68ba14ed` changed it after revision 1, and its
  revision log has no entry for applying SD-217 and SD-218. Line `:476` exceeds the file's wrap width; this is
  presentation only.

## What I ran

- **git:** `log`, `diff` (including `75a9129b..48edb5ee..68ba14ed` and `--check`), `show`, and an `src`-unchanged
  check.
- **YAML:** parsed the plan's front matter at both revisions, and checked that the old status text is kept.
- **grep:** over `orchestrator/src/ssds` for materiality readers, `HUMAN_ATTENTION` readers, the duplicate code,
  `suspend` and `resume`, and the alone-refusal producers.
- **Probe:** one read-only Python probe, with the earlier review's cached interpreter and `PYTHONPATH` set to this
  clone's `src`. It checked `never_lost` and `passing` for HDs and `PRINCIPAL_DECISIONS`.
- **Read:** batch 8's S-19 to S-22; Manual §§5.2, 5.3, 10.3, 15.3 and 23.6; and the production owners named above.

## What I did not examine

- I ran no orchestrator tests, no design models and no signed `/3` Admission fixture. B1 and B2 rest on reading the
  code and are not executed.
- I did not read the catalogue's R8 text, Manual §§15.2, 15.4-15.6 or 16.8 in full, or the L8k, L8l and L8n
  receipts.
- I did not inventory `/3` ledgers outside the repository, or check frame-state onset semantics (derivation in a
  `D_n[X]` frame).
- I did not trace every `readiness` branch for hidden reads of the obligations; I relied on the baseline's
  non-looping `waiting_attention`.
- I could not see the stakeholder dialog's option descriptions.

## Required answers

- **"Report your material findings, including from any tools or agents you launched, or state that you have
  none."** B1 and B2 are the material findings, and N1 to N8 are notes. I launched no agents. The only tool outputs
  were the read-only commands and the one probe listed above.
- **"Did your work, including any tools or agents you launched, produce, run or review realized results or prepare
  gate evidence? If so, give your null envelope."** No realized scientific results were produced or reviewed, and no
  gate evidence was prepared. This is a design-review record.
  - *Examined:* the subject diff, the owners and production modules listed above, and one `never_lost` probe.
  - *Not examined:* everything under "What I did not examine".
- **"Did your work … evaluate more than one analysis, pipeline, preprocessing, model or parameter variant …?"** No.
  I reviewed one fixed candidate against one fixed baseline, ran one probe once, selected nothing and changed nothing
  after seeing results. No delegated or resumed work.
