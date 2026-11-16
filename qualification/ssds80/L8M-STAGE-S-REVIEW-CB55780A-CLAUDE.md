# Cross-family review of L8m's Stage S batch 8, `cb55780a`

SSDP 7.2.1, under SD-188 (C37). The author is Codex (GPT family, `gpt-6-astra`). The reviewer is Claude (Opus 5.5),
working alone with no subagents, on 2026-11-15. This record is AI-asserted review evidence. It accepts no row: the
rows bind only after the stakeholder accepts them.

**Subject.** Commit `cb55780a617d878f2c170339e7a0481d5359db81` on `codex/l8m-stage-s`, a child of `688bac93`. It
changes six files:
- round batch 8 (S-18 to S-23) in `GATE-LIFT-STAGE-S-ROUND-SSDS-8.0.md`;
- `models/attention_gl.py` and `models/cases_gl_attention.py`, plus their wiring in `run_models.py`;
- G2 workplan revision 8 (proposed);
- gate-lift plan revision 164.

The author's report is [committed here](L8M-STAGE-S-AUTHOR-REPORT-CB55780A-CODEX.md).

## Verdict: PASS as a proposal for the stakeholder, after two text repairs

There is no blocker. The draft does what SD-188 asks:
- it covers all nine attentions;
- it gives a table over all six outcomes;
- it gives counting, loss and effect rules;
- it keeps the two `ESCALATE` realizations as SD-188 states them;
- it inventories every L8m and C37 carry.

It changes no production code and lifts no interim wait. Where the accepted texts leave a choice open, it asks the
stakeholder (C42–C48) instead of choosing silently.

I disagree with the author on two recommendations and on one routing. The stakeholder should see both views, so
they are set out below rather than edited away.

## Checked against the owners

- **Semantics.** The draft refuses `ACCEPT` and `REJECT` for every new kind and requires an attention answer never
  to discharge the underlying work. That matches:
  - Manual §15.6: human attention is discharged only by an authenticated human judgment (A8);
  - §5.10 (h)(4): waiting, human attention and a risk override never end the objection;
  - §15.3–§15.5: the decisions each report derives are separate.
- **Counting and loss.** The first in-force answer counts. A pre-loss answer is withheld and the attention reopens.
  That matches §15.2 and catalogue §3.4's "not in force; attention reopens".
- **Supersession.** Only the author may replace their own answer. `HUMAN_DECISION` is a support-tier record
  (catalogue §3.4, "Support tier"), and catalogue R8 lets such a record be superseded by its own author's
  reassessment or by the owner's adjudication on the same target. So R8 supports the author's route, and C42's
  exclusion of every other route, the owner's included, is C42's own choice. *[Corrected after the GPT-family
  check's B1; this record first called author-only replacement R8's whole rule.]*
- **`ESCALATE` routes.** S-20 checks out against the register:
  - On an item route, `ESCALATE` answers nothing, and the SD-54 chain row says so.
  - S-1's `ESCALATE` answers its decision and holds the rest of the chain. S-1's row realizes "§15.5's human
    attention with the held-decision pattern".
  - So no second attention for S-1's `ESCALATE` follows SD-188. Today's `Reports._escalations` visits every acting
    `ESCALATE`, S-1's included; the draft records that for the build.
- **C48's premise holds in code.** `Reports._attention` puts materiality in the attention's params
  (`derivation/reports.py:272`). Manual §10 makes identity a function of rule, target and parameters. So a §15.6
  materiality upgrade changes the identity, and an answered attention comes back under a new id.
- **Models.** I ran `run_models.py --seeds` at `cb55780a` and again after the repair.
  - `cases_gl_attention`: 196 cases, 0 settled misses, 0 refuted readings not reproduced.
  - Every other family and the seeds pass, and the runner exits 0. The misses it prints for the earlier rule sets
    (`candidate61`, `sd46_first`, `candidate62`) are their intended refutations.
  - The table cases state expected values as literal rows, not through `allowed()`. The effect cases' remedy
    column is a supplied fact, so they test only that no reading clears it. That is the right limit for a design
    model, and the round says so.
- **Records.**
  - All three changed front matters parse; I checked this in the regression's metadata tests.
  - Earlier revision text and register rows are kept.
  - Revision 7 is not silently accepted.

## Repairs made by the reviewer, in the follow-up commit

1. **R8 citation (S-19).** R8's author-reassessment route is the basis of C42's replacement rule; restricting
   replacement to the author is C42's choice. *[Corrected after the GPT-family check's B1; the first version said
   the restriction was R8's existing authority and no new choice.]*
2. **A consumer of the open attention set (S-22, and S-23's carry table).** `Briefing.unfloored_failures`
   (`derivation/briefing.py:561`) is shown in the inspector digest as "failure counted, no floor event"
   (`interface/render.py:1141`). It lists a counting failure whenever no current `HUMAN_ATTENTION` names its
   `disagreement:` floor. Once a human answers that floor, `_disagreement_floor` drops the attention
   (`reports.py:488`), so the digest would claim the failure never raised a floor. The floor event is latched
   (§6.8) and must still count as raised. This is reachable in direct fixtures today and becomes reachable through
   Admission once answers are admitted.

   The repair adds the rule and carries the inventory of every such consumer to L8m detailing. I found no other
   reader that infers a fact from the open set; render's plan attention list and the human-holder test in
   `briefing.py` are unaffected.

## Where the reviewer recommends differently, for the stakeholder

- **D1. SC-S19, and the Manual amendment it would make C44 and C45 wait for.** The author raises PC-4 and PC-5 as a
  Serious Challenge and makes C44 and C45 conditional on an accepted Manual clarification or amendment. I find that
  the recommended readings satisfy the Manual texts as they stand:
  - **PC-4.** §15.2's "a resolving record targets the report by identity", read with §15.6's A8 rule, already
    rules out the literal any-record reading, since a principal's `COORDINATION_DECISION` would otherwise close
    human attention. The per-kind reading is the reconciliation, and a `HUMAN_DECISION` reaches the report through
    its attention's typed target.
  - **PC-5.** Keeping the condition attention derived and shown as WAITING once answered satisfies both "for every
    state in which" (§5.10 (h)(4)) and §15.6's discharge by a human judgment.

  No two Manual decisions conflict, so the G2 workplan §4.3 stop rule does not fire. The register's function is to
  reconcile mechanism text with the Manual, and SD-188 chose that route: a register row for the stakeholder's
  acceptance. **Recommendation:** accept C44's and C45's readings as register rows under SD-188, with an optional
  Manual wording clarification in a later amendment batch, not as a precondition.

  SC-S18 is likewise survey C's PC-1. It was raised at plan revision 124 and routed by SD-188, so this round
  resolves it rather than raising a new challenge. The author's labels are left as written for the stakeholder to
  rule on.
- **D2. C46, `REDIRECT`.** The author recommends `REDIRECT` as a pointer to an already-derived matching
  `COORDINATE` or `ADJUDICATE`. Its only effect is to close the notification, which `ACKNOWLEDGE` already does. It
  costs:
  - a new schema member;
  - a content requirement;
  - causal-linkage checking;
  - the `REF_TARGET` mapping.

  Catalogue §10.3's defect needs only that some answer be admissible, so refusing one token does not create it.
  **Recommendation:** C46's first alternative, keeping `REDIRECT` refused (`OBLIGATION_OUTCOME_INVALID`) until a
  design gives it a route of its own. C43 then shrinks to one member, `content_ref`, required for `ANSWER` only.

## Executed

- `run_models.py --seeds`, at `cb55780a` and at the repair: OK.
- At the repair:
  - repository regression `python -m unittest discover -s tests`;
  - `source/release_state.py`;
  - `git diff --check`.

  The results are recorded in the integration note of this review's commit message.
- No orchestrator suite: no orchestrator file changed.

## Not examined

- Every one of the 196 cases one by one. I read the table, effect, loss, counting, supersession and escalation
  groups and the model in full.
- The author's `/tmp` evidence logs.
- The protocol build, validation and parity steps, which the author ran on unchanged protocol bytes.
- Any real ledger.
- Signed Admission. The author's probe bypasses it, and says so.

## Scientific-check answers

- **Material findings:** the two repairs and D1–D2 above. Nothing else.
- **Realized results:** design-model runs and repository regression only, preparing a later stakeholder design
  decision. Examined: the scope above. Not examined: the items listed under "Not examined".
- **Variants:** none of the reviewer's. The author's disclosure stands: one recommended rule set and 23 refuted
  readings over two instrument revisions.
- **Tensions:** no judgment here relies on D1 or D2 authority. The D3 owners searched were Manual §5.10 and §15,
  catalogue §3.4, §5.4 and R8, the register's SD-54 chain row, S-1 row and §15 row, and SD-188.

## Addendum: GPT-family check of `cb55780a..dadd6ddb`

Codex Astra checked this review's repairs and the application of SD-210 to SD-216
([report](L8M-STAGE-S-DECISION-CHECK-DADD6DDB-CODEX.md)).
- **B1, NO-PASS on both subjects.** Catalogue R8 lets a residual support-tier record be superseded by its own
  author's reassessment **or the owner's adjudication on the same target** (also catalogue §8.3 step 3). This
  review and S-19's added sentence called author-only replacement R8's whole rule and "not a new choice", and
  SD-210, G2 revision 8's row and plan revision 165 repeated the attribution. The behaviour is right: C42
  recommended author-only replacement, and SD-210 adopted it. The attribution was wrong.
  **Repair:** each place now says that R8 supplies the author's route and that the exclusion of every other route
  is C42's choice, adopted by SD-210. The stakeholder's answer and the chosen behaviour are unchanged, and no
  model change follows.
- **N1.** G2 revision 8's link to the round used the old heading's anchor. Repaired.
- **Everything else checked out:** the consumer repair, D1 and D2, all seven decision mappings, no leftover
  `REDIRECT` admission or Manual-amendment precondition presented as current, 191 cases passing, and both of
  Astra's mutants killed (14 and 2 mismatches).

The corrective delta is a text change to attributions only. Per the review allocation it is checked here against
B1's statement rather than sent for another full review.
