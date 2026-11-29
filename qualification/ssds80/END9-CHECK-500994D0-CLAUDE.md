(Verbatim record, saved by the Claude subagent recording gate-lift plan revision 221: independent same-family implementation check of the end 9 build. Candidate: `500994d0` NO-PASS (B1, B2). Author: Claude family (Anthropic; Opus 5.5 subagent). The body below, trailing blank lines aside, is unchanged from `scratch-l9-2026-11-20/round-220/check-end9-claude.md`, retained scratch that is not committed; its file names and relative links refer to that folder.)

## Independent implementation check: I1 end 9, "judged content moved" (`claude/end9` @ `500994d0`, base `7209d753`). SSDP 7.2.1, `software-design` Review

**Verdict: NO-PASS.** The reason is two design-owed tests that were never built (B1, B2). The code that was built is correct for every member I examined.

### SERIOUS CHALLENGE
None. Design revision 17 places end 9 after ends 3, 3a and 5 and says nothing about where it falls against ends 8 and 4. That gap is not too weak to build from: the proposal's wording, "end 9 names only a move the earlier ends do not", supports reading end 9 last. Probe P5 also shows that reading last is the only order that keeps the governed routes (see N1).

### Blockers
- **B1: the `CONTRACT` candidate member was not built.**
  - **Location:** `items.py:334-336`, with `_extra_end` called at `items.py:422` inside `_iteration_end`.
  - **Required:** the design (I1 "Build owed", Tests) owes "a pending `CONTRACT` candidate whose plan bytes the head carves into a unit of another kind ends at end 9 ..., and a one-request principal integration is unchanged".
  - **Observed:** no such test. There is also no `ssds-rules/4` `CONTRACT` fixture anywhere under `tests/ssds` (I searched), so on `/4` the path is real only by inheritance, and nothing shows it can be reached.
  - **Why it matters:** under the build's order, `ContractCandidate._extra_end` is read before end 9 at the same head. Its "4 result stale" and "4 review lost" plausibly fire on the same carve. If so, the recorded end is a 4, not the end 9 the design's test expects. `X` still ends at the same position and `CONTRACT` is `READY` again, but which end is recorded, and whether end 9 can ever fire here, is unknown.
  - **Earliest owner:** D4 (the test, with a `/4` principal fixture). The design owner or stakeholder must also confirm the I12 proposal; until then the behaviour ships unconfirmed, by inheritance.
- **B2: the F5 member was not built.**
  - **Required:** the design owes "the retained same-prose enactment member (the check's F5 ...) is a case". F5 is material in `SC-F-REBASE-REVIEW-1-CHECK-594CB7DB-CLAUDE.md`: it strands the same way, so end 9 is meant to close it.
  - **Observed:** not built. The author calls the member "too underspecified".
  - **Earliest owner:** D3, to specify the member (or to drop it with a reason), then D4.

### Notes
- **N1. Precedence.** I ran a synthetic same-head tie (P5, mocking `_iteration_end` at the carve position). It shows the order is load-bearing:
  - Built order (9 last): `4 adverse prospective acceptance`, route `COORDINATE:acceptance:<rid>`.
  - End 9 before end 4: `9 judged content moved`, route `re-dispatch`.
  - Iteration accounting is the same either way (iterations 1 of budget 3; no enactment is added).
  - Against end 8 the order changes only the label: both route to `re-dispatch` and neither keys a decision.
  - Natural ties look rare. Keyed end-4 triggers are record entries, and end 9 first holds only at a head move, at a `/4` cutover or when a freeze lifts. I did not build a natural tie.
  - My mutant **ma** (end 9 after 3/3a/5 but before 8 and 4) **survives** the new module, so nothing pins this order.
  - Recommendation: have the design state the order explicitly, and add a unit-level pin like P5. The order is still a proposal, not a stakeholder decision.
- **N2. Freeze wait (C19).** End 9 is read only when `reason is None`, which is correct: there is no frame under a freeze. My mutant **mb** (end 9 also read under a freeze) **survives**, because no test combines a freeze with a carve. This is a gap in test coverage, not a defect.
- **N3. The extra `STALE_RETAINED` on the racing request is correct.**
  - Both codes come from one validation: `pending_codes` gives `OBLIGATION_PREDICATE_UNMET`, and `review_codes` (`engine.py:2602-2603`) gives `STALE_RETAINED` from the same support check at the head.
  - `OBLIGATION_PREDICATE_UNMET` is a wait code, so the refusal is non-merit. Nothing sets `refused` and end 2 does not fire.
  - `X` is already ended by end 9, so this is not a different refusal path.
- **N4. Design-text residue** (the status and §10 edits are otherwise true and limited to the build):
  - I1 still says the reach is "for the owner to confirm", and §10 still says "unless the owner narrows", although SD-274 has now decided it.
  - The "Build owed ... (it is not authorized by this revision)" wording is left as it was.
  - The status line cites stakeholder record item 146, which is only on `claude/round-220` (`d6af2586`), not on this branch. This matters for merge order.
  - The gate-lift plan still names `/17`. The author disclosed this.
- **N5. Head adding files to composite `s1`** (P2-P4: a new file; a new file with a same-kind D3 subject; a new file with an `EVIDENCE_RECORD` subject). Each records `3 own-unit move`, because `s1` is one of `X`'s own units. That behaviour existed before this build; end 9 is not involved.

### What the handoff asked
- **Latch.** Probe P1 ran fail (pos 9), then pass (pos 12, support check true), then fail (pos 15). The end stayed `(9 judged content moved, 9)` cold and warm, from a checkpoint at every position from `x`'s admission minus 1 to the head. Nothing revived and nothing re-fired. The route is `re-dispatch`, and no `REVIEW(X)` or `REVALIDATE` about `X` is derived.
- **Reach (P2a).** The input really is bytes `X` never wrote, not a proxy:
  - `pkg/b.py` is published by `pre` before `X`'s base, and `X` writes only `pkg/a.py`;
  - `own_unit_moved` is empty, and the test asserts that `s1` is in `W` of `id(X)`;
  - the test asserts that `k2` owns those bytes only in `M_k(X)`.
  - The paired same-kind anchored control integrates, so the failure comes from the guard's kind check, not from the anchor lines.
  - Same-kind controls (split, carve, deleted bytes) and the passing B3/B4 members do not end `X`.
- **Effects.** No integration is attempted (`integrated` and `refused` unset), `REVIEW(X)` and `REVALIDATE` about `X` are gone, and the route is `re-dispatch`, consistent with Manual §8.3 step 7 and catalogue §10.4. The budget-spent branch is generic and was not exercised for end 9.
- **Frozen `/1` to `/3`.** End 9 is gated on `CUTOVER_RULESET`, no ruleset resources changed, and `FrozenSystems` passes.
- **`/18` cache.** Older versions, `/17` included, are refused. P1's warm checkpoints agree with cold derivation at every position.

### Executed evidence
All runs on the read-only clone `/tmp/claude-1000/chk-end9`, one job at a time, load 3.5 to 5.8.
- New module `test_phase_g_judged_content_moved`: 20 tests OK.
- `test_phase_g_judged_content_one_structure`: 19 OK. `test_sd264_ordinary_deltas`: 11 OK. `test_phase_g_7biv_replay`: 5 OK. `test_phase_g_7biii_replay`: 6 OK. `test_gate_lift_l7b`: 63 OK.
- Probes P1-P5 in a separate copy (`/tmp/claude-1000/chk-end9-probe/orchestrator/tests/ssds/test_zz_probe_end9.py`, diagnostic only). P1 needed a second run, using a fresh id for the re-carve.
- Mutants under `/tmp/claude-1000/chk-end9-mut/{m0,ma,mb}`, run serially against the new module: m0 (no-op) OK; **ma survives**; **mb survives**.
- I did not re-run the author's m1-m5 or the 588-test regression; I relied on the author's report for those.

### Not examined
- The full suite.
- A natural (non-mocked) same-head tie.
- End 9 firing at a `/3` to `/4` ruleset cutover (expected by reading only).
- Any `/4` `CONTRACT` execution.
- F5.
- Performance (the support check runs per position per pending candidate).
- Partitioned items.
- The lifecycle model, which is owed at detailing.
- Real ledgers.

### Answers
1. **Material findings:** B1 and B2, plus N1 (precedence is load-bearing but pinned by no test; ma survives) and N2 (mb survives). I launched no agents; the tools I used were unittest, the mocks and the mutants.
2. **Realized results or gate evidence:** none. This was software-only Review on signed scratch fixtures; no real ledger was touched and `~/.ssds` is untouched.
3. **More than one variant:** no analysis, model or parameter variants. Three code mutants (m0, ma, mb) and five probes were falsification checks of the code, not result variants.
