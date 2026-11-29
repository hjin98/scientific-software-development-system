(Verbatim record, saved by the Claude subagent recording gate-lift plan revision 221: author report: 7b-i-R13 built (S-39 to S-41, SD-260, SD-273). Candidate: `claude/7b-i-r13` commits `636848a7` to `3a7cbb33` above `7209d753`. Author: Claude family (Anthropic; Opus 5.5 subagent). The body below, trailing blank lines aside, is unchanged from `scratch-l9-2026-11-20/round-220/CLAUDE-BUILD-7BI-R13.md`, retained scratch that is not committed; its file names and relative links refer to that folder.)

## 7b-i-R13 build report (Claude subagent, governing SSDP 7.2.1, software-implementation)

**No SERIOUS CHALLENGE and no blocker.** Batch 14's rows S-39 to S-41 (option B per SD-273) can be built as written on `ssds-rules/4`. Everything below is in clone `/tmp/claude-1000/7bi-r13`, branch `claude/7b-i-r13`, based on `7209d753`. Nothing is pushed. I made no edits to the main repository, `~/.ssds`, `PROTOCOL-RELEASE-STATE.yaml`, the Manual, the catalogue, the register, the plan or any `scratch-*` path. I launched no agents.

### Commits (author hjin98, Claude trailer on each)
- `636848a7` S-39 (SD-260): one shared write-scope predicate for a plan's own cutover mode
- `c3bca287` S-40 (SD-273, C77 B): a plan's ACCEPT only in its own cutover frame; with no acceptors list no one is designated (F1b)
- `147c56ed` cache bumped to `ssds-derivation/18`, with its pins
- `297fa072` acceptance rows T29-T43
- `3a7cbb33` T42 addition that kills mutant m8

### Files changed (all under `/tmp/claude-1000/7bi-r13/orchestrator/`)
- **Source:**
  - `src/ssds/derivation/writescope.py`: new `cutover_authorized(frame)`; `outside_scope` now excuses its units.
  - `src/ssds/derivation/__init__.py`: exports it.
  - `src/ssds/admission/engine.py`: the `integration_codes` plan-unit term reads the same predicate.
  - `src/ssds/derivation/support.py`: in `qualified`, on `/4`, a plan-domain `ACCEPTANCE` does not qualify when `[domains.plan] acceptors` is absent.
  - `src/ssds/derivation/workflow.py`: `_plan_cutover_frame`, `_plan_cutover_accept`, `_plan_acceptor_holder`.
  - `src/ssds/derivation/cutover.py`: new `CutoverConditions.undesignated` field and a condition-3 diagnostic; the `staged_integrations` docstring now describes S-39.
  - `src/ssds/derivation/history.py`: `DERIVATION_VERSION = "ssds-derivation/18"`.
- **Tests:**
  - New: `tests/ssds/_plan_cutover_fixture.py`, `tests/ssds/test_phase_g_7bi_plan_cutover.py`.
  - Changed: `test_phase_g_7bi_integration.py` (T29 and T30 replace the `expectedFailure` and the refusal premise), `test_phase_g_7bii_plan_pending.py` (T43), `_cutover4_integration_fixture.py` (docstring), `test_phase_g_7bi_build_scope.py` (docstring).
  - `/17` → `/18` pins: `test_sd264_ordinary_deltas.py`, `test_phase_g_7biv_replay.py` (also adds `/17` to its list of stale versions), `test_phase_g_7biii_replay.py`, `test_gate_lift_l7b.py`.
- **Not changed:** `workplans/active/SSDS-8.0-G2-GATE-LIFT-PLAN.md` still names `/17`. Plan edits were outside my scope.

### Rows and what realizes them
- **S-39 / F-CE:** `cutover_authorized` is E(Y). It returns nothing unless the system is `/4` and the subject is a `PLAN` subject in both structures. The record must be in `frame.cutovers`: admitted, of the frame's own enactment, that enactment not yet integrated, target `NATIVE`. A unit qualifies only if it leaves the write set when that record's mode effect is withheld.
  - Every reader goes through it: `outside_scope` (hence conformance's BOUNDARY template, the candidate end `5 out of scope` and the Dispatcher precheck through conformance) and `integration_codes`. No reader keeps a second copy.
  - `frame.write_set` is unchanged.
- **S-40 (B):**
  - An `ACCEPT(plan)` is derived only when `s.frame` is set and the plan is in `frame.cutovers`. No gate or revising review is derived for it.
  - Holder is `HUMAN`, or `REVIEWER` if the list names a non-human `class:`.
  - With the acceptors key absent on `/4`, no plan `ACCEPTANCE` qualifies, so condition 3 waits and the conditions name that reason.
- **S-41:** T43 in `test_phase_g_7bii_plan_pending.py`. The premise test is kept.
- **Row-to-test map** (in `test_phase_g_7bi_plan_cutover` unless noted):

| Row | Test |
|---|---|
| T29 = P1 | `test_t29_plan_mode_only_cutover_integrates` (integration module) |
| T30 = F-CE | `test_t30_f_ce_…` (integration module) |
| T31 = N1 | `test_t31_n1_*`, with and without the record |
| T32 = N2 | `renamed_from`, a semantic declaration, a scope term |
| T33 = N3 | added part, removed part, moved-in unit |
| N4 | `test_n4_kind_change_refused_at_the_record` |
| P2, P3, P5 | `test_p2_*`, `test_p3_*`, `test_p5_*` |
| T34 = N5, P4 | N5 content; N5 synthetic mode effect; P4 all-or-none |
| T35 = N6, N7 | D4 record only; refused records (`AUTH_ACTOR`, `REF_TARGET`, `ENACTMENT_FRAME`); another enactment's record (plus a synthetic guard) |
| T36 = N8, P6, N9 | fenced e2 content, declaration and membership writes; P6 control with no new record; overtaken |
| T37 = N10 | `/1`, `/2`, `/3` record refusal, write refusal and cold/warm replay; synthetic `/4`-key guard |
| T38 = N11 | `ENACTMENT_CUTOVER` only, a non-merit wait, no iteration spent |
| T39 = N12-N14 | N14 test; N12 at the predicate; existing D3 empty-scope, nested-plan and build-scope tests unchanged |
| T40 | every-prefix parity with cold and warm checkpoints; `integration_effect` validates; a pre-repair REJECT stays recorded |
| T42 | in the frame only after the record; native-genesis plan owes none; absent list waits; undesignated human; agent class gets `REVIEWER`; SD-254 exclusion |
| T43 | 7b-ii F2 cell as an ordinary refusal |

- Each negative asserts the exact `integration_codes` set, then real Admission: REJECT, mode, tenure and ref unchanged, `integrates` None.

### Rows I had to interpret
1. **Condition 4 ("only the mode differs")** is implemented as: the unit leaves the write set when the record's mode effect is withheld. The composite `plan.work` can be in E while one of its parts is refused (N1: the Objective). The row reads per entry, and the refused part still refuses the integration.
2. **Admission's exact set** is integration codes plus `OBLIGATION_PREDICATE_UNMET` (§10.4 trial), the same set the old premise test pinned.
3. **Moved-in unit (N3):** after the record, the frame owner also returns `STRUCT_MODE_MIXED`. That set is pinned exactly.
4. **N8 exactness:** e2's review is refused (`REVIEW_BASIS_MINIMUM`), and the row makes no claim about e2's review. So each actual write is shown to add exactly {AUTH_WRITE_SCOPE, CONFORMANCE_FAILED} to the P6 control's set, which is {OBLIGATION_PREDICATE_UNMET}.
5. **Absent list:** `ACCEPT(plan)` is still derived (holder `HUMAN`) and stays open. The wait reason appears in `CutoverConditions.diagnostics`.
6. **F1b closure is keyed on `/4` only.** `/1`-`/3` stay frozen under SD-229.
7. **Synthetic guards:** these rows' inputs cannot occur in a real frame, because a mode effect arises only from an acting record. So the tests inject a mode-only write-set entry, and each says it does:
   - N5's second plan with a mode effect and no record of its own;
   - N7's other enactment's record;
   - N8's old record beside a fresh mode effect;
   - the N10 `/4` key, tested by patching the ruleset system.
8. **Fixtures:**
   - P3 needs a carrier that changes bytes; an unchanged-tree carrier integrates as X itself on the empty branch.
   - N8 needs one too, because an equal commit leaves nothing to fence. The changed-bytes fixture is `D4Beside`.

### Mutants (T41)
Each mutant ran in its own `orchestrator/` copy, serially, no-op first. Test set: the plan-cutover module, plan_pending, T29, T30, the D3 empty-scope test and the nested-plan test (36 tests).

| Mutant | Result | Killed by |
|---|---|---|
| m0 no-op | OK | — |
| m1 drop the mode from W | 15 failures | T29, T30, P2/P3/P5, N12, and others |
| m2 exempt every plan unit | 9 failures | T31-T34 |
| m3 ignore acting/enactment | 2 failures | T35 another-enactment, T36 P6 (both synthetic guards only) |
| m4 ignore the system | 1 failure | T37 synthetic guard only |
| m5 match by transformation id | 2 failures | P3, N9 (real inputs) |
| m6 exception at `integration_codes` only | 15 failures, 1 error | T29, T30, and others |
| m7 absent list qualifies (extra) | 1 failure | T42 absent list |
| m8 ACCEPT(plan) in every native state (extra) | survived the first pass, killed after `3a7cbb33` | T42 native-genesis test |
| m9 holder always HUMAN (extra) | 1 failure | T42 agent class |

### Tests run (one job at a time, interpreter `/tmp/claude-1000/ssds-runtime-20261115/bin/python`)
- **Regression:** every `test_phase_g_7*` module plus `test_sd264_ordinary_deltas`, `test_gate_lift_l7b`, `test_fitness` (F11 included), `test_b12_gate_salvage`, `test_phase_f_step4c`, `test_phase_g_judged_content_one_structure` and `test_gate_producer_slice1_trajectories`.
  - Result: `Ran 618 tests in 4538.9s — FAILED (failures=1, expected failures=11)`.
  - The one failure was my own T29 assertion that parts have a mode. Under M3 they have none, so a part reads UNGOVERNED. The assertion now checks the governing subject. Rerun of T29 and T30: `Ran 2, OK`.
- **After the fix:** the m0 copy (identical to the final tree) ran the 36-test set OK. ConditionThree with the new test: OK.
- **Not run:** the full suite (the coordinator runs it), and anything after the last commit beyond the runs above.

### Not done
- Manual, catalogue, register and GL text, including the GL plan's `/17` mention (another agent owns these).
- 7b-iii's PLAN rollback label (see finding 1).
- A full-suite run.

### Answers
1. **Material findings:**
   - (a) **Plan rollback becomes reachable.** Once a plan has been cut over, the existing 7b-iii owner admits a whole-plan rollback record. The T42 SD-254 test does this: `plan.work` goes back to LEGACY at a new tenure. 7b-iii's "PLAN rollback pending" cell rested on there being no enacted plan cutover, so its owner should revisit the label. I did not decide it.
   - (b) **F1b closes at Admission, not only in derivation.** `authorize.py` reads `Support.qualified`, so on `/4` an undesignated or no-list plan `ACCEPTANCE` is refused `AUTH_ACTOR`; it is not merely left uncounted.
   - (c) **Disclosed pre-repair REJECT limitation:** I found no retained `/4` history in the clone (no committed ledger data naming `ssds-rules/4`); suite histories are rebuilt on each run. The T40 diagnostic shows a pre-repair REJECT, produced by withholding the predicate, stays recorded and replays the same cold and warm. That is not a proof of complete replay equivalence. I did not search the user's scratch directories or real ledgers (out of bounds), so that is a coverage limit, not an absence. Nothing found reopens the `/5` question.
2. **Realized results:** no scientific results. The work produced software qualification evidence: tests, mutant runs and probes on synthetic signed `/4` fixtures. Null envelope:
   - Examined: the plan-cutover write-scope, conformance, candidate-end, precheck, condition-3 and replay owners.
   - Not examined: the full suite, real ledgers, Manual and catalogue text, and Codex's diagnostic bundle.
3. **Variants:** one implementation; the mutants are falsification probes, not alternatives. Test cases changed after I saw results, all in this session:
   - the scope-term case moved from the item part to the Objective after a `STALE_BASIS` review refusal;
   - N8 exactness became the differential above after `REVIEW_BASIS_MINIMUM`;
   - P3 moved to a changed-bytes carrier;
   - expected sets were corrected for the plan's second item part;
   - a wrong-source input changed after `SCHEMA_RECORD`;
   - T29's part-mode assertion was fixed;
   - one test was added to kill m8.

   None of these changed production code.
