(Verbatim record, saved by the Claude subagent recording gate-lift plan revision 219: author repair of the review's C2-B1 and C3-B1. Candidate: `f59e644a` above `e483526d`; `52d062f8` above `d475e946`. Author: Claude family (Anthropic; Opus 5.5 subagent). The body below, trailing blank lines aside, is unchanged from `scratch-l9-2026-11-20/round-218/CLAUDE-REPAIR-C2B1-C3B1.md`, retained scratch that is not committed; its file names and relative links refer to that folder.)

**SERIOUS CHALLENGE: none new.** Governing SSDP 7.2.1 (named by the handoff); entered `software-design`. Inherited open challenges (SC-L9T1-1, SC-F1/SD-222, SC-GP-R1, SC-7BI-S23-PLAN-WRITE-1, SC-G2) are not touched or closed. Both repairs are proposed text and design-model changes only. Each needs a recheck; none is accepted.

## Commits (local clones only; not pushed, not integrated)
- `/tmp/claude-1000/b13-r2`, branch `claude/b13-decided`: **`f59e644a`** on `e483526d` (C2-B1).
- `/tmp/claude-1000/b14-r1`, branch `claude/b14-plan-cutover`: **`52d062f8`** on `d475e946` (C3-B1).
- Author is hjin98 with the Claude Opus 5.5 co-author trailer. Working trees are clean and `git diff --check` is clean. The main repository, `PROTOCOL-RELEASE-STATE.yaml`, product code, tests and ledgers were not touched.

## C2-B1: repaired
File: `qualification/ssds80/PROPOSED-MISSING-RECORDS-AMENDMENT-DRAFT.md`.

**Catalogue §13.5 instruction.** The bare "Add the row ..." instruction is replaced. The new instruction keeps the opening paragraph's three sentences and appends this exception to that paragraph:

> **Exception (SD-261; proposed A14).** On a new `TASK_RESULT` on the activated `ssds-rules/4` schema, `missing_records` holds only the typed inventory defined below. Neither general alternative above satisfies it, and neither does a typed `NONE` reason: absent, null, an untyped empty value, a general `NONE` reason and a narrative-only reference are readable unanswered disclosures, `INCOMPLETE` under the result-only check (§14.4, §8.3 step 7), which refuses every passing judgment and principal decision in the request. They are never synthesized into an empty inventory. Unknown field/enum/type remains a schema refusal. Results on earlier schemas, where this slot is not activated, keep their recorded reading and are not re-adjudicated (§27.2). Every other slot keeps the alternatives above.

The instruction then continues "Then add the row and the following closed semantic form." I confirmed that catalogue §8.3 step 7 is the result-only admission check.

**The paragraph's second sentence was also an alternative.** The catalogue's "An empty required slot without a typed reason is `INCOMPLETE`" implies that a `NONE` with a reason satisfies a slot. The exception therefore also excludes a typed `NONE` reason.

**Composition check** over every Manual and catalogue text the draft changes:
- Manual §13.5's opening sentence is the only other all-slots alternative. The draft's appended Manual text already excepts it ("For this slot the general §13.5 narrative-reference and `NONE` alternatives do not satisfy ..."). It is unchanged.
- Manual §13.6, Manual §16.6 and catalogue §16.6 (as replaced) carry no such alternative. Catalogue §14.4 does not either.
- Not changed by the draft, so noted only: the E-tier rows (Manual lines 1688 and 1753, catalogue lines 2507 and 2566) say "an empty slot without a typed reason is INCOMPLETE". These state a sufficient condition for INCOMPLETE, not a completeness alternative. I did not edit them.

**Other edits to the draft:**
- Header status now records the Codex NO-PASS on C2-B1 and that a recheck is owed.
- The change table gains a "Catalogue §13.5 opening paragraph (review C2-B1)" row.
- The model paragraph is updated and the closing "Review requested" now asks for the recheck.
- One count sentence in `GATE-LIFT-STAGE-S-ROUND-SSDS-8.0.md` (batch 13) now reads 140 cases after the repair.

**Model changes:**
- `missing_records_gl.py`: new `request_outcome`, which models only the §8.3 step 7 refusal of the request's passing judgments ("not refused" never means admitted). New wrong reading `all_slots_narrative`.
- `cases_gl_missing_records.py`, new cases:
  - `mr_request_review_narrative_ref`: the review's discriminator. `{ref: 'retained-report'}` plus a passing REVIEW gives `('INCOMPLETE', (('REVIEW_PASS','REFUSED'),))`.
  - `mr_request_review_none_reason`: the same with a `NONE_FOUND` reason.
  - `mr_request_review_empty_typed`: control. A typed empty inventory gives CONFORMANT, and this check does not refuse the REVIEW.
  - The first two refute `all_slots_narrative`.

**Findings that survive were not disturbed:** relief routes, population and witness, retained-assertion departure, companions, and the shape boundary. The unanswered forms are listed exactly as the Manual lists them, and "untyped empty" was not widened to partial values.

## C3-B1: repaired
File: `qualification/ssds80/GATE-LIFT-STAGE-S-ROUND-SSDS-8.0.md` (batch 14), model `plan_cutover_gl.py`.

**Trace of the production write-set owner** (read only). It confirms the review:
- `Frame.write_set` (`derivation/frames.py:216`) compares both trees, each with the admitted modes. It adds prospective modes only from `mode_assignments` (line 182, empty without a structure delta) and `cutovers` (line 189).
- `cutovers` holds only the current enactment's records (`cutover.records`, `derivation/cutover.py:50`, keyed on the enactment) and is empty once that enactment has integrated.
- `outside_scope` (`derivation/writescope.py:98`) checks only units in that set.
- So e1's fenced record cannot add a mode effect to e2's write set, and an unchanged-tree e2 has an empty plan write set.

**Text changes:**
- **N8 (rewritten).** e1's record gives no later enactment authority. What is refused is an *actual* prohibited write by e2: a content, declaration or membership change to a plan unit. The absent exception alone is not a write (see P6). A plainly synthetic guard, a fresh mode effect supplied beside e1's old record, is refused. Expected: "same, for the actual write".
- **N8 trace paragraph (new),** after the negatives table, with the line references above.
- **P6 (new control).** After the fence, an unchanged-tree e2 (old record admitted, or none) has no plan unit in W, neither AUTH_WRITE_SCOPE nor CONFORMANCE_FAILED, and no new mode effect. It is explicitly **not** evidence that the whole re-application integrates; review, the candidate lifecycle and every other admission condition still apply.
- **T36.** e2's Objective content, `renamed_from` declaration and added-part membership writes, each with exactly `{AUTH_WRITE_SCOPE, CONFORMANCE_FAILED}`, with e1's record admitted and not acting. Plus the P6 control (no claim that e2 integrates), plus N9.
- **Placement note,** with the review's limits added:
  - An old REJECT staying recorded does not show replay equivalence.
  - The shared predicate can change historical candidate-end and conformance derivation.
  - C77 option B would change the qualification of earlier undesignated acceptances.
  - The diagnostic receipt is the widened, lint-illegal `plan.work` variant on the stopped overlay; it is neither positive qualification nor a blanket witness.
  - T40 and the reopen condition stay effective, and no `/5` choice or unchanged-history proof is supplied.
- **Counts:** "40 named case/reading refutation pairs over eight wrong-reading names", with the note "before the C3-B1 repair: 36 pairs over seven names, which the author's report had called '36 wrong readings'".
- Also changed: the batch status line (NO-PASS recorded, recheck owed), a bound-sources row for the traced files (`frames.py` blob `f24a8897…`, `writescope.py` blob `45e99f30…`), the model's case count (64), and a description of the N8 cases.

**Model changes:**
- New `Req.reapplication` fact and new wrong reading `fence_refuses` (no write, yet refused at scope).
- `pc_n_fenced_reapplication` is replaced by:
  - `n_fenced_reapplication_content`, `_declaration` and `_membership`: refused.
  - `n_fenced_old_record_guard`: synthetic input, labelled unrealizable; refutes `record_anywhere` and `by_transformation`.
  - `p_fenced_unchanged_tree_old_record`: ACCEPT with no mode effect; refutes `record_anywhere` and `fence_refuses`.
  - `p_fenced_unchanged_tree_no_record`: refutes `fence_refuses`.

**Findings that survive were not disturbed:** S-39's E(Y), F1b, F-CE, S-41, C77, and the "no gate-bound cells" limit with its policy revisit.

## Model runs
Each run was serial, with `cat /proc/loadavg` first, using `/tmp/claude-1000/ssds-runtime-20261115/bin/python -B`.

| Model | Before | After | Result |
|---|---|---|---|
| Batch 13 (`cases_gl_missing_records`), draft's own runner command | 137 cases, 177 evaluations, 18 wrong readings, 40 refutation pairs | 140 cases, 182 evaluations, 19 wrong readings, 42 pairs | no failures, OK; also passes the repository S5 rule; no duplicate names |
| Batch 14 (`plan_cutover_gl`), repository S5 rule | 59 cases, 338 evaluations, 36 pairs over 7 names | 64 cases, 422 evaluations, 40 pairs over 8 names | no misses, no unreproduced refutations; no duplicate names |

- The S5 rule is the one in `run_models.py` lines 313–335: `proposed` must equal the expected value, and each named refutation must differ.
- A stricter all-readings criterion I tried first on the batch-14 baseline is not the repository's rule. Under it, the baseline already "fails" on unnamed readings, for example `n_fenced_reapplication` under `by_transformation`. This is why the new synthetic guard also names `by_transformation`.
- The full `run_models.py` was not run, and no probes under `b14-r1-probe/` were run.

## Answers
1. **Material findings.** C2-B1 and C3-B1 are repaired as above. Two additional observations, both non-blocking:
   - The E-tier rows' "empty slot without a typed reason" wording is outside the draft's changed texts and left as is.
   - The original N8 input was also accepted with a fresh mode effect under the unnamed `by_transformation` reading. It is now a named refutation on the guard.
   No scientific findings. No tools or agents were launched.
2. **Realized results or gate evidence.** None. Only design-model outputs (engineering thought experiments, DS-001-bounded) were produced; no scientific result or gate evidence.
   - Null envelope, examined: the two draft deltas; the Manual and catalogue §§13.5, 13.6, 14.4, 16.6 and 27.2; the E-tier rows; the production `frames.py`, `writescope.py` and `cutover.py` paths named above.
   - Null envelope, not examined: production Admission, replay, real ledgers, the probes, and the full `run_models.py`.
   - Materiality basis: whether the documents faithfully express SD-260, SD-261 and SD-262 without bypass.
3. **More than one variant.** No analysis variants were selected. Each model module ran once before and once or twice after its edit, with the same inputs and no selection among outputs. The new cases were chosen from the review's discriminators: for C2-B1, the narrative reference, its `NONE` sibling and the typed-empty control; for C3-B1, three concrete writes, one synthetic guard and two controls. One alternative runner criterion was tried and dropped in favour of the repository's S5 rule. Lineage: this is a Claude repair over Claude drafts (candidate 2 also inherits GPT Repair 1). The data are symbolic fixtures, with no held-out data.

Still owed: a recheck of `f59e644a` and `52d062f8`, then the stakeholder's acceptance of A14 and the answer to C77.
