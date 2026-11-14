# Claude L8i implementation review — eb105630

**PASS.** The repair does what it should, and I found no blocking problems.

**What changed:** the diff adds one guard to the execution-basis check, `Assessments.execution_current` (`orchestrator/src/ssds/derivation/assessment.py:838`). When the evaluated state's ruleset is `ssds-rules/2` and `context_available(basis, analyzer_set)` is false, the check returns F. It runs after the existing type check and before any terms are re-resolved. This is the only place the ordinary support basis goes through: `Support.sat` for an execution entry (`support.py:246-248`) calls `Support.execution` (`support.py:314-327`), which calls `execution_current`.

**The three things you asked about:**
1. **An unsupported context fails.** On a `/2` state, a basis whose recorded system is `ssds-rules/9` now gets F, so it can't reach T just because its bytes match. This agrees with standalone on-minus (`realization.py:122-128`), which gives None (no assertion) for the same basis, because both use the same `context_available` (`realization.py:114-119`).
2. **Supported old contexts still work.** `context_available` accepts both `SYSTEM_RULESET` and `L8I_RULESET`. The test at `test_gate_lift_l8i_execution.py:35-40` uses the real signed `/2` fixture and checks all three cases: `/1` gives T, `/2` gives T, `/9` gives on-minus None and support F.
3. **Old `/1` histories keep their old behaviour.** The guard only applies when the evaluated system is `L8I_RULESET`, so `/1` histories skip it entirely. The system is read from the ledger (`self.s.h.ruleset(self.s.n)`), not from install version, flags or checkpoint format. That matches what draft line 29 asks for: pin the system at the evaluated state and dispatch on the supported recorded context.

**Minor notes, none blocking:**
- No new test runs an unsupported context on a `/1` ledger to show the old result is unchanged. I'm relying on the code path, since the guard can't fire there.
- On `/2`, an analyzer missing from the host now also makes the check fail, because `context_available` checks analyzers as well as the system. That is stricter than before, but it matches on-minus and draft line 29, so I read it as intended.
- For a frame, `self.s.n` is the frame's base position, which matches the draft's "A frame uses the ruleset at its base evaluation position."

I only read files in the minimal archive: the diff, draft lines 20-39, and the relevant parts of `assessment.py`, `realization.py`, `support.py` and the test file. I didn't run the tests.
