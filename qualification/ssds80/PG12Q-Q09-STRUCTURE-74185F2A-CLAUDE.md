(Saved by the coordinator from the subagent's final message; content as reported.)

## Verdict: reachable, built and discriminating

Blocker B2 is answered with a real-owner construction (the first of the check's three repair options). A history exists, through signed real Admission with no fabricated entries, in which the only thing refusing j is the structure clause:
- j is a passing ACCEPTANCE in the carrier's own enactment;
- it names exactly the triple that the integrating frame Y = X integrates;
- its basis is current in D_n[X] (`current` = 2);
- its `structure_delta` differs from Y's.

I built it, and M4 is killed. Each half of M4 is killed separately, by a different new test. No product code changed and I launched no agents.

**Commit:** 74185f2a on `claude/pg12q-build`, parent d4dc9c8f, in my clone `/tmp/claude-1000/-home-samjin-agent-skills-scientific-software-development-system/b40e5782-cd76-4a02-a1d4-96922b498644/scratchpad/pg12q-q09`. Author is hjin98 with the required trailer; the only file changed is the test module. The bundle `/home/samjin/agent-skills/scientific-software-development-system/scratch-l9-2026-11-20/l9g-account/claude-pg12q-build.bundle` was re-created right after the commit (range 594cb7db..claude/pg12q-build, verified, head 74185f2a). Nothing was committed to the main repository, nothing pushed, no network, no real ledger.

### The route the builder's argument missed: a rebase onto an older admitted head
- **The builder's argument holds for the integrating frame.**
  - Y is X or X'_{B_n}, rebased onto the current head (`engine.integration_frame` / `integration_target`).
  - Δ_Σ (`Frame.structure_delta`) is a function of (B, C, A) alone.
  - By merge3's per-key rule, a rebase changes it only when the new base already holds one of C's own declaration changes, identically.
  - At B_n that means the manifest bytes moved after B. The reserved leaf `ssds.manifest` (Manual §2, line 306) is one of X's own changed units, so `items._end_at` records I1 end "3 own-unit move" and `engine.pending_codes` refuses with OBLIGATION_PREDICATE_UNMET.
- **Probe of that route** (`probe_q09_current_head.py` / `.log`): the outcome is REJECT {ENACTMENT_CUTOVER, OBLIGATION_PREDICATE_UNMET}. The clause is evaluated there but does not decide the outcome.
- **But j's own frame can be a declared rebase X'_{B'} with B' any admitted head.** `engine._rebase_frame_code` requires only that B' is in the set of all heads from position 0 to n, plus C' = icommit(X, B') and A' = A; catalogue §8.3 step 2 says the same.
- **The built history:**
  - Z, an ordinary admitted change, sets `design`'s scope from `path` to `file`, moving the head from H0 to H1.
  - X (base H1) restores `path`, writes `design.md` and adds a manifest comment, so Δ_Σ(X) = {(design, scope)}.
  - The Dispatcher's real rerun writer (`IntegrationCommitWriter`) writes icommit(X, H0), the merge branch.
  - j declares frame X'_{H0}, where Δ_Σ = {}.
  - The head never moves the manifest after X's result, so X stays pending and Y = X on the unmoved branch.
- **The other cuts hold and are evaluated before the structure clause:**
  - Different enactments, including a re-iteration as a new task, are cut by the enactment clause.
  - There is one TASK_RESULT per task (`legality`: OBLIGATION_RESULT_DUPLICATE).
  - A resubmitted identical transformation has the same id, so the same Δ_Σ.
  - Adopting rebases are refused SCHEMA_UNSUPPORTED.
  - So within an enactment, Δ_Σ can differ only between X and its rebases.
- **A forward variant also exists by the same arithmetic:** B' is an intermediate head holding the change, reverted byte-exactly before X's result. I did not build it.

### Locators
Both tests are in `orchestrator/tests/ssds/test_gate_lift_l9g_group7.py`, class Prospective:
- **`test_structure_clause_older_head_rebase_at_admission`** (line 413). This is the `_prospective_candidate` half, on a cutover of LEGACY s1 to NATIVE.
  - Premises: the same enactment, triple and currency as above; Δ_Σ(j's frame) = {}; Y's Δ_Σ is the design-scope literal.
  - Assertions: `one().missing == (3,)`; `prospectively_accepted` is False; REJECT {ENACTMENT_CUTOVER}; mode, tenure and ref are unchanged; `acceptances` is [].
  - Positive controls: j is the sole witness in its own frame D_n[X']; then j2 in frame X makes `missing` empty, the change integrates, j2 binds, j does not, and `acceptances` is [j2].
- **`test_structure_clause_native_continuation_binds_once`** (line 492). This is the `binds_tenure` half, on a /4 NATIVE s1 whose tenure restarts only through X's scope widening (`native_continuation` is True).
  - The same older-head rebase, with Δ_Σ(X) = {s1.scope, design.scope} and Δ_Σ(X') = {s1.scope}.
  - j and j2 name one triple; after integration j2 binds, j does not, and `acceptances` is [j2].
- **Q09's existing docstring** now points to these two cells.

### Mutants
These ran serially, each in its own orchestrator/ copy inheriting os.environ, at committed state 74185f2a, on `Prospective` (4 tests):

| Mutant | Result | Killed by |
|---|---|---|
| M4-0 (no-op) | OK | — |
| M4 (both halves) | killed, 3 failures | both new tests |
| M4a (`binds_tenure` half only) | killed | native-continuation test only |
| M4b (`_prospective_candidate` half only) | killed | older-head test only (structure_only and own_acceptance steps) |

The old Q07 and Q09 cells survive every mutant, as the check found.

### Can each half be reached separately?
- **Yes for both**, but `binds_tenure`'s clause decides the outcome only where no enactment proof filters.
- For a promotion, restoration or cutover on /2 to /4, `enactment_preflight`'s proof chooses its witnesses through `_prospective_candidate`. That shadows the clause, which is why M4a survives the cutover cell.
- It decides in /4 native continuation (built). By the code it should also decide on /1, which is outside the mode-inheritance systems; I did not build that.

### Evidence
All under `/home/samjin/agent-skills/scientific-software-development-system/scratch-l9-2026-11-20/l9g-account/pg12q-evidence/q09/`:
- `run_m4_mutants.py`: the mutant runner.
- `m4_mutants_prospective_at_74185f2a.log`: the run of record.
- `m4_mutants_prospective_preliminary.log`: an earlier run. A docstring-only edit landed while it was going; the results are identical.
- `probe_q09_current_head.py` and `probe_q09_current_head.log`.

## Required answers
1. **Material findings:**
   - Check B2 resolved by construction: the clause is reachable and now discriminated in both halves.
   - The builder's argument in F-Q09-MECHANISM is correct only for the integrating frame's side.
   - Observation, owner the L4b / catalogue §8.3 step 2 rebase-frame owner: Admission admits rebase frames onto any admitted head, including an ancestor of B. That is what makes the structure clause non-redundant. Whether such backward rebases are intended is that owner's call; I claim no defect.
   - The `binds_tenure` half is shadowed by the preflight proof for promotions, restorations and cutovers (noted above).
   - No SERIOUS CHALLENGE.
2. **Realized results / gate evidence: yes.** These are engineering qualification tests and mutation evidence on signed scratch fixtures, not scientific results.
   - Examined: the two new cells, the old Prospective cells, four mutants and one current-head probe.
   - Not examined: the rest of group7 and the other four modules under M4 (the checker's survival result is assumed), the full suite, /1, the forward-revert variant, real ledgers, and the shadow-boundary record (not run).
3. **Variants: yes, construction variants only, no model or analysis variants.**
   - Count: 3 probes, all on scratch fixtures with no held-out data. All three worked on the first attempt, and none was dropped.
     - the older-head cutover probe (kept as the first test);
     - the native-continuation probe (kept as the second test);
     - the current-head probe (kept as evidence).
   - Selection: realize an equal triple with a different Δ_Σ at the real owners, without changing any expected owner value.
   - Data: the 7bi `fixture()`, with s1 LEGACY or NATIVE.
   - Lineage: d4dc9c8f to 74185f2a.
   - The two mutant runs are reruns of the same set.
