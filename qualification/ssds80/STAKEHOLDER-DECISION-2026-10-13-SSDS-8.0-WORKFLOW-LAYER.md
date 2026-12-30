---
kind: stakeholder-decision-record
governing_protocol_version: 7.2.1
target_system_version: 8.0.0
decision_date_utc: 2026-10-13
status: stakeholder-adopted
decides: SSDS-8.0-GRAPH-NATIVE-DETERMINISTIC-ORCHESTRATION-ARCHITECTURE design revisions 5-6 (workflow execution and verification layer; doctrine-realization objective)
answers: qualification/ssds80/WORKPLAN-REVIEW-SSDS-8.0-FFBAD17-NO-PASS.md N1 and N3
---

Governing SSDP version: 7.2.1.

# Stakeholder decision: SSDS 8.0 workflow execution and verification layer

This record preserves the stakeholder's instructions of 2026-10-13 verbatim, as the independent Review of `ffbad17` (finding N3) required. The workplan's §0.1 cites it. The stakeholder owns the SSDS 8 line and its objectives. This record accepts design principles and objectives. The D3 architecture needed an independent D3 PASS and explicit stakeholder acceptance of the major change (workplan §25 criteria 11-12); both are met, and item 46 (SD-50) records the G1 acceptance; item 49 (SD-53) accepts amendments A1-A3; item 51 (SD-55) authorizes the G2 shadow implementation and accepts A4-A6. It authorizes no D4 beyond item 51 (SD-55): the shadow implementation (G2), with no SSDS authority over any subject.

## Verbatim instructions

**1. Direction (2026-10-13, first message of the session).**

> "Now let's discuss how the workflow system of the orchestractor would work. In reality, one rarely executes according to the initial plan. The workplan have to be constantly amended, revised, and reshaped as new gaps and problems are discovered during implementation and execution. What does the current workflow handling look like? I am assuming that the orchestrator would automatically handle relaying of work from one role to another, context management, and request to change of the workflow by an agent. I suggest role-based workflow execution, where there should be a principle executor who have the authority to handle the workflow and offload work to other roles. The implementer, for example, should not have the authority to modify or redefine the workplan, and the reviewer should be handed a clean context to judge the work being done. Those information will be handed back to the principle agent, then make decisions based on information provided by the other agents. According to the 7.x epistemic discovery requirement, there should also be a deterministic flow of important discoveries and decisions deemed important enough to be reported back to the human inspector. That should be handled and relayed automatically and be reported by the principle agent, where questions will be raised and presented through the orchestrator program. The human investigator then can interface cleanly and handle the important questions while letting the agents as well as the deterministic framework handle the rest automatically and seamelessly. Take a look at the current SSDS 8.0 workplan and see whether the proposed architecture supports it. More importantly, the deterministic machinery should be the backbone for all the doctrine and functionality claimed by SSDP, and provide the deterministic machinery to reliably achieve them, as the latest qualification evidence already suggests that pure-language driven SSDP cannot reliably achieve all the functionality and improvements it claims. Think carefully about how we should achieve this, and how the deterministic machinery would integrate with the SSDP doctrine and functionality to create a robust scientific software development and reporting system, with a deterministic data-flow framework with AI agents comfortably sitting on top and enhanced by it. Offload as much work as possible to deterministic machinery and let agent only handle things only it can handle, like semantic analysis, concept handling, and routine decision-making."

**2. Decision classes and verification (2026-10-13).**

> "I particularly agree with your permission classification system. As we've seen from the SSDP qualification lesson, non-conformance to language directives are expected. There should thus be deterministic verification machinery: Work obligations, boundaries, and expectations be written by agents into machine-readable form. Then the implementer would implement, but the deterministic verification machine would verify whether all job obligations are complete and any over-stepping of boundaries. The machine should basically add an additional layer of check to make sure that each agents are within it's authorized boundaries, executed obligations, and reported as faithful. Complex semantic and logic are the job of the reviewer, but basic domain and keyword checks, and basic logic and mechanical verification should be achievable by the machines."

The "permission classification system" is the decision-class classification R0 (machinery), R1 (principal), R2 (independent review) and R3 (human) proposed in the session and realized in workplan §7.5.

**3. Drafting instruction (2026-10-13).** "Yes, proceed and draft it." (Design revision 5, `ffbad17`.)

**4. Review route (2026-10-13).** Asked how the independent D3 Review of revision 5 should run, the stakeholder chose "Fresh subagent here (Recommended)": a fresh-context agent launched with a neutral handoff, with the shared model family recorded as a common-mode dependency. That Review is `WORKPLAN-REVIEW-SSDS-8.0-FFBAD17-NO-PASS.md`.

**5. Answers to N3 and N1, and repair instruction (2026-10-13).**

> "N3: I've accepted your design principles so record it. N1: Yes my proposed "reliably achieve all doctrine" is a hope and realistically the limit to what a machine can do must be tested. I do not expect perfection any time soon, but working toward it as we discover challenges and I'm hopeful we will approach the goal with some success. Now proceed to fix the findings. Write a reviewer prompt in the end and I will let ChatGPT handle it."

**6. Review cycle (2026-10-13).** After five consecutive ChatGPT (GPT-6/Codex) Reviews:

> "Perform the remaining revise / review cycle yourself through the revision and sub-agent review cycle until all remaining blocking issues are closed."

Earlier the same day, on looking for a third reviewer family: "Anthropic and OpenAI holds the most capable models and I cannot find a competent third option."

**7. Role and convergence (2026-10-13, during the revision-20 Review).**

> "Read the protocol version 7.2.1 and use the software-design role for your revision and reviews. You should be aware of convergence and the active simplification rule when issues don't converge or exposes repeatedly."

**8. Choice after the `552ac01` Review (2026-10-14).** Asked how the cycle should continue after revision 22's NO-PASS (blocker Y), with the options "Subtractive repair (Recommended)", "Drop assessor-read staleness", "Different-family review first" and "Pause and reconsider", the stakeholder chose "Subtractive repair (Recommended)": revision 23, in which a recorded reading covers any later observation with the identical outcome under the same reading, and a failure already shown to be the candidate's own is not re-escalated to R3.

**9. Choice after the Manual `b595f2c` Review (2026-10-15).** Asked how Phase C should continue after the second independent Review of the proposed Architecture Manual found blocker B1, the fifth successive finding in the assessment-disagreement matching clause, with the options "Subtractive repair (Recommended)" (record the execution basis once, at the reviewed unit/region granularity, with the resolution context frozen at realization, every consumer reading that one record, and narrow matching kept under completeness), "Subtractive + drop narrow match", "Different-family review first" and "Pause; reconsider above §6.6", the stakeholder chose "Subtractive repair (Recommended)".

**10. Choice after the Manual `c6da678` Review (2026-10-15).** Asked how Phase C should continue after the third independent Review of the proposed Architecture Manual found blocker B1, the sixth successive finding in the matching clause (inputs from outside the repository entered the adverse matching predicate with the permissive polarity), with the options "Subtractive repair (Recommended)" (the adverse predicate compares only in-repository recorded terms; pins and unpinnable reads move to the permissive side only; one construction rule stated for the whole family; then a fresh same-family re-review), "Subtractive + drop narrow match", "Different-family review first" and "Pause; reconsider above §6.6", the stakeholder chose "Subtractive repair (Recommended)".

**11. Choices after the Manual `cc005db` Review (2026-10-15).** Asked two questions after the fourth independent Review of the proposed Architecture Manual. First, on matching finding 7 (the frozen resolution context omitted the system version's resolution semantics), with the options "Subtractive + guard (Recommended)" (re-resolve each recorded term under the system version named in its own record and state the guard that the adverse predicate depends only on the record and the compared content's bytes), "Fix, then different-family review" and "Reconsider above §6.6", the stakeholder chose "Subtractive + guard (Recommended)". Second, on the D1-D3 change rule's third successive finding, with the options "Effect-keyed write set (Recommended)" (the write set is every unit whose owned content, declarations, regions, membership or signature actually differs between base and merged tree, reusing the existing comparisons), "Effect-keyed + gate backstop" and "Additive patch", the stakeholder chose "Effect-keyed write set (Recommended)".

**12. Choices after the Manual `d837363` Review (2026-10-15).** Asked two questions after the fifth independent Review of the proposed Architecture Manual. First, on matching findings 8 (the execution environment classed as configuration, and symbol resolution depending on host headers, both introduced by repairs of the previous Review's non-blocking suggestions), with the options "Subtractive + restriction (Recommended)" (free environment attributes become a permissive-only conjunct; scope-term resolvers are pure functions of file bytes and the scheduling step is removed; the resolution context is recorded by value; and mechanical staleness is allowed only for specifications that fix their environment and use host-independent terms, every other failure going to the owner), "Subtractive only", "Repair, then different-family" and "Reconsider above §6.6", the stakeholder chose "Subtractive + restriction (Recommended)". Second, on D1/D2 revisions made by a human or absorbed from a foreign push reaching the gate without revising-duty assessments, with the options "Inject duty into ACCEPT (Recommended)" (any D1/D2 revision not produced by an `AUTHOR` item gets the revising and tension-search duties and the `revision_assessments` slot before its acceptance, the assessments marked proposed and attributed to their asserter, and the gate core shows them), "Absence blocks unqualified accept" and "Show absence only", the stakeholder chose "Inject duty into ACCEPT (Recommended)".

**13. Choice after the Manual `53669a5` Review (2026-10-15).** Asked how the matching clause should continue after the sixth independent Review found its ninth successive finding (free execution attributes other than the software environment, such as backend, precision or hardware, escaped the permissive predicate because the construction rule listed dimensions instead of stating the class) and showed that the SD-15 restriction had unstated costs (with the default free environment, a failing candidate iteration against an admitted test permanently qualifies the admitted claim until the owner disposes of it, blocks the candidate's later green iteration, and for D1/D2 claims raises a floor item each time), with the options "Class rule, drop restriction (Recommended)", "Class rule, keep restriction", "Judgment-only staleness" and "Different-family review first", the stakeholder answered in a message: "Class rule, drop restriction (Recommended)." In the same message the stakeholder asked for a hand-off so the work can move to a different session.

**14. Choices after the Manual `1ffbbf0` Review (2026-10-15).** Asked two questions after the seventh independent Review of the proposed Architecture Manual. First, on the matching clause's tenth successive finding (an external input the runner did not observe, and a free seed defined as configuration, escaped the SD-17 class rule), with the options "Complete the class (Recommended)" (a free seed becomes a recorded free attribute compared by `ext`; runner classes declare whether they fully observe reads outside the tree, and executions of classes that do not are treated as unpinnable), "Seed fix, inputs as residual", "Judgment-only staleness" and "Different-family review first", the stakeholder chose "Complete the class (Recommended)". Second, on the D1-D3 change rule's sixth successive finding (the revising review was keyed on the admission producing a revision, so frame acceptances, human edits merged into `AUTHOR` work and answers without the slot reached acceptance unassessed), with the options "Key on acceptance target (Recommended)" (any passing acceptance or gate acceptance on a D1/D2 triple, in any frame, is admissible only once revision assessments for exactly that revision exist; an answer counts only if it carries the slot), "Patch the trigger", "Absence blocks unqualified accept" and "Different-family review first", the stakeholder chose "Key on acceptance target (Recommended)". Both answers were given through the session's multiple-choice prompt.

**15. Choices after the Manual `86ab683` Review (2026-10-15).** Asked two questions after the eighth independent Review of the proposed Architecture Manual. First, on the D1-D3 change rule's seventh successive finding (a revision-assessment record was matched on the subject and the revision's content identity only, so when a revision's bytes recurred after a revert or a re-cutover, a record made against another predecessor still counted), with the options "Predecessor + standing (Recommended)" (a record counts only if its recorded predecessor equals the current one and the record stands; otherwise the revising review is derived afresh; machinery fills in the predecessor; re-accepting an unchanged revision still reuses its record), "Key on order", "Accept as residual" and "Different-family review first", the stakeholder chose "Predecessor + standing (Recommended)". Second, asked whether a tension recorded after a revision's assessment record, with no change of predecessor, should invalidate that record, with the options "No; gate shows it (Recommended)" and "Yes; re-derive review", the stakeholder chose "No; gate shows it (Recommended)". Both answers were given through the session's multiple-choice prompt.

**16. Choice after the Manual `71cf9b3` Review (2026-10-15).** Asked how the D1-D3 change rule should continue after the ninth independent Review found its eighth successive finding (the SD-20 predecessor was a list of tenure-start routes that missed scope, kind and replacement changes and let a same-bytes re-cutover reuse its record; and the revision-assessment condition was enforced only at admission and readiness, never in validity, so a revert revived an earlier D1/D2 acceptance), with the options "One state condition (Recommended)" (a `NATIVE` D1/D2 acceptance or gate decision supports validity only while a revision-assessment record for the current revision counts, readiness, admission and validity reading that one condition; the predecessor defined by one class rule; the workplan's S11 restoration clause restored; cost: reverts of D1/D2 authority need a revising review), "Order key", "Accept as residuals" and "Different-family review first", the stakeholder chose "One state condition (Recommended)" through the session's multiple-choice prompt.

**17. Choice after the Manual `798b2b4` Review (2026-10-15).** Asked how the D1-D3 change rule should continue after the tenth independent Review found its ninth successive finding (the predecessor-equality condition read unmerged frame acceptances, left the gate trigger and discharge outside the condition, and keyed tenure starts on same-path ownership; two of the three defects entered through the previous Review's own suggestions), with the options "Revision-run key, then other-family review (Recommended)" (for a `NATIVE` D1/D2 subject, an acceptance or gate decision is current only if admitted, or bound by integration, at or after the latest position at which the subject's current revision took its current value, an S0 target condition every consumer reads; Admission and readiness still need a revision-assessment record for exactly that revision; the predecessor becomes a machinery-computed display with declared lineage the reviser may extend; this removes the predecessor equality, its obligation parameters and the holding filters; after this candidate, same-family rounds stop and the stakeholder arranges a different-family Review), "Revision-run key, keep looping", "Local repairs inside SD-21" and "Pause for different-family review", the stakeholder chose "Revision-run key, then other-family review (Recommended)" through the session's multiple-choice prompt.

**18. Choices after the Manual `3540d98` Review (2026-10-15).** Asked two questions after the eleventh independent Review of the proposed Architecture Manual, the first by a different model family (GPT), which found four blockers and no finding in the D1-D3 change rule. First, on the matching clause's eleventh finding (`ext` compared pins only for external locators both runs recorded, so runs that read different datasets matched), with the options "Compare full input record (Recommended)" (`ext` requires the same complete recorded external-input set, the same locators and pins, no unpinnable read and the same attributes, so the formula matches the class rule already stated) and "Judgment-only staleness", the stakeholder chose "Compare full input record (Recommended)". Second, on gate qualification (a gate `ACCEPT` marked `QUALIFIED` closed its subject as fully valid), with the options "Cap at provisional (Recommended)" (a `QUALIFIED` gate `ACCEPT` supports validity and discharge only as `P`, so the subject and its dependents stay visibly qualified until a later unqualified gate decision; an `ACCEPT` with `adequacy = INADEQUATE` is refused) and "Refuse qualified accept", the stakeholder chose "Cap at provisional (Recommended)". Both answers were given through the session's multiple-choice prompt.

**19. Delegation while away (2026-10-15).** While candidate 12 was being prepared, the stakeholder wrote in a message: "Continue through your work. For reviews that repeats and refuse to converge, try reduction and alternate tactics. Take a step back and think about a big picture when local fixes won't repair the issue cleanly. I will be gone for a while. Keep working and leave genuinely undecidable questions to me at the very end. For questions where you have a recommendation with a fair amount of confidence, proceed with it, and summarize the substantial decisions you made at the end along with the undecided." Repair directions chosen under this delegation from candidate 13 onward are not stakeholder decisions; they are recorded as the author's choices in the Phase C continuation hand-off and the commit history, for the stakeholder to confirm or reverse.

**20. Choice after the different-family Review of the Manual `b46c250` (2026-10-15).** Before choosing a direction for the gate family, the stakeholder wrote: "Before choosing a gate-family direction, I'll arrange a different-family (non-Claude) review of candidate 20 (b46c250) from its handoff." That Review (GPT family, NO-PASS) reproduced the same-family blocker in four cases: a supersession recorded in a never-integrated frame lifts an admitted veto, or withdraws an admitted qualified decision, because supersession and the veto read every admitted record whatever its frame; a frame obligation needs the identity of a future ledger position; and an unchanged subject's frame decision is both inside and outside the admitted run. Asked which direction the gate family should take, with the options "One state rule (Recommended)" (keep human gates before integration; re-derive one rule for which records are effective in a state, used by supersession, the veto and eligibility; key revision runs by their starting event rather than their position; delete the separate prospective clauses; then a fresh independent Review), "Gates after integration" (the Review's preferred option: gates decided only on admitted content, an ungated revision may reach the integration ref but stays invalid with dependents blocked; reverses a reviewed workplan rule, a rejected D1/D2 change needs a revert and re-acceptance of the old revision, and the run-identity repair is still needed), "Exact-transformation reuse" and "Pause the Manual", the stakeholder chose "One state rule (Recommended)" through the session's multiple-choice prompt.

**21. Choice after the Manual `f22b4dc` Review (2026-10-15).** The stakeholder wrote: "Launch a fresh-context same-family sub-agent review of candidate 21 from its handoff." That Review (NO-PASS) found that SD-25's realization took the enactment lineage (every iteration produced for one obligation) as the unit of enactment, so a rejected iteration's frame records act once a later iteration integrates, an earlier iteration's gate decision returns when identical bytes arrive, and one obligation can start a revision run twice; the unit was the author's choice under item 19. Asked which unit the acting rule and revision runs should use, with the options "Transformation (Recommended)" (one task result plus its clean rebases is one enactment and one run; Admission refuses a second integration of one result; a rejected-and-redone iteration needs a fresh human acceptance and gate, the gate core showing when content is identical; narrows workplan §6.9 rule 1, listed in §0.3), "Lineage plus latches", "Gates after integration" and "Pause the Manual", the stakeholder chose "Transformation (Recommended)" through the session's multiple-choice prompt.

**22. Method change after the Manual `6b986de` Review (2026-10-15).** After thirty-one NO-PASS Reviews, the last fourteen candidates' blockers all in the gate and judgment-disagreement family, the stakeholder asked: "Step back and analyze the convergence and failure modes. Are we trapped in a circle? Do these failures belong to the same family? Are we making any genuine progress? Are we piling up unnecessary patches and machinery without much justification? Can you envision us approaching to a complete solution anytime soon? Evaluate thoroughly and report." After the author's assessment (one family not converging under per-round repair; four other families converged; the judgment layer's rules spread over several sections and checked only by sampled prose review), the stakeholder chose, through the session's next-step prompt, "Stop the per-round patch loop for this family. Re-derive the judgment-disagreement layer as one owner section with one per-kind table, extend the diagnostic model to enumerate it mechanically, strip review-ID chronology from normative text, then send that candidate to one different-family review." While that work started, the stakeholder added: "Also Re-read the software-design skills for how to handle this."

**23. Equivalence chains after the different-family Manual `a6ed164` Review (2026-10-15).** The Review returned NO-PASS with one blocker: a chain of passing `EQUIVALENCE` judgments restores support around a standing `NOT_EQUIVALENT` on the revisions it joins, and no adjudication is derived. The author presented three options (keep chains and let the objection block them; accept reuse only through a direct judgment, a change to the reviewed workplan; pause the family). The stakeholder chose, through the session's next-step prompt, whose reply text the author wrote: "Option 1: keep equivalence chains and let a standing NOT_EQUIVALENT block any chain joining its two revisions (R14). Extend the model first, then repair §5.10, and fix N1 and N2." Reading the chain's judgments in either direction, so that chains converging on a later revision are covered, is the author's concretization under item 19: an equivalence is a sameness claim, so a judgment `r2 -> r3` asserts `r3`'s equivalence to `r2` for this purpose, while `sat` paths keep their recorded direction.

**24. One reach rule after the Manual `bf23372` Review (2026-10-15).** The fresh-context same-family Review returned NO-PASS with two blockers: judgments composed outside R14's per-kind clauses still bypassed a standing objection (completeness composed by union, an analyzer target the reach could not match, provisional hops in an equivalence chain), and the equivalence and completeness independence requirement, keyed on "the request's own change", almost never applied. The author presented three options (one entailment rule; local repairs; pause the family). The stakeholder chose, through the session's next-step prompt, whose reply text the author wrote: "Option 1: replace the per-kind reach clauses with one entailment rule (each kind declares its composition), align asserts with base, drop the analyzer identity from reach, narrow plan coverage (N1), key B2's requirement on authorship. Model first." The author's first realization (candidate 34, `34803df`) read "narrow plan coverage (N1)" as reaching only the item's current revision and measured an equivalence's authors on one side of its change; the `34803df` Review found both narrower than the instruction allows (a further tightening escaped a standing rejection; an author's reversed-endpoint equivalence counted as independent). Candidate 35 adopts the rule N1 itself proposed (`named ⊑ rejected ⊑ current`, with each named item revision denied) and measures authors on both sides, the content's re-producers included, and fixes `sat` hop direction; these concretizations are the author's, under item 19. The `0d2b35e` Review found that path rule misses an acceptance of a revision incomparable with the rejected one; candidate 36 states the claim behind the row (a tightening keeps what was rejected; an acceptance whose judge saw the rejected controls is a new target) and keeps the revert exemption, again as the author's concretization to confirm or reverse.

**25. The plan-coverage row after the Manual `83a82df` Review (2026-10-16).** After the stakeholder's instruction "Continue. Work autonomously and leave questions requiring my judgement to the end. I will be gone for around 8 hours.", candidates 34-36 were repaired and reviewed autonomously; the plan-coverage row of the judgment-disagreement owner then failed four Reviews in a row, and by the author's recorded stop rule it was returned. The author presented three options from the `83a82df` Review. The stakeholder chose, through the session's next-step prompt, whose reply text the author wrote: "Option 1: delete the r* ⋢ r exemption, give PLAN_ACCEPTANCE per-target relief by the rejecter or the owner (route 3), keep the revert exemption, and carry standing rejections into the next acceptor's brief. Model first, then a different-family review of candidate 37."

**26. The revert exemption after the two Reviews of `e548472` (2026-10-16).** A GPT-family Review passed candidate 38 (`e548472`); a corroborating fresh-context same-family Review the stakeholder requested ("Launch a fresh-context same-family sub-agent review of candidate 38 (e548472) from its handoff to corroborate the PASS before I decide G1.") returned NO-PASS with a Serious Challenge to SD-30's "keep the revert exemption": a revert or loosening below a rejected revision let the plan's author release a standing rejection without any judgment. The author presented three options from that Review. The stakeholder chose, through the session's next-step prompt, whose reply text the author wrote: "Option 2: add the disjunct r ⊑ r* so a rejection also reaches acceptances of looser revisions (drop the revert exemption), with the N1 and N2 fixes and the model extended first. Then a confirmation review."

**27. The plan reach after the Manual `4c52205` Review (2026-10-16).** The same-family confirmation Review of candidate 39 returned NO-PASS with a Serious Challenge and the sixth finding in a row on the plan row: SD-31's third test still read the current revision, so a loosening between incomparable accepted and rejected revisions released a standing rejection. The author presented three options from that Review. The stakeholder chose, through the session's next-step prompt, whose reply text the author wrote: "Option 1: a rejection of r* reaches every acceptance naming a revision with identical prose and fixed fields (a common tightening), dropping cur, with route 3 relief, the N1-N4 fixes and the model's plan family rebuilt on field values first. Then a confirmation review."

**28. Identity keying after the Manual `5895687` Review (2026-10-16).** The same-family confirmation Review of candidate 40 found SD-32's closed form held for every tightening-order shape, and one blocker: plan and transformation-review reach and both brief carries were keyed on the plan item's identity, so re-identifying an item with byte-identical prose and contract (or copying it into another plan) escaped a standing rejection. The author presented three options from that Review. The stakeholder chose, through the session's next-step prompt, whose reply text the author wrote and whose transmitted text ends mid-sentence: "Option 1: key plan and transformation-review reach and both brief carries on what was judged (plan: same prose and fixed fields in any item or plan; review: same changed-unit content under an item revision with the same prose and contract), with N1-N3 and N6 fixed and the model extended first. Then". The author reads the missing remainder as "a confirmation review", as in items 25-27. Author's concretization under item 19: the review reach keeps "the same plan item at any of its revisions" and adds "any item revision, in any item or plan, with the same prose and contract", so an item amendment does not escape a review veto (c6da678 B2).

**29. Content keying after the Manual `913db8f` Review (2026-10-16).** The same-family confirmation Review of candidate 41 found that SD-33 closed only byte-identical re-identification: re-identifying an item together with any change to what was judged (a one-byte heading edit) still escaped the review veto and both brief carries, because the review row kept an item-identity disjunct. The author presented three options from that Review. The stakeholder chose, through the session's next-step prompt, whose reply text the author wrote: "Option 1: review/conformance reach on changed-unit content alone (any item, revision or plan); plan and re-review carries keyed on the plan subject, removed items included; fix N1, N2 and N4-N6; model first. Then a different-family confirmation review."

**30. The gate basis after the different-family Manual `d94a293` Review (2026-10-16).** The GPT-family confirmation Review of candidate 42 found the plan and review rows held and one blocker: the gate decision's mechanical minimum put a `record` entry on every record of the evidence core shown, so displayed challenges, reports and adverse or historical records became support premises, some outside `current`'s domain. The author presented options from that Review. The stakeholder chose, through the session's next-step prompt, whose reply text the author wrote: "Option 1: keep record mode only for the gate's required supporting premises (required evidence; D1/D2 revision assessment), identity for every other displayed item; state the plan row as a conservative policy (N1); model first. Then a confirmation review."

**31. Autonomous convergence after the Manual `653e88c` Review (2026-10-16).** The same-family confirmation Review of candidate 43 found one blocker that predated SD-35: a `record` basis entry on the revision-assessment record imported that record's whole currency while "counts" read only its standing, so a governing change could strand an unchanged D1/D2 subject's re-acceptance. Before choosing among the Review's options, the stakeholder wrote: "I will be gone for hours. Repeat the refine / review cycles until a full pass. Avoid repeated addition to the same family of failures. When a failure pattern emerge, step back and learn from the pass failures, and consider a global solution instead of a local one. We are at the 43rd revision, so you should start thinking the approach more carefully and intelligently instead of brute forcing the fix just to have it repeat." Repairs from this point until the stakeholder returns are author choices under this instruction and item 19, listed in closure map §5 to confirm or reverse; they are not stakeholder decisions.

**32. Withdrawal of R15 after the Manual `c4e8de7` Review (2026-10-17).** Under item 31 the author added R15 (latching enacted obligations) to answer the Manual `82d618c` Review; the obligation-lifecycle family then failed eight Reviews in a row (`82d618c` through `c4e8de7`), each at a new coupling of R15 with the rest of the Manual, and by the author's recorded stop rule the question whether R15 should exist went to the stakeholder with three options (event-scoped persistent retirement; withdraw R15; terminal retirement disclosed). The stakeholder chose: "Option 2: withdraw R15 and return to reviewed workplan §7.4 current-state discharge, with Admission step 8 narrowed to evidence regression; accept the drift re-dispatch. Then a confirmation review."

**33. Drift scope after the Manual `f185036` confirmation Review (2026-10-17).** The same-family confirmation Review of candidate 52 found SD-36 faithfully realized and one blocker: event-keyed judgment obligations had no current-state end once later changes moved what they judged, the drift re-dispatch and `REVALIDATE` routes were unordered, and `subject(o)` was ambiguous across re-dispatches; its N1 showed that current-state discharge re-dispatches on any change to what an implementer or reviewer read, not only on output changes. The stakeholder chose (the message ends mid-word as received; read as "a confirmation review"): "Re-dispatch only when the enactment's outputs moved (SD-36's wording); otherwise the item waits on its review's REVALIDATE. Apply the review's options 1 and 3 (current-state ends for event-keyed judgment obligations, REFUSED ones kept; subject(o) as the union over enactments). Then a confirmation re"

**34. Post-integration routes after the Manual `8f4e75d` confirmation Review (2026-10-17).** The same-family confirmation Review of candidate 53 found SD-37 holding for one integrated enactment with a passing revalidation, and one blocker: with several enactments, partial output moves, an adverse revalidation, a plain overtake, investigator items or outputs outside a joint invariant's scope, the routes of one item obligation were keyed on different objects; it left the adverse-revalidation case to the stakeholder. The stakeholder chose (the message ends mid-sentence as received; read as "Model first, then a confirmation review"): "Treat an adverse revalidation or re-attestation of an integrated item as a §13.7 NO-PASS iteration (the workplan's rule). Apply the review's repair: one key out(o) with moved as a state, latest-enactment review only, investigator items too, one overtake route, JI minimum in scope. Model first, then"

**35. One route statement after the Manual `093164f` confirmation Review (2026-10-17).** The same-family confirmation Review of candidate 54 found SD-38 holding for its modelled cases and one blocker: the route of an item obligation in a given state was still decided in several sections that disagreed (the author's new `REFUSED` decision trigger doubling routine NO-PASS iterations, a joint-invariant review's task-result entry, the key's unstated domain, fences and budget exhaustion competing with drift, an owner-upheld adverse review with no route). The stakeholder chose: "Apply the 093164f Review's option 1 (one route statement per item-obligation state owned by §10.4, with its (a)-(f) fixes) and option 3 first (routing model derives routes from every section's triggers). Then a confirmation review."

**36. No post-integration revalidation after the Manual `eb86a71` confirmation Review (2026-10-17).** The same-family confirmation Review of candidate 55, the twelfth round in this family, found SD-39 realized for most of the 093164f cases and one blocker: §10.4's list covered only the latest enactment's review and task result, so an R2 amendment after integration, a pending drift candidate, a kept fence's re-application, a re-attestation failing its `HARD` templates and an adverse item-level review were routed elsewhere or not at all. The stakeholder chose: "Apply the eb86a71 Review's option 2 (no post-integration REVALIDATE; every reopened integrated item re-dispatched within budget, else COORDINATE(plan)), with sentences for its (c) and (e), and option 3's model extension first. Then a confirmation review."

**37. Bounded stop for routing after the Manual `b365947` confirmation Review (2026-10-17).** The same-family confirmation Review of candidate 56 found SD-40's core realized and two blockers: B1, the thirteenth round in the obligation-routing family (item-obligation identity under R2, answered decisions that change nothing, no carrier for unattributed item-level findings, pending candidates never ending), and B2, a transformation review's veto reaching only reviews of the same changed-unit content while discharge reads all of `out(o)`; its N1 found the routing model's section claims empty unless mutated, so the Manual's description of that model was false. The stakeholder chose: "Bounded stop for routing: accept §10.4 with the B1 residual disclosed as named G2 reopen triggers; fix N1 (honest model claim); repair B2 by option 1 (review reach over the content its output entries name), model first. Then a different-family confirmation review."

**38. One judged scope after the different-family Manual `085c979` Review (2026-10-17).** The GPT-family confirmation Review of candidate 57 found SD-41's routing stop faithfully disclosed and raised SC-1 against SD-41's literal review-reach direction ("each of the vetoed transformation's changed units"), which is vacuous for an empty transformation, with B1: what a review judges had different scopes at §7.3's roles (a retained unit of `out(o)` is `context`, not `output`), §5.10's reach and its denial side. The stakeholder disposed SC-1 by choosing (the message ends mid-word as received; read as "a different-family confirmation review"): "Option 1: define one judged scope J (a first enactment's change; for a re-dispatch, out(o) and its change, post-state); reach iff J(adverse) is nonempty and within J(passing) at the same content; empty J reaches only its own target; independence over J. Model first, then a different-family confirmat"

**39. One S0 judged scope after the same-family Manual `ad7ece7` Review (2026-10-17).** With the GPT family at its usage limit, the stakeholder asked: "GPT reached usage limit for now. Proceed with the same-family." The same-family Review of candidate 58 found SD-42's direction coherent and two blockers: B1, `J` still stated three ways (the §5.10 (b) table's independence column, a defining sentence equating `J` with all of §4.3's required entries, an undefined re-dispatch state), and B2, an out-of-scope NO-PASS on an integrated enactment other than the latest never routed. The stakeholder chose: "Fix B1 as the review proposes (J once as an S0 fact at admission; out(o) empty before first integration; §4.3 cross-reference by role; table column), add B2 as a fifth named G2 reopen trigger under SD-41, and fix N2-N3. Model first, then a GPT-family review when available."

**40. The retained part of the judged scope after the same-family Manual `47b9f77` Review (2026-10-17).** With the GPT family still unavailable, the stakeholder asked: "GPT is still unavailable; launch a fresh-context same-family sub-agent review of candidate 59 from its handoff." That Review found two blockers: B1, `J`'s retained part read at each judgment's own admission (a realization departing from the ad7ece7 proposal SD-43 adopted, which read it at the enactment's issue) and under the obligation's identity, so an amendment, re-identification, copy or re-partition started an obligation with empty `out(o)`; B2, the independence of joint-invariant, high-consequence and item-level reviews undefined once they had no `J`. The stakeholder chose: "Fix B1 (a) (retained part recorded once per transformation at issue) and B2 (independence over output-entry content). For B1 (b), key the retained part on the item's prose and fixed fields so amendments and copies keep it. Model first, then a GPT-family review when available."

**41. A stale retained part after the same-family Manual `e810508` Review (2026-10-17).** With the GPT family still unavailable, the stakeholder asked: "GPT is still unavailable; launch a fresh-context same-family sub-agent review of candidate 60 from its handoff." That Review found two blockers: B1, a transformation's retained units fixed at issue let it integrate on a review lacking same-key outputs that integrated after its issue, so a finding on them reached and routed nothing; B2, an item-level review given no target or entries, so its independence over its output-entry content was undefined. The stakeholder chose: "B1 option 1: refuse integration on the existing review when same-key outputs integrated after X's issue (a new iteration, like rid staleness). Fix B2 definitionally (item-level review target and output entries on the parts' latest outputs) and N2, N3, N5, N6. Model first, then a GPT-family review."

**42. The item-level review's retained result after the different-family Manual `9431629` Review (2026-10-18).** The stakeholder arranged a GPT-family Review of candidate 61 ("I'll arrange the GPT-family review of candidate 61 from its handoff and bring the record back."), which found SD-45's stale-retained refusal closing the e810508 B1 and one blocker, B1: an item-level review's output entries named only the parts' latest changes, so after an empty or partial re-dispatch of a part the producer of an output that part retains fell outside the review's authors and could pass the item-level review of a result containing it; its N2 found the review targets and §4.3's `J` wording unrouted. The stakeholder chose: "Option 1: item-level review entries and independence over each required part's out(o) at the integrated result; fix N2 (one review-target route, J wording, JI target collision). Model first with a history-derived oracle, then a GPT-family review."

**43. Consolidation instead of further repair (2026-10-18).** Before SD-46 was realized, the author's history-derived diagnostic showed that SD-46's rule left two more cases where a retained output's producer could review it (a part replaced by re-partition, a copy into another plan). The stakeholder asked: "We are nto converging after ~60 revisions. Are we going to converge any time soon?" The author answered that the process would not converge soon: each repair added mechanism, the definitions of what a judgment judged had multiplied across review kinds, and G1 was judging near-implementation mechanism by counterexample search over prose. The author proposed (A) one provenance rule for judged content and independence, used by every review kind, instead of another patch; (B) a G1 bar that judges architecture-level soundness, with mechanism-level counterexamples kept in a named residual register that G2 dispositions against an executable implementation, unless they show an invariant cannot be met; (C) mechanism detail moved out of the Manual to material carried to the G2 shadow workplan, with executable models. The stakeholder chose: "Try A B C. The current situation requires a consolidation and simplification as suggested by SSDP's doctrine. Your continued addition and patching is the exact kind of failure we are trying to avoid."

**44. The owner exception after the different-family Manual `f044820` Review (2026-10-18).** The stakeholder arranged a GPT-family G1 Review of candidate 62 ("I'll arrange the GPT-family G1 review of candidate 62 from its handoff and bring the record back."). It judged the level split and workplan revision 24 sound and found one G1 blocker, B1: the Manual's owner exception admitted a content author as independent for every judgment with an independence requirement, beyond the workplan's scope (an owner's disposition of a failing assessment) and contrary to the Manual's own invariant that no author of the judged content is an independent judge (A5). The stakeholder chose: "Option 1: narrow the owner exception to the workplan's scope (an authenticated owner's disposition of a failing assessment); elsewhere an author is never independent and closure waits for an eligible judge via human attention. Run the full --mutations check (N3), then a GPT-family G1 review."

**45. Liftability and waiting after the different-family Manual `8c1f2f2` Review (2026-10-18).** The GPT-family G1 Review of candidate 63 was run from its handoff as SD-48 directed; the stakeholder reported: "Review done." It found SD-48's narrowing holding and one G1 blocker, B1: the Manual's invariant that every biting veto has an admissible independent ending record contradicted SD-48's state in which no eligible independent judge exists and the obligation waits. The stakeholder chose: "Option 1: restate §5.10 (h)(4) as liftable or waiting: every biting veto either has an admissible independent ending route or waits on a named missing judge with human attention; reconcile §10.3 through it; fix N1. Then a GPT-family G1 review."

**46. Gate G1 accepted (2026-10-18).** The GPT-family G1 Review of candidate 64 (`dddfedf`) passed with no G1 blocker (`qualification/ssds80/MANUAL-REVIEW-SSDS-8.0-DDDFEDF-DIFFERENT-FAMILY-PASS.md`; the stakeholder reported: "Review done."). The author presented G1 in `qualification/ssds80/G1-DECISION-BRIEF-SSDS-8.0-DDDFEDF.md` (criteria 1-8, 11 and 12, costs, defaults, open items, common mode). The stakeholder chose: "Accept G1: the SSDS 8 Architecture Manual at dddfedf and workplan revision 24, with the proposed defaults. Record the decision and begin the G2 shadow workplan."

**47. Per-state eligibility after the G2 Stage S judgment-layer models (2026-10-18).** The stakeholder asked: "Start G2 Stage S step S2: settle the judgment layer (RR-1, RR-2, RR-3, RR-11) by extending the framework, and fill the settled-mechanism register for those catalogue clauses." The S2 route model found a lawful state (a NO-PASS recorded in the frame of an abandoned transformation, an owner who authored part of the reached target, an adjudicator who authored the objection's content) in which the accepted Manual's §5.10 (h)(4) is false if §5.10 (f)'s "No eligible judge" is read as written, and true if read per route and per state; by the G2 workplan's stop rule this reopened G1 at §5.10 (workplan `SSDS-8.0-G2-SHADOW-D4-WORKPLAN` §4.6, question Q1). The stakeholder chose: "Q1 option 1: amend Manual §5.10 (f) so 'No eligible judge' is per route and per state (independent of what the route's record judges, acting there, basis admissible); a small G1 amendment candidate, then a GPT-family review of the delta."

**48. Obligation identity under a loosening amendment, from the G2 Stage S routing models (2026-10-18).** The stakeholder had asked the author to keep working until a blocker it could not resolve itself ("Keep working until you meet a blocker you find uncertain answering or resolving yourself."). G2 Stage S step S3 settled four of the five SD-41 routing residuals and found the fifth to be a contradiction in the accepted Manual §10.4 (question Q2): the identity key (item, prose and fixed fields) and the clause "an R2 amendment derives a new one" disagree for an amendment that only loosens a tightenable field. The stakeholder chose (the message ends mid-sentence as received): "Q2 option 1: the identity key governs. An amendment that only loosens a tightenable field keeps the obligation (out(o), budget count) and the item waits for a new plan acceptance; only an amendment of prose or fixed fields derives a new obligation. Fold this into A1 as A2, reissue one delta review,"

**49. Amendments A1-A3 accepted (2026-10-18).** The stakeholder arranged a GPT-family Review of the amendment delta ("I'll arrange the GPT-family review of amendments A1-A3 from MANUAL-AMENDMENT-REVIEW-HANDOFF-SSDS-8.0-A1A2A3-2A17A83.md. Meanwhile continue S5 with sections 5-7.") and reported: "Review done." The Review of candidate `2a17a83` passed with no G1 blocker (`qualification/ssds80/MANUAL-REVIEW-SSDS-8.0-2A17A83-A1A2A3-DIFFERENT-FAMILY-PASS.md`): A1 and A2 reconcile the two baseline contradictions SD-51 and SD-52 addressed, and A3's restored disclosures follow from accepted decisions; three non-blocking findings, all confirmed by the author: N1 (§32.2 should say that qualified independent actors may all lack a record that acts or an admissible basis in the needed state), N2 (some catalogue disclosures, notably the reopen trigger for failures caused by unrecorded execution attributes being made stale and later found live and §17.5's attribute costs, are not restored), N3 (the handoff's optional A3-only diff named an empty range). The stakeholder chose: "Accept Manual amendments A1, A2 and A3 as reviewed at 2a17a83. Record the decision; carry N1 and N2 into the next amendment batch with A4; note N3 in the closure map. Then continue S5 with sections 26-33 and section 0."

**50. What follows an answered coordination decision, from the G2 workplan revision 1 Review (2026-10-19).** The stakeholder arranged a GPT-family Review of G2 workplan revision 1 ("I'll arrange the GPT-family review of G2 workplan revision 1 from G2-WORKPLAN-REVIEW-HANDOFF-SSDS-8.0-R1.md and bring the record back.") and reported: "done." The Review (`qualification/ssds80/G2-WORKPLAN-REVIEW-SSDS-8.0-13D67BE-DIFFERENT-FAMILY-NO-PASS.md`) found two G2 blockers: B1, S3's settled routing strands an item after a coordination decision is answered while the condition still holds and the item is unchanged (an `AMEND` of another item; a kept-fence `DECLINE`); B2, the finding index omitted lettered and list-item findings. The author confirmed both, repaired B2, and put B1's repair direction to the stakeholder as G2 question Q3 (G2 workplan §4.13). The stakeholder chose (the message ends mid-word as received): "Q3 option 1: one post-answer rule. Key the decision on (condition, item revision, the answer it follows); an AMEND elsewhere makes the item wait visibly for that change to integrate, then a still-true condition derives a new decision naming the earlier answer; kept-fence DECLINE resumes the item's r"

**51. Gate G2 authorized (2026-10-19).** The stakeholder asked the author to run the GPT-family Reviews through the stakeholder's Codex CLI ("Can you try directly spawn the ChatGPT using codex? I have codex CLI installed."). Revision 2 of the G2 workplan received a NO-PASS (`qualification/ssds80/G2-WORKPLAN-REVIEW-SSDS-8.0-D8AB75C-DIFFERENT-FAMILY-NO-PASS.md`; recurrence re-emitting an answered decision, seven omitted findings). Revision 3 folded recurrence into SD-54's one chain and repaired the index, and its Review, which also covered Manual amendments A4-A6, passed both parts (`qualification/ssds80/G2-WORKPLAN-REVIEW-SSDS-8.0-AFD3BE2-DIFFERENT-FAMILY-PASS.md`). The author corrected its three non-blocking findings after the candidate (commit `cb468ec`) and presented G2 in `qualification/ssds80/G2-DECISION-BRIEF-SSDS-8.0-AFD3BE2.md`. The stakeholder chose: "Authorize G2: shadow implementation (Stage D, Phases D-H, shadow only) under G2 workplan revision 3 with the post-review corrections at cb468ec; accept A4-A6 with those corrections; accept the recurrence policy as proposed (3 answers, human hold). Record the decision."

## Decisions adopted

| # | Decision | Realized in (workplan) |
|---|---|---|
| SD-1 | Role-based workflow execution. A principal executor coordinates and delegates; implementers have no authority over the workplan; reviewers receive a clean context; results return to the principal for decision | §7.5, §7.8, §9.6, §9.7 |
| SD-2 | A deterministic flow carries important discoveries and decisions to the human inspector through the orchestrator, while agents and the deterministic framework handle the rest | §7.9, §9.8 |
| SD-3 | Decision classes R0-R3 are the design direction | §7.5 |
| SD-4 | Obligations, boundaries and expectations are machine-readable. Deterministic verification checks obligation completion, boundary overstep and faithful reporting. Complex semantics stay with reviewers; basic domain, keyword, logic and mechanical checks are done by machine | §7.6, §7.7 |
| SD-5 | **The design principles of revision 5 are accepted (N3).** This includes the interpretations the Review named as needing stakeholder acceptance: keyword and prose checks are non-blocking `HEURISTIC` signals; the objective is read as bounded by what machinery can enforce, with agents doing semantic analysis, concept handling and routine decisions | §0, §1.1-§1.3, §2.5 (A5-A9), §7.7 |
| SD-6 | **The doctrine-realization objective is an aspiration whose machine limits must be tested (N1).** Perfection is not expected soon. The target is progress as challenges are discovered, measured rather than claimed. Every realization claim stays bounded to its mechanism and its evidence | §1.1, §7.7 (realization levels), §22 (doctrine-realization measurement), §26 |
| SD-7 | Repair the `ffbad17` Review's findings (design revision 6). The next independent D3 Review is by ChatGPT, a different model family, from a handoff prompt written at the end of the revision | workplan revision 6; `REVIEW-HANDOFF-SSDS-8.0-REVISION-6.md` |
| SD-8 | From revision 11, the author runs the remaining revise/review cycle itself, with fresh-context sub-agent Reviews, until no blocker remains. The sub-agents share the author's model family; every record states that as a common-mode dependency | workplan §0.1 (revision 11 onward); `REVIEW-HANDOFF-SSDS-8.0-REVISION-11.md` and later |
| SD-9 | Revisions and Reviews are done in the software-design (D3) role under the governing 7.2.1 owners, applying the convergence owner, including its active simplification rule, when issues do not converge or keep resurfacing | workplan §0.1 (revision 21 onward), §27.36; `REVIEW-HANDOFF-SSDS-8.0-REVISION-21.md` and later (method step 5) |
| SD-10 | After revision 22's NO-PASS, continue with the subtractive repair (revision 23) rather than removing assessor-read staleness, changing reviewer family or pausing | workplan §0.1 (revision 23), §27.40 |
| SD-11 | After the Manual `b595f2c` NO-PASS (B1), apply the subtractive repair: one recorded execution basis at the reviewed granularity with a frozen resolution context, read by every consumer, keeping narrow matching under completeness, rather than dropping narrow matching, a different-family Review first, or pausing | Architecture Manual §0.3 R1, §6.3, §6.5, §17.2 |
| SD-12 | After the Manual `c6da678` NO-PASS (B1), apply the subtractive repair: `on⁻` compares only tree-resident recorded terms; external pins and unpinnable reads enter only the permissive predicate; one construction rule for the family; then a fresh same-family re-review, rather than dropping narrow matching, a different-family Review first, or pausing | Architecture Manual §0.3 R1, §6.3, §6.5, §31.3 |
| SD-13 | After the Manual `cc005db` NO-PASS (B2), re-resolve recorded terms under the system version named in the record and state the guard that `on⁻` depends only on the record and the compared content's bytes, rather than a different-family Review first or reconsideration above §6.6 | Architecture Manual §0.3 R1, §6.3, §6.5, §31.3 |
| SD-14 | After the Manual `cc005db` NO-PASS (B1), key the write set on effect (every unit whose owned content, declarations, regions, membership or signature differs between base and merged tree), rather than adding a gate backstop or patching the enumerated routes | Architecture Manual §1.2, §13.2, §14.3, §31.5 |
| SD-15 | After the Manual `d837363` NO-PASS (B1, B2), make free environment attributes a permissive-only matching conjunct, require scope-term resolvers to be pure functions of file bytes (removing the scheduling step), record the resolution context by value, and allow mechanical staleness only for specifications that fix their environment, every other failure going to the owner | Architecture Manual §0.3 R1, §1.3, §6.3, §6.5, §6.6, §6.9, §14.5, §31.3 |
| SD-16 | After the Manual `d837363` NO-PASS (B3), give every D1/D2 revision not produced by an `AUTHOR` item the revising and tension-search duties and the `revision_assessments` slot before its acceptance, and show them in the gate core | Architecture Manual §10.2, §13.5, §16.3, §16.6, §29.4 |
| SD-17 | After the Manual `53669a5` NO-PASS (B1), state the matching construction rule over the class: every recorded execution attribute the specification leaves free (backend, precision, environment, hardware) must match the failing run for any permissive use; runner classes declare what they record, and undeclared variation is a disclosed residual. Withdraw the SD-15 restriction (condition (0)), which the class rule makes redundant, restoring red-then-green iterations. Supersedes SD-15's restriction clause; SD-15's environment conjunct, pure resolvers and recorded resolution context stand | Architecture Manual §0.3 R1, §6.5, §6.6, §6.9, §17.1-§17.2, §17.5, §31.3 |
| SD-18 | After the Manual `1ffbbf0` NO-PASS (B1), complete the SD-17 class: a free seed or replicate identity is a recorded free attribute compared by `ext`, not configuration; each runner class declares whether it completely observes reads outside the tree, and an execution of a class that does not is treated as having an unpinnable read, its failures going to the owner | Architecture Manual §0.3 R1, §6.3, §6.5, §6.10, §17.2, §17.5, §20.1, §31.3, §32.2-§32.3 |
| SD-19 | After the Manual `1ffbbf0` NO-PASS (B2), key the revising duty on the acceptance target: a passing `ACCEPTANCE` (prospective or not) or `GATE_DECISION ACCEPT` on a D1/D2 triple `(s, σ, r)`, in any frame, is admissible only once `revision_assessments` for exactly `(s, r)` are admitted, from the `AUTHOR` task yielding `r` or from a revising review derived in that frame; only a record carrying the slot answers it. Replaces SD-16's producing-admission trigger and `AUTHOR` exemption; SD-16's duties, slot and gate display stand | Architecture Manual §8.3, §10.2-§10.3, §13.5, §16.6, §29.4, §31.5 |
| SD-20 | After the Manual `86ab683` NO-PASS (B1), a revision-assessment record counts for an acceptance of `(s, σ, r)` only if its machinery-supplied predecessor equals the predecessor defined at that acceptance and the record stands (not revoked or blocked, continuity holding); otherwise `REVIEW(s, r)` is derived afresh. A tension recorded after the record does not invalidate it; the gate core shows tensions the relying search finds | Architecture Manual §8.3, §10.2, §13.5, §16.6, §19.5, §29.4, §31.5 |
| SD-21 | After the Manual `71cf9b3` NO-PASS (B1, B2), make the revision-assessment condition one state condition: a `NATIVE` D1/D2 acceptance or gate decision supports validity only while a revision-assessment record for the current revision counts, and readiness, Admission and validity read that condition; define the predecessor by one class rule (within a tenure, the latest acceptance of another revision; at a tenure start, the latest acceptances of every subject that owned the new tenure's bytes, in any earlier tenure or mode); restore the workplan's S11 restoration clause | Architecture Manual §0.3 R10, §0.4 S11, §5.5, §10.2-§10.3, §12.2, §16.6, §19.5, §29.4-§29.5, §31.5 |
| SD-22 | After the Manual `798b2b4` NO-PASS (B1-B3), replace the predecessor-equality condition by a revision-run key: for a `NATIVE` D1/D2 subject, an acceptance or gate decision is current only if admitted, or bound by integration, at or after the latest admitted position at which `cur(s)` took its current value; Admission and readiness still need a revision-assessment record for exactly `(s, r)`; the predecessor is a machinery-computed display (effective acceptance history plus declared lineage, which the reviser may extend). Supersedes SD-20's equality and SD-21's `holds` condition; SD-20's tension rule and SD-21's restored S11 clause stand. After this candidate, the same-family Review loop stops and the stakeholder arranges a different-family Review | Architecture Manual §0.3 R10, §5.2, §5.5, §10.2-§10.4, §12.2, §13.5, §16.6, §19.5, §29.4-§29.5, §30, §31.5 |
| SD-23 | After the Manual `3540d98` NO-PASS (B2), `ext` compares the complete recorded external-input set: the same locators with the same pins, no unpinnable read, and the same value for every recorded execution attribute; an observation that read a different or additional set never serves a permissive use, while its adverse uses are unchanged | Architecture Manual (pending): §0.3 R1, §6.5, §31.3, §32.2 |
| SD-24 | After the Manual `3540d98` NO-PASS (B3), a `GATE_DECISION ACCEPT` with `qualification = QUALIFIED` supports validity and discharge only as `P` (bounded continuation, visibly qualified, propagating by `min`) until an unqualified gate decision on the same revision; an `ACCEPT` with `adequacy = INADEQUATE` is refused | Architecture Manual (pending): §3.4, §5.5, §10.4, §16.6, §31.6 |
| SD-25 | After the different-family Manual `b46c250` NO-PASS (B1), keep human gate and acceptance decisions before integration and re-derive one state rule: which records are effective in a state (the admitted state or a candidate frame), read by supersession, the veto's relief, eligibility and every other consumer; a revision run is identified by the event that starts it, not by its ledger position, so a frame can name the run its integration would start; the separate prospective clauses are deleted. A fresh independent Review follows | Architecture Manual (pending): §0.3 R9-R11, §5.2, §5.5, §7.5, §8.3, §10.2-§10.4, §16.8, §19.5, §30, §31.5-§31.6 |
| SD-26 | After the Manual `f22b4dc` NO-PASS (B1), the unit of enactment for SD-25's acting rule and revision runs is the transformation fixed by one task result, together with its clean machinery rebases, not the obligation's whole lineage; a run started by an integration is identified by that producing task, and Admission refuses a second integration of one task's result. A replacement iteration needs its own acceptance and gate decision; the gate core shows when an earlier iteration's decision was on identical content. Narrows workplan §6.9 rule 1 (prospective acceptance carried to a later iteration), listed as a refinement | Architecture Manual (pending): §0.3, §5.2, §5.5, §7.5-§7.6, §8.3, §10.2, §13.7, §16.6, §19.5, §31.5-§31.6, §32.3 |
| SD-27 | After the Manual `6b986de` NO-PASS, stop per-round repair of the judgment-disagreement family. Re-derive that layer as one owner section with one per-kind table, holding the reviewed workplan, SD-1 to SD-26 and the listed refinements fixed (the convergence owner's simplification pass); extend the diagnostic model to enumerate the layer mechanically (a diagnostic, never adequacy evidence, DS-001); move review-ID chronology out of normative text into the closure map; then one different-family Review of that candidate | Architecture Manual (pending): the new judgment-disagreement owner section and every pointer to it; `qualification/ssds80/` diagnostic model; closure map |
| SD-28 | After the different-family Manual `a6ed164` NO-PASS (B1), keep equivalence-path composition and let a standing `NOT_EQUIVALENT` on a unit veto every passing `EQUIVALENCE` on a chain joining its two revisions (listed as refinement R14); extend the diagnostic model to equivalence chains before repairing; fix the Review's N1 and N2 | Architecture Manual (pending): §0.3 R14, §4.4, §5.10, §31.3, §31.6, §31.10, §32.2; `qualification/ssds80/` diagnostic model |
| SD-29 | After the Manual `bf23372` NO-PASS (B1, B2), replace the per-kind reach clauses by one rule: an adverse judgment vetoes every passing judgment of its kind that, alone or composed with other asserting judgments as its kind's row declares, claims what the adverse judgment denies and needs that judgment to; `asserts` reads what `base` reads; the analyzer identity leaves the reach comparison; plan coverage narrowed as the Review's N1 suggests; the equivalence and completeness independence requirement is keyed on authorship, not on the request; extend the diagnostic model first | Architecture Manual (pending): §0.3 R13-R14, §3.4, §4.4, §5.10, §31, §32.2; `qualification/ssds80/` diagnostic model |
| SD-30 | After the Manual `83a82df` NO-PASS (B1, the fourth on the plan row), a plan rejection of `r*` reaches an acceptance naming `r` when `r* = r`, or when `r ⊑ cur` and `r* ⊑ cur` (no exemption for an acceptance of a tighter revision); a revert below `r*` still releases the old acceptance; `PLAN_ACCEPTANCE` gains per-target relief (route 3) by the rejecter or the owner; standing rejections of the item's earlier revisions are carried into the next plan acceptor's brief; extend the model first; then a different-family Review of candidate 37 | Architecture Manual (pending): §0.3 R14, §5.10, §13.4, §16.5, §31.3, §31.6, §32.2; `qualification/ssds80/` diagnostic model |
| SD-31 | After the corroborating Manual `e548472` NO-PASS (SC-1, B1), drop SD-30's revert exemption: a plan rejection of `r*` also reaches every acceptance naming `r` with `r ⊑ r*` (the reviewed §7.9 claim that an acceptance's conclusion still applies under tighter controls), besides `r* = r` and `r ⊑ cur ∧ r* ⊑ cur`; the brief carry ends only on an independent, acting resolution (that Review's N1); invariant (g)6 stated over the admitted set (N2); extend the model first; then a confirmation Review. Partly reverses SD-30 | Architecture Manual (pending): §0.3 R14, §5.10, §13.4, §16.5, §31.3, §31.6, §32.2; `qualification/ssds80/` diagnostic model |
| SD-32 | After the Manual `4c52205` NO-PASS (SC-1, B1), a plan rejection of `r*` reaches every acceptance naming a revision of the same item that has a common tightening with `r*` (byte-identical item prose and equal values of every field §13.4 marks unchanged), whoever recorded it and whenever; the current revision is not read; route-3 relief by the rejecter or the owner stays the lift; that Review's N1-N4 fixed; the model's plan family rebuilt on field values first; then a confirmation Review. Partly reverses SD-31's choice of option 2 | Architecture Manual (pending): §0.3 R14, §5.10, §13.4, §16.5, §31.3, §31.6, §32.2; `qualification/ssds80/` diagnostic model |
| SD-33 | After the Manual `5895687` NO-PASS (B1), key objection reach and both brief carries on what was judged rather than on plan-item identity: a plan rejection reaches every acceptance naming an item revision, in any item or plan, with the same prose and fixed fields; a transformation review's or conformance's adverse judgment reaches the same changed-unit content under an item revision with the same prose and contract (and, as before, under the same item at any revision); the carries select by the same keys; that Review's N1-N3 and N6 fixed; the model extended first | Architecture Manual (pending): §0.3 R14, §5.10, §13.4, §16.5, §31.3, §31.6, §32.2; `qualification/ssds80/` diagnostic model |
| SD-34 | After the Manual `913db8f` NO-PASS (B1), a transformation review's or conformance adverse judgment reaches every transformation with the same changed-unit content, under any item, revision or plan; the plan-acceptance and re-review carries select by the plan subject, removed items included; that Review's N1, N2 and N4-N6 fixed; the model extended first; then a different-family confirmation Review. Partly reverses SD-33's review key | Architecture Manual (pending): §0.3 R14, §5.10, §16.5, §31.3, §31.6, §32.2; `qualification/ssds80/` diagnostic model |
| SD-35 | After the different-family Manual `d94a293` NO-PASS (B1), a `GATE_DECISION` basis has `content` on the gated subject revision, `record` only on its required supporting premises (the required evidence the core cites and, for a D1/D2 revision, the revision-assessment record), and `identity` on every other displayed item, so the core stays exact and only relied-on support can go stale; the plan row stated as a conservative resolution policy (that Review's N1); the model extended first; then a confirmation Review | Architecture Manual (pending): §4.3, §5.10 (b), §13.4, §16.6, §31.3, §31.6; `qualification/ssds80/` diagnostic model |
| SD-36 | After the Manual `c4e8de7` NO-PASS (B1, the eighth round in the obligation-lifecycle family), withdraw R15: every obligation's discharge is the reviewed workplan §7.4 current-state predicate, with no latch; Admission step 8 is narrowed to evidence regression (a request is refused only if it makes another obligation's passing required evidence fail; a judgment the request makes non-current is not a regression); the drift re-dispatch this re-introduces (a later or absorbed change of an integrated item's outputs reopens that item's obligations) is accepted; then a confirmation Review. Reverses the item-31 author choice R15 except its step-8 narrowing | Architecture Manual (pending): §0.3, §8.3 step 8, §10.2-§10.4, §13.7, §15.5, §22.3, §31.3, §31.4, §32.3; `qualification/ssds80/` diagnostic model |
| SD-37 | After the Manual `f185036` NO-PASS (B1), an integrated item obligation that is no longer discharged is re-dispatched only when a later admitted or absorbed change has moved the output content of one of its integrated enactments; otherwise it waits on `REVALIDATE` of its review (and the other routes of its failing terms); event-keyed judgment obligations get a current-state end (that Review's option 1: `REVIEW(X)` and conformance only before integration, `SPEC_REVIEW(spec, r)` while the specification is at `r`, `JOINT_INVARIANT(i, k)` and the other event-keyed reviews until a later change in the same scope derives its own), an obligation with a standing adverse answer (`REFUSED`) staying derived; `subject(o)` is the union of the subjects changed by every integrated enactment of `o` (option 3); then a confirmation Review. Narrows SD-36's accepted drift to output changes | Architecture Manual (pending): §4.1, §9.2, §10.2-§10.4, §13.7, §31.4, §32.3 |
| SD-38 | After the Manual `8f4e75d` NO-PASS (B1), an adverse revalidation or re-attestation of an integrated item is a §13.7 NO-PASS iteration (the workplan's rule); one key per item obligation, `out(o)` (the outputs of its integrated enactments), with "moved" a state condition; after integration only the latest enactment's review is relied on, a re-dispatched enactment's review covering all of `out(o)`; the same rules for investigator obligations; one route for a plain overtake; the `JOINT_INVARIANT` review's minimum limited to the units of `Δ(X)` inside the invariant's scope; the model first; then a confirmation Review | Architecture Manual (pending): §4.1, §4.3, §10.2-§10.4, §13.7, §22.3, §31.3-§31.4, §32.3; `qualification/ssds80/` diagnostic model |
| SD-39 | After the Manual `093164f` NO-PASS (B1), §10.4 owns one route statement per item-obligation state and every other section points to it; the `REFUSED` decision trigger is limited to post-integration event-keyed kinds without a mechanical iteration (`JOINT_INVARIANT`, `SPEC_REVIEW`, high-consequence review), an adverse item-level review iterates the parts its findings name, and §15.5 gains a row for decisions with no report; a joint-invariant or high-consequence review references the task result by `identity`; the post-integration key applies only after an obligation's first integration (a findings-only investigation's reviewed result counting as that integration), earlier obligations keeping their routes; a fence and budget exhaustion take precedence over drift; the NO-PASS iteration is keyed on the state of a standing adverse review or an incomplete re-attestation; the routing model first derives routes from every section's triggers; then a confirmation Review | Architecture Manual (pending): §4.1, §4.3, §10.2-§10.4, §11.5, §13.7, §15.5, §22.3, §31.3-§31.4; `qualification/ssds80/` diagnostic model |
| SD-40 | After the Manual `eb86a71` NO-PASS (B1), after an item obligation's first integration no `REVALIDATE` is derived for its review or task result: every reopened integrated item obligation is re-dispatched within budget, otherwise `COORDINATE(plan)`, a pending candidate of it keeping its own ordinary routes; a kept fence's route ends once its decision is answered, re-application being drift and withdrawal an `AMEND`; an adverse item-level review is a standing adverse review of each part whose outputs its findings name, findings naming no part going to `COORDINATE(plan)`; the routing model is extended first (amendments, pending re-dispatched candidates, answered decisions, a partition), with each section's trigger written from its own text; then a confirmation Review. Reverses SD-37's and SD-38's post-integration waiting routes, accepting the read-only re-dispatch churn | Architecture Manual (pending): §4.1, §8.3, §10.2-§10.4, §11.5, §13.7, §15.5, §22.3, §31.3-§31.4, §32.3; `qualification/ssds80/` diagnostic model |
| SD-41 | After the Manual `b365947` NO-PASS (B1, B2), a bounded stop for the obligation-routing family: §10.4's route list is accepted as it stands, and B1's residual (identity under R2, answered decisions that change nothing, a carrier for unattributed item-level findings, the end of a pending candidate) is disclosed as named G2 reopen triggers; the routing model's description is corrected to what it checks (N1); a transformation review's and conformance judgment's veto reaches every review or conformance judgment whose output `content` entries name each of the vetoed transformation's changed units at the same content (B2 option 1), the model extended first; then a different-family confirmation Review | Architecture Manual (pending): §5.10 (a)-(b), §31.3, §31.5, §32.3; `qualification/ssds80/` diagnostic model |
| SD-42 | After the different-family Manual `085c979` NO-PASS (SC-1, B1), a transformation review's or conformance judgment's **judged scope** `J` is the post-state content of a first enactment's change, or for a re-dispatched enactment of an item obligation `o`, of `out(o)` together with its change; an adverse judgment's reach is every passing judgment of the kind whose `J` contains its `J` at the same content, when its `J` is nonempty, and its own target only when its `J` is empty; review and conformance independence is measured over the authors of the content in `J`; the model first; then a different-family confirmation Review. Disposes SC-1 and partly reverses SD-41's review-reach wording | Architecture Manual (pending): §4.3, §5.10 (a)-(b), §8.3 step 3, §16.5, §31.3-§31.4; `qualification/ssds80/` diagnostic model |
| SD-43 | After the same-family Manual `ad7ece7` NO-PASS (B1, B2), the judged scope `J` of a transformation review or conformance judgment is one S0 fact fixed at its admission: the post-state content of `Δ(X) ∪ out(o)`, with `out(o)` read at that admission and empty before `o`'s first integration; §4.3's cross-reference names the entries carrying it by role; the §5.10 (b) table's independence column reads `J`; an out-of-scope NO-PASS on an integrated enactment other than the latest is a fifth named G2 reopen trigger under SD-41's bounded stop; that Review's N2-N3 fixed; the model first; then a GPT-family Review when available | Architecture Manual (pending): §0.3, §4.3, §5.10 (a)-(b), §29.3, §31.3-§31.5, §32.2-§32.3; `qualification/ssds80/` diagnostic model |
| SD-44 | After the same-family Manual `47b9f77` NO-PASS (B1, B2), a transformation's retained units are recorded once, at its issue, as `rid` is: every unit an integrated enactment changed for an item revision with the same prose and fixed fields (in any item or plan, §13.4) as the revision the transformation's task was issued for, so all judgments of one transformation share one `J` and an amendment, re-identification, copy or re-partition keeps the retained content; a joint-invariant, high-consequence or item-level review's independence is measured over the content its output entries name; the model first; then a GPT-family Review when available | Architecture Manual (pending): §4.3, §5.10 (a)-(b), `authors(x)`, §10.4, §16.5, §31.3-§31.4, §32.2; `qualification/ssds80/` diagnostic model |
| SD-45 | After the same-family Manual `e810508` NO-PASS (B1, B2), an integration request whose transformation's retained units are stale (an enactment for an item revision with the same prose and fixed fields integrated after that transformation's issue) is refused, the item taking a new iteration with fresh retained units, as for a stale `rid`; an item-level review's target is the partitioned item revision's integrated result and its output entries name the parts' latest integrated outputs, over which its independence is measured and its reviewer selected; that Review's N2, N3, N5 and N6 fixed (its N2: SD-44's "amendment" keeps retained content only for an amendment of fields other than the prose and fixed fields; an amendment of those starts a new key); the model first; then a GPT-family Review | Architecture Manual (pending): §4.3, §5.10 (a)-(b), §8.3 step 7, §10.4, §13.7, §16.5, §31-§32; `qualification/ssds80/` diagnostic model |
| SD-46 | After the GPT-family Manual `9431629` NO-PASS (B1), an item-level review's output entries are the content of each required part's `out(o)` at the item revision's integrated result (outputs retained by an empty or partial re-dispatch included, replaced content excluded, no other item's same-key outputs), and its independence is measured and its reviewer selected over that content; that Review's N2 fixed (one route for review targets, §4.3's `J` wording, the target of a joint-invariant or high-consequence review distinct from a transformation's own review); the model first, with item-level entries derived from integration histories; then a GPT-family Review | Architecture Manual (pending): §3.4, §4.3, §5.10 (a)-(b), `authors(x)`, §13.7, §31.3-§31.4; `qualification/ssds80/` diagnostic model |
| SD-47 | After 61 Manual Review rounds without convergence, consolidation and simplification instead of further additive repair (SSDP convergence doctrine: simplification before another additive repair; escalation changes the method, not the pass threshold): (A) one provenance rule for what every review and conformance judgment judges and for its independence, replacing the per-kind definitions; (B) the G1 Review judges the Manual at the architecture level (components and ownership, authority boundaries, invariants and their realizability, each §21 decision); a mechanism-level finding that leaves those intact enters a named residual register and is closed at G2 against an executable model, at the same zero-blocker bar, while one showing an invariant unrealizable or an architectural contradiction stays a G1 blocker; (C) mechanism detail moves out of the Manual into a non-authoritative mechanism catalogue carried to the G2 shadow workplan (not D4 specification, no D4 authorized). Supersedes SD-46's realization; SD-36 to SD-46's mechanism choices are carried in the catalogue as its current realization | Workplan design revision 24: §21 preamble, §25 criteria 2, 4, 11 and 13; Architecture Manual (pending): whole document; `orchestrator/docs/ssds-8.0-mechanism-catalogue.md` (new); `qualification/ssds80/` diagnostic model reclassified as catalogue evidence |
| SD-48 | After the GPT-family Manual `f044820` NO-PASS (B1), the owner exception is narrowed to the workplan's scope (§6.6, §6.8 step 3): only an authenticated human owner's disposition of a failing assessment, with the common-mode dependency recorded and shown; for every other judgment an author of the judged content is never independent, and where no eligible independent judge exists the obligation waits and human attention is derived; the full diagnostic `--mutations` run before the next freeze (that Review's N3); then a GPT-family G1 Review | Architecture Manual (pending): §0.3 R13, §5.10 (f)-(h), §6.8, §10.3, §32.2; catalogue register |
| SD-49 | After the GPT-family Manual `8c1f2f2` NO-PASS (B1), the liftability invariant is restated as liftable or waiting: in every state where a standing objection vetoes, either some admissible independent record of the four ending routes would end it there, or no eligible independent judge exists and the objection is shown waiting on that named missing judge with human attention derived; §10.3's readiness statement is reconciled through it; that Review's N1 (the status block's stale "unreviewed") fixed; then a GPT-family G1 Review | Architecture Manual (pending): §5.10 (h), §10.3, header status block |
| SD-50 | **G1 accepted.** The SSDS 8 Architecture Manual at `dddfedf72ed9711b8fcd46865b5c99eb50771ac5` (blob `b4077eb5879570b0aee56b068be8588beeaa5e9e`) and workplan design revision 24 (blob `11b1462b20dac578af5e3e14f9df616a1da424d0`) are accepted as the current SSDS 8 architecture and cycle contract, with the Manual §0.6 proposed defaults as proposed; criterion 12 is met. Not accepted by this decision: the mechanism catalogue (G2 input), any runtime or implementation claim, product scope beyond the deliverable (none marked). Bounded impact: the Manual becomes the statement of current SSDS 8 architecture in place of workplan §1.4, §2 and §5-§26, which stay the reviewed cycle record; Architecture 1.6.0 is superseded only for SSDS-governed scopes, of which there are none before G4; no subject changes governance mode; register RR-1 to RR-11 and every runtime check stay open. D4 stays NOT AUTHORIZED; the next work is the G2 shadow D3->D4 workplan (criteria 13-14) | Manual and workplan lifecycle state; workplan authority index; Phase C hand-offs; G2 shadow workplan (new) |
| SD-51 | G1 amendment A1 of the accepted Manual (from G2 Stage S question Q1): §5.10 (f)'s "No eligible judge" is defined per route and per state: a judge is eligible for a record in a state only when independent of that record's judged content, the record would act there (§5.2, §7.5) and its basis is admissible there; where no eligible judge exists for an obligation's answer or for any ending route of a standing objection, it waits on human attention; then a GPT-family review of the delta, and stakeholder acceptance of the amendment. Until accepted, the Manual text accepted at `dddfedf` (SD-50) governs | Architecture Manual §5.10 (f), (h), §10.3 (amendment candidate); G2 workplan §4.2, §4.6 |
| SD-52 | G1 amendment A2 of the accepted Manual (from G2 Stage S question Q2): an item obligation's identity is its item and the prose and fixed fields of its accepted revision, and that key governs: an R1 tightening and an amendment that only loosens a tightenable field keep the obligation (its `out(o)`, subjects and iteration count), the loosened item waiting for a new plan acceptance before it is issuable; only an amendment of the prose or fixed fields derives a new obligation. Folded into A1 for one delta review; until accepted, the `dddfedf` text governs | Architecture Manual §10.4 (amendment candidate); G2 workplan §4.2, §4.8 |
| SD-53 | **Amendments A1, A2 and A3 accepted.** The SSDS 8 Architecture Manual at `2a17a8305db5ed312dc453f9d86ccf5faee8ab74` (blob `e90c1a4db68e9410e81eefafdcfcff92b888c57b`) is accepted as the current SSDS 8 architecture in place of the `dddfedf` text (SD-50): A1 (per-route, per-state eligibility, SD-51), A2 (the identity key governs a loosening amendment, SD-52) and A3 (the §32.2 and §32.3 disclosures and triggers restored after the SD-47 condensation). Nothing else in the SD-50 acceptance changes. Review findings N1 and N2 are carried, with A4 (finding 913db8f N6, §5.10 (e) cross-item owner), into the next amendment batch; N3 is noted in the closure map. D4 stays NOT AUTHORIZED | Manual and workplan lifecycle state; G2 workplan §4.2, §4.6, §4.8, §4.10; closure map |
| SD-54 | G2 question Q3 (13d67be B1): one post-answer rule for an item route's `COORDINATE(plan)` decision. The decision is keyed on its condition, the item revision and the answer it follows (none at first); an `AMEND` that leaves the item unchanged makes the item wait, visibly, for that plan change to integrate, after which a condition that still holds derives a new decision naming the earlier answer; a kept-fence `DECLINE` resumes the item's own route (catalogue §15.5). The author reads the truncated remainder as the option presented: repeated persistence is caught by recurrence (§15.7) and escalates; model first, then revision 2 and its review. A mechanism decision inside Manual §10.3, §10.4 and §15.5; no Manual change | G2 workplan §4.2 (§10.2/§15.5 row), §4.11 (RR-5, RR-6), §4.13; `models/routing.py`, `models/cases_s3.py` |
| SD-55 | **Gate G2 authorized; amendments A4-A6 accepted.** Criterion 14 is met: the stakeholder authorizes the SSDS 8 shadow implementation, Stage D (Phases D-H), shadow only, under the G2 shadow D3->D4 workplan revision 3 (candidate `afd3be2640b6a6e33a3d744efd76d324c6e5931a`, blob `f7ba1940a72bbb3724b95295568b40c0757f27cb`, criterion-13 Review PASS) with the post-review corrections at `cb468ecad19ba41715527b4de42d90262e02cf87`. Manual amendments A4 (the owner where a reach crosses items or plans, §5.10 (e)), A5 (waiting with qualified independent people present, §32.2) and A6 (runner-attribute costs, §17.5; two reopen triggers, §32.3) are accepted with the same corrections (A6's narrowed cost sentence, A4's §5.10 (c) locator). The recurrence policy is accepted as proposed: once a coordination condition has persisted through 3 answers that left the item unchanged, the chain's next decisions are held for human attention and only an authenticated human's answer counts. Bounded by G2 workplan §2 and §5: no SSDS authority over any subject, every subject `LEGACY(p)` or `UNGOVERNED`, no cutover, the document-controlled 7.2.1 baseline governing; the shadow genesis human gate, every campaign (live trajectories and measurement spend) and the external repository pilot need their own later decisions; acceptance is G3 and native authority is G4 per subject | Manual, G2 workplan and architecture workplan lifecycle state; workplan authority index; lifecycle test |
| SD-56 | **The program is `ssds`; user data lives outside every repository.** (1) SC-D1 is resolved by renaming, not by a Core seam: SSDS is one program named `ssds`, one distribution, one import package and one command, replacing `sdp-orchestrator-core`, `sdp-orchestrator-ssds`, `sdp_orchestrator` and the `sdp` command, which is removed without alias. The Level 0 Core becomes `ssds.core`; its accepted behaviour for version-bound work (rendered prompts, source resolution, frozen profiles, persisted record schemas and the identifiers inside them) is unchanged (PC-001). This is a Core change by the stakeholder's decision: it supersedes G2 workplan §5.1 item 1's "no Core change" and limits §2 item 6 to behaviour; the Manual records it as amendment A7 (§26.3, §26.4, §21.5, §16 transports). (2) Ed25519 signatures use `cryptography`, the one added runtime dependency. (3) Everything SSDS writes for an operator (configuration, ledger repositories, witness stores, derived index, operator state) lives in one SSDS home outside every repository, by default `$HOME/.ssds`, overridable; the author reads "a place like $HOME/.ssdp" under the new program name. A project's ledger is by default a dedicated ledger repository in that home (Manual §21.5 option (ii)); the in-repository ref (option (i)) only when a genesis declares it. Program code and protocol references stay immutable package content. The genesis gate itself, and the human approval key, are still to be given at Phase D step 7. (4) The Phase D plan stays a companion file to the G2 workplan, which keeps its reviewed text apart from D4 placement. Shadow only, as SD-55 | Manual A7 (§16, §21.5, §26.2-§26.4); G2 workplan §2, §5.1, §8; Phase D plan |
| SD-57 | **`ssds` is a new program with no predecessor installation.** (1) The retired `sdp` program never ran, so `ssds` carries no compatibility, detection or migration for an earlier configuration, data location or name: it is written, documented and tested as a clean first release, ready for first-day use. Manual A7's sentence about reporting an old configuration file is withdrawn. (2) The data home is `$HOME/.ssds` (`$SSDS_HOME` overrides). (3) The shadow genesis approval key is a new Ed25519 key the stakeholder generates in their own terminal; its private half never leaves them, and its public half is the genesis trust root for human authentication (Manual §19.9). The approval of the genesis digest itself is still the stakeholder's, at Phase D step 7. (4) The authority-index cleanup (FFBAD17 N7) is authorized and done as repository hygiene. Shadow only, as SD-55 | Manual A7 (§26.3); G2 workplan §5.1 item 1; Phase D plan; workplan authority index |
| SD-58 | **SC-1 resolved: a bounding completeness judgment is checked on the content its run ran on.** (1) The Phase D Review of `0e49deb` (different family, NO-PASS) raised SERIOUS CHALLENGE SC-1: catalogue §6.5 and Manual §6.5 require a run's basis to be bounded by completeness judgments *current in the state of evaluation*, under which a genuine fix never makes a failure stale, against the accepted S5 §6 case `genuine_fix_is_stale`. The stakeholder adopts the author's recommendation: a bounding completeness judgment bounds a run for the content matched when it stands (acts, unsuperseded, `CLEAR`, held, independent, not vetoed), its membership digest and content entries are that content's, and each other premise holds in the state of evaluation (a cited record current, a machinery judgment's analyzer in the set; a validity or execution premise fails closed). Completeness is still read only positively, so `on⁺ ⇒ on⁻` and "losing completeness only narrows permissive matches" hold. The Manual records it as amendment A8 (§6.5, and the §5 monotonicity sentence); the catalogue's `bound(o, K)` and §5.6 edge 4, and the G2 register's §6.5 row, are amended; the Review's discriminators are kept as tests (genuine fix and revert; bounding judgment challenged; membership not the run's content's; a cited-record premise). (2) The Review's A7 finding B-B1 is corrected in the author's A7 text (§26.4 rows §3 and §6, and invariant 11). (3) The Review's implementation blockers A-B1 to A-B4 are repaired with tests, and its non-blocking N1-N3 handled (checkpoint wording, a fitness rule, a backup note). (4) One independent Review then judges the repaired Phase D candidate with A7 and A8 together. Shadow only, as SD-55 | Manual A8 (§6.5, §5), A7 (§26.4); mechanism catalogue §5.6, §6.5; G2 workplan §4.2 §6.5 row, §8 state row; Phase D plan |
| SD-59 | **The Phase D threat boundary for the SSDS home, and structural write containment.** (1) After four Phase D Reviews whose containment findings each moved to a new filesystem edge (symbolic links at files, inside Git, hard links, the home's own placement), the stakeholder directs structural fixes instead of further case-by-case repair: every replaced operator file is written by one atomic-publish writer (a fresh, exclusively created file renamed over the name, so no existing file object is ever written through); the home must lie outside every repository; the operator tree a ledger uses holds no symbolic link; a genesis creates its ledger repository afresh. (2) The **Phase D threat boundary**: the SSDS home is the operator's private state, trusted as the operator's own account is. Phase D guarantees, statically and before any effect, the four rules of (1), the ledger-id grammar and path containment; it defends against misconfiguration and accidental aliasing, not against an adversary. Outside Phase D, for the Phase H security and fault qualification (Manual §24-§25, §31): an actor with write access to the home or the operator's account; concurrent replacement of paths between a check and a write; mount and bind aliases; hostile global Git configuration, templates or hooks; filesystems that defeat these primitives; and a coherently rewritten private cache (Review 0e49deb N1). Phase D Reviews judge the in-scope guarantees and report out-of-scope cases as Phase H items, not Phase D blockers. (3) The boundary does not narrow currentness: qualification (§23) holds within the declared witness fault model, and the d8bdfd3 Review's A-B9 is fixed at the qualifier. Shadow only, as SD-55 | Phase D plan §2, §9; Admission and ledger write owners |
| SD-60 | **Manual amendments A7 and A8 accepted.** The stakeholder accepts A7 (one program `ssds`, Level 0 Core as `ssds.core` with its behaviour unchanged, one SSDS home for operator data outside every repository; §0.5, §16.10, §21.5, §26.2-§26.4; SD-56, SD-57, with the §26.4 rows corrected after finding B-B1) and A8 (a completeness judgment bounding a run's basis is checked on the content that run ran on, its other premises in the state of evaluation; §6.5 and the §5 monotonicity sentence; SD-58) as written by the author and confirmed by the independent Phase D Reviews from `517af45` to `39fe39b`, on Manual blob `6226f323365966bbcf653545f3a35b1fd7d6e060`. No decision changes beyond SD-56 to SD-58. Shadow only, as SD-55 | Manual lifecycle state; G2 workplan; Phase D and Phase E plans |
| SD-61 | **SC-E1 resolved by Manual amendment A9: `ssds.unclassified` is mandatory.** Genesis declares the reserved leaf `ssds.unclassified` (the empty prefix, the outermost owner of every governed byte no other top-level unit contains), so the uncovered region is empty and every change is in the effect-keyed write set (§1.2) that `BOUNDARY.write_scope`, Admission's proof and derived impact read; a genesis without it is refused, and no admitted structure change removes it (§1.8, §1.9). The admitted shadow ledger `ssdp-shadow`, whose genesis predates A9, is to be replaced by a new shadow genesis under it, approved by the stakeholder's signature as at Phase D step 7; Phase E reading E33's interim path check stays only for a ledger whose genesis predates A9 and is retired with the old shadow ledger. A9 takes effect on acceptance after its independent Review (the Phase E Review, different family, which the stakeholder authorized). Shadow only, as SD-55 | Architecture Manual §1.8, §1.9 (amendment A9); Phase E plan §7 and reading E33; genesis validation |
| SD-62 | **Manual amendment A9 accepted.** The stakeholder accepts A9 (SD-61: genesis declares `ssds.unclassified` with the empty prefix and no structure change removes it; §1.8, §1.9) as written by the author and passed by the different-family Phase E Review of `09f3505`, on Manual blob `25122b5e2bf0f5c7755afe0cc32161aa5a6215c4`; only the Manual's lifecycle header and status lines change to record it. SC-E1 is closed. The repaired Phase E candidate is to be re-Reviewed (different family). The new shadow genesis under A9 remains a separate human gate. Shadow only, as SD-55 | Manual lifecycle state; Phase E plan §7; G2 workplan |
| SD-63 | **SSDP 8.0 Amendment 1 re-derived after Phase E.** The amendment is not folded into the archived 8.0 workplan or into any Phase E artifact. After Phase E passes, a separate session re-derives its items A, B, D and E as a proposed SSDS 8 Manual amendment against the accepted Manual under SSDP 7.2.1. The proposal is subject to a different-family Review and the stakeholder's acceptance, like A9. Its item C goes as a proposal to the PEM schema owner in the protocol repository. The SSDS PEM lineage reconciliation the handoff names (the PEM still names the protocol project) is a prerequisite of any D4 work for its item B. The repaired Phase E candidate is re-Reviewed (different family) once the lifecycle enumeration of the retained condition passes. Shadow only, as SD-55 | Phase E plan §7; G2 workplan; a later amendment proposal |
| SD-64 | **Phase F questions settled; A10 direction.** Q-F1: the difference study is (a) a record-independent counterfactual evaluation of each observed integration by the real Admission owners outside the ledger, plus (b) the absorption consequences, with vacuous checks and the population disclosed; (c) the record-dependent comparison goes into the campaign plan. Q-F2: the new shadow genesis `ssdp-shadow-2` observes `ssds-8.0-graph-native-architecture` through a checked `--observed-ref` option (no Core configuration change); no issue or runner keys are declared now; the old `ssdp-shadow` is retired by a retirement statement once Phase F step 7 can produce one. Q-F3: the new operator trees live inside the SSDS home (runner workspaces under `runs/`, outside every ledger operator tree, with their own containment check), and runner processes are confined by `bwrap` (an approved runtime dependency of the runner path). A10: the proposal is integrated; its different-family Review is approved; its eleven open decisions take the author's and session's recommendations (proposal §9). Nothing beyond shadow is authorized; A10 is not accepted by this item | Phase F plan §7; the A10 proposal and its Review |
| SD-65 | **A10 revision 1 re-Reviewed; its changes accepted as the proposal's direction.** The different-family re-Review of A10 revision 1 (`97e5d6bc`) is approved. Its three changes to SD-64 stand as the proposal's direction: `memory.terms` changes are R2; memory-unavailable uncertainty needs independent or human acceptance; no accepted PEM publication exists in the shadow until a `LEGACY_ACCEPTANCE` of the PEM is imported. A10 itself is not accepted by this item | the A10 proposal and its re-Review |
| SD-66 | **Manual amendment A10 accepted.** The stakeholder accepts A10, revision 2 (project memory: proposed §16.11 and its pointer and consequence edits), as written by the author and passed by the different-family re-Review of candidate `3a7a43d6` (record `MANUAL-REVIEW-SSDS-8.0-3A7A43D-A10-DIFFERENT-FAMILY-PASS.md`), on proposal blob `3de6a9a219f5265a168223295acf95b301b17bbc` against Manual blob `fe43f04f5a698688727f7473a7c2e4d5345ae911`. It is applied to the Manual word for word, with lifecycle header lines, as A9 was. Its stated costs (§32.2: a refused judgment or decision redone by a new task once a human accepts the memory uncertainty; reconciliation across a loss boundary) are accepted with it. Its register entries A10-R1 to A10-R4 stay qualification obligations. D4 for A10 follows Phase F (SD-64 decision 8), after the SSDS PEM lineage reconciliation (SD-64 decision 9); item C goes to the protocol repository's PEM schema owner (SD-64 decision 10). Shadow only, as SD-55 | Architecture Manual §16.11 and A10's edits; the A10 proposal; later PEM work |
| SD-67 | **Q-F4: `TASK_RESULT` outcomes corrected in schema 1.** Ledger schema 1's `TASK_RESULT` enumeration (`COMPLETE INCOMPLETE PARTIAL`) is a transcription defect against catalogue §3.4 ("the task's allowed outcomes (§12.3)"). It is corrected in place to the §12.3 outcomes, with `INCOMPLETE` kept: no ledger holds a `TASK_RESULT` yet, so no admitted record changes meaning, and no `SCHEMA_MIGRATION` is needed. `INCOMPLETE`, which catalogue §13.7 routes but no §12.3 template permits, goes to Stage S, and no role permits it until then | ledger schema 1; Phase F plan §7 Q-F4 |
| SD-68 | **Q-F5: reason codes for checks the catalogue left without one.** Stage S adds one code per check to catalogue §8.4: for step 5, challenge-tier targets strictly earlier and of permitted kinds, the counter-challenge rule, no `validity` entry on a record's own subject, and no equivalence relying on a consumer of its unit; for step 3, an acceptance of a subject revision other than the current one, or of a subject no longer effective. Admission refuses them under those codes instead of failing closed | catalogue §8.4; Phase F plan §7 Q-F5 and §3.1 |
| SD-69 | **Q-F6 and Q-F7: schema 1's structural gaps and `ssdp-shadow-2`'s reserved leaves.**<br>**(i) and (iii) corrected in place.** Ledger schema 1's `INTAKE_DISPOSITION` and `INTAKE_CLASSIFICATION` targets and outcomes, and its record `frame` field, are transcription defects against catalogue §3.4, §4, §8.3 step 2 and §18.3. They are corrected in place, with no `SCHEMA_MIGRATION`, since no ledger holds such a record:<br>- a `delta` target and `identity` basis type (`{absorption, key}`) beside `content_ref`, with `units` dropped from the intake kinds' targets;<br>- the §18.3 outcomes, and `paths` on a `QUARANTINE`;<br>- `frame` gaining optional `base`, `candidate`, `adopts` and `rebases`, present together.<br>The canonical element form of `A` goes to Stage S.<br>**(ii) to Stage S.** The record that expresses the old domain owner's release goes to Stage S, evaluable outside the frame; such changes fail closed meanwhile.<br>**Q-F7.** `ssdp-shadow-2` is kept for Phase F step 10's observe-only operation. Its missing `ssds.manifest` and `ssds.policy` declarations are repaired in place by an R2 `ABSORB` adoption once Q-F6 (i) is built, with no new genesis. The genesis check now requires all three reserved leaves. Shadow only, as SD-55 | ledger schema 1; Phase F plan §7 Q-F6 and Q-F7, readings F16 and F18 |
| SD-70 | **Q-F8 and Q-F9: the classification target and A10's step 7 clauses in Phase F.**<br>**Q-F8 (a).** `INTAKE_CLASSIFICATION`'s target is corrected in place to catalogue §3.4's: an observed path set (`{paths}`) or a quarantined delta, with no `SCHEMA_MIGRATION`, since no ledger holds such a record. `INTAKE_DISPOSITION` keeps SD-69's `delta` or `content_ref`. Classification stays unadmitted until Phase G.<br>**Q-F9 (a).** When Phase F step 6 lifts the acceptance gate, two kinds of request stay `SCHEMA_UNSUPPORTED` until A10's D4 (SD-66): a request carrying a `TASK_RESULT`, and a request whose acceptance depends on a task result's conformance (an integrating request, or a claimed discharge reading conformance). Records-only judgments, decisions and reports that read no conformance may be accepted. The Phase F exit discloses A10's step 7 clauses (§16.11 (f), (g)) and §16.11 (c)'s occasion templates as unbuilt. Shadow only, as SD-55 | ledger schema 1; Phase F plan §7 Q-F8 and Q-F9, step 6 |
| SD-71 | **Q-F10: Phase F steps 5e and 5f deferred.** Steps 5e (the rebase of Q-F6 (iii)) and 5f (step 8's no collateral regression) judge only integrating requests, which SD-70 keeps `SCHEMA_UNSUPPORTED` until A10's D4. They are deferred to the phase that lifts that gate for integrations. Their fail-closed rules stay: a rebase frame is `REF_TRANSFORMATION`, and no integration is accepted. The Phase F exit discloses both as unbuilt. Phase F proceeds to step 6 (commit, publication, fencing). Shadow only, as SD-55 | Phase F plan §3.2, §6, §7 Q-F10 |
| SD-72 | **Q-F11: SD-71's complement for adoptions.** SD-71 deferred step 8 on the premise that it judges only integrating requests; catalogue §8.3 step 8 also concerns structural changes, and a records-only `ABSORB` adoption changes `Σ`. Until step 8 is built, an adoption is `SCHEMA_UNSUPPORTED` while any admitted realization's execution basis or reading reads a unit in the adoption's effect-keyed write set (Phase F reading F42). The rule is vacuous for `ssdp-shadow-2`, which holds no realization, so step 10's repair proceeds. Shadow only, as SD-55 | Phase F plan §3.3 (6c), reading F42, §7 Q-F11 |
| SD-73 | **Q-F12: Phase F step 6f deferred.** Step 6f (fences, settlement, the fence-attention obligation, the kept-fence route and `NOT_SETTLED`) arises only from an integration's publication effect; a records-only admission is never fenced, and SD-70 and SD-71 accept no integration in Phase F. It is deferred to the phase that lifts SD-70's gate for integrations, with 6g's publisher side and steps 5e and 5f. Its discriminators (362af9f N6, 61cd09b N6, 730490d N2's fence form, the five S3 kept-fence cases and `NOT_SETTLED`) are reported unexecuted at the Phase F exit. Step 6 closes with 6a-6e; Phase F proceeds to step 7 (loss and recovery). Shadow only, as SD-55 | Phase F plan §3.3, §6, §7 Q-F12 |
| SD-74 | **Q-F13: `ssdp-shadow`'s retirement and its successor.** (a): `ssdp-shadow` is retired by a non-breach `LINEAGE_RETIREMENT` naming `ssdp-shadow-2` as its successor for discovery only (its ledger id and genesis entry digest), with no binding, no claim of equal state and nothing carried over (Phase F reading F44). The stakeholder signs one approval, the retirement record, through `orchestrator/scripts/retire_shadow.py`; Admission's host key signs the published retirement statement (F45). F44 goes to the Manual clarification batch. With it, from review 749b37d N3: any registered human may approve a retirement, as for `KEY_LIFECYCLE`; whether a later ledger names the deciding role goes to the same batch, with no change in Phase F. Shadow only, as SD-55 | Phase F plan F44, F45, §7 Q-F13; SD-64 |
| SD-75 | **Q-F14: the ledger's ref restore and §5.7's recovery under `INTEGRITY_HALT`.** (a): an explicit handoff. Phase F discloses both as unbuilt at its exit. The G2 workplan's Phase H row is widened to build the Ledger Store's ref restore (Phase F reading F47: "replica restore", with its named extension of fitness B1's single Git-writing exception) and §5.7's recovery under `INTEGRITY_HALT` (F50), before Phase H's fault harnesses exercise them. Until then Admission appends nothing under `INTEGRITY_HALT`, and a restore is an operator action outside SSDS | G2 workplan §5.2 Phase H row; Phase F plan F47, F50, §6, §7 Q-F14 |
| SD-76 | **Q-F16: §24.2's replacement lineage.** (a): an extension of SD-75. §24.2's replacement lineage is handed to Phase H with its privacy harnesses: the re-encoding with sensitive fields replaced, the commit identity mapping, the private pseudonym mapping, and `LINEAGE_MIGRATION`'s qualification that the replacement derives the same state up to renaming. The G2 workplan's Phase H row is widened. Phase F keeps `LINEAGE_MIGRATION`'s field checks and refuses it meanwhile, and builds §24.2's rotation-branch `REDACTION_NOTICE` (step 7g) | G2 workplan §5.2 Phase H row; Phase F plan F64, §1, §6, §7 Q-F16 |
| SD-77 | **Q-F17: the system contract id.** (a): an in-place schema-1 correction, as SD-69's. `binding.item` also admits `{system: <obligation kind>, version: <system version>}`. A system-kind task's envelope carries that id as its `contract_revision`, and each record bound to it copies it into `binding.item`. The contract it names is that kind's entry in that system version's table (catalogue §13.6), under the ruleset in force at the envelope's `issued_at_position`, so that `REVALIDATE`'s and `REQUALIFY`'s "the contract of the original record's task" resolves deterministically. No ledger holds a record bound to a system task, so nothing admitted changes. Shadow only, as SD-55 | ledger schema 1; Phase F plan F66, step 8b, §7 Q-F17 |
| SD-78 | **Q-F18: mechanical adoption of governance-neutral deltas.** (a): `intake.neutral_auto` is deferred to Phase G, which builds intake. It stays off and unbuilt, and the Phase F exit discloses it | Phase F plan 4c-iv, 8g, §6, §7 Q-F18 |
| SD-79 | **Q-F19: template parameters on `CHECK_EXECUTION`.** (a): deferred with SD-70 to A10's D4, disclosed at the Phase F exit. `CHECK_EXECUTION` stays off the allowlist | Phase F plan §3.6, §7 Q-F19 |
| SD-80 | **Q-F20: the read-observation flag of Phase F's runner class.** (b): the class declares the flag true by hermetic confinement. Every bound path outside the workspace is a declared environment component recorded as an execution attribute, every other outside read is denied, `/proc` and `/sys` are not mounted, and what `/dev` exposes, with any host or hardware fact the execution can read, is declared and recorded; entropy the runner does not supply (`/dev/urandom`) remains §6.5's disclosed unrecorded variation. The wording ("observes" read as "admits no unrecorded outside read") goes to the Manual clarification batch | Phase F plan F113, 9f-ii, §7 Q-F20 |
| SD-81 | **Q-F21: the numeric oracles' semantics.** (a): the plan's items 1-8 for `ABS_TOL`, `REL_TOL`, `ULP_TOL`, `RANGE` and `MONOTONE`, a numerical contract of the evidence layer, as Q-F21 states them | Phase F plan 9b, F86, §7 Q-F21 |
| SD-82 | **Q-F22: who records that a referenced artifact is unavailable.** (a): in Phase F, `AVAILABILITY` is accepted from a human, and from a designated runner that finds a referenced artifact missing while materializing or executing, under its machinery binding. A periodic binding-health check of `REPO`, `HOME` and `RUNNER` references is deferred to Phase G, disclosed. §3.4's "produced by machinery" header and the human producer go to the Manual clarification batch | Phase F plan F92, F103, §7 Q-F22 |
| SD-83 | **Q-F23: an evidence-requiring claim with no specification.** (a): the catalogue's model: obligations arise only from `EVIDENCES` relations; the `EVIDENCE` lint finding makes the gap visible, planning closes it, and the exit discloses it | Phase F plan F87, §7 Q-F23 |
| SD-84 | **Q-F24 (a SERIOUS CHALLENGE): a discriminating reading's mechanical minimum.** (a): the Manual's §4.3 principle governs: `record` on the passing observation `p`, `content` on the passing reading and the claim content read, `identity` on the failing observation `q`, on `a⁻` and on `a⁻`'s reading. The catalogue's §4.3 row goes to the Manual clarification batch | Phase F plan F109, §7 Q-F24 |
| SD-85 | **Q-F25: a realization's claim entry and equivalence.** (a): the implicit claim entry keeps class `EXACT` (a target change "triggers an assessment-review obligation", §17.4), and the Stage S model's ef8445a X3 is corrected from P to F | Phase F plan F91, §7 Q-F25 |
| SD-86 | **Q-F26: the sandbox's package lost a security fix.** (a): proceed under F113's design rule (an allowlisted root on bwrap's own tmpfs, no mount destination beneath untrusted content, nothing mounted under `/work`), record the `bubblewrap` package version as an execution attribute, and disclose it. Real-runner execution on the real ledger waits for a campaign (F8) | Phase F plan F113, §7 Q-F26 |

**52. The `ssds` program, the shadow ledger location and the Phase D questions (2026-10-19).** Phase D step 1 (commit `9aec7feb`) raised SERIOUS CHALLENGE SC-D1 (Manual §26.3 adds an `sdp ssds` command group under the `sdp` root, but Core has no seam for extension commands and the G2 workplan forbids a Core change) and asked three further questions (Phase D plan §7): the signing library, the shadow genesis gate, and the plan's placement. The stakeholder answered: "1. Rebuild the command under the new name ssds, since sdp naming is already way deprecated. Restructure the orchestractor and program under the new ssds package name and its standards. 2. Accept it. 3. What do I do here? 4. Go with your recommendation." The author explained the genesis gate and asked how far the rename goes, what happens to the `sdp` command and where the shadow ledger lives. The stakeholder chose "Whole orchestrator (Recommended)" (one distribution, import package and command named `ssds`; today's Core moves to `ssds.core` with its behaviour unchanged, and the SSDS components sit beside it) and "Remove it (Recommended)" (only `ssds` exists), and on the ledger answered: "Is this where SSDS tracks each project that are managed under the system? If so, then it should be place at a custom place by default and never be mixed into the SSDS repository because it is user data. Consider putting everything that will be treated as writtable data and configurations into a place like $HOME/.ssdp by default, as that is how a program usually separates immutable program codes and references from user data and configurations."

**53. A first-day program, the approval key and the index cleanup (2026-10-19).** The author reported SD-56 and three open points: its reading of the data home as `~/.ssds` under the new program name, the proposal that the genesis approval key be a new Ed25519 key the stakeholder generates in their own terminal (only its public half shared), and the unanswered authority-index cleanup (FFBAD17 N7). The stakeholder answered: "This will be the first time the program is used (old program never ran) so don't have to worry about old config or data migration. Make this ssds program clean and first-day ready. Do the cleanup, and let me know when phase D step 7 requires me. Go with your suggestion."

**54. The Phase D Review's SERIOUS CHALLENGE and its repairs (2026-10-20).** The Phase D Review of `0e49deb` returned NO-PASS on the implementation and on A7, with SERIOUS CHALLENGE SC-1, four implementation blockers (A-B1 to A-B4) and one A7 blocker (B-B1). The author offered to repair the implementation blockers first; the stakeholder chose the reply "Yes, repair A-B1 to A-B4 now, with tests. Hold SC-1 and B-B1 for the decisions they need." After the repairs the stakeholder asked "What are the recommendations?" The author recommended: for SC-1, making its reading of the bounding rule binding as Manual amendment A8 (a bounding completeness judgment checked on the content its run ran on, its other premises in the state of evaluation), not the literal rule, under which a genuine fix never makes a failure stale; for B-B1, correcting the two §26.4 rows to the one-program arrangement of SD-56; one Review of the repaired candidate with A7 and A8; and, at once, the Review's non-blocking items N1-N3. The stakeholder answered: "Proceed with your recommendation."

**55. Converging the Phase D containment findings (2026-10-20).** The Phase D Review of `d8bdfd3` returned NO-PASS with three new blockers (hard-linked operator outputs overwrite product files; an observed newer checkpoint treated as a provisional successor; an SSDS home inside a product repository accepted), the fourth Review in a row whose containment findings moved to a new filesystem edge. The author proposed stepping back from case-by-case repair: one atomic-publish writer for operator files, the home outside every repository, the qualification fix, and a recorded Phase D threat boundary for the SSDS home, with hostile local-filesystem cases left to Phase H. The stakeholder chose the reply "Do the structural fixes (one atomic-publish writer, home outside any repository, the qualification fix) and record the Phase D threat boundary for the SSDS home as you proposed, then ask me before another Review." SD-59 records the boundary as proposed.

**56. Phase D passed; amendments A7 and A8 accepted (2026-10-21).** The Phase D Review of `39fe39b` (different family, `qualification/ssds80/PHASE-D-IMPLEMENTATION-REVIEW-SSDS-8.0-39FE39B-DIFFERENT-FAMILY-PASS.md`) passed Phase D's implementation and exit within SD-59 and confirmed A7 and A8, as the Reviews of `517af45`, `137b763`, `d8bdfd3`, `b341109` and `df911c0` had, the Manual blob unchanged since `517af45`. The stakeholder said: "Right. Continue according to the workplan." The author recorded the Phase D closeout, opened the Phase E plan, did its first step and asked whether the stakeholder accepts A7 and A8, whose acceptance the Reviews left to them. The stakeholder answered: "Push them, accept A7 and A8, and continue with step 2".


**57. SERIOUS CHALLENGE SC-E1: every governed byte has an owner (2026-10-22).** The step 4 review of Phase E raised SC-E1: with `ssds.unclassified` optional at genesis (Manual §1.8), a change to content no unit owns is in no effect-keyed write set (§1.2), so `BOUNDARY.write_scope` cannot see it although §12.3 limits an implementer to its write scope. The author offered (a) making `ssds.unclassified` mandatory at genesis or (b) a path-level write-scope check, and when asked "What are your recommendations for the challenge question?" recommended (a): it closes the gap at the write set's one owner, which Admission's proof, diff mapping and derived impact also read, instead of adding a second notion of what a change wrote to one consumer; the shadow ledger, whose genesis declares no such unit, to be re-genesised under the amended rule with the stakeholder's signature, and reading E33's interim check retired then. The stakeholder answered: "Go with (a). You have my permission to spawn codex subagent for review. proceed."

**58. Amendment A9 accepted; a re-Review of the repaired Phase E (2026-10-22).** The different-family Phase E Review of `09f3505` (`qualification/ssds80/PHASE-E-IMPLEMENTATION-REVIEW-SSDS-8.0-09F3505-DIFFERENT-FAMILY-NO-PASS.md`) passed amendment A9 as a D3 change and as realized at genesis, and returned NO-PASS on Phase E's implementation with six blockers, which the author repaired with tests failing on `09f3505`. The author asked whether the stakeholder accepts A9 and whether to re-Review the repaired candidate. The stakeholder answered: "Accept and re-review."

**59. The SSDP 8.0 Amendment 1 handoff; a re-Review of the E-R1 repair (2026-10-23).** The stakeholder offered a handoff for folding "SSDP 8.0 Amendment 1 (deterministic PEM retrieval and consolidation)" into the current workplan (`~/SSDP-8.0-AMENDMENT-1-HANDOFF-TO-CLAUDE-CODE.md`, outside the repository). The author reported three things. First, the amendment's target, `SSDP-8.0-DETERMINISTIC-CONTROL-PLANE-AND-MANDATORY-ORCHESTRATOR-CONSOLIDATED.md` under SSDP 6.6.0, was archived byte-identically (sha256 `beb7936b…`) on 2026-10-01 by `513da27c` without its losslessness check, and the SSDS 8 graph-native architecture replaced it. Second, the amendment is written against that design's envelopes, reducer and section numbering, while the accepted Manual already has its own PEM predicate and injection (§16.3), so the amendment's own reopen triggers call for re-derivation, not a fold. Third, adding it would be a new Manual amendment and does not belong in Phase E. The author offered (a) re-deriving items A, B, D and E as a proposed Manual amendment against the SSDS 8 Manual under SSDP 7.2.1 after Phase E passes, in a separate session, with item C proposed to the protocol repository's PEM schema owner; (b) recording it as a pending input now; or (c) leaving it with its archived target. The author also asked whether to run a different-family re-Review of the repaired E-R1 candidate once the lifecycle enumeration passes. The stakeholder answered: "Go with (a), and yes to Codex re-review after enumeration."

**60. Phase F's open questions and amendment A10's open decisions (2026-10-24).** The author's Phase F plan (`workplans/active/SSDS-8.0-G2-PHASE-F-PLAN.md`, revision 2) put three questions:
- **Q-F1:** what "computing decisions beside document control" compares;
- **Q-F2:** the new shadow genesis's parameters (observed ref, issue and runner keys, the old ledger);
- **Q-F3:** the operator trees and the runner sandbox.

**61. A10 revision 1 and its re-Review (2026-10-24).** The different-family Review of A10 revision 0 (`0368198`) returned NO-PASS with five G1 blockers. The SD-63 session repaired them in revision 1 (`97e5d6bc`, handoff `189cb33f`). The author reported three changes to the SD-64 picture:
- A10 decision 3 reverses: a `memory.terms` change is no longer a tightening and needs independent review (R2).
- A `PEM_UNAVAILABLE` answer counts only once accepted, by the work's independent review or by a human, which adds human-attention waits for memory uncertainty on results no independent review judges.
- The accepted PEM publication is the PEM subject's standing acceptance, so the shadow has none until a `LEGACY_ACCEPTANCE` of the PEM is imported.

The author asked whether to run the Codex re-Review of revision 1. The stakeholder answered: "Go ahead. Keep working and stop only on important uncertain decisions for me."

The SD-63 session's proposed amendment A10 listed eleven open decisions. When the stakeholder asked "Give me your recommendations.", the author recommended:
- **Q-F1:** (a) a record-independent counterfactual evaluation of each observed integration, with (b) the absorption consequences, the vacuous checks and the small, self-referential population disclosed, and (c) the record-dependent comparison carried into the campaign plan.
- **Q-F2 (i):** observe `ssds-8.0-graph-native-architecture` through a checked `--observed-ref` option, never rewritten, with ledger id `ssdp-shadow-2`.
- **Q-F2 (ii):** declare no issue or runner keys now.
- **Q-F2 (iii):** retire the old `ssdp-shadow` by a retirement statement.
- **Q-F3:** the operator trees inside the SSDS home with runner workspaces under `runs/`, confined by `bwrap`. A first recommendation of a root outside the home was withdrawn as contrary to Manual §26.3 (A7).
- **For A10:** integrate the proposal; run its different-family Review when the Codex budget allows; and adopt the session's recommendations on its eleven decisions:
  1. memory facts derived from repository content;
  2. the match occasion off by default;
  3. the `change_intent` and `memory` contract fields;
  4. the stricter reverse-impact rule kept;
  5. a stale HAS through the existing `INCOMPLETE` route;
  6. a candidate cap of 10;
  7. Review as a standalone proposal;
  8. implementation after Phase F;
  9. PEM lineage reconciled as its own task after acceptance;
  10. item C submitted after acceptance;
  11. the Review run approved.

The stakeholder answered: "Proceed with your recommendations."

**62. NB-3, A10's acceptance, Q-F4, Q-F5 and the new shadow genesis (2026-10-25).** The author reported:
- the different-family re-Review of A10 revision 2 passed;
- a same-family re-check found NB-3: a human was credited independent of content of unknown authorship without a `NON_AUTHORSHIP_ATTESTATION`, against Manual §5.10 (f). Its repair reverses about 50 Phase D-E test expectations.

The author recommended proceeding with NB-3, and asked for the stakeholder's approval of four things: A10's acceptance; Q-F4 (correct schema 1's `TASK_RESULT` outcomes in place, `INCOMPLETE` to Stage S); Q-F5 (Stage S adds codes for the checks without one); and the new shadow genesis's signature.

The stakeholder answered: "Continue with your recommendation. Give me the part that must require my approval." After the author listed those items: "I accept the decisions with your recommendations. Bring me the link for me to sign."

**63. Q-F6 and Q-F7 (2026-10-26).** After the author paused Phase F step 4c-ii (built at `2aadf331`, its same-family review a NO-PASS still to repair), the author put two questions:
- **Q-F6:** three structural acts that ledger schema 1 cannot express:
  - (i) naming the quarantined delta an `ABSORB` adopts;
  - (ii) the old domain owner's release of a kind or domain change;
  - (iii) a rebase frame's `(B', C', A')`.

  The recommendation was to correct (i) and (iii) in place as schema-1 transcription defects (no ledger holds such a record), as SD-67 did, and to send (ii) to Stage S.
- **Q-F7:** `ssdp-shadow-2`'s genesis declares `ssds.unclassified` but neither `ssds.manifest` nor `ssds.policy`, because the program's genesis check enforced only A9's refusal clause. The recommendation was to keep the ledger for step 10 and repair it in place by adoption once Q-F6 (i) is built.

The stakeholder answered: "I accept your recommendations for Q-F6 (correct schema 1 in place for (i) and (iii); (ii) to Stage S) and Q-F7 (keep ssdp-shadow-2 for step 10; repair it in place by adoption once Q-F6 (i) is built)."

**64. Q-F8 and Q-F9 (2026-10-26).** With Phase F step 5b-i closed, the author put two open questions:
- **Q-F8:** `INTAKE_CLASSIFICATION`'s target. SD-69's row gave both intake kinds `delta|content_ref`, while catalogue §3.4 gives classification "observed path set or quarantined delta". The recommendation was (a), a `paths` target or `delta`, as §3.4 says.
- **Q-F9:** A10's two step 7 clauses (§16.11 (f), (g)), whose D4 SD-66 placed after Phase F. The recommendation was (a): once step 6 lifts the acceptance gate, requests carrying a `TASK_RESULT` or depending on a task result's conformance stay `SCHEMA_UNSUPPORTED` until A10's D4.

The stakeholder answered: "I accept Q-F9 option (a): until A10's D4, requests carrying a TASK_RESULT or depending on a task result's conformance stay SCHEMA_UNSUPPORTED after step 6 lifts the gate. Also accept Q-F8 (a). Continue with 5b-ii."

**65. Q-F10 (2026-10-26).** With Phase F steps 5a-5d closed, the author put Q-F10: steps 5e and 5f judge only integrating requests, which SD-70 keeps unsupported until A10's D4, and step 8's comparison also needs step 9's runners. The recommendation was (a): defer both to the phase that lifts SD-70's gate for integrations, keep their fail-closed rules, disclose them at the exit, and proceed to step 6.

The stakeholder answered: "I accept Q-F10 (a): defer 5e and 5f to the phase that lifts SD-70's gate for integrations, keep both fail-closed rules, disclose them at the exit, and proceed to step 6 (commit, publication, fencing). Work autonomously and leave questions for the end."

**66. Q-F11 (2026-10-26).** Revision 19's survey found that SD-71's premise (steps 5e and 5f judge only integrating requests) misses step 8's structural-change clause, which reaches a records-only adoption. The author added a fail-closed rule (F42) and put it to the stakeholder; the recommendation was (a), to confirm it as SD-71's complement.

The stakeholder answered: "I confirm Q-F11 (a): F42's fail-closed rule (an adoption refused while any admitted realization reads a unit in its write set) is recorded as SD-71's complement. Continue with step 6b autonomously and leave questions for the end."

**67. Q-F12 (2026-10-26).** With Phase F steps 6a-6e closed, the author put Q-F12: step 6f's fences and settlement arise only from integrations, which SD-70 and SD-71 keep closed in Phase F, as with steps 5e and 5f. The recommendation was (a): defer 6f with them, report its discriminators unexecuted at the exit, and proceed to step 7.

The stakeholder answered: "I accept Q-F12 (a): defer 6f to the phase that lifts SD-70's gate for integrations, with 6g, 5e and 5f; report its discriminators unexecuted at the exit; close step 6 with 6a-6e and proceed to step 7 (loss and recovery). Work autonomously and leave questions for the end."


**68. Q-F13 and Q-F14 (2026-10-27).** With Phase F steps 7a-7d and 7e-i closed, the author put two open questions:
- **Q-F13:** how `ssdp-shadow`'s retirement names its successor. The recommendation was (a), a non-breach retirement naming `ssdp-shadow-2` for discovery only, with one approval by the stakeholder. With it, review 749b37d N3: whether a later ledger should name the role that decides a retirement. The recommendation was no change in Phase F, with the question going to the Manual clarification batch.
- **Q-F14:** who builds the ref restore (F47) and §5.7's recovery under `INTEGRITY_HALT`, since the G2 workplan's Phase H row covers harnesses only. The recommendation was (a), an explicit handoff widening Phase H's row.

The stakeholder answered: "I accept your recommendations. Proceed with it."


**69. Q-F16 (2026-10-27).** With Phase F steps 7f and 7g built, the author put Q-F16: where §24.2's replacement lineage is built, given that the G2 workplan places §24 in Phase F while the plan's §6 had put the re-encoding in Phase H without a decision. The recommendation was (a): hand it to Phase H's privacy harnesses as an extension of SD-75.

The stakeholder answered: "I accept Q-F16 (a): hand §24.2's replacement lineage and LINEAGE_MIGRATION's equal-state qualification to Phase H's privacy harnesses as an extension of SD-75. I've pushed. Continue with step 8 autonomously; leave questions for the end."


**70. Q-F17 and Q-F18 (2026-10-27).** With Phase F step 8a closed, the author put two open questions:
- **Q-F17:** the form of the system contract id, which the catalogue names but schema 1's `binding.item` cannot hold. The recommendation was (a), an in-place schema-1 correction admitting `{system, version}`.
- **Q-F18:** whether `intake.neutral_auto` is built in step 8g or deferred. The recommendation was (a), defer it to Phase G.

The stakeholder answered: "I accept Q-F17 (a): correct schema 1 in place so binding.item also admits {system, version}, the system version under the ruleset in force at issue. I accept Q-F18 (a): defer intake.neutral_auto to Phase G, off and disclosed. Continue step 8 autonomously; leave questions for the end."

**71. Q-F19 to Q-F26 (2026-10-27).** With Phase F step 9 closed, the author put eight open questions, each with a recommendation:
- **Q-F19:** template parameters on `CHECK_EXECUTION`; recommended (a), defer with SD-70 to A10's D4.
- **Q-F20:** the runner class's read-observation flag; recommended (b), true by hermetic confinement.
- **Q-F21:** the numeric oracles' semantics; recommended (a), the plan's items 1-8.
- **Q-F22:** who records that a referenced artifact is unavailable; recommended (a), a human and a designated runner in Phase F.
- **Q-F23:** an evidence-requiring claim with no specification; recommended (a), the catalogue's model with the lint finding and the disclosure.
- **Q-F24**, raised as a SERIOUS CHALLENGE: the catalogue's §4.3 row for a discriminating reading against the Manual's §4.3 principle; recommended (a), the Manual's principle governs.
- **Q-F25:** a realization's claim entry and equivalence; recommended (a), keep `EXACT` and correct s1's X3.
- **Q-F26:** the host's `bubblewrap` dropped the CVE-2026-87766 fix; recommended (a), F113's design rule with the version recorded.

The stakeholder answered: "Proceed with your recommendations."

**72. Q-F27 to Q-F29 and the 10d signature preparation (2026-10-29).** After the author reported code/plan Review PASS and 1,877 tests OK (10 skipped) at `d9f4de765e6e8ce5651b98552266b7c6b88f05e8`, the author asked whether to accept three recommendations and how to proceed with the real 10d run. The stakeholder answered:

> "Proceed with your recommendations. Give me the link to the required signature."

This settles the named recommendations:
- **SD-87, Q-F27 (a):** wall-clock time is disclosed unrecorded variation beside `/dev/urandom`. It does not make a clock-dependent outcome deterministic or authorize a real-runner campaign.
- **SD-88, Q-F28 (a):** for `ULP_TOL` alone, the reference is the nearest binary64 to its declared decimal, round-half-even. SD-81 item 7 remains exact-rational for every other oracle. Previously admitted declarations keep their verdicts; this permits additional declarations.
- **SD-89, Q-F29 (a):** carry ledger-bound signed request identity to its real owner (§8.1, §25.1); until then never register a human key on two live ledgers, with the limitation disclosed at exit.

The implementing agent (AI, Codex family) interprets the instruction to proceed and supply the signature link as authorization to carry out F122's preparation: commit the two reserved-leaf declarations and default policy, observe/absorb the branch, and prepare the human-authenticated `ABSORB` request. The stakeholder's private key remains untouched; their actual signature over the concrete request remains required before submission. No two permanent records for the later `report`/`submit` exercise were chosen by this instruction, so that choice remains open. No campaign, cutover, broader adoption or change to frozen authority is authorized.


**73. Signed remaining-record pair (2026-10-29).** The prepared FINDING and policy-object AVAILABILITY
requests were presented with their meaning, request/message identities and signing instructions. After asking
for the recorded key path, the stakeholder replied:

> "Signed. Proceed."

This authorizes verification and submission of those exact signed requests within F122's existing shadow
boundary. It does not authorize signing for the stakeholder, altering signed bytes, weakening the secret scan,
waiving the original append qualification gap, native authority, a campaign or exit acceptance. Native results:
FINDING refused at position 5 with SECRET_DETECTED (its repository locator crossed the entropy threshold);
AVAILABILITY ACCEPTED at position 6. Both endpoint comparisons passed. The original signed request/refusal
remain preserved. A replacement using the exact same evidence blob and content digest needs a new human
signature; the earlier signature is not reused over changed bytes. The canonical 10d evidence owns execution
and the pending-requests record owns the replacement's review/signing route. No new upstream decision is inferred.


**74. Corrected FINDING submission (2026-10-29).** After the reviewed typed replacement and exact signing
command were presented, the stakeholder replied:

> "Done. Proceed."

This authorizes submission of the exact newly signed corrected FINDING `785d8fa6…`. The program ACCEPTED it
at position 8; its endpoint comparison passed, and the actual attention obligation is OPEN. It does not waive
the original append gap or C7 implementation gap, or choose a human-decision outcome. The agent subsequently
prepared an unsigned ACKNOWLEDGE proposal for F122's signed-refusal exercise; no human endorsement of that
proposal is inferred from this instruction. A fresh human signature/review remains required before that test.
No new upstream decision or runtime/exit acceptance is recorded.


**75. Signed decide-refusal exercise (2026-10-29).** After the proposed ACKNOWLEDGE request, actual attention
target, effects if admitted and expected Phase F refusal were presented, the stakeholder replied:

> "Signed. Proceed."

This endorses that exact acknowledgment carrier for the bounded refusal exercise and authorizes independent
signature verification and submission. It is not technical qualification, a gap waiver or a ledger-recorded
resolution. Native refusal itself cannot prove authentication, so independent registered-key verification is
required. The initial auxiliary reader failed before verifying the signature; the public-input loader was
corrected under unchanged F121 semantics. The canonical 10d evidence owns actual outcomes and limitations.
No human decision is deemed admitted unless the actual ledger establishes it; an unexpected admission fails
the intended refusal test and must be preserved/routed.

Execution follow-up (agent assertion, not a new stakeholder decision): source `6b8331eb`; independently verified
signature and native signed refusal/no-append checks passed (steps 40–45 in canonical 10d evidence). No human
decision was admitted; exact attention remains OPEN. No further signature for this request is pending. Original
append-boundary and provenance-C7 gaps and later acceptance duties are unchanged.


**76. Holds and host windows at the Phase F resume (2026-10-30).** At the start of an autonomous Phase F resume
(implementing agent, Claude family), the author asked how to route R-PROVENANCE-C7 and how 10d closure should treat
the contaminated original append window. The stakeholder chose the recommended options:

> C7 route: "Hold, decide later (Recommended)". Append gap: "Leave open for now (Recommended)".

After the boundary sensor refused the agent sandbox's masked repository-root entries, the author asked whether
boundary-checked scratch windows may run in the stakeholder's terminal, outside the agent sandbox, with no real
`~/.ssds` ledger or key used and no other agent tool running during a window. The stakeholder chose:

> "Yes, use my terminal (Recommended)".

These keep the ledger, requests and signatures untouched, hold real admissions and stricter-reader deployment,
and leave the original append failure recorded and 10d incomplete. They authorize scratch-only host windows; they
do not waive C7 or the gap, accept any record, or authorize real-ledger operations, signing or a campaign. No SD
number is assigned: nothing is decided beyond the holds.


**77. Upstream D1/D2 authority (2026-10-30).** The stakeholder supplied a note, "SSDS Scheduler: D1/D2 Authority
Before Level 3" (kept verbatim as `qualification/ssds80/STAKEHOLDER-NOTE-2026-10-30-SCHEDULER-D1-D2-AUTHORITY.md`),
with: "Before proceeding, here is something I want you to add to the workplan." The author reported that the note
was written against Architecture 1.6.0 and the archived SSDP 8.0 workplan, while the accepted SSDS 8 Manual retired
the Scheduler into the Dispatcher. The stakeholder answered:

> "Well then perform an evaluation on the current project and decide where D1/D2 is warranted, and add them to the workplan."

- **SD-90:** the stakeholder directs that the governing D3->D4 workplan carry upstream D1/D2 stages wherever
  the current project warrants them, with the note's requirements mapped onto the current Manual, and delegates
  the evaluation of where to the author. The author's criterion (an SSDS function whose correctness is
  statistical or comparative rather than mechanical) and its result, G2 workplan revision 4 §5.7 (U1 Dispatcher
  resource and route decisions, U2 live measurement campaigns, U3 `ENSEMBLE` statistics, U4 `HARD`-template
  qualification; other functions evaluated with reopen triggers; SERIOUS CHALLENGE SC-U4 against Manual §14.7),
  are the author's decisions, open to the stakeholder's revision. SC-U4 and questions Q-U1 to Q-U5 remain open.
  No paper, campaign, template qualification, Dispatcher prediction or architecture change is authorized or
  accepted by this item.


**78. SC-U4 accepted (2026-10-30).** The author presented G2 workplan revision 4 (`b5f811d5`, §5.7) with SERIOUS
CHALLENGE SC-U4 against Manual §14.7's `HARD`-template qualification rule (the false-positive bound's sidedness
decides whether the stated minimum sample can pass; the detection bound pools correlated trials) and asked whether
to accept it and route the qualification through U4. The stakeholder answered:

> "Accept SC-U4"

- **SD-91:** SC-U4 is accepted as a valid challenge to Manual §14.7 and its §0.6 defaults. `HARD`-template
  qualification is routed through U4: no template's qualification is run or proposed for adoption, and G3
  criterion 10 is not claimed, before U4's D1 formulation and D2 method are accepted and §14.7 is resolved by a
  Manual amendment or a ruleset adoption. Until then §14.7's current text stays the baseline and the template
  forces remain those §14.3 declares, unqualified (Phase E E7). This accepts the challenge and its route, not
  a resolution, a new threshold or any revision-4 disposition beyond SC-U4; revision 4 as a whole, Q-U1 to Q-U5
  and its different-family Review remain open.


**79. The open-question compendium (2026-10-30).** The author compiled every open question with a recommendation:
A1, the R-PROVENANCE-C7 route: retire `ssdp-shadow-2` and start a fresh shadow genesis, in the order (1) C7
enforcement qualified in scratch, (2) retirement with the current program, (3) deployment of the enforcement, (4)
fresh genesis with the reserved leaves declared from the start, (5) 10d's signed append redone in a clean host
window; A2, the original append: require a new clean append, the original kept FAILED, no retroactive pass; A3,
fold three small fixes (the study's `GitReadError` handling, the protected-touch detail wording, two blob-reader
messages) into the next source batch before freezing; Q-U1, U1 in a later version, its Dispatcher functions
disclosed as unbuilt at G3; Q-U2, U1's first release resource predictions only; Q-U3, the paper locations G2
workplan §5.7 proposes; Q-U4, this repository's history and synthetic fixtures only until a campaign is
authorized; Q-U5, the stakeholder ratifies every human gate; revision 4 left proposed, its different-family Review
bundled into the next Codex round (the frozen-candidate 11b Review), then accepted; C1, freeze after the C7 change
and the small fixes pass review and the full suite, then rerun 11b in a host window; C2, A10's follow-ups after
Phase F (SD-64 decision 8). The stakeholder answered:

> "Proceed with your recommendation."

- **SD-92 (A1):** route R-PROVENANCE-C7 by retirement of `ssdp-shadow-2` and a fresh shadow genesis, in the order
  above. Retirement and genesis each need their own concrete, reviewed, human-signed records; none is signed or
  executed by this item. SD-89 holds: the old ledger stops being live before the human key is registered again.
  The old experiment, its C7 finding and its failed original append stay recorded.
- **SD-93 (A2):** 10d closes only on a later signed append that passes in a clean window; the original stays FAILED.
- **SD-94 (A3, C1):** the three small fixes join the C7 source batch; the candidate is frozen after that batch
  passes review and the full suite.
- **SD-95 (Q-U1 to Q-U5, revision 4, C2):** answered as recommended above. Revision 4 stays proposed until its
  different-family Review in the next Codex round.

No campaign, native authority, cutover or acceptance of revision 4 follows.


**80. The successor's approval key (2026-10-30).** Preparing SD-92, the author found that the retirement record
names its successor's genesis entry (F44), so the successor must exist first, while SD-89 forbids one human key on
two live ledgers. The author asked how the new genesis should be approved, recommending a new key. The stakeholder
chose:

> "New key for shadow-3 (Recommended)".

- **SD-96:** `ssdp-shadow-3` is approved with a new human key the stakeholder creates; the SD-57 key approves only
  `ssdp-shadow-2`'s retirement. The genesis comes first, then the retirement. SD-89 holds throughout. (The author's
  consequential reading, not part of the stakeholder's choice: the retirement is run by the pre-C7 program, F125.) No key is created, no record signed and nothing appended by this item.

**81. The records of 10d's signed append on `ssdp-shadow-3` (2026-11-01).** Plan revision 69 (reading F126) replans
step 10d on the live ledger, and its Q-F30 asks which true records the signed `report` and `submit` carry. The
author recommended (a): the same two observations made again on `ssdp-shadow-3`, each if still true at its admission
head. The stakeholder chose:

> "Accept (a)"

- **SD-97:** 10d's `report` is a `MATERIAL`, non-blocking FINDING `INSPECTABILITY_GAP` targeting
  `orchestrator.program`, `ssds.manifest` and `ssds.policy`, provenance `null`, with its narrative in the W2 section
  of `qualification/ssds80/PHASE-F-10D-SHADOW-3-EVIDENCE-SSDS-8.0.md`; its `submit` is the policy object's
  AVAILABILITY, provenance `null`. Each is truth-checked against the frozen program at its admission head, and one no
  longer true is not prepared but goes back to the stakeholder. No request is prepared, signed or appended by this
  item; each signature stays the stakeholder's.

**82. The re-read, G2 revision 4 and the retired tools (2026-11-01).** After plan revision 74 re-froze the
candidate at `c8122d66` (FR-A1 and D-GRAMMAR-ENDPOINTS repaired), the author asked three questions:
1. Do you authorize the ledger re-read, which reads all three ledgers in `~/.ssds`, read only, with the repaired
   reader through `qualification/ssds80/PHASE-F-FR-A1-REREAD-WINDOW.py`?
2. Do you accept G2 workplan revision 4, which passed the other-family review of `8cf829c3` technically (part C)?
   Accepting it also clears the root regression test that requires the G2 status `accepted`.
3. Is retiring the four Phase F tools that import the program from the tracked tree acceptable (R-CONTAINMENT-TOOLS),
   instead of moving them into `orchestrator/scripts/`?

The stakeholder chose:

> "I accept all 3."

- **SD-98:** the re-read window runs at `c8122d66`, read only: nothing is prepared, signed or appended, and no
  other use of `~/.ssds` is authorized.
  - The stakeholder ran attempt 1 themself while the other-family re-check was still running. Its read equalled
    W9's field for field. Its compare failed, because the repository changed during the snapshot (the review's
    concurrent Git activity).
  - The author proposed one more run after the re-check finishes, with a new out directory, and the stakeholder
    chose: "Yes, rerun after".
- **SD-99:** G2 workplan revision 4 (§5.7, the upstream D1/D2 stages U1-U4, and SC-U4's routing through U4) is
  accepted. This accepts the plan of the stages, not the stages themselves: U1-U4 still need their own D1/D2 work
  and acceptance, SC-U4 stays open until §14.7 is resolved, and the Phase F plan's fail-closed restrictions
  "Until the upstream D1/D2 stages …" stand.
- **SD-100:** the four tools stay retired from the tracked tree, recoverable byte for byte at `7d22f708` with their
  recorded sha256s (plan revision 74).

**83. How the RC-C1 and RC-D1 repairs are checked (2026-11-01).** RC-C1 was the second consecutive other-family
NO-PASS on the classifier's consequence rule, after FR-B1, so under the review allocation the author stopped and
asked how the repairs of RC-C1 and RC-D1 should get their other-family check. The author recommended folding them
into the one other-family Review of Phase F's exit rather than spending a separate round. The stakeholder chose:

> "Fold into exit review"

- **SD-101:** the RC-C1 and RC-D1 repairs get no separate other-family round. They are part A of one Codex round
  that is also Phase F's independent implementation Review and the review of its exit package (plan §3; step 12).
  That Review accepts nothing; accepting Phase F's exit stays the stakeholder's decision.

**84. The route after the re-check of `f97251af` (2026-11-02).** The other-family re-check of the revision-78
repairs passed XR-C1 and 11b but was NO-PASS on RR-1 to RR-3, the second consecutive other-family NO-PASS on the
case-to-assertion trace of acceptance groups 2 and 3 (plan revision 79). Under the review allocation the author
stopped and asked (Q-F32), recommending a test-only repair of RR-1, RR-2 and the `policy_names_resolver` analogue,
then a re-freeze, 11b and one narrow re-check. The stakeholder chose:

> "Repair and re-check"

- **SD-102:** RR-1, RR-2 and the resolver analogue are repaired in tests at the real owners, with the exit evidence's
  wording corrected; the repair is re-frozen (SD-94), 11b re-run, and one narrow other-family round checks it. Q-F31
  stays open and is not answered by this decision.

**85. Q-F31: the cases Phase F cannot discriminate (2026-11-02).** After the narrow other-family re-check of
`36b0ab5f` passed (plan revision 81), the author asked the stakeholder to dispose of the three group 2 and 3 cases
that stay unexecuted at Admission, which plan §4 does not defer. Codex had judged each reason sound. The
stakeholder chose:

> "Accept Q-F31"

- **SD-103:** in Phase F these stay unexecuted at Admission, with owner-level evidence in
  `test_phase_f_step4b.AdjudicationEligibility` and the fail-closed test, and are carried to the phase that
  provides what each needs:
  - 29da56e B1 (e), chain class, and S1 `unknown_lineage_owner_agent`: until an admitted integration gives a known
    author (SD-70's gate, A10's D4), every agent adjudication is refused for independence before the class or
    lineage rule could act;
  - f03b15e's `PLAN_ACCEPTANCE` overlap: until the conditional supersession target's owner is built, the kind's
    supersession fails closed (`SCHEMA_UNSUPPORTED`).
  This disposes of Q-F31 only. It does not accept Phase F's exit.

**86. Phase F's exit accepted (2026-11-02).** Phase F's evidence at `36b0ab5f` (plan revisions 76-82): the exit
evidence, the other-family exit Review of `c8122d66` and its repairs, the re-checks of `f97251af` (NO-PASS) and
`36b0ab5f` (PASS), 11b at the candidate, the whole suite and repository acceptance, with the deferrals of §5 and
SD-103. The author asked whether the stakeholder accepts the exit. The stakeholder chose:

> "Accept the exit"

- **SD-104:** Phase F is complete at `36b0ab5f89a9b99c6979a81050e55fc3198a6c24`. Under G2 workplan §5.1 item 5 this
  lets Phase G's dependent work start under its own plan; it accepts nothing toward G3 (criterion 15) and authorizes
  no campaign, native authority, cutover or real-ledger operation beyond what SD-55 and SD-59 already allow. The
  deferred items keep their owners as the exit evidence's §5 and SD-103 state them.

**87. Phase G plan questions Q-G1 to Q-G7 (2026-11-02).** The author put the seven questions of the Phase G plan
(`workplans/active/SSDS-8.0-G2-PHASE-G-PLAN.md`, revision 3, §7) to the stakeholder, each with a recommended
option. The stakeholder answered in the session's question dialog by choosing the recommended option on every
question; for Q-G3 the recommended option was to defer (a dialog label, not a plan option). The choices, by their labels:

> Q-G1: "(a) Gate lift first (Recommended)". Q-G2: "(a) Keep off, unbuilt (Recommended)". Q-G3: "Defer (Recommended)".
> Q-G4: "(a) Replay (Recommended)". Q-G5: "Dedicated home + new key + Case C (Recommended)". Q-G6: "Imports only
> (Recommended)". Q-G7: "(a) Keep failing closed (Recommended)".

- **SD-105, Q-G1 (a), and GR1 confirmed:** A10's D4 and the gate lift (SD-70; SD-71's 5e/5f; SD-73's 6f/6g) run as
  their own planned work, after the SSDS PEM lineage reconciliation (SD-63, SD-64 decision 9) and beside Phase G's
  steps 1-6, 8 and 9. Phase G's step 7b and its exit wait for that work. Cutovers are enacted on fixture and scratch
  ledgers only, and no subject of a real ledger changes mode. This decision does not authorize the gate-lift work:
  it needs its own plan and Review.
- **SD-106, Q-G2 (a):** `intake.neutral_auto` stays off and unbuilt through G2, disclosed at G3.
- **SD-107, Q-G3 deferred:** no external repository is chosen and no owner permission exists. Steps 1-6, 7a, 8 and 9 run on
  fixtures and scratch repositories meanwhile. The external pilot (step 11) stays blocked until the stakeholder names the
  repository and records the owner's written permission verbatim under `qualification/ssds80/`, covering the
  clone, the ledger's copies of its objects, what may be committed and pushed here, retention and deletion, and the
  findings. No access to any external repository happens before that.
- **SD-108, Q-G4 (a):** when the pilot runs, it observes the clone by replay: genesis at a past commit, the operator
  (not SSDS) advancing one local ref of the operator's own bare clone, Admission absorbing each step, no network
  access.
- **SD-109, Q-G5:** the pilot ledger uses a dedicated `SSDS_HOME` outside every repository and apart from
  `ssdp-shadow-3`, a new human key the stakeholder generates (GR7), and Case C at genesis (coarse `UNGOVERNED`,
  `OPAQUE` subjects by top-level region plus the reserved leaves). A Dispatcher issue key is declared only if step 2
  finds a binding for `INTAKE_CLASSIFICATION`. This chooses the setup; the new genesis stays a later human gate with
  the stakeholder's signature (G2 workplan §5.1 item 5; SD-57).
- **SD-110, Q-G6 (imports only):** the scope of Phase G on `ssdp-shadow-3` is the two `LEGACY_ACCEPTANCE` imports
  (GR6), each signed by the stakeholder's `ssdp-shadow-3` human key, one request at a time, their outcomes
  (applicable or provisional) reported as found. For `ssds8.manual` the import names `438cb113`. No classification
  runs on that ledger, no `MODE_TRANSITION` and no other disposition. Reading F1's allowlist already admits `LEGACY_ACCEPTANCE` (found at plan revision 5, step 1's survey), so
  no code is widened for it. The boundary keeps refusing every other kind and every disposition other than SD-69's
  `ABSORB` there, however the engine's accepted set grows (plan reading GR13). This settles the scope only: each real-ledger access and each request still comes to the stakeholder before
  it happens (plan §8). It does not decide whether the word-for-word application of `438cb113` counts as the
  accepted revision for the `ssds8.manual` import; the author puts that to the stakeholder with that request.
- **SD-111, Q-G7 (a):** Q-F6 (ii) (the old domain owner's release) and the canonical element form of an adoption
  set `A` stay failing closed through Phase G and are disclosed.

This accepts no Phase G plan revision as a whole, builds nothing, and authorizes no real-ledger operation, external
repository access, campaign, cutover or live model call beyond SD-55 and SD-59.

**88. Q-G8: the key of a Dispatcher-submitted `INTAKE_CLASSIFICATION` (2026-11-02).** Step 1's survey (Phase G plan
revision 5, §10) found no owner text naming the key that would authenticate a Dispatcher-submitted classification
proposal, and the author put Q-G8 (plan revision 7, §7) with option (a) recommended. The author also showed the
stakeholder that item 87's SD-110 wording had been clarified after the choice. After switching the session's model,
the stakeholder answered:

> "Proceed with your recommendation. I've just switched the model so some re-assessment may need to be made."

- **SD-112, Q-G8 (a):** through Phase G the Dispatcher submits no `INTAKE_CLASSIFICATION`, and no key binding for a
  machinery classification is built. The kind is built at its owner and tested with fixture keys. The static
  classifier runs only as an advisory `derivation` query; its output is not submitted as a record. The census's
  classification submission stays unbuilt and is disclosed at G3. Step 9's health-report binding is not part of this
  decision (plan reading GR12). Consequence for SD-109: its condition for a Dispatcher issue key at the pilot
  genesis (a binding for `INTAKE_CLASSIFICATION`) is not met, so the pilot gets the classifier's advisory output and
  no Investigator envelope; classification records there only if the stakeholder records them as a human.

On re-reading under the new model, the author corrected two points of option (a) as it was put before recording it,
and the decision is recorded with these corrections:
- Option (a) said the classifier's proposals could be submitted by "a human or fixture records". Plan Q-G6 had
  already said a human signing the classifier's proposals would change their actor class, so no human signs the
  classifier's output. The owner text names "investigator, or the static classifier (machinery, §18.2)" as
  producers (catalogue §3.4 kind table). Under SD-112 the agent route built and tested is the Investigator role,
  with fixture-signed envelopes (no live agent, G2 workplan §5.1 item 7). An authenticated human's own
  classification, recorded directly under §3.5 rather than by a role, is admitted by the existing rules and is not
  changed by this decision. (Corrected at plan revision 10: the first recording said "no human submits a
  classification" and cited a "catalogue §18 kind table"; both were wrong.)
- Option (a) said the unbuilt census leaves "SD-82's carried obligations" unexecuted. SD-82 is step 9's binding-health
  check, which Q-G8 no longer covers. What is left unexecuted is the census's classification submission (Manual §18.1,
  §18.2).

The answer does not say whether the stakeholder accepts the clarified SD-110 wording; that stays shown, not
confirmed. This decision accepts no plan revision as a whole and authorizes no real-ledger operation, external
repository access, campaign or live model call.

**89. Phase G's batched questions after step 4a (2026-11-03).** With steps 2, 3 and 4a built and checked (Phase G
plan revision 36, `82c06e38`), the author reported SERIOUS CHALLENGE SC-G1 and the open items: Q-G9 to Q-G13 (plan
§7), the SD-110 and SD-112 confirmations, reading GR6's question, the Manual clarification batch, the gate-lift plan
(SD-105), Q-G3 and a Codex round. Asked for recommendations, the author gave one per item; the stakeholder answered:

> "Accept all"

- **SD-113, Q-G9 (SC-G1):** after an enacted `ABSORB`, "realignment where upheld" (Manual §18.4) means restoring the
  value from before the adoption: an authored change that returns both admitted structure `Σ[k]` and the declaration
  to their values before the `ABSORB`. That meaning goes to the Manual clarification batch (SD-120). The obligation's
  kind, holder, target and discharge go to the Stage S round of the gate-lift plan (SD-121), since its discharge needs
  an integration, refused until the gate lifts (SD-70). Phase G derives no realignment obligation and reports that
  half of 53669a5 B3 unexecuted.
- **SD-114, Q-G10:** `RECONCILE` derives no obligation (a D4 reading): "an item or obligation follows" is met by an
  ordinary item a human authors. A wording fix goes to the Manual clarification batch; no Stage S.
- **SD-115, Q-G11:** a disposition of a foreign change names a new target type, `{absorption}` (the delta target
  without its key); its minimum basis is the target itself, only a human is independent of it (its authors are
  unknown), and a superseding disposition names the same target. Settled in the gate-lift plan's Stage S round; until
  then a foreign change's `INTAKE` is shown and not answered (plan §6).
- **SD-116, Q-G12:** an admitted classification bearing on the intake object moves `INTAKE` from the investigator step
  to a human disposition step, ready at once and discharged when a disposition stands. Settled in the same Stage S
  round.
- **SD-117, Q-G13:** confirmed as D4 readings: a delta on unit `u` is in the domain of `u` under admitted structure at
  the head, and its owner is that domain's owner; a new unit or the `("governed", "ignore")` key has no owner, and the
  obligation waits with human attention; "upheld" is the owner's standing adverse disposition superseding the vetoed
  `ABSORB` (catalogue §10.3's route). Confirmed as intended: only a human gives an independent intake disposition
  (F-b). Step 4c builds the owner's adjudication and makes a target with no unit resolve to no owner, rather than to
  a policy's `[domains.""]` entry.
- **SD-118:** the clarified SD-110 wording (item 87) and SD-112's two corrections (item 88) are confirmed.
- **SD-119, reading GR6:** `438cb113`, the text SD-66's acceptance commit `39ad6f13` applied word for word, counts as
  the accepted revision for `ssds8.manual`'s `LEGACY_ACCEPTANCE`. Step 10's requests still come to the stakeholder one
  at a time (plan §8).
- **SD-120:** the Manual clarification batch (readings GR2, GR16, GR14's removal reading, GR17's trigger, GR21's
  breadth, SD-113's meaning, SD-114's wording) is sent as one batch at Phase G's exit; none blocks a Phase G step.
- **SD-121:** the gate-lift plan (SD-105) starts once Phase G's remaining buildable steps (4b, 4c, 5, 6, 8, 9) are
  built, and carries the Stage S round for SD-113's obligation, SD-115 and SD-116. Its prerequisite, the SSDS PEM
  lineage reconciliation, may start earlier as separate work; it is not started by this decision.
- **SD-122, Q-G3:** stays deferred until step 11, but the stakeholder starts seeking an owner's permission now, for a
  small public scientific Python repository with some notebooks or binary data and a reachable owner. No access
  happens before the permission is recorded and step 11 is authorized.
- **SD-123:** no Codex round now; one at Phase G's frozen candidate, at the exit, once the same-family checks are
  clean.

This decision accepts no plan revision as a whole and authorizes no real-ledger operation, external repository
access, campaign or live model call.

**90. Phase G's questions after steps 4b to 6 (2026-11-03).** With steps 4b, 4c, 5 and 6 built and checked, step 8
surveyed and step 9 checked NO-PASS (Phase G plan revision 50, `f20e4a78`), the author reported SERIOUS CHALLENGE
SC-G2 and Q-G14 to Q-G19 (plan §7), each with a recommendation, and asked whether to answer them with those
recommendations. The stakeholder answered:

> "Accept all"

- **SD-124, Q-G14:** Phase G builds only the refusal of an offered candidate (step 5a), which counts as step 5 built
  for SD-121. The offer's record, intake object, disposition target, basis rule, provenance and whether its
  discharged intake obligations condition its integration go to the gate-lift plan's Stage S round with SD-115 and
  SD-116.
- **SD-125, Q-G15 (SC-G2):** option (b), the author's stated lean, which the author held with low confidence: reliance
  through a `validity` entry on a `LEGACY(p)` subject with no current acceptance is provisional, `P`, as Manual §19.2
  says, and the same for its §19.5 and §20.2 twins. This changes Manual §5.5's rule and catalogue §5.5's
  `sat(validity)`, so it is a Manual amendment (D3), drafted, Reviewed and accepted like A7 to A10 before any code
  changes; its §19.5 leg needs a "reconstructed ancestor" predicate, which waits for Q-G16's Stage S round. Phase G
  builds nothing that changes validity meanwhile, and reading GR6's expected value is read under the amended rule
  once it is accepted. The amendment is drafted at Phase G's exit beside the Manual clarification batch (SD-120); it
  is not a clarification.
- **SD-126, Q-G16:** reconstruction status (`OPAQUE`, `PARTIAL`, `RECONSTRUCTED`) with its acceptance through the
  subject's owner, and the record that lets a membership change move a part between subjects of different modes, go
  to the gate-lift plan's Stage S round.
- **SD-127, Q-G17:** schema 1 is corrected in place for `EXTERNAL_ACCEPTANCE` (its target becomes the triple catalogue
  §4.3's minimum names) and `EXTERNAL_CONSULTATION` (catalogue §3.4's fields: the consulted qualified head, the
  checkpoints, the status read), each closed (D-C7-OBJECTS), as SD-67, SD-69 and SD-70 did for other kinds, since no
  real ledger can hold an `EXTERNAL_*` record. The correction is disclosed.
- **SD-128, Q-G18:** confirmed as a D4 reading: a pinned external triple is "no longer accepted by its owner" when the
  owner's acceptance of that exact triple was revoked, superseded or vetoed on the external ledger, not when a newer
  revision was accepted; a newer accepted revision is the advisory newer-revision obligation's business. How a Git
  pin maps to the external ledger's `(subject, scope_id, rev)` is read in step 8's detailing as D4; if no D4 reading
  holds, it goes to the gate-lift plan's Stage S round.
- **SD-129, Q-G19:** step 9 builds only (i) the repair of the latent fail-open defect, so an `AVAILABLE` signed by a
  key later declared compromised no longer restores standing (reading F92 amended), (ii) the refusal of a machinery
  `AVAILABILITY` on a digest stored in the ledger, which no runner could restore, and (iii) the exact supplementary
  group list (9c). SD-82's periodic check is reported unbuilt until a completed realization keeps a `RUNNER` artifact
  (the campaign plan), and disclosed at the exit.

This decision accepts no plan revision as a whole and authorizes no real-ledger operation, external repository
access, campaign or live model call.

**91. Starting the gate-lift plan (2026-11-03).** With Phase G's steps 8 and 9 built, checked and committed
(`734d82ed`), the author reported that every step SD-121 names is built, that the plan's prerequisite, the SSDS PEM
lineage reconciliation, had not started, and asked whether to start the gate-lift plan next. The stakeholder answered:

> "Start the gate-lift plan"

The author reads this as authorizing the plan's drafting and its same-family checks. It records no SD: whether the
plan's Stage S round may run before the reconciliation and the plan's Review, and the reconciliation's form, are put
as Q-L1 and Q-L2 (gate-lift plan §7). It accepts no plan and authorizes no D4, real-ledger operation, external
repository access, campaign or live model call.

**92. The gate-lift plan's questions (2026-11-03).** With the gate-lift plan at revision 1 (`405dca52`), checked and
repaired, the author put Q-L1 (the PEM lineage reconciliation's form, recommending (b), a fresh memory), Q-L2 (whether
the Stage S round may run before the reconciliation and the plan's Review, recommending (a), yes for S-1 to S-10) and
Q-L3 (one different-family round for the plan's exit and Phase G's, recommended). The stakeholder answered:

> "Q-L1, the skills in the SSDS is meant to adapt to the new deterministic machinery structure while SSDP remains
> skill-only, so the divergence is natural. Keep the project memory separate as future skills in SSDS will evolve. For
> the rest, proceed with your recommendation."

- **SD-130, Q-L1 (b):** this repository's project memory is kept separate from the protocol repository's: SSDS's
  skills adapt to its deterministic machinery while SSDP stays skill-only, so the two lines diverge by design. The
  SSDS PEM lineage reconciliation (SD-63, SD-64 decision 9) starts this project's own memory, with the protocol
  project's entries kept as external evidence. It is a PEM change under PEM governance on `main`, done as its own
  task and accepted by the stakeholder; it is the gate-lift plan's P1.
- **SD-131, Q-L2 (a):** the gate-lift plan's Stage S round (S-1 to S-10, design-model cases and the register drafts of
  G2 workplan revision 5) may run before P1 and before the plan's Review. Stage D still waits for P1, the Review and
  the stakeholder's acceptance of G2 workplan revision 5 and the plan.
- **SD-132, Q-L3:** one frozen candidate and one different-family round cover the gate-lift plan's exit and Phase G's,
  in place of SD-123's round at Phase G's exit alone.

This decision accepts no plan revision as a whole and authorizes no D4, real-ledger operation, external repository
access, campaign or live model call.

**93. Q-L5 (2026-11-03).** With the gate-lift plan's Stage S round complete for Review (plan revision 5,
`016f54f5`), the author put Q-L4 (a Manual amendment for S-4, S-5, S-6 and S-10's genesis mapping) and Q-L5
(recurrence's firing points for the project-memory occasion), each with a recommendation. The stakeholder answered:

> "Q-L5 proceed with your recommendation."

- **SD-133, Q-L5:** (a) for the two §15.7 recurrence signals with no settled decision (the same `HARD` template
  failing on one obligation across iterations; the same finding family across items), derive one `COORDINATE`
  decision per detecting record, keyed on that record and answered once by the principal (the human with no plan),
  whose coordination task owes the project-memory slots; (b) for decisions a human answers (held chain decisions, a
  human-held revert decision), accept E3, and clarify §16.11 (c) in the clarification batch (SD-120) to say a
  human-answered decision owes no slot.

Q-L4 is not answered by this item. This decision accepts no plan revision as a whole and authorizes no D4,
real-ledger operation, external repository access, campaign or live model call.

**94. Q-L4 (2026-11-03).** The author asked whether to draft one Manual amendment now (A11) for the four points the
gate-lift plan's Stage S round routed to the Manual, recommending (a), draft now. The stakeholder answered:

> "Draft A11 now"

- **SD-134, Q-L4 (a):** Manual amendment A11 is drafted now for the four routed points: offered-candidate intake
  (S-4), reconstruction status and parts crossing modes (S-5), the repository identity a ledger declares (S-6), and
  the comparison of a project-memory root's project with genesis (S-10). It is Reviewed by a different family with
  the gate-lift plan and G2 workplan revision 5 (plan P2) and accepted or not by the stakeholder (P3), like A7 to
  A10. SC-G2's amendment stays at Phase G's exit (SD-125); A11 supplies the reconstruction-status predicate it needs.

This decision accepts no amendment and authorizes no D4, real-ledger operation, external repository access, campaign
or live model call.

**95. GB2 (2026-11-04).** P2 attempt 2, Codex's different-family Review of `cc7117f5`
(`qualification/ssds80/GATE-LIFT-P2-REVIEW-SSDS-8.0-CC7117F5-DIFFERENT-FAMILY.md`), returned NO-PASS. Its GB2
raised a SERIOUS CHALLENGE to the accepted Manual: §16.11 (e)'s `current iff` and stale clauses and its loss-boundary
statement (repeated in §32.2) give different states to a binding whose interval crosses a recorded loss boundary, and
S-10's register row chose an order the Manual does not state. The author recommended clarifying the precedence in
A11, adopting S-10's order (stale, then review required for a loss crossing, then current), over a fail-closed
exclusion of loss-crossing bindings from the build. The stakeholder answered:

> "Proceed with your recommendation."

- **SD-135, GB2:** the loss-boundary precedence of §16.11 (e) is settled by a D3 edit drafted in Manual amendment A11,
  not by a register row. The proposed order: a binding is stale when the stale clause holds, whether or not its
  interval crosses a loss boundary; otherwise it is review required while its interval crosses a loss boundary that
  no later accepted publication changing the entry's record follows; otherwise current or review required as the
  section says. The edit is Reviewed with A11's repairs in a bounded P2 re-Review and accepted or not at P3. GB1 and
  GC1 are the author's to repair; each repair gets a same-family check.

This decision accepts no amendment and authorizes no D4, real-ledger operation, external repository access, campaign
or live model call.

**96. P3: the gate-lift plan, G2 workplan revision 5 and A11 accepted (2026-11-05).** On the stakeholder's instruction
("Run codex review when needed using the codex CLI"), Codex ran the bounded P2 re-Review of `20b4830b`
(`qualification/ssds80/GATE-LIFT-P2-REREVIEW-SSDS-8.0-20B4830B-DIFFERENT-FAMILY.md`): PASS, parts A, B and C PASS,
GB1, GB2 and GC1 closed, no new blockers and no new SERIOUS CHALLENGE. The author asked "Do you accept G2 workplan
revision 5, the gate-lift plan and A11 (P3)?" The stakeholder answered:

> "Accept all three"

- **SD-136:** G2 workplan revision 5 is accepted, blob `f55ff774ba33f8e647bfe8782271fab3b741010f` (unchanged from
  candidate `20b4830b`): the gate-lift phase row and its exit evidence, and the Stage S register rows S-1 to S-3,
  S-7 to S-10, with the catalogue §16.11 mechanism they carry. Acceptance of the catalogue beyond the settled
  register stays a later decision ("Not covered").
- **SD-137:** the gate-lift plan is accepted at revision 11, blob `2c2a380cd104c2f854ceca7e6e5b9b8b19553ba9` (its
  revisions 10 and 11 only record the re-Review's freeze and verdict). P2 and P3 are met; Stage D starts after P1,
  the SSDS PEM lineage reconciliation, which stays its own task on `main`.
- **SD-138:** Manual amendment A11 revision 4 is accepted, proposal blob `6c4935961bb4631a0c58d97e4743985da020d48b`
  against Manual blob `438cb113b155c2e79715430338a543615fa7f143`. It is applied to the Manual word for word, each
  changed place marked, with lifecycle header and status lines, as A10 was (SD-66); the application resolves GB2.
  Accepting it as written adopts the proposal's option on each of its §9 decisions 1-9 and 11. Decision 10, appending
  `REPOSITORY_IDENTITY` to `ssdp-shadow-3`, stays a separate real-ledger authorization. A11 §5's further
  requirements stand: §4.11's mechanism enters the catalogue as proposed material, S-4 to S-6 get register rows
  drafted from the accepted text, and §4.12's schema changes are confirmed at L1.

This decision authorizes no D4 beyond the shadow (SD-55), no real-ledger operation, no external repository access,
campaign or live model call. F1's real-ledger boundary stays frozen (GR13), and Q-G3 stays deferred.

**97. The Manual revision Phase G step 10 imports (2026-11-05).** Applying A11 (SD-138) moved the Manual from blob
`438cb113` (A1-A10), which SD-119 made the accepted revision for `ssds8.manual`'s `LEGACY_ACCEPTANCE`, to blob
`38f75696a94a3eb8565fccb3f09f2eba6bbc09c9` (A1-A11), applied word for word by SD-138's acceptance commit `1da5381a`.
The author asked "Should Phase G step 10 import the Manual as amended by A11 rather than 438cb113?" The stakeholder
answered:

> "Import A1-A11 text"

- **SD-139, reading GR6 (supersedes SD-119's blob):** `38f75696`, the text SD-138's acceptance commit `1da5381a`
  applied word for word, counts as the accepted revision for `ssds8.manual`'s `LEGACY_ACCEPTANCE` at Phase G step 10;
  `438cb113` no longer does. If the Manual changes again before step 10 runs, the import names the accepted text
  then current, and the author reports the change with the request. Step 10's requests still come to the
  stakeholder one at a time (Phase G plan §8).

This decision authorizes no real-ledger access or request; step 10 still needs the stakeholder's authorization for
each.

**98. G2 revision 6, P1's start, step 10's start and Q-G3's request (2026-11-05).** G2 workplan revision 6 adds A11's
S-4 to S-6 register rows and S-10's restated memory rule; a same-family check (NO-PASS, repaired) and the bounded
different-family Review of `da3ff199`
(`qualification/ssds80/G2-REVISION-6-REVIEW-SSDS-8.0-DA3FF199-DIFFERENT-FAMILY.md`, PASS) preceded it. The author put
four questions; the stakeholder chose the recommended option of each:

> "Do you accept G2 workplan revision 6 …?" — "Accept (Recommended)"
> "How should P1, the memory reconciliation on main, run?" — "Start its session now (Recommended)"
> "Do you authorize Phase G step 10 to begin on ssdp-shadow-3: the absorption of the branch head, then the
> ssds8.manual import, each request prepared and signed by you one at a time?" — "Begin with the absorption
> (Recommended)"
> "For Q-G3, should I draft the permission request to an external repository's owner?" — "Draft the request
> (Recommended)"

- **SD-140:** G2 workplan revision 6 is accepted, blob `7da3f76d5860b6229e315ddcf79298bdc401f252`. The gate-lift plan's L8 builds its S-4 to S-6 rows
  after L1 and L3, with revision 5's.
- **SD-141:** P1 runs now as its own session on `main` (SD-130's form); its memory publication comes to the
  stakeholder for acceptance.
- **SD-142:** Phase G step 10 begins on `ssdp-shadow-3` with the absorption of the observed branch's head, then the
  `ssds8.manual` import (SD-139), each request one at a time, the human records prepared for and signed by the
  stakeholder. Each real-ledger window runs under the product-repository boundary check (Phase G step 10's row), as
  Phase F's 10d windows did. The `ssdp.protocol` import is not yet authorized by this item.
- **SD-143, Q-G3:** the author drafts the permission request; the stakeholder chooses the repository and sends it.
  Q-G3 stays deferred until the owner's written permission is recorded.

**99. P1: this project's memory accepted and published (2026-11-05).** The P1 session (SD-141) drafted SD-130's form on
local branch `ssds-pem-lineage-reconciliation`, commit `af02a1ac6236e51e99fec3b981f88c0fa3317699`, directly on
`main` (`af045575`). `PROJECT-ENGINEERING-MEMORY.md` (blob `e389eea6f0820760d7fe8e0b9ea1d7e4b923b621`):
- names `hjin98-scientific-software-development-system` / `hjin98/scientific-software-development-system`,
  maintained under 7.2.1;
- is `UNINITIALIZED`, with its lineage starting at `af045575`;
- keeps the protocol project's five families as external evidence (`REVIEW_REQUIRED`, PC-001 `EVIDENCE_ONLY`).

The author confirmed that the PEM validator passes (schema 1, five families, no notices) and asked "Accept P1's memory
and fast-forward local main to it?" The stakeholder answered:

> "Accept and publish"

- **SD-144:** the memory at blob `e389eea6` is accepted as this project's first PEM publication. Local `main`, the
  designated integrated publication line (AGENTS.md), is fast-forwarded to `af02a1ac`; nothing is pushed. This meets
  the gate-lift plan's P1. In the shadow, `ssdp-shadow-3` counts the publication only after an admitted
  `LEGACY_ACCEPTANCE` of the PEM subject (SD-65), and its root stays foreign there until a `REPOSITORY_IDENTITY`
  declares this repository (A11 decision 10). Each is a separate real-ledger authorization.

**100. L1a: the NONE vocabulary (G1) and L1a's in-place schema changes (2026-11-05).** The gate-lift plan's L1 was
detailed in §4.1 (revisions 14-16): two same-family checks, NO-PASS each, repaired. The author put two questions:

> "G1: which NONE-reason vocabulary should L1a build?" — "(a) Full set (Recommended)"
> "Do you confirm L1a's in-place schema-1 changes: REVIEW.memory_uncertainty, genesis `repositories`, and the policy
> keys `pem_root` and `pem.match_cap`?" — "Confirm (Recommended)"

- **SD-145, G1 (a):** a slot's `NONE` reason is a closed enumeration. A general slot takes `NONE_FOUND`, `NONE_MADE`
  or `NOT_APPLICABLE`. The three memory slots take only `PEM_UNAVAILABLE`, which no other slot takes. A `NONE` may
  carry an optional `because`, a catalogue §3.2 content reference to its rationale. A `none` or `ref` object with any
  other member is refused. An unanswered part stays empty (`INCOMPLETE`). E27's interim open token ends. The G2
  workplan's §13.5 S-10 row takes this text. As a register change, it joins the next different-family round (the
  plan's L10 exit round) for Review.
- **SD-146:** L1a's in-place changes under schema 1 are confirmed, as SD-67, SD-69, SD-127 and SD-138 did:
  - `REVIEW.memory_uncertainty {obligation, cause}`, optional, on a passing review;
  - genesis `repositories`, optional;
  - the policy keys `pem_root` and `pem.match_cap`, which widen policy schema 1.

  No admitted record changes. L1a may be built.

**101. L2's confirmations C1-C3 (2026-11-05).** The gate-lift plan's L2 was detailed in §4.2 (revision 19): a
same-family check (NO-PASS B1-B4) and a narrow re-check (NO-PASS NB1), each repaired. The author put "How do you
answer C1–C3?" with the recommended answers first. The stakeholder answered:

> "Accept all three"

- **SD-147, C1:** policy schema 1 widens in place with three `[pem]` keys:
  - `acceptors`, a non-empty list of actors or `class:<c>` in §3.5's form; with none, no publication counts and the
    reader is `NO_ACCEPTED_PUBLICATION`;
  - `mature`, a list of unit ids, the units policy tags `mature`;
  - `triggers`, a closed list whose only member is `tag_match`, occasion key `policy:tag_match`; any other trigger is
    refused at parse.

  L1a's R8 lint is tightened: `pem_activation.occasion` takes `policy:tag_match` only.
- **SD-148, C2:** `pyyaml>=6` is declared as a direct dependency of the SSDS package, for the PEM reader's safe loader
  that rejects duplicate keys.
- **SD-149, C3 (a):** the PEM reader is pinned as an analyzer (§5.9). `SYSTEM_ANALYZERS` gains `ssds.analyzer.pem/1`,
  so a genesis prepared after L2 pins it; `State.analyzer_set` resolves a genesis digest against a table of known
  system sets; PEM facts are derived only where the set in force holds the reader. This changes SD-65's disclosed
  consequence (S-10 §O-11): on `ssdp-shadow-3` the PEM `LEGACY_ACCEPTANCE` alone no longer brings the reader into
  play. A `RULESET_ADOPTION` pinning the reader is a third precondition beside the import and the
  `REPOSITORY_IDENTITY`; it is unbuilt, and, if that ledger's PEM subject is UNGOVERNED, it must precede the import
  (R13). Each remains a separate real-ledger authorization. No admitted record changes. L2a may be built.

**102. Q-L6: signal 1's discrepancy part (2026-11-05).** L2a and L2b were built; their same-family check raised
SERIOUS CHALLENGE SC1: the accepted G2 rows (§10.2/§15.5 and §15; SD-136, SD-140), S-10 item 2 and the gate-lift
plan's R19 realize Manual §15.7's "repeated discrepancies by one route" as a condition chain's held decisions, but
Phase E's E31 keys each DISCREPANCY decision on its result record, so none is on a chain. L2b had dropped the older
`discrepancy` decision as the rows ordered. The author put Q-L6 ("How do you answer Q-L6?") with (a) recommended.
The stakeholder answered:

> "(a) Recommended"

- **SD-150, Q-L6 (a):** SD-133 (a)'s pattern extends to discrepancies. The second and each later admitted result of
  one item obligation whose conformance holds `DISCREPANCY` derives one `COORDINATE` decision,
  `recurrence.discrepancy`, keyed on that result record, answered once by the principal (the human with no plan),
  and owing the memory slots. A result that already derives `recurrence.template` derives no second decision. The
  register change is a G2 workplan revision 7 restating the two rows, with S-10 items 2 and 9, checked same-family
  and Reviewed in the gate-lift plan's L10 round; it is then built as an L2b repair. No admitted record changes.

**103. C4: SD-150's build before L10 (2026-11-05).** G2 workplan and S-10 revision 7 were checked (NO-PASS B1-B2,
repaired; re-check PASS), and the build was ready, uncommitted, with the full suite green. SD-150 read literally
puts the build after L10's Review; SD-146 had given L1a an explicit permission that SD-150 lacks. The author put
"May SD-150's recurrence.discrepancy be built now, with L10 reviewing it as built (C4)?" The stakeholder answered:

> "Yes, build now"

- **SD-151, C4:** `recurrence.discrepancy` is built now as an L2b repair; the gate-lift plan's L10 round Reviews it
  as built, with G2 workplan and S-10 revision 7. No admitted record changes.

**104. Q-L7: a memory INCOMPLETE arising after admission (2026-11-06).** L2e and L2f were built and checked (gate-lift
plan revision 25). Their same-family check found (N1) that catalogue §14.3's `outcome_consistent` ("`COMPLETE` with
an unmet obligation"), composed with §14.4, makes a result whose memory template fails only because the state changed
after its admission (a later publication staling its HAS; the reader recovering so a corroborated `PEM_UNAVAILABLE`
no longer holds) also a `DISCREPANCY`. Its route then goes to the principal's decision first, not the class's own
route that Manual §16.11 (f) names, and it can feed `recurrence.discrepancy`. The author put "Q-L7: count a later
memory failure as a discrepancy only if it also held at admission?" with (a) recommended. The stakeholder answered:

> "(a) Recommended"

- **SD-152, Q-L7 (a):** as a register reading carried in the SD-120 clarification batch, a memory template's
  `INCOMPLETE` counts in `outcome_consistent` only if it also holds in the result's admission state; one that arises
  only from a later state change takes its own class's route (§16.11 (f)). The precedent is Phase F's F30, which
  narrows `outcome_consistent`'s "unmet" at admission to what the result and its contract decide. The L3 build
  carries it as a conformance repair with tests, and the L10 round Reviews it as built. No admitted record changes.

**105. C5-C10: L3's confirmations (2026-11-06).** L3 was detailed with L1b in the gate-lift plan's §4.3 (revision 27),
checked same-family (NO-PASS B1-B5, repaired; re-check NO-PASS RB1, repaired; confirmation PASS) and committed at
`c468efa2`. The author put "Accept C5-C10 as recommended?", each confirmation recommending (a). The stakeholder
answered:

> "Accept all six"

- **SD-153, C5 (a):** L1b's in-place schema corrections under schema 1, as SD-67 was: `TASK_RESULT`'s outcomes drop
  `INCOMPLETE` (S-9); `CHECK_EXECUTION` gains an optional `params` object keyed by the template's declared
  parameters; each general slot read typed takes its readers' closed object with narrative only by content
  reference, and every other general slot takes only `{"ref": ...}` or `{"none": ...}`. No ledger holds a record
  these change.
- **SD-154, C6 (a):** L3 admits four co-submitted kinds with the checks the plan's C6 states: a `REVIEW` of a
  transformation in `X`'s frame (a reviewer's task's or an authenticated human's unbound judgment, under R28 and
  C7); `HUMAN_DECISION` under R30; `PLAN_ACCEPTANCE`, failing closed unless the build shows `nonind` classifies it
  against the contract's author lineage; and a designated runner's `CHECK_EXECUTION` under R22, salvageable.
- **SD-155, C7 (a):** a route-2 result with a candidate: `REVIEW(X)` waits on the result's `pem.unavailable`
  attention and is not dispatched; every passing `REVIEW` of `X`, whatever its binding, is admitted only with its
  own `standing` entry on a standing `ACCEPT` for that `(obligation, cause)`, otherwise refused
  `CONFORMANCE_RESULT` with its bytes retained (R31); after a `REJECT` the review stays waiting and `X` never passes.
- **SD-156, C8 (a):** Admission refuses a `COORDINATION_DECISION AMEND` whose request carries no `TASK_RESULT` of the
  same task with a candidate whose write set holds a plan unit, with the new code `OBLIGATION_PLAN_CHANGE_MISSING`,
  recorded as a Stage S note for the L10 round; its bytes are not retained. Accepted consequence: on a real ledger
  every later `AMEND` is refused while F1 refuses every `TASK_RESULT`; admitted `AMEND`s keep their meaning.
- **SD-157, C9 (a):** L3 emits no `HEAD_MOVED`; F38 stands, and the item moves to L4, entering Stage S before L4's
  detailing.
- **SD-158, C10 (a):** a human's unbound `TASK_RESULT` stays `SCHEMA_UNSUPPORTED` until L8, which settles a human's
  content path with the offer and decides whether an unbound result is admitted at all.

No admitted record changes. L3 may be built in the plan's order (L3a to L3e).

**106. C11 and C12: L3's check findings (2026-11-06).** L3 was built (gate-lift plan revision 28) and checked same-family
four times. The first check raised a SERIOUS CHALLENGE to the plan's own detailing (B1): R27's and F30's refusals were
request-scoped, so a task could split its judgment and its result across requests, against catalogue §8.3 step 7's
R9. The third re-check (B3-B4) found free text reaching briefs through tokens that accepted grammars allow. The
author put "Accept C11 (a) and C12 (a) as recommended?". The stakeholder answered:

> "Accept both"

- **SD-159, C11 (a):** R9 as written, on every ledger. Admission refuses every record that is not never-lost in a
  task-bound request carrying no `TASK_RESULT` of its task, and every record that is not never-lost under a task
  whose result is already admitted. Each takes a new `OBLIGATION_*` member, a Stage S note for the L10 round, and no
  bytes are retained. Accepted consequence: on a real ledger, where F1 refuses every `TASK_RESULT`, every later
  task-bound record that is not never-lost is refused. Admitted records keep their meaning.
- **SD-160, C12 (a):** the interface renders no author-chosen token. Briefs, the inspector and decisions show a
  content reference by its store and digest, and any other author token only once it resolves to a unit, a template,
  a path, a digest or a closed value. The ledger keeps the tokens as data, and derivation never reads them as
  instructions. Briefs on a real ledger change wording: report reference locators are no longer shown. The plan's
  N3 narrowing (a claim unit in the analyzer's UCUM subset) stays as built and is disclosed at L10.

No admitted record changes.

**107. C13 and C14: L4's Stage S batch (2026-11-06).** Before detailing L4, the gate-lift plan ran batch 6 of its
Stage S round (S-11 to S-14). It was checked same-family three times: revision 0 NO-PASS B1-B4, revision 1 NO-PASS
B1-B2, revision 2 put. S-11 (a rebase is a distinct `X'`) and S-13 (a head change to one of the candidate's own units is
a new iteration) are decided by accepted texts. S-14 is a SERIOUS CHALLENGE: under the accepted texts no candidate can
adopt a governance-affecting quarantined delta. The author put "Accept C13 (a) and C14 (a) as recommended?". The
stakeholder answered:

> "Accept both"

- **SD-161, C13 (a):** the A11 offer pattern for a pending candidate's `A`. An independent human's `ABSORB` of a delta
  that a pending candidate's `A` names enacts nothing at its own admission, stands while the candidate is pending, and
  enacts at that candidate's integration, where the authored and adopted changes are validated together. This needs
  §18.4 text: a Manual amendment, A12, with its catalogue text, Reviewed as A11 was. Until A12 is accepted, an
  adopting integration stays refused. L3's R32 admission of a result's `A` stays as built.
- **SD-162, C14 (a):** `HEAD_MOVED` is never emitted. It stays a reserved member of catalogue §8.4's closed list, as
  `CYCLE_WARRANT` is. A step-9 race absorbs and revalidates, a stale base is rebased or becomes a new iteration, and an
  absorption needed while a publication is pending halts under §22.3.

No admitted record changes. L4 may be detailed under the accepted L4 row and Phase F's 5e.

**108. One integration design with L7 (2026-11-06).** L4's work failed four same-family checks in a row on
integration-time machinery: batch 6 revisions 0 and 1, L4's detailing, and batch 7. The gaps were interactions across
structure, contract resolution, conformance, the item's pending candidate, `REVIEW(X)`'s derivation and Admission's
merit codes. The third re-check's B3 may be a SERIOUS CHALLENGE (catalogue §4.3 against §13.6 and SD-77). The author
offered two ways forward: one design with L7, or batch 7 revision 1. The stakeholder answered:

> "One design with L7"

- **SD-163:** the gate-lift plan's L4 to L7 are designed together as one integration design before any of them is
  built. It covers the rebase, revalidation after the head moves, the own-unit route, regression (5f), fences and
  settlement (6f), the publisher (6g), and adoption at integration with A12. It is checked same-family and Reviewed by
  a different family before detailing.

  Batch 6 (SD-161, SD-162) stands. Batch 7 and the withdrawn L4 detailing become the design's inputs, with their open
  findings, and the possible SERIOUS CHALLENGE is settled at its owner within the design. Until the design is
  accepted:
  - rebase-frame records stay refused `REF_TRANSFORMATION`;
  - integrating requests stay `gated`;
  - nothing integrates.

  No admitted record changes.

**109. The integration design's confirmations C18-C24 (2026-11-06).** The integration design
(`workplans/active/SSDS-8.0-G2-INTEGRATION-DESIGN.md`) passed its same-family checks at revision 2. Its
different-family Review (Codex, `qualification/ssds80/INTEGRATION-DESIGN-REVIEW-SSDS-8.0-2EC77409-DIFFERENT-FAMILY.md`)
was NO-PASS on V1-V3. Revisions 3-6 repaired them through three narrow re-checks. The bounded re-Review
(`qualification/ssds80/INTEGRATION-DESIGN-REREVIEW-SSDS-8.0-0DDD3FF4-DIFFERENT-FAMILY.md`) closed V1-V3, found no
SERIOUS CHALLENGE, and was NO-PASS on W1 alone, a misstated pre-existing residual (D7), which revision 7 (`5efbdfc7`)
restated. The author presented the design's seven confirmations, each recommending (a), and advised against a third
Codex run for revision 7's prose change. The stakeholder answered:

> "Accept all seven"

- **SD-164, C18 (a):** the rebase is materialized by one deterministic integration commit, `icommit(X, H)`: `H` for an
  empty change, `C` when the head has not moved, otherwise a commit with parents `[H, C]`, constant metadata and pure
  SHA-1 encoding (I5). Its spec is pure, in Derivation, and two writers materialize it: `dispatcher.effects` (a new
  `GIT_WRITERS` and `PROCESS_EXCEPTIONS` row) and `admission.publish`. An empty or unmoved integration integrates `X`
  itself, and only the merge branch makes `X'`, recovered from the entry with no schema change. Step 2 is narrowed by
  `C' = icommit(X, B')`, rebase frames only in the merge branch, and `REF_REBASE_IDENTITY`, a new member of the
  delegated `REF_*` family, filtered by a product-repository parent reader with replace objects disabled.
- **SD-165, C19 (a):** the pending candidate's ends and waits as I1 and I2 state:
  - one structure, the frame's;
  - latches over admitted history;
  - a freeze waits on its challenge's `ADJUDICATE(c)`, a departure from catalogue §7.4's "routes a new iteration"
    for a freeze only, sent to SD-120;
  - `ssds.manifest` a unit by its bytes;
  - coverage by containment;
  - a state-dependent `INCOMPLETE` waits.

  Its costs are accepted: a revert never revives an ended candidate, latches spend iterations, manifest churn, and
  key retirement ends bound candidates.
- **SD-166, C20 (a):** a re-attestation binds the original task's item contract at its current, plan-covered
  revision at the `REVALIDATE` envelope's `issued_at_position`, resolved historically there (I3). This reading
  reconciles catalogue §4.1, §13.6 and SD-77, and §13.6's wording goes to SD-120. Confirmed with it:
  - a re-attestation's producing context is `item_key` and `X`;
  - an integrating request's contract revision is that of `X`'s current result (I6);
  - F73 is re-read as "for the same candidate";
  - the investigator interim: a stale investigator result ends `X` until SD-120.
- **SD-167, C21 (a):** `OBLIGATION_EVIDENCE_UNRERUN`, a non-merit member of the delegated `OBLIGATION_*` family, for
  affected evidence not yet rerun and assessed on the merged tree. SD-70's "a frame derives none" is lifted at L5 for
  frames of pending candidates. Records-only adoptions keep F42 at SD-72's wording, which extends SD-72 beyond "until
  step 8 is built".
- **SD-168, C22 (a):** the fence decision is a `HUMAN_DECISION` `ACCEPT` or `REJECT`, mapped as I10's table, with one
  decision per event:
  - on `HUMAN_ATTENTION(fence, n)`: re-apply, or keep a landed fence;
  - on the `LATE_PUBLICATION` finding's `CRITICAL` `HUMAN_ATTENTION`, which also answers its `INTEGRITY(f)`: accept
    the late publication, or revert it through `COORDINATE(plan)`.

  R30 is widened for these targets only.
- **SD-169, C23 (a):** the integration commit's details:
  - parents `[H, C]`;
  - a fixed SSDS machinery identity;
  - the constant time `0 +0000`;
  - the SHA-1 object format, with other formats refused;
  - the message `ssds integrate <ledger_id> <id(X)> onto <H>`;
  - an empty change gives `C_n = B_n`.

  The policy key is `publication.takeover_wait_seconds`, default 300.
- **SD-170, C24 (a):** Phase F's F43 conservative class is kept through G2. A deeper equivalent publication below
  `obs` reads `OVERTAKEN`, which narrows catalogue §22.2's third row and `late(n)`; this is disclosed at L10. It is
  reopened before a publisher is wired for a governed ledger.

The carried detailing items D1-D8 stay with L4-L7's detailing, D7 with register RR-2's owner. The A12 session owes
I11's two alignments. L4 may now be detailed from the design. Integrations stay `gated` until L7's last part, and F1
(GR13) is unchanged. No admitted record changes.

**110. A task-distinguished candidate (2026-11-06).** L4 was detailed from the integration design (gate-lift plan
§4.6) and passed its same-family checks after four rounds. Its one confirmation, C25, settles the design's carried
D7 (catalogue register RR-2): two producing tasks submitting one identity, the second refused
`REF_PRODUCING_CONTEXT` without spending budget. The author recommended (a). The stakeholder answered:

> "Accept C25 (a)"

- **SD-171, C25 (a):** a producer convention, with Admission's refusal as the backstop. The implementer's and drift
  task's brief asks for the candidate commit to name the task's envelope identity in a commit trailer
  (`SSDS-Envelope: <id>`), so that no two producing contexts share an identity. Admission does not check the
  trailer, and `REF_PRODUCING_CONTEXT` still refuses a collision. A producer that ignores the convention can loop on
  refused retries, bounded only by itself. RR-2 stays open in the register for its other half (scopes and work
  histories). Option (b), an Admission obligation, is the route if such a loop is observed.

L4 may be built from §4.6, starting with its models (L4m). No admitted record changes.

**111. L5's confirmations C26-C29 (2026-11-07).** L5 was detailed from the integration design's I7 (gate-lift plan
§4.7, revisions 61-62). Its first checks found, among D4 defects repaired in revision 62, a SERIOUS CHALLENGE against
I7 (Codex `gpt-6-astra`, SC1): step 8's population omitted the retired evidence `qual` counts. That challenge became
C28, and three further confirmations were put with it. The author recommended (a) for each. The stakeholder chose,
in the session's question form:

> C28: "(a) Include retired (Recommended)"; C29: "(a) Wait, all readers (Recommended)"; C26: "(a) Seam only
> (Recommended)"; C27: "(a) Key on identity (Recommended)"

- **SD-172, C28 (a):** step 8's affected population is every evidence obligation that `ev` or `qual` of an affected
  obligation's subjects reads, retired ones included. A demonstrated fall of either term from `T` to `P` is
  `REGRESSION`, in the order gate-lift reading R65 states (exempt; no fall; a demonstrated fall; a fall for want of
  reruns, `OBLIGATION_EVIDENCE_UNRERUN`). This realizes catalogue §8.3 step 8 and R15. The integration design's I7 is
  amended to say so (design revision 8). A candidate that revives a retired failure is refused.
- **SD-173, C29 (a):** in every reader, `FAITHFULNESS.outcome_consistent` counts as unmet only what is decided. A hit
  waiting on work not yet done (an execution or runner not yet observed, or required evidence not yet realized or
  assessed) is not unmet, so a `COMPLETE` result awaiting it is `INCOMPLETE`, a wait. A completed
  failing run and every result-intrinsic `DISCREPANCY` stay. SD-152 is the bounded precedent for the memory
  templates; this is its counterpart for evidence and executions. (Author's erratum, 2026-11-07: the recorded
  paraphrase first named Admission's `engine._waits` as the predicate; that predicate also treats a current failing
  assessment as waiting, against the decision's own words, so the predicate is conformance's `waits` flag for work
  not yet done; gate-lift plan revision 64, re-check F5.)
- **SD-174, C26 (a):** L5 builds the `CHECK_EXECUTION` producer, its record path and a `CheckProvider` seam,
  qualified with fixture providers. No concrete mutation-strength tool is built or chosen; a deployment configures
  one. Until then, a contract naming `OBLIGATION.mutation_strength` cannot close. Its candidate waits on "no check
  provider is configured", a second wait whose bound lies outside the ledger (beside the adopting-integration wait
  before A12), disclosed at L10.
- **SD-175, C27 (a):** the budget-spent decision is keyed on the obligation's identity (the item's work key, §13.4,
  SD-52), not its revision. Under an R1 tightening, a partition still valid under the tightened item keeps its
  answer and parts; one invalidated no longer answers the decision, which reopens; discharged parts keep §13.7's
  standing. An R2 amendment derives a new obligation and a new decision. Fixture decision identities change; no real
  ledger holds one (F1).

L5 may be built from §4.7 once its narrow re-check passes: L5a-L5c first, which depend on none of these. No admitted
record changes.

**112. L6's confirmations C30-C31 (2026-11-07).** L6 was detailed from the integration design's I10 (gate-lift plan
§4.8, revision 80). Its two detailing checks (Codex `gpt-6-astra`, and a fresh same-family check) found that the
detailing had resolved survey A1 itself: design revision 10 removed `DECLINE` from I10's late-revert row, which this
record's SD-168 had accepted "mapped as I10's table" at revision 7. That is a SERIOUS CHALLENGE inside accepted
authority (catalogue §15.4-§15.5 keep `DECLINE` off `CRITICAL` floors), put as C30. The same-family check also found
that I10 defines the fence decision's outcomes only for an item's integration, put as C31. The author recommended (a)
for each. The stakeholder chose, in the session's question form:

> C30: "(a) AMEND only (Recommended)"; C31: "(a) Route via principal (Recommended)"

- **SD-176, C30 (a):** a late publication answered `REJECT` derives a `COORDINATE(plan)` that only a principal's
  `AMEND` answers: it adds the revert item and withdraws or amends the late admission's item, so drift cannot restore
  the reverted effect. `ESCALATE` does not answer it (as catalogue §15.5 says for an item route's decision), and
  `DECLINE` is neither offered nor counted. This amends SD-168's incorporated table (integration design revision 10).
- **SD-177, C31 (a):** a fenced admission that is not an item's integration (a principal's plan change, a `CONTRACT`
  task) takes its fence attention's plan from the admission. `ACCEPT` derives a `COORDINATE(plan)` for the principal to
  re-submit the change as a new request; `REJECT` keeps the fence and derives nothing further.

L6a-L6c may be built once the repaired detailing's re-check passes; L6d reads these. No admitted record changes.

**113. L6's confirmation C32 (2026-11-07).** The narrow different-family re-check of L6's repaired detailing (Codex
`gpt-6-astra`, on `2610f15c`) found that a non-item admission (SD-177's class) can also be published late, and that
SD-176's revert rule presumes an item: a SERIOUS CHALLENGE at the composition of SD-176 and SD-177, put as C32. The
author recommended (a). The stakeholder chose, in the session's question form:

> C32: "(a) Principal reverts (Recommended)"

- **SD-178, C32 (a):** a late publication of an admission that is not an item's integration, answered `REJECT`,
  derives a `COORDINATE(plan)` on the admission's own plan, held by the principal and keyed on the admission. Only an
  `AMEND` answers it: a new plan-change request reverting the late admission's change. `ESCALATE` does not answer it
  and `DECLINE` is not offered, as under SD-176.

**114. L7's confirmation C33 (2026-11-08).** L7's detailing (gate-lift plan §4.9, revisions 93-98) found that no text
gives a principal's plan-unit candidate a whole lifecycle. The integration design's I12 (revisions 11-15) composes
the texts: an `AMEND`'s plan change integrates in the request that carries the `AMEND` (catalogue §15.5). C33 put the
three cases the texts leave open, each checked by both families before it was put. The author recommended (a) for
each. The stakeholder chose, in the session's question form:

> C33 (i): "(a) One request (Recommended)"; C33 (ii): "(a) Fresh request (Recommended)"; C33 (iii): "(a) Review,
> then integrate (Recommended)"

- **SD-179, C33 (i) (a):** a `CONTRACT` task's candidate, its result stating no unaccepted memory uncertainty,
  integrates in one request with its result, claiming nothing. The `CONTRACT` obligation ends when its trigger stops
  holding, and acceptance follows by the new item revision's `PLAN_ACCEPT` (catalogue §13.1).
- **SD-180, C33 (ii) (a):** for a principal's `AMEND` whose result states a memory uncertainty that the request does
  not validly cite as accepted (case B): once a human's `ACCEPT` stands, the coordination's next principal task
  submits its own result citing it, its `AMEND` and a new candidate of its own identity in one request. The earlier
  candidate never integrates, and no `REVIEW(X)` is derived for it. An acceptance already standing needs no second
  answer.
- **SD-181, C33 (iii) (a):** a `CONTRACT` result stating a route-1 memory uncertainty takes the reviewed two-request
  path: the result admitted alone, `REVIEW(X)` carrying `memory_uncertainty` (template 5), then the Dispatcher's
  integrating request, with a pending reading that ends when the trigger stops holding, on a conflict, or on a merit
  refusal.

L7f may be detailed and built from I12 with these choices. No admitted record changes.

**115. L7f's confirmations C34 and C35, and the veto owner's repair (2026-11-09).** L7f's detailing and build
(gate-lift plan §4.9, revisions 110-116) were checked by both families.
- **C34:** a principal's plan change can leave its plan without an Objective, which no obligation can restore.
- **C35:** catalogue §10.2's `COORDINATE(plan)` on a rejected plan acceptance was never built, and its lifecycle did
  not converge in three detailing rounds.
- **The veto owner:** both families found two pre-existing defects in the §5.10 veto owner for plan acceptances (K4,
  K5), which L7f relies on:
  - relief compares no revisions;
  - reach is by item identity, not the content meet.

The author recommended (a), (a) and the repair. The stakeholder chose, in the session's question form:

> C34: "(a) Keep the refusal (Recommended)"; C35: "(a) Condition-keyed (Recommended)"; the veto owner: "Repair it
> next (Recommended)"

- **SD-182, C34 (a):** Admission refuses a principal's plan change that leaves its plan without a resolving
  Objective, or unparseable, `SCHEMA_UNSUPPORTED`. This is a narrow departure from catalogue §11.3, for a plan that
  would have no restoring route.
- **SD-183, C35 (a):** the adverse plan-acceptance coordination is condition-keyed on the rejection and the current
  item revisions it reaches, as the veto owner reads them after relief.
  - It is held by the plan's principal.
  - It is answered only by an `AMEND` whose plan change alters a reached revision. Any other `AMEND` is refused
    `OBLIGATION_PLAN_CHANGE_MISSING`.
  - It is derived again on its new key while the rejection still reaches (a tightening keeps the veto), and stops
    otherwise.
  - The rejecter's relief and the owner's adjudication act per target, as built.
- **SD-184:** the §5.10 veto owner's plan-acceptance relief and reach are repaired next, before SD-183 is built.
  - Relief is on the exact judged objective and item revisions.
  - Reach is by the content meet of §5.10's table.
  - The repair is detailed, built and checked by both families, with the judgment-disagreement model check re-run.

No admitted record changes.

**116. A SERIOUS CHALLENGE on catalogue §5.10 (d) route 3, self-relief of a plan acceptance (2026-11-09).** The
same-family check of L7g's detailing (gate-lift plan revision 118, B1) found the problem in §5.10 (d)'s formula:
`relieved(j⁻, z)` holds when `y = z`, so a reviewer's own standing plan acceptance relieves their own later
rejection of a tightened revision. The rejection then has no effect, and the item stays issuable. The author
recommended (a). The stakeholder chose, in the session's question form:

> "(a) Relief must come after (Recommended)"

- **SD-185:** for a `PLAN_ACCEPTANCE`, route 3's relief counts only from a passing judgment admitted at a later
  position than the rejection it relieves: the rejecter or the owner judging the amendment cured. An earlier
  acceptance never relieves its author's later rejection, so that rejection vetoes it, and SD-183's coordination
  follows.
  - **Narrowed:** §5.10 (d)'s formula, for this kind only. Its wording goes to the SD-120 batch.
  - **Unchanged:** route 3 for transformation `REVIEW` and `CONFORMANCE`. Whether those need the same rule goes to
    that batch as a question.

No admitted record changes.

**117. A SERIOUS CHALLENGE on catalogue §5.10 (b)'s plan-acceptance reach (2026-11-09).** Codex's checks of L7g's
detailing (M1) and of its build (K1, on `01fa1e76`) found that the row says two things:
- it defines reach as "a common tightening" (the two "contradict exactly when `r` and `r*` have a common
  tightening");
- it restates that as "item prose is byte-identical and every field `⊑` holds fixed has the same value", which the
  Manual's §5.10 summary also states.

The two differ for A10's memory bindings only: `[PEM]` and `[DS-001]` have no valid common tightening, though
their prose and fixed fields match. The author recommended (b). The stakeholder chose, in the session's question
form:

> "(b) Common tightening (Recommended)"

- **SD-186:** plan-acceptance reach follows the defining rule, a common tightening.
  - **The test:** byte-identical item prose, its referenced Objective spans included; equal fixed fields, the `item`
    key excepted; and memory bindings that are compatible, meaning the same form, or either empty.
  - **Built as:** a pairwise check, not an equality key.
  - **The wording:** the row's restatement and the Manual's summary go to the SD-120 batch as pre-A10 wording.

No admitted record changes.

**118. The gate-lift plan's C36-C41, after L8a-L8d were built and L8e detailed (2026-11-12).** The author put
six questions in the session's question form, each with a recommendation (gate-lift plan §4.10, "Owed to the
stakeholder", at revision 142). The stakeholder chose:

> C36: "Confirm all (Recommended)"
>
> C37: "Stage S round (Recommended)"
>
> C38: "Narrow TASK_RESULT lift (Recommended)"
>
> C39: "Stage S, extend S-2 (Recommended)"
>
> C40: "Inherit + release (Recommended)"
>
> C41: "Align + 7a to L9 (Recommended)"

- **SD-187 (C36):** every in-place schema-1 change L8e makes is confirmed, as SD-146 confirmed L1a's.
  - **The forms:** A11 §4.12's kinds, targets and members (R151-R155, R157-R159); S-2's `{absorption}`, its
    `identity` type and the removal of `content_ref` from `INTAKE_DISPOSITION` (R160); S-7's `newer`; the offer
    provenance members; the consultation's three reason tokens.
  - **The policy keys:** `[domains.<D>] cutover_holders`, `[identity] designated`, `[external] reconsult_after`.
  - **The reason codes:** those R160 names, with their mappings.
  - **Not confirmed here, named as later:** the reconstruction minimum (L9), the legacy-owner key (L8k), and the
    quiescence and baseline members (L9).
  - **Unchanged:** every form stays gated until its consuming part.
- **SD-188 (C37):** R30's widening goes to a Stage S round.
  - The author drafts what a human's `ACKNOWLEDGE`, `ANSWER` and `REDIRECT` do for each attention, as a proposed
    register row with model cases, for the stakeholder's later acceptance. The attentions are report, escalation,
    no eligible judge, the other integrity floors, plan amendment, disagreement, delegate, F-e's, and the spent
    `INTAKE` budget's.
  - The interim waits (R92, R145, R147) stay meanwhile.
  - The two `ESCALATE` realizations coexist as stated: an item route's is an attention (§15.5); a held-decision
    chain's (the register's held rows, S-1) is a held decision.
- **SD-189 (C38):** a narrow lift of R23 and SD-158.
  - A human's unbound `TASK_RESULT` is admitted only to carry the plan change of that human's own `AMEND` on a
    human-held coordination, in the same request (C8, R119).
  - Its candidate is human-produced: an authenticated human executed it. Its write scope is the plan's units, as
    R118's system contract has it.
  - Every other human content path keeps S-4's offer route.
- **SD-190 (C39):** a Stage S round extends S-2 with an admission-entry intake target and the same outcomes.
  Until it is accepted, such an `ADMISSION` entry derives no `INTAKE`, as today, and that is disclosed.
- **SD-191 (C40):**
  - A subject first declared after genesis takes the mode of the subject whose bytes it covers, and genesis's
    default over ungoverned bytes.
  - Over `LEGACY(p)` bytes it is a carve-out needing `LEGACY_RELEASE`, refused until L8k.
  - For a `LEGACY(p)` source, the legacy owner's `LEGACY_RELEASE` stands for "the legacy process accepts", with
    the independent reviewer's prospective acceptance on the promoted subject.
  - For an `UNGOVERNED` source, §7.6's acceptance is of the promoted subject, by its domain's acceptor.
- **SD-192 (C41):**
  - Phase G 6b's subject-level `LEGACY(p)` → `UNGOVERNED` transition also requires the legacy owner's
    `LEGACY_RELEASE` of the whole subject, aligning GR29 with A11.
  - Phase G step 7a's window is owned by L9, together with 7b.
  - L8k builds unit moves between non-NATIVE modes in their carrier's frame.

No admitted record changes.

**119. Claude CLI review authorization (2026-11-13).** After L8h's proposed detailing and independent local Codex check were prepared, automatic approval review rejected a read-only Claude CLI invocation because repository source could be transmitted to an external service without specific authorization. The author asked whether the L8h draft and relevant repository source could be sent through the installed Claude CLI for the required review. The stakeholder replied:

> Proceed. You are authorized to call claude CLI for reviews.

- **SD-193:** the installed Claude CLI may be called for reviews, including sending the review candidate and materially relevant repository source to its configured Claude service. This closes the source-export permission barrier for that review route; it does not declare a review result or accept the L8h draft.
- Existing per-access real-ledger authorization, user-signature, campaign and push restrictions remain with their owners. This operational permission makes no scientific or implementation acceptance claim.

No admitted record changes.

**120. L8i shared legacy release and applicability (2026-11-13).** The stakeholder answered the two L8i detailing questions here.

> Yes. Build the shared release path in L8i and keep mode-changing consumers in L8k.

- **SD-194:** L8i owns the shared `LEGACY_RELEASE` admission path and its policy designation of one human per exact legacy protocol token. With no designation, release is refused. L8k retains mode-changing consumers. This advances the shared prerequisite previously deferred in SD-187, without advancing SD-191's deferred new-subject carve-out or SD-192's transitions.

> Yes. Reuse only for the same tenure, protocol and scope.

- **SD-195:** Bind the release to the exact source subject tenure, legacy protocol and resolved scope it approved. A change to any of those requires fresh approval. One still-applicable release can support both promotion and a later carve-out of the same scope.

The decisions apply to the shadow cycle. No admitted record changes.

**121. L8i shadow ruleset activation (2026-11-13).** After an old-format replay discriminator, the stakeholder answered whether L8i may qualify mode inheritance with a distinct system ruleset selected at signed shadow-fixture genesis.

> Yes. Use a distinct ruleset for new shadow fixtures and defer existing-ledger upgrades.

- **SD-196:** The new inheritance rule is scoped to a distinct ledger-bound system ruleset on newly approved shadow fixture genesis. Existing ledger prefixes retain their own rules. Existing-ledger upgrades stay with the `RULESET_ADOPTION` owner. The decision neither widens F1 nor authorizes any real-ledger action.

No admitted record changes.

**122. Exact L8i Claude recheck authorization (2026-11-13).** After the previous automatic approval rejection, the stakeholder authorized this exact review and conditioned the build on an independent PASS.

> Yes. I authorize sending the frozen L8i draft at eb3cd0a3 and the SSDS source needed for its review to the configured Claude service through the read-only CLI. Continue with the build once the independent recheck passes.

- **SD-197:** The read-only CLI may send the exact frozen draft at `eb3cd0a3` and necessary SSDS source to its configured Claude service. This records the review authorization and a conditional instruction to build. It does not itself record a review verdict, implementation acceptance or production authorization.

No admitted record changes.

**123. L8i repaired-draft Claude review authorization (2026-11-13).** The question named draft commit `c0fe729e` (SHA-256 `fe05f254cd3008b6fd58a679770f334e6991a9d58de254494f55eaae29297e97`) and asked whether the read-only Claude CLI could send that exact revision and necessary SSDS source to the configured service. The stakeholder replied:

> Yes, authorize this exact revised draft and necessary source.

- **SD-198:** Authorizes that exact revision and necessary source for the read-only recheck. The later clarification at `10f12839` is outside the named payload. SD-197's build condition remains in force.

No admitted record changes.

**124. L8i revision-160 Claude recheck and future questions (2026-11-13).** The question named draft commit `de5dbfae` and asked about sending it and the SSDS source needed for its narrow recheck to the configured Claude service through the read-only CLI. The stakeholder replied:

> Yes I authorize. Don't ask again unless it is a genuine design decision that you are unsure of.

- **SD-199:** Authorizes the named read-only recheck and directs that routine choices proceed under standing authority. The build remains conditional on the independent recheck under SD-197.

No admitted record changes.

**125. L8j stale signed reconstruction status after a scope break (2026-11-14).** The question asked whether Admission should refuse a signed status proposal whose subject’s scope changes and returns to the exact same triple before Admission. The stakeholder replied:

> Refuse and require fresh signature (Recommended)

- **SD-200:** An exact triple recurring after a scope break does not authorize an earlier signed L8j request. Refuse it at Admission and require a freshly signed request based in the current uninterrupted effective subject scope.

No admitted record changes.

**126. L8k, L8l and L8n owner decisions (2026-11-13).** The stakeholder accepted the four recommendations in the handoff and clarified the shared fixture and recovery requirements:

> Yes to all four recommendations. Use the shared signed shadow-fixture ruleset for L8k and L8n, and require fresh human approval for recovery of a human AMEND. Continue autonomously and leave any new design questions to the end.

- **SD-201:** Require an applicable exact whole-subject release from the original legacy process before a whole-subject departure from LEGACY(p) to a distinct non-NATIVE mode, including LEGACY(q).
- **SD-202:** Permit an otherwise legal non-NATIVE unit-move carrier frame before transition approval and release; enforce both at integration. Activate L8k and L8n through one distinct system ID at signed shadow-fixture genesis, preserving historical systems. Existing-ledger upgrades remain with RULESET_ADOPTION.
- **SD-203:** A clean CONTRACT with an independently uncleared exact same-path, same-blob offer match may take staged independent review. Keep the no-match clean CONTRACT one-request path. An affected atomic COORDINATE or human AMEND waits for independent offer clearance or a change that removes the match.
- **SD-204:** A fenced or late human AMEND requires fresh human approval for recovery. The historically bound plan remains the plan scope.

No admitted record changes.

**127. Pinned cross-family recheck and continuation (2026-11-14).** The stakeholder replied:

> Yes, I authorize sending 2036dbf3 and the SSDS source needed for the cross-family recheck to Claude through the read-only CLI. Then continue L8l and L8n autonomously and leave any new design questions to the end.

- **SD-205:** Authorizes review egress for the exact candidate `2036dbf3be6f7530727a585dd5efd1f50072f752` and necessary SSDS source through the read-only Claude CLI. Existing step-specific qualification boundaries stay in force.

No admitted record changes.

**128. L8l named-offer dependency context (2026-11-14).** Claude's cross-family review of L8l candidate `15ec4f3c6eb9b6fdc378b8d96cf13a758401fa9e` raised a SERIOUS CHALLENGE. Manual §18.1 says only that records judging a named offer's content "take the conservative widening of §4.5 from the offer's base". It does not settle the widened context's revision anchor, class set, seed, failure route or scope, and the candidate had settled each of them without a decision. The review recommended reading the widening as one over the dependency set, anchored at the judge's frame. The stakeholder replied:

> I accept your SC challenge.

> I mean your recommendation.

- **SD-206:** Read §18.1's widening as widening the dependency set from the offer's base, not as pinning that base's revisions. The offer's base fixes what its unrecorded author changed and so which units widen; §4.5 widening addresses dependency uncertainty only.
  - (a) Seed `closure(S, R)` at the units of the offered change (offer base to offered commit) that the carrier takes. R is all five dependency classes, since the author's unrecorded reads are unrestricted.
  - (b) Each record that judges named-offer content takes the widened units into its implicit content context at the revisions it judged, in its own frame. Only completeness judgments current in that frame, complete for every class in R, bound the closure. Later changes inside the closure make the judgment non-current by ordinary currency.
  - (c) The §16.5 review brief shows, for each named offer, the widened context's difference between the offer base and the judged frame, the offer's changes the carrier did not take, and any disagreement between two named offers' contexts. A PASS is then an informed revalidation and still needs §5.10 independence and, for unknown authors, a human.
  - (d) A moved or challenged context leaves the carrier waiting on an unmet predicate for a fresh judgment, as an ordinary stale review does. It does not end the iteration. The `STALE_RETAINED` merit refusal stays only for §8.3 step 7's judged-content mismatch.
  - (e) The context applies to the carrier's REVIEW and CONFORMANCE and to a subject judgment whose subject includes an offered path. A deletion is matched through its region in the base.
  - The Manual text stands. This supersedes the L8l detailing draft's offer-base reading; the fixture at `338a1e58` implements that earlier reading until it is rebuilt.

No admitted record changes.

**129. SD-206 (d) corrected to the ordinary lost-review route (2026-11-15).** While implementing SD-206, Claude found that (d)'s premise was false. Under Manual §10.3 an answered judgment obligation is never dispatched again, and only the judgment's author or the owner may supersede it. Under §10.4 and the catalogue route statement, a passing `REVIEW(X)` that stops being current ends a principal's CONTRACT iteration and sends an item obligation to REVALIDATE. A literal wait would leave a pending carrier depending on a non-current judgment with no ready or waiting route, which the Manual names a defect. Claude raised this as a SERIOUS CHALLENGE and proposed routing (d) through the ordinary lost-review route, or alternatively amending §10.3. The stakeholder replied:

> Ordinary lost-review route

- **SD-207:** Replaces SD-206 (d). A judgment whose named-offer context has moved, or whose bounding completeness judgment no longer bounds for a reason other than a pending challenge, is a lost review on the ordinary route: it ends a principal's CONTRACT iteration and derives `REVALIDATE` for an item obligation's review. A pending (blocking, unadjudicated) challenge on a bounding completeness judgment is a wait, as a pending challenge on the review itself is. Admission's `STALE_RETAINED` refusal stays only for §8.3 step 7's judged-content mismatch; movement before the judgment refuses nothing. SD-206 (a), (b), (c) and (e) stand, and the Manual text stands.

No admitted record changes.

**130. Three readings of SD-206 and SD-207 confirmed (2026-11-15).** Both review families passed the rebuild at `326305b3`. Claude asked the stakeholder about three readings the implementation had made, recommended an answer for each, and recommended integrating the result. The stakeholder replied:

> Yes, apply all four

- **SD-208:**
  - (1) The window stays judged. Each judgment's named-offer context is anchored at the ledger head just before its admission, which Admission and replay read alike. Movement between a reviewer task's issue and the judgment's admission is therefore judged. The §16.5 brief says so in a "Named-offer judgment window" section. Binding the context to the issue position is not adopted. It would need Admission's frame supports to see the request's envelope objects, and the attempt made Admission and replay disagree. Reopen this if a later layer needs judgments bound at issue.
  - (2) Under SD-207, only a pending challenge on the bounding completeness judgment itself is a wait. A blocking challenge on a record premise of that judgment fails the bound, because a bound requires its record premises to be current. The review is then lost on the ordinary route even when nothing moved. That is how a review's own challenged record premise is already treated.
  - (3) A carrier takes an offered change at every path where the offer changed something and the carrier also changed something, whatever the carrier's final content. An edited, reverted or deleted take widens the context as an exact take does. The brief names those paths as edited by the carrier, and "not taken" means a path the carrier left untouched.
  - (4) The rebuild is integrated: this record, the review reports under `qualification/ssds80/` and the code are committed together, and local `codex/l8-next` is fast-forwarded to that commit. Nothing is pushed, and release state does not change.

No admitted record changes.

**131. Consecutive human AMENDs remain fail-closed (2026-11-15).** The question was whether, after one human AMEND, the next human carrier in the same S-1 chain should wait for the plan to be re-accepted. The stakeholder replied:

> Keep it fail-closed

- **SD-209:** `carrier_pair` keeps requiring a current `ACCEPTED` plan acceptance naming the plan's current Objective revision. After a plan change, the next human carrier in the chain waits for an independent `PLAN_ACCEPT`. This differs deliberately from the agent principal route (R118). Revisit it at L9 if real chains need consecutive human AMENDs.

No admitted record changes.

**132. L8m's Stage S batch 8 answered (C42-C48; 2026-11-15).** Codex (`gpt-6-astra`) drafted batch 8 of the gate-lift round under SD-188 at `cb55780a617d878f2c170339e7a0481d5359db81`: S-18 to S-23, the per-attention outcome table with 196 model cases, G2 workplan revision 8 (proposed) and questions C42-C48. The draft raised SC-S18 (PC-1) and SC-S19 (PC-4, PC-5), and made C44 and C45 wait for a Manual amendment. Claude's cross-family review (`qualification/ssds80/L8M-STAGE-S-REVIEW-CB55780A-CLAUDE.md`, commit `4f25321c`) passed it as a proposal and recommended differently on two points: C44 and C45 as register readings with no Manual-amendment precondition, and C46 keeping `REDIRECT` refused, which shrinks C43. Claude asked: "Accept C42–C48 as recommended, taking Claude's view where it differs?" The stakeholder replied:

> Accept as recommended

- **SD-210 (C42):** S-19's table is adopted for the nine SD-188 attentions, with `REDIRECT` refused as SD-214 decides. Per typed attention, the first in-force authenticated human answer counts. Only its author may replace it, by an explicit supersession of exactly that answer: the author's route is catalogue R8's, and excluding every other route, R8's owner adjudication included, is this decision's choice. Two answers to one attention in one request refuse the request's human decisions. `ACCEPT` and `REJECT` stay refused for the new kinds; an answer closes only the attention, never the underlying work. The PEM, fence and late-publication rules are unchanged. This is the answer semantics SD-188 asked for, so SC-S18 (survey C's PC-1, routed by SD-188) is resolved by it, once built.
- **SD-211 (C43):** an in-place schema-1 change: `HUMAN_DECISION.fields.content_ref`, a digest of a retained, secret-checked content object, required for `ANSWER` and absent otherwise. No `redirect` member is added. It stays gated until L8m's consumers are built, and the L1c closed-object audit and refusal mappings come with L8m's detailing.
- **SD-212 (C44):** an attention answer and an adjudication or coordination decision stay separate typed records. A `HUMAN_DECISION` reaches its report through its attention's target, which is how Manual §15.2's resolving record is read together with §15.6's A8 rule. A blocking report's task resumes as a new attempt only after every decision it needs is in force. This is a register reading under SD-188, not conditional on a Manual amendment; a Manual wording clarification may come with a later amendment batch.
- **SD-213 (C45):** after a human answer, a persisting condition (no eligible judge, an unowned offer disagreement, F-e's, a spent `INTAKE` budget's) stays visible and `WAITING` on its real remedy, with the answer shown. It is neither closed for good nor re-asked. Its ending removes it, and a later return is a new occurrence. Answering lifts R145's and R147's interim waits only once L8m is built, never the underlying impossibility or budget. This is a register reading of Manual §5.10 (f), (h)(4) and §15.6 under SD-188, with no Manual-amendment precondition. With SD-212 it resolves SC-S19.
- **SD-214 (C46):** `REDIRECT` stays refused (`OBLIGATION_OUTCOME_INVALID`) for every attention, until a design gives it a route of its own.
- **SD-215 (C47):** a merged entry is answered by one signed request carrying one `HUMAN_DECISION` per listed member, with an outcome allowed for every member. Any refused member refuses all of the request's human decisions. There is no multi-target record and no wildcard.
- **SD-216 (C48):** a new attention's identity is keyed on its typed source event, or on the condition and its occurrence, without display materiality or the routing plan. This is an identity change for opt-in fixtures only: affected fixtures are rebuilt, and no real ledger or old target id is rewritten. The PEM, fence and late identities are unchanged.
- **The rows.** G2 workplan revision 8's rows are accepted as amended by SD-210 to SD-216, on the exact text that a bounded GPT-family check of that application passes. Until then they govern no Stage D step. *[Applied: Codex Astra's check returned NO-PASS on one attribution (B1), Claude repaired it in `33c646f1`, and the recheck passed; the rows bind on G2 workplan blob `85cde2b6` at that commit.]* R92, R145, R147 and F1 stay in force until L8m is detailed and built.

No admitted record changes.

**133. L8m detailing's two scope questions answered (C49, C50; 2026-11-15).** Claude drafted L8m's detailing (`workplans/active/SSDS-8.0-G2-L8M-DETAILING-DRAFT.md`, readings R181-R192) at `75a9129b`. Both families' checks returned NO-PASS with no SERIOUS CHALLENGE (`qualification/ssds80/L8M-DETAILING-CHECK-75A9129B-CODEX.md`, `-CLAUDE.md`), and Claude repaired the draft as revision 1 at `48edb5ee`. Two parts of the accepted scope had no realization the author could choose, so Claude asked two questions in the session's question dialog, each with a recommended option:

- "C49, L8m merged entries: no record kind represents a principal's §15.6 merge, so C-G5's merged inspector entries can't be built from the authorized forms. The answer side SD-215 asks for (one human decision per attention, all refused together) already holds. How should C-G5's merge part be handled?"

> Defer the merge (Recommended)

  The options shown were "Defer the merge (Recommended)": "L8m keeps SD-215's answer side. The merge record and its shared-outcome display move to a later design round for §15.6's principal actions (merge, annotation, upgrade), disclosed at L10. C-G5 is recorded as partly closed."; and "Design a merge record now": "Add a new closed record kind for a principal's merge inside L8m. This needs a Stage S batch and your acceptance before L8m can be built."

- "C50, L8m blocking suspension: nothing in production suspends a task when it raises a blocking report, so SD-212's resumption rule has nothing to act on. How should that be handled?"

> Carry to L9 (Recommended)

  The options shown were "Carry to L9 (Recommended)": "L8m builds the resumption rule and the Dispatcher's resume gate, tested with a directly recorded suspension. The suspension trigger, re-suspension after an answer's loss and new-attempt execution go to L9's Dispatcher work, disclosed at L10."; and "Build suspension in L8m": "Add the Dispatcher's suspension behaviour in L8m. This is new runtime behaviour, a larger build, and needs a detailing of its own."

- **SD-217 (C49):** L8m keeps SD-215's answer side: one `HUMAN_DECISION` per attention, with any refused one refusing all of the request's human decisions, which Admission's whole-request rejection already gives. The principal's merge record and the shared-outcome display for a merged entry move to a later design round for §15.6's principal actions (merge, annotation, upgrade), disclosed at L10. C-G5 is recorded as partly closed: per-kind outcomes and effects are shown, but there is no merge.
- **SD-218 (C50):** L8m builds SD-212's resumption predicate and the Dispatcher's resume gate, tested with a directly journaled suspension. The suspension trigger, re-suspension after an answer's loss and the new attempt's execution go to L9's Dispatcher real-owner work, disclosed at L10. Until then, SD-212's resumption clause is not reported as realized end to end.

No admitted record changes.

**134. SERIOUS CHALLENGE SC1 on L8m's build (2026-11-16).** Claude built L8m on scratch branch `claude/l8m-build` against the detailing's revision 4 (readings R181-R192). Codex Astra's build review of `1b2ee224` (`qualification/ssds80/L8M-BUILD-REVIEW-1B2EE224-CODEX.md`) returned NO-PASS and raised SERIOUS CHALLENGE SC1 against R189: R189 defines a blocking report by `fields.blocking` alone, while Manual §15.1 and catalogue §3.4 say a Serious Challenge always blocks, and the schema admits `serious: true, blocking: false`. Codex showed, through signed `/3` Admission and the journal's methods, a task resuming while such a challenge's `ADJUDICATE` and attention were open. Claude asked in the session's question dialog:

- "SERIOUS CHALLENGE SC1 (Codex, L8m build review): R189 counts a report as blocking only when its `blocking` flag is true. Manual §15.1 and catalogue §3.4 say a Serious Challenge always blocks, and Admission today accepts a challenge with `serious: true, blocking: false`. Codex showed that such a challenge, admitted through signed `/3` Admission, lets a suspended task resume while its `ADJUDICATE` and attention are open. How should it be resolved?"

> Amend R189 (Recommended)

  The options shown were "Amend R189 (Recommended)": "A detailing revision 5: a task's blocking reports also include every acting serious challenge bound to it, whatever its flag. Built in the /3 resumption predicate, with a test of Codex's counterexample. Every-system behaviour is unchanged: the schema accepting serious+non-blocking, and State.status1 reading `blocking` alone, are recorded as pre-existing divergences and disclosed to L10. Then a Codex recheck."; "Amend R189 and Admission": "As the first option, plus refusing a serious challenge with `blocking: false` at Admission on every system. That is a new every-system refusal outside L8m's scope: it needs its own detailing and checks before the build continues."; and "Fix upstream first": "Keep R189 literal and treat the inconsistent flags as a defect owned upstream (Admission or State.status1). L8m's build stops until that owner is repaired."

- **SD-219 (SC1):** R189 is amended by the L8m detailing's revision 5: a blocking report of task `t` is a report or challenge record bound to `t` whose `fields.blocking` is true, or an acting `CHALLENGE` bound to `t` whose `fields.serious` is true, whatever its `blocking` flag (Manual §15.1: a Serious Challenge always blocks). It is built in the `ssds-rules/3` resumption predicate with a signed test of the counterexample, and rechecked by Codex. Every-system behaviour is unchanged: the schema's acceptance of `serious: true, blocking: false` and `State.status1`'s reading of `blocking` alone are pre-existing divergences from §15.1, recorded and disclosed at L10. SC1 is resolved by this amendment once built and rechecked.

No admitted record changes.

**135. R192's signed T1 cells for two kinds (2026-11-16).** Codex Astra's bounded recheck of the L8m build at `bdb4d064` (`qualification/ssds80/L8M-BUILD-RECHECK-BDB4D064-CODEX.md`) found SC1 resolved and B2 and N1 closed, but kept B1 open, its second NO-PASS on the same test-coverage mechanism: R192 asks for every kind's outcome cells through real signed Admission. Claude repaired what was reachable at `87bd402c`: signed cells for nine of the eleven kinds, with every outcome's effect. Two remained, and Claude asked in the session's question dialog:

- "L8m build, Codex recheck B1 (its second NO-PASS on the same test-coverage mechanism): R192 asks for every kind's outcome cells through real signed Admission. Nine of the eleven kinds now have signed cells. The integrity floor can't: an INTEGRITY_HALT stops the signed path. The disagreement floor would need the step-9 realization and assessment machinery through Admission, which no signed fixture builds. Both are tested through the real Admission owners on hand-built chains, with every outcome's effect. How should these two be handled?"

> Accept, recorded (Recommended)

  The options shown were "Accept, recorded (Recommended)": "Record a qualification of R192's T1 for those two kinds (a detailing revision 6 note and a stakeholder item): integrity is unreachable through signed Admission, and disagreement stays derivation-level until a signed step-9 fixture exists, disclosed at L10. Then a bounded Codex recheck of the repair."; and "Build a signed disagreement": "Build a signed /3 fixture for the disagreement floor (runner realizations and assessments through Admission) before Codex's recheck. A larger test build; the integrity floor stays recorded as unreachable."

- **SD-220 (R192, T1):** R192's T1 is qualified for two kinds. The integrity floor's cells are tested through the real step-3 and step-7 owners on a hand-built chain, because an `INTEGRITY_HALT` stops the signed path itself. The disagreement floor's cells are tested the same way until a signed fixture builds a §6.8 counting D1/D2 failure through the step-9 realization and assessment machinery, which is disclosed at L10 as owed. Each of their admitted cells' effects is tested for every allowed outcome. The other nine kinds keep T1's signed requirement, which the build meets.

  *Correction, 2026-11-16 (Claude):* two coverage statements were not yet true when this decision was taken: this item's opening "signed cells for nine of the eleven kinds, with every outcome's effect" and "which the build meets" above. Both families' rechecks of `391c51f6` (`qualification/ssds80/L8M-BUILD-RECHECK-391C51F6-CODEX.md`, `-CLAUDE.md`) found the signed tests of F-e, a spent budget and the unowned offer admitting `ACKNOWLEDGE` only, with `ANSWER` tried only as a second answer. The first signed `ANSWER` cells were added after those rechecks. The decision itself, and the question and answer above, are unchanged.

No admitted record changes.

**136. C39's Stage S round: SERIOUS CHALLENGE SC-S24 and the review gap (2026-11-17).** Starting the Stage S round SD-190 asked for, Claude found that C39's premise ("Catalogue §10.2 and §18.4 and GR14 make such an `ADMISSION` entry an intake object") left out Manual §18.1 (intake is over content "not produced by an admitted request") and §1.8 (an item writes unowned content through its write scope), and raised SERIOUS CHALLENGE SC-S24 (`qualification/ssds80/GATE-LIFT-STAGE-S-ROUND-SSDS-8.0.md`, batch 9). A same-family adversarial check found it sound with corrections (`qualification/ssds80/C39-SC-S24-CHECK-CLAUDE.md`), among them a gap in review coverage. Claude asked in the session's question dialog:

- "C51 (SERIOUS CHALLENGE SC-S24): SD-190 makes an admitted integration that adds files no unit owns an intake object. But Manual §18.1 limits intake to content not produced by an admitted request, and §1.8 lets an item write such files through its write scope; C39 cited neither. Keep SD-190, or replace it?"

> Replace SD-190 (Recommended)

  The options shown were "Replace SD-190 (Recommended)": "Option B: an integration's unowned files are its own work, not intake. Nothing is built; today's behaviour becomes the rule; the waiting A-G25 part closes. The files stay UNCLASSIFIED and out of governing use (§18.5)."; and "Keep SD-190": "Option A: draft S-24 with a new {admission} target and identity type (schema confirmation needed), a §18.1 clarification, S-3's human disposition step per such integration, then an L8o detailing and build."

- "F-S24a: Manual §13.3 requires a REVIEW only when D4 units change, so an item that writes only files no unit owns may carry no review at all. Either way C51 goes, that content can reach the tree unreviewed (though excluded from governing use). What should happen?"

> Later amendment batch (Recommended)

  The options shown were "Later amendment batch (Recommended)": "Record it as a question for the next Manual amendment batch (for example: an item writing unowned content owes a REVIEW). Disclosed at L10 meanwhile; nothing changes now."; and "Accept as is": "Record that unreviewed unowned content is acceptable because §18.5 keeps it out of governing use; disclose at L10."

- **SD-221 (C51, SC-S24):** SD-190 is replaced. An `ADMISSION` entry is not an intake object, whatever paths its change gives `ssds.unclassified`: an admitted integration's uncovered content is its own admitted work (Manual §18.1, §1.8). It stays `UNCLASSIFIED` and excluded from governing use (§18.5) until an ordinary change declares a unit over it. Catalogue §10.2's and §18.4's "uncovered or foreign observed change" is read as an observed (absorbed) change whose uncovered paths are flagged (GR14, GR2), a register reading with no row change to S-2. The Phase G plan's aside and its §6 line naming an `ADMISSION` entry are superseded. Today's behaviour, no `INTAKE` for such an entry, is the settled behaviour, not an interim deviation, and the gate-lift plan's waiting A-G25 part closes with no part built. SC-S24 is resolved by this decision.
- **SD-222 (F-S24a):** that an item whose change writes only unowned content may owe no `REVIEW` (Manual §13.3) goes as a question to the next Manual amendment batch, for example whether such an item owes a `REVIEW`. It is disclosed at L10 meanwhile, and nothing changes now. The related D4 lead F-S24b (`derivation/judgment.py` builds `W` from the units a write scope names, so a unit covered only by a path term may fall out of a review's judged content) is the author's to probe and route; it is not decided here.

No admitted record changes.

**137. F-S24b's repair: SERIOUS CHALLENGE SC-F1 (2026-11-19).** Repairing F-S24b (`derivation/judgment.py`, a review's judged content `W` under path-scoped write scopes; `qualification/ssds80/F-S24B-REPAIR-SSDS-8.0.md`), Claude raised SERIOUS CHALLENGE SC-F1 against Manual §5.10 (b) and §1.8, which a same-family check first found: the Manual never says how `ssds.unclassified`, or a unit whose declaration the work removed, enters `W`. Five same-family rounds, over six repair revisions, each found another side of that question (corrected 2026-11-19 after Codex's review, N2; it read "Six same-family rounds"). Claude asked in the session's question dialog:

- "SC-F1 (SERIOUS CHALLENGE against Manual §5.10(b)/§1.8): the Manual never says how unowned content or a removed unit enters a review's judged content W. The F-S24b repair holds a fail-closed D4 interim (such makers are counted as authors; reach unchanged). Where should SC-F1 go?"

> Later batch, keep interim (Recommended)

  The options shown were "Later batch, keep interim (Recommended)": "Route SC-F1 to the later Manual amendment batch with SD-222; keep the fail-closed interim and disclose it at L10. The gate-lift continues meanwhile."; "Amend the Manual now": "Open a Manual amendment round for §5.10(b)/§1.8 before L10; the gate-lift waits on it at L10."; and "Accept interim as the rule": "Treat the fail-closed interim as the settled reading, with no Manual amendment; record it as a stakeholder decision."

- **SD-223 (SC-F1):** SC-F1 goes to the later Manual amendment batch with SD-222, as the question of how unowned content and a unit whose declaration the work removed enter a judgment's `W` (§5.10 (b), §1.8). The repair record's fail-closed D4 interim holds meanwhile: neither enters `W` unless the scope names it, and the makers of the work's changes to such content within the scope are counted among the authors (a change with no recorded maker as of unknown authors). The interim is disclosed at L10, with the repair record's stated readings (R2 with the bytes deleted, N2, O1 and the partial-scope over-count). SC-F1 stays open until that batch; the gate-lift continues. The interim is not thereby accepted as the Manual's reading, and F-S24b's repair still owes its full mutant run, its full suite and one GPT-family review.

The same dialog also asked whether to fast-forward the local `codex/l8-next` and `ssds-8.0-graph-native-architecture` from `af5a2c42` to `245f2b51`, C39's closed round. The answer was "Yes, fast-forward both (Recommended)". Both were fast-forwarded, and nothing was pushed.

No admitted record changes.

**138. L9's split: C52, an integrated target's `scope` (2026-11-20).** The gate-lift plan's revision 179 (§4.11)
split L9 from three read-only surveys. Its same-family check was NO-PASS on one blocker, which was repaired, and the
recheck PASSED. Claude asked in the session's question dialog:

- "C52 (L9c): a review of an integrated item names its target by the item's work key and integration positions. The schema also allows an optional `scope` there, but only as plain unit names, while a contract's write scope can hold prefixes and nested paths. No such review has ever been admissible, so no ledger holds one. How should an `ITEM` target's `scope` work?"

> Omit it, derive W (Recommended)

  The options shown were "Omit it, derive W (Recommended)": "An ITEM target carries no scope; the judged work W is derived from the item's own work, as F-S24c did for the binding. A target giving a scope is refused. No schema widening, and no admitted record changes meaning, since none exists."; and "Widen the grammar": "Allow prefixes and nested paths in `scope`, and refuse a scope that differs from the item revision's write scope (N1). This is an in-place change to schema 1."

- **SD-224 (C52):** an `ITEM` integrated target carries no `scope`. Its judgment's `W` is derived from the item's own work (§5.10 (b)), and a `REVIEW` whose `ITEM` target gives a `scope` is refused. Schema 1's grammar is not widened. Because no `REVIEW` of an integrated target has ever been admissible, refusing the member changes the meaning of no admitted record. N1 (a given scope checked against the item revision's write scope) has nothing left to check for `ITEM`. The scope's meaning on `JOINT_INVARIANT` and `HIGH_CONSEQUENCE` targets remains a reading for L9c.

The same dialog also asked whether to fast-forward the local `codex/l8-next` and `ssds-8.0-graph-native-architecture` from `50a8b284` to `1232260e`, revision 179's closed check. The answer was "Yes, fast-forward both (Recommended)". Both were fast-forwarded, and nothing was pushed.

No admitted record changes.

**139. L9f: SERIOUS CHALLENGE SC-L9f-1 (2026-11-20).** The same-family check of Stage S batch 10's draft (S-25 to
S-28) found, and confirmed by a probe through the real Admission on a fixture ledger, that a memory uncertainty's
cause can change between a passing `REVIEW(X)` and `X`'s integration, and the integration is then accepted carrying
an uncertainty no judgment recorded (Manual §16.11 (g)). The author reran the probe. Claude asked in the session's
question dialog:

- "SERIOUS CHALLENGE SC-L9f-1, confirmed by a probe through the real Admission on a fixture ledger. A review accepted a memory uncertainty with cause NO_ACCEPTED_PUBLICATION. A publication then changed the cause to UNPARSEABLE, and the integration was accepted carrying an uncertainty no judgment recorded. Manual §16.11 (g) forbids that ('no permissive effect ... before the uncertainty is accepted'), but the accepted register's template 5 checks only when the review is admitted. Shadow ledgers only: F1 refuses all of it on real ledgers. How should it be routed?"

> Fail-closed interim now (Recommended)

  The options shown were "Fail-closed interim now (Recommended)": "Build a D4 interim: refuse, as a non-merit wait, an integration whose result's current uncertainty no passing review it relies on recorded, so X stays pending until a review records the current cause. It only refuses more. The register change itself (S-28, option A) comes with batch 10's questions. Disclosed at L10."; and "Disclose only, decide in batch": "Change no code now. Record SC-L9f-1, disclose it at L10, and let batch 10's S-28 question decide the fix. The gap stays open on shadow ledgers meanwhile."

- **SD-225 (SC-L9f-1):** a fail-closed D4 interim is built now, with L9b (`qualification/ssds80/L9B-REPAIR-SSDS-8.0.md`, item 5): a passing review of `X` that does not record the memory uncertainty `X`'s current result states on route 1 neither discharges `REVIEW(X)` nor stays current, so the integration is refused as a non-merit wait and the review's revalidation is derived. It is disclosed at L10. SC-L9f-1 stays open: its owner is the G2 register's S-10 row (template 5) and the gate-lift plan's L2e reading, and Stage S batch 10's S-28 proposes the register change with its question. The interim is not thereby accepted as the register's reading.

No admitted record changes.

**140. L9's first tranche: SERIOUS CHALLENGE SC-L9T1-1 (2026-11-20).** Codex Astra's GPT-family review of the frozen
candidate `2cb1889b` (`qualification/ssds80/L9-T1-REVIEW-2CB1889B-CODEX.md`) returned NO-PASS and raised SC-L9T1-1
from Stage S batch 10's T1: Manual §31.1's G4 row requires, per subject, "demonstrated rollback (§19.7)", while
§19.1 and §32.2 give a subject cut over from `UNGOVERNED` no rollback. Claude asked in the session's question dialog:

- "SERIOUS CHALLENGE SC-L9T1-1, from Codex's review of the L9 tranche: Manual §31.1's G4 gate needs 'demonstrated rollback (§19.7)' per subject, but §19.1 and §32.2 give a subject cut over from UNGOVERNED no rollback, so such a subject could never pass G4. Nothing in L9 enacts G4, but it decides whether a cutover from UNGOVERNED can ever be qualified. How should it go?"

> Later Manual batch (Recommended)

  The options shown were "Later Manual batch (Recommended)": "Route it to the later Manual amendment batch with SC-F1 and SD-222, keeping today's text as the baseline. 7a/7b may still build fixture cutovers from UNGOVERNED, marked as never G4-qualifiable under the current text, and disclosed at L10."; "Record: no G4 for them": "Decide now that a subject cut over from UNGOVERNED is permanently outside G4 (it can never be qualified), recorded as your reading of §31.1 with no amendment. Batch 10 and 7b state it as settled."; and "Amend the Manual now": "Open a Manual amendment for §19.1/§31.1 before 7a/7b, for example requiring such a subject to pass through LEGACY first. 7a/7b's UNGOVERNED cutover cases wait on it."

- **SD-226 (SC-L9T1-1):** SC-L9T1-1 goes to the later Manual amendment batch with SC-F1 and SD-222, as the question of whether a subject cut over from `UNGOVERNED` can meet G4's per-subject demonstrated rollback (§31.1, §19.1, §19.7, §32.2). Today's text stays the baseline. Phase G steps 7a and 7b may build fixture cutovers from `UNGOVERNED`, marked as never G4-qualifiable under the current text, and L10 discloses it. SC-L9T1-1 stays open until that batch; the gate-lift continues. Nothing here is a G4 decision.

No admitted record changes.

**141. Stage S batch 10 decided: C53-C58 (2026-11-20).** Batch 10 (S-25 to S-28,
`qualification/ssds80/GATE-LIFT-STAGE-S-ROUND-SSDS-8.0.md`) was checked by the same family and twice by Codex Astra
(`L9-T1-REVIEW-2CB1889B-CODEX.md`, `L9-T1-RECHECK-C49CBCE5-CODEX.md`), each NO-PASS repaired, the last repair checked
by the same family (PASS at `f53b90b3`). Claude asked in the session's question dialog, each with the recommendation
first:

- "C58, SERIOUS CHALLENGE SC-L9f-1: ... How should the register (template 5, the S-10 row) change?" Options: "Option A: adopt the interim (Recommended)"; "Option A plus a list member"; "Keep the interim, decide later".

> Option A: adopt the interim (Recommended)

- "C53, the cutover and rollback record forms (S-25, the confirmations SD-187 left for later). ... Which?" Options: "All as recommended (Recommended)"; "Forms; repository baseline"; "Forms; any accepted LEGACY".

> All as recommended (Recommended)

- "C54, which ledger rules version carries Phase G steps 7a and 7b (cutover and rollback)? ..." Options: "New system ID (Recommended)"; "Widen ssds-rules/3".

> New system ID (Recommended)

- "C55, cutover condition 6, 'the human-gated cutover decision' (S-26): what is the decision?" Options: "The signed record (Recommended)"; "A separate cutover gate".

> The signed record (Recommended)

- "C56, who may record a rollback out of NATIVE (Manual §19.1 says only 'a human-gated record')?" Options: "The cutover holders (Recommended)"; "Any registered human".

> The cutover holders (Recommended)

- "C57, cutover condition 2 (S-27): ... Which?" Options: "All as recommended (Recommended)"; "Recommended, but (d) needs one".

> All as recommended (Recommended)

  The full question texts and option descriptions are in the session's dialog; their content is the questions draft
  (`scratch-l9-2026-11-20/l9f/questions-draft.md`, revision 4) as batch 10 states it.

- **SD-227 (C58, SC-L9f-1):** option A. Template 5 is re-read at integration against the passing reviews the
  integration relies on, exactly as SD-225's interim built it: a passing review of `X` that does not record the
  memory uncertainty `X`'s current result states on route 1 neither discharges `REVIEW(X)` nor stays current, and the
  integration is refused `OBLIGATION_PREDICATE_UNMET`; for an item's candidate `REVALIDATE(review)` is derived, whose
  re-review records the current cause, and for a principal's `CONTRACT` candidate `X` ends "4 review lost" once every
  passing review is lost. A result stating no current uncertainty integrates; route 2 and C7 are unchanged. An
  item-level review carries only the work it judges, so the single-object `memory_uncertainty` stands. The accepted
  L2e reading is re-decided accordingly. The G2 register's S-10 row changes in a G2 workplan revision; SC-L9f-1
  closes when that revision is accepted.
- **SD-228 (C53, S-25):** the shared `NATIVE` record forms as batch 10 recommends: into `NATIVE`
  `{subject | unit, from, to, quiescence}`, out of it `{subject | unit, from, to, baseline}`; `quiescence` a list,
  possibly empty, of `{run: {kind: WORKPLAN | BRANCH | TASK, locator}, disposition: DRAINED | PINNED | MIGRATED}`, no
  run twice; `baseline` `{protocol, public_source | NONE, recovery}`, its `protocol` the target `LEGACY(p)`'s; Phase G
  6b's `{subject, mode}` kept for non-`NATIVE` subject moves. The policy key `[domains.<D>] reconstruction_minimum`,
  one status token, absent meaning Manual §0.6's default. A subject rolls back only to its own pre-cutover
  `LEGACY(p)`; a unit goes into any `LEGACY(p)` subject unless it entered `NATIVE` from `UNGOVERNED` (provisional on
  SC-L9T1-1). These are in-place schema-1 and policy-schema-1 changes, confirmed here as SD-187's "later" items. T2
  (a subject `NATIVE` at genesis then has no rollback) goes to the later Manual batch.
- **SD-229 (C54):** Phase G steps 7a and 7b are carried by a new system ID at signed fixture genesis, as SD-196 and
  SD-202 did; earlier systems keep their refusals, existing-ledger upgrades stay with `RULESET_ADOPTION`, and F1 is
  not widened. The ID's name is the detailing's.
- **SD-230 (C55, S-26):** the designated human's signed cutover `MODE_TRANSITION` is condition 6's cutover decision
  and condition 5's attestation; "the cutover gate" is read as the native subject's ordinary gates; §31.1's G4 human
  approval is condition 6, and its project approval stays the stakeholder's, outside SSDS.
- **SD-231 (C56):** a rollback out of `NATIVE` is recorded by the subject's domain `cutover_holders` (for a unit,
  those of the `NATIVE` subject it leaves); with none designated it is refused.
- **SD-232 (C57, S-27):** condition 2, literally: (a) only `MIGRATION`-class equivalences count; (b) one equivalence on
  the subject itself, from its pre-cutover revision to its native one; (c) "a separately governed change" is a change
  other than the carrier, failing closed; (d) a carrier with an unchanged tree meets condition 2 with no equivalence,
  a proposal decided here, not owner text. W3's wording goes to the later Manual batch.

No admitted record changes.

**142. L9's second tranche: the batched questions answered (2026-11-21).** While the stakeholder was away the author
batched the second tranche's questions (`scratch-l9-2026-11-20/QUESTIONS-2026-11-21.md`, untracked). On return the
stakeholder asked:

> Give me your recommendations to the questions.

Claude answered in the session with one recommendation per question, each with its reason: integrate after Codex
passes; C59 option A; SC-L9c-1 option A with an operator check of the real shadow ledger; C-L9c-2 option A;
SC-L9d-1, integrate the prepared repair with its bytes retained and owed slots only; the `REVIEW(X)` consolidation to
Stage S; L9d Q1 (a); L9d Q2, keep the baseline; the catalogue wording to the SD-120 batch; the carried items left as
they were; no objection asked on the author's D4 calls. The stakeholder replied:

> Accept your recommendations.

Two of those recommendations rested on reasons the author then found, or Codex found, to be wrong, and each was put
back to the stakeholder in the session's question dialog:

- "I need to correct part of my SC-L9d-1 recommendation, the false 'memory unavailable' claim. I told you to refuse only when the claim is in a memory slot the result owes, saying that was all A10 §7 #9 covers. That was wrong. #9 says 'PEM_UNAVAILABLE is rejected while the reader is READABLE', with no 'owed' limit, and template 4 flags any slot. Reviewers and acceptors owe no memory slot, so 'owed only' would let a reviewer's false claim through, and the prepared repair's reviewer and acceptor tests would flip to admitted. Which scope?" Options: "Any slot (Recommended)"; "Owed slots only".

> Any slot (Recommended)

- After Codex Astra's GPT-family review of the frozen tranche `c4b15bea` returned NO-PASS
  (`qualification/ssds80/L9-T2-REVIEW-C4B15BEA-CODEX.md`, B2): "Codex found, and I confirmed, that my L9d Q2 recommendation (which you accepted) was wrong. I said an https:// memory route reading UNRESOLVED was a safe fail-closed baseline because the protocol's PEM validator also rejects it. But the PEM schema says the validator 'is not schema authority'. The settled Stage S case S-10 uses SOURCE@REVISION:path with no colon ban and expects a declared https:// route to resolve. So SSDS's reader currently fails a settled case. How should it go?" Options: "Fix SSDS's reader (Recommended)"; "Defer it explicitly".

> Fix SSDS's reader (Recommended)

  That option's description also said that a route holding an extra `@` (the scp form) "stays unparsed". It does
  not: it splits at its first `@`, before and after the repair alike. A URL source with userinfo
  (`ssh://git@host/...`) did not parse before (`UNRESOLVED`) and now splits there (`EXTERNAL`). Both remain the PEM
  schema owner's question.

Also corrected here: the bytes recommendation's reason was given as "as R31/A10-R4 does for every other refusal"; R31
retains the bytes only of the §16.11 (g) refusals A10-R4 names, and #9's refusal is retained as one of those, while
F30's result-only refusals keep theirs unretained.

- **SD-233 (C59, SC-L9e-1):** option A. R189's blocking report counts every acting `BLOCKER` bound to the task,
  whatever its `blocking` flag, beside SD-219's `blocking: true` reports and serious challenges; the flag is inert
  on a `BLOCKER`, and L10 discloses it. This chooses between two readings of Manual §15.1: its table gives a
  `BLOCKER` no "if blocking" condition, while its "Can block" heading and its prose's blocking flag support R189's
  literal set (Codex's N1). The Manual's later batch may state it.
- **SD-234 (SC-L9c-1, C-L9c-1):** option A. SD-224 stands for every `ITEM` record: an `ITEM` target giving a `scope`
  is refused. Its premise is corrected: adverse reviews of integrated targets, with or without `scope`, were
  admissible through the rejection salvage (R25) on fixture ledgers, so the refusal tightens what such a request may
  carry; L10 discloses it. The stakeholder, as operator, owes a check of the real shadow ledger for any admitted
  `REVIEW` with an `integrated` target (F1 bars the author from it); if one exists, the choice between A and B
  reopens before L10.
- **SD-235 (C-L9c-2):** option A. L9c builds `ITEM` targets only; `JOINT_INVARIANT` and `HIGH_CONSEQUENCE` stay as
  they are and are disclosed.
- **SD-236 (SC-L9d-1):** a D4 departure from A10 §7 #9, repaired: for a co-submitted `TASK_RESULT` without a
  candidate, template 4's `INCOMPLETE` (a memory slot, owed or not, stating `NONE`/`PEM_UNAVAILABLE` while the
  reader is not `UNREADABLE` in its evaluated state) refuses the request's passing judgments and principal decisions
  alone (`CONFORMANCE_RESULT`), their bytes retained (R31); the result is admitted with its `INCOMPLETE`, and results
  with a candidate are unchanged (I1, R49). The plan's §4.11 reading of #9 ("an admitted `INCOMPLETE`") is corrected
  to this, and S-10 item 8's wording, which tags only template 5 result-only, is reconciled at the next G2 workplan
  revision. Nothing changes on a real ledger while F1 refuses every `TASK_RESULT`.
- **SD-237 (the `REVIEW(X)` family):** the family "`REVIEW(X)` answered by a review that cannot discharge it" goes to
  Stage S, under the integration design's I4 owner, before any further additive repair. The proposal to weigh is
  one predicate for answering and discharging `REVIEW(X)`. What follows in this item is the author's reading after
  the acceptance, not further stakeholder words: Codex's B1 adds revocation to the family (a revoked item
  review strands `REVIEW(X)`, alone or beside a stale review) and shows the proposal alone does not cover it, so the
  Stage S item also weighs currency and the route after loss, keeping adverse closure and the `BLOCKED` and
  `PROVISIONAL` waits, and B1's part and partition variants, which no one has examined. Until then the open members
  (F1's non-covering independent review; B1's two histories) are stopped, recorded and disclosed at L10.
- **SD-238 (L9d Q1):** option (a). R196's positive case is recorded as empty under SD-189: a plan-bound
  `NEWER_EXTERNAL` decision is held by the principal, and L8n's carrier takes only human-held ones. The refusal is
  tested with a plan; L10 discloses that a human answers this family only with `DECLINE` or `ESCALATE`; R196's text
  is to be corrected at the plan's merge of the drafts.
- **SD-239 (L9d Q2):** SSDS's PEM route reader takes S-10 item 3's grammar: `SOURCE` runs to the first `@` and may
  hold a `:`, so a declared `https://` spelling names this project and another project's is external. The protocol
  validator's narrower character class is not schema authority; its mismatch goes to its owner for a later protocol
  release, and no protocol source changes here.
- **SD-240 (SD-120's batch):** catalogue §13.7's and §14.4's unqualified `INCOMPLETE` wording joins the SD-120
  clarification batch.

Also decided by the acceptance: the local branches fast-forward to the tranche once Codex passes it. Codex's
NO-PASS means that has not happened; the repaired candidate needs its recheck first. The author's D4 calls stand
(a journal-only resumption records no attempt; R198's receipt note as a dated later note; 7a's "Waits on: L9e"
dropped if nothing else holds it). L9d's T9 `GATE_DECISION` half stays unexecuted and is disclosed at L10. S-12/R101's
reading of SD-162 waits for the stakeholder's end review, and SC-L9T1-1 with T2 and W1-W3 for the later Manual batch.

No admitted record changes.

**143. Stage S batch 11 and F-W2: the batched questions answered (2026-11-22).** While the stakeholder was away the
author batched the open questions (`scratch-l9-2026-11-20/QUESTIONS-2026-11-22.md`, untracked). On return the
stakeholder answered the integration question first ("Yes, integrate": the local branches were fast-forwarded to
`adb820c2`, gate-lift plan revisions 192-198), then asked:

> Give me recommendations to all the answers.

Claude answered in the session with one recommendation per question, each with its reason:
- **C65:** B.
- **C66 (a):** B-i.
- **C66 (b):** `REREVIEW` after the Manual amendment, with the fail-closed interim.
- **C67:** C alone, answered together with F-W2.
- **C68:** the Dispatcher preference.
- **C69:** no, already done by the integration.
- **F-W2:** an empty judged content has no authors, with "no scope derived" kept fail-closed, decided directly as a
  reading of the Manual, not sent to Stage S.
- **SD-234:** a read-only script for the operator to run.

The stakeholder replied:

> Accept all

The decisions, under Stage S batch 11 (`qualification/ssds80/GATE-LIFT-STAGE-S-ROUND-SSDS-8.0.md`, S-30, revision 5
with its records at `7771d483`) and gate-lift plan revision 198:
- **SD-241 (C65, SC-SX-1):** option B. For an item's or a part's pending candidate, a passing review of `X` that is
  no longer current derives `REVALIDATE(review)`, held by a reviewer. "No longer current" covers any cause but an
  open challenge alone or a veto: a basis or context move (I4), a missing current uncertainty (SD-227), or
  revocation by an upheld challenge. The register's row 1 of batch 11 replaces catalogue §10.4's pending-candidate
  review route and §11.5 (3)'s basis wording. The principal's `CONTRACT` path is unchanged (O1).
- **SD-242 (C66 (a), SC-SX-2's passing leg):** B-i. A lost passing item-level answer derives `REVALIDATE(lost)`,
  reading §10.2's restriction as not reaching an item-level review. A human's is held by a human. It uses existing
  kinds only.
- **SD-243 (C66 (b), SC-SX-2's adverse leg):** B-ii's `REREVIEW(target, lost)`, through the later Manual amendment
  batch: a Manual §10.2 amendment and a catalogue §10.2 kinds-table row, routed with W-SX1.
  - **Until that amendment:** each lost adverse item-level answer is a disclosed fail-closed strand. It discharges
    nothing wrongly, and the item cannot pass by any derived route.
  - **Disclosure:** at L10, with SD-237's stopped members.
- **SD-244 (C67, F1 and the item-level twin):** C alone. Admission refuses a passing `REVIEW` of a transformation or
  an `ITEM` target that lacks a `content` entry on every unit of its judged content `W`, retained work included.
  - The minimum is the register's §4.3 row (SD-46), and its coverage is read in the state the review is admitted in.
  - Adverse reviews are exempt (§5.10 (d)).
  - C + A2 and A2 alone are not chosen. No Manual §10.3 amendment follows.
  - C depends on `W` being right, so it is built with SD-247's repair.
- **SD-245 (C68):** the Dispatcher preference. When a `REVALIDATE` or re-review is issued after a revocation, the
  Dispatcher prefers a judge other than the judges of every revoked review of the target (for a human-held one,
  another authenticated human), falling back to any eligible judge. Eligibility (Manual §5.10 (f), SD-51) is
  unchanged, and the brief carries the challenge and its upholding.
- **SD-246 (C69):** L9c does not wait for batch 11's rows. It is integrated (above), and the item-level members are
  disclosed at L10 as fail-closed strands carried by L9c, with the stopped tests extended to them. That includes the
  member F-W1's repair predictably creates (batch 11's RN9).
- **SD-247 (F-W2):** for a judgment whose judged content `W` is empty, the authors are none (Manual §5.10's literal
  rule: there is no content to have authored), so such a review is independent. A binding whose scope was not
  derived at all stays unbounded and fail-closed, as today. The D4 repair must distinguish "no scope derived" from
  "an empty derived scope" in the context owner. This is decided directly as a reading of Manual §5.10 (b) and (f),
  not sent to Stage S, and the repair takes both families' checks.
- **SD-234's operator check** stays the stakeholder's. The author supplies a read-only script for the stakeholder to
  run (F1 bars the author from the real ledger).

Next: batch 11's chosen rows are applied as G2 workplan revision 11, which takes the bounded GPT-family check, and
then they are built.

No admitted record changes.

**144. The 2026-11-23 batched questions answered, and the real-ledger checks run (2026-11-24).** While the stakeholder
was away the author batched the open questions (`scratch-l9-2026-11-20/QUESTIONS-2026-11-23.md`, untracked). On return
the stakeholder answered the integration question first ("Yes, integrate": the local working branch and
`codex/l8-next` were fast-forwarded from `5ce7068e` to `81874ed1`, gate-lift plan revisions 202-209; nothing pushed),
then asked:

> Give me the list of decisions for me, and your recommendations for them.

Claude answered in the session with one recommendation per decision (the questions file's Q1-Q9, with Stage S batch
12's C70-C74 as corrected by its Claude cross-family check, `scratch-l9-2026-11-20/stage-s-gp-r1/check-ea09c95f.md`).
The stakeholder replied:

> Accept all. For Q2, run the commands in the terminal.

The decisions:
- **SD-248 (Q1, F-W2's N4):** option A. When a review's judged content `W` is empty, its record's domain (the owner
  of its disagreements, Manual §5.10 (e)) is the obligation's domain, the plan's; the default `[domains.""]` table is
  not used for it. A D4 repair is owed.
- **SD-249 (Q2, SD-234 and the gate operator check):** run in the stakeholder's terminal at the stakeholder's
  instruction, read-only, against the real shadow ledger `ssdp-shadow` (2 entries, readable through position 1):
  admitted `REVIEW` records with an `integrated` target, **0**, so SD-234's option A stands as decided; admitted
  `GATE_DECISION` records, **0**, so no change to gate admission or derivation can alter the real ledger's history.
- **SD-250 (C-7b-iii-2):** whole-subject rollback eligibility reads the subject's **continuous `NATIVE` stay** since
  its last enacted cutover, unbroken by leaving `NATIVE` or losing subject identity; acceptance still follows ordinary
  Manual §1.6 tenures. The register's revision-10 row 1 is read accordingly (a register row and, if §19.7/G4 wording
  needs it, the later Manual batch).
- **SD-251 (C-7b-iii-1, SC-L9T1-1):** a subject may not roll back while it covers content whose native stay began
  from UNGOVERNED (the bar, over the units whose effective subject is the rolling-back subject).
- **SD-252 (C-7b-iv-1, SC-7b-iv-1):** after a cutover carrier is fenced or overtaken, invalidity follows ordinary
  validity: native governance stays, validity is re-evaluated, and new duties follow lost subject output, a changed
  run or quarantine. Accepted explicitly: for a changed subject, an ordinary native acceptance (and for D1/D2 the
  revising review and gates) of the restored bytes is a third way out, without re-application or rollback. Manual
  §19.5/§32.2's unconditional sentence is amended in the later Manual batch.
- **SD-253 (C-7b-iv-2, SC-7b-iv-2):** ordinary native re-application uses ordinary admissibility: D1/D2 require fresh
  run-bound records; a D3/D4 record on the exact restored triple in the same tenure may count if all its ordinary
  terms still hold. Catalogue §19.5's "fresh acceptance and gate" wording is revised accordingly.
- **SD-254 (C-7b-iv-3):** option 1. An acceptance used in a native frame of an earlier tenure is excluded from a later
  cutover of the same carrier even without a bind; a new acceptance after the rollback is required, specified at the
  prospective-witness owner. This adds a restriction catalogue §7.6 rule 4 does not state; recorded as such.
- **SD-255 (C70, SC-GP-R1):** option A. The missing-record classification Manual §16.6 relies on comes from a typed
  `missing_records` slot in task results. This commissions its design: a Stage S row with design-model cases and a
  Manual §13.5/§16.6 amendment, reviewed before any build. Replacing the gate brief's misleading line ("Admission
  classifies them") with an accurate "not implemented" statement is authorized now.
- **SD-256 (C71, C-7BI-1):** option A. Outside D1-D4 (a `plan` domain, or a kind with no domain), cutover condition 1
  is met only by an explicit `[domains.<D>] reconstruction_minimum`; there is no default. The fail-closed behaviour
  built at `bdcfd81a` becomes the decided behaviour.
- **SD-257 (C72, SC-7BI-BUILD-GATE-1):** option B. 7b-i's R11 is read as covering the cutover conditions and the
  cutover integration only; 7b-i's slices 2-3 continue now, with the positive-gate cells disclosed unexecuted at L10
  (as item 142 did for L9d's T9). SD-255's design and a gate-producer part (7b-0) run in parallel; if they land before
  the G3 package the cells are run, otherwise G3 cannot be met on them (Manual §31.1).
- **SD-258 (C73, GP-2):** option A. Under R25's permission, salvage of a `GATE_DECISION REJECT` admits only a valid
  one (the gate exists, the decider is its holder, the retained core is present), keeping valid holder REJECTs with a
  control; the regression pinned at revision 141 (R151) changes accordingly. Independent of SD-255 and SD-257.
- **SD-259 (C74):** option A. The gate producer and the SD-258 repair take effect on `ssds-rules/4`: 7b-0 is part of
  Phase G step 7b under SD-229; earlier systems are unchanged and the difference disclosed.

No admitted record changes.

**145. The 2026-11-25 to 2026-11-27 batched questions answered (2026-11-27).** While the stakeholder was away the
author batched the open questions (`scratch-l9-2026-11-20/QUESTIONS-2026-11-23.md`, untracked, Q7b and Q10-Q21). On
return the stakeholder answered the integration question first ("Yes, integrate": the local working branch and
`codex/l8-next` were fast-forwarded from `bc9b8dc7` to `2b4b6206`, gate-lift plan revisions 211-217; nothing pushed),
then asked:

> Give me recommendation to the questions.

Claude answered in the session with one recommendation per question (Q10: option A, with the check's F1 and F2 folded
into the same Stage S row, C named as the cheaper alternative if native plans are not needed before G4). The
stakeholder replied:

> I accept your recommendations. Proceed.

The decisions:
- **SD-260 (Q10, SC-7BI-S23-PLAN-WRITE-1):** option A. At a `PLAN` subject's cutover integration, that plan's own
  units may change **mode only**, authorized by the carrier's own admitted cutover record; every content, declaration
  or membership change to a plan unit stays refused (`AUTH_WRITE_SCOPE`). This commissions a Stage S row with
  design-model cases, then a Manual §1.2/§13.2 line and a 7b-i repair with negative tests. The same row must also
  settle the check's F1 (no `ACCEPT(s)` is ever derived for a plan's cutover frame, `PLAN` being in `NO_ACCEPT_KINDS`,
  so cutover condition 3 has no producer for plans) and F2 (7b-ii's unit cutovers into a native plan meeting the same
  refusal) (`7B-I-S23-PLAN-WRITE-CHECK-CLAUDE.md`). Until that row is accepted and built, a plan's cutover stays
  refused, as disclosed.
- **SD-261 (C75, Stage S batch 13):** option A. Every new `ssds-rules/4` task result carries the typed
  `missing_records` inventory, an empty one included; an omitted, `NONE` or narrative-only slot is INCOMPLETE and
  refuses every passing judgment and principal decision in its request. An unqualified ACCEPT also needs current
  complete coverage witnesses over the finite source population batch 13 S-35 states (a reviewing witness exempts its
  own request and task from recursive examination, its gaps staying visible); unknown coverage permits at most
  QUALIFIED, which never discharges a gate. Unknown is never shown as zero; old records are read as they are (an old
  absent slot is unanswered/unknown, never retroactively INCOMPLETE); no MIGRATE; earlier systems and F1 unchanged.
- **SD-262 (C76, Stage S batch 13):** option A with option C. An entry excluding unqualified ACCEPT is lowered or
  cleared only by a later independent passing review of that exact subject triple, independent (Manual §5.10 (f)) of
  the subject's authors and of the entry's asserter, with typed recovery, inapplicability or reclassification
  evidence; and, in addition, by the policy-authorized owner or the stakeholder through the existing human question
  route with a separate earlier authenticated `ANSWER`, typed root/target dispositions and §5.10 (f) non-authorship of
  both the subject and the entry (the gate holder cannot do this inside the same decision or request). The retained
  entry's departure from §8.3 step 6 currency is accepted as part of the amendment. Batch 13's amendment text
  (`PROPOSED-MISSING-RECORDS-AMENDMENT-DRAFT.md`) is to be brought to exactly SD-261 and SD-262, then reviewed
  cross-family and presented for acceptance before 7b-0's slice 2 is detailed against it.
- **SD-263 (Q13):** amendment **A13** (`qualification/ssds80/PROPOSED-MANUAL-BATCH-2026-11-25-DRAFT.md` at
  `b2dbaeda`; Codex review of `5087e1e4` NO-PASS, Repair 1, Codex recheck of `b2dbaeda` PASS) is **accepted**,
  including both optional texts: the Manual §7.6 clause (its Q3) and SD-233's `BLOCKER` wording (A13.10, its Q4). It
  is applied to the Manual, the catalogue and, through the next G2 workplan revision, the register rows of its §5, as
  its §6 lifecycle lines state. The number stays A13 (A12 reserved). It decides nothing beyond the decisions it quotes.
- **SD-264 (Q14, F-7BII-R1-ORDINARY-DELTA):** on `ssds-rules/1` to `/3`, replay gains a **report-only** diagnostic
  listing a host-signed integration entry whose membership changes differ from its carrier's, without changing what
  is derived; on `ssds-rules/4` and later systems the comparison is **strict** (the Manual §21.6 replay owner). Old
  systems stay as recorded; the difference is disclosed at L10.
- **SD-265 (Q15, Q16, Q19):** SD-257's route is extended to 7b-ii, 7b-iii and 7b-iv. Each is recorded as built with its
  gate-bound cells (7b-ii's two D1/D2 T23 cells, 7b-iii's two, 7b-iv's four) disclosed, unexecuted and blocking
  (`expectedFailure`) until the passing-gate chain (batch 13 accepted, then 7b-0 slice 2) lands; on the same G3
  terms as SD-257. 7b-iv's two boundary-probe cells (T8's placeholder core, the third-exit positive) must be finished,
  not only run green, when slice 2 lands.
- **SD-266 (Q17, RQ-3):** allowed (today's behaviour). A carrier's own frame acceptance admitted while its subject was
  `LEGACY`, never counted for an intervening native tenure, may bind that carrier's later native tenure; SD-254's
  exclusion covers only acceptances used in an earlier native tenure.
- **SD-267 (Q18, F-REVAL-1 on old systems):** `ssds-rules/1` to `/3` stay frozen (7a-R1, SD-229). Their stranded
  answered-but-open obligation is a **known, accepted limitation** of those systems, disclosed at L10, with cutover
  to `/4` as the remedy; the pinned `/2` test is relabelled from "not accepted" to this decision.
- **SD-268 (Q20, SC-F-REBASE-REVIEW-1):** option (D).
  - (a) The support check (`Judgments.supports_integration`) and the review minimum's coverage helper compare
    **content and containment under one structure**, as Manual §1.5, §5.10 (b), R14, RR-2, I2 and row 3 already state;
    a D4 repair. Guard: a head change that moves `X`'s bytes into a unit of another domain or kind counts as changed
    (a support failure), never carrying the old review across.
  - (b) The integration design gains an I1 end, **"judged content moved"**: it fires when the repaired support check
    still fails, sending the item to its next iteration as Manual §5.10 (b), §8.3 step 7 and catalogue §10.4 state;
    I6's list of bounded waits is amended to match. A design amendment, written and checked before it is built.
  - (c) G2 revision 11 row 3's coverage is read **"in the state the review is admitted in"** (SD-244's own wording);
    its helper sentence's "in `X`'s fixed base frame" yields to it.
- **SD-269 (Q21):** a Git of version 2.36 or newer may be installed from conda-forge into a scratch prefix outside the
  repository (done in the stakeholder's terminal: Git 2.56.1 at `/tmp/claude-1000/git-env`), placed first on `PATH`
  for the L9g-R8 shadow-boundary window only. The sensor is not changed; system Git is untouched.

No admitted record changes.

**146. The 2026-11-27 batched questions Q22-Q27 answered (2026-11-28).** The author batched the open questions Q22-Q27
(`scratch-l9-2026-11-20/QUESTIONS-2026-11-23.md`, untracked), each with a recommendation. Earlier the same day the
stakeholder answered the integration question (Q7c, revisions 218 and 219) with "Yes, integrate": the local working
branch and `codex/l8-next` were fast-forwarded from `2b4b6206` to `7209d753`; nothing pushed. On Q22-Q27 the
stakeholder asked:

> Give me the recommendation to this

Claude answered in the session with one recommendation and its reason per question. The stakeholder replied:

> Accept all six

The decisions:
- **SD-270 (Q22):** the 27 stale worktree registrations `/tmp/claude-1000/wt-l5*`, `wt-l6*` and `wt-l7*` (their
  folders gone; every HEAD reachable from a local branch, checked before) are pruned so the L9g-R8 shadow-boundary
  window can run. Done in the stakeholder's terminal on 2026-11-28 (`git worktree prune --expire=now -v`: the 27
  removed, exit 0; the live `.claude/worktrees/*` registrations untouched); the window was then rerun (its result is
  recorded in gate-lift plan revision 220, not here).
- **SD-271 (Q23):** an A13 erratum. The closing sentence of catalogue §7.6 rule 5 (A13 as applied) is narrowed by a
  recorded one-sentence erratum citing SD-266: whether an earlier-`LEGACY` frame acceptance is excluded is decided
  (allowed, SD-266); the earlier-`UNGOVERNED` case stays as written. No behaviour change.
- **SD-272 (Q24):** amendment **A14** (`qualification/ssds80/PROPOSED-MISSING-RECORDS-AMENDMENT-DRAFT.md` as at
  `f59e644a`; Claude check PASS; Codex Astra review NO-PASS on C2-B1, repaired, Codex recheck PASS) is **accepted**,
  with the conservative reading of the human route: "the policy-authorized owner or the stakeholder" means policy
  authorizes both; acting without a policy entry would be a separate decision. It is applied as its lifecycle lines
  state (Manual §13.6, catalogue §16.6, the catalogue §13.5 exception). 7b-0's slice 2 is detailed against it.
- **SD-273 (Q25, C77, Stage S batch 14):** option **B**. An `ACCEPT` obligation is derived for a plan only inside its
  own cutover frame, answerable only by someone named in an explicit `[domains.plan] acceptors` list; with no one
  named the cutover waits (this closes F1b). Batch 14's rows S-39 to S-41 are accepted with this answer, the exception
  held in one shared predicate (F-CE). The 7b-i repair R13 (tests T29-T43) may then be built on `ssds-rules/4`.
- **SD-274 (Q26):** option **A**. SD-268 (a)'s guard reads "`X`'s bytes" as **every byte of W**, including bytes of a
  shared composite section that `X` never wrote; end 9 ("judged content moved") may then be built under that reach
  (integration design revision 17 owes the P2a reach test with it). The cost (some sound work refused and, once end 9 is built, ended) is accepted; the narrower reading
  B remains a possible later decision.
- **SD-275 (Q27):** option **A**. A forged `adopted_deltas` on `/4` stays `Undecidable` (owner-determined) without an
  integrity obligation, as built; the asymmetry with a forged readback field (§5.7 corruption, CRITICAL integrity
  obligation) is recorded as an L10 disclosure and a trust-owner item for L9g/L10.

No admitted record changes.

**147. The 2026-11-28 batched questions Q28-Q30 answered (2026-11-28).** The author batched the open questions
Q28-Q30 (`scratch-l9-2026-11-20/QUESTIONS-2026-11-23.md`, untracked), each with a recommendation. Earlier the same day
the stakeholder answered the integration question (Q7d, revisions 220 and 221) with "Yes, integrate": the local
working branch and `codex/l8-next` were fast-forwarded from `7209d753` to `28c5055c`; nothing pushed. On Q28-Q30 the
stakeholder asked:

> Give me your recommendation to the questions.

Claude answered in the session with one recommendation and its reason per question (Q28 yes, Q29 option A, Q30 yes
to all three points), and said that on a yes it would record the answers, apply A15 and mark G2 workplan revision 13
accepted. The stakeholder replied:

> Accept all three

The decisions:
- **SD-276 (Q28):** amendment **A15** (`qualification/ssds80/PROPOSED-MANUAL-BATCH-2026-11-28-DRAFT.md` as at
  `28c5055c`; its bounded cross-family wording check passed, Codex, "A15 wording", `ROUND220-REVIEW-26E9ED8C-CODEX.md`)
  is **accepted**: Stage S batch 14's Manual §1.2, §13.2 and §19.5 lines and their catalogue mirrors (§1.2, §8.3
  step 3, §13.2, §19.5 with condition 3 in option B's wording). It is applied as its lifecycle lines state. It decides
  nothing beyond SD-260 and SD-273.
- **SD-277 (Q29):** option **A**. On `ssds-rules/4`, with no `[domains.plan] acceptors` list, no one is designated for
  any plan-domain `ACCEPTANCE`, in a cutover frame or not; each is refused `AUTH_ACTOR` at Admission (as 7b-i-R13
  builds it), so a native plan becomes valid by acceptance only once the project names acceptors. `ssds-rules/1` to
  `/3` are unchanged. It is to be disclosed at L10 and is stated in G2 workplan revision 13's row 2.
- **SD-278 (Q30):** integration design revision 18's three points are accepted as stated, with no behaviour change:
  (1) end 9 is read last at each head, after ends 3a, 3, 5, 8 and 4; (2) a principal's `CONTRACT` candidate inherits
  end 9 (I12); (3) an own-unit move admitted while a freeze is live is not read under it and is read at the lift
  (end 3 there, before end 9), which I1's end-3 text is to state. F5 case (b) stays a tracked open item, not decided
  here.

With SD-276 and SD-277, G2 workplan revision 13 (checked by both families on blob `12bda925`) is accepted and its
rows bind, as Claude said it would record. No admitted record changes.

**148. The 2026-11-29 questions Q31 and Q32 answered (2026-11-29).** Earlier the same day the stakeholder answered
the integration question (Q7e, revision 222) with "Yes, integrate": the local working branch and `codex/l8-next` were
fast-forwarded from `28c5055c` to `e5383ffe`; nothing pushed. The author then batched Q31 and Q32
(`scratch-l9-2026-11-20/QUESTIONS-2026-11-23.md`, untracked), each with a recommendation (Q31 option A; Q32 accept),
and asked in the session:

> Accept my recommendations for Q31 (option A) and Q32 (accept revision 14)?

The stakeholder replied:

> Accept both.

The decisions:
- **SD-279 (Q32):** G2 workplan revision 14 is **accepted** on the rows as checked: the same-family check passed on
  blob `49eaee39` at `f42bbdfe` after B1 (`qualification/ssds80/G2-REV14-RECHECK-F42BBDFE-CLAUDE.md`), and the
  bounded GPT-family check passed on blob `accca754` at `6bc12f2d`
  (`qualification/ssds80/ROUND223-REVIEW-6BC12F2D-CODEX.md`, composition notes 1-4 not blocking); later commits
  change only its lifecycle lines. Stage S batch 13's S-38 rows
  (the typed `missing_records` shape and its every-new-`/4`-result trigger; the scoped roots, review and human
  clearance routes, gate population and coverage witnesses; §16.6's exclusion, the separate unknown-coverage refusal
  and the retained-core projection; `TASK_RESULT.missing_records = READ` on `/4`) bind, with the 14 listed
  reconciliations to A14 as applied, and `PEM_UNAVAILABLE` a schema refusal outside the slot's form. They are built in
  Phase G part 7b-0 slice 2 (SD-259), not yet. SC-GP-R1 stays open until the source is built and qualified. The
  batch-13 model cases may now be relabelled to the accepted rows.
- **SD-280 (Q31, C-7b0s2-1):** option **A**. A domain may designate, beside its owner, the stakeholders who may clear
  a missing-record entry through an optional `[domains.<D>] missing_record_stakeholders` list of exact human ids,
  empty by default. An empty or absent list fails closed: only the owner route and the review route clear entries.
  Gate holders are not admitted through it (A14). On `ssds-rules/1` to `/3` the key is refused or inert, as 7b-0
  slice 2's detailing states. As a new policy key it goes through Stage S and the G2 register before it binds; until
  then A07's distinct-stakeholder leg stays unbuilt, and the owner route, the review route and the rest of slice 2 do
  not wait on it.

No admitted record changes.

**149. The 2026-11-29 questions Q33-Q35 answered (2026-11-29).** The author batched Q33-Q35
(`scratch-l9-2026-11-20/QUESTIONS-2026-11-23.md`, untracked), each with a recommendation (Q33 accept G2 workplan
revision 15 and the catalogue insertion; Q34 option A; Q35 option A), and asked in the session:

> Accept my recommendations for Q33-Q35 (accept rev 15; C-F5B-1 option A; dispose the old PG12-Q legs)?

The stakeholder replied:

> Accept all three

The decisions:
- **SD-281 (Q33):** G2 workplan revision 15 is **accepted** on the text checked at `6c8ed5de` (`codex/sd280-register`):
  Stage S batch 15's S-42 and its register row, the concrete form of SD-280. On `ssds-rules/4` the optional
  `[domains.<D>] missing_record_stakeholders` list holds unique exact human ids; absent or empty designates nobody;
  no wildcard or glob forms; unknown ids grant nothing; the owner listed gains no exception to non-authorship;
  gate-holder status alone clears nothing, while "A holder explicitly designated as stakeholder or independently
  eligible owner may act in that separate capacity earlier, as M §13.5 already permits; the key does not disqualify
  dual-role humans" (R42-7, accepted knowingly); `/1`-`/3` refuse the key, even empty, refusing the adoption and
  keeping the prior policy; the proposed refusal code `SCHEMA_POLICY`. Its checks: Claude check PASS on `4a4bd6e1`
  (notes N1-N9), Codex repair `6c8ed5de`, Claude recheck PASS, and an independent Codex check PASS
  (`CODEX-REV15-CHECK.md`). The catalogue §13.5 insertion (`PROPOSED-MISSING-RECORD-STAKEHOLDERS-AMENDMENT-DRAFT.md`)
  is accepted as **amendment A16** and applied; no Manual text changes. Not built: the adoption-time validator needs
  a ruleset-adoption owner that is not built yet, and `SCHEMA_POLICY` must be placed in a closed schema-version
  reason vocabulary (Manual §3.6, §27.2; catalogue §8.4) when it is built.
- **SD-282 (Q34, C-F5B-1):** option **A**. On `ssds-rules/4`, an admitted `PARTITION` of an item ends the whole
  item's pending candidate at the partition's position, as a new I1 end 10, "execution partitioned", a latch that
  keys no decision. The partition route, the required parts, retained work, objections and the item-level review
  are kept, and no further whole-item task is dispatched. Integration design revision 19 (`codex/f5b` at
  `0d706e50`; Claude check NO-PASS on `3f609ecb`, repaired, recheck PASS) is accepted with this answer; its text is to
  state A as decided. The narrow case B kept (a later contract tightening that invalidates the partition before any
  part integrates) is given up. Built later with its cache bump, tests, mutants and model event.
- **SD-283 (Q35):** option **A**. PG12-Q step 2's R8 shadow-boundary legs that no window covered (the builders' and
  reviewers' clones for slices 1-3, the Claude check at `d4dc9c8f` and the Codex review at `74185f2a`) and window 3's
  own clone command, run before its snapshot, are disposed as a disclosed known limitation, to be stated at L10. The
  disposition rests on boundary window 3's clean reproduction of `74185f2a` (snapshot exit 0, 247 modules, 0 failed,
  compare unchanged, hashes matching gate-lift plan revision 222). Future work of this kind runs a window per clone.
  It does not touch PG12-Q's B2/Q09 or G-4 legs.

No admitted record changes.

**150. Q36 answered (2026-11-29).** Codex Sol's slice 2a build stopped because the slice 2 detailing requires a
reviewed register disposition for its new schema-2 gate reason codes before schema 2's closed code list is frozen. The
author had the supplement drafted, checked and rechecked by both families, and asked in the session:

> Accept revision 16 and confirm the SCHEMA_POLICY narrowing (Q36)?

The stakeholder replied:

> Accept and confirm

The decision:
- **SD-284 (Q36):** G2 workplan revision 16 is **accepted** on the text checked at `31d8b801` (`codex/s43-codes`):
  Stage S batch 16's S-43 and its two register rows. Schema 2's closed reason vocabulary gains `REF_GATE_SHOWING`
  (ordinary step 2: the gate's material projection changed between showing and the held head; re-show and re-sign),
  `OBLIGATION_GATE_EVIDENCE`, `OBLIGATION_GATE_MISSING_RECORDS` and `OBLIGATION_GATE_COVERAGE` (ordinary step 7, an
  unqualified ACCEPT only: required evidence unavailable, disputed or stale; an unresolved applicable
  `MATERIAL_UNCERTAINTY` or `BLOCKER`, a conflicting root keeping its original excluding class whether direct or
  carried; unknown or incomplete coverage), none a merit code and none ending a candidate, schema-1 refusals never
  rewritten; and S-42's `SCHEMA_POLICY`, reserved in schema 2 and emitted only by the adoption-time grammar check once
  its ruleset-adoption owner is built and qualified. Its checks: Claude check NO-PASS (B1, B2) and independent Codex
  check NO-PASS (B1) on `2843f325`, Codex repair `31d8b801`, Claude recheck PASS and independent Codex recheck PASS.
  The catalogue §8.4 index of the five names and their steps, pointing to S-43, is accepted as **amendment A17** and
  applied; no Manual text changes.
- **SD-281's narrowing is confirmed:** `SCHEMA_POLICY` covers only a malformed `/4` policy. On `/1`-`/3` the key is
  still refused (even empty), refusing the adoption and keeping the prior policy, but under the existing codes, since
  schema 2 exists only on `/4` and a ruleset change to or from `/3` or `/4` is already refused. SD-281 is read with
  this narrowing.

Not built: the codes are installed by the slice 2a/2b builds. No admitted record changes.

**151. Q37 and Q38 answered (2026-11-30).** Codex Sol's slice 2a repair reported that the shared independence check
lets an attested recorded author count as independent (Q37), and the C1 addendum, drafted by Claude and checked by
Codex (review NO-PASS, repair, recheck PASS at `75f9c53e`), raised a SERIOUS CHALLENGE to the slice 2 detailing's
artifact transport (Q38). The author asked in the session:

> Accept my recommendations for Q37 (option A) and Q38 (option A, genesis scan fixed)?

The stakeholder replied:

> Accept both

The decisions:
- **SD-285 (Q38):** the narrowed **SERIOUS CHALLENGE SC-7B0S2-C1** is accepted, and option **A** of the C1 addendum
  is accepted on the text checked at `75f9c53e` (`claude/c1-detail`,
  `workplans/active/SSDS-8.0-G2-7B0-SLICE2-C1-ADDENDUM-DRAFT.md`). The challenge is against the slice 2 detailing §4
  (checked, not accepted): for a source cone that selects a retained object whose bytes trip the unchanged secret
  detector (in the reproduced case, the genesis policy object naming a human whose fingerprint reaches the entropy
  threshold), §4's compulsory inline artifact text makes a valid source-complete showing impossible, and no corrected
  record can repair it. Option A replaces §4's artifact-transport contract: an artifact row keeps the digest and
  source state and carries no inline text; the bytes are shown on inspection from the named prefix, outside the
  signed core, only where the object has a clean secret-scan result bound to those bytes, and otherwise a safe
  summary and a stated limitation (a hit goes to a Manual §24.2 incident). The detector, the frozen `/1`-`/3` and
  byte-equal reconstruction are unchanged; no Manual, catalogue or register text changes. Rejected: an identity
  exemption in the detector; keeping the refusal. Accepting permits building option A with 2a.3's
  `ssds-gate-core/1` re-verification. It does not lift either gate ACCEPT stop.
- **SD-286 (Q38, the linked defect):** genesis retains policy text without the object scan Manual §24.1(2) already
  requires. This is an existing-obligation defect, not a new decision; it is repaired outright at its
  Admission/security owner, with **no interim boundary**, and the repair is built and checked before slice 2b. The
  repair scans decoded values (not only raw bytes) with both the credential patterns and the entropy check, so a
  credential written with TOML escapes cannot slip past it (Codex note N1). The addendum's §6 (b) scanner sketch is
  not thereby accepted as complete: the repair's own build and cross-family check qualify it, comment coverage
  included. The detector and its threshold are unchanged (SD-285).
- **SD-287 (Q37):** option **A**. `Judgments._independent` is repaired on `ssds-rules/4` as a D4 conformance repair:
  an author of the judged content is never independent (Manual §5.10 (f)), and a `NON_AUTHORSHIP_ATTESTATION` admits a
  human only where authorship is unknown (the Manual's and catalogue's attestation rule). It comes with tests and a
  cache bump. `/1`-`/3` stay frozen (SD-229, SD-267; Q37's text cited SD-266, which is RQ-3, in error); there the
  defect (every independence-requiring judgment, offer-review acceptance on `/3`, Admission's ADJUDICATION and
  PLAN_ACCEPTANCE checks) is disclosed as a known limitation at L10, like F-REVAL-1.

Not built: option A, the genesis scan repair and the `/4` independence repair are built by later Phase G work. No
admitted record changes.

**152. Q39 answered (2026-12-03).** The accepted S-42 register row makes slice 2 implement and qualify S42-ADOPTION,
whose ruleset-adoption owner is unbuilt. Codex Astra's slice 2b preconditions draft (`50dc511d`, Claude recheck PASS)
gave three options and recommended A, building that owner before slice 2 closes; the coordinator recommended B, closing
slice 2 on its other receipts and moving the adoption work to a named later G2 package, with G2 open until it
qualifies. The author asked in the session:

> Q39: build the ruleset-adoption owner within slice 2, or close slice 2 without it?

The stakeholder replied:

> B, later G2 package

The decision:
- **SD-288 (Q39):** option **B**. Slice 2 closes without S42-ADOPTION. S42-ADOPTION, A07's distinct-stakeholder leg and
  their policy, refusal, cache, F1 and frozen-system controls move to a later G2 package, which the coordinator names
  **L9h** in the gate-lift plan. None of these obligations is waived: S-42 and A07 stay open as a whole, and G2 does
  not close, until L9h qualifies. S-42's grammar and permission rules (SD-281) and S-43's `SCHEMA_POLICY` binding
  (SD-284) are unchanged.

Not decided: Q40 (the N9, N4 and R1 readings and the F3 archive). Not built: L9h. No admitted record changes.

**153. Q40 answered (2026-12-03).** Codex Astra's slice 2b preconditions draft (`50dc511d`, Claude recheck PASS) put
three readings and one cleanup, each with options and a recommendation. The author asked in the session:

> Accept the four Q40 recommendations (N9, N4, R1, F3)?

The stakeholder replied:

> Accept all four

The decisions, each option **A** of the draft's §§3-6:
- **SD-289 (N9):** a review witnesses a subject's missing-record coverage only if its obligation targets that exact
  subject triple. Records that name only a unit are sources only where a clause of the catalogue's population
  `P(H,T)` (§13.5) justifies them, and the detailing must show that no material source is hidden.
- **SD-290 (N4):** Admission refuses a recognized typed human disposition whose references are missing or whose
  resolution has an incompatible target or root. An answer that does not match its question has no effect and is not
  refused for that reason.
- **SD-291 (R1):** disclose in the slice 2 detailing §6 and at L10 that the version refusal hides a separately detected
  shape error, and restore that error beside the refusal. The order of checks and the frozen systems are unchanged.
- **SD-292 (F3):** archive the two committed review probes as `.py.txt`, with their bytes, the original manifest and the
  record bodies kept, and a map from the old names to the new ones.

Not decided: any new witness task or obligation. Not built: SD-289 to SD-291.

**154. Q41 answered (2026-12-03).** SERIOUS CHALLENGE SC-7B0S2-W1 (revision 4, `1c23576d`) showed that some gates have no task
that can supply their source coverage, and gave options A to D. A Codex Astra check at `013fc966` recommended A, as the author
did. The author described the four options in the session, said that the choice sets the direction for a design whose text
comes back for approval before anything is built, and that the author would add a rule keeping the content's known authors out
as investigators. The author asked:

> How should SSDS get a gate's missing source coverage?

The stakeholder replied:

> Investigation on request

The decision:
- **SD-293 (Q41):** option **A**, as the direction to design: an admitted request for the coverage of an exact subject
  revision issues one investigation bound to it, whose result can witness coverage. A later source needs another request.

Not decided: the amendment text, including who may request or investigate. Not built: any of it. Until then the affected gates
wait.

**155. Q42, Q43 and Q44 answered (2026-12-03).** Plan revision 234 (`8f50e46b`) put three things together. The author described them in
the session: slice 2b with its plan details and the loss record's display rule; the gate coverage rules (amendment A18, full text
linked); and separate approvals, "as a direction", with the rule text to be seen before anything is built. The author also named what
stays blocked, and recommended accepting all three. The author asked:

> Accept slice 2b, the gate coverage rules and separate approvals?

The stakeholder replied:

> Accept all three

The decisions:
- **SD-294 (Q44):** 7b-0 slice 2b is accepted as built at `c2524240`, with the slice 2 detailing including §§12.1-12.5. §12.5's display of a
  loss record's human keys is accepted as a delta to §4. The parts revision 234 lists as not closed stay open.
- **SD-295 (Q43):** amendment A18 is accepted on `0593a480`, with both of its choices as recommended: any producer already authorized to
  report may request, the target's authors included; the investigator must be a fresh one outside the recorded authors and their lineages, with
  unknown authors disclosed. Applied to the Manual and the catalogue.
- **SD-296 (Q42, SC-LG-1):** for content that stays LEGACY, option **D**, separate approvals, as the direction to design. The legacy process's
  acceptance makes the subject valid; an SSDS gate approves only the SSDS work on it. The amendment text comes back for acceptance before any
  build.

Not decided: integration of revisions 223-234. Not built: A18, SD-296.

**156. Q45 answered (2026-12-06).** Plan revisions 235 and 236 put two texts together: amendment A19, the separate approvals for LEGACY
content that SD-296 chose, with its effect 3 (an item's gates skip subjects of kinds no one gates) added after slice 3's finding and corrected by
Codex Sol; and G2 workplan revision 18's S-44 row, A18's register entry. The author described both in the session, linked A19's full text,
recommended accepting both, and said slice 3's last four cells wait on A19. The author asked:

> Accept the updated separate approvals text and the plan entry for the coverage rules?

The stakeholder replied:

> Accept both

The decisions:
- **SD-297 (Q45):** amendment A19 is accepted on the text of `PROPOSED-LEGACY-APPROVALS-AMENDMENT-DRAFT.md` at `claude/round-236`, with Q3 as recommended (SD-125 stays a separate
  amendment). Applied to the Manual and the catalogue.
- **SD-298 (Q45):** G2 workplan revision 18 is accepted: S-44, A18's coverage investigation route, binds.

Not decided: integration of revisions 223-236. Not built: A19.

**157. Q7f, Q46, Q47 and Q48 answered (2026-12-06).** Earlier the same day the stakeholder answered the integration of revisions 223-237
with "Yes, integrate": the local working branch and `codex/l8-next` were fast-forwarded from `e5383ffe` to `14b0b54b`; nothing pushed.
Plan revision 238 (`d7d9b1e9`) then put together L9g round 2, the F-RP79B repair, the REREVIEW detailing (revision 2, raising SERIOUS
CHALLENGE SC-RR-1 and questions Q-RR-1 and Q-RR-2) and the L9g.3/L9g.4 hand-back draft; Codex Astra's cross-family check passed all three
parts and sustained SC-RR-1, and the same-family check of the repair passed. The author batched Q7f and Q46-Q52
(`scratch-l9-2026-11-20/QUESTIONS-2026-11-23.md`, untracked), each with a recommendation, and asked four of them in the session:

> Q7f: Round 238 (plan revision 238, d7d9b1e9: L9g round 2, the F-RP79B engine repair, the REREVIEW detailing, the hand-back draft) passed both families' checks and the full suite (288/288). Fast-forward local ssds-8.0-graph-native-architecture and codex/l8-next from 14b0b54b to d7d9b1e9 (unpushed)?
>
> Q46, SERIOUS CHALLENGE SC-RR-1: a human's passing item-level answer, superseded by the same author's adverse review that is later revoked, leaves the item answered and open with no route (the supersession rules never restore passing support but do restore adverse). How should it be fixed?
>
> Q47 (Q-RR-1): REREVIEW will exist only on system /4. Accept that the adverse item-level strand on /1-/3 stays as a known limitation, with cutover to /4 as the remedy (as SD-267 did)? Note the /3-to-/4 transition owner does not exist yet.
>
> Q48 (Q-RR-2): in history H3 both REVALIDATE (for the live passing record) and REREVIEW (for the revoked adverse answer) would derive for one item. Which rule?

The stakeholder chose, in order:

> Yes, integrate (Recommended)
>
> B: add a route (Recommended)
>
> Yes, known limitation (Recommended)
>
> A: precedence (Recommended)

The local working branch and `codex/l8-next` were fast-forwarded from `14b0b54b` to `d7d9b1e9`; nothing pushed. The decisions:
- **SD-299 (Q46, SC-RR-1):** option B. A recovery route is added in the item-level family for an item whose passing answer is
  superseded by an adverse review that is later revoked, by an amendment that states how the live successor is chosen and what multiple
  tips, standing objections, moved outputs and a pending challenge do. The supersession rules (Manual §5.5; catalogue §5.2, §5.5, §5.10)
  are not changed. The amendment text comes back for acceptance before it is built; until then H2 stays pinned and disclosed (N23) and
  SC-RR-1 stays open.
- **SD-300 (Q47, Q-RR-1):** `REREVIEW` is built on `ssds-rules/4` only. On `/1`-`/3` the adverse item-level strand is accepted as a
  known limitation, with cutover to `/4` as the remedy, as SD-267 did for F-REVAL-1; the `/3`-to-`/4` transition owner does not exist
  (N10). The `/1` completing cells stay expected failures citing SD-300.
- **SD-301 (Q48, Q-RR-2):** option A, precedence. When row 2(a) derives `REVALIDATE` for the live passing successor of an item-level
  answer, row 2(b) derives no `REREVIEW` for that item's revoked adverse original; a history in which row 2(a) supplies no route still
  gets row 2(b)'s. The rule binds through a G2 register row, drafted with SD-299's amendment and brought back for acceptance with it.

Not decided: Q49-Q52 (SD-125/SC-G2; end 10's transition owner; the unexecuted legs; the holder-class default and SC-7B0S2-W1's closure).
Not built: `REREVIEW`, SD-299, SD-301.

**158. Q49, Q50, Q51 and Q52 answered (2026-12-06).** The remaining stakeholder items of the L9g.3/L9g.4 hand-back draft (revision 3,
§6.2, S1-S7) were batched as Q49-Q52 in the same file, each with a recommendation. The author asked in the session:

> Q49 (S1), SC-G2: SD-125 already chose the direction (reliance through validity on a LEGACY subject with no current acceptance is provisional, P), with its Manual amendment to be drafted at Phase G's exit. Draft that amendment now (as A21, checked, then brought for acceptance before L10), or carry SC-G2 open through L10 as a failing-closed disclosure?
>
> Q50 (S5): end 10's /3-to-/4 trajectory has no transition owner, so a real ledger on /1-/3 cannot move to /4 (this is also SD-300's remedy). Commission a transition owner before G2 exits, or accept the gap (N10) for G2 and commission it later, before any F1 lift?
>
> Q51 (S2-S4): dispose these unexecuted legs as disclosed known limitations at L10? (a) the SD-249 real-ledger read's missing boundary record (as SD-283 did for PG12-Q), (b) G-4's positive real-writer leg (stays BLOCKED with its consumer receipt), (c) SC-G2's P cases, SD-111's positive move, the A12 cases and the 362af9f reissue leg.
>
> Q52 (S6, S7): accept the holder-class default (HUMAN, else REVIEWER; G2 revision 13 row 2) and record SC-7B0S2-W1 as closed (A18 built)? SC-GP-R1's closure waits for its owner's proposal.

The stakeholder chose, in order:

> Draft it now (Recommended)
>
> Accept for G2 (Recommended)
>
> Dispose all (Recommended)
>
> Yes to both (Recommended)

The decisions:
- **SD-302 (Q49, SC-G2):** SD-125's Manual amendment is drafted now as **A21**, checked by both families, and brought for acceptance
  before L10. SC-G2 stays open, failing closed, until A21 is accepted and built.
- **SD-303 (Q50):** end 10's missing `/3`-to-`/4` transition owner (N10) is accepted as a disclosed G2 limitation. The owner is
  commissioned as later work, before any F1 lift.
- **SD-304 (Q51):** disposed as disclosed known limitations at L10: (a) the SD-249 real-ledger read's missing R8 boundary record, as
  SD-283 did for PG12-Q's windows; (b) G-4's positive real-writer leg, carried BLOCKED with its consumer receipt; (c) SC-G2's P cases,
  SD-111's positive move, the A12 cases and the 362af9f reissue leg. As the question's option said, SC-G2's P cases are built and
  executed instead if A21 is accepted and built before L10.
- **SD-305 (Q52):** G2 revision 13 row 2's holder class binds as stated there: HUMAN when the list names no agent class, else REVIEWER.
  SERIOUS CHALLENGE SC-7B0S2-W1 is closed: A18 (SD-293, SD-295) answers it and is built (`2d75669f`). SC-GP-R1's closure waits for its
  owner's proposal.

Not built: `REREVIEW`, A20 (SD-299, SD-301), A21 (SD-302).

**159. SC-A21-1 and Q-A20-1 answered (2026-12-06).** Drafting A21 (SD-302), its Claude author raised SERIOUS CHALLENGE SC-A21-1
(`claude/a21-draft` `e13c84ba`, draft §0): SD-125's §19.5 leg, read through §19.3's reconstruction status (A11) inside `valid(s)` as
SD-125, SD-134 and A11's proposal §5 compose it, is non-monotone in S2 currency and breaks Manual §5.6/§5.8; a status-only leg would also
turn A13's fenced changed-cutover subject (§19.5, SD-252) from F to P. An independent Claude check sustained it and reproduced both in
code (`scratch-l9-2026-11-20/A21-CHECK-CLAUDE.md`). Drafting A20 (SD-299, SD-301), its author found that H2 on `/1`-`/3` is not the
strand SD-300 accepted (Q-A20-1); the A20 check agreed. The author asked in the session:

> SERIOUS CHALLENGE SC-A21-1 (sustained by an independent check and reproduced in code): SD-125's §19.5 leg was to read A11's reconstruction status inside validity, but that status depends on other subjects' validity in both directions, so reliance could rise when upstream validity falls, breaking the Manual's single-fixed-point rule (§5.6), and it would also turn A13's fenced cutover from F to P. How should the leg be realized?
>
> Q-A20-1: your SD-300 accepted the /1-/3 strand of revoked adverse item-level answers as a known limitation. A20's history H2 (a passing answer whose live successor is a revoked adverse review) is a different strand on /1-/3, since A20 is /4-only. Add H2 to the same known limitation, with cutover to /4 as the remedy?

The options shown for the first were "(B) strict surrogate (Recommended)", "(D) narrow SD-125" and "B-flat (simplest)"; for the second,
"Yes, add it (Recommended)" and "No". The stakeholder chose, in order:

> (B) strict surrogate (Recommended)
>
> Yes, add it (Recommended)

The decisions:
- **SD-306 (SC-A21-1):** A21's §19.5 leg is realized by option (B) of the draft's §0 (revision 1, `0926b70f`), not by reading §19.3's
  status inside S2: reliance is provisional only when a standing counting record on the exact current triple, and every standing counting
  record of the current scope bridged to it by acting, unvetoed equivalences of A11's three classes, reach the minimum status, and no
  `ACCEPTANCE` of any outcome, on any triple of the subject, is admitted at or after its tenure start or bound to it (§7.6). §5.6 and A13's
  F are kept; A11's "makes nothing valid" sentence is amended to name this reader. SC-A21-1 is answered when A21 is accepted.
- **SD-307 (Q-A20-1):** H2 on `ssds-rules/1`-`/3` joins SD-300's known limitation, with cutover to `/4` as the remedy.

Not built: `REREVIEW`, A20, A21.

**160. SD-306's tenure clause narrowed (2026-12-07).** The cross-family check of A20 revision 1 and A21 revision 3 (Codex, assigned
`gpt-6.2-sol`, at `claude/a20-a21-check` `c55c386e`; `scratch-l9-2026-11-20/7b0-slice2/CODEX-A20-A21-CHECK.md`) returned NO-PASS on
both. In Part 2 it sustained SC-A21-1 and raised a SERIOUS CHALLENGE against SD-306's literal tenure clause (A21 §2 R-6): a cutover
carrier can record a prospective passing acceptance in its `NATIVE` frame that is never enacted (pending or abandoned). That acceptance
never acts, yet the literal clause would turn the fallback from P to F, possibly for the rest of the tenure, against Manual §5.2, which
lets only acting records support or withdraw support. The stakeholder had already been told the author's drafts carried a literal and a
narrowed reading of R-6. The author asked in the session:

> Sol's check of A21 raised a SERIOUS CHALLENGE against SD-306's tenure clause (R-6), and A21 can't be repaired until you choose a reading. Read literally, any passing acceptance admitted in the subject's tenure turns the reconstructed-ancestor fallback from P to F. That includes one a cutover carrier recorded but never enacted, which may be pending or abandoned. Manual §5.2 says only acting records support or withdraw support, so the literal reading conflicts with it. Under the narrowed reading, a passing acceptance counts only if it acts in the evaluated state. The adverse in-tenure test and (d)'s standing-adverse protection stay literal, and A13's fenced case stays F. Both Sol and the same-family checker prefer the narrowed reading. Which reading should A21 use?

The options shown were "Narrowed (Recommended)" and "Literal, with exception". The stakeholder chose:

> Narrowed (Recommended)

The decision:
- **SD-308 (amends SD-306's tenure clause):** in SD-306's condition "no `ACCEPTANCE` of any outcome, on any triple of the subject, is
  admitted at or after its tenure start or bound to it (§7.6)", a **passing** acceptance counts only if it acts in the evaluated state.
  An adverse acceptance keeps the literal in-tenure or bound test, and the exact-triple standing adverse protection is unchanged. The
  tenure test for a prospective `/4` frame is stated explicitly through the existing own-enactment filter. A13's fenced subject stays F.
  No Manual exception to §5.2 is made. The rest of SD-306 stands.

Not built: `REREVIEW`, A20, A21.

**161. A20 accepted; A21's R-5 and R-5b settled; a short Sol check of A21's last repair first (2026-12-07).** After item 160,
A20 was repaired to revision 2a (`claude/a20-draft` `c6f06031`): the cross-family check's B1 and B2, then the same-family check's
notes; Codex (assigned `gpt-6.2-sol`) rechecked it PASS (`scratch-l9-2026-11-20/7b0-slice2/CODEX-A20-A21-RECHECK.md`, Part 1).
A21 was repaired to revision 5a under SD-308 and checked same-family; Codex's recheck of 5a was NO-PASS on one blocker (an
acting member's case was stated as T or F, though §5.5's ordinary equation can give P); revisions 5b and 5c (`claude/a21-draft`
`723f1e85`) repaired it and its notes, checked same-family PASS (`scratch-l9-2026-11-20/A21-REV5B-CHECK-CLAUDE.md`). Both were
frozen together at `claude/a20-a21-final` `b1434633`. The author asked in the session:

> A20 revision 2a (the second REREVIEW route for H2, with register row S-45) passed Sol's recheck and the Claude check. Its remaining sub-questions each carry a recommendation: one REREVIEW per revoked live successor (Q-A20-2); S-30 (ii) stated in the catalogue row for both forms (Q-A20-3); `lost` stays A1 in the A1→P2→A3 neighbour (Q-A20-4); REVIEWER as holder (Q-A20-6); the detailed reading lives in the draft (Q-A20-7). Accept A20 with S-45 on those recommendations?
>
> Sol's recheck of A21 found one blocker: wording that treated validity as only T or F when an acting member exists, although the ordinary rule can give P. Revisions 5b and 5c fixed it, and a Claude check passed. Sol has not seen that fix. Should Sol do a short check limited to that fix before you accept A21?
>
> A21 sub-question R-5: should the reconstructed-ancestor leg treat the subject's gates as empty, with a standing gate REJECT still blocking? Without it, the leg does nothing for gated UNGOVERNED subjects, and NATIVE ones need their gates before acceptance. Sol and Claude both favor it.
>
> A21 sub-question R-5b: should R-5's exception extend to required judgment kinds, read as empty, with a standing adverse judgment of a required kind on the exact triple blocking? It would widen who can rely on the fallback and move further from how A19 treats LEGACY. No one has checked whether any policy in use needs it.

The options shown were "Accept as recommended (Recommended)" and "Not yet"; "Short Sol check (Recommended)" and "Accept on
Claude check"; "Yes, gate exception (Recommended)" and "No, uniform gates"; "No, keep kinds binding (Recommended)" and "Yes,
extend R-5". The stakeholder answered:

> Recommended to all the questions.

The decisions:
- **SD-309 (A20 accepted):** Manual amendment A20, revision 2a (`c6f06031`, draft blob `26908e78`), with G2 register row S-45
  (revision 19), is accepted on its recommendations: one `REREVIEW` per revoked live successor (Q-A20-2); S-30 (ii) stated in the
  catalogue §10.2 row for both forms (Q-A20-3); `lost` stays A1 in the A1 -> P2 -> A3 neighbour (Q-A20-4); form 2 takes the same
  precedence beside a lost passing tip (Q-A20-5, delegated by SD-299); holder `REVIEWER` (Q-A20-6); the detailed reading stays in
  the draft's §2 (Q-A20-7). It is applied verbatim to the Manual, the catalogue and the register with its lifecycle lines, and
  built on `ssds-rules/4` with `REREVIEW`. SC-RR-1 is answered on `/4` once built and qualified.
- **SD-310 (A21's last repair):** before A21 is brought for acceptance, a short Codex Sol check limited to the revision 5a ->
  5c diff is run, so the exact text has a cross-family pass.
- **SD-311 (A21 R-5):** the reconstructed-ancestor leg reads the subject's gates as empty, a standing gate `REJECT` on the
  exact triple blocks, and required judgment kinds stay binding.
- **SD-312 (A21 R-5b):** not adopted. Required judgment kinds bind under term (3); revisit only if a policy in use names
  required kinds for a domain with `UNGOVERNED` subjects.

Not built: `REREVIEW`, A20, A21. A21 is not accepted.

**162. A21 accepted (2026-12-07).** Under SD-310, Codex (assigned `gpt-6.2-sol`) checked the A21 revision 5a -> 5c delta at
`claude/a20-a21-final` `b1434633` and passed it with two notes (`scratch-l9-2026-11-20/7b0-slice2/CODEX-A21-5C-DELTA.md`). The
author applied them as revision 5d (`claude/a21-draft` `78a8059a`; wording and cell detail only). A20 was applied at
`claude/a20-apply` `5f3c686f`. The author asked in the session:

> A21 revision 5d (provisional reliance on a subject with no acting acceptance: LEGACY, reconstructed ancestor under SD-306/SD-308, EXTERNAL; register row S-46) has passed Sol's delta check and the Claude checks; 5d only applies Sol's two wording notes. R-5 (yes) and R-5b (no) are already decided. The remaining sub-questions each carry a recommendation: threshold = the domain's cutover minimum; confirm R-1, R-2, R-4; /4 schema 2 only (/1-/3 keep F, a known limitation); the kinds partition; term (2)'s adverse-consultation clause; discharge unchanged; the inspectability default; one S-46 row; and the conservative X8 reading (an earlier adverse consultation keeps the fallback off until an import gives T). Accept A21 with S-46 on those recommendations?

The options shown were "Accept as recommended (Recommended)" and "Not yet". The stakeholder chose:

> Accept as recommended (Recommended)

The decisions:
- **SD-313 (A21 accepted):** Manual amendment A21, revision 5d (`78a8059a`), with G2 register row S-46, is accepted on its
  recommendations: the threshold is the domain's cutover minimum (M §0.6, `reconstruction_minimum` overrides, SD-228), with
  no reconstructed ancestor in a domain that has none; R-1, R-2 and R-4 are confirmed; R-3, `ssds-rules/4` at activated schema
  2 only, with `/1`-`/3` and the real ledger keeping `F` as a known limitation (cutover the remedy, as SD-267 and SD-300); the
  kinds partition of draft §7 item 6; term (2)'s adverse-consultation clause (SD-297 Q3); discharge of an A21 `P` unchanged
  (M §10.4/§10.5); the inspectability default (§4); one register row S-46; and X8's conservative reading, that an earlier
  acting, unsuperseded adverse consultation keeps the fallback off after a later `ACCEPTED` consultation alone, until an
  import gives `T`. With SD-306, SD-308, SD-311 and SD-312, it is applied verbatim to the Manual, the catalogue and the
  register with its lifecycle lines, and built on `/4` behind a derivation-version bump. SC-A21-1 is answered. SC-G2 stays
  open, failing closed, until A21 is built and qualified (SD-302).

Not built: `REREVIEW`, A20, A21.

**163. The REREVIEW/A20/A21 build's open questions (2026-12-12).**

The coordinator built `REREVIEW`, A20 and A21 on branch `claude/rr-build`. The detailing is revision 3j and the final code
commit is `75d9054104`. Codex Sol reviewed the build twice (`qualification/ssds80/RR-BUILD-REVIEW-62016C39-CODEX.md`,
`RR-RECHECK-C7441CE3-CODEX.md`), and same-family checks followed (records `RR-REPAIR-1E097A6F-CLAUDE.md`,
`RR-REPAIR2-75D90541-CLAUDE.md`). Two SERIOUS CHALLENGEs and two dispositions were open. The author asked in the session:

> REREVIEW build, SERIOUS CHALLENGE (detailing §11 item 17): must a REVIEW's judged-content (output) entries be EXACT under catalogue §4.3? If yes, a non-EXACT entry is a pre-existing Admission gap to fix, and the covered-move strand can't arise. If no, the challenge stands against catalogue §13.7/§10.2: an item can be left OPEN with no route.
>
> SERIOUS CHALLENGE SC-A8-CYC: when equivalence hops form a cycle, which A-8 rule should name the subjects that make a value provisional? Exact naming is NP-hard in general. (c) is built provisionally: exact search under a 200,000-step budget per query, with an 'attribution incomplete' line if the budget runs out. The budget value and pass rule would be fixed by this ruling.
>
> Do you accept these REREVIEW/A21 cells as source-bound stops with claim limits? Each premise is refused by the deployed code, and a test pins the refusal. The stops: ItemLevelBuild4's '*' NATIVE premise (REREVIEW/A20 cells keep the older l3c fixture's widened genesis), /1-/3 NATIVE contrasts, and X4's UNCLASSIFIED mode.
>
> Manual §7.6/§19.4: should a subject declared directly over a NATIVE subject's files need a prospective acceptance, as promoting a part over the same files does? Today it needs none, so A21 can make it P on status records alone. If yes, the term-(3) NATIVE cells lose their deployed path.

The options shown were:
- question 1: "Yes, EXACT (Recommended)" and "No, non-EXACT allowed";
- question 2: "(c) Budgeted exact (Recommended)", "(b) Certified only", "(a) Walk reading" and "(d) Refuse back hops";
- question 3: "Accept with limits (Recommended)" and "Build first";
- question 4: "Record as owner item (Recommended)", "Yes, require acceptance" and "No, as built".

The stakeholder answered:

> Yes, EXACT (Recommended); (c) Budgeted exact (Recommended); Accept with limits (Recommended); Record as owner item (Recommended)

The decisions:
- **SD-314 (catalogue §4.3, detailing §11 item 17):** a `REVIEW`'s judged-content (output) entries are target entries and
  take `EXACT` under catalogue §4.3. Consequences:
  - Admission's review minimum checks unit, revision and coverage but not class (`review_minimum_codes` ->
    `workflow.covers_outputs`). A non-`EXACT` output entry is therefore a pre-existing D4 Admission gap. It goes to the D4
    Admission owner; enforcing the class, and how already admitted records are treated, are that owner's detailing.
  - The covered-move strand of item 17 rests on a history the accepted rule refuses, so the SERIOUS CHALLENGE is answered,
    not routed to catalogue §13.7/§10.2.
  - RR-7's m4 obligation (S-30 B-ii) stays open until it is closed on an admissible trajectory, or by a source-bound
    equivalence argument.
  - The `CoveredMove4` cells pin what derivation does on a history that Admission should refuse.
- **SD-315 (SC-A8-CYC, A-8 attribution on cyclic hop graphs):** option (c), as built at `75d9054104`. The rule:
  - Exact naming of the hops on paths that visit no revision twice.
  - One step budget of 200,000 steps per `blocked` evaluation, shared by all its searches, with the two-pass rule.
  - Only certified hops are named when the budget runs out, and the line "attribution incomplete: ..." is shown.

  The budget value and the pass rule are fixed by this decision. Changing either changes signed gate cores, so a change
  needs its owner and a derivation-version change. SC-A8-CYC is answered.
- **SD-316 (source-bound stops):** these stops are accepted as bounded evidence, with their claim limits and pinned
  refusals:
  - `ItemLevelBuild4`'s `"*"` `NATIVE` premise. The `REREVIEW`/A20 cells keep the l3c family's widened genesis, which
    stays a pre-existing owner item.
  - The `/1`-`/3` `NATIVE` contrasts.
  - X4's `UNCLASSIFIED` mode.
- **SD-317 (newly declared subject over `NATIVE` files):** recorded for the Manual §7.6/§19.4 owner, with the S-46 owner
  affected, as a possible production gap; it is not decided here. The term-(3) `NATIVE` cells keep their deployed path,
  with the claim limit that whether the accepted text admits such a history is open.

Not yet accepted: the `REREVIEW`/A20/A21 build, which waits on m4 (SD-314), one Codex Sol check of the production delta
since its recheck, and the build's acceptance.

**164. SERIOUS CHALLENGE SC-RR-CONTAIN (2026-12-12).**

Closing m4 under SD-314 (commit `6ed1283a`, cells `test_rereview_build.ContainedMove4` at both schemas), the builder found
the item 17 strand on a history admitted through signed Admission in which every review content entry is `EXACT`. Part
`o1`'s review covers the output `records.body` through its `EXACT` entry on the containing unit `records`, which accepted
text admits (SD-165, C19 (a); integration design I2, `SSDS-8.0-G2-INTEGRATION-DESIGN.md` l.675-678; SD-268 (a)). Another
plan's `MIGRATE` item then changes only the manifest scope of `records.body`. Catalogue §1.5's `cid` includes the term
arguments, so `records.body`'s revision moves while `records`'s does not. The part's review stays current, both parts stay
`DISCHARGED`, and the item-level wait of Manual §13.7 ("waits while a part's outputs have moved"; `workflow.py`
`_item_level_route`) never ends: no `REREVIEW` for form 1, and for row 2 (a) a lost item-level `PASS` with no `REVALIDATE`.
The item stays `OPEN` with no route. The same-family check (`RR-FIX-CHECK-M4-CLAUDE.md`) could not falsify the strand and
re-owned it to Manual §10/§13.7. The wait itself predates the build: at the integrated base `1f5436be`, row 2 (a)
(SD-242) already held it (`workflow.py` l.1535-1536); the build (`5f0347f890`) moved it into `_item_level_route` and
extended it to `REREVIEW` forms 1 and 2. So SD-314's second consequence holds for `CoveredMove4`'s history, not for this
one. The author asked in the session:

> A new SERIOUS CHALLENGE (SC-RR-CONTAIN) in the REREVIEW/A20/A21 build has been confirmed by the check. Setup: a review's EXACT entry on a container unit covers its member output, which accepted text allows (SD-165, I2). Another plan then changes only the member's manifest scope. The member's revision moves but the container's doesn't. The part stays discharged, Manual §13.7's 'wait while a part's outputs have moved' never ends, and the item is stuck open with no route. The same wait already exists in integrated code for row 2(a) (SD-242); this build extends it to REREVIEW. Owner: Manual §10/§13.7. How should it be handled?

The options shown were "Claim limit + amendment later (Recommended)", "Amend now: coverage basis" and "Amend now: member
move reopens". The stakeholder answered:

> Claim limit + amendment later (Recommended)

The decision:
- **SD-318 (SC-RR-CONTAIN):** the build is not held for this challenge.
  - The strand is recorded as a claim limit of the `REREVIEW`/A20/A21 build and of the integrated row 2 (a) route: when a
    term-only change moves a contained output's revision but not its covering container's, the item-level wait does not
    end and the item stays `OPEN` with no route.
  - The `ContainedMove4` cells pin today's behaviour as observed, not endorsed. They close m4 (route (a)); they flip under
    any amendment that ends the wait.
  - SC-RR-CONTAIN stays open for its owner, Manual §10/§13.7, with SD-165 and SD-268 (a) co-affected. An amendment draft
    resolving it is follow-up work; it is not decided here.

Provenance: the last clause of SD-318's second bullet was reworded at `fb4f12fb77`, before integration, from "they flip
if the amendment adopts the coverage-basis reading" to the present text, after the same-family recheck's N1
(`RR-FIX-RECHECK-M4-B1642AE4-CLAUDE.md`). The clause is the author's prediction, not part of the stakeholder's choice.

Not yet accepted: the `REREVIEW`/A20/A21 build, which waits on one Codex Sol check of the production delta since its
recheck, and the build's acceptance.

**165. The `REREVIEW`/A20/A21 build accepted (2026-12-13).** Both conditions left by item 164 were met: Codex Sol's final
check was NO-PASS on one blocker (B1, `RR-FINAL-B1642AE4-CODEX.md`), repaired, and its recheck passed at the final code
commit `fb4f12fb77` (`RR-B1-RECHECK-FB4F12FB-CODEX.md`). The full suite at that commit passed (293 modules, 5392 tests, 0
failures, 0 errors, 11 skips, 5 expected failures), recorded in gate-lift plan revision 240 at `7cb9d47f26`. The author
listed as still open and not part of the build the Manual §10/§13.7 amendment for SC-RR-CONTAIN (SD-318), the D4 Admission
`EXACT` class check (SD-314), SD-317, L9g.4 and G2 itself, and asked in the session:

> do you accept the REREVIEW/A20/A21 build and want me to integrate it?

The choices shown were "Accept and integrate: I record the acceptance, then fast-forward the working branch
`ssds-8.0-graph-native-architecture` and local `codex/l8-next` from `1f5436be` to `7cb9d47f26`. Nothing is pushed." and
"Not yet: everything stays on `claude/rr-build`." The stakeholder answered:

> Accept and integrate

The decision:
- **SD-319 (build accepted):** the `REREVIEW`/A20/A21 build on `ssds-rules/4` (derivation `ssds-derivation/32`, final code
  `fb4f12fb77`) is accepted with the claim limits of SD-316 and SD-318, and integrated locally at `7cb9d47f26`, unpushed.
  It closes none of the open items listed above.

**166. The L9g.4 accounting questions S12 to S15 answered (2026-12-13).** The hand-back accounting, revision 4
(`SSDS-8.0-G2-L9G-3-4-HAND-BACK-DRAFT.md`), passed its same-family checks' last points and Codex Sol's confirmation at
`c65c7e30` (`L9G4-CONFIRM-C65C7E30-CODEX.md`). The author put four questions in the session, each with a recommendation; S13
and S14 allowed several choices.

> S12: Nine L9g cases can't be run today: each is gated by an earlier decision, waits on something not built, or belongs to L10. Accept them as disclosed known limitations at L10, each staying with its owner?

Answer:

> Accept as limitations (Recommended)

> S13: Which of these two challenges should be closed? Their repairs are built and checked. SC-RR-CONTAIN stays open either way (SD-318).

The choices were "Close SC-GP-R1 (Recommended)", "Close SC-F-REBASE-REVIEW-1 (Recommended)" and "Close neither". Answer:

> Close SC-GP-R1 (Recommended)

> S14: Which older texts should be corrected at the next G2 revision to match the build? The rest would be carried to L10 as disclosed differences.

The choices were "Confirm the wait's code (Recommended)", "Correct the #42 label (Recommended)" and "Correct neither". Answer:

> Confirm the wait's code (Recommended)

> S15: When a candidate changes a D3 or D4 subject, the build lets only a human accept it there, though the accepted rules allow an eligible agent. It fails safe. What should happen?

Answer:

> Repair on /4 before L10 (Recommended)

The decisions:
- **SD-320 (S12):** the nine residual cases of hand-back revision 4 §3.3 are disclosed known limitations at L10, each staying
  with its owner. None is claimed as tested.
- **SD-321 (S13):** SC-GP-R1 is closed, with the limits N14, N16 and N18 kept. SC-F-REBASE-REVIEW-1 was not chosen and stays
  open, its `/4` repairs built (gate-lift revisions 219, 221 and 230).
- **SD-322 (S14):** for a unit's legal move between two non-native modes with no transition record, the code of the wait SD-202
  permits is `ENACTMENT_MISSING` with `OBLIGATION_PREDICATE_UNMET`, on `ssds-rules/3` and later. The G2 register's S-5 row
  and its model are corrected at the next G2 revision. Batch 10 #42's model label was not chosen: it stays as it is and the
  difference is a disclosure at L10.
- **SD-323 (S15, F-L9G4-2):** the acceptance routing of a D3 or D4 subject its own carrier changed is repaired on
  `ssds-rules/4` as its own checked slice before L10. Earlier systems keep today's behaviour, and D1 and D2 acceptance stays
  human-only.

Not asked here: the integration of `claude/l9g4`, which waits for its full suite.

**167. The exception in F-L9G4-2's repair, S16, answered (2026-12-14).** Codex Sol's review of the SD-323 slice
(`L9G4-2-REVIEW-5039A9C7-CODEX.md`) passed the ordinary path and returned NO-PASS on one point: the repair leaves out a subject the
candidate promotes, restores or newly declares, and SD-323 states no such exception. The same-family recheck
(`L9G4-2-RECHECK-6047B45F-CLAUDE.md`) had read disclosure as enough. The author explained the effect and both choices in the
session, recommended accepting the limit, and asked:

> Do you accept the old routing for newly created, split-out and restored subjects as a limit disclosed at L10, or should I repair those too?

Answer:

> Accept the limit

The decision:
- **SD-324 (S16):** the repair SD-323 ordered may leave out the acceptance of a D3 or D4 subject that the pending candidate promotes,
  restores or newly declares. It keeps the admitted reading there, and this is a disclosed known limitation at L10: where the
  candidate made that subject's content, no agent is offered the acceptance, every named human is, the candidate's own maker among
  them though that acceptance does not count, and it waits where no human is named.

SD-324 does not decide F-L9G4-3 or F-L9G4-4, nor whether a newly declared subject over `NATIVE` bytes needs an acceptance (SD-317).

**168. Amendment A22 accepted: an item-level review waits only for an open part (2026-12-14).** A22 revision 5
(`PROPOSED-ITEM-LEVEL-WAIT-AMENDMENT-DRAFT.md`, commit `8964dedf`, blob `cdb8cdd9`) answers SERIOUS CHALLENGE SC-RR-CONTAIN, which
SD-318 left with the owner of Manual §10 and §13.7. Codex Sol's recheck of revision 4 (`A22-RECHECK-B4BBA369-CODEX.md`) was NO-PASS on
text only; revision 5 makes its repairs. The author told the stakeholder that nobody had reviewed them since, put Q-A22-1 to
Q-A22-4 in the session with their costs and a recommendation of yes on each, and asked:

> Do you accept amendment A22 with all four recommended answers: accept all four, or not yet?

Answer:

> Accept all four

The decisions:
- **SD-325 (Q-A22-1):** A22's rule is adopted, with the costs its §7 lists, and may be built. The claim that it closes SC-RR-CONTAIN
  stays provisional, excluding items whose containers do not fully resolve, until SC-COVER-1 is resolved.
- **SD-326 (Q-A22-2):** `ssds-rules/1` to `/3` keep the strand as a known limitation, with cutover to `/4` as the remedy.
- **SD-327 (Q-A22-3):** A22 is built before L10.
- **SD-328 (Q-A22-4):** SERIOUS CHALLENGE SC-COVER-1 (A22 §8) is taken as its own small round before L10. It starts by running both
  its histories through signed Admission.

The stakeholder was told that the applied edits would be checked before anything is built. Not asked here: any integration.

**Follow-up to item 168 (2026-12-14).** Step 1 reproduced the difference between REFUSED status and derived membership
in signed H1 on /4 at schema 1 and activated schema 2. The stakeholder approved Codex's recommendations (“Continue with
your recommendations.”). In the old-target route-4 case, the review remains REFUSED on query and is absent from the derived
set. The standing objection stays actionable through its existing route. The new non-reviewable reason and no-part
objections share the existing item-level-no-part chain and its limit of three answers. Reconcile the Manual, catalogue
and A22-9 with this reading.

**169. SC-COVER-1 coverage and current support (2026-12-14).** The stakeholder answered "I accept your
recommendations." The decision binds the recommended rule, compatibility, and qualification order in the
session, detailed in `PROPOSED-SC-COVER-1-I2-COVERAGE.md` at `e5956ea70a91acc2ef3e42614f2aea37ce8aa975`.

- **SD-329:** For passing work reviews admitted on `ssds-rules/4`, require an exact output entry or a witnessed
  judged extent. A witnessed deletion requires work provenance, a governed before-image and verified absence
  throughout the selector's lookup domain. Read initial coverage at admission and recheck the witness in the
  evaluated state. A historical selector is still read after the declaration is removed.
- **SD-330:** Apply the check to current support, including catalogue §5.5 dependencies and already-admitted
  `/4` reviews. Preserve signed admission facts and identity, standing, and answer bindings. Use existing
  revalidation and A22 recovery routes. Systems `/1` to `/3` keep their frozen reading.
- Qualify the repair on signed historical and fresh Admission fixtures. The requested Claude Opus 5.5 review,
  A22 freeze, full suite and separate integration decision remain open. SC-RR-CONTAIN closure is provisional.

**Follow-up to item 169 (2026-12-14).** The stakeholder answered “Yes I approve. Proceed autonomously
and leave only questions you cannot decide to me in the end.” The approved I2 reading retains admitted
rename history. It reads `REPLACES` and `SUPERSEDES` from the original admitting view for the fixed
admission check and from the evaluated tree for the current check, including the actual pending frame.
This adjudicates the lineage rule exposed by SC-A. Qualification, freeze and integration retain their
separate evidence and authorities.

**170. Q-G3: the Phase G step 11 pilot repository (2026-12-16).** The stakeholder wrote: "Ok. I think mdstats is a
good candidate, and a first target that will be applied once SSDS is a stable release. I'll make a temporary copy
so you can test and play with it without risk of damaging the original." Claude Opus 5.5 then asked three questions,
and the stakeholder answered each:
- "Who owns mdstats? The plan needs the owner's written permission recorded before the pilot reads the copy."
  Answer: "I own it".
- "SD-122 asked for a public repository. Is mdstats public, and may the pilot's records published in this
  repository name its commit IDs, paths and counts?" Answer: "Private; IDs and paths OK".
- "Shall I start step 11's fixture-only work now (detailing, the dedicated clone reader, the hostile Git config
  test), without touching mdstats?" Answer: "Yes, start now (Recommended)".

- **SD-331, Q-G3:** the step 11 pilot repository is `mdstats`, owned by the stakeholder. The stakeholder supplies a
  temporary copy, and the original is never touched.
  - *Permission.* As owner, the stakeholder must give the Q-G3 permission in their own words, which Claude records
    verbatim in `PHASE-G-Q-G3-OWNER-PERMISSION-SSDS-8.0.md` before any access. Q-G3 stays deferred until that
    record covers items (i) to (v).
  - *Covered so far.* Part of (i), a temporary copy for testing. Part of (iii): commit identities and paths may be
    published.
  - *Not yet stated.* The rest of (i), including whether anything may be written into or derived from the copy
    (Q-G20). (ii), the ledger's copies of objects. In (iii), counts, classifications and content excerpts, which
    stay unpublished until the stakeholder allows them. (iv), retention and deletion. (v), findings.
  - *Context.* The stakeholder names `mdstats` as SSDS's first production target once SSDS is a stable release.
    That decides nothing about G3 or later gates.
- **SD-332, SD-122 amended for this pilot:** `mdstats` is private. By choosing it, the stakeholder replaces
  SD-122's "public" condition for this pilot.
  SD-122's other conditions are not yet verified: small, scientific Python, some notebooks or binary data, a
  reachable owner. The first authorized read checks them and reports any gap.
- **SD-333, step 11 started (fixture-only):** step 11's detailing, its dedicated clone reader (GR11) and its hostile
  Git configuration test (GR5) may proceed now on fixtures. Nothing reads, clones or opens the `mdstats` copy
  until the permission record is complete and the stakeholder authorizes that window. Every later window that
  touches the copy or the pilot ledger needs its own authorization, as in step 10. Other fixture tooling (genesis
  and replay) waits on Q-G20 and is not authorized by this answer.

**171. Q-G20: how the pilot gets a unit structure (2026-12-16).** After step 11a was complete, Claude Opus 5.5 put
Q-G20 (plan §7; SERIOUS CHALLENGE SC-G3, §3.9) with options (a), (a′), (b), (c) and (d), recommending (a). It said
that every option except (c) needs, from the stakeholder, the permission widened to cover the derived pilot
repository, the ledger's copies of its objects and their retention and deletion, and agreement that the G2 row's
"read-only clone" means the copy stays read-only and SSDS writes no repository it observes. It then asked: "How
should the mdstats pilot get an SSDS structure (Q-G20)?" The stakeholder answered: "(a) Derived replay".

- **SD-334, Q-G20 answered (a):** the pilot observes a derived pilot repository. An operator tool reads the
  stakeholder's copy and writes a separate new bare repository in which each upstream commit from the chosen
  baseline onward, along first parents, is re-created in order with the upstream tree plus one fixed `.ssds/`
  directory, the upstream author, committer, dates and message, and the previous pilot commit as its only parent.
  A mapping file pairs each pilot commit with its upstream commit. Genesis is at the first pilot commit, and the
  operator advances one branch of the pilot repository one commit at a time (SD-108's replay, applied to the pilot
  repository). This chooses SC-G3's route, with no Manual change. The option's costs as put: pilot commit
  identities differ from upstream's and records name both through the mapping; merge side branches are folded;
  `.ssds/` is present throughout. (The plan's rule that every pilot report names both identities is the plan's,
  GR45, not part of this answer.)
  - *Still open.* The answer chose the route. The permission widening and the G2-row reading that Q-G20 named are
    not yet given, so they go into the stakeholder's own-words permission record (SD-331). Until that record is
    complete and a window is authorized, nothing reads, clones or opens the copy (SD-333).
  - *Tooling.* SD-333 held the replay tooling until Q-G20 was answered. Its detailing on fixtures proceeds under
    SD-333; building it is asked separately.

**172. Q-G3: the owner's permission for the `mdstats` rehearsal (2026-12-17).** After Claude Opus 5.5 listed what
11d-ii needs, the stakeholder wrote: "Ok. Can you setup the working directory and clone a copy yourself? Do that
under <rehearsal folder>. Also draft the permission text." (The local path is written as `<rehearsal folder>` here,
by the stakeholder's item (iii) below.) Claude made the copy (Phase G plan §9, revision 82) and drafted the text. The
stakeholder asked "what's your recommendation for the items?", then said "Yes, fill in the draft with those
choices", and to "Do you adopt the permission text as written?" answered "Adopt as written", having signed it.
Asked whether to record the text with placeholders for its local paths or allow that one path, the stakeholder
answered "Use placeholders".

- **SD-335, Q-G3 answered:** the owner's permission is given, in the stakeholder's own words, recorded in
  `qualification/ssds80/PHASE-G-Q-G3-OWNER-PERMISSION-SSDS-8.0.md`. It covers Q-G3 (i) to (v) and Q-G20's two
  needs (SD-334): the derived pilot repository and map, the pilot ledger's copies of objects kept on this machine
  only, the reading of "read-only clone", publication limited to commit identities, repository paths, counts,
  sizes, wall times and file-type classifications (no local paths, branch or tag names or content excerpts),
  retention until the G2 gate review closes and deletion by Claude when the stakeholder says so, and findings
  reported to the stakeholder and recorded in the plan within those limits. Q-G3 is no longer deferred. Each
  window that opens the copy, the pilot repository or the pilot ledger still needs the stakeholder's authorization
  at the time (SD-333 and the permission's last paragraph).
- **SD-336, the copy:** SD-331 said the stakeholder supplies the copy. At the stakeholder's instruction Claude made
  it, a bare mirror of the stakeholder's local repository, read once under GR41's hardened Git environment, before
  the permission was recorded; the permission's item (i) records it. Nothing has opened the copy since.

**173. GR53's decisions after 11d-ii's window on the `mdstats` copy (2026-12-17).** Claude Opus 5.5 recommended
the tip the stakeholder works on as head; the stakeholder answered "Yes local, but on the copy specifically for this
test right?", and Claude confirmed the commit is read from the copy only. After the window Claude disclosed that it
had continued past two refusals caused by its own mistyped head identity, which GR53 says end the window, and put
its recommendations for decisions (b) to (e). Asked "Do you accept the survey as it stands, and my
recommendations?", the stakeholder answered "Accept all".

- **SD-337, the window stands:** 11d-ii's window (Phase G plan §9, revision 84) is accepted as run, the two
  refusals included; the copy was unchanged by `compare`. Decision (a), the head, is
  `630e44c2f3de2c0aefe5de5b0accd3c813b4d20b`.
- **SD-338, the baseline (b) and the cost (e):** the baseline is index 53 of head's first-parent line,
  `991ef40656f4d298dc4fa45b13066b95afd9d2c5`: 130 replay steps, 62 merges folded and 62 signatures removed, every
  top-level region of head already present. GR52's estimate makes Phase F's deferred real-size operations
  unnecessary for it.
- **SD-339, the `.ssds` contents (c):** coarse regions, one per top-level directory at the baseline, every subject
  `UNGOVERNED` with `OPAQUE` derived, plus the reserved leaves. The stakeholder reviews the drafted directory before
  11e's `prepare` ties it to the map (GR49).
- **SD-340, SD-122's criteria and Git LFS (d):** the criteria hold, with one gap recorded: the copy has no
  notebooks and little binary data. Git LFS: no.

**174. The pilot's `.ssds` directory (2026-12-17).** Claude Opus 5.5 described the coarse-regions draft (13
top-level directories at the baseline as `D4` units, all `UNGOVERNED`; the root files to `ssds.unclassified`; unit
identities `dot_github` and `dot_serena` for the two dot directories) and asked "Does the coarse-regions draft look
right to you?" The stakeholder answered "Approve the draft".

- **SD-341, the `.ssds` directory approved:** the coarse-regions draft in `<work>`, manifest SHA-256
  `8cf105d66c383e8896411fca22805963d6b799ffd30ca89a532316319667f089`, with `policy.toml` `schema = 1`, is the
  directory 11e's `prepare` ties to the map (GR49). A later change to it needs the stakeholder again.

**175. A systematic time and storage review of SSDS's deterministic machinery (2026-12-17).** After Claude Opus 5.5
named three cost risks, the stakeholder wrote: "Record them. Also, we should systematically consider how the SSDS's
deterministic machinery, that is, the program, should be optimized in terms of space (storage) and time (compute).
It is easier to devise the guiding algorithm that is optimal for the data structure we have, and if the current
data structure and storage format is not great for fast processing, consider better alternatives. Tiered cache
system is an option to prevent repeated computation or traversal of "hot" or "recent" history, stuff like that. You
are the computer science expert here, so I will leave the oversight to you, but that is a thing we should
systematically consider at this point." While the survey was being written, they added: "I mean you are the
algorithm expert here, so whatever algorithms you see out there that would improve whatever scaling on paths that
are critical, use them. Be creative. Do no be shy with the computational tricks you know." After the survey was recorded they added: "And by the way,
cache is just one simple, but general trick I know to save repeated compute. You should use it with discretion.
Consider load time difference between CPU cache, RAM and disk storage, and hit rate etc. I don't know where cache
could be used, you know the program architecture better than I do."

- **SD-342, performance as planned work:** the time and storage cost of SSDS's deterministic machinery is
  reviewed systematically, with the author overseeing the algorithms. The survey is
  `qualification/ssds80/PHASE-G-PERFORMANCE-SURVEY-SSDS-8.0.md`. Its changes come as planned steps (step 12), each
  detailed, checked and built under the Phase G plan, keeping every derived value identical unless a format change
  is separately accepted. A cache never becomes authority: the ledger and the content repositories stay the only
  sources, and a persisted cache is signed or re-verified before use. A cache is built only where its cost model
  (hit rate, miss and hit cost across CPU cache, RAM and disk, upkeep) shows it pays (survey §7).

**176. Resource limits for SSDS (2026-12-17).** The stakeholder wrote: "And also be aware of the storage limit. The
program should set the limit to how much it can load into the RAM depending on how much RAM is installed on the
machine. This is also true for the disk storage. There needs to be some limit. This is configurable, but by default
should not take up memory and disk storage from other program and the system. I will say a conservative 50% of
installed ram should be a default ceiling. For storage, there should also be a default limit that's large enough for
most projects. Let's say it is 20 GB for now, or some number you think is appropriate."

- **SD-343, resource limits:** SSDS bounds its own memory and disk use, configurably. Default memory ceiling: 50% of
  installed RAM (or of a lower container limit). Default disk cap: 20 GB for the SSDS home (the author agreed with
  the number). Limits change speed, never derived results. Authority data is never evicted to meet a limit;
  instead a write that would exceed it is refused before it starts. The author's proposed free-space floor (10 GB)
  and the settings' place are put to the stakeholder in 12b's detailing (survey §10).

**177. Q-G21: the free-space floor and the resource settings' place (2026-12-17).** Claude Opus 5.5 asked "Do you
accept the 10 GB free-space floor and the settings file section (Q-G21)?" The stakeholder answered "Accept both".

- **SD-344, Q-G21 answered:**
  - (a) SSDS never writes if its filesystem's free space would fall below 10 GB by default, configurable.
  - (b) The resource settings live in a closed `[resources]` section of `$SSDS_HOME/config.toml`, read by
    `core/config.py` and left out of the configuration identity, with environment overrides for one-off runs.

**178. Q-G22: the at-head counts by category in the pilot record (2026-12-19).** Claude Opus 5.5 asked "Do you
accept the recommended answer to Q-G22?", having recommended allowing the category names on the condition that only
names from SSDS's own fixed lists are recorded, never free text. The stakeholder answered "Yes, allow the keys".

- **SD-345, Q-G22 answered:** the committed record of the step 11 pilot may hold the at-head counts by category,
  keyed by SSDS's own closed vocabulary: subject modes, reconstruction statuses, finding codes, obligation kinds
  (ledger and workflow), proposal content classes and dispositions. Each key must be a member of the SSDS
  enumeration or registry that owns it; any other key refuses the summary. No key carries a path, a name or
  other free text from the observed repository. This adds these keys to what SD-335 (iii) lets the record hold;
  SD-335 (iii) is otherwise unchanged (digests, local paths and content excerpts stay out).

**179. The step 11 pilot's key preconditions (2026-12-19).** For GR62's preconditions, the stakeholder made the
pilot key in their own shell (`ssh-keygen -t ed25519 -f ~/.ssh/ssds-pilot -C ssds-pilot`; the author saw only the
command's printed fingerprint line and comment, never the private key). Claude Opus 5.5 asked "Are ssds-genesis.pub
and ssds-genesis-3.pub your only live-ledger keys?" The stakeholder answered "Yes, only those two". No decision
number: this is the confirmation GR62 requires, not a new decision. Each window still needs its own authorization
at the time (SD-333).

**180. Q-G23 and Q-G25 to Q-G27: 13c's scope, step 13d, the shared disk headroom and ref durability (2026-12-19).**
Two GPT-family checks of 13c's detailing (Phase G revisions 107 and 108) were NO-PASS; the second raised the shared
disk headroom and the Git 2.34.1 ref durability gap for owners (Phase G §9, revision 109). Claude Opus 5.5 asked four
questions, each with a recommended answer, and the stakeholder chose the recommended answer to each:

- **SD-346 (Q-G25, "Defer 13c"):** step 13c, the ledger store's maintenance, is deferred. Its detailing (Phase G
  §3.11) and both checks remain the basis for a later round. Nothing is built. It reopens on a recorded trigger: a
  ledger store's loose objects or the SSDS home's size reaching the thresholds that Phase G records. Q-G24
  (maintenance from `admission serve`) is withdrawn with it.
- **SD-347 (Q-G23, "Detail 13d"):** the author details a step 13d. It computes foreign changes from a Git tree diff,
  in memory only, writes nothing, and keeps every derived value identical (GR55). Its detailing carries the
  conditions recorded in Q-G23 (a). Its build needs a later authorization.
- **SD-348 (Q-G26, "Narrow the guarantee"):** SD-343's cap and SD-344's floor are enforced per SSDS process at the
  moment of each gate (GR58). SSDS writers running at the same time may together overshoot by at most the sum of
  their in-flight writes. This is recorded as a known limit, with a trigger to build a shared reservation. SD-343
  and SD-344 are otherwise unchanged.
- **SD-349 (Q-G27, "Known limit for now"):** F-G13C-1 is recorded as a known limit for the G2 gate review. On Git
  2.34.1 an update of the ledger ref is not synced by Git, so a power loss can roll the ref back. No live durability
  claim is made for a host whose Git is older than 2.36. Qualifying a newer Git is a later step. The Manual's §21.3
  text is unchanged.

**181. Q-G28: 13d's mechanism (2026-12-19).** The GPT-family check of 13d's detailing (Phase G revision 111) was
NO-PASS. Its blockers traced to a diff-based fast path whose failures and inputs differ from the listing it
replaces (Phase G §9, revision 112). Claude Opus 5.5 asked "Switch 13d to subtree sharing inside the tree reader?",
having recommended it. The stakeholder answered "Yes, switch".

- **SD-350 (Q-G28):** 13d's mechanism is Merkle subtree sharing inside the tree reader (GR56's deferred mechanism),
  in place of SD-347's Git tree diff. The tree reader builds each listing from tree objects it has read and
  validated, reusing unchanged subtrees. A tree that is not canonical in every respect, or whose objects cannot all
  be found, is read by today's listing, so every failure, message and fallback stays as today. No consumer of trees
  changes. SD-347 is otherwise unchanged: in memory only, nothing written, every derived value identical, the build
  on a later authorization.

**182. Q-G29: object presence in 13d's subtree sharing (2026-12-19).** The GPT-family check of 13d's redetailing
(Phase G revision 113) found that caching an object's presence lets a later tree of the same command reuse a
subtree whose object was deleted from that store in between. Today's listing would report the object missing and
refuse, or try the product repository. The author measured that re-checking every blob on every tree read takes
about 20 ms per tree, against about 26 ms for today's listing (3,015 blobs). Claude Opus 5.5 asked which to choose,
having recommended fixing presence per command. The stakeholder answered "Fixed per command (Recommended)".

- **SD-351 (Q-G29):** in 13d's tree reader, an object's presence, type and size, and a validated subtree's listing,
  are read once per reader, that is once per repository per composition (one command), and reused for the rest of
  that command, as the composition's whole-tree memo already does. Every derived value is identical. The accepted
  difference arises only when objects are deleted from a store during a command: a tree read that today refuses,
  or falls back to the product repository, may instead succeed with the same content-addressed values, or stop
  later when the bytes are read. Answers are never shared between readers, so the ledger repository's answers are
  never used for the product repository, or the reverse. Otherwise SD-350 is unchanged: anything not canonical in
  every respect reads today's listing.

**183. Q-G30: the scope of SD-351 (2026-12-19).** The GPT-family re-check of Phase G revision 114 (a SERIOUS
CHALLENGE to the record's wording) found that SD-351's "reused for the rest of that command" conflicts with bounded
caches, which are evicted, emptied under memory pressure, and dropped when an auxiliary reader fails. Claude Opus
5.5 asked which was meant. The stakeholder answered "Reuse while cached (Recommended)".

- **SD-352 (Q-G30):** SD-351 is read as follows. A successful answer (presence, type and size, or a validated
  subtree listing) is reused only while it remains in its reader's bounded cache, as the composition's 64-tree memo
  does. After an eviction, GR57's emptying or an auxiliary failure, the next read asks Git afresh or reads today's
  listing. A "missing" answer is never cached. SD-351 is otherwise unchanged.

**184. The joint exit's candidate, its installed-product run, its reviewer and its integration (2026-12-20).** After
Phase G revision 120's integration the stakeholder said "Continue". Claude Opus 5.5 assembled step 12 (Phase G
revision 121) and asked four questions, each with a recommended answer. The stakeholder chose the recommended
answer to each:

- **SD-353 (freeze):** asked "Should commit 982247c7a on the scratch branch claude/l10-exit (revision 120's
  integration plus the merged L10 evidence and the step 12 readiness refresh) be frozen as the single candidate for
  the joint L10 and Phase G exit, if its full suite passes?", the stakeholder answered "Freeze it (Recommended)". Its
  full Orchestrator suite passed (306 modules, none failed), so `982247c7a` was the frozen candidate for SD-132's
  Review.
- **SD-354 (installed product):** asked whether the author may run the installed-product Core test at the candidate,
  with network access to `pypi.org` and `files.pythonhosted.org` only, the stakeholder answered "Yes, run it
  (Recommended)". It passed (32 tests).
- **SD-355 (reviewer):** asked who should do SD-132's one different-family Review, given that neither family is
  independent of all of the candidate, the stakeholder answered "Codex, Claude parts noted (Recommended)". The GPT
  family (Codex, `gpt-6.2-sol`) reviews the whole candidate, and the record names the parts Codex authored.
- **SD-356 (integration):** asked when `claude/l10-exit` should be integrated into the working branch and
  `codex/l8-next` and pushed, the stakeholder answered "After the Review (Recommended)". The author reads this as
  after a passing Review: the NO-PASS candidate `982247c7a` (item 185) is not integrated.

**185. The exit Review's owner decisions (2026-12-20).** SD-132's Review of `982247c7a` by Codex (`gpt-6.2-sol`,
`qualification/ssds80/L10-PHASE-G-EXIT-REVIEW-982247C7A-CODEX.md`) was NO-PASS. It raised one new SERIOUS CHALLENGE,
against SD-343/344's disk guarantee, and four blockers. Claude Opus 5.5 checked each against the record and asked
four questions, each with a recommended answer. The stakeholder chose the recommended answer to each. The questions
were, in substance:
- the disk limit: SD-343 refuses a write before it starts, but GR58 lets a task run, and its completion writes, cross
  the cap or the floor once the run's start gate has passed; no production code runs tasks yet. The options were
  "Narrow it" (like SD-348: gates before each operation starts, a run overshooting by its own output, the next gate
  refusing, a known limit, a sandbox size limit decided when task runs reach production (G3)), or "Add a sandbox size
  limit" now;
- S-24's pin: SD-320 already lists S-24 among the nine residual rows. Does that discharge the pin? The options were
  "SD-320 discharges it" (the pin recorded as unexecuted at the real shadow system, the scratch evidence credited at
  its scope, the pin moving to the first authorized real publisher, G3/G4), or "Require a discriminator now";
- the digests: "Allow them as an exception" (future pilot records still keep digests out; no history change), or
  "Remove them going forward";
- position 8: "Accept with deviation" (the admission stands, relabelled, the recomputation kept, no repeat append,
  later markers outside the product tree), or "Hold it open" for the G2 gate review.

The decisions:

- **SD-357 (the Serious Challenge, "Narrow it"):** SD-343 says a write that would exceed the cap is refused before it
  starts. GR58 gates a task run once, at its workspace's materialization. Once that gate has passed, the run's
  writes inside its workspace and its completion writes (the record, `exec_ended`, the journaled request and kept
  artifacts) may cross the cap or the floor. The answer: SD-343's cap and SD-344's floor are gated before each
  operation starts (GR58). A task run and its completion writes may overshoot by at most that run's own output, and
  the next gate refuses. This is a known limit for the G2 gate review, alongside SD-348. A per-run sandbox size limit
  is decided when task runs reach production; no production composition runs an Executor today. A limit still never
  changes a derived result. SD-343 and SD-344 are otherwise unchanged. The narrowed contract is the one
  `RunLimits.test_a_task_past_the_cap_completes_and_its_append_waits` and
  `RunStops.test_the_floor_dropping_inside_a_run_stops_nothing_in_it` (13b) exercise; the Review reran both.
- **SD-358 (S-24's pin, "SD-320 discharges it"):** the G2 register's S-24 row owes a production pin at L10. The real
  shadow system has no publisher (F1, R109), so no real accepted integration can occur there. That pin is discharged
  at L10 as an unexecuted, disclosed known limitation under SD-320. The signed scratch-publisher evidence read
  through the production reader (Q12 2b-13e) is credited at its own scope only. The pin moves to the first
  authorized real publisher (G3 or G4). The register row's text is unchanged.
- **SD-359 (published digests, "Allow them as an exception"):** some committed records bind approved pilot material
  by its SHA-256. The signed owner-permission text's digest is in full in the permission record's "What is
  verbatim" and as a prefix in Phase G §9 revision 83. The `.ssds` manifest drafts' digests are in full in SD-341
  and as prefixes in Phase G §9 revisions 85 and 86. These digests stay, as an owner exception to SD-335 (iii) and SD-345. Later pilot records still keep digests out. No
  history changes.
- **SD-360 (Case B position 8, "Accept with deviation"):** the `ssdp.protocol` import window stands as recorded. Its
  label is "admitted and read back, with a boundary-check deviation". The admit process's product check reported
  false and the process exited with status 1. The only status difference was the window's own marker under the
  untracked scratch folder, and the recomputation that showed this is kept. No append is repeated. Later windows
  put their marker outside the product worktree.

**186. Q on SD-357's "next gate" (2026-12-20).** The GPT-family re-check of the repaired exit candidate
`638f6d266` (SD-132) raised a SERIOUS CHALLENGE to SD-357's wording. "The next gate refuses" overstates GR58. The
next gate measures the home as it stands then, so a run's temporary output that cleanup removed no longer counts.
Only bytes still in the home count at that gate. Claude Opus 5.5 had written that phrase in the option text. They
asked "Which reading should SD-357 have?" The options were "Gate at that moment" (today's behavior, only the
wording changes) and "Refuse after any crossing" (new code to observe peak usage during a run). The stakeholder
answered "Gate at that moment (Recommended)".

- **SD-361:** SD-357's "the next gate refuses" is read as follows. The next gate refuses only if its proposed write
  would cross the cap or the floor as the home stands at that gate. A transient crossing during an earlier run,
  which cleanup has since removed, is not remembered and does not by itself defer a later write. SD-357 is otherwise
  unchanged.

**187. The joint L10 and Phase G exit accepted (2026-12-20).** SD-132's different-family round passed on its
third pass: Codex's confirmation of `6209f0225` was PASS (`qualification/ssds80/L10-PHASE-G-EXIT-CONFIRM-6209F0225-CODEX.md`),
after the Review NO-PASS and two re-checks answered by SD-357 to SD-361. The record is Phase G revision 125
(`41b02378f`), integrated as `058cbb9e2` under SD-356. Claude Opus 5.5 asked "Accept both exits and the Phase G plan
at revision 125, with open challenges kept at their owners?" The stakeholder answered "Accept all three".

- **SD-362:** the gate-lift plan's exit (L10) is accepted, on the evidence and disclosures of
  `qualification/ssds80/L10-PHASE-G-READINESS.md` at `058cbb9e2`.
- **SD-363:** Phase G's exit is accepted on the same evidence.
- **SD-364:** the Phase G plan is accepted at revision 125, the revision its front matter named at the decision.
  Revision 126 records this acceptance and adds no plan content.
- **SD-365:** each open challenge, known limit and finding stays at the owner and with the disposition the readiness
  report names. The challenges are SC-F1, SC-F-REBASE-REVIEW-1, SC-L9T1-1 and SC-U4, plus SC-COVER-1 and
  SC-RR-CONTAIN, whose closure stays provisional, and SC-G2, which is resolved for activated schema-2 `/4` only.
  The known limits are F-G13C-1 (SD-349) and the disk gaps (SD-348, SD-357, SD-361). The findings are F-G11E-1,
  F-G13D-1, F-L9G4-3, F-L9G4-4 and Q-F6(ii). The S-24 pin moves to the first authorized real publisher (SD-358).
  None of them is closed by this acceptance.

These acceptances end Stage D of G2's shadow implementation for these two plans. They accept nothing beyond them:
the G2 gate review, the shadow genesis gate, campaigns, G3 and G4, any F1 lift and any change to
`PROTOCOL-RELEASE-STATE.yaml` remain later decisions. The rehearsal files are kept until the G2 gate review closes
(SD-335).

**188. Drafting the Phase H plan (2026-12-21).** With L10 and Phase G's exit accepted, the G2 workplan's next phase
is Phase H, adversarial and fault qualification (G2 workplan §5.2), which had no plan. Before leaving for a few
hours, the stakeholder was asked two questions by Claude Opus 5.5. The first was "While you're away, should I draft
the Phase H plan (adversarial and fault qualification, the last G2 phase before the G3 package)? A draft builds
nothing, touches no real ledger and pushes nothing." The stakeholder answered "Draft it (Recommended)": survey, draft,
a fresh same-family check and its repair, on a scratch branch, stopping with questions batched. The second was "When
the Phase H draft passes the same-family check, should Codex (Sol) also run a cross-family check while you're away?"
The stakeholder answered "Yes, one Codex check (Recommended)": one check and at most one re-check after a repair, with
no network access. The stakeholder then added "I'll leave for hours. Continue working autonomously. Leave questions
that you cannot decide to the end."

- **SD-366:** the Phase H plan's drafting and its same-family check are authorized on a scratch branch. Nothing is
  built, no real ledger is touched, nothing is integrated or pushed.
- **SD-367:** one GPT-family check of the draft is authorized, plus at most one re-check after a repair, with no
  network access.

These authorize the draft only. Accepting the plan, building any Phase H step, any real-ledger window, and any
network access stay separate decisions.

**189. The Phase H plan's questions Q-H1 to Q-H6 (2026-12-21).** The GPT-family check of the draft at `b453bfaba`
raised SERIOUS CHALLENGE SC-H-RETIRE-1, and the draft reached revision 6 with a same-family PASS. Claude Opus 5.5 put
the plan's six questions to the stakeholder. Its messages on Q-H6 described the effect on Admission's recovery gate,
option (a)'s key-compromise cost and the publisher's separate completion rule. To "How should a reader recognize a retired lineage: one verified
statement (a), or a Manual amendment (c)?" the stakeholder answered "One verified statement". The other five were then
asked, in plain words, with the plan's options. The stakeholder answered "Classify, then test (Recommended)" (Q-H1),
"Build Git witnesses (Recommended)" (Q-H2), "Accept both (Recommended)" (Q-H3 and Q-H4, asked together) and "One step
at a time (Recommended)" (Q-H5).

- **SD-368 (Q-H1 (a)):** Phase H classifies each threat class as defended, refused, detected or out of the declared
  model, then builds its harness against that claim. The draft classification is
  accepted only if and when the plan is.
- **SD-369 (Q-H2 (a)):** Phase H builds the `GIT` witness kind (step H3) and runs the quorum cases at it, on local bare
  repositories on this host with no network. This widens the G2 workplan's Phase H row. `LOG` stays unbuilt. One host
  does not qualify the separate administration `TEAM` and `HARDENED` declare, and the exit evidence says so.
- **SD-370 (Q-H3 (a)):** Phase H claims durability against process crashes only. Git 2.36 or later is a condition for
  G3 and for any later real-ledger use, with a qualification on that Git still owed.
- **SD-371 (Q-H4 (a)):** the disk-limit overshoots are measured and stay known limits. If the measurements meet
  SD-348's trigger, the question returns to the stakeholder.
- **SD-372 (Q-H5 (a)):** each Phase H step is detailed and checked when it starts and built only on the stakeholder's
  yes.
- **SD-373 (Q-H6 (a), SC-H-RETIRE-1):** a reader, and Admission's recovery gate, recognize a retirement from one
  verified statement. Phase F reading F45's `q_a`-copies rule for recognition is revised; the publisher still completes
  at `q_a` witnesses. No Manual text changes. The plan's two stated consequences go with it, including that a
  compromised Admission key plus one faulty witness can force `RETIRED` on a reader behind the retirement. The
  challenge stays open until the change is built and qualified (step H1).

These answer the plan's questions only. Accepting the plan, building any step, integrating and pushing stay separate
decisions.

**190. The recovery gate and the retirement statement (2026-12-21).** The same-family confirmation of the Phase H
plan's revision 8 found, and Claude Opus 5.5 reproduced on a fixture ledger, that today's code admits a `LEDGER_LOSS`
on a retired `LOCAL_TRUST` ledger whose replica holds its own valid entry at the retirement's position (R8-B1). Manual
§23.6 forbids that loss. Q-H6 (a), as SD-373 accepted it, kept reading F45's match of the statement against the
replica's chain, and that match is what rejects the genuine statement. The stakeholder was asked whether the recovery
gate should drop the match, with the cost stated: someone with the Admission key and write access to a witness could
permanently block recovery on that ledger, and could still not make a stale copy look current. The stakeholder answered
"Drop the match, fix in H1 (Recommended)". That option's text also said it closes every case found so far; a further
case, which needs a second check at the gate, was found the same day (the plan's R9-B1) and is reported with the
result. The question said that the live ledger is not retired. That is so for
`ssdp-shadow-3`, but it did not say that the real ledgers `ssdp-shadow` and `ssdp-shadow-2` are retired; the stakeholder
is told so with the result.

- **SD-374:** Admission's recovery gate refuses every recovery entry when a responding witness holds a retirement
  statement that is authentic for the ledger under its trust roots, without matching it to the replica's chain. This
  amends SD-373 for the gate only; an ordinary reader keeps the match. It is built in step H1, which still needs its own authorization (SD-372).

**191. After the GPT-family re-check of the Phase H plan (2026-12-21).** The one re-check SD-367 allowed, of
`1cac4d369` (revision 11), returned NO-PASS with three blockers and left part of SC-H-RETIRE-1 open: the Manual does not
say what an ordinary reader reports when it sees both a genuine retirement statement and a conflicting entry in its own
chain. Claude Opus 5.5 asked three questions. The first was whether ordinary readers should then report `RETIRED` or
`FORK`, noting that Q-H6's answer kept `FORK`, that a halted ledger still reads `INTEGRITY_HALT`, and the cost: a
statement forged with the Admission key plus witness access makes every reader say `RETIRED`. The stakeholder answered
"Report RETIRED (Recommended)". The second was whether refusing one rare recovery the Manual allows (a retirement that
never took effect, on the losing side of a split history) is acceptable for Phase H. The stakeholder answered "Accept as
unsupported (Recommended)". The third was whether Codex should check the plan again after the repairs and a fresh Claude
confirmation. The stakeholder answered "One narrow check (Recommended)".

- **SD-375 (SC-H-RETIRE-1, reader precedence):** Manual §23.4's "from any mirror" and §24.2's "every read quorum" are
  read so that a reader that sees an authentic retirement statement for the ledger reads `RETIRED`, whatever its own
  chain holds, except under `INTEGRITY_HALT`, which is read first. Readers and the recovery gate share one statement
  test. This amends SD-373, and SD-374's sentence that an ordinary reader keeps the match. No Manual text changes. Built
  in step H1.
- **SD-376 (an unsupported recovery):** in Phase H, a recovery entry that would abandon a retirement that never took
  effect, on the losing side of a fork, is refused. The exit evidence and the G3 package list it as unsupported and
  unqualified. The Manual is unchanged. The question did not mention the same refusal when such a retirement lies past
  an `INTEGRITY_HALT`; the plan puts that case to the stakeholder with its acceptance.
- **SD-377:** one narrow GPT-family check of the repairs and of SD-375 and SD-376 is authorized, with network access
  off, after a fresh same-family confirmation.

Accepting the plan, building any step, integrating and pushing stay separate decisions.

**192. The Phase H plan accepted (2026-12-21).** SD-377's check, of `d7b017ed0` (revision 13), returned NO-PASS with two
blockers, R3-B1 and R3-B2. Revision 14 repairs them, a fresh same-family reviewer passed it, and the PASS and notes are
recorded at `c74596eed`. Claude Opus 5.5 then asked three questions, saying that Codex had not seen the repairs.

The first listed four rare cases in which the retirement rule leaves a ledger closed for good: a misused Admission key
signs a false retirement entry; a retirement is interrupted and its host or too many witnesses are then lost; a
retirement that never took effect lies beyond a corrupted entry; and a ledger is recovered while a witness is missing,
which then returns with a genuine retirement notice, so later entries become history only. The stakeholder answered
"Accept all four (Recommended)". The second was whether to accept the plan at revision 14, which also accepts its draft
classification of attacks and authorizes no build. The stakeholder answered "Accept it (Recommended)". The third was
whether to merge `claude/phase-h` into the working branch and push both to the public repository. The stakeholder
answered "Merge and push (Recommended)".

- **SD-378 (C-RET's costs):** the plan's §3.1 costs (i), (ii) and (iii), and case (9), are accepted as stated there.
  Cost (iii) past an `INTEGRITY_HALT` is accepted as unsupported and unqualified, as SD-376 has it for a fork.
- **SD-379:** the Phase H plan is accepted at revision 14, with §7's draft classification of the threat classes
  (Q-H1, SD-368). No step is authorized; each step's detailing and build need their own authorization (SD-372). SC-H-RETIRE-1
  stays open until H1 and H2 build and qualify its repair.
- **SD-380:** `claude/phase-h` is merged into `ssds-8.0-graph-native-architecture`, the local `codex/l8-next` moves with
  it, and the working branch and `claude/phase-h` are pushed without force after a scan.

**193. Phase H step H1's detailing authorized (2026-12-21).** After item 192's integration and push, Claude reported them
and asked whether to detail step H1. The stakeholder answered "Yes, detail H1". Claude Opus 5.6 answered that it would
write and check the design only, with no code.

- **SD-381:** step H1 of the Phase H plan is detailed and checked. No build is authorized; that needs its own decision
  (SD-372).

**194. Witness-set changes moved out of step H1's first parts (2026-12-21).** Three same-family checks of step H1's design
had each found new problems, the last two in one paragraph, on changing a ledger's witness set. Claude Opus 5.6 stopped
and offered two options: repair that paragraph once more, and, if the repair failed, switch to the second; or move
witness-set changes out of H1 to a step of their own, with the two known gaps in today's code staying until then. The
stakeholder answered "Repair once more". The repair (revision 19) failed its check, so the second option applies.

- **SD-382:** witness-set changes leave H1a to H1c and become H1d, detailed, authorized and built on its own (Phase H plan
  §3.2 HR16, §3.3). Until H1d is built, findings F-H-4 and F-H-5 stay open and no change of witnesses is approved on a
  real ledger. No build is authorized.

After the decision, the check of revision 20 found a third gap in today's code, F-H-6 (Phase H plan §10 S-13). It is not
part of what the stakeholder was told when choosing.

**195. How step H1's checking goes on (2026-12-21).** The GPT-family review of H1's design (revision 23) found seven
blockers and its recheck (revision 26) five more, with no new SERIOUS CHALLENGE. Claude Opus 5.6 stopped, as it had said
it would, and explained that each round closed its gaps and then found rarer ones beside them. It recommended repairing
the five, having the first reviewer confirm them and ending the reviews on paper there; H1 would then be built in its three
planned parts, with crash tests for each and a Codex review of the real code before the next part starts. It named the
risk (a design mistake could surface during the build and cost rework), offered another Codex round on paper instead, and
said it would still ask before building anything. The stakeholder answered "Fix, then test in code".

- **SD-383:** the five blockers are repaired and confirmed by the same-family reviewer, and the design of H1a to H1c gets no
  further review on paper (H1d keeps its own detailing and check, SD-382). Each of H1a, H1b and H1c, once its build is authorized, is tested with crash cases and reviewed by
  Codex on the built code before the next part starts. No build is authorized (SD-372).

**196. Step H1a may be built (2026-12-21).** Claude Opus 5.6 asked whether to build H1a, "the locks, saved position and
safer Git calls, on a separate branch using test ledgers only". It said that crash tests and a Codex review of the code
would follow, and that it would ask again before H1b and before H1c, which also needs a decision on who must approve a
recovery from another copy. The stakeholder answered "Build H1a".

- **SD-384:** H1a (Phase H plan §3.2, HR6 and HR7) is built on its own branch and on fixture ledgers. No real ledger is
  touched. H1b, H1c and H1d are not authorized, and merging or pushing H1a is asked separately.

**197. H1a is integrated, and H1b may be built (2026-12-22).** Claude Opus 5.6 reported H1a's full suite and Codex's
confirmation, and asked whether to merge H1a into the working branch and push it. The stakeholder answered "Merge and
push". It then asked whether to build H1b "on a separate branch, using test ledgers only", and said what it covers: a
retired ledger is recognised from any one valid signed statement and takes no recovery; the steps a crash cut off are
finished where the plan allows it; and a fixed copy of the first ledger entry is saved, so that a swapped ledger is
noticed. It named the same checks as for H1a. The stakeholder answered "Yes, build H1b".

- **SD-385:** H1a is integrated into the working branch and `codex/l8-next` as `d926ac9e8`, and the working branch is
  pushed.
- **SD-386:** H1b (Phase H plan §3.2, HR8 to HR12, HR16 and the parts of HR13 it names) is built on its own branch and on
  fixture ledgers. No real ledger is touched. H1c and H1d are not authorized, and merging or pushing H1b is asked
  separately.

**198. H1b's two known limits are accepted (2026-12-22).** Claude Opus 5.6 reported that Codex had passed H1b's last
repair, and named two limits left in it. First, if SSDS already knows that a ledger is retired but cannot get its write
lock, the caller sees the lock error instead of "this ledger is retired"; nothing is written. Second, an unexpected error
while other copies of the ledger are read could lose a retirement just found in one of them; that attempt writes nothing,
but if that copy then became unavailable, a retry could go ahead without knowing about the retirement. Neither reviewer
found a real input that causes the second. The stakeholder answered "Accept both limits and continue".

- **SD-387:** both limits of H1b (Phase H plan §9, revision 39) are accepted as they stand. Merging and pushing H1b are
  asked separately, and H1c and H1d are not authorized.

**199. H1b is integrated, and H1c may be built (2026-12-22).** Claude Opus 5.6 reported H1b's full suite and both reviews,
and asked whether to merge H1b into the working branch, move `codex/l8-next` to the same commit and push the working
branch. The stakeholder answered "Merge and push". Claude Opus 5.6 then named two things in H1c that need the stakeholder's
decision and recommended both as the plan has them. First, who can approve a recovery that continues from another copy: the
approving person's key must be valid on both copies, because otherwise a key revoked on one copy could approve switching to
a copy that never recorded the revocation; the cost is that after a key change only one copy knows about, the other can be
chosen only if some person's key is still valid on both. Second, the commands: `ssds admission restore`, which refuses
where a signed record is needed; `ssds admission recover KIND`, which prepares the record, the report and the message to
sign and changes nothing in the ledger; and `ssds admission recover --admit`, which takes the signature, checks everything
again and only then changes the ledger. It asked whether to build H1c "on its own branch, with the both-copies approval rule
and these three commands", using test ledgers only and with the same two reviews as H1b. The stakeholder answered "Yes,
build H1c".

- **SD-388:** H1b is integrated into the working branch and `codex/l8-next` as `920dc9ebd`, and the working branch is
  pushed.
- **SD-389:** H1c (Phase H plan §3.2, HR13 to HR15) is built on its own branch and on fixture ledgers, with HR14's approver
  rule and HR15's three commands as written. No real ledger is touched, and every use of these commands on one needs its
  own authorization. H1d is not authorized, and merging or pushing H1c is asked separately.

**200. One last repair of how H1c labels abandoned entries (2026-12-22).** Claude Opus 5.6 reported that the same-family
review had not passed H1c for the third time on the same rule, and stopped repairing. Two cases were open. An admitted
entry could be signed as "proved never admitted" although a signed loss on another copy at hand says it may have been
admitted; this takes more witnesses that lost their data than the ledger's class tolerates. And the last repair refused
for good a restore that used to work, which ordinary faults can cause. It offered to repair both once more on H1c's own
branch, with a stopping rule: a later finding that needs more lost witnesses than the class tolerates is written down as a
known limit, not repaired. The other choice was to take back the last round's stricter labelling and state these cases as
known limits. It recommended the first. The stakeholder answered "Repair once more".

- **SD-390:** both cases are repaired on H1c's branch (Phase H plan §9, revision 43). A later finding on this rule that
  needs more lost witnesses than the class tolerates is stated in the plan's *Limits* and not repaired; one within the
  declared faults still blocks. The stricter labelling itself changes HR13 as it was accepted, and its acceptance is asked
  with H1c's integration.

**201. The restore exception is taken out of H1c (2026-12-22).** Claude Opus 5.6 reported that the label repair of item 200
held and that the restore repair did not: with one witness silent, the exception it had added let a restore bring back an
entry that an admitted record abandons. It offered to remove the exception, so that the rare restore stays refused and the
plan states it as a known limit, or to narrow it to records that the witnesses' own answers prove were never admitted. It
recommended removing it, and named the cost: after a return to an old backup in this rare sequence, `ssds admission restore`
does not bring the copy forward, and the newer copy is put back by hand or a loss is signed that gives up its entries. The
stakeholder answered "Remove it".

- **SD-391:** the exception is removed from H1c's branch, and the refused restore, with its two ways out, is a stated limit
  (Phase H plan §3.2, *Limits*, revision 44). This replaces SD-390 for the restore; SD-390 stands for the labels and for the
  stopping rule.

**202. Gemini Helium reviews what Codex refuses (2026-12-23).** Claude Opus 5.6 reported that OpenAI's safety filter had
stopped Codex's review of H1c without a report, and offered one more try without the question about hostile copies, or to
wait while the stakeholder asks OpenAI for access. The stakeholder answered "Retry without it". That run was stopped too.
Claude Opus 5.6 offered to wait for access, or to go on without a different-family review as an exception to SD-383. The
stakeholder answered instead: "Use antigravity's Gemini Helium on high effort if codex ever blocks a request. That account
is on a $20 monthly subscription so use it only if codex refuses."

- **SD-392:** where Codex refuses or its provider blocks a request, the different-family review SD-383 asks for is made by
  Gemini Helium at high effort, through the stakeholder's Antigravity account. Codex is asked first each time.

**203. H1c's stricter labelling is accepted, and H1c is integrated (2026-12-23).** Claude Opus 5.6 reported that H1c is
finished, its full suite passing (309 of 309 modules) and both reviews closed, and asked three questions in one form.
First, whether the stakeholder accepts a change to HR13: "When later evidence is missing, or another record contradicts it,
it treats an entry as "possibly admitted" instead of "proved never admitted"." Its stated cost was that some recoveries
then need a signed loss instead of the simpler fork resolution, and that a restore from a copy is refused where a recovery
record abandoned an entry in it. The stakeholder answered "Accept it". Second, whether to merge `claude/h1c-build` into the
working branch and move the local `codex/l8-next` to the same commit: "Merge it". Third, whether to push the working branch
to the public repository afterwards: "Push it".

- **SD-393:** the labelling of Phase H plan revisions 41 to 45 stands as a change to HR13 as it was accepted, with its costs
  and the refused restore of SD-391 as *Limits* states them.
- **SD-394:** H1c is integrated into the working branch and `codex/l8-next`, and the working branch is pushed. Every use of
  H1c's commands on a real ledger still needs its own authorization (SD-389), and H1d is not authorized.

**204. The old witnesses keep each change of witness set (2026-12-23).** On the stakeholder's "Yes, write it up", Claude
Opus 5.6 wrote the options for finding F-H-8 (`PHASE-H-FH8-OPTIONS.md`): after a change of witnesses, an older copy of a ledger
can take a loss, and both copies then read as current. It recommended that the old witnesses also store the signed change,
so that an older copy learns of it, and that every change use entirely new witness locations. It named the costs: such a
recovery needs the newer witnesses to answer, and the Manual must be amended. It asked whether to draft the amendment for
that option, "including the rule of entirely new witnesses for every change", or with some old witnesses kept, or another
option, or later. The stakeholder answered "Yes, draft amendment".

- **SD-395:** amendment A23 is drafted for option 1 with entirely new witnesses. The draft is checked and then put to the
  stakeholder. It is not accepted by this decision, and H1d is not authorized.

**205. Amendment A23 is accepted (2026-12-23).** Claude Opus 5.6 put A23 revision 3 (blob `d989c6fe`, commit `97ae0129`) to
the stakeholder, both families' checks having passed. It reported that OpenAI's safety filter had stopped Codex's check without
a report and that Gemini Helium had made the different-family check (SD-392). It named the costs: every witness set on the
way must answer, or a person must state that the silent one is lost and that no copy continues the ledger after it, and a wrong
statement can leave two current copies; a change made while the old witnesses cannot be reached can leave an older copy
reading as current when they return; replacing one of three witnesses takes three new locations; the hosts of the old
witnesses learn where the new ones are. It said that no code exists and which cases the models leave out. It asked: "Do you
accept amendment A23, revision 3, so that I apply its text to the Manual, the catalogue and the G2 register on its branch?"
The stakeholder answered "Accept the text".

- **SD-396:** A23 revision 3 is accepted and applied to the Manual, the catalogue and the G2 register (revision 22, row S-48) on
  its branch. This authorizes neither H1d's detailing or build, nor a merge or a push.

**206. A23 is integrated, and H1d's detailing is authorized (2026-12-23).** Claude Opus 5.6 asked whether to merge the branch
`claude/a23-draft` into the working branch, move the local `codex/l8-next` to the same commit and push the working branch to
the public repository. The stakeholder answered "Merge and push". It was done as `98b99c609`. Claude then asked whether to
write the detailed design of step H1d in the Phase H plan on its own branch: the exact design and tests, checked by both
model families, with no product code, building being a separate question. The stakeholder answered "Detail H1d".

- **SD-397:** amendment A23 is integrated into the working branch and `codex/l8-next`, and the working branch is pushed.
- **SD-398:** H1d is detailed in the Phase H plan and checked. This authorizes no build, no integration of the design, no push
  and no use of a real ledger.

**207. An amendment is drafted for losses held at several witness sets (2026-12-23).** The third same-family check of H1d's design found
a gap in the Manual as amended by A23, and Claude Opus 5.6 stopped and put it to the stakeholder: a loss that several witness sets must
hold leaves nothing there that says where else it is held, so an older copy's later loss can miss the set where the first is
current, and both copies read as current. Claude said that its earlier statement, that H1d did not depend on a Manual change, was wrong. It
recommended an amendment by which such a loss leaves its signed record at every set, over pausing H1d, and asked:
"Shall I draft a second Manual amendment that closes this gap, and then repair the H1d design on its branch to match?" The
stakeholder answered "Draft the amendment".

- **SD-399:** amendment A24 is drafted, checked by both model families and then put to the stakeholder, and H1d's design is repaired
  to match. This accepts neither text and authorizes no build, integration or push.

**208. Amendment A24 is accepted, with its Part B (2026-12-23).** Claude Opus 5.6 put A24 revision 6 (blob `92b863e5`, commit `e921bb28`) to the
stakeholder. Both families' checks of the amendment and of Part B had passed. Claude said that Codex had not seen the last repair of H1d's design and the
wording changes after it, which do not touch the amendment, and that nothing is built, so that the evidence is simulation and review
only. It named two consequences: a loss or a fork resolution may follow an entry that is not confirmed yet, as the merged code
already allows and the Manual did not; and Part B only discloses the older timing gap (F-H-11), by which an entry can be read as current for a while and then be
dropped without a recorded loss. It recommended accepting both, and asked: "Do you accept amendment A24 and its separate note, to be applied to the Manual and
its mechanism catalogue on the H1d branch? You can accept both, accept only the amendment, or reject it." The stakeholder answered
"Accept both".

- **SD-400:** A24 revision 6 is accepted, Part B included, and applied to the Manual, the catalogue and the G2 register (revision 23, row S-48) on
  H1d's branch. This answers Q-H1D-1 to Q-H1D-4 of the Phase H plan. It accepts no design and authorizes no build, merge, push or use of a real ledger.

**209. A24 and H1d's design are integrated and pushed, and part H1d-1 is authorized to build (2026-12-23).** Claude Opus 5.6 asked to merge
the branch with the accepted amendment A24 and step H1d's design into the working branch and to push it to GitHub. The stakeholder answered
"Merge and push". It is integrated as `51287406a` and pushed. Claude then described H1d-1 as the part that makes a change of witnesses safe
if it is interrupted at any point (the signed notices, how they are read, the order of writing, and finishing after a crash), said that Codex had not seen the design's
last small repair (plan revisions 64 and 65) and that its review of the built code would include it, and asked: "Do you want me to build H1d-1 now, on its own branch and tested
only on throwaway test ledgers, with checks by both model families before I ask about merging?" The stakeholder answered "Build H1d-1".

- **SD-401:** the integration `51287406a` and its push are authorized and done. No use of a real ledger.
- **SD-402:** part H1d-1 (HR17 to HR21 of the Phase H plan, §3.3) is authorized to build on its own branch (`claude/h1d1-build`), tested on fixture ledgers only, with
  checks by both model families. It authorizes no merge, no push of the build, no use of a real ledger and no work on H1d-2.

**210. H1d-1 is integrated and pushed, and part H1d-2 is authorized to build (2026-12-24).** Claude Opus 5.6 reported H1d-1 as built and checked, said that the
second family's confirmation of its repairs came from Gemini Helium, since Codex's was stopped by its provider's safety filter, and asked about merging it into the working branch and
pushing it to GitHub. The stakeholder answered "Merge and push". It is integrated as `988e5d754` and pushed. Claude then described H1d-2 as the part that is still needed before
witnesses may be changed on a real ledger, and asked: "Do you want me to build H1d-2 now on that basis, or hold off?", the basis being its own branch, only throwaway test ledgers, and
checks by both model families before the stakeholder is asked about merging. The stakeholder answered "Build H1d-2".

- **SD-403:** the integration `988e5d754` and its push are authorized and done. No use of a real ledger.
- **SD-404:** part H1d-2 (HR22 to HR26 of the Phase H plan, §3.3) is authorized to build on its own branch (`claude/h1d2-build`), tested on fixture ledgers only, with
  checks by both model families. It authorizes no merge, no push of the build and no use of a real ledger.

**211. H1d-2 is integrated and pushed (2026-12-24).** Claude Opus 5.6 reported H1d-2 as built and checked by both model families, said that the full suite had one failure, an import against the
structure rules, that its one-line repair came after both reviews, and that only the affected tests were run again after it, and asked: "Do you want me to merge H1d-2 into the working branch
`ssds-8.0-graph-native-architecture` (and move your local `codex/l8-next` to match), then push the working branch to the public GitHub repository?" The stakeholder answered "Merge and push".

- **SD-405:** the integration `5c03a09f2` and its push are authorized and done. No use of a real ledger.

**212. Step H2 is authorized to be detailed, and work to run in parallel until 2027-01-03 (2026-12-24).** Claude described step H2 as recovery when the ledger's own history contains a faulty entry, with the
main copy being lost and abandoned entries turning up again as two related cases, said that the detailed plan would be written and checked first, with no code until its build is approved, and asked: "Do you want me to
start writing the detailed plan for H2?" The stakeholder answered: "Detail H2. We have doubled usage until Jan 3. Maximize the workload until said date. Use sub-agents to parallelize the workload. We want to take
advantage of this boosted period."

- **SD-406:** step H2 of the Phase H plan is detailed and checked. Until 2027-01-03 independent work may run in parallel agents. Claude reads this as covering drafts of the plans of steps H3 to H9, as documents only.
  It authorizes no build, no merge, no push and no use of a real ledger; how builds are authorized (SD-372) is unchanged.

**213. Phase H steps may be built once their plans are checked, until 2027-01-03 (2026-12-25).** Claude asked, as the first of five open decisions: "Building until January 3: 'yes, build after checks' or 'ask me each time'. Either
way, I'd still ask before every merge, every push and any use of a real ledger.", and in several earlier messages: "may I build each Phase H step on its own branch until January 3 once its plan passes both the Claude and Codex
checks". The stakeholder answered "Yes, build after checks". Earlier the same night the stakeholder had said: "Continue once the 5-hr window refreshes and keep the use rate just below the 5-hr limit."

- **SD-407:** until 2027-01-03 each part of the Phase H plan may be built on its own branch, on fixture ledgers only, once its detailed plan has passed the checks of both model families. This takes the place of SD-372's separate
  authorization of each step for that time. It authorizes no merge, no push and no use of a real ledger. The other four decisions asked for in the same message are open.

**214. Four open points of the Phase H plans are decided (2026-12-25).** Claude Opus 5.6 put four decisions, each with a recommendation, and asked: "Do you accept my recommendation on all four, or would you change any of them?" The
recommendations were, in the words shown: (1) for "Plans with only small faults left (H9 and two parts of H2): fix the text, have Claude check it, and let Codex check the built code"; (2) for "H2's damaged-copy rule: one last repair, built
last and separately"; (3) for "File names SSDS can't represent: (a) stop before recording and name the file, which I recommend, and I'd draft the Manual amendment for your approval"; (4) for "Internet test of the installed program: (a)
once, on Phase H's final version". The stakeholder answered "Yes to all four".

- **SD-408:** parts H2a and H2b of step H2, and step H9, count as cleared to build after their repaired text has passed Claude's check. Codex then checks the built code.
- **SD-409:** HR31 (part H2c, a lost or damaged replica) is repaired once more and is built last in step H2, apart from the others. The stakeholder was told that the alternative is to leave it out and to accept the gap in writing.
- **SD-410 (Q-H6-1, SC-H6-PATH):** option (a). An attempt that would absorb or use a commit with a file name that SSDS cannot represent stops before anything is recorded, and names the commit and the file. An amendment of the Manual is
  drafted for the stakeholder's approval; part H6c waits for that approval.
- **SD-411 (Q-H8-1):** option (a). The test of the installed product in a fresh environment, with downloads from `pypi.org` and `files.pythonhosted.org` only, is run once, on Phase H's final version. Until then each step reports it as not run.

They authorize no merge, no push and no use of a real ledger.

**215. The three early repairs are built after Claude's check (2026-12-25).** Codex's one check and one confirmation of the plans of H7a (the Admission key), H3f (a witness medium that is not mounted) and H4a-1 (finishing a genesis) were both
NO-PASS, the second on new cases. Claude Opus 5.6 reported this, with the repairs, and asked: "May I build the three early safety fixes once Claude's check of their plans passes, with Codex then checking the code, or should Codex check the
text again first?" The first was recommended. The stakeholder answered "Yes, build them".

- **SD-412:** parts H7a, H3f and H4a-1 count as cleared to build once their repaired text has passed Claude's check. Codex then checks the built code. SD-407's limits stand: a branch of its own, fixture ledgers only, until 2027-01-03.

It authorizes no merge, no push and no use of a real ledger.

**216. The damaged copy, shared logs, and three more parts (2026-12-25).** Claude Opus 5.6 asked: "Should I go with my recommendation on all three: repair the damaged-copy rule once more, document the shared-log limit without adding a
check, and build H7d, H7e and H4's second part once their Claude check passes?" Each had been put with its alternative: to leave the damaged-copy rule out of Phase H; to refuse a scratch repository whose log files are shared; one more
Codex round on the three plans first. The stakeholder answered "Yes to all three".

- **SD-413 (H2c, HR31):** the rule for a lost or damaged replica is repaired once more, in the sentence that the check of revision 87 found (its B2), and then checked by Claude. SD-409's order stands: it is built last and separately.
- **SD-414 (Q-H6-2):** option (a). A scratch repository made with hard links shares the product's log files, and a write to it can append lines to the product's Git log; no file, commit or ref of the product changes. This is disclosed as a limit. No check is added.
- **SD-415:** parts H7d, H7e and H4a-2 count as cleared to build once their repaired text has passed Claude's check. Codex then checks the built code. SD-407's limits stand.

They authorize no merge, no push and no use of a real ledger.

**217. Malformed project files, and a recovery from an old copy (2026-12-25).** Claude Opus 5.6 put two decisions. "H7b, malformed project files: (a) refuse them clearly and raise SSDS's rule version, (b) keep every result as it is today
through a much larger change, or (c) leave both problems as documented limits." "H7d, recovering from an old copy: (a) keep the refusal and document the limit, or (b) add an extra lookup." It asked: "Should I go with (a) for both, as I
recommend, or would you choose differently for either one?" The stakeholder answered "Yes to both".

- **SD-416 (Q-H7-3, H7b):** option (a). A manifest's kind, role, part_of, relation type and object, and its sdg and invariant ids must be text, and a specification's numbers have a generous bound on their size. Anything else is a clear
  refusal. The derivation version is raised to mark the change.
- **SD-417 (H7d):** option (a). H7R4 keeps refusing a witness address that is not in force on the chain read, and its message names `--witnesses`. The limit is disclosed in its full width: it is met when a loss is recovered from a copy that is
  older than a change of the witnesses, by a step back over a change that took effect, and with `--from` naming a side that does not have the change. The stakeholder was first told of the older copy only, and of the other two cases later the same day.

They authorize no merge, no push and no use of a real ledger.

**218. One line more in H2b (2026-12-25).** The third check of the built part H2b was NO-PASS on one fault: another chain in the ledger's own repository that lacks an object stopped every recovery that chooses a source. Claude Opus 5.6 asked:
"H2b: may I make the one-line fix, with one short Claude check and then Gemini's review, or should I pause H2b?" and recommended the fix. The stakeholder answered "Yes, fix it".

- **SD-418:** the one-line repair is made, checked once by Claude, and the whole of H2b is then reviewed by Gemini. The other decision asked for in the same message (part H9, a Git that was stopped) is open.

It authorizes no merge, no push and no use of a real ledger.

**219. Amendment A25 is accepted (2026-12-26).** Claude Opus 5.6 put A25 revision 3 (blob `191cd443`) to the stakeholder: a commit with a file name that SSDS cannot represent is not absorbed. It said that Codex accepts the rule, that
Codex's last verdict was still NO-PASS on wording, that revision 3 takes up Codex's words, and that nobody had checked revision 3 again. It asked: "Do you accept amendment A25 (the file-name rule) as written in revision 3 (which I recommend),
so that I apply it to the Manual and its catalogue on my branch and build H6c, or do you want one more check first?" The stakeholder answered "Accept the text".

- **SD-419:** A25 revision 3 is accepted and applied to the Manual, the catalogue and the G2 register (revision 24, row S-49) on the detailing branch. This answers SC-H6-PATH in the text and ends the wait of SD-410: part H6c may be built under SD-407,
  on a branch of its own and on fixture ledgers only.

It authorizes no merge, no push and no use of a real ledger.

**220. The limit of H7b for older ledgers (2026-12-26).** Q-H7-4 asked what happens to an older ledger whose project description file (the manifest) has identifiers that are not text, which H7b now refuses. Claude Opus 5.6 put it as: "should I accept the limit that an older
ledger with non-text identifiers in its project description file can stop for good (a, which I recommend), or keep the old reading for old entries (b)?" It said that with (a) it would ask to check the mdstats pilot's file once, read-only, before any merge, and that (b)
takes more code. It then asked: "For H7b, do you accept that some rare older ledgers can stop for good?" The stakeholder answered "Accept the limit".

- **SD-420 (Q-H7-4, H7b):** option (a). The limit is accepted and disclosed. Before H7b is merged, the stakeholder is asked for one read-only check of the pilot's manifest.

It authorizes no merge, no push, and no reading of the pilot's files.

**221. A Git that was stopped while SSDS was reading (2026-12-26).** Claude Opus 5.6 asked: "H9g: if Git was stopped while SSDS was reading, may SSDS record nothing more until it is started again? I recommend yes; the alternative is to keep today's rules."
It was the only other decision open in that message. The stakeholder, having answered item 220, wrote "Also accept recommended for other decisions."

- **SD-421 (part H9h of the plan, rule H9R11; called H9g in the question):** yes. The rule is built under SD-407 once its text has passed both model families' checks. If the next round of checks fails, it stays a known limit.

It is not read as an answer to questions that had not been put to the stakeholder. It authorizes no merge, no push and no use of a real ledger.

**222. Nine open questions of Phase H (2026-12-26).** Claude Opus 5.6 listed nine questions with a recommendation each and asked: "Do you accept my recommendation on all nine questions?" The stakeholder answered "Accept all nine". In the order and words of the list:

- **SD-422 (Q-H2-1, main copy outside the SSDS folder):** "don't build it." Option (a): `REPLICA_REDESIGNATION` stays refused and is reported as unsupported.
- **SD-423 (Q-H2-2, copies holding entries the ledger gave up):** "warn each time, keep nothing." Option (a).
- **SD-424 (Q-H2-3, an old human key after a faulty entry):** "it may approve the recovery, only when no other key can and it was never recorded as compromised." Option (a), with both cases as the plan states them.
- **SD-425 (Q-H9-1, disk space estimates):** "they may stay slightly too low." A known limit.
- **SD-426 (Q-H7-1, more password and token types):** "recognize them, after searching the real ledgers first. I'd ask you before that search." The search is not authorized by this answer.
- **SD-427 (Q-H7-2, an old witness address with a password in it):** "SSDS may copy it to new witnesses, as today. The password must be revoked."
- **SD-428 (Q-H3-1, a Git witness on this computer):** "a record counts as accepted once SSDS has written it there." Option (a).
- **SD-429 (part H9h, rule H9R11, called H9g in the question):** "let Gemini check the repaired text once, and build it only if that passes." Otherwise it is a known limit.
- **SD-430 (part H2d):** "narrow it so it never adds a refusal, and only adds the warning to refusals SSDS already makes. After one Claude check of that text I build it, and Codex checks the code."

It authorizes no merge, no push, no use of a real ledger and no search of one.

**223. One read-only check of the two real ledgers (2026-12-26).** Claude Opus 5.6 asked for one read-only check, run once in the stakeholder's terminal, of the shadow ledger in `~/.ssds`, the pilot's ledger and the pilot's project description file (`.ssds/manifest.toml`), showing only counts and entry numbers and never the text it finds. The stakeholder answered "Yes, run it". That covers this one run and no other use of a real ledger.
- **SD-431:** the check that SD-426 asks for before more token shapes are recognized, and the one that SD-420 asks for before H7b is merged, are done. A first start found three ledgers in `~/.ssds`, two of them retired, and read nothing; the check then named `ssdp-shadow-3`.
- *Result.* `ssdp-shadow-3`: 1,058 entries, 17,052 Git objects read. `mdstats-pilot`: 132 entries, 5,527 objects read. In neither was any of the eleven token shapes of Q-H7-1 found, nor any of their wider forms. The pilot's branches hold one version of the manifest, and H7b's version of the program reads it as today's does. The files of both ledgers were the same before and after.
- *Limits.* The check knows the shapes it was given; a secret of another kind would not show. It says nothing about the two retired ledgers or about entries admitted later.

**224. Interrupted entries, and the false alarms of the new token types (2026-12-26).** Claude Opus 5.6 put two decisions with a recommendation each and asked: "Accept both recommendations, on interrupted entries and on H7g?" The stakeholder answered "Accept both". In the order and words of the list:

- **SD-432 (Q-H4-1, with the SERIOUS CHALLENGE SC-H4-1):** "let SSDS finish an entry it was interrupted while writing, if enough witnesses answer and nothing contradicts it." Option (a). The message named its cost: "In one rare case, an entry could count as valid for a while and then be dropped, if a second copy of the ledger's data is being used to drop it at the same time." Rule H4R1 therefore applies, and it replaces HR11's last sentence and F61's paragraph on a partly held entry, for this host's own entry. SC-H4-1 is answered. It closes when part H4a-3 is built and qualified; until then no `TEAM` or `HARDENED` ledger is used.
- **SD-433 (part H7g, the eleven token types of SD-426):** "keep the extra token types as built, and list the harmless texts they refuse as a known limit." This answers the SERIOUS CHALLENGE that the GPT-family review raised to H7R4's PGP row: the row stays, although a text that only quotes the header of a PGP private key is refused. The same review's two other cases are kept with it: a name made of `ASIA` and sixteen capitals or digits, and a Redis address whose password is masked with asterisks. The older patterns refuse the same kinds of text.

It authorizes no merge into the working branch, no push and no use of a real ledger.

**225. The rule for a lost or damaged copy, a third repair (2026-12-26).** While reading HR31 before building it, the GPT-family reviewer noted a gap, and Claude Opus 5.6 confirmed it on the text: where the ledger's ref is gone, HR31 looks only at what a checkpoint reaches, so a signed entry that is still in the folder and that no witness holds could be dropped without a word. Items 213 and 216 had each allowed one named repair, so Claude Opus 5.6 asked: "Should I repair the damaged-copy rule once more and then build H2c?" The alternative put was to leave H2c out as a known gap. The stakeholder answered "Repair and build".

- **SD-434 (H2c, HR31):** where the ref names no commit that can be read, SSDS looks at every commit still in the folder. The cost was named: "A harmless leftover entry could then also stop the replacement until a person looks at it." Claude checks the sentence, then the part is built, and the other model family checks the code. SD-409's order stands: H2c is built after the other parts of step H2, and they are built.
- *The author's reading, not the stakeholder's words.* Claude's check found that the same gap opens where the ref names a commit that does not read as an entry of this ledger signed by the Admission key of the genesis. HR31 looks at every commit in the folder there too, with the same purpose and the same cost. The stakeholder was told so afterwards, with the choice to keep to a lost ref only.

It authorizes no merge, no push and no use of a real ledger.

**226. Merging the built parts of Phase H (2026-12-28).** Claude Opus 5.6 reported that 34 parts of Phase H are built, combined and tested (`d444b9de5`), and named what the merge repairs, what the stakeholder would be accepting, and the full list of known limits. It said that the local `codex/l8-next` moves to the same commit, and that nothing goes to GitHub. It recommended the merge and asked: "Merge the 34 finished Phase H parts into your local working branch?" The stakeholder answered "Merge it".
- **SD-435:** the 34 built parts of Phase H are merged into the local `ssds-8.0-graph-native-architecture`, and the local `codex/l8-next` is moved to the same commit. The limits named with the question are accepted with it:
  - one admission with local Git witnesses takes 4.9 s in `HARDENED` at 400 entries, 54 % of it witness work (H9e, M5);
  - a replay is about 4.5 % slower in the quietest run (H9e, M2);
  - two older faults remain: a Git process killed while SSDS reads can make a valid request refused for good (H9h, not built), and an admitted commit that cannot be read makes every request end in an error;
  - the last review verdicts on H8a (Codex) and H2b (Gemini) were NO-PASS on rare cases kept as limits, and the last small repairs of several parts were not checked again by the second model family.

It authorizes no push, no use of a real ledger, no second internet test, and neither H5 nor H9h.

**227. Step H5: security incidents (2026-12-28).** After item 226 Claude Opus 5.6 asked separately whether to push the working branch to GitHub; the stakeholder answered "Push it", and `5c03a09f2..e6d360722` was pushed as a fast-forward. Claude then offered to correct H5's four questions before putting them, and the stakeholder answered "Yes, prepare them". The corrected text recommends another answer to the second question than the draft had: a fresh start, not the simple replacement. The stakeholder was told of that change, of the downside of each recommendation, and that no second model had read the text. The question was: "Accept my recommendation on all three H5 questions?" The stakeholder answered "Accept all three".

- **SD-436 (Q-H5-1, option (a)):** a security incident is recorded in a private file on the operator's machine, signed with a registered human key; a second signed file closes it. While an incident is open, SSDS refuses all ordinary entries. What the stop lets through, who may open and close it and when it ends stand in the table of the question's text, which Phase H plan §7 repeats. The costs were named: it stops only the machines that have the file, and the stop ends without a warning if the file is deleted.
- **SD-437 (Q-H5-2, option (a)):** when a sensitive value must disappear, the old ledger is retired and a new one is started with nothing carried over, on a new product repository if the value is in the product's history. The replacement that keeps the state, which SD-76 gave to Phase H, is postponed and not dropped: it is decided again before a real ledger may hold agent work. The costs were named: every acceptance is made again after such a leak, and the Manual's promise of an equal replacement stays unmet, which Phase H's exit has to say.
- **SD-438 (Q-H5-3, option (a)):** that SSDS cannot change the Admission host key by a ledger entry, as Manual §25.2 promises, is recorded as an open nonconformance of Phase H. The way out of an exposed key is a new ledger. The costs were named: the live state is lost, and until the old ledger is retired whoever has the key can sign entries for it. Phase H's exit has to say so.
- *Q-H5-4 falls away* under SD-437: no migration record is written. It comes back if the postponed replacement is taken up.

It authorizes the draft of a Manual amendment for the first two answers, whose text the stakeholder accepts or refuses, and the rewriting of H5's design with its checks. It authorizes no build of H5, no merge, no push and no use of a real ledger.

**228. Amendment A26 is accepted (2026-12-28).** Claude Opus 5.6 put A26 revision 6 (blob `aab96750`) to the stakeholder: the exact text for SD-436 and SD-437. It said that the last same-family check passed, that Codex had refused both versions it read, the second on four narrower points, that these are repaired and Codex has not read the result, and that nothing was built or tried. It named the details that go beyond the answers of item 227, among them one that differs from the question's words: ledger entries do not refer to the private incident file. It asked: "Accept the Manual text on security incidents (A26)?", with one more Codex check as the alternative. The stakeholder answered "Accept the text".

- **SD-439:** A26 revision 6 is accepted and applied to the Manual, the catalogue and the G2 register (revision 25, row S-50) on the branch `claude/h5-decisions`. H5's design is now rewritten to match and checked by both model families.

It authorizes no build of H5, no merge, no push and no use of a real ledger.

**229. Step H5 may be built (2026-12-29).** Claude Opus 5.6 put H5's design (Phase H plan revision 100, §3.11) to the stakeholder. It said that every check had asked for repairs, that Codex's last look raised five edge cases, most of them repaired and the rest answered with reasons which Codex has not read, that nobody has read the last small repair again, and that the design rests on reading the code. It named three limits: only hosts with the files halt; an incident file that cannot be read keeps the halt until a good copy is back; an exposed Admission host key is not stopped. A yes would cover the build in three parts on separate local branches, on test ledgers only, each part checked before the next starts, with Codex writing most of the code. It asked: "Build H5 (security incidents), on test ledgers only?" The stakeholder answered "Yes, build it".

- **SD-440:** H5 may be built as parts H5a, H5b and H5c of §3.11, on branches of their own and on fixture ledgers only; each part is checked before the next one starts.

It authorizes no merge, no push and no use of a real ledger.

**230. Merging and pushing step H5 (2026-12-30).** Claude Opus 5.6 reported that H5, the security-incident step, is built by Codex and checked by Claude (`9e9bbd573`), what was run and what was not (two mount cases and the live sandbox module), and two known limits: the pause works only on a host that holds the incident file, and it cannot stop someone who holds a leaked Admission key. It said that the merge also moves the local `codex/l8-next`, corrects one phrase of the operator guide and records the decision, and that "Merge and push" pushes the working branch to the public GitHub repository. It asked: "Merge H5 into the local working branch?" The stakeholder answered "Merge and push".
- **SD-441:** step H5 is merged into the local `ssds-8.0-graph-native-architecture`, the local `codex/l8-next` is moved to the same commit, and the working branch is pushed to `origin`.

It authorizes no use of a real ledger, no further push, and not H9h.

## Not covered

- The 2026-10-12 instruction that adopted 7.2.1 as the governing version and directed the rebase (workplan §0.4) was given in an earlier session and is not reproduced here. It remains recorded only as the workplan's paraphrase until the stakeholder restates it.
- Acceptance of any marked product inspectability surface (none is marked) and of the mechanism catalogue beyond the settled register of the G2 workplan; the shadow genesis gate, campaigns, G3 and G4: these are later decisions. The architecture and the Manual were accepted at G1 (item 46, SD-50); G2 was authorized by item 51 (SD-55); the program name and data home were decided by item 52 (SD-56) and the approval key by item 53 (SD-57); the bounding rule of §6.5 by item 54 (SD-58); the Phase D threat boundary for the SSDS home by item 55 (SD-59); amendments A7 and A8 were accepted by item 56 (SD-60); SC-E1 was resolved by item 57 (SD-61, amendment A9) and A9 accepted by item 58 (SD-62); the SSDP 8.0 Amendment 1 handoff was routed to a later re-derivation by item 59 (SD-63); Phase F's questions and A10's open decisions were settled by item 60 (SD-64); A10 revision 1's re-Review was approved by item 61 (SD-65); A10 was accepted, and Q-F4 and Q-F5 settled, by item 62 (SD-66 to SD-68); Q-F6 and Q-F7 were settled by item 63 (SD-69); Q-F8 and Q-F9 by item 64 (SD-70); Q-F10 by item 65 (SD-71); Q-F11 by item 66 (SD-72); Q-F12 by item 67 (SD-73); Q-F13 and Q-F14 by item 68 (SD-74, SD-75); Q-F16 by item 69 (SD-76); Q-F17 and Q-F18 by item 70 (SD-77, SD-78); Q-F19 to Q-F26 by item 71 (SD-79 to SD-86); Q-F27 to Q-F29 by item 72 (SD-87 to SD-89); the upstream D1/D2 stages by item 77 (SD-90); SC-U4 by item 78 (SD-91); the compendium of open questions by item 79 (SD-92 to SD-95); the successor key by item 80 (SD-96); Q-F30 by item 81 (SD-97); the re-read, G2 revision 4 and the retired tools by item 82 (SD-98 to SD-100); the check of the RC-C1 and RC-D1 repairs by item 83 (SD-101); the route after the re-check of `f97251af` by item 84 (SD-102); Q-F31 by item 85 (SD-103); Phase F's exit by item 86 (SD-104); the Phase G plan's Q-G1 to Q-G7 by item 87 (SD-105 to SD-111); Q-G8 by item 88 (SD-112); Q-G9 to Q-G13 and the other batched items after step 4a by item 89 (SD-113 to SD-123); Q-G14 to Q-G19 by item 90 (SD-124 to SD-129); L3's confirmations C5-C10 by item 105 (SD-153 to SD-158); C11 and C12 by item 106 (SD-159, SD-160); C13 and C14 by item 107 (SD-161, SD-162); the integration design by item 108 (SD-163); its confirmations C18-C24 by item 109 (SD-164 to SD-170); L4's C25 by item 110 (SD-171); L5's C26-C29 by item 111 (SD-172 to SD-175); L6's C30-C31 by item 112 (SD-176, SD-177); C32 by item 113 (SD-178); L7's C33 by item 114 (SD-179 to SD-181); L7f's C34, C35 and the veto owner's repair by item 115 (SD-182 to SD-184); §5.10's self-relief by item 116 (SD-185); §5.10's plan-acceptance reach by item 117 (SD-186); the gate-lift plan's C36-C41 by item 118 (SD-187 to SD-192); Claude CLI review use by item 119 (SD-193). The shadow genesis was approved at Phase D step 7 by the stakeholder's own SSH signature over its digest, which the ledger records (`qualification/ssds80/PHASE-D-STEP7-SHADOW-GENESIS-EVIDENCE-SSDS-8.0.md`); that signature is the record of the approval, so no instruction is reproduced for it here.
