(Verbatim record, saved by the Claude subagent recording gate-lift plan revision 221: independent same-family bounded check of the end 9 lifecycle model. Candidate: `f37f7d8b` PASS. Author: Claude family (Anthropic; Opus 5.5 subagent). The body below, trailing blank lines aside, is unchanged from `scratch-l9-2026-11-20/round-220/check-model-end9-claude.md`, retained scratch that is not committed; its file names and relative links refer to that folder.)

## Bounded check 3: the end 9 lifecycle model (`claude/end9` @ `f37f7d8b`). SSDP 7.2.1, `software-design` Review

**Verdict: PASS.** Codex's B1 is closed. There is no SERIOUS CHALLENGE and no new blocker; two minor non-blocking notes are under items 1 and 3.

### (1) The model represents end 9 faithfully, at the existing abstract boundary
- **Boundary.** The new parts are abstract: two state fields (`support`, `own_moved`), the events `support_fails` and `support_restored`, and five `tie_*` events. No production code was copied.
- **Matches revision 18 and `PendingReading._end_at`:**
  - end 9's route is `ITERATE`, with no obligations about `X`;
  - it latches: a later restore revives nothing;
  - it is not read under a live freeze;
  - at the lift the ends are read at that head in order (3, then 9), and a freeze that cannot lift is end 3a;
  - a support failure at a conflict head gives no end 9 (code: `reason is None`);
  - ties use the proposed order 3, 5, 8, 4, then 9, so the R39 acceptance tie keeps `COORDINATE`.
- **Not weaker.**
  - The new oracle line counts a pending `X` whose support fails while a frame exists as stranded. It rests on Manual §5.10 (b) and §8.3 step 7 (no review can support that integration).
  - That line is needed for `no_end9` to show as a strand: SC-F-REBASE-REVIEW-1's silent strand leaves only a gated `INTEGRATE(X)` wait, which the generic oracle accepts.
  - The case `a_support_failure_ends_X…` refutes `no_end9` independently of that line.
- **Minor note (non-blocking).** The model has no event for an own-unit change reverted under a freeze. In the code, such a revert before the lift gives no end 3, because the lift compares the head with `tree(B)`. The model holds `own_moved` and records end 3. Within the model's event space they agree.

### (2) The wrong readings are genuinely discriminated
`run_models.py` on my fresh clone `/tmp/claude-1000/rechk3-end9`:
- **Result:** exit 0, final line `OK`. The l4m line reads `48 cases (1 proposed, 0 provisional, the rest settled); misses (settled, proposed, provisional) 0; refuted readings not reproduced 0`.
- **The models tests:** `test_gate_lift_l8e.TheDesignModels` and `test_gate_lift_l8g.TheDesignModels` pass, 2 OK.

My own model mutants, each in its own copy under `/tmp/claude-1000/rechk3-end9-mut/`, with a no-op first. None duplicates an existing reading.

| Mutant | Change | Result |
|---|---|---|
| m0 | no-op | OK |
| mA | the lift does not read end 9 | FAILED, 3 misses |
| mB | at the lift, end 9 read before the held own-unit move | FAILED, 1 miss |
| mC | the new strand-oracle line removed | FAILED, 1 refuted reading not reproduced (`no_end9`) |
| mD | latch dropped in every reading | FAILED, 1 miss |
| mE | the old own-unit-under-freeze behaviour restored (ends `X` at once) | FAILED, 1 miss |

### (3) The own-unit-under-freeze change models the build faithfully and hides nothing
- **Faithful.** `_end_at` reads end 3 only in the `elif` after the freeze branch, so never under a live freeze. `own_unit_moved` compares the head with `tree(B)`, so it is read at the lift. The model now matches that. Before this change the model ended `X` at end 3 at once, which did not match the code.
- **Not hiding a gap.** The gap is real: I1's end 3 text does not state the exception. But revision 18 now names it explicitly as an open point for the design owner, and both my first recheck and the repair report flagged it.
- **No existing case changes meaning.**
  - No existing case contains `own_unit` after `freeze` (I searched the case files). That includes `a_freeze_waits_on_its_adjudication`, `a_freeze_that_cannot_lift_ends_X` and the review-adverse-under-freeze case.
  - The depth-8 strand sweeps now explore states with a held move, and still find no strands.
  - Every refuted reading is still reproduced (`freeze_ready` included).
  - `mE` shows the new freeze case pins the change.

### (4) The restored Models bullet is true
- I1 again carries revision 17's "the lifecycle model owed at detailing (§7) gains the end".
- Its "met by `lifecycle_l4.py` with `cases_gl_l4m.py`, run by `run_models.py`" is borne out: the run passes, and its listed events, checks and wrong readings match the code and cases.
- Revision 18's history entry records the deletion and its repair.

### Not disturbed
- `git diff 500994d0 f37f7d8b -- orchestrator/src` is empty, so production code is unchanged.
- The clone is clean.
- No commits, no push, no network. No real ledger was used and nothing under `~/.ssds` was touched. One job at a time, load about 2.5.

### Not examined
- The full suite, case (b) of F5, and the merged candidate `26e9ed8c` itself. I checked `claude/end9` at `f37f7d8b` as handed.

### Answers
1. **Material findings:** none new. Two notes: the end-3-under-freeze exception is now disclosed for the design owner, and the model cannot represent a revert under a freeze (a minor abstraction limit). I launched no agents; I used `run_models.py`, unittest and the mutants.
2. **Realized results or gate evidence:** none. This was design-model and software Review only.
3. **More than one variant:** no analysis, model or parameter variants. The mutants m0 and mA to mE are falsification controls on the model.
