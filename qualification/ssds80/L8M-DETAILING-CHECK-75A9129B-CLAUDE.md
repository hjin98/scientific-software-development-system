*Copied unchanged from the same-family (Claude subagent) report in the session scratchpad, below this line. Claude repaired B1-B4 and the notes in the draft's revision 1.*

# L8m detailing check: `75a9129b` (Claude, same family)

Subject: `git diff c90581eb..75a9129b`: `workplans/active/SSDS-8.0-G2-L8M-DETAILING-DRAFT.md` (R181 to R192)
and gate-lift plan revision 166. Governing SSDP 7.2.1. This was an independent same-family check. It was
read-only, and the only file written is this report.

## SERIOUS CHALLENGE

None. Nothing I read shows the accepted owners to be false, contradictory or unrealizable: SD-210 to SD-216,
G2 revision 8's rows (blob `85cde2b6` at `33c646f1`), batch 8's S-18 to S-23, the shared activation, and the
Manual's §15.2 to §15.6. The defects below are all in the detailing, and each routes back to it.

## Verdict: NO-PASS (B1 to B4)

## Blockers

**B1. R186's request batch misdescribes the production pipeline. Its sibling annotation has no carrier, and T4
cannot kill the mutant it is meant to kill.**
Draft lines 178 to 182 and 333 (T4), plus the "member-only batch refusal" mutant at line 352.

- **The baseline already does this.** On every system, a request with any refusal that is not `alone` is
  rejected (`admission/engine.py:790`, through `blocking()`, `engine.py:117-124`). On rejection only never-lost
  records are admitted (`engine.py:801-810`). A `HUMAN_DECISION` is never never-lost: `never_lost()` at
  `admission/request.py:214-227` returns False for all six outcomes, which I confirmed with a probe. So
  SD-210's and SD-215's "refuse the request's human decisions" already holds for every request, PEM, fence and
  late HDs included.
- **What R186 actually adds is log content.** Its real addition is extra `refused` entries for sibling HDs,
  each carrying "the union of the refused members' codes". That union depends on the round: the authorization
  loop removes refused records and rebuilds the trial (`engine.py:1764-1787`). It also misattributes codes, for
  example a valid fence HD logged as `AUTH_ACTOR`.
- **"The refusal log names the member that caused it" cannot be written.** The admission entry's `refused` item
  is closed as `{record_id, reasons, object?}` (`ledger/schema.py:855`), and `reasons` holds closed tokens. Naming
  the cause would need an admission-entry schema change. SD-211 authorizes only `HUMAN_DECISION.fields.content_ref`.
- **T4 does not discriminate.** "One invalid member refuses a valid fence answer in the same request" passes
  under the member-only mutant too, because the request is rejected either way. Only an assertion on the
  sibling's `refused` entry could kill that mutant, and B1's representation question has to be settled first.
- **The draft's own text conflicts.** Line 20 says the control rules are unchanged "on every system". On `/3`,
  their refusal-log content would change.
- **Route:** the detailing (R186 and R192). Restate R186 as realized by the existing request rejection, then
  either drop the sibling entries or pick a representation inside the closed entry, with a test that observes
  it. A named-cause log would be an entry-schema change, which is the stakeholder's call.

**B2. R186's derived-target rule refuses an ordinary second answer to an answered notification with the wrong
code. It contradicts S-19, S-22 and the draft's own T3.**
Draft lines 169 and 173 to 176 against line 332.

- S-19 says "a counting answer makes an ordinary second answer `OBLIGATION_ANSWERED`". S-22 maps
  `OBLIGATION_NOT_DERIVED` only to "nonexistent or not-current event (except the exact authorized replacement)".
  The design model (`attention_gl.admit`) checks the counted answer before presence.
- R186 instead requires "the target must be derived at the evaluated state", and makes an exception only for an
  author's correction. An answered notification has left the open list, so a non-superseding second answer gets
  `OBLIGATION_NOT_DERIVED`, or `{NOT_DERIVED, ANSWERED}`, where T3 expects `OBLIGATION_ANSWERED`.
- This looks like R81's fence behaviour carried over, and SD-210 keeps R81 for the control families only.
- **Route:** the detailing (R186). Resolve any HD naming a notification whose source event is current through
  the historical enumeration, and return `OBLIGATION_ANSWERED` for a second answer.

**B3. R189's resumption predicate leaves out decisions that the routing table derives. T9 builds the error in.**
Draft lines 246 to 252 and 338.

- **The Manual's routing table.** Manual §15.3 (lines 911 to 919) has the row "`MATERIAL` or `CRITICAL` report:
  `HUMAN_ATTENTION`, plus `COORDINATE` if it bears on the plan", and the row "`ROUTINE` finding: `COORDINATE` only
  if it names a unit of an open item".
- **The code agrees.** `Reports.obligations` (`derivation/reports.py:299-305`) sets `coordinate = kind in
  (AMENDMENT_REQUEST, BLOCKER) or (materiality != ROUTINE and plan is not None)`, plus the routine-finding rule.
  A `HUMAN_QUESTION` is `CRITICAL` by floor (`reports.py:173-183`), so a question raised by a task bound to an item
  plan also owes a `COORDINATE` (allowed `{CHALLENGE, ESCALATE}`, `reports.py:32-45`).
- **Material challenges.** A material or critical non-Serious `CHALLENGE` also derives an attention
  (`wants_attention`, `reports.py:294-296`).
- **The predicate and T9.** R189 lists `COORDINATE` only for `BLOCKER` and `AMENDMENT_REQUEST`, and the attention
  only for a question, a material report or a Serious challenge. T9's "a blocking question resumes after `ANSWER`
  or `MOOT`" is therefore wrong for any plan-bound question. SD-212 requires "every decision it needs", and S-20
  conditions this case on the attention being the question's "only required decision".
- **Route:** the detailing (R189 and T9). Define the required set as every decision the routing-table owner
  derives for each open blocking report, and test a plan-bound question.

**B4. R191's inventory misses a materiality reader that R183's move breaks.**
`interface/render.py:851-852`, the decision brief's "Open human-attention items of the plan".

- That line formats `h.params.get('materiality')`. The single-quoted key escapes the literal search R191 states,
  `params.get("materiality")`, at draft line 289.
- On `/3`, R183 empties notification `params`, so every line would print `(None)`. R191's only row for this
  reader says "add the answer state".
- R191's re-run at build uses the same pattern, so it would miss the reader again.
- **Route:** the detailing (R191, and R183's "exactly one owner"). Add the row, read the display materiality
  from its new home, and widen the search to key-based matching.

## Notes

- **N1, R183's cost and realizability.**
  - "Admission computes onsets only for the attentions its records name" is false. `Legality.__init__` derives
    every obligation id (`admission/legality.py:84`), and `decision_attentions` and `binding_index` do too, so
    every condition onset is computed on each request.
  - Trial histories are new `History` objects, so the per-history cache (`derivation/workflow.py:1742-1753`) is
    cold in each authorization round.
  - If the onset predicate reads `at(k).obligations`, each `at(k)` computes its own onsets. The recursion is then
    as deep as the condition's duration and can reach Python's recursion limit. The predicate has to read facts
    that are not attentions, such as `base_obligations` and the underlying `o`'s readiness.
  - The stop rule stands, but correct the claim before the build.
- **N2.** "`referenced_objects` reads it" (draft line 144) is not true at the baseline. `admission/checks.py:391-402`
  reads only `refs`, `REALIZATION.evaluated` and assessment observations. The build must extend it, or there will
  be no `REF_OBJECT` and no retention through `engine.py:813-814`.
- **N3.** The F-e investigator step's target is `{absorption: None, key}` (`workflow.py:402-405`), so its id does
  not name a run. For F-e, S-19's "exact run" is carried by key plus onset only, and the draft should say so. For
  a spent budget the absorption does name the run.
- **N4, R184's tie rule.** The rule is "neither counts, with the counted answer at the earliest position". A tie
  therefore leaves every later answer uncounted as well, and Admission keeps admitting answers, because none is
  counted. This affects injected fixtures only, but it should be specified. Two more cases are also unspecified:
  a replacement against an injected second candidate, and a replacement withheld by loss.
- **N5.** On `/3`, R188 replaces F-e's wait text but says nothing about `BUDGET_WAIT` ("its escalation's human
  attention waits on L8m", `workflow.py:106-107`). T8 should cover the text.
- **N6.** R190's inspector changes are not scoped to `/3`. On `/1`, showing the owner's outcomes would display
  answers that Admission refuses. Scope R190 to `/3`, or state that the `/1` text stays byte-identical.
- **N7.** "What does not change" and the plan's revision 166 say `/1` and `/2` are unchanged. Two things do change
  there, both disclosed or authorized:
  - R191's `unfloored_failures` fix applies on every system and is fixture-observable. It is disclosed in R191.
  - The static schema then accepts `content_ref` on any system's ledger verification, which SD-211's in-place
    change authorizes.

  Revision 166's summary should mention both.
- **N8, carried assertions.**
  - `test_gate_lift_l6d.py:145-152` also asserts R92's `WAITING` (on `/1`, so it is unchanged) and is not listed.
  - The L8l "awaits L8m" item and the L8h end-to-end item are not existing assertions. They are new tests.
  - L8n's `/3` fixtures ESCALATE on S-1 realignment, and R187 removes that duplicate attention on `/3`. Name this
    among the expected changes.
- **N9.** On `/3`, the code for an HD naming an unknown or other-shaped target is not specified (R30's
  `SCHEMA_UNSUPPORTED` or only `OBLIGATION_NOT_DERIVED`). Nor is the state in which `authorize` classifies the
  family: trial or held head.
- **N10.** R189's gate sits on `Journal.resume`, which "continues by its identity" (`dispatcher/journal.py:79`).
  SD-212 says "a new attempt". The tension is carried to L9, which is acceptable because nothing calls suspend.
- **N11.** R185's content object, "any canonical JSON value", is a D4 choice that the draft does not flag.
- **N12.** R192's mutant list names 13 of the model's readings. The other readings are covered only implicitly by
  the T-rows: `no_supersession`, `loss_keeps_answer`, `nonacting_counts`, `answer_repairs`, `human_answers_item`,
  `advisory_reopens`, `adjudication_closes_all`, `any_answer_resumes`, `redirect_admitted`, `contentless_answer`,
  `all_held` and `all_attention`. Naming them is cheap.
- **N13.** A per-record `OBLIGATION_RESULT_DUPLICATE` needs request context inside `Legality.codes`, which today
  sees one record at a time. It can be supplied the way `legality.carried` is.

## What holds (focus questions)

1. **Fidelity of the draft's own choices.**
   - **R181 (`/3`, with no Admission flag).** This is an admissible D4 choice and is disclosed with its
     alternative. The supporting facts check out:
     - SD-216 limits the change to opt-in fixtures.
     - `derivation/history.py:776-777` forbids switching into or out of `/3`.
     - No committed non-markdown bytes carry `ssds-rules/3`.
     - `HUMAN_DECISION` is not in F1's `_BOUNDARY_KINDS` (`engine.py:1972`, then line 1992), so F1 refuses every
       HD on the real ledger regardless.

     SD-202 names only L8k and L8n for `/3`, but L8l's precedent and SD-216 make the extension admissible.
   - **R183 (onset, and `{intake: s}`).** Admissible as D4, subject to N1 and N3.
   - **R184 (tie rule).** Admissible, because it is fixture-only, subject to N4.
   - **R185 (the `content_ref` form).** Matches SD-211 and SD-214, subject to N2 and N11.
   - **R186 (batch scope and sibling codes).** See B1 and B2.
   - **Code tokens.** Every token in R186's table is in `REASONS`, which I confirmed with a probe.
2. **What stays unchanged.** `/1` and `/2` keep identities, R30, R82 and R84 ordering, SD-204's `REF_BASE` and F1
   as written, apart from B1's log content on `/3` and N6 and N7.
3. **Code claims.**
   - **R189:** confirmed. Nothing in `src` calls `Journal.suspend` or `Journal.resume`.
   - **R190:** confirmed. There is no kind for merge, annotate or upgrade; `MATERIALITY_RECLASSIFICATION` is the
     only one.
   - **R191:** I found one miss (B4). These readers check out: `briefing.py:565`, `render.py:1024`, `1058` and
     `1110`, `workflow.py:217-227`, `1017`, `1465-1468` and `1482`, `legality.py:118` and `152`, and
     `dispatcher/checks.py`. I found no other inferring reader in `src`. `interface/operations.py:164` only
     displays readiness.
4. **Realizability.**
   - **Onset:** computable exactly, as a pure function of the prefix, but see N1 on cost.
   - **R186's batch:** it can coexist with the loop's rounds and with the never-lost salvage, but see B1.
   - **Tests:** adequate apart from B1's T4, B2's T3, B3's T9, N5 and N8.
5. **Plan revision 166.**
   - It is accurate apart from N7.
   - Its front matter parses as YAML; the status field begins "accepted (revision 166, …".
   - The revision log keeps its order, the §4.10 row is updated, and `git diff --check` is clean.

## What I ran

- **git:** `log`, `diff`, `rev-parse` to confirm the blobs (`85cde2b6` for the G2 rows at `33c646f1`, `38f75696`
  for the Manual, `90bf3eae` for the catalogue), and `grep` over `src` and tests.
- **Probes:** read-only Python with the runtime interpreter: `never_lost`, `blocking`, `REASONS`, and the YAML of
  the plan's front matter.
- **Models:** `python3 -I -B qualification/ssds80/models/run_models.py --seeds` gave
  `cases_gl_attention: 191 cases; settled misses 0; refuted readings not reproduced 0`, `seeds: OK`, rc 0. The
  working tree was unchanged afterwards.
- **Owners read:** the SD-210 to SD-216 record item, G2 revision 8's rows, batch 8's S-18 to S-23, the shared
  activation, Manual §15.2, §15.3 and §15.6, and gate-lift plan R81 to R84.

## What I did not examine

- I ran no orchestrator test suite and built no signed `/3` fixture. B1 to B3 rest on reading the code plus the
  two probes.
- I did not read the catalogue's R8 text or Manual §5.10, §16.8 or §10.3 in full; I relied on their quotations in
  the bound round.
- I did not read the L8k, L8l or L8n receipts.
- I did not check the frame-state behaviour of `unfloored_failures`.

## Required answers

- **Material findings:** B1 to B4 and the notes above. I launched no agents. The only tools were the read-only
  commands listed.
- **Realized results and gate evidence:** I reviewed no realized scientific results and prepared no gate
  evidence. I ran the existing design models only as a regression observation.
  - *Null envelope, examined:* the diff, the owners listed above, and the named production modules.
  - *Null envelope, not examined:* the areas listed under "What I did not examine".
- **Variants:** I evaluated no analysis, pipeline, model or parameter variants. There was one fixed run of the
  existing model runner, with no selection and no change after seeing results.
