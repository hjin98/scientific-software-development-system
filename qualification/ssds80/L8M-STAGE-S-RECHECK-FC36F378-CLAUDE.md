# L8m Stage S recheck: revised proposal fc36f378

I'd accept this revision in part, not as a whole. It closes the human-question floor problem, the notice-vs-response contradiction and the materiality claim. It partly closes the spent-budget intake, the ESCALATE coverage and the REDIRECT split. It still leaves one ESCALATE form without a row, and F-e intake attention has no human exit. The table's wording still doesn't let a reader decide closure for several rows, and several new authority choices are presented without being labelled for acceptance.

I only read files: the prior review (`L8M-STAGE-S-CHECK-33945C57-CLAUDE.md`), the draft, the model and its cases, `revised-model.log`, `reports.py`, `workflow.py`, `authorize.py`, `legality.py`, and architecture §15. I ran nothing; the 6 passing tests come from the author's log.

## Status by item

### 1. Human-question floor: closed
- The draft forbids moving a floor to another authority (draft:12), and REDIRECT is limited to non-floor attentions (draft:28). The model case now builds the question with `floor=True` (`cases_…:11`), which matches the runtime (`reports.py:173,177-178`). MOOT no longer conflicts with §15.2, which was a prior concern.
- **Still open:**
  - A report can declare itself `CRITICAL` without being a floor (`reports.py:165`, with no floor set). The suggestion that a human must hold the successor for a `CRITICAL` attention wasn't adopted, and "non-floor material" (draft:28) doesn't say whether this case is included.
  - The draft allows REDIRECT on "questions that are not human-question floors" (draft:28). No such category exists, because every `HUMAN_QUESTION` is a floor.
  - Neither the code nor the draft says whether an escalated attention is itself a floor. Row 3's REDIRECT rule depends on that.

### 2. Notice vs response: rule closed, scope still open
- **Closed:** draft:22 settles the earlier contradiction. ACKNOWLEDGE can close a notice even while the work is blocked, and a response-required attention stays open.
- **Open:** the table still can't be read as a closed rule.
  - **"Records" means two things.** The same phrase closes the attention in some rows and leaves it open in others. In the model, ANSWER closes the plan, disagreement, held-chain and item-escalation attentions, but only records for the waiting, F-e/budget and integrity ones (`l8m_attention_model.py:56-59`). Each cell should say "closes" or "does not close".
  - **One condition has no owner.** The disagreement/delegate row closes on ACKNOWLEDGE "if no answer is separately required" (draft:19), but no rule says who decides that. The model treats it as always closing.
  - **Rows aren't keyed on runtime targets.** They aren't keyed on `report`, `escalated`, `waiting` or `floor:<kind>:…`. The model's `kind` is a free input, as `needs_answer` was before, so the earlier "notice-only can't be determined" problem (S3) moved but didn't close.
  - **Three outcomes are missing.** The catalogue lists six (`catalogue:495`), but the table covers only three. It doesn't say whether ACCEPT or REJECT on a report, escalation, waiting or floor attention is refused or closes it. Today `_resolved_by_human` (`reports.py:263-265`) closes on any outcome. MOOT is only in prose (draft:27).

### 3. The ESCALATE forms: partly closed
- **Closed:**
  - There are now rows for report-route, item-route and held-chain ESCALATE.
  - A report attention and its escalation are answered separately, and merging them waits for a §15.6 representation (draft:22).
  - The held-chain `COORDINATION_DECISION` stays a separate object from its notification.
- **Open, a missing row:** `_escalations` (`reports.py:368-379`) also creates an attention when ESCALATE *answers* a decision with no report behind it:
  - stale binding (`:49`)
  - recurrence and refused reviews (`NO_REPORT_OUTCOMES`, `:47`)
  - newer external (`:58`)

  Here the ESCALATE is the answer, and nothing is held for the human. If ACKNOWLEDGE closes this attention as a notice, as it does for the held-chain row, the matter ends without a human judgment. It needs its own row, and probably ACKNOWLEDGE should not close it.
- **Open, task resumption:** for a blocking report, ESCALATE itself resolves the COORDINATE (`reports.py:33,304`). "Escalation does not restart a suspended task" (draft:22) doesn't say which record the Dispatcher resumes on: the ESCALATE or the human's ANSWER.
- **Open, ping-pong:** item-route ANSWER sends directions back to the principal, who can escalate again, without limit. Whether a human `COORDINATION_DECISION` may answer the item route itself is still undecided.
- **Model weakness:** `test_a_chain_notification_does_not_answer_its_coordination` (`cases_…:61`) refuses only because the target IDs differ. It shows nothing about the held decision, which a `HUMAN_DECISION` can't target anyway.

### 4. F-e and spent-budget intake: partly closed
- **Closed:**
  - Identity is now named: the intake obligation, wait kind, episode and budget regime.
  - ANSWER doesn't close while the wait continues, and REDIRECT is refused until a successor exists.
  - A human route stays derived while the wait holds, which answers the §10.3 "no ready or waiting route" defect.
  - R145/R147 are replaced only once a real signed answer can be given.
- **Open:**
  - **The episode key has no owner.** "First admitted position of the exact continuing wait" (draft:29) refers to something that is never admitted. `_intake_waits` (`workflow.py:466-480`) computes the wait at the head only. The onset could be defined, for example as the position of the budget-th counted result, or the position where a classification stops standing. Either way it needs a stated scan over history and an owner.
  - **F-e has no human exit.** Nothing can classify or dispose of the object (`FE_WAIT`, `workflow.py:105`), so the attention stays open until an absorption starts and no human outcome can close it. Budget at least has exits: a standing disposition (`intake_discharged`, `:451`) or a policy budget change. A permanently open attention that no human outcome can discharge is an A8 / authority choice.
  - **The floor reference is undefined.** "Raised to any applicable existing floor" doesn't say which §15.4 floor applies to an intake object.

### 5. Materiality and new recurrence: decided, but rule incomplete and not labelled for acceptance
- **Materiality:**
  - The draft keeps materiality in the identity, preserves the prior decision in the brief, and doesn't carry the answer over (draft:7). That corrects the false claim at old line 28.
  - Unstated: escalated attentions inherit the named reports' materiality (`reports.py:374`), so they also get a new ID when it changes.
  - Unstated: if a reclassification is revoked, the old ID comes back and the old decision closes it again. This ABA case should be stated as intended.
- **Recurrence:**
  - The onset-identity rule (draft:7) is generic. It should name the keys that need it, `integrity:{code}:{about}` (`:401`) and `{"waiting": o.id}` (`:388`), and the ones that don't, such as disagreement (latched per record), plan amendment (keyed by revision) and delegate (keyed per result). For waiting, the rule doesn't matter because no outcome closes it.
  - Two problems with "propose adding a source-derived onset identity for newly enabled answers only":
    - It changes existing obligation IDs. One attention can't have two IDs depending on whether answers are enabled, so this needs a ruleset-versioned rule.
    - Integrity findings are computed at the head only (`:399`). Detecting that a prior event ceased needs a historical scan, like `_disagreement_events`, and the draft names no owner for it.
- **Integrity row:** "closes only when the specific integrity owner records its governed resolution" (draft:17) doesn't say whose record, or whether a human outcome ever closes it. Also, draft:26 ("a completed event … does not reappear") confirms that integrity attentions don't latch. That conflicts with the module's A8 statement that floor events latch (`reports.py:10-12`) and with §15.4's "always human attention".

### 6. REDIRECT admission vs replay: closed as a design, deferred at runtime
- **Closed:** the admission check, the derived lapse on replay, cycle detection over the whole successor graph (`_would_cycle`) and "covered" as a replay state all now exist. Runtime REDIRECT is deferred until the successor reference and coverage proof have closed forms.
- **Open:**
  - "Coverage" has no record form.
  - The model admits REDIRECT on `item-escalation` (`REDIRECTABLE`, `:7`), which is wider than draft:28.
  - Since the feature is deferred, accepting it now means accepting the design only.

### 7. Inherited waits: partly closed
- **Closed:** R30/R81, fence settlement and R86 are kept separate. R145/R147 are covered under item 4.
- **Open:** R92 is lifted "only for escalated attention types with an actual admissible answer" (draft:29), but the draft doesn't list those types. The wait at `workflow.py:1445` applies to every `{"escalated": c}`. Lifting it for some forms only needs a classifier that reads `c`'s target (report records, item obligation, realign, or a no-report decision). No owner is named for that.

### Admission and records (other leftovers)
- **Counting rule:** "first closing outcome counts, non-closing may come first" is now stated (draft:26). It still doesn't say whether ACKNOWLEDGE and ANSWER can arrive in one request, or how the duplicate check at `legality.py:114-118` is widened.
- **Report identity:** it goes in an existing `identity` basis entry (draft:27), but the schema still has to be confirmed.
- **"No new product mechanism" (draft:31):** this sits oddly with the new F-e/budget derivations, the onset identity and the successor graph.

## Needs Stage S stakeholder decision
draft:35 labels only three of these: the closure table, the episode rule and the REDIRECT representation. All of the following need a decision:
1. The closure table, in its explicit closes / does-not-close form, including ACCEPT/REJECT/MOOT on the new targets.
2. Plan-amendment (`CRITICAL`) attentions closing on ACKNOWLEDGE alone.
3. The disagreement/delegate "no answer separately required" condition, and who decides it.
4. Keeping materiality in the identity with no carry-over, plus its ABA behavior. **Not labelled in the draft.**
5. The per-key onset rule and how existing IDs change for integrity and waiting.
6. Whether integrity attentions latch, and what the "integrity owner's resolution" is.
7. The ESCALATE rows, including the missing row for decisions with no report behind them, ACKNOWLEDGE's effect there, and separate (not merged) answering of a report and its escalation. **Not labelled in the draft.**
8. Who may answer an item route after ESCALATE (the ping-pong question), and whether the Dispatcher resumes on the ESCALATE or the human's answer.
9. The identity and episode key for F-e and budget attentions, and accepting an F-e attention that no human outcome can close.
10. Which escalated forms lift R92.
11. The REDIRECT design, including coverage, and its `CRITICAL` non-floor scope.

The model is still a standalone illustration with no link to the runtime owners. draft:35 now says so correctly, so the later build still has to prove each of these through signed Admission on real ledgers.
