(Verbatim record, saved by the Claude subagent recording gate-lift plan revision 221: author report: end 9 repair round 3 (the lifecycle model gains end 9; Codex review B1). Candidate: `claude/end9` commits `c3da4db7`, `f37f7d8b` above `864f3e01`. Author: Claude family (Anthropic; Opus 5.5 subagent). The body below, trailing blank lines aside, is unchanged from `scratch-l9-2026-11-20/round-220/CLAUDE-REPAIR-END9-3.md`, retained scratch that is not committed; its file names and relative links refer to that folder.)

## Repair round 3: the lifecycle model obligation (Codex review B1) is restored and met

The deleted "Models" bullet is back in design revision 18, and `lifecycle_l4.py` now models end 9. `run_models.py` exits 0, and the existing cases' results are unchanged. No production code changed, and `DERIVATION_VERSION` stays at `/18`. There is no SERIOUS CHALLENGE.

The deletion was mine: round 2's replacement of the F5 paragraph swept up that bullet by accident.

### Commits
On `claude/end9` in `/tmp/claude-1000/end9-r1`, after `864f3e01`; not pushed.
- **`c3da4db7`:** design revision 18.
  - The I1 "Models" bullet is restored and stated as met by `lifecycle_l4.py` with `cases_gl_l4m.py`, run by `run_models.py`.
  - The bullet lists the new events, what the model checks and the wrong readings it reproduces.
  - The status line and the revision 18 history entry cite the review's B1.
- **`f37f7d8b`:** the model and its cases.

### What the model gained
All of it sits at the model's existing abstract boundary, with no production code copied.
- **New events:**
  - `support_fails`: the judged content moved at an admitted head, with no own-unit move.
  - `support_restored`: a later head restores the content.
  - `tie_own_unit`, `tie_out_of_scope`, `tie_key_retired`, `tie_adverse_acceptance`, `tie_adverse_review`: one head where end 3's, 5's, 8's or 4's condition holds together with end 9's.
- **New state fields:** `support` and `own_moved`.
- **End 9:** it takes route `ITERATE`, leaves no obligations about `X` (so no `REVIEW(X)`), and latches.
- **Freeze:** end 9 is not read under a live freeze. At the lift the ends are read in order: end 3 if an own unit also moved, otherwise end 9 where support still fails. A freeze that cannot lift is end 3a.
- **Precedence:** the proposed order is 3, 5, 8, 4, then 9, so R39's `COORDINATE` route survives a tie.
- **Oracle:** a pending `X` whose support fails while a frame exists now counts as stranded.

### One behaviour change in the model, for you to know about
An `own_unit` event under a live freeze used to end `X` at end 3 at once. It is now held and read at the lift, which is how `PendingReading._end_at` behaves (it reads end 3 only where a frame exists). No existing case changed result. I1's end 3 text does not state this exception (the recheck also observed it). Revision 18 names it as an open point for the design owner.

### Model result
- **Before:** `S5 cases_gl_l4m: 43 cases; misses (settled, proposed, provisional) 0; refuted readings not reproduced 0`.
- **After:** `S5 cases_gl_l4m: 48 cases (1 proposed, 0 provisional, the rest settled); misses (settled, proposed, provisional) 0; refuted readings not reproduced 0`, final line `OK`, exit 0.
- **With `--seeds`:** `seeds: OK`, `OK`, exit 0.
- **Rest of the log:** identical to before apart from the l4m line.
- **Five new cases:**
  - support failure ends `X` at end 9;
  - end 9 is a latch;
  - end 9 is not read under a freeze and is read at the lift;
  - end 9 is read last at a head (the one "proposed" case, since the order is a proposal);
  - no strands to depth 8 with the new events under the refuted precedence and freeze readings.
- **Existing strands case:** gains the `no_end9` reading.

### Wrong readings, each reproduced as a failure

| Reading | What it gives |
|---|---|
| `no_end9` | 70 stranded states at depth 8. A support failure leaves `X` pending with `REVIEW(X)` ready, or, after a passing review, with only `INTEGRATE(X)` waiting (the silent strand, SC-F-REBASE-REVIEW-1). |
| `end9_state` | A later head restoring the content revives `X`. |
| `end9_under_freeze` (the build check's `mb`) | End 9 fires under the freeze; the lift and revoke paths then cannot occur. |
| `end9_before_8` (the build check's `ma`) | The ties with 8 and with both end-4 events record 9; the acceptance tie's route turns `COORDINATE` into `ITERATE`. |
| `end9_first` | Every tie records 9. |

### Tests
- `tests.ssds.test_gate_lift_l8e.TheDesignModels` and `tests.ssds.test_gate_lift_l8g.TheDesignModels` (both run `run_models.py` in its own process): 2 OK.
- No other module changed in this round.

### Answers
1. **Material findings:** the model deletion was my round-2 error, now repaired. I1's end 3 text does not state the freeze exception that both the build and the model follow. I launched no agents.
2. **Realized results or gate evidence:** design-model evidence only, no realized scientific results; `~/.ssds` is untouched.
3. **More than one variant:** no analysis, model or parameter variants were selected. The five refuted readings are falsification controls.
