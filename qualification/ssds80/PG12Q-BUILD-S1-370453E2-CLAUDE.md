(Saved by the coordinator from the building subagent's final message; content as reported.)

# PG12-Q step 2, slice 1: build report (Claude-family D4 builder, governing SSDP 7.2.1)

Branch `claude/pg12q-build` is in my own clone at `/tmp/claude-1000/-home-samjin-agent-skills-scientific-software-development-system/b40e5782-cd76-4a02-a1d4-96922b498644/scratchpad/pg12q`. It starts at `594cb7db` and has two commits:
- `cf1e41f6`: the Step A tightening.
- `370453e2`: the new module.

Both commits are authored by hjin98 with the Claude trailer. They are bundled at `/home/samjin/agent-skills/scientific-software-development-system/scratch-l9-2026-11-20/l9g-account/claude-pg12q-build.bundle` (range `594cb7db..claude/pg12q-build`, head `370453e2`, sha256 `3555d43b…0a`; it verifies).

Boundaries kept:
- Nothing changed under `orchestrator/src/`: the src tree is `bff77a6a` at both ends.
- No commit to the main repository, no push, no network, no real ledger.
- The only file I wrote outside the clone is the bundle plus the evidence directory `scratch-l9-2026-11-20/l9g-account/pg12q-evidence/`.

## Serious Challenges and findings (first)

**No SERIOUS CHALLENGE.** No test in the slice fails. There are no finding cells and no new `expectedFailure`. Findings:

1. **F-Q02-CONSTRUCTION. The Account's literal Q02 Step B cannot be built as written.** Owner: the L9g.2Q detail owner (Account §5.2).
   - §5.2 has the foreign commit change line 1 of `a.py` and the candidate change line 2, all inside one unit (`s1`, `pkg/`).
   - At real Admission the foreign change moves one of X's own units, so the item ends before any merge (I1 end 3, `Frame.own_unit_moved`).
   - Observed: REJECT `{OBLIGATION_PREDICATE_UNMET, STALE_RETAINED}`, candidate end `"3 own-unit move"`, nothing integrated. The merge itself would have been clean (`X\nY\n`).
   - This is correct product behaviour and an error in the test's construction. I fixed it on the test side: Q02 is built on two top-level units over separate heading spans of `lines.md`, and that version passes (ACCEPT, published file `# One\nX\n# Two\nY\n`).
   - The literal construction is kept as a clearly labelled companion that pins the behaviour observed today: `FrameMerge::test_disjoint_lines_in_one_unit_end_by_own_unit_move`.
   - The same constraint holds for any both-sides merge at Admission. Two sides can merge one file only if their hunks lie in different units with no common ancestor unit.

2. **F-Q09-MECHANISM. Q09 does not test the structure-delta filter; the refusal comes from a triple mismatch.** Owner: the Q09 detail owner; a limit to note, not a defect.
   - Q09 passes as specified: REJECT `{ENACTMENT_CUTOVER}`, condition 3 alone missing, no bind, `acceptances("s1") == []`.
   - But the rejection comes through j's target triple (s1's `scope_id` and `rev` under S2). Y's declaration delta equals X's (asserted in the test).
   - The code's "same structure" test is a comparison of declaration deltas (`_prospective_candidate`, `binds_tenure`). As far as I can see, a clean rebase of the same enactment cannot change that delta without the head also moving the manifest unit, which ends X.
   - So Q09 cannot tell apart a mutant that drops the delta comparison. I did not run that mutant.

3. **O-Q09-STUCK. Possible stuck pending carrier; an observation I did not decide.** Owner: integration design I1 ends, together with the review minimum of SD-244 (G2 revision 11 row 3).
   - My first Q09 construction had a carrier that changes s1's bytes (`pkg/a.py`). An ordinary admitted change then rescoped s1.
   - X stays pending (no end) with `due.unmet ('review','enactment')`, and no passing review can make it integrable:
     - keeping the original review gives REJECT `{ENACTMENT_CUTOVER, STALE_RETAINED}`;
     - a renewed review at the current frame's revisions is refused `REVIEW_BASIS_MINIMUM`;
     - a review citing both the old and the current revisions is refused `REF_REVISION`.
   - An adverse review probably ends the iteration (I1 end 4), but I did not verify that. I switched Q09 to a carrier that writes only `design.md`, which is a legitimate construction.
   - Probe and log: `pg12q-evidence/tools/probe_q09_own_unit_rescope.py`, `pg12q-evidence/probe_q09_own_unit_rescope.log`.

4. **M1 was not discriminating.** See Mutants below.

5. **Not executed, possibly required: R8's shadow-boundary record.**
   - The parent R8 says the shadow boundary is checked and recorded "after every real-ledger and clone command … to any PG12-Q fixture clone".
   - This handoff did not list it, and `shadow_boundary` is known to refuse inside the Bash sandbox (it masks root dotfiles).
   - I did not run it. The coordinator should decide whether it is owed for this clone.

## What was built, per Q row

Q01-Q05 run on **F-MERGE**, class `MergeCarrier` in `orchestrator/tests/ssds/test_gate_lift_l9g_group7.py`. It is `SignedCarrier` with test_frames' B under `pkg/`, the heading-split `lines.md`, and a one-term-per-line scope for `u`. The foreign commit is pushed to the integration ref and absorbed by the publisher's own procedure (the l7f pattern).

- **Q01 / Q02 / Q04 Step A**: in `test_frames::Merge`, `test_one_side_change` and `test_disjoint_lines_merge` now assert whole-tree equality, every entry mode included, and no conflict. `test_binary_both_sides_conflict` now asserts `merged is None` and `conflict is not None`.
- **Q01** `FrameMerge::test_one_side_change_at_admission`. ACCEPT on the merge branch, with:
  - `integrates == id(Y)` from `icommit_spec`, and `rebased(y) == x`;
  - the ref equal to `admitted_commit`;
  - the whole published tree equal to the base tree plus `pkg/a.py=x\nY\n` plus the foreign `notes.md`;
  - X's frame with `conflict None` and `merged == published`;
  - no mode or tenure change.
- **Q02** `FrameMerge::test_disjoint_lines_merge_at_admission`: built on heading-span units (finding 1), with its companion.
- **Q03** `…::test_overlapping_hunk_conflict_at_admission`. **Q04** `…::test_binary_both_sides_conflict_at_admission`. **Q05** `…::test_declaration_key_conflict_at_admission`. For Q05, `merge_text` on the manifest is first asserted non-None, and the conflict text is checked to name the key `('u','scope')`. All three assert:
  - REJECT with exactly `{STRUCT_MERGE_CONFLICT, OBLIGATION_PREDICATE_UNMET}`. The second code is there because X ended `"3a no frame (conflict)"` at the absorption (I6 (3)/R98). The Account required only that STRUCT_MERGE_CONFLICT be among the reasons; the exact set is a stronger, cited pin.
  - only the request's never-lost report salvaged;
  - entries `[ABSORPTION, ADMISSION]`;
  - `integrates` null; ref and head equal the foreign commit; no mode or tenure change; frame merged None.
- **Q06** `FrameRoles::test_roles_at_admission`. Reads `frame_of` on the pending frame of the TASK_RESULT that Admission admitted, and gets exactly `("before-image","output","context","never")` for u before, u after, `design`, and a foreign digest.
- **Q07** `Prospective::test_later_iteration_acceptance_at_admission`, with subtests `premise`, `e1_only` and `e2_own`, exactly as table §A specifies. The real owners did everything; no OWED return was needed.
  - premise: e1 ends `"3a no frame (conflict)"`; same obligation; `iterations == 2`; a new task; j1's triple equals e2's frame triple; equal `structure_delta`; s1 LEGACY.
  - e1_only: `missing == (3,)`; REJECT `{ENACTMENT_CUTOVER}`; nothing moved; j1 not in ACC.
  - e2_own: ACCEPT; s1 NATIVE at tenure k; `binds_tenure(j2)` True and `binds_tenure(j1)` False; `ACC == [j2]`.
- **Q08**: mapped to the existing locators the Account binds; no new test. True: `test_phase_g_7bi_integration::Integration::test_t10_t19_empty_carrier_integrates_and_binds_at_actual_entry` (binds_tenure True at k). False: `test_phase_g_7biv_recutover::RoundTrip::test_t1_rollback_then_second_cutover_has_three_tenures_and_two_binds` (`binds_tenure(j1, s1, k2)` False). Both pass in the regression. That gives (True, False), matching `cases_s5_7.py` same_enactment_counts_once.
- **Q09** `Prospective::test_changed_structure_acceptance_at_admission`, on **F-COND** (the Account says F-CUT; F-COND is F-CUT's `Premises` subclass).
  - The carrier writes `design.md`. An ordinary admitted change adds a term to s1's scope. The integration target is a real rebase.
  - Condition 1 is re-supplied, so `missing == (3,)`. Then REJECT `{ENACTMENT_CUTOVER}`, no bind, `ACC == []`.
  - In-test positive control: an own acceptance j2 integrates and binds, and j does not.
- **63ddf91 (a)** `CutoverRecord::test_63ddf91_a_admitted_frame_refused_with_an_eligible_carrier`.
  - `declaration=ADMITTED`: an eligible pending carrier exists and no cutover is recorded yet (asserted). Refused with `EntryInvalid` matching the exact ENACTMENT_FRAME message. Entry count, mode, tenure, ref, head, VIOLATIONs and records are all unchanged.
  - `declaration=transformation`: admitted at the previous position + 1, one record, nothing enacted.
- **Q10** `StructuralOnly::test_structural_only_foreign_change_at_writer`, with subtests neutral and affecting, each on its own signed `RequestFixture` ledger over step 2b's DOC manifest. An acceptance of `doc` is admitted first. The foreign manifest-only commit is absorbed by real Admission deciding a human's signed request at the observed head.
  - neutral: quarantine `{("doc.a","scope")}`, governance-neutral; INTAKE `{("change",A), ("delta",A,"doc.a","scope")}`; Workflow investigator steps with targets `{absorption,key}` and `{change}`; `cur(doc)`, its triple, ACC, the acceptance's currency and the routing of `doc.a` all unchanged; aff(Q) empty; `ok(doc)` True.
  - affecting: quarantine `{("doc.a","kind"), ("doc.a","subject")}`, both affecting; `doc` is in aff(Q) and every affected subject has `ok` False; revision, triple and routing unchanged.
  - The disposition half (ABSORB of an N8 delta, F16 / A12) stays UNEXECUTED, as the Account says.

## Mutants

All run serially, each in its own `orchestrator/` copy, inheriting `os.environ`, no-op first. Summary: `pg12q-evidence/mutants/SUMMARY.tsv`, with a diff and a log per mutant.

| Mutant | Change | Q07 | Q09 | 63a | Older or related tests |
|---|---|---|---|---|---|
| M0 no-op | a comment | survives | survives | survives | — |
| M1 item-keyed witness filter in `_prospective_candidate` only | | **survives** | survives | — | 7biv Witness t4, 7bi ConditionPredicates t8_t9, 7a WitnessControls all survive |
| M1b item keying in both `_prospective_candidate` and `State.acts` | | **killed**, at `e1_only` (`missing ()`, j1 taken as witness) | survives | — | the three related tests all survive |
| M2 an ADMITTED declaration resolves to an available pending carrier (`cutover.carrier`) | | — | — | **killed** ("EntryInvalid not raised") | the old Window two-premise test survives |

M1 survives because `State.acts` independently ties a frame record's acting to its own enactment. That second guard masks the single-site filter. M1b is the faithful "lineage reading" mutant (f22b4dc B1), and only the new same-item Q07 test discriminates it. M2 is likewise caught only by the new 63a test; the existing Window test (B3) does not catch it.

## Checks

- **New module**: 11 tests, OK.
- **Affected regression**: 23 modules, all OK, at most 3 jobs (load stayed below 4). That is `test_frames`, every `test_phase_g_7a_*`, `test_phase_g_7bi_*` and `test_phase_g_7biv_*`, `test_phase_g_step2b` and the new module. The 8 expected failures are the named 16-cell members: 7bi consumers 3, 7bi integration 1, 7biv fence 2, 7biv recutover 2. Logs and summary: `pg12q-evidence/regression/`.
- `git diff --check 594cb7db..HEAD` is clean, and no file under `orchestrator/src/` changed.
- No full suite was run (the coordinator's job).

## Evidence paths

Everything is under `/home/samjin/agent-skills/scientific-software-development-system/scratch-l9-2026-11-20/l9g-account/pg12q-evidence/`:
- `regression/`
- `mutants/`
- `tools/`: `pg12q_mutants.py`, `pg12q_regress.sh` and the Q09 probe
- `probe_q09_own_unit_rescope.log`

## Deviations

- Q02 is built on heading-span units, with the literal construction pinned as a companion (finding 1).
- Q09 uses F-COND rather than plain F-CUT, and a carrier that writes `design.md` (finding 3).
- Q03-Q05 assert the exact reason set and carry one never-lost report, so the salvage clause is actually exercised.
- Q08 has no new code; it is mapped to the bound locators.
- The 63a test reads the integration ref through `for-each-ref`, because no ref exists before anything is composed.
- A second Q07 mutant (M1b) was added after M1 survived.
- The two Q10 variants run as subtests of one method, each on a fresh ledger.

## Not done

- The RP replay (63a-3 and every other Q16 trajectory): it belongs to a later slice.
- Q11-Q16.
- The full suite.
- The shadow-boundary record (finding 5).
- No mutant aimed at Q09's structure-delta filter.
- The O-Q09-STUCK adverse-review route was not verified.

## Required answers

1. **Material findings**: F-Q02-CONSTRUCTION; F-Q09-MECHANISM; the O-Q09-STUCK observation; M1 not discriminating, M1b killed; the shadow boundary not executed. No SERIOUS CHALLENGE and no product defect confirmed. I launched no agents. The other tools were my own probes, mutation runs and regression runs.

2. **Realized results / gate evidence: yes.** I produced and ran engineering qualification tests and prepared PG12-Q step-2 evidence; none of it is a scientific result.
   - Examined: the items listed above at their real owners, on signed scratch fixtures.
   - Not examined:
     - Q11-Q16 and the RP / replay equality;
     - the full suite;
     - real ledgers and G2/G3/G4;
     - the N8 disposition half (F16 / A12);
     - security and performance;
     - mutation coverage beyond the three mutants;
     - Q09's delta filter;
     - the D1/D2 gate cells;
     - whether F-MERGE generalizes beyond `/2`.

3. **Variants: yes, test-construction and mutant variants (no model or analysis variants).** Counted without overlap:
   - **Construction variants: 6 tried after seeing results**, all on scratch fixtures, none using held-out data. Selection criterion: realize the Account's case at the real owner without changing any expected owner value.
     - Q02: the literal one-unit version (kept as the companion), then the heading-span version (kept).
     - Q09:
       - the theory.md rescope: refused `STRUCT_MODE_MIXED` at prepare, dropped;
       - the `pkg/a.py` carrier with a redundant scope term: refused `STALE_RETAINED`, then `REVIEW_BASIS_MINIMUM` on a renewed review, dropped and logged as a probe;
       - the `design.md` carrier: kept.
     - Q10: the indented manifest text did not match the file, fixed.
   - **Other test-side bug fixes made after failures**:
     - the expected-tree merge order in `assert_merged`;
     - the missing integration ref in the 63a test;
     - the helper ledger being collected as a test.
   - Before writing tests there were roughly 6 exploratory probe runs (Q01-Q05, Q07, Q09, 63a, Q10); their outcomes shaped the constructions above.
   - **Mutants: 4** (M0, M1, M2, M1b). M1b was designed after M1 survived.
   - **Lineage**: one session, no delegated or resumed work. All history is in this run.
