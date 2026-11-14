# Claude L8i implementation recheck — 90ea528d

Both repairs close within the stated bounds. I found no blockers and no material regression from these edits. This was a static read only: I ran no tests, as the no-shell constraint required.

## SC-1: `/2` context on a `/1` ledger: closed (bounded)

**Repair at its owner** (`orchestrator/src/ssds/admission/evidence.py:65-75`):
- When the evaluated system is `ssds-rules/1` and the recorded system is `ssds-rules/2`, the code sets `found = None` before `on_minus` runs, so the result is `SCHEMA_UNSUPPORTED`.
- The extra `REF_EXECUTION` check now fires only when the evaluated system is `/2` and the recorded one is `/1` (line 74), so it no longer applies to this case.
- That restores the pre-L8i code: back then, `context_available` accepted only `/1`, so `on_minus` returned None.

**Other combinations are unchanged:**
- `/2` evaluated with `/2` recorded, and `/1` with `/1`, behave as before.
- A recorded unknown system still gets `SCHEMA_UNSUPPORTED`, through `context_available`.
- `/2` evaluated with `/1` recorded still gets `REF_EXECUTION`.

**Test:** `test_the_activated_context_is_still_unsupported_on_the_historical_system` (`test_phase_f_step9d_i.py:135-137`) asserts exactly `("SCHEMA_UNSUPPORTED",)`.

**Remaining limits:**
- The repair is in Admission only. The standalone `on_minus` and `context_available` (`realization.py:114-132`) still accept a `/2` context on any ledger. `Assessments.execution_current` (`assessment.py:838`) checks the context only on `/2` ledgers.
  - This is still unreachable: every REALIZATION goes through Admission first. That is the same reasoning as the prior verdict, now relied on deliberately.
- The evaluated system is `s.h.ruleset(k)`, the ruleset in force where the run started, not at the admission head. It would only matter if an adoption changed the system partway through a ledger, and no writer can produce that.

## SC-2: unknown ruleset identity: closed (bounded)

**Repair at its owner** (`orchestrator/src/ssds/derivation/history.py:139-146`):
- `_fold` works out the ruleset that applies after each entry before it changes any state. If that system is not `/1` or `/2`, it raises `Undecidable`.
- The constructor (lines 123-128) records the position and stops the fold there. `_folded` then raises for every position from that one onward. Earlier positions keep their values, and the entry's own head, structure, mode, records and objects are never added.

**Cases checked:**
- **Unknown genesis:** the check fails at position 0, so nothing is derived.
- **Later adoption:** the check fails at the adoption's position; everything before it is kept.
- **Readers bypassing the fold:** every reader of `["system"]` goes through `History.ruleset`. That covers Admission evidence, the engine, authenticate (`engine.py:1274` passes `s.h.ruleset`), frames, support, the brief, enactment, legacy release, judgment, reports, render and execution. So all of them stop at an unsupported position. `_ruleset_at` builds only the checkpoint key, and `checkpoint()` calls `_folded` before using it.
- **Checkpoints:**
  - `_resume` refuses any body whose ruleset table holds an unsupported system (lines 267-268).
  - An honest checkpoint taken before an unknown adoption resumes, and the fold then stops at the adoption.
  - An honest checkpoint at or after the adoption cannot be produced, because `checkpoint()` raises.

**Tests:** `test_unknown_system_withholds_the_unknown_prefix_only` (`test_gate_lift_l8i_modes.py:64-80`) covers an unknown genesis, and an unknown adoption at position 1 both with and without a checkpoint at 0. Position 0 is still readable in both cases.

**Remaining limits:**
1. `_resume` checks the system names in the body's table, but not that each position's ruleset matches the one recomputed from the chain. A hand-edited checkpoint could swap in known systems and recompute the digest, and it would load.
   - This is the same weakness as the other body tables (the structure and mode tables can be forged the same way). The digest only catches accidental corruption (`CheckpointInvalid` docstring), so it is not new.
   - Cheap hardening: compare each `_rulesets[k]` with `_ruleset_at(chain, k)`.
   - No test covers `_resume` refusing an unsupported table entry.
2. "Withhold" depends on callers treating `Undecidable` as the existing R100 stop. I did not trace how Admission's engine handles a head it cannot decide.
3. As stated, there is no adoption writer, and the schema still accepts any token (`schema.py:513`). The closure is on the reader side only, which is what was asked.

## Regression check (these edits only)

- The fold now reads the adoption from `entry.lifecycle` for any entry kind, where it used to read only `body["lifecycle"]` under `LIFECYCLE`. These are equivalent: the schema forbids a lifecycle section on ADMISSION and ABSORPTION entries (`schema.py:883-886`), and `_ruleset_at` already read it this way.
- The ruleset stored at an adoption's position is still the adopted one. The next entry still folds under it.
- Mode inheritance in the ADMISSION branch still keys on the ruleset in force before the entry (line 163).
- The only change in observable behaviour is the intended one: a `/2`-context realization on `/1` now gets only `SCHEMA_UNSUPPORTED`, where it used to get `REF_EXECUTION`.
