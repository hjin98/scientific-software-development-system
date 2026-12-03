<!-- Record, verbatim apart from stripped trailing whitespace: Claude end 10 build (SD-282) with its model extension and repair B1, 0e98e8af..8f87c3b3; source scratch-l9-2026-11-20/7b0-slice2/CLAUDE-END10-BUILD.md. -->
# Claude build: I1 end 10, "execution partitioned" (F5 case (b), SD-282)

Governing SSDP 7.2.1. One bounded D4 build under integration design revision 19 (I1 "End 10: historical latch and
build contract"), SD-282 (stakeholder record item 149), SD-278, SD-175/C27(a). Own clone
`$TMPDIR/end10-build`, branch `claude/end10-build` from `14e4514e` (`claude/c1q37-compose`), not pushed. No
network, no real ledger (`~/.ssds` untouched). No change to the Manual, catalogue, workplans, plans, drafts,
Stage S documents, PEM or release state.

**SERIOUS CHALLENGE: none.** The accepted contract was realizable as written through the real owners.

## Commits and bundle
- `0e98e8af` End 10 build (SD-282): the whole item's candidate ends at an admitted whole-item PARTITION.
- Bundle: `scratch-l9-2026-11-20/7b0-slice2/claude-end10-build.bundle` (`14e4514e..claude/end10-build`).
- Evidence: `scratch-l9-2026-11-20/7b0-slice2/end10-build-evidence/` (mutant runner, per-mutant logs and
  `results.json`, module/protocol/model logs, full-suite file, the scratch exploration scripts).

## What was built
- `derivation/items.py`: `PendingReading._end_at` reads, after end 4 (`_iteration_end`) and before end 9, a new hook
  `_partitioned_at(k)`. `PendingReading`'s default returns `None` (so `ContractCandidate` and every non-item
  holder read nothing); `ItemObligation._partitioned_at` returns `None` for a part (`share` set) and otherwise,
  when `ruleset(k)` is `/4`, resolves the same whole obligation in the historical state at `k`
  (`Workflow.historical(h, k).items.of(id)`, or `self` at the head) and walks its `partitions` (the existing
  counting/lint/discovery owners, ascending `(position, record id)` from `_discover`), taking the first with
  `replaces is None` admitted under `/4`: `("10 execution partitioned", k, partition.decision)`. It is read
  whether or not a frame exists (a live freeze does not hide it; 3a still returns first). It reads no `pending`,
  `route` or `candidate_end` of the candidate. The `candidate_end` docstring states the order 3a, 3, 5, 8, 4, 10, 9.
- No consumer, Admission or Dispatcher code changed: `pending`, I4, `_frame_evidence`,
  `frame_evidence_population`, `CheckExecutor.runs`, `integration_due` and step 7 all already read `pending`.
- Cache: `DERIVATION_VERSION` `ssds-derivation/25` -> `/26` (`derivation/history.py`, with its history comment).
- Model docstring: `qualification/ssds80/models/cases_gl_missing_records.py` lines 1, 5-6 and 308 now say S-42's
  oracles are settled under SD-281 (no case, oracle or count changed).
- Module docstring of `test_phase_g_judged_content_moved.py`: the "owed, unestablished" sentence replaced per the
  design (construction established, lifecycle accepted by SD-282, only the tests here are regression coverage; the
  model and an independent production-consumer qualification are separate).

## Owned tests (`orchestrator/tests/ssds/test_phase_g_judged_content_moved.py`, `EndTen*`, 24 methods)
All on signed `/4` fixtures (`signed(NATIVE)`, or `checked()`: the same with an `EVIDENCE_SPEC`/D4 evidence unit
and a runner-read `OBLIGATION.mutation_strength` check) through real signed Admission, Publisher and derivation;
real issued envelopes and tasks; partition specs as retained ledger objects. Expected tuples are SD-282/I1's:
`(END10, p, partition record id)` with `p` the partition entry's admitted position, or `a` the late result's.
Receipt for every line: the whole module run at `0e98e8af`, `Ran 52 tests in 596.427s OK`
(`end10-build-evidence/module.log`), and the full suite below.

Case 1
- `EndTenAtPartition.test_a_reviewed_x_ends_at_the_partition` — PASS. Support holds at `p`, head unchanged, whole
  derived; end tuple, `pending None`, route `partitioned:<rid>`, iterations 2 unchanged, the split's two required
  parts unchanged and READY, no `REVIEW(X)`/`REVALIDATE`, population `None`, `pending` unmet; race at `p` exactly
  `{OBLIGATION_PREDICATE_UNMET}`; cold and warm (`p-1`, `p`).
- `...test_an_unreviewed_x_ends_at_the_partition` — PASS. Also `REVIEW(X)` READY before `p`, absent at `p`.
- `...test_a_lint_invalid_partition_is_refused_and_does_not_end_x` — PASS (refused; `X` pending, no end).
- `...test_another_items_partition_does_not_end_x` — PASS (item `concurrent` partitioned; `X` pending, cold/warm).
- `...test_a_part_candidate_and_a_part_re_partition_do_not_take_end_10` — PASS. A part's pending candidate under the
  whole split has no end; a real part re-partition (`replaces` = part id) leaves the tuple on the whole split while
  `partition`/route name the re-partition; owner forced to see only the re-partition returns `None`.
- `...test_a_contract_candidate_reads_no_partition` — PASS (structural pin: `ContractCandidate._partitioned_at is
  PendingReading._partitioned_at`). See limits.

Case 2
- `EndTenLater.test_part_integrations_outside_and_inside_delta_x_keep_the_end` — PASS, both subtests (end 9's
  condition holds at `k`); race after either: exactly `{OBLIGATION_PREDICATE_UNMET, STALE_RETAINED}`; cold/warm
  `p-1, p, k-1, k`. Case (a)'s 9/3 controls: `SameKeyEnactment` unchanged, PASS.
- `...test_an_r1_invalidation_keeps_the_end_and_revives_nothing` — PASS. Signed principal `AMEND` with its plan change
  tightens `write_scope` (drops `design`): `partitions == ()`, `partition None`, route `COORDINATE:finding:<a1>`
  (SD-175 reopens), `_end_at(latest, n) is None` (X otherwise viable, no end 5), tuple kept; cold/warm `p-1, p, n-1, n`.
- `...test_an_r1_invalidation_after_a_part_integration_keeps_the_retained_part_and_the_end` — PASS (C27(a)
  retained discharged part; tuple kept).
- `...test_completion_takes_the_composite_to_discharge_without_reviving_x` — PASS. Both parts integrate, a human
  item-level review passes, the whole is `DISCHARGED` and route `discharged`; whole claim REJECT incl.
  `OBLIGATION_DISCHARGED` (observed with `OBLIGATION_PREDICATE_UNMET`, `STALE_RETAINED`; the test asserts membership).
- `...test_an_r2_replacement_keeps_the_old_obligation_gone` — PASS (prose AMEND; old obligation not derived, no
  holder pending `X`, nothing about `X` derived).

Case 3
- `EndTenOrder.test_a_partition_under_a_live_freeze_ends_x_and_the_lift_revives_nothing` — PASS, subtests without and
  with an own-unit move made under the freeze and still standing at the lift (end 3's condition then holds there).
- `...test_same_position_ties_keep_the_earlier_ends_and_select_10_over_9` — PASS. Forced at the owner at `p`: keyed
  end 4 recorded `(END4, p, key)`, end 8 recorded, end 9's condition yields 10.
- `...test_two_whole_partitions_in_one_entry_record_the_smaller_record_id` — PASS. Two counted, lint-valid whole
  partitions answering two decisions in one signed request (larger id supplied first): real `_discover` ascending,
  tuple `min(record ids)`, `partition` names the larger; reversed `_record_partitions` input keeps the tuple.

Case 4
- `EndTenConsumers.test_result_and_review_revalidations_before_p_are_absent_at_p` — PASS (result `REVALIDATE` READY,
  review `REVALIDATE` WAITING on it, after an admitted context move; both absent at `p`).
- `...test_frame_evidence_and_check_runs_stop_for_x_only` — PASS (**the blocking test**). Before `p`:
  `_frame_evidence` derives `REALIZE` routes addressed to `X`'s frame, population non-empty, `CheckExecutor.runs`
  selects `X`'s `o1`/`o2` runs with `held None`, `READY`. At `p`: population `None`, no frame routes, no run for
  `X`, `run(...)` raises "no longer runnable"; admitted-head `REALIZE` routes unchanged; a part's candidate is
  selected by both consumers (`o2`, READY).
- `...test_dispatcher_issues_no_whole_task_while_required_part_work_is_eligible` — PASS (`schedule.ready`: no whole,
  both parts; `integration_due` first unmet `pending`).
- `...test_a_late_adverse_answer_keeps_review_x_refused_and_its_finding_route` — PASS (a human's never-lost `NO_PASS`
  of `X` after `p`: `REVIEW(X)` `REFUSED`, its finding decision owed beside `partitioned:<rid>`, tuple kept).

Case 5 (B1) and N2
- `EndTenLateResult.test_a_late_whole_result_ends_at_its_own_admission` — PASS. In-flight path: `Z` integrates; the
  other item's change of `pkg/a.py` makes the whole drift route `re-dispatch` READY; the whole task is issued then
  (envelope obligation, role, `issued_at_position`, contract revision pinned); then the objections, the partition at
  `q`, the result at `a > q`: `ACCEPT`, no reasons/refusals, retained; tuple `(END10, a, rid)`; historical state
  at `a-1` has no end for `X2`; forced end-9 tie at `a` still 10; a later R1 invalidation keeps the tuple.
- `...test_two_whole_partitions_at_different_positions_and_a_part_integration` — PASS (N2: tuple on the `q1` record,
  `partition` names `q2`'s; a later part integration keeps the tuple).
- `...test_a_partition_invalidated_before_admission_does_not_end_x` — PASS (split invalidated before `a`; a task
  issued under the amended contract; `X2` pending, no end).

Case 6 and frozen systems, N1
- Cold/warm agreement is asserted inside the tests above at the checkpoints named. Old-cache rejection now covers
  `/25` (`test_sd264_ordinary_deltas`, `test_gate_core_slice2`).
- `EndTenFrozenSystems.test_frozen_systems_keep_the_window` — PASS (`/1`, `/2`, `/3`: `X` pending, no end, route
  `partitioned:<rid>`, `integration_due` has `predicate`, not `pending`).
- `...test_cutover_ruleset_control` — PASS (`/4`: end 10).
- `...test_n1_a_whole_result_on_an_item_partitioned_under_3_keeps_the_window` — PASS (owner-level: `History.ruleset`
  forced to `/3` at positions `<= q`; no end at a later `/4` position; unforced control gives end 10).

## Mutants (serial, alone; runner `end10-build-evidence/mutants/mutants.py`; each restored byte for byte)
Unmutated control over the union of named tests: PASS (`control.log`, 188 s). Every mutant KILLED:
| Mutant | Killing test | Discriminating assertion |
|---|---|---|
| m01 end 10 removed | at_p reviewed | `None != (END10, p, rid)` |
| m02 only Git-head-moving positions sampled | at_p reviewed | `None != (END10, p, rid)` |
| m03 gated on a frame (misses the freeze) | freeze test | `None != (END10, p, rid)` at `p` |
| m04 only partitions admitted at/after the result (B1) | late result | `None != (END10, a, rid)` |
| m05 late end backdated to `q` | late result | `(END10, q, …) != (END10, a, …)` |
| m06 a partition once valid counts (invalidated before `a`) | invalidated-before-admission | end is not None |
| m07 last same-entry partition | two-in-one-entry | tuple names the larger id |
| m08 current, not historical, validity | R1 invalidation | route `pending-candidate` (revived) |
| m09 origin replaced by the later/active partition | two-in-one-entry; N2 (see variants) | tuple names the later record |
| m10 A′ revive after invalidation | R1 invalidation | route `pending-candidate` |
| m11 applied to parts | part candidate/re-partition | part's `candidate_end` not None |
| m12 applied to `CONTRACT` | contract structural pin | hook identity differs |
| m13a applied to `/1`-`/3` (both ruleset bounds dropped) | frozen systems | end not None |
| m13b partition's own ruleset bound dropped (N1) | N1 owner pin | end not None |
| m14 10 before keyed end 4 | ties | `(END10…) != (END4, p, key)` |
| m15 10 after 9 | ties | `(END9, p, None) != (END10, p, rid)` |
| m16 a new whole iteration dispatched | at_p reviewed (+ Dispatcher) | route `re-dispatch` |
| m17a frame evidence still selects `X` | consumer blocking test | frame routes `!= []` |
| m17b check runs still select `X` | consumer blocking test | runs for `X` `!= []` |
| m18a part frame evidence suppressed | consumer blocking test | part frame routes empty |
| m18b part check runs suppressed | consumer blocking test | `[] != [("o2", None, "READY")]` |
| m18c admitted-head evidence suppressed | consumer blocking test | head `REALIZE` set differs |
| m19 never-lost adverse `REVIEW(X)` dropped | late adverse answer | `REVIEW(X)` not derived (unpack fails) |
| m20 `replaces` filter dropped | part re-partition (forced owner) | end not None |
| m21 another item's partitions read | another item's partition | end not None |
Existing end-9 mutants: not rerun here (their own terms; the existing module passes unchanged).

## N1 / N2
- N1: pinned in a test at the owner with the ruleset forced (no ruleset adoption mechanism exists or was built); not
  named in §10 (no workplan edits in scope).
- N2: pinned (`test_two_whole_partitions_at_different_positions_and_a_part_integration`, and the one-entry case).

## Changed existing expected values (owner)
- `test_sd264_ordinary_deltas`: `DERIVATION_VERSION` `/25` -> `/26`; `/25` added to the refused old checkpoints.
  Owner: the design's "Cache" bullet (revision 19, SD-282).
- `test_gate_core_slice2`: core `context.system` `/25` -> `/26`; `/25` added to the refused old versions. Same owner.
- `test_gate_lift_l7b`, `test_phase_g_7biii_replay`, `test_phase_g_7biv_replay`: literal `/25` -> `/26`. Same owner.
- `test_phase_g_judged_content_moved` module docstring (owner: the design's owned regression expectations).
- No other existing expected value changed.

## Checks
| Run | Result |
|---|---|
| Owned module at `0e98e8af` | 52 tests OK (596 s) |
| Cache-pin modules (sd264, gate_core_slice2, l7b, 7biii/7biv replay and compatibility) | all OK |
| `run_models.py` after the docstring change | exit 0 |
| Protocol suite (`discover -s tests`, repo root) | 435 tests OK, skipped 3 |
| Fitness (`tests.ssds.test_fitness`) | 35 OK |
| Full SSDS suite at `0e98e8af` (`SSDS_JOBS=2`) | `files: 267, failed: 0` (`end10-build-evidence/full-suite-0e98e8af.txt`) |
| `git diff --check 14e4514e HEAD` | clean |
| Mutants | 23 + 2 sub-mutants, all KILLED; control PASS |

## Findings
- **F1 (material for the "never-lost" claim; pre-existing, not end-10 specific).** A reviewer agent's `REVIEW(X)`
  task issued before `p` and returning `NO_PASS` after `p` is refused `AUTH_ENVELOPE` (`authorize`: the envelope's
  obligation is not derived at the base), and the record's bytes are not retained in the entry (scratch probe
  `exploration/f.py`). This is the ordinary rule for every ended candidate (ends 3, 9 alike), which the design routes
  in-flight returns to; I pinned the never-lost late answer with a human `NO_PASS` instead. Whether an in-flight
  agent's adverse verdict should be salvaged after any end is for the coordinator/design owner.
- **F2 (fixture limit).** The reverted own-unit move under a freeze could not be built: a byte-restoring integration
  of `pkg/sub/u.py` by a third item was refused `OBLIGATION_PREDICATE_UNMET` (its predicate after integration; not
  investigated). The freeze test uses a standing move instead; the revert remains owed (the model holds it).
- **F3 (pre-existing).** `orchestrator/tests/test_layout_and_fitness.py` fails at the base `14e4514e` too:
  `qualification/ssds80/CODE218-REVIEW-CADA46D9-D6FDC743-CODEX/test_review_c1.py` imports `ssds.` outside
  `orchestrator/` (committed in `7209d753`). Not this build's; not in the full-suite runner's file set.
- `integration_due` at `p` reports `pending` first (as-built window reported `predicate`), as I1's Consumers bullet says.

## Owed
- ~~The lifecycle model's end-10 extension~~ — done after the coordinator's scope extension (see "Model extension");
  its independent recheck remains owed.
- The reverted own-unit move variant of case 3 (F2); a real `/3`->`/4` trajectory for N1 (none can be built without
  a ruleset-adoption owner); a non-forced trajectory where a retained part's re-partition is the only partition in
  force (m20 is killed by the forced owner pin only); a real partitioned `CONTRACT` trajectory (structurally absent:
  a `CONTRACT` candidate's item has no contract, so no lint-valid split; m12 is killed by the identity pin only).
- §10's disclosure update, the design front matter's stale "awaits recheck", plan/record bookkeeping.
- The GPT-family cross-family check of this build before integration.

## Required answers
1. **Findings:** F1-F3 above. No agents or external tools launched; only local test runs and scratch probes.
2. **Realized results / gate evidence:** no scientific realized results. The work produced D4 regression and mutant
   evidence for the gate-lift build (not human scientific gate evidence). Null envelope: examined the owned cases
   1-6 and the listed mutants on scratch signed `/4` fixtures (and `/1`-`/3` frozen pins); not examined: real
   ledgers, the lifecycle model's end-10 cases, a real ruleset adoption, the reverted-move freeze variant,
   retained-part re-partition without forcing, and production compositions beyond the scratch Admission/Dispatcher.
   Materiality basis: the design's end-10 build contract.
3. **Variants:** one production implementation, unchanged after seeing results. Test-construction variants changed
   after seeing results (selection criterion: whether real Admission can realize the authority's trajectory; expected
   values never changed): the second objection's actor (a duplicate record was refused `REF_DUPLICATE`); the late
   adverse answer (agent reviewer refused, F1 -> human); the freeze revert (via `concurrent`: refused
   `OBLIGATION_DISCHARGED`; via `cut`: `OBLIGATION_PREDICATE_UNMET`; replaced by a standing move, F2); mutant m09 first targeted the re-partition test, where it cannot
   discriminate (SURVIVED, `first-run.txt`), then retargeted to the one-entry and N2 tests (KILLED). Lineage: all in
   this session, from the handoff; scratch probes retained under `end10-build-evidence/exploration/`.

## Model extension
Scope extension from the coordinator: the design's "Model owed to that build" bullet (integration design revision 19,
I1 end 10). Commit `a07ffe78` on `claude/end10-build` (bundle re-created: `14e4514e..claude/end10-build`, head
`a07ffe78`). Files: `qualification/ssds80/models/lifecycle_l4.py`, `qualification/ssds80/models/cases_gl_l4m.py`
only. Oracles are written from the design text, SD-282, SD-278, SD-175/C27(a) and 7a-R1/SD-229, not from production
code or the build's test outputs.

**What the model adds (per the bullet)**
- An explicit partition event (`partition`), separate from `support_fails` (support still holds at `p`), with
  position/record provenance: whole partitions `P1`, `P2` in admission order; the end records
  `(END10, (position, record))`: `("q1", "P1")` at the partition's admission, `("a", "P1")` for a whole result
  admitted later (`whole_result`, from a start with the whole task in flight).
- Whole-versus-part execution state: `parts` (none, open, one, done, discharged), `repartition` (record `R`, never a
  whole partition), `part_outside`/`part_inside`, `item_review`, `r1_invalidate` (removes the whole partitions from
  force, retains a discharged part, reopens the decision, revives nothing), frozen `/1`-`/3` starts.
- `item_work` (parts, item-level review, reopened decision, retained part, whole task) and a separate
  `whole_integration_admissible` oracle from §13.7's composite predicate and §8.3 step 7, never from a READY review.
- The as-built no-end window is a refuted `/4` reading (`as_built_window`, also the "drop" reading) and a strand
  condition (pending `X` with a whole partition in force on `/4`), so a generic no-strand result cannot hide it.
- Ends at one position in the order 3a, 3, 5, 8, 4, 10, 9 (forced ties as the model's existing `TIES`).

**Cases** (14 new in `cases_gl_l4m.py`; all settled, written from the design):
10 at `p` (reviewed and unreviewed); late result ends at its own `a` on `P1`; pre-`a` invalidation control; no whole
pending work or dispatch; parts and item-level review routes through discharge; later inside/outside part integrations
keep end 10; the window as a `/4` strand with a repeatable no-part-progress trajectory (0-3 unrelated entries); a
READY review with an admissible answer while the separate oracle admits no whole integration; re-partition and a
second whole partition keep the first record (N2); R1 invalidation reopens the decision, retains a part and revives
nothing; same-position precedence (4 and 8 before 10, 10 before 9, including at a late result's admission);
freeze/lift, with and without a reverted own-unit move; frozen systems keep the window (no end 9 or 10, end 3 read);
no strand to depth 8 from every start and every partition event exercised. Existing end-9 and own-unit-revert cases kept.

**Refuted readings reproduced:** `as_built_window`, `end10_state`, `current_partition`, `since_result`, `backdated`,
`once_valid`, `whole_redispatch`, `end10_before_4`, `end10_after_9`, `end10_framed`, `end10_on_frozen`.

**Runs**
| Run | Result |
|---|---|
| `run_models.py` at `a07ffe78` | exit 0; `S5 cases_gl_l4m: 63 cases` (49 before + 14); misses 0; refuted readings not reproduced 0; every other module's line unchanged (`end10-build-evidence/models-ext.log`) |
| Protocol suite (`discover -s tests`, repo root) | 435 tests OK, skipped 3 (`protocol-ext.log`) |
| `git diff --check` | clean |

**Enumeration coverage** (settled, depth 8, 49 events, at most 2 whole partitions): 112 992 reachable states in all;
by start: `X` pending on `/4` 48 751, task in flight on `/4` 32 933, `X` pending frozen 61 552, task in flight
frozen 37 596; 6 977 states ended by end 10; 104 118 states with a whole partition admitted. Settled strands: 0.
Strands under the refuted readings (depth 8): `as_built_window` 4 305, `since_result` 3 085, `end10_framed` 3 243,
`end10_state` 352, `current_partition` 352; `backdated`, `once_valid`, `whole_redispatch`, `end10_before_4`,
`end10_after_9`, `end10_on_frozen` strand nothing and are refuted by cases. The model reaches about 4 074 states from
the old single start before; the old end-9 cases' strand check now runs over the larger space and still finds none.

**Within the model's existing design, a few small semantic additions needed to state the bullet:**
- Frozen starts read no end 9 either (SD-229), and their support-failure and window states are disclosed residuals,
  exempt from the strand conditions (the model had no frozen notion before).
- `unrelated` and the lift (`unfreeze`) now apply to an ended state as no-ops on the end (needed for "no part
  progress" and "the lift revives nothing").
- An R1 invalidation also stales a pending `X`'s result and review, as `tighten_in_scope` does (only matters under the
  refuted revival readings).

**Not fitted to the bullet / limits:** none that required designing around the text. The model still holds no part
candidates, partition lint or discovery, and no production consumer; `R` is a single symbolic re-partition. It is
design evidence; it does not exercise real consumers, and it needs the independent recheck the bullet names.

## Repair B1
Codex Sol's review of `a07ffe78` (`CODEX-END10-REVIEW.md`, NO-PASS on B1 = my F2): design revision 19, I1 owned
case 3 requires a real signed trajectory where a partition admitted under a live freeze ends `X` at `p` and the
lift, "with or without a reverted own-unit move", revives nothing. Repaired in a fresh clone
(`$TMPDIR/end10-repair`, the original clone was lost to a reboot) as commit **`8f87c3b3`** on `claude/end10-build`;
bundle re-created (`14e4514e..claude/end10-build`, head `8f87c3b3`). Test-only change; no production, model, design
or workplan change.

**Diagnosis of the earlier refusal (F2).** The first restore attempt via `concurrent` was refused
`OBLIGATION_DISCHARGED` simply because that item had already integrated once (its obligation was discharged). The
second, via `cut`, was refused `OBLIGATION_PREDICATE_UNMET`: in Admission's integration trial its `review` term was F
because the passing review of the restore was **vetoed** (`Judgments.vetoed` -> `Support.base` F). The veto came from
the fixture's own standing `NO_PASS(Z)` (the out-of-scope objection that creates the decision the partition answers):
restoring `pkg/sub/u.py` brought `s1` back to exactly the content `Z`'s integration left, which that standing adverse
review judged, so a passing review of the same content is vetoed (Manual §5.10 (c)). That is correct behaviour of the
real owners, not a defect, and it is not a property of reverting under a freeze (`probes/j.py`; the vetoing record is
`NO_PASS(Z)`).

**Repair.** Before `X`'s base, a third item (`later`) changes `s1` (`pkg/b.py`), so `tree(B)`'s `s1` is no longer the
content `NO_PASS(Z)` judged. Then: `X` pending (accepted, reviewed, declaring a part of `h`); a blocking challenge on `h`
freezes `X`; `concurrent` moves `pkg/sub/u.py` (own-unit move of `s1`, asserted present under the freeze); `cut`
restores its original bytes (asserted: freeze still live, `own_unit_moved == frozenset()`); `X` still pending with no
end (a freeze waits); the principal's whole partition at `p` under the live freeze ends `X` at
`("10 execution partitioned", p, rid)`, cold and warm (`p-1`, `p`); the lift (`DISMISSED`) leaves no own-unit move,
and the full tuple, no pending work, population `None`, `pending` unmet hold cold and warm (`p`, lift-1). The
no-move and standing-move forms are unchanged (their test now asserts the standing move's presence under the freeze
and at the lift).
- New test: `EndTenOrder.test_a_partition_under_a_live_freeze_after_a_reverted_own_unit_move_ends_x_and_the_lift_revives_nothing` — PASS.
- `EndTenOrder.test_a_partition_under_a_live_freeze_ends_x_and_the_lift_revives_nothing` (no move, standing move) — PASS.

**Mutants against the new test alone** (serial, alone; `end10-build-evidence/repair-b1/mutants/`): control PASS;
`m03r` (end 10 gated on a frame) KILLED — `None != (END10, p, rid)`; `m22` (end 3 read under a live freeze) KILLED —
`("3 own-unit move", move position, None)` where no end may hold before `p`.

**Receipts**
| Run | Result |
|---|---|
| Owned module at `8f87c3b3` | 53 tests OK (662 s) (`repair-b1/module.log`) |
| Full SSDS suite at `8f87c3b3` (`SSDS_JOBS=2`) | `files: 267, failed: 0` (`repair-b1/full-suite-8f87c3b3.txt`) |
| `git diff --check` | clean |

F1: nothing further, as instructed (the coordinator is routing it; Codex's base-discriminator note is recorded in its review).
