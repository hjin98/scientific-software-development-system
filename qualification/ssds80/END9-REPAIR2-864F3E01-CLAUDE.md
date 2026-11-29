(Verbatim record, saved by the Claude subagent recording gate-lift plan revision 221: author report: end 9 repair round 2 (the F5 member's case (a)). Candidate: `claude/end9` commits `b190d154`, `864f3e01` above `e8f63f57`. Author: Claude family (Anthropic; Opus 5.5 subagent). The body below, trailing blank lines aside, is unchanged from `scratch-l9-2026-11-20/round-220/CLAUDE-REPAIR-END9-2.md`, retained scratch that is not committed; its file names and relative links refer to that folder.)

## Repair round 2 of the end 9 build: case (a) of F5 is specified and its tests kill both mutants; case (b) is still owed

The F5 member's case (a) is now stated in design revision 18 and tested. Its tests kill the end-dropping mutant and an F5-specific mutant. No production code changed, and none was needed. `DERIVATION_VERSION` stays at `/18`. There is no SERIOUS CHALLENGE.

### Commits
On `claude/end9` in `/tmp/claude-1000/end9-r1`, after `e8f63f57`. Not pushed; same author and trailer as before.
- **`b190d154`:** design revision 18, amended in place.
- **`864f3e01`:** the case (a) tests.

### What the design amendment says
- **Case (a):** a second plan `plan.aaa` holds an item with the same id, prose and fixed fields as `plan.work.item`, so the two share a work key (Manual §13.4). Its write scope is also the same.
  - `X` writes `pkg/a.py`, is reviewed and stays pending.
  - The copy's enactment `Y` writes `design.md`, which is in `X`'s scope but outside `Δ(X)`, and integrates at `k`.
  - **End 9 at `k`:** `W` grows from `{s1}` to `{design, s1}`, which is the Manual §5.10 (b) reading ("in any part, plan or partition").
  - **End 3 at `k`:** where `Y` writes inside `Δ(X)` instead.
- **Case (b), the whole item's candidate across a `PARTITION`:** kept owed and unestablished. The reason given: it looks possible by reading, has not been built, and the end the partition itself gives that candidate is not stated.
- **§10:** a new same-key churn disclosure beside the reach disclosure. Every same-key integration in an overlapping scope ends a pending `X`: end 3 inside `Δ(X)`, otherwise end 9.
- **Residue fixed:**
  - I1's "Closes" line now reads "F5 (revision 18: the member's case (a), built; its case (b) owed)".
  - The precedence text now says ends 1, 2 and 6 are not read per head, and that end 7's order against end 9 will be stated when A12 lands.
  - The mutant list gains "`W` restricted to `X`'s own plan"; the status line and revision 18's history entry are updated.

### Tests
The new class `SameKeyEnactment` in `orchestrator/tests/ssds/test_phase_g_judged_content_moved.py` ports the recheck's `F5Copy` probe and adds assertions:
- **Case (a):** both work keys are equal, and the copy plan's acceptance alone ends nothing. The test also asserts the two `W` sets and that `own_unit_moved` is empty. It checks `("9 judged content moved", k, None)` cold, and warm from checkpoints at `k - 1` (before `Y`'s integration) and at `k`. It also checks warm from a checkpoint taken before the copy plan's acceptance. `REVIEW(X)` stops and the route is `re-dispatch`.
- **Control:** `Y` writing `pkg/sub/u.py` records `("3 own-unit move", k, None)`, while end 9's condition also holds at that head.

Results, one job at a time:

| Run | Result |
|---|---|
| `SameKeyEnactment` | 2 OK |
| Full module | 28 OK (250 s) |
| `tests.ssds.test_fitness` | 35 OK |

### Mutants
Each ran serially in its own copy under `/tmp/claude-1000/end9-r2-mut/`, against `SameKeyEnactment`:

| Mutant | Result |
|---|---|
| m0, no-op | OK |
| m1, end 9 dropped | killed: case (a) fails cold and at both checkpoints (`None != ('9 judged content moved', 10, None)`). The end-3 control still passes, as it should. |
| mw, `W`'s same-key integrations restricted to `X`'s own plan (in `judgment.py`) | killed: case (a)'s `W` assertion fails |

### Not done
- Case (b), as owed.
- The full suite and real ledgers.

### Answers
1. **Material findings:** none beyond the recheck's. Case (a) behaves exactly as the probe showed. I launched no agents.
2. **Realized results or gate evidence:** none. This was software-only work on scratch fixtures; `~/.ssds` is untouched.
3. **More than one variant:** no analysis, model or parameter variants. The mutants m0, m1 and mw are falsification controls on code.
