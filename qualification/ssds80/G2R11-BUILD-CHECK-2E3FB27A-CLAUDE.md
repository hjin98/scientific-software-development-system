# Cross-family review of the G2 revision 11 build at `2e3fb27a` (Claude family)

Governing SSDP 7.2.1. Software-design Review contract. Candidate: local `codex/g2r11-build` at
`2e3fb27ad07a60b2346ec0be5c6c464752d41ce9`, ten commits above `5ce7068e`. I reviewed it in my own clone
(`/tmp/claude-1000/-home-samjin-agent-skills-scientific-software-development-system/b40e5782-cd76-4a02-a1d4-96922b498644/scratchpad/g2r11-review`) and changed nothing in the main repository's branches, worktree or tracked files. I wrote
only this file and `scratch-l9-2026-11-20/g2r11-build/review/`. I did not push, use the network or touch a real ledger.

I rebuilt the authority from the sources, not from the implementer's account:
- G2 workplan revision 11's batch-11 preamble and rows 1, 2 (a) and 3;
- SD-241 to SD-247 (item 143);
- S-30's definitions, member table and invariants (i)-(v);
- `review_x_gl` design `interim`, used as the expected-value oracle;
- the rev 11 check's A4.

## SERIOUS CHALLENGE

None. The rows are realizable. B1 below is a D4 departure from row 2 (a) and from invariant (ii), not a defect in the
authority.

## Blockers

**B1 (D4, row 2 (a) and invariant (ii)). The item-level `REVALIDATE(lost)` is derived, and can complete, around a
pending challenge on an otherwise-qualifying item-level review.**

- **What the code does.** `Workflow._item_level_revalidations` (`derivation/workflow.py`, about lines 1267-1303) looks
  only at the answer's own supersession chain. It never asks whether some other item-level review on the target
  qualifies and fails only because of an open challenge. Row 1's short-circuit
  (`any(r not in stale and self._qualifies(...))`) does that for a pending candidate. Here there is no counterpart.
- **What the oracle says.** In `review_x_gl.route`, `_waits` is checked before the item-level branch, so the design
  gives `WAIT ADJUDICATE`. For `State("item_level", (Review("r1", status="REVOKED"), Review("r3", status="BLOCKED")))`
  under `interim` the model gives `('OPEN', 'ANSWERED', ('WAIT', 'ADJUDICATE'))`
  (`review/model_blocked_sibling.out`). The same state for an `item` holder also gives WAIT, and the row 1 code agrees
  there.
- **Invariant (ii)**, which every design keeps: "`BLOCKED` and `PROVISIONAL` stay waits on `ADJUDICATE(c)`, with no
  route around a pending challenge". Also: an otherwise-qualifying review whose only defect is an open challenge
  "suppresses `REVALIDATE` of its stale siblings while the challenge is open".
- **Concrete failure, reproduced through signed Admission on a scratch ledger** (`review/test_probe_review_blocked_sibling.py`,
  output `review/probe_blocked_sibling.out`):
  1. An agent's covering item-level PASS `r1` answers. It is revoked (blocking challenge, then an attested upheld
     adjudication).
  2. `REVALIDATE(r1)` is derived. A different reviewer's covering re-review `r3`, bound to it, is admitted, and the
     item-level REVIEW reads DISCHARGED. So far the build is correct.
  3. A human's blocking challenge of `r3` is admitted. `r3` is now BLOCKED, `ADJUDICATE(c)` is derived, and discharge
     is OPEN.
  4. `REVALIDATE(r1)` is derived again, and READY, while `c` is open. The oracle says WAIT.
  5. A fourth review bound to that `REVALIDATE(r1)` is ACCEPTed. The item-level REVIEW and the item both read
     DISCHARGED while `r3` is still BLOCKED.

  The item passes by a derived route that goes around the pending challenge. The same arises when the BLOCKED sibling
  is a human's unbound item-level PASS, since the code path is the same. I did not run that variant separately.
- **No test covers this state.** `Passing.test_open_challenge_alone_is_a_wait` covers only a challenge on the answer
  itself, with no sibling.
- **Earliest owner:** D4, the row 2 (a) build. A likely repair, which is D4's choice: apply row 1's "otherwise
  qualifying and not lost" suppression across the item-level target's reviews (unsuperseded, passing, independent,
  covering, basis satisfied), before the live record is revalidated. Add the signed test above plus its PROVISIONAL
  twin.

## Notes

- **N1 (A4: rebase, the case owed at this review). Coverage cannot flip across a clean rebase. The premise behind A4
  is inverted. No candidate test covers it.**
  - `History.rebased(t, n)` maps a rebase `X'` back to `id(X)`, not `X` forward to `X'` (`history.py:581-585`;
    `rebase` returns `(id(X), B', C', A', k)` when `t` is `X'`).
  - A review in a rebase frame keeps target `{transformation: X}` with frame `X'` (L4b). So `covers_outputs(r, X)`
    never consults `X'`. Both `W` (`judgment._transformation_work`, through the same mapping) and the I2 containment
    read `frame_at(h, base_position(X), X, enactment)`.
  - That frame is fixed once `X` is submitted. `_base_position` is the latest `k` at or before the submitting
    position with `head(k) == base`. The producing context is a function of the prefix at the envelope's issue
    position (`context.py`).
  - So the "rebased frame" A4 worried about is never read. Admission's trial, `_qualifies` and the item term read the
    same set at every later head, rebased or not. A review is therefore not "re-read per I5" for coverage; it keeps
    `X`'s W and frame, which is what L4b's "X' judges X's content" requires.
  - Probe at derivation level on a Scenario chain, as L4b does (`review/probe_a4_rebase.py`, `.out`): a covering frame-X
    review `r0` and a coverless one. After an absorbed change and a declared clean rebase `X'`, coverage is the same
    before and after: `(True, False, same W)`. A frame-X' review with the same basis covers. Its W equals `r0`'s.
    `review_minimum_codes` gives `{}` for the covering one and `{REVIEW_BASIS_MINIMUM}` for the coverless one, at the
    post-rebase state.
  - The build has no rebase test (`grep -i rebase` over the three new modules, `l9_review_family` and `f_w1`: none).
    The F-W1 pending-head/container test covers a later admitted head, not a rebase.
  - Not examined: a rebase where a retained (non-own) unit of `W` moved in `B'`. There, `W` keeps `X`'s base revision
    while frame `X'` reads the new one, so no frame-X' review could be both current and covering. That predates this
    build (F-W1 already needed covering to discharge). C only moves it to an Admission refusal, but it may be worth a
    named strand.
- **N2 (row 3, the item-consumer test weakened).** F-W1's partial-redispatch test used to check the item/part
  review-term consumer directly. It asserted `p.predicate_terms["review"] == 0` on a counterfactual integration trial
  for a review that covered the delta but missed retained units. The build deletes that check
  (`test_gate_lift_f_w1.py`, the `else:` branch) and relies on
  `ItemMinimum.test_pre_c_coverless_pass_remains_answer_but_discharges_nothing`, which uses an empty basis. An empty
  basis cannot tell full-W consumption from delta-only consumption. My mutant M5 makes `items.py:826`'s consumer
  delta-only. It **survives** all 43 tests of `f_w1`, `g2r11_minimum`, `l9c`, `g2r11_routes` and
  `l9_review_family`. So the invariant "every discharge consumer reads the same set as Admission", for the part/item
  review term on retained W, is no longer pinned by any test. By code reading every consumer calls the same helper, so
  this is a test gap, not a behaviour defect. Restore the counterfactual trial assertion, now as a pre-C partial-basis
  trial. The removal is not listed in the report's table of changed expected values.
- **N3 (the Dispatcher preference has no production consumer).** `select_judge` is the only judge selector, and
  nothing in `src/` calls it. `serve`/`issue` take the route from the caller, and a MANUAL envelope names no human.
  The SD-245 preference is realized at the right owner, but every "signed preference" test calls `select_judge`
  directly and then signs as the chosen actor. This predates the build (step 8d). The claim "through the real
  Dispatcher" holds only for that selector, not for issuance.
- **N4 (a behaviour change beyond the row, not reported).** `select_judge` now keeps only humans for every
  `holder == "HUMAN"` obligation, revoked or not, with no fallback. One example is the existing HUMAN-held
  `REVALIDATE` of a human's ACCEPT in D3/D4, whose eligible set includes `agent:fresh-reviewer`: it used to select the
  fresh agent and now selects a human.
  - Where `eligible_judges` holds only the fresh reviewer, `readiness` stays READY (it reads `eligible_judges`) while
    `select_judge` returns `None`.
  - This fits "for a human-held one, another authenticated human" and §9/§10.3, and N3 makes it inert in production.
    But it is not scoped to "after a revocation" and is missing from the change list.
- **N5 (brief, beyond the rows).** `Briefing.carried` now adds "the revalidated review's moved read" for every
  `REVALIDATE` whose record has failing basis entries.
  - That includes `_revalidations` (ACCEPT/GATE/PLAN_ACCEPT) and `_result_revalidations` (an implementer's
    TASK_RESULT), with the label "review" on non-review records.
  - For a frame-X TASK_RESULT it computes `stale_entries` with the head `Support` (`self.d`), not `D_n[X]`. A
    frame-only citation can then be reported as "moved" when it is not. I did not probe this.
  - The effect is limited to rendering (`interface/render.py` is the only consumer). Scope the addition to row 1 and
    row 2 (a) review revalidations and use the frame support, or record it as a deliberate change.
- **N6 (row 1, minor).** `_review_revalidations` still derives `REVALIDATE` for a stale or revoked non-independent
  PASS, which can never answer or discharge. That predates this build. `_item_level_revalidations` excludes `nonind`,
  so the two paths now differ. Not decision-changing.
- **N7 (row 1, confirming the reported D4 finding).** Reading supersession in `D_n[X]` (`framed.s.superseded`) is
  right. A frame-X superseding review acts only in X's frame (Manual §5.5, §5.2), and the frame state contains the
  head's acting records, so frame supersession includes head supersession. The change touches only the `passing`
  list of this one function. `ADJUDICATE(c)` for a superseded BLOCKED predecessor is still derived, and the signed
  tests assert it.
  - REVOKED is read at the head (`self.s.status1`), as CHALLENGE and ADJUDICATION act there.
  - The short-circuit matches the row and the model's `_waits`/`_revalidations`: a BLOCKED-only review suppresses; a
    BLOCKED review that is also stale is lost; superseded and vetoed reviews are excluded from both sides.
  - Principal O1 is unchanged: `l7f_contract.Ends.test_a_revoked_review_ends_x` passes.
- **N8 (row 3, confirmed).**
  - `review_minimum_codes` reaches exactly passing `REVIEW`s with a `transformation` or `integrated == "ITEM"`
    target. NO_PASS, subject-triple REVIEW and ACCEPTANCE return `{}`.
  - It reads the trial support `last`, which is the admission state, through the same `covers_outputs` and
    `covers_judged_content` that `_qualifies` and the item term (`items.py:826`, `:1190`) call.
  - No answer-side filter was added: `answer` is unchanged.
  - The pre-C trial history stays readable: it answers and discharges nothing.
  - Running C in every round has no other admission effect I could find:
    - Salvage rounds carry only never-lost records, and a PASS REVIEW is never never-lost.
    - A C refusal is blocking, so a request carrying a coverless PASS is rejected as a whole. Its never-lost records
      are salvaged, as for any step-6 refusal. That is why the P3 test ends the reviewer task in a second request.
    - When C fires, `offer_review_codes` is skipped for that record, which changes only which codes are listed.
    - An empty derived `W` (F-W2) is covered vacuously, so A3's empty-part review is admitted.
  - The code is registered in `REASONS` and is not in `MERIT_CODES`.
- **N9 (tests, confirmed).**
  - The two former `expectedFailure` cells now complete. The re-review is bound to the named `REVALIDATE` and
    admitted through signed Admission. `REVIEW(X)` reads DISCHARGED, and the integrating request is ACCEPTed. P2
    asserts both routes and that both end together.
  - The three new `expectedFailure` cells cite SD-243 and the Manual §10.2 amendment in their names, message and
    module docstring. Their premises are ordinary tests: answer kept, OPEN, item OPEN, no REVALIDATE or REREVIEW, no
    READY REVIEW.
  - Changed expected values cite SD-244, SD-241 or row 1 in the test. The fixture changes in
    `l3c`/`l3d`/`l8e`/`l9d_pem_foreign`/`step8d` add the content minimum or the selector's new inputs. No assertion
    value is relaxed, and explicit deficient bases (`basis=[]`) stay deficient.
  - `l3d.verdict(basis=None)` derives a fixture minimum from candidate and integrated history, independently of
    `judged_content`.
  - Exception: the N2 deletion.

## Executed evidence

Interpreter `/tmp/claude-1000/ssds-runtime-20261115/bin/python`, run from the clone's `orchestrator/` with
`PYTHONPATH=src`. I checked `/proc/loadavg` before each heavy run: the 1-minute load stayed between 5 and 8, so I used
2 jobs. No mutant ran alongside the full suite.

- `git diff --check 5ce7068e..2e3fb27a`: clean. `grep -rn review_x_gl orchestrator/src`: no import.
- Full SSDS suite at `2e3fb27a`, through the prescribed helper with `SSDS_JOBS=2`: **205 modules, 205 OK, 0 FAIL** (05:46-06:36). The helper
  reports per-module exit status only, not test counts; the implementer's driver reports 4051 tests, 3 expected
  failures and 10 skips, which I did not recount. My probe module was added after the module list was taken, so it is
  not among the 205. Output: `review/full-2e3fb27a.txt`.
- A4 probe: `review/probe_a4_rebase.py` gives OK (`.out`).
- B1 probe: `review/test_probe_review_blocked_sibling.py` FAILs on its oracle assertion (`.out`). It ran in my clone
  only and is not part of the candidate.
- Model: `review_x_gl.evaluate` on the B1 state and its controls (`review/model_blocked_sibling.out`).
- Mutants (`review/run_mutants.py`, logs and `results.json` under `review/mutants/`). Each runs in a fresh
  `git clone --local` with `os.environ` inherited and only `PYTHONPATH=src` added, one at a time. The 1-minute load
  was about 6.7.

  | # | Mutant | Tests | Result |
  |---|---|---|---|
  | M1 | no-op | P1 completion; superseded-blocked predecessor | SURVIVED (2 OK) |
  | M2 | reported `revoked_not_loss`: REVOKED dropped from loss | `RevokedAlone.test_a_route_remains` | KILLED (no REVALIDATE: unpack of 0 routes) |
  | M3 | reported `superseded_suppresses`: superseded kept in `passing` | `PendingPart.test_superseded_blocked_predecessor_never_suppresses` | KILLED (no route for R2) |
  | M4 | reviewer's: revert to head-state supersession (`self.s.superseded`) | the 4 PendingPart/PendingItem successor tests | KILLED (4 of 4, no route for R2) |
  | M5 | reviewer's: `items.py:826` review term delta-only (ignores retained W) | 5 modules, 43 tests | **SURVIVED** (N2) |

  All kills are semantic: the required route is absent. None comes from an import, syntax or environment failure.

## Not examined

- The full lifecycle of every member through `serve` for each human-held route.
- `PROVISIONAL`-inside-override discharge at item level.
- B1's human-unbound-sibling and PROVISIONAL variants (same code path, not run).
- N5's frame-X TASK_RESULT brief (not probed).
- The retained-unit rebase sub-case in N1.
- The protocol suite and `run_models.py --seeds` (not re-run; the implementer reports both PASS).
- The 10 inherited opt-in skips.
- Bundle hash verification.
- Real ledger, operator check SD-234, production activation.
- D1/D2 validity, which nothing here relies on.

## Required answers

1. **Material findings:** B1, a D4 blocker. N1 settles A4: no flip, the premise is inverted, no test. N2 to N5 are
   test, scope and consumer gaps. No SERIOUS CHALLENGE. No scientific findings: the candidate is orchestration
   software with no scientific results.
2. **Realized results or gate evidence:** software test and probe evidence only. No scientific realized results and
   no gate evidence.
   - Null envelope, examined: the production diff (5 files); the 11 changed test files; the derivation owners of `W`,
     coverage, rebase mapping, frames, supersession, the brief and the selector; the Admission trial and salvage loop;
     one full suite; two probes; the model oracle; 5 mutant executions (51 test runs).
   - Null envelope, not examined: as listed under Not examined.
3. **Variants:** no analysis, pipeline, model or parameter variants of scientific work.
   - Software variants, 5 mutants: one no-op, two re-runs of reported mutants, and two mutants of my own (reverting
     the candidate-frame supersession fix; a delta-only item-term consumer). They were chosen by boundary risk before
     the results were seen, and none was selected afterwards.
   - The B1 probe had one version and the A4 probe one version. No delegates, no resumed work. The data are synthetic
     scratch ledgers; no held-out data exist.

## Verdict

**NO-PASS** on B1. Everything else conforms: rows 3 and 1 as built, and row 2 (a) apart from B1.
