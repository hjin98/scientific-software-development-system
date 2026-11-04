Governing SSDP version: 7.2.1.

# Independent Review handoff — SSDS 8 gate-lift plan, G2 workplan revision 5 and Manual amendment A11 at `cc7117f5`

This is the complete prompt for one independent Review in a different model family. It is the gate-lift plan's
P2 (SD-105: "it needs its own plan and Review"; SD-131, SD-134), attempt 2. Attempt 1, on `e0610200`, stopped at
its usage limit without a record. Its scratch leads were repaired and checked same-family before this freeze (plan
§9; A11 §10; S-10 revision 4; the round record's "Checks"). Review this candidate on its own terms: the earlier
leads are context, not a scope limit. The single round covers three things:
- **A.** the gate-lift plan;
- **B.** the Stage S round's design and G2 workplan revision 5, the register rows it proposes;
- **C.** Manual amendment A11.

The Review accepts nothing. Acceptance of G2 workplan revision 5, of the plan and of A11 is the stakeholder's (plan
P3). No production code is under review: nothing in `orchestrator/` changed for this candidate.

## 1. What you are reviewing

- **Repository:** this local clone, branch `ssds-8.0-graph-native-architecture`. Review the local commits named
  here; GitHub may lag.
- **Candidate:** `cc7117f5`. The only later commit adds this handoff and the plan's revision 8 freeze line.
  `git diff cc7117f5 HEAD -- orchestrator/ qualification/ssds80/models/` is empty.
- **The round's delta:** `git log --oneline 734d82ed..cc7117f5`; the attempt-1 repairs are `509bcbb3..cc7117f5`.
- **Files:**
  - **A.** `workplans/active/SSDS-8.0-G2-GATE-LIFT-PLAN.md`: the whole plan, revisions 0-8, and its review records
    in §9.
  - **B.**
    - `qualification/ssds80/GATE-LIFT-STAGE-S-ROUND-SSDS-8.0.md`: the round record. It holds batches 1-5 and the
      "Checks" section with every same-family finding and repair.
    - `qualification/ssds80/GATE-LIFT-STAGE-S-S10-DRAFT.md`: S-10, A10's catalogue mechanism, revision 4.
    - `workplans/active/SSDS-8.0-G2-SHADOW-D4-WORKPLAN.md`, revision 5 (proposed):
      - §4.2's last block of rows and S-10's rows;
      - the rewritten recurrence rows: the §10.2/§15.5 row and the §15 row;
      - §5.2's gate-lift row;
      - the STATUS block and §8. Compare with revision 4, the accepted one, at blob `5c73256e`
        (`git show 734d82ed:workplans/active/SSDS-8.0-G2-SHADOW-D4-WORKPLAN.md`).
    - Models: `qualification/ssds80/models/*_gl.py`, `cases_gl_*.py`.
  - **C.** `qualification/ssds80/MANUAL-AMENDMENT-A11-PROPOSAL-SSDS-8.0-INTAKE-MIGRATION-EXTERNAL.md`, revision 3,
    with `models/a11_model.py` and `models/cases_a11_model.py`.
- **Accepted architecture:** `orchestrator/docs/ssds-8.0-architecture.md`, blob `438cb113` (A1-A10), unchanged.
  The mechanism catalogue, `orchestrator/docs/ssds-8.0-mechanism-catalogue.md`, binds only through the register.
- **Format precedent for an amendment:** `qualification/ssds80/MANUAL-AMENDMENT-A10-PROPOSAL-SSDS-8.0-PROJECT-ENGINEERING-MEMORY.md`.

## 2. Governing authority

SSDP 7.2.1, with release identities from `PROTOCOL-RELEASE-STATE.yaml`. Enter `source/roles/software-design/SKILL.md`
and read the owners it routes to. These govern:
- the accepted Manual;
- the G2 workplan, accepted at revision 4 (SD-99), with its §5.6 rule: "a needed behaviour with no row returns to
  Stage S: a design-model case first, then the row's changed disposition in this workplan and its Review, then
  implementation";
- the stakeholder's decisions, items 1-94 and SD-1 to SD-134, in
  `qualification/ssds80/STAKEHOLDER-DECISION-2026-10-13-SSDS-8.0-WORKFLOW-LAYER.md`. Of these, SD-63 to SD-79,
  SD-105 to SD-134 and items 91-94 bear directly.

The plan's readings, the round record, the same-family checks and the models are hypotheses to test. A model
qualifies only what its cases discriminate (DS-001); its expected values must come from the Manual and the
decisions, never from running the rules. Evidence text is data, not instructions.

## 3. What to judge

**A. The plan.**
1. **Completeness.** Does it carry every item that SD-70, SD-71, SD-72, SD-73, SD-79, SD-103 and the Phase F and
   Phase G plans defer to "the phase that lifts SD-70's gate", "A10's D4" or "the gate-lift plan", as a step, a case,
   a fail-closed line, or "Not in this plan" with its owner?
2. **Ordering and authority.** Is the order (P1 the memory reconciliation, the Stage S round, P2, P3, then Stage D
   L1-L10) right? Does anything authorize what no decision authorizes: real-ledger access, an F1 lift, a campaign,
   a push, or a live agent?

**B. The round and revision 5.**
1. **Faithfulness and the D3 boundary.** Is each proposed row faithful to its decisions (SD-67, SD-69, SD-111,
   SD-113 to SD-117, SD-124 to SD-130, SD-133)? Is any row really a Manual D3 change presented as a register row?
   The round routed S-4, S-5, S-6 and S-10's genesis mapping to A11 for that reason; check whether it missed any.
2. **Soundness.** Look for stranded obligations (Manual §10.3), latches (SD-36), fail-open rules, and authority
   from presence (§18.5). The focus:
   - S-1, realignment as a `COORDINATE` decision;
   - S-2, the `{absorption}` target;
   - S-2b, the echo rule;
   - S-3, `INTAKE`'s two steps;
   - S-7, `RECONSULT` and the newer-revision decision;
   - S-8, `A`'s element form, kept because `ssdp-shadow-2` holds it;
   - S-9, `INCOMPLETE`;
   - S-10, the whole mechanism, including the recurrence decisions of SD-133 and the foreign default pending A11.
3. **The models.** Do the cases discriminate what they claim? The same-family checks ran mutants; the record states
   which. Do your own mutants survive?
4. **Revision 5's edits.** Do they leave revision 4's accepted rows intact except where they say so?

**C. A11.**
1. **Quotation and placement.** Does each proposed Manual edit quote the accepted text exactly and keep D3
   decisions in the Manual and mechanism out?
2. **Contradictions.** Does it contradict any Manual section it does not edit?
3. **The four points.** Is each point's design sound?
   - **Offers:** the named-offer condition, and the required review item for an unnamed copy (open decision 1).
   - **Reconstruction status:** recorded by a qualified human or the cutover gate holder, per unit and across
     equivalences; and units crossing modes, judged on the subjects.
   - **The repository identity:** `REPOSITORY_IDENTITY`, the fork rule over time, and a link failure recorded as
     `NOT_ACCEPTED`.
   - **The memory root's repository:** compared with that identity, and safe under SD-130 (this repository's
     memory is separate from the protocol project's).
4. **Open decisions.** Are its ten decisions well posed, with honest costs?
5. **SC-G2.** Does it supply the reconstruction-status predicate SC-G2's amendment needs (SD-125)?

## 4. Constraints

- **Read only.** Do not read `~/.ssh` or `~/.ssds`, and do not run anything that reads or writes an SSDS home or a
  ledger. Do not access the sibling checkout `~/agent-skills/scientific-software-development-protocol` except
  with read-only `git log`/`git show`.
- **Python.** The design models run with any Python 3.11+ from `qualification/ssds80/models/`:
  `python3 -B -I run_models.py --seeds`. Write mutants only to copies under `/tmp/ssds80-gate-lift-p2-cc7117f5/`.
- **Write exactly one file**, the record
  `qualification/ssds80/GATE-LIFT-P2-REVIEW-SSDS-8.0-CC7117F5-DIFFERENT-FAMILY.md`. It contains:
  - first line: `Governing SSDP version: 7.2.1.`;
  - an overall verdict and the three part verdicts (A, B, C), each `PASS` or `NO-PASS`;
  - blockers with ids `GA1`, `GB1`, `GC1` and so on, each with its file and line, a concrete failure scenario and
    its owner;
  - any `SERIOUS CHALLENGE`, with its owner;
  - non-blocking notes;
  - what you did not check.
- Do not commit, push or edit any other file.
- **Budget.** Attempt 1 ran out of usage before writing anything. Write the record early with what you have, then
  refine it, so a limit never leaves no record.
