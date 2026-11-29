(Verbatim record, saved by the Claude subagent recording gate-lift plan revision 221: author report: I1 end 9 "judged content moved" built on `ssds-rules/4` (SD-268 (b), SD-274). Candidate: `claude/end9` commits `76c09c8b`, `55f67eaa`, `500994d0` above `7209d753`. Author: Claude family (Anthropic; Opus 5.5 subagent). The body below, trailing blank lines aside, is unchanged from `scratch-l9-2026-11-20/round-220/CLAUDE-BUILD-END9.md`, retained scratch that is not committed; its file names and relative links refer to that folder.)

## End 9 build report (SSDP 7.2.1, `software-implementation`, Claude subagent)

**No SERIOUS CHALLENGE and no blocker.** Design revision 17, with SD-274 deciding the reach, could be built as written. Three points needed interpretation; they are listed below.

### Commits
On `claude/end9` in `/tmp/claude-1000/end9`, from `7209d753`. Not pushed. Author is hjin98 with the noreply address, and each commit has the Co-Authored-By trailer.
- `76c09c8b`: I1 end 9 and its tests.
- `55f67eaa`: `DERIVATION_VERSION` set to `ssds-derivation/18`, with the pin tests updated.
- `500994d0`: the design's status text and §10 only.

### Files changed
- `orchestrator/src/ssds/derivation/items.py`: `PendingReading._end_at` now calls a new `_judged_content_moved`. The `candidate_end` docstring now lists end 9 among the latches.
- `orchestrator/src/ssds/derivation/history.py`: the version is `/18`, with a comment line saying why.
- New test module: `orchestrator/tests/ssds/test_phase_g_judged_content_moved.py` (20 tests).
- `orchestrator/tests/ssds/test_phase_g_judged_content_one_structure.py`: two guard tests and the module docstring.
- Pin tests: `test_sd264_ordinary_deltas.py`, `test_phase_g_7biv_replay.py` (`/17` is also added to its list of refused versions), `test_phase_g_7biii_replay.py` and `test_gate_lift_l7b.py`.
- `workplans/active/SSDS-8.0-G2-INTEGRATION-DESIGN.md`.

### Design clauses and what realizes them
- **I1 end 9:**
  - The end fires when the system in force at `k` is `ssds-rules/4` and `not self.d.j.same_work_content(X, k)`. It returns `("9 judged content moved", k, None)` and is read only where `frame.no_frame is None`.
  - The check has one owner, SD-268 (a)'s function, and nothing is duplicated.
  - It is a latch through `candidate_end`'s first-position scan.
  - Tests: `Guard` (a file carve, an anchor carve (B1), deleted bytes carved into another kind, and the same-kind control) and `Latch`.
- **SD-274 reach (P2a):** `Reach` has three tests:
  - an anchor-scoped carve over `pkg/b.py`, composite bytes `X` never wrote, whose new owner exists only in `M_k(X)`, not in `tree(C)`;
  - a file-scoped carve over the same bytes;
  - a same-kind anchor control, which integrates.
  The two carve tests check the end cold, and warm from checkpoints at `k-1` and at `k`.
- **Effects of the end** (every `assert_ended`): `X` is not pending, `REVIEW(X)` and every `REVALIDATE` about `X` are gone, the route is `re-dispatch`, and no integration was attempted (`refused` and `integrated` are unset). `pending_before` first checks that `REVIEW(X)` was derived beforehand, so this check discriminates.
- **I6 bounded waits on `/4`:** no new Admission or Dispatcher code, as the design says. A racing integrating request is refused with `OBLIGATION_PREDICATE_UNMET` (beside the merit code `STALE_RETAINED`), and `due` shows `pending`. Tested by `assert_race_refused`.
- **B3 and B4:**
  - The passing members, reused from the SD-268 (a) module, do not end `X`.
  - New failing members do end it: an inserted section plus a carve of judged heading `H1` into an `EVIDENCE_RECORD` subject, and a reorder plus the same carve.
- **Harmless relabels:** a same-kind split and a same-kind carve do not end `X` and then integrate. V2 to V4 still integrate in the SD-268 (a) module. That requires `due` to have nothing unmet, so `X` is still pending there.
- **Latch:**
  - a later head that removes the carve revives nothing, and the test checks that support holds at the head;
  - a later head where support still fails does not move the end's position;
  - the next iteration, based on the moved head, stays pending;
  - an own-unit move records end 3, not end 9.
- **Frozen `/1` to `/3`:** a file carve on each system leaves support false, `due` showing `review`, `X` pending and no end. `/4` on the same fixture is the paired control.
- **Inspector or render surface:** none. The design names none for ends, and nothing reads `candidate_end` outside `items.py`.
- **Cache:** `/18`, with every literal `/17` pin updated.
- **Design text:**
  - The header status and revision 17's "Status" bullet now cite the build.
  - §10's "End 9 until it was built" says the residual is retired on `/4` and stands on `/1` to `/3`. A `/4` sub-bullet was added.
  - Nothing else changed. The "Build owed" heading at line 230 does not say "not built", so it was left as is.

### Points I interpreted
1. **Precedence.** The design says "after ends 3 and 5", and its proposal says "Where end 3, 3a or 5 holds at the same head, that end is recorded". I read end 9 **last** at each `k`: after 3a, 3, 5, 8 and end 4 (including a `CONTRACT` candidate's added ends). The wording does not order 9 against 8 or 4. Reading it last means end 9 never pre-empts the decision-keyed end-4 routes (an adverse prospective acceptance, a spent revalidation budget), even on a same-head tie. This is still a proposal for the owner.
2. **`CONTRACT` candidates.** `ContractCandidate` inherits end 9 by construction, as the design states, but no test covers that path. The design marks it as a proposal for the owner to confirm, and it is still only a proposal.
3. **Racing request.** The refusal reasons are `("OBLIGATION_PREDICATE_UNMET", "STALE_RETAINED")`. The design names only the first. I asserted that it is present, not that it is the only reason.

### Mutants
Each ran serially in its own copy under `/tmp/claude-1000/end9-mut/`, against the new module.

| Mutant | Result |
|---|---|
| m0, no-op | OK |
| m1, end dropped | killed, 25 failures |
| m2, read at the head only (not latched) | killed, 8 (the latch tests and the race tests) |
| m3, read on `/1` to `/3` | killed, 3 (`test_frozen_systems_have_no_end_9`) |
| m4, end 9 read before ends 3, 5, 8 and 4 | killed, 1 (`test_own_unit_move_is_end_3_not_9`) |
| m5, guard reach narrowed to paths the work wrote (SD-274's reading B, in `judgment.py`) | killed, 2 (both `Reach` carve tests) |

### Tests run
- Before the change: the SD-268 (a) module had 2 failures, which were expected (the guard refusals now also carry `OBLIGATION_PREDICATE_UNMET`) and were then updated.
- New module plus SD-268 (a) module, final: **39 tests, OK**.
- Regression, one serial job: `test_fitness`, `test_gate_lift_l7b`, and all 37 test modules that use `/4` or cutover fixtures, including the pin and compatibility modules. **588 tests in 5260 s, OK (21 expected failures).**
- Load stayed at or below about 4.5.

### Not done
- **Full suite:** not run, because the coordinator owns it. Modules outside `/4` were not run; end 9 is gated to `/4`.
- **`CONTRACT` candidate test:** the fixture would be heavy and the design marks this as a proposal.
- **Retained same-prose enactment member (F5):** too underspecified to build ("not yet probed").
- **Lifecycle model** (owed at detailing): not done.
- **Merge:** another branch also bumps to `/18`, and the coordinator resolves that merge.
- **`workplans/active/SSDS-8.0-G2-GATE-LIFT-PLAN.md`:** it still names `ssds-derivation/17`. It is out of my scope and was not edited.

### Answers
1. **Material findings:** none beyond the interpretations above. No agents or tools were launched.
2. **Realized results or gate evidence:** none. No scientific results were produced, run or reviewed, and no gate evidence was prepared. Only signed scratch fixtures were used, and no real ledger.
3. **Variants:** no analysis, model or parameter variants were evaluated. The software mutants listed above are code-test falsification probes, not result variants.
