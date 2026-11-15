# Same-family check: L8l repair delta dab2246c..326305b3

- **Candidate:** `326305b3a04a7e67a2dfa997e58c63e3d2441062`, local branch `claude/l8l-sd206-rebuild`, parent `dab2246c`. Not pushed.
- **Governing:** SSDP 7.2.1. Contract: `software-design` Independent Review and Challenge.
- **Reviewer:** Claude, the author's family. A GPT-family reviewer runs the same handoff (`CODEX-HANDOFF-L8L-326305B3.md`) in parallel.
- **Where the work ran:** a clone at `$TMPDIR/sf3` (`/tmp/claude-1000/sf3`). Mutants ran in source copies under `/tmp/claude-1000/mut/M0..M7/src`, and each test process inherited `os.environ`. The probe module `tests/ssds/test_sf3_probe.py` lived only in the clone and is deleted now. A copy is at `/tmp/claude-1000/-home-samjin-agent-skills-scientific-software-development-system/b40e5782-cd76-4a02-a1d4-96922b498644/scratchpad/test_sf3_probe.py`. That copy holds P1-P5 only, because P6 and P7 were appended in the clone. The repository was not edited, apart from this report.
- **Scope:** only the repair commit, which touches three things: `offer_basis.py`, the test module and the draft paragraph. I re-read the earlier delta only where this commit touches it.

## Verdict: PASS (bounded delta)

Each of the four claimed repairs is present. Each is killed by its committed control when reverted. Each also holds under falsification probes I wrote independently. I found no new blocker.

L8l acceptance still depends on two things:
- the carried open stakeholder question below;
- the stakeholder's confirmation of N3 and N4. Both are readings of accepted text, not defects against it.

## SERIOUS CHALLENGE

None new.

Carried, still open and not gating this delta: **the brief-to-admission window.** Is movement between a reviewer's brief and its admission "judged" under SD-206 (b) and (c)? The draft records the question at line 54. The stakeholder decision record does not answer it.

## Blockers

None.

## Repair verification

| Finding | Repair at 326305b3 | Control kills its revert | My probe |
|---|---|---|---|
| Codex B1 | `judgment_bases` resolves the judged transformation from `state.frame.x` when the ids match, else through `transformation_of` (`offer_basis.py:269-273`). `_bases` takes the Transformation (`:157-166`). | **M1** (`transformation_of` only): killed by `test_the_first_judgment_in_a_declared_rebase_frame_resolves_its_context`. | **P1, P2: Admission/replay equality, reproduced.** I spied on `_compute` while the first X′ judgment was admitted. Every Admission call at its anchor returned exactly the replay result, read both in the head and in `frame_support(X′)`: unbounded and bounded alike, with the same offer, units, certificate and outputs. The resolved X′ equals `transformation_of` at replay. In P2 the context is bounded by the plan-scope certificate, which is selected in the X′ frame support. |
| Codex B2 | `holds`: an unbounded context holds iff nothing moved. A bounded one holds only through its standing bounds (`:46-55`). | **M2** (restore the unchanged shortcut): killed by `test_a_pending_challenge_on_a_bound_waits_even_when_nothing_moved`. | **P3: reproduced.** An upheld challenge makes the bound REVOKED while nothing moved. X then ends (`contract_pending` is None) and integration is refused with `OBLIGATION_PREDICATE_UNMET`. M2 also kills P3. |
| Codex B3 | `_judged_support(history, anchor, frame)` builds the judged frame's own support at the anchor (`:117-128`). `frame` is None once X has integrated by the anchor (`:182-193`). | **M3** (head support): killed by `test_a_record_premise_false_in_the_judged_frame_bounds_nothing`. | See question 2 below. |
| Same-family B-R1 | Every offer-changed path the carrier also changed is in `outputs`, at the carrier's content. `edited` names those that differ from the offer (`:205-208`, `:341`). | **M4** (exact take only) and **M7** (`edited = ()`): both killed by `test_an_edited_take_still_widens_and_is_disclosed`. | **P5:** a partial take of a two-path offer reports the untouched path as not taken and nothing as edited. |

**No-op mutant:** M0 (an added comment) survives the full module plus my probes, 91 tests OK.

**Surviving mutants:** M5 and M6. Both are test gaps, not defects, and both are reported under N1 and N2.

## Answers to the four focus questions

### 1. Can `state.frame.x` pick a frame the judgment did not declare?

**Not in any reachable caller I found. Reasoned, plus P1 and P2.**

- **Same id means same content.** A transformation id is content-addressed over (B, C, A) (`ledger/schema.py:650-660`). An id match therefore implies the same base, candidate and adopts. `rebases` is the only Transformation field outside the id. A mismatch there would need two submitted transformations rebased to an identical (B′, C′, A), and `History.rebase` registers only the first declaration per id. I did not construct that case. It is reasoned-only and, I judge, unreachable for icommit rebases, whose merge commit has C_X as a parent.
- **Integration trial Y** (`engine.py:2467`, `dispatcher/requests.py:163`, `enactment.py:34`). `integration_target` returns either X itself or X′_{B_n} with id `transformation_id(head, C′)` (`frames.py:364-383`).
  - A judgment declaring X under a merge-branch Y falls back to `transformation_of`, since the ids differ.
  - Under Y = X the object is X itself.
  - A judgment declaring the same X′_{B_n} has already registered it, so the two resolutions agree.
  - Y's frame position is never used: the anchor is computed independently, as `position - 1`.
- **Admission currency** (`currency.py:71-82`): `x` comes from the trial for the record's own declared id. It matches by construction.
- **Other framed states agree.** `Support.frame_support`, the workflow and items `_frame_support` (`workflow.py:1223`, `items.py:1536`), `authorize.py:282` and `runs.py:109` all build `frame.x` through `transformation_of` on a state that already holds the declaration. So the `frame.x` branch and the fallback give equal objects there.
- **`Support.deps`** (`support.py:96`) and **render** (`render.py:695` → `offer_disclosure`, unframed `transformation_of` on the obligation's X) are unchanged in kind.
- **Enactment** is now `state.enactment(x.rebases or x.id)` (`:188`). It equals Currency's `trial.s.enactment(X′)` (`state.py:507-514`).

### 2. `_judged_support` recursion, termination and memo identity

**Correct by inspection. Not stress-tested.**

- **Termination.** Nested states are `State(history, anchor[, frame])`. Every record inside has a position at or below the anchor, so its own anchor is strictly lower. The same key cannot be re-entered during construction.
- **Memo identity.** The key is `(position, id(frame))`, and the frame object is stored in the value. Its id therefore cannot be reused while the memo lives. `frame_at` shares Frame objects per History, keyed with an `x ==` check, so equal frames share one support.
- **Errors.** `RecursionError` is re-raised (`:248-249`) and not turned into an unresolved context.
- **Cost, carried from Codex N1.** There can now be up to one support per (anchor, frame) pair, the admitted state included. Cost stays superlinear and unqualified.

### 3. Dropping the unchanged-tree shortcut

**Consistent with SD-207 (stakeholder register item 129). P3 reproduced.**

SD-207 makes a bound that "no longer bounds for a reason other than a pending challenge" a lost review. That ends a principal's CONTRACT iteration, and it states no exception for an unchanged tree. Manual §10.3 and §10.4 give no REVALIDATE for a principal, and the ordinary route already ends X, as `test_a_revoked_review_ends_x` shows. A REVOKED bound with nothing moved ending X is therefore the prescribed route. Whole-tree contexts keep the same behavior as before. N3 below gives one newly reachable consequence that needs the stakeholder's confirmation.

### 4. B-R1 seeding of carrier-deleted and carrier-reverted paths

**Fail-closed. Reasoned-only, except the partial-take case in P5.**

- **Carrier deletes an offer-modified path.** `outputs[path]` is None, so `_seeds` matches the path through the offer base's regions (`:146`). If the base has no owner, or the unit is missing from the judged structure, the whole tree widens. `premises` restores the base content for the bound read, and `moved()` does not report the deletion as movement.
- **Carrier reverts to the offer base, or edits the path without taking the offer's change.** The path seeds anyway, which can only widen. The brief lists it under `offered_changes_edited_by_carrier` and not under `offered_changes_not_taken` (see N4).

None of these narrows the context. The worst outcome is over-widening, which means more unbounded contexts or more lost reviews.

## Non-blocking findings

- **N1. Mutant M5 survives. Test gap; reasoned-only consequence.** It reverts the enactment repair at `offer_basis.py:188` to `state.enactment(x.id)`. No control fails. Under M5, Admission builds the first-declaration X′ frame with enactment None, while replay builds it with X's enactment. Admission and replay would diverge only where the in-frame roles of X's enactment change a bounding certificate's premise currency. The code is right. A control would need a certificate whose record premise is an earlier frame record of X's enactment.
- **N2. Mutant M6 survives. Test gap.** It keys `_judged_support` on the position alone. No test requests two supports at one anchor. Such requests are reachable: X and X′ at the same head, a brief and an Admission of different carriers at one head, or a frame and the admitted state at one anchor. The key at 326305b3 is correct by inspection. A discriminating control would protect it.
- **N3. A pending challenge on a bounding certificate's record premise ends X for good, even when nothing moved. Reproduced (P6); the stakeholder should confirm.**
  - **Scenario:** a COMPLETE certificate rests in record mode on an ACCEPTANCE q of the `records` subject, which X does not touch. It bounds the review's context. A blocking challenge is admitted on q, so q is BLOCKED while the certificate stays CLEAR. Then `contract_pending(x)` is None.
  - **Why:** `bounds_on` needs `current(q) == T` (`assessment.py:347`), and `pending` reads only the certificate's own status (`offer_basis.py:309`).
  - **Parallel:** the ordinary route does the same. A review whose own record premise is challenged also ends X (P7).
  - **Fit with SD-207:** this matches SD-207's second sentence, under which a wait arises only for a challenge "on a bounding completeness judgment". Its first sentence, "for a reason other than a pending challenge", could also be read to include a challenge on the bound's premise.
  - **What changed:** at dab2246c this path needed some movement to defeat the shortcut. It is now reachable with none.
  - **Request:** the stakeholder should confirm the narrower reading, or the draft should state it.
- **N4. B-R1 widens past "takes" in SD-206 (a), and the brief labels shift. Reasoned-only.** "Not taken" now means "the carrier left this path unchanged". A path the carrier deleted, reverted to the base, or edited without taking the offer's change appears only as "edited by carrier". The code defines that label accurately (`:38`), but the brief gives no hint of the nature of the change. The direction is safe, and the draft records the reading. I recommend the stakeholder confirm that "takes" means "also changed". A short definition in the brief section would also help.
- **N5. A removed assertion was vacuous.** `test_moved_context_after_review_is_a_lost_review` lost `d.current(review) == 0`. P4 shows the head-read currency of an unintegrated X's review is 0 both before and after movement, so the assertion carried no coverage. A `frame_support(x).current(review)` check before the move and after it would be meaningful. `contract_pending` and the REJECT still cover the route.
- **N6. Carried unchanged.** Codex N2: `bounds(...) or pending(...)` (`:67`) can let a pending status mask an independent loss cause. The draft now lists this as unexercised.

## What I ran

| Run | Result |
|---|---|
| `tests.ssds.test_gate_lift_l8l_intake_merit` on the clean candidate | 30 tests OK |
| Probes P1-P7, all inherited `NamedOffer` tests | OK. P6 and P7 printed the outcomes above. |
| Mutants M0-M7 over the module plus probes, 91 tests each | Killed: M1, M2, M3, M4, M7. Survived: M0 (no-op), M5, M6. |
| `test_gate_lift_l8l_copy`, `l8n_human_carrier`, `l8l_admission`, `l8e`, `test_briefs` | 122 OK |
| Core suite via `scripts/run_core_tests.py` | 363 tests. Only `test_installed_product` failed: the wheel build needs PyPI, and the sandbox proxy refused it. |
| Full SSDS suite, all `tests/ssds` modules | 3,400 tests OK |

## What I did not examine

- Everything outside the delta and its direct callers.
- Admission/replay equality when a `TASK_RESULT` naming offers is co-submitted with a frame judgment. This is a pre-existing path, outside the delta. `judgment_bases` reads `submitting_offers` on the head there.
- Performance or stack depth under frame supports.
- Any GPT-family probe file.
- The Core wheel test.
- Sources of the brief rendering other than the disclosure dictionary.

## Scientific-check answers

- **"Report your material findings, including from any tools or agents you launched, or state that you have none."** N1-N6 above, with no blockers. I launched no agents.
- **"Did your work ... produce, run or review realized results or prepare gate evidence?"** No scientific realized results and no gate evidence. I ran software tests and diagnostic probes of a fixture.
  - Null envelope, examined: `offer_basis.py` at 326305b3, its callers listed under question 1, SD-206 and SD-207 text, the draft paragraph, and the test controls.
  - Null envelope, not examined: as listed above.
- **"Did your work ... evaluate more than one ... variant ...?"** Yes, as diagnostics only; no survivor was selected or delivered.
  - Eight code mutants, M0-M7, each run once over the same 91 tests.
  - Seven probes, P1-P7. P7 took two fixture-only corrections after setup errors, an AttributeError and then a refused result naming no offers, before it ran.
  - No held-out data. Lineage: this session only. I did not reuse or resume earlier reviewers' probes.

## Full SSDS suite

`scripts/run_core_tests.py -j 12` over all `tests/ssds` modules on a clean clone at 326305b3, after the probe file was deleted: **3,400 tests across 178 modules, OK**, in 279.5 s. This matches the author's recorded count.
