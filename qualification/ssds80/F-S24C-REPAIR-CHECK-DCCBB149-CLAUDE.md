# Same-family check of the F-S24c repair (governing SSDP 7.2.1)

Claude (Anthropic family), independent of the repair's author, 2026-11-19. Subject: scratch clone `c39`, branch
`claude/f-s24c`, `24653438..dccbb149`. I read the record, the code and the plan as data. I worked only in
`git archive` copies under `$TMPDIR` (`/tmp/claude-1000/fs24c/`). The clone is unchanged: its HEAD is still
`dccbb149` and its working tree is clean. Entered through `source/roles/software-design/SKILL.md` (independent
D4 Review).

## SERIOUS CHALLENGE

None. R41 is coherent and realizable as the repair reads it. The defect is D4: derivation read the record's own
`binding.item_key` and `binding.write_scope`, and R41 says these are derived. No D3, D2 or D1 owner is implicated.

## Verdict: PASS

No blockers. Five notes follow. N1 and N2 should be settled before integration, by adding tests and a plan-text
reconciliation. Neither one changes the code's correctness.

## Findings

**N1 (note, test strength; owner D4). Two of the five repaired readers have no behavioural test.**
- `derivation/judgment.py:459`: `_policy_units`, the scope used by the policy-domain fallback.
- `derivation/judgment.py:739`: `_transformation_work`, the scope half of `W`.

The record's `judgment_scope_authored` mutant is killed only by the unit-level assertion on `Judgments._context`
in `test_judgment_reads_the_derived_context`. That mutant changes `_context`, which every reader shares. A mutant
that reverts only one of these two call sites survives:
- `policy_units_authored`: `_policy_units` reads the record's own `write_scope`. It survives `test_gate_lift_f_s24c`,
  `_l4e_r41`, `_l4e`, `test_judgment`, `_f_s24b`, `_l7e`, `test_partition`, `test_phase_e_review` and
  `test_step5_review`.
- `work_scope_authored`: `_transformation_work`'s `scope` reads the record's own `write_scope`. It survives
  `test_gate_lift_f_s24c`, `test_judgment`, `_f_s24b`, `test_partition`, `test_phase_e_review`, `_l7e`, `_l4e`
  and `test_step5_review`.

The code is correct: both sites go through `_context`, which is tested. But the scope half of F-S24c has no test
showing that a result with no authored scope gets its `W`, or its policy domain, from the derived contract scope.
Today the key half has such a test (`UnkeyedStaleRetained`), and the scope half does not. I recommend two tests:
- A `DerivedReaders` case asserting `j.judged_content(...)` or `W` for an unkeyed, unscoped result, against a
  fixture whose changed units exceed the contract scope.
- A `domain_of` case on the fallback path.

**N2 (note, plan and record truthfulness; owner: the plan's next revision). R41's "One owner" text is now stale.**
- `workplans/active/SSDS-8.0-G2-GATE-LIFT-PLAN.md:2143` says "One owner: `checks.producing_context`". Lines 2302
  and 7861 say the same.
- The owner is now `ssds.derivation.context.producing_context`. `admission/checks.producing_context` is a thin
  adapter that supplies only the pending envelope.
- Moving the owner keeps R41's purpose: one implementation, and derivation never imports Admission (F2/F11).
  Where a helper lives is ordinarily delegated D4. But the record's line 9 says "no accepted text changes", while
  the accepted reading names the old owner.
- The plan revision that records F-S24c should restate the owner. It should also record the binding-grammar
  disposition: plan line 6985 owes F-S24c "with the binding-grammar schema decision".

**N3 (note, record accuracy; owner D4). Only half of the F-S24b grammar note is answered.**
- That note (`F-S24B-REPAIR-SSDS-8.0.md:293-300`) covered both `binding.write_scope` and an integrated target's
  `scope`. Both are `list_of(is_unit)`.
- The F-S24c record (line 62) says the note "is answered here", but it answers only `binding.write_scope`.
- The target-`scope` half still stands, and it belongs with `_own_units` and N1 at L9, which the record does
  defer. The record should say so rather than claim the whole note is closed.

**N4 (note, evidence accuracy). The record's reason why `pending_always` is equivalent is not the operative one.**
- The record argues that a stored envelope under the same digest holds the same bytes.
- The actual reason is simpler and stronger: `_pending_envelope` (`admission/checks.py:443-457`) already returns
  `None` whenever the digest is in `state.h.objects` or the record id is in `state.records`. So a non-`None`
  `pending` reaches `_issue_position` only when `data is None and fact is None`, and the mutant is a no-op on every
  input. The conclusion ("equivalent") holds.

**N5 (note, simplification; not this repair's to fix).** `derivation/context.py:22-38` (`_issue_position`) and
`derivation/conformance.py:139-154` (`envelope_position`) both implement R17's issue-position read. The old
duplication had a reason: Admission could not share a derivation helper. That reason is gone now that both live
in derivation. Without `pending`, `_issue_position` is `envelope_position(state.h, record, before)`. This is a
candidate for later consolidation, not a defect.

## The five questions

1. **Faithful move: yes.**
   - The body of `_producing_context` matches the removed code line for line. That covers the re-attestation
     chain, `REF_PRODUCING_CONTEXT` when the chain does not resolve, a content change returning `(None, ())`, the
     authored-value comparison, and the "nothing to derive" fallback. Only the imports differ.
   - `_pending_envelope` plus `_issue_position` give the same result as the old `_issue_position` on every input:
     - `digest in objects` is equivalent to `objects.get(digest) is None` on a `dict[str, bytes]`
       (`history.py:103`);
     - a non-str digest returns `None` on both paths;
     - `TypeError` and `ValueError` are handled the same way;
     - an unhashable id raises on both paths.
   - The per-state cache (`context.py:75-81`) stores only when `pending is None` and the id is admitted in that
     state. `State.records` is a snapshot fixed at construction (`state.py:442`).
   - For an admitted record, every input is fixed per state: the issue position (the stored envelope is
     content-addressed), `Workflow.historical` (deterministic per history) and `reattests`. I checked that
     `reattests` is prefix-monotone: chain links never change once admitted, and `_blocked_at` reads history.
     Re-attestation chains cannot change with `n` inside one `State`.
   - A copy with a changed body but the same id cannot reach the cache from Admission. `record_violations`
     (`ledger/schema.py:772`) refuses an id mismatch at step 1, before the context check. A genuine duplicate is
     refused `REF_DUPLICATE` and yields the same context either way. Derivation callers pass only
     `s.record(rid)`.
   - My `cache_unguarded` mutant (drop the read-side `rid in state.records` guard) survives, and it is
     equivalent: the store-side guard already keeps the cache to admitted ids. The read-side guard is redundant
     but harmless.
2. **Every reader: none left.**
   - A search of all of `orchestrator/src` for `item_key` and `write_scope` finds no reader of the record's own
     values outside `context.py` and the schema.
   - The other `binding` readers read `obligation`, `item`, `task`, `envelope`, `lineage`, `lineage_class` or
     `role`. None of these is the R41 producing context.
   - Outside R41 and not examined in depth: conformance's `contract` (`conformance.py:316-337`) derives a
     submitted `X`'s scope from `binding.item` and the head's part share. That is a separate §14.1 reading, not
     this owner. Whether it can diverge from the owner's issue-time share after a later partition is unexamined.
   - One beneficial side effect: an admitted, non-submitting `TASK_RESULT` could author any `item_key`, because
     Admission returns `(None, ())` for it and never compares. Before the repair, `retained_subjects` and the
     briefing trusted that key. Now they do not.
3. **No regression found.**
   - These all pass at `dccbb149`: `test_judgment`, `test_partition`, `test_phase_e_review` (2 skipped),
     `test_step5_review` (4 skipped), `test_gate_lift_l4e_r41`, `test_gate_lift_l4e`, `test_admission_requests`,
     `test_gate_lift_l7e`, `test_gate_lift_f_s24b`, `test_gate_lift_f_s24c` and `test_fitness`.
   - The full suite, file by file, gives 185 of 185 OK.
   - Where an admitted record authored a key that Admission compared, the derived key equals it. Admission and
     derivation compute it from the same inputs: the same issue position, the same historical workflow and the
     same `reattests` result.
   - The key can differ from before only in three cases:
     - an absent authored key, which is now derived (the intended change);
     - a non-submitting result's authored key, which is now ignored (as R41 requires);
     - a result admitted by a path that never ran the step-2 comparison, which now reads the derived value (as
       R41 requires). I found no such path for `TASK_RESULT`, and the R109 dumps are unchanged in the suite.
   - The scope is now a sorted tuple. Every consumer treats it as a set.
4. **The binding-grammar reading is sound.**
   - Derivation now reads the contract's or share's scope, never the authored one. A prefix or nested-path scope
     no longer depends on the grammar: the task omits the value, and Admission derives it.
   - In the "nothing to derive" path the authored scope is still read. There it is a system contract's (a plan
     subject, which is unit-grammar) or a fixture's.
   - The integrated-target `scope` half is not answered (N3).
5. **The tests discriminate, and the record's evidence is truthful except as N1, N3 and N4 qualify it.**
   - I ran the record's `UnkeyedStaleRetained` against `24653438`'s source, with `DerivedReaders` removed because
     it imports the new owner. Both tests fail there, with the record's messages: "'review' not found in ()" and
     "'records' not found in frozenset()".
   - The record's mutant definitions are meaningful. I did not rerun its 11 mutants.
   - Missing mutants: `policy_units_authored` and `work_scope_authored` (both survive, N1). I also added
     `reattest_unresolved`: derivation skips `reattests` for admitted records. It is killed by
     `test_gate_lift_l4e`. I added `work_scope_none` as well: `W` is never scoped. It is killed by
     `test_judgment`, `_f_s24b`, `test_partition` and `test_phase_e_review`.

## What I ran

- Interpreter `/tmp/claude-1000/ssds-runtime-20261115/bin/python`, `PYTHONPATH=src -B -m unittest`, in archive
  copies of `dccbb149` and `24653438`.
- `test_fitness` first errored in the copy because the copy had no git repository (`git ls-files` exit 128).
  After a `git init` and `git add` in the copy it passed (35 tests). The record's own run was in the clone.
- I wrote five reviewer mutants, each one text replacement, applied singly to a fresh copy and restored:
  `policy_units_authored`, `work_scope_none`, `cache_unguarded`, `reattest_unresolved` and `work_scope_authored`.

## Not examined

- Production exploitation through a signed Dispatcher end to end, beyond the `PlanLedger` and L7e fixtures.
- Performance and scale of the per-state cache, or of the extra `Workflow.historical` resolutions for every
  integration's `_key_of`.
- Records admitted by entry kinds other than ADMISSION (lifecycle, absorption, genesis or migration), and whether
  any carries a `TASK_RESULT` authored key that was never compared.
- Conformance's own contract-scope derivation (question 2).
- The protocol suite, models, release state and `git diff --check`, which the record reports but I did not rerun.

## Required answers

- **Material findings:** no blockers and no SERIOUS CHALLENGE. Notes N1 to N5 as above. The material one is N1:
  two scope readers, `judgment.py:459` and `judgment.py:739`, have no behavioural test, and single-site reversion
  mutants survive. Next is N2: R41's "One owner: `checks.producing_context`" and the owed binding-grammar
  disposition need a plan-text reconciliation. No tools or agents other than my own test and mutant runs were
  launched.
- **Realized results or gate evidence:** I produced and ran software qualification evidence only: unit and
  integration tests, a full suite run and mutants over synthetic fixtures. No scientific realized result was
  produced or reviewed.
  - Null envelope, examined: the 8-file diff; R41 and the plan's F-S24c entries; Admission's call sites
    (`engine.py:1158-1165` and `1272-1292`); every `item_key`, `write_scope` and `binding` reader in
    `orchestrator/src`; the re-attestation chain's stability; the cache's soundness; the record's tests, mutants
    and logs.
  - Null envelope, not examined: the items under "Not examined" above.
- **More than one variant evaluated:** yes, of software test variants only, not of any scientific analysis,
  model or parameter. Count and kind:
  - 2 source trees, `dccbb149` and `24653438`;
  - 1 base-variant test module: the record's `UnkeyedStaleRetained`, with `DerivedReaders` removed so it imports
    on the base;
  - 5 single-replacement source mutants, of which 3 were chosen in advance from the brief's questions and 2 were
    written after seeing results. I wrote `reattest_unresolved` and `work_scope_none` before any result. I wrote
    `work_scope_authored` after `policy_units_authored` survived, to separate the scope reader from
    `_policy_units`;
  - 1 environmental rerun of `test_fitness` after adding a git repository to the copy.
  - The selection criterion was kill or survive against the accepted test modules listed above. There is no
    held-out data, and nothing was tuned.
  - Lineage: all of it was my own work in this session. Nothing was delegated or resumed. I did not rerun the
    author's 11 mutants, and I report their results only as the author's logs (`mutants-c1.txt`), not as my
    evidence.
