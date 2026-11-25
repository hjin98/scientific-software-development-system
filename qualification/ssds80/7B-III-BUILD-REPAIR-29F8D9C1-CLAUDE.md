# Claude repair of Phase G 7b-iii after Codex Sol's NO-PASS (review of cf56e0a6), governing SSDP 7.2.1

(Saved by the coordinator from the repairing subagent's final message; content as reported.)

## Serious Challenges and decision state

**No new SERIOUS CHALLENGE.** B1 is a D4 defect at a shared owner, repaired. Nothing in the owners excludes the case:
Manual §7.6 has no promotion-only restriction; §19.4 calls for "acceptance of a residual subject (a new scope)"; iii-R5
says the residual native S needs its own new-triple acceptance under ordinary native rules; the register's §7.6 ACCEPT
and the S5 `counts_for_tenure` model agree.

Inherited open state unchanged: SC-L9T1-1's G4 part, SC-G2, SC-7BI-S23-PLAN-WRITE-1/Q10, SC-GP-R1 with C75/Q11 and
C76/Q12. **The two D1/D2 gate-bound positives remain blocking, not accepted.** Whether SD-257's route extends to 7b-iii
is the stakeholder's question (Q15).

Decisions for the coordinator and reviewer:
1. **B1's reach is wider than rollback.** The repaired predicate covers every /4 native subject keeping its mode while
   its scope or kind changes, not only rollback residuals: an ordinary /4 native re-declaration with a frame acceptance
   now binds (before the repair it never did). Deliberate: §7.6 has no rollback-specific condition, so a rollback-only
   special case would not be owner-backed. /2 and /3 unchanged.
2. **Inherited 7b-ii defect, found, not fixed.** A human-signed integrating request for someone else's pending native
   unit-entry carrier makes `Admission.admit` raise `Undecidable` from its trial instead of rejecting with AUTH_ENVELOPE
   (probe `exploration/explore_7bii_human.py`: "unsupported native unit integration at position 6: ENACTMENT_MISSING").
   Nothing appended (no leak), but Admission throws. Owner 7b-ii-R8 (trial suppression in `engine.validate`). Only the
   7b-iii exit case is fixed; the 7b-i subject-cutover analogue was not probed. Route to the 7b-ii owner.
3. **Newly declared subjects still never bind.** On /2-/4 a frame acceptance of a brand-new (not promoted or restored)
   subject still does not bind because of L8i's filter; unchanged; a separate question for the binding owner.

## Commits on `claude/7b-iii-repair`

| Commit | Content |
|---|---|
| `9e6e0091` | merge of cf56e0a6 onto 6ab050c2, no conflicts; tree equals the reviewer's trial tree `0e9a85d8` |
| `be43c141` | B1 and cache `/12` |
| `96e89904` | B2, B3 and the human-path trial guard |
| `29f8d9c1` | guard gated to /4 (final) |

Bundle `7b-iii-build/claude-7b-iii-repair.bundle` (range `6ab050c2..claude/7b-iii-repair`, verified). `git diff --check
6ab050c2..HEAD` clean. No main-repository commit, push, network or real ledger. Manual, catalogue, register, workplans,
models, PEM, protocol source and release state untouched.

## Repairs

**B1 (`derivation/support.py:binds_tenure`).** On /4 (CUTOVER_RULESET) an `ACCEPTANCE` record skips L8i's
`enactment_preflight` promotion-proof filter when `native_continuation(frame, subject)` holds: the subject is an
effective subject in the held and the proposed structure, its held mode is NATIVE with the same full proposed mode, and
`frame.starts_tenure(subject)` is false (not promoted, restored, cut over or a native unit-cutover destination). Every
other kind (including a framed LEGACY_ACCEPTANCE of T) and every other subject keeps the filter; /2 and /3 keep the
frozen rule (7a-R1, SD-229). Cache `ssds-derivation/11` → `/12`; literal tests in `test_gate_lift_l7b`,
`test_phase_g_7biii_replay`, `test_phase_g_7biii_compatibility` reject /9-/11 keys. Tests: the reviewer's probe adopted
as `Atomic.test_t18_residual_frame_acceptance_binds_the_tenure_k_starts` (ACC(S) = [j]; S's old acceptance stays out;
a framed LEGACY_ACCEPTANCE of T's enlarged triple admitted but unbound; a fresh post-integration import counts).
`ResidualBindingScope`: a /4 promotion witness without its parent acceptance or release basis does not bind, the proved
one does; whole-subject cutover subject and native unit-cutover destination are not continuations; the same native
re-declaration with a frame acceptance stays unbound on /2 and /3 and binds on /4. T18 docstring corrected.

**B2.** The ordinary companion reads the per-record surface (`decision == "REJECT"`, `reasons == ()`,
`refused[gate] == ("SCHEMA_UNSUPPORTED",)`) and keeps: gate not admitted or in state, `gates` unmet, integration
rejected OBLIGATION_PREDICATE_UNMET integrating nothing, head, membership and tenures unchanged. Added pre-gate: the
residual frame acceptance is current in the frame and S is a native continuation. Positives stay `expectedFailure`
(unwrapped both fail at the gate-admission assertion); their oracle now also asserts ACC(S) = [the frame acceptance
`gated.exit_carrier` records], T's old import excluded, the fresh import counted. Fixture stores it as `self.residual`.

**B3** (each its own test in `test_phase_g_7biii_unit.py`):

| Row | Result at the real owner |
|---|---|
| T12 | task issued and journaled, result never admitted: ENACTMENT_FRAME, nothing appended |
| T13 | X rebases cleanly in both drift variants. New member w under p: move, effect and origin clauses of `rollback._identity` differ; u's extent grows: only the effect clause differs. Both: approval REF_TARGET (merit), nothing moves; STALE_RETAINED co-occurs (old REVIEW does not carry over). An endpoint's own scope edit cannot be isolated: STRUCT_MERGE_CONFLICT (no frame, §7.4) |
| T15 | a loss after p_c withholds the approval (base F) and the review (the earlier boundary). After a fresh post-loss review: ENACTMENT_MISSING only, non-merit, unmet `enactment`, X pending, nothing moves. A second approval is refused ENACTMENT_FRAME, so the wait can be permanent for X (no liveness) |
| T16 | principal one-request path: STRUCT_MODE_MIXED at `integration_codes(one_request=True)` (as 7b-ii T17 reads it). Human-signed request for another's carrier: AUTH_ENVELOPE, exit never reaches the trial. Before the fix the trial folded the unapproved exit and History raised `Undecidable` out of `admit`. Fix in `engine.validate`: a /4 exit `unit_rollback_codes` refuses is dropped from the trial |
| T22 | real `ready`/`issuable`/`brief_for`/`issue`: residual S's ACCEPT task governed NATIVE, gets a brief and issued envelope; no native obligation names s4, p or u; u routes to LEGACY s4; a fresh import counts |

## Evidence (`7b-iii-build/repair-evidence/`)

| Check | Result | Path |
|---|---|---|
| B1 affected regression at be43c141 (80 modules) | 79 OK, 1 FAIL (the B2 companion, fixed next) | `b1-affected/` |
| B2/B3 affected at 96e89904 (41) | 41 OK | `b23-affected/` |
| Full suite at 96e89904 | 239 OK, 1 FAIL (`test_phase_f_step4e`) | `full-suite-96e89904.txt`, `step4e-rerun-1.log` |
| Full suite at final 29f8d9c1 | **240/240 OK, 0 failed** (expectedFailure cells count OK); max sampled load 4.37 | `full-suite-29f8d9c1.txt`, `full-suite-final-*` |
| 3 mutants, serial, separate copies | 3/3 killed by assertion; the `starts_tenure` clause only by a predicate-level assertion | `mutants/` |
| 18 retained receipts replayed | 0 differences vs /11 and baseline; old keys /4-/8 refused and rebuilt; warm = cold | `replay/retained-29f8d9c1.json` |
| 2 fresh 7b-iii stage fixtures | 0 differences | `replay/new-stage-29f8d9c1.json` |
| Reviewer probe | FAIL before, OK after | `probe/` |

The step4e failure: the new guard read exits on /1 engine-wiring mocked frames; gated to /4, step4e and T16 rerun OK
before the final full run.

## Deviations and not done

B2 and B3 in one commit (affected regression once). Some runs overlapped the background regression (one ~8 s test at load
17.5; briefly a 3rd test job beside a 2-job regression). Not done: the 7b-ii fix (decision 2); endpoint-declaration
REF_TARGET (only the merge-conflict boundary); protocol/package/Core/model runs (none changed); gate producer; 7b-iv.

## Three required answers

1. **Material findings:** B1-B3 repaired; engineering findings: the human-path trial crash (fixed for 7b-iii, inherited
   and open in 7b-ii); T15's loss also withholds the review and the approval cannot be re-recorded (permanent wait);
   T13's endpoint drift is cut off earlier by a merge conflict; B1 covers ordinary /4 native re-declarations; newly
   declared subjects still never bind. No scientific findings; no agents launched.
2. **Realized results / gate evidence:** synthetic engineering results only; no gate evidence (cells blocking).
   Examined: repaired owners, T12/T13/T15/T16/T18/T22 at real owners, affected and full regressions, 3 mutants, 20
   replayed receipts. Not examined: real ledgers and production; G4/recovery; D1/D2 passing-gate consumers;
   endpoint-declaration drift; 7b-i/7b-ii human-path analogues beyond the one 7b-ii probe; new-subject binding; 7b-iv
   composition. Materiality: whether an omission could change binding/ACC, rollback permission, refusal/merit, trial
   suppression or cache currency.
3. **Variants:** B1 predicate, two candidates (first exempted any continuing subject in any mode; after exploration
   showed a framed LEGACY_ACCEPTANCE of T would then bind, restricted to native `ACCEPTANCE` with held NATIVE mode;
   selected by conformity to R5/T18). Trial guard, two candidates (ungated broke /1 step4e mocks in the full suite;
   gated to /4 after seeing that). Test fixes after results: `f.ref()` → head in two fixtures; REF_DUPLICATE fresh
   review fixed with a distinct `recorded_at`. 7 exploration scripts under `exploration/` (not product). 3 mutants.
   Synthetic disposable signed fixtures only, no held-out data. Lineage cf56e0a6 merged onto 6ab050c2, then be43c141 →
   96e89904 → 29f8d9c1.
