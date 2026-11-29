Verbatim report of the Claude (Opus 5.5, Anthropic family) same-family check of claude/round-222 at c5245262 (base 28c5055c), gate-lift plan revision 222; NO-PASS on B1, B2; answered at the next commit. AI-asserted.

**Verdict: NO-PASS.** There are two small blockers. Both are text-only fixes and neither touches the decided substance. Everything else checked holds.

Scope: I worked read-only in `/tmp/claude-1000/record-222` at `c5245262` (base `28c5055c`). I wrote one scratch script under `/tmp/claude-1000/chk-222/`. I did not run the model runner, because no model changed in this range. `git diff --check` is clean. `git diff --stat` shows only the 8 expected files and no code, tests or models.

**Blockers**

- **B1** — `workplans/active/SSDS-8.0-G2-GATE-LIFT-PLAN.md:7269-7270` (§9, revision 222, the "A15 applied" bullet). The plan says the catalogue differs from the draft's base because "end 9's revision changed other catalogue lines". That is false.
  - Between `c7df9502` (the base the draft names, catalogue blob `bdc2e3b0`) and `28c5055c` (blob `e0064b29`), the catalogue changed in three commits: `baf346b3`, `1da087ff` (which revert each other), and `d6af2586`.
  - The net change is one line: A14's `ResolutionRef` direction, from `d6af2586`. Codex's `ROUND220-REVIEW-26E9ED8C-CODEX.md:40` records the same.
  - Fix: replace "(end 9's revision changed other catalogue lines; every A15 anchor applied cleanly)" with "(which differs from the draft's base blob `bdc2e3b0` only by `d6af2586`'s one-line A14 `ResolutionRef` correction, outside A15's anchors; every A15 anchor applied cleanly)".
- **B2** — `qualification/ssds80/GATE-LIFT-STAGE-S-ROUND-SSDS-8.0.md:3464`. The live batch 14 status paragraph still has the bold label "**Text proposed, not applied:**". The same bullet goes on to say A15 was accepted (SD-276) and applied at `05007e13`.
  - Fix: relabel it "**Text, accepted and applied as A15:**" (or "**Text (A15):**"). The bullet's remaining sentences can stay.

**Findings on each item**

1. **Item 147 is faithful.** The two quoted lines are exactly "Give me your recommendation to the questions." and "Accept all three". SD-276, SD-277 and SD-278 match the Q28, Q29 option A and Q30 texts. F5 case (b) is explicitly left undecided. The G2 revision 13 acceptance follows from SD-276 and SD-277, plus Claude's stated "on a yes" step, which I cannot see but take as given. The Q7d integration is narrated, not decided. SD-276 to SD-278 are new numbers; SD-275 was the previous highest.
2. **A15 is applied exactly.**
   - Each of texts 1.1 to 1.8 appears exactly once, byte-identical, at its stated anchor. Before the commit each new text occurred 0 times and each old text once.
   - The body edits of both documents are identical to the inverse of `1da087ff`. Only the lifecycle lines differ from `baf346b3`.
   - Blob ids are right: draft `9ec076d5` at `28c5055c`, Manual `b1dbd18b`. The draft at `26e9ed8c` is `20a83d62`, and its SHA-256 `89998290…` matches Codex's record. Between those two commits the draft only gained the header "Check" paragraph, so §1 is unchanged.
   - The `amendment_a15` line, the `amendments_accepted` tail and the STATUS "AMENDMENT A15" paragraph are accurate. The Codex "A15 wording" row (line 30) is PASS.
3. **G2 revision 13 is correct.**
   - Word-diffing `5df293fd` shows status text plus row 2's SD-277 "Reach" sentence. There is also a "; reach SD-277" tag in row 2's disposition head (see N7).
   - The Reach sentence is true of the code:
     - `Support.qualified` (`derivation/support.py:507-521`) refuses a plan-domain `ACCEPTANCE` with no list whenever the ruleset is `CUTOVER_RULESET` (= `ssds-rules/4`, `ledger/schema.py:25`). The check ignores the frame.
     - Admission maps that refusal to `AUTH_ACTOR` (`admission/authorize.py:152`).
     - `ACC(s)` reads the same predicate (`support.py:370`).
     - On `/1` to `/3`, a missing list still returns True.
   - Tests: `test_t37_n10_absent_plan_acceptors_still_qualify_on_earlier_systems` covers an ADMITTED-frame acceptance (not qualified on `/4`, qualified on `/1` to `/3`). The T42 tests cover `AUTH_ACTOR` in the cutover frame.
   - Resolving SC-7BI-S23-PLAN-WRITE-1 is justified. The text before the change said "open until those rows bind, after Q28 and Q29", and at `26e9ed8c` "until these rows bind and 7b-i-R13 is built". Both conditions are now met for `/4`, and `/1` to `/3` are disclosed as still refusing.
4. **The I1 end-3 sentence matches the build.**
   - In `PendingReading._end_at` (`derivation/items.py:292ff`), a `"freeze"` frame skips the `elif frame.own_unit_moved` branch, and ends 5 and 9 need `reason is None`.
   - At the first position after the lift, end 3 is read before 5, 8, 4 and 9.
   - `own_unit_moved` (`derivation/frames.py:156-162`) compares the head with `_base_view`, that is `tree(B)`. So a move reverted to B's revision before the lift is not seen.
   - The lifecycle model (`qualification/ssds80/models/lifecycle_l4.py:240-241`) holds `own_moved` and has no revert event, which matches "owed".
   - The precedence order in the text (3a, 3, 5, 8, 4, then 9) matches the code.
5. **Leftover "pending" text:** B2, plus N1. The remaining hits are dated history entries in the plan (revisions 220 and 221), the design's revision-18 history bullets (now followed by "Settled"), and the draft's §2, which sits under its "accepted proposal as checked" header.
6. **Plan revision 222:** the front matter and the commit ids (`bb7b00e5`, `05007e13`, `5df293fd`, `c7dc4dd8`, `7209d753`, `28c5055c`) are correct. The one exception is B1. The "Tests. Below…" entry is a placeholder for the coordinator.

**Notes**

- **N1** — `PROPOSED-MANUAL-BATCH-2026-11-28-DRAFT.md:21-22`. The dated revision-221 "Check" paragraph still says "It is still **not accepted and not applied**, awaiting the stakeholder (Q28)", and it sits outside the "Originally:" lead-in. Suggest changing it to "It was then still not accepted…", or moving it under "Originally:".
- **N2** — `workplans/active/SSDS-8.0-G2-SHADOW-D4-WORKPLAN.md:627-629`. The Evidence cells of rows 1 to 3 still end "…T29-T41 / T42 / T43 …, owed". The Evidence bullet above says "Rows 1-3: 7b-i-R13's tests (T29-T43), built", and the SC is resolved. This is stale from revision 221, but it is on rows this commit edited. Suggest "built (gate-lift plan revision 221)".
- **N3** — `orchestrator/src/ssds/derivation/items.py`, in the `_judged_content_moved` docstring, still says "(the design's proposal, read to cover every end)". It is code, out of scope for a document-only round; fix it with the next code change.
- **N4** — item 147's SD-277 says "It is disclosed at L10" in the present tense. The plan's §9 lists the L10 disclosure as owed. "is to be disclosed" would be more exact.
- **N5** — G2 workplan front matter, `revision_status` and `revision` (lines 8 and 12): "built as 7b-i-R13 … gate-lift plan revisions 221 and 222". It was built at 221; 222 is the acceptance.
- **N6** — The SD-277 reach outside a cutover frame is tested only at the predicate (`Support.qualified`). There is no end-to-end Admission test of a native plan acceptance outside a frame. The code path is unconditional, so the claim stands, but the test coverage is thinner than the sentence suggests.
- **N7** — The accepted G2 text descends from the checked blob `12bda925`. I confirmed that every later change is status text, the SD-277 sentence, and the "; reach SD-277" tag in row 2's disposition head. That tag goes slightly beyond the "one sentence" the plan's §9 states.
- **N8** — `GATE-LIFT-STAGE-S-ROUND-SSDS-8.0.md:3495`. "SC-7BI-S23-PLAN-WRITE-1 stays open until this batch's rows are accepted and built" is in batch text that is declared frozen apart from its status. Its condition is now met, so I read it as history.

"Report your material findings, including from any tools or agents you launched, or state that you have none." My material findings are B1 and B2 above. I launched no agents, and the only tools I used were `git`, `grep` and one `python3 -I` counting script.

