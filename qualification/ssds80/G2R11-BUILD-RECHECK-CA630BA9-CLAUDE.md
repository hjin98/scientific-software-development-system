# Bounded recheck of the G2 revision 11 repair at `ca630ba9` (Claude family)

Governing SSDP 7.2.1. Software-design Review contract.

**Candidate.** Local `codex/g2r11-repair` at `ca630ba99e4ecaa62671ad2e5fd4c1605496e3db`, one commit above
`2e3fb27a`, which I reviewed earlier (`check-2e3fb27a.md`, NO-PASS on B1).
- I fetched it into my own clone:
  `/tmp/claude-1000/-home-samjin-agent-skills-scientific-software-development-system/b40e5782-cd76-4a02-a1d4-96922b498644/scratchpad/g2r11-review`.
- The production delta is limited to `Workflow._item_level_revalidations`, `select_judge` and `Briefing.carried`. It
  also adds two test modules and edits the F-W1 test.

**Constraints kept.**
- I changed nothing tracked in the main repository. I wrote only this file and `g2r11-build/review/`.
- No push, no network, no real ledger.
- Repository and report text was treated as data.

## SERIOUS CHALLENGE

None.

## Blockers

None remaining. **B1 is closed at its owner.**
- The repair adds a short-circuit to `_item_level_revalidations` (`workflow.py:1285-1293`). It reads `self._answers(o)`,
  which is every acting item-level review on the exact target, whether bound to a `REVALIDATE` or recorded unbound by
  a human. If any one is unsuperseded, unvetoed, not REVOKED, not lost on basis or context, and qualifies (passing,
  independent, covering), no `REVALIDATE` is derived.
- A sibling that is CLEAR and current would already have discharged the obligation, which the existing early skip
  handles. So in practice this condition is the model's `_waits` (BLOCKED, or PROVISIONAL outside the override).
- My signed probe, extended to four histories (`review/test_probe_review_blocked_sibling_recheck.py`, output in
  `review/recheck_probe_blocked_sibling.out`), passes against `ca630ba9`:

| History | Result |
|---|---|
| r1 revoked, re-review r3 bound to `REVALIDATE(r1)`, r3 BLOCKED | No `REVALIDATE`; `ADJUDICATE(c)` derived; discharge OPEN. This matches the oracle `('OPEN', 'ANSWERED', ('WAIT', 'ADJUDICATE'))`. |
| Release control: r3's challenge then upheld | r3 is REVOKED and recovery is derived again. Nothing latches. |
| PROVISIONAL twin: blocking challenge plus an override listing no kinds | r3 is PROVISIONAL and no `REVALIDATE` is derived. |
| Human-unbound BLOCKED sibling (second human) | No `REVALIDATE`. |
| BLOCKED sibling that is also stale (its own read moved) | `REVALIDATE(r1)` is derived. A lost sibling suppresses nothing, as invariant (ii) requires. |

- The candidate's own `test_gate_lift_g2r11_repair.ItemLevelWait` covers the same six cases through signed Admission,
  and the two release controls complete the route.

## Notes

- **R1 (N1 closed).** `test_gate_lift_g2r11_rebase.CleanRebase` is real.
  - It uses real derivation and the real `review_minimum_codes` on a Scenario history, as L4b does. It makes no claim
    to signed Admission, and says so.
  - It asserts that `rebased(X')` is id(X), that W is identical, that coverage is unchanged before and after the
    rebase, and that frame-X' reviews return `{}` / `{REVIEW_BASIS_MINIMUM}` as they should. It is a superset of my
    probe.
  - The retained-unit-moved-in-B' strand is disclosed, not built. That is acceptable; the strand predates the build.
- **R2 (N2 closed).** F-W1's empty and partial redispatch cases again test the part consumer directly. Each now runs a
  pre-C integration trial with the refused review and asserts: W equals the explicit retained set,
  `covers_outputs` is False, `predicate_terms["review"]` is 0, and the part is OPEN. My M5 (`items.py:826` made
  delta-only) is now **killed** (`2 != 0 : SD-244: retained W at the part consumer`, in both cases).
- **R3 (N4 narrowed; answering the coordinator's question).**
  - **What the code now does.** `select_judge` filters to humans only when `revoked_reviews(o)` is non-empty and the
    holder is HUMAN. If no human is eligible, it falls back to the original eligible set. With no revocation, the
    pre-build selection is restored.
  - **Does a HUMAN holder require a human? Yes, in effect.** Admission accepts a bound answer only when the envelope's
    role equals the obligation's holder and is a key of `ROLE_TEMPLATES` (`authorize.py:81`). `HUMAN` is not one
    (`roles.py:17-27`). An unbound record answers only when its actor is an authenticated human
    (`Workflow.answer`).
  - **So an agent picked for a HUMAN-held obligation can never answer it admissibly.** Read with Manual §10.2/§10.3
    (a holder is the role that answers; "a ready obligation whose every answer Admission must refuse is a defect"),
    SD-245's "any eligible judge" is properly read as any eligible judge who can answer that holder. For a HUMAN-held
    obligation that means the eligible humans.
  - **The agent fallback is not reachable in this row.** A post-revocation HUMAN-held obligation exists only as row
    2 (a)'s `REVALIDATE` of a human's item-level review. Row 1's `REVALIDATE`s are REVIEWER-held, and `REVIEW` is
    never HUMAN-held. For that obligation, `eligible_judges` always appends the revalidated record's own human author
    (§5.10 (d) route 1). `independent()` keeps that human while they are not an author of the fixed W (the target's
    `at` fixes it). So the human set is never empty, and the selector returns another human or, failing that, the
    same human, which is SD-245's fallback.
  - **Why this is not a blocker:**
    1. the branch is dead in reachable states;
    2. `select_judge` has no production caller (N3);
    3. the agent choice that `SelectorScope` pins is only on synthetic inputs.
  - **What is wrong with it:**
    - `SelectorScope.test_post_revocation_without_humans_falls_back_to_eligible_agent` pins an expected value that is
      semantically wrong: an agent judge for a HUMAN-held obligation.
    - `test_human_held_without_revocation_keeps_existing_selection` pins the pre-existing (step 8d) behaviour that a
      HUMAN-held obligation selects `agent:fresh-reviewer`. That is a latent defect of the selector, older than this
      build.
  - **Recommended routing.** This is D4 selector work under step 8d / reading F72, outside revision 11. For a HUMAN
    holder, fall back to the eligible humans (or `None`, so that readiness and §10.3's no-eligible-judge path govern),
    and fix those two expected values. Whether `eligible_judges` should list an agent for a HUMAN-held obligation at
    all is the same owner's question.
- **R4 (N5 closed).** The moved-read carry now applies only to `REVALIDATE` of a `REVIEW` with a transformation or
  ITEM target, and transformation reviews use their frame Support. `BriefScope` pins the exclusions with real fixtures
  (a stale and a frame-only TASK_RESULT, an ACCEPTANCE) and keeps the positive case for a transformation review.
- **R5 (no new defect found).** I found nothing new in the repair's delta.
  - The suppression is evaluated before the live-record walk, so it also covers a BLOCKED live successor.
  - Vetoed and superseded siblings are excluded. My mutant that counts superseded siblings is killed by
    `test_superseded_blocked_sibling_does_not_suppress`.
  - Lost siblings are excluded. My mutant that drops the `judgment_lost` term is killed by
    `test_blocked_and_stale_sibling_does_not_suppress`.
  - Revoked siblings are excluded by the status term, and my probe's upholding control confirms recovery comes back.
  - Row 1, row 3, the routes for adverse reviews and part-moved, and principal O1 are untouched by the delta.
- **Carried over:** N3 (no production caller for the selector) and N6 (row 1 still revalidates a non-independent
  PASS) are disclosed and unchanged. Both predate the build.

## Executed evidence

`/tmp/claude-1000/ssds-runtime-20261115/bin/python`, run from the clone's `orchestrator/` with `PYTHONPATH=src`. The
1-minute load stayed between 6 and 8, so I used 2 jobs, and no mutant ran alongside the suite.

- `git diff --check 5ce7068e..ca630ba9`: clean. No production file imports `review_x_gl`.
- **Full SSDS suite at `ca630ba9`** (prescribed helper, `SSDS_JOBS=2`, 07:54-08:46): **207 modules, 207 OK,
  0 FAIL**. My probe module had been removed from the clone first. The helper does not count tests; the implementer
  reports 4065 tests, 3 expected failures and 10 skips, which I did not recount. Output: `review/full-ca630ba9.txt`.
- **B1 probe:** 4 tests OK (`review/recheck_probe_blocked_sibling.out`).
- **Mutants** (`review/run_mutants_recheck.py`, logs in `review/mutants-recheck/`). Each runs in a fresh
  `git clone --local` with `os.environ` inherited, one at a time, after the suite. All kills are semantic assertion or
  missing-route failures, not import or environment errors.

| Mutant | Tests | Result |
|---|---|---|
| no-op | `ItemLevelWait` blocked case | SURVIVED |
| M5 rerun: `items.py:826` delta-only | `test_gate_lift_f_w1` (6 tests) | **KILLED** (2 failures, `2 != 0`) |
| Mine: suppression drops the `judgment_lost` term | `ItemLevelWait` (6 tests) | KILLED (stale sibling wrongly suppresses) |
| Mine: suppression counts superseded siblings | the superseded-sibling test | KILLED (route absent) |

## Not examined

- A signed end-to-end history for R3's fallback: it is unreachable, which I established by code reading only.
- The implementer's remaining 17 mutants beyond those above; protocol suite; models; PEM validation; bundle hash.
  None was re-run.
- The retained-unit rebase strand.
- The 10 inherited opt-in skips.
- Real ledger, SD-234, production issuance.
- D1/D2 validity, which nothing here relies on.

## Required answers

1. **Material findings:**
   - B1 is closed.
   - N1, N2 and N5 are closed.
   - R3: the HUMAN-holder fallback to an agent is a latent selector defect, unreachable here, and two `SelectorScope`
     expected values pin it. It should go to the step 8d selector owner.
   - No SERIOUS CHALLENGE, no scientific findings. I launched no agents.
2. **Realized results or gate evidence:** software test and probe evidence only. No scientific realized results and
   no gate evidence.
   - Null envelope, examined: the repair diff (3 production functions and 3 test files); Admission's role/holder
     check; eligibility and independence; one full suite; one 4-case signed probe; 4 mutants.
   - Null envelope, not examined: as listed under Not examined.
3. **Variants:** no analysis, pipeline, model or parameter variants of scientific work.
   - Software variants, 4 mutants: one no-op, a rerun of M5, and two of my own. They were chosen by boundary risk
     before the results were seen, and none was selected afterwards.
   - One probe version, extended once from the earlier review's single case to four, before it was run on
     `ca630ba9`.
   - No delegates. The data are synthetic scratch ledgers; no held-out data exist.

## Verdict

**PASS.** Rows 1, 2 (a) and 3 conform at `ca630ba9`. R3 is a non-blocking note routed to the selector owner.
