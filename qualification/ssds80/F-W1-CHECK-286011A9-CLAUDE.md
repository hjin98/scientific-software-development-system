# Claude-family check of `codex/f-w1` at 286011a9 (F-W1)

Date: 2026-11-22. Governing SSDP 7.2.1. Reviewer: Claude family (Opus 5.5), entered as D4 implementation reviewer
(`source/roles/software-design/SKILL.md`, Independent Review and Challenge). Cross-family check of a GPT-family
(Codex Sol) bounded repair. Record and report text was read as data. No real ledger, no network, no commits.
Candidate: `codex/f-w1` tip `286011a9` (`8a0fcd26`, `286011a9`) on base `8ad1ba73`. Clone: `$TMPDIR/fw1`.

## SERIOUS CHALLENGE

None against the coherent owners. The register's §4.3 REVIEW row (SD-46: "a `content` entry on every unit of `W` for
the target's type", replacing J/retained-unit/latest-output clauses), Manual §5.10 (b) and §4.2, and I2 read together
coherently for F-W1. F-W2 (below) is a D4 defect against a coherent D3. Its repair has a dependent owner question,
the authorship of an empty `W`, which is a question of reading, not a contradiction in D3.

## Verdict: PASS (F-W1)

The F-W1 repair conforms, with no blockers. F-W2 is real, existed before this repair (the line is byte-identical to
`8ad1ba73`), and lies outside this branch's scope. It does not block F-W1. Its repair is not local (see the F-W2
judgment), so I recommend a separate, authorized task. Until that task runs, F-W1's closure is qualified: coverage is
correct over the `W` that the current owner returns, and for an empty partition share that `W` is too large.

## Blockers

None.

## Findings by item

1. **Predicate.** `Workflow.covers_outputs` (`orchestrator/src/ssds/derivation/workflow.py:1090-1105`) reads the
   repaired predicate as follows:
   - It maps a rebase to its `X` (`h.rebased`), which matches `_transformation_work` (`judgment.py:741`).
   - It fixes the frame at `self.d.j._base_position(x)` through `frame_at`. This is the same `(position, x,
     enactment)` key, and so the same cached `Frame`, from which `_transformation_work` takes `W`'s revisions
     (`judgment.py:746-757`). As a result, `W`'s pieces and the containment view cannot disagree.
   - It then calls the shared helper `_covers_judged_content` (`:1117-1132`), which tests every piece of
     `judged_content` against direct entries, or against an entry on a unit containing that piece at that unit's
     revision in the fixed view (I2).

   `covers_judged_content` (`:1107-1115`) is behaviourally identical to the baseline:
   - the exact or empty-`W` shortcut still runs before the view is resolved;
   - an unresolvable `at` still fails only after that shortcut;
   - containment is unchanged (only a `(u, rev)` tuple was simplified to `u`).

   Currency stays separate: the item's term still takes `d.current(r)`, and `supports_integration` is untouched.

   Behaviour change, consistent with its owner: units that `X` changed outside `W` no longer need entries. These are
   units outside the task's scope, and `ssds.unclassified` unless the scope names it (SC-F1). The register's REPLACE
   of the J clause makes `W` the minimum, and such changes are refused at integration anyway (`AUTH_WRITE_SCOPE`,
   `admission/engine.py:2499`).
2. **Consumers.** A search of `src` finds two direct callers of `covers_outputs`:
   - `_qualifies` (`workflow.py:1502`);
   - the item review term (`items.py:826`).

   `covers_judged_content` has two callers, `items.py:1190` and `workflow.py:1507`. No other reader of
   `frame.changed` takes part in coverage: what remains is in the `W` owner itself (`judgment.py:754,764,770`) and in
   frames internals (`frames.py:297`). No production code composes a review's content minimum (only `support.py:88`
   for claims and `conformance.py:248` for checks), so no Dispatcher or Admission minimum is left on the delta.
   Mutants confirm both consumers (below).
3. **Fixtures.** No expected value or assertion changed. The diffs change only how fixtures build a review's basis:
   - `test_routes.Flow.review`;
   - `test_gate_lift_l9c_derivation.MemPartFlow.part_review`;
   - `test_gate_lift_l9c.ItemLevelBuild.part_verdict`;
   - plus an optional `part0_scope` parameter in `test_gate_lift_l8b.partition_spent`, default preserved.

   `_scenario.retained_output_units` builds the retained units from the before/after views of admitted integrations,
   using only the producing-context and scope-resolution owners. It never calls `judged_content` or the coverage
   helper, so it is independent of the code under test.

   One caveat: its empty-scope branch returns every same-key output. That copies F-W2's over-inclusion into the fixture
   minimum, and the fixture's own comment says so openly. This is harmless under §4.2, since extra reads are
   permitted. But it means these fixtures cannot detect a repair of F-W2. They need to be revisited in that task.
4. **New tests** (`test_gate_lift_f_w1.RetainedWork`, 5 tests):
   - They run through signed Admission and the real scratch publisher. An authenticated CHALLENGE plus an attested
     UPHELD adjudication reopens the part.
   - The empty re-dispatch with a contract-only basis is Astra's counterexample, and gives the right results:
     `covers_outputs` F, `_qualifies` F, REVIEW(X) OPEN, integration REJECT with `OBLIGATION_PREDICATE_UNMET`. A
     separate unpublished trial shows the item review term at 0 and the part OPEN.
   - The full-coverage control, the partial negative and positive, and the containment case (a `notes` entry covers
     the retained `notes.a`; a later foreign move leaves coverage true and reopens the part through currency) all hold.
   - The expected `W` is declared from explicit bytes and views (`records` at its integrated revision; `notes` and
     `notes.a` from the frame view), not from `judged_content`.
5. **F-W2.** Confirmed independently; my judgment is in its own section below.
6. **Regressions.** The full suite and the merge into `claude/l9e-r8` both pass (see Executed evidence).

## F-W2 judgment

**Real.** `Judgments._transformation_work` (`judgment.py:755`) contains `scope = list(entries) or None`. This turns a
derived empty task write scope into `None`, and `_scope_units` (`judgment.py:69-88`) states that `None` "means every
unit; an empty scope holds none".

The producing-context owner derives the part's share `()` with a non-`None` key (`context.py:42`, `_derived`). With
that, the work changes selected by the item's shared key, including the sibling part's, all enter `W`. That is
contrary to:
- Manual §5.10 (b): "the scope is the task's write scope"; "content in the scope that the work never changed ...
  is not judged as this work";
- the register's §5.10 (a) REPLACE evidence: "no over-exclusion by same-key work in another scope".

It is also inconsistent with the item path, where L9c-R3 chose "no `None` fallback"
(`SSDS-8.0-G2-L9C-DETAILING-DRAFT.md:267-274`). It is non-monotone too: a share `{notes}` judges only notes, but a
share `{}` judges every sibling output.

**Executed consequences** (`claude-check-fw2-probe.py` on the candidate, L9c `parts_integrated`: part 1's share is
`[]`, part 1 writes nothing):
- **Judged content.** `W(part1 review) = {(records, sha256:d6cd…)}`, the same as `W(part0 review)`.
- **Judge exclusion.** `judged_authors(part1 review)` holds part 0's producing session, so part 0's producer cannot
  judge part 1 (over-exclusion).
- **Adverse reach.** `same_work(part1 review, part0 review)` is True and
  `reaches_target(part1 review, REVIEW, {transformation: x0})` is True. An adverse review of the empty part would
  therefore object to part 0's passing review and reach part 0's target. With a correct empty `W`, the accepted
  empty-scope rule (catalogue §5.10 reach row, kept by the register) limits it to its own target.
- **Liveness and currency.** After part 0's output is moved by a foreign push and part 0 is reworked
  (`reintegrate_part0`), `supports_integration(part1 review, head)` is False and the parts read
  `[DISCHARGED, OPEN]`. The empty part reopens only because a sibling's out-of-scope output moved.
- **Coverage.** The empty part's review must also cover the sibling's content. This is the failure 8a0fcd26 showed
  in its own sweep.

**The repair is not local.** I tried two one-line repairs on copies:
- `fw2-keyed`: `scope = list(entries) if key is not None else None`;
- `fw2-plain`: `scope = list(entries)`.

With `fw2-keyed`, part 1's `W` becomes `∅`, which is correct. But `_authors_of` (`judgment.py:676-681`) returns
`frozenset({UNKNOWN})` for an empty set of pieces. So `judged_authors = {UNKNOWN}`, `nonind` is True, `_qualifies` is
False and REVIEW(X) stays OPEN (`claude-check-fw2-probe2.py`). Part 1's integration is then refused
`OBLIGATION_PREDICATE_UNMET`, so the L9c premise history fails during setup. In other words, an empty-scope part could
never be discharged by an agent reviewer.

The Manual's literal authorship rule ("unknown where any piece has no admitted producing record") gives `∅` for an
empty `W`, which would make independence vacuous. The code's fail-closed `UNKNOWN` is a separate D4 choice, and the
F-W2 repair depends on it. There is also a second owner question. `derived_context` cannot tell a derived empty scope
from an authored binding with no scope (`context.py:100`: `authored.get("write_scope") or ()`). A system or underived
binding that changes units (for example a principal) would get an empty `W` under `fw2-plain`, which fails open:
nothing to cover and no authors to be independent of. `fw2-keyed` avoids that only heuristically, through the key.
Full-suite counts: `fw2-keyed` breaks `test_gate_lift_l9c`, and `fw2-plain` breaks 33 modules, the artifact
excluded.

**Recommendation.** Repair F-W2 **separately**, not in this branch. It belongs to a different owner (`W` selection,
`judgment.py:755`, together with `_authors_of`'s empty case and possibly `derived_context`'s `None`-vs-empty
representation). It changes judge selection, reach and support, and it needs an explicit reading of how authorship
and independence work over an empty `W`. That reading is D4-resolvable from Manual §5.10 (b) and (f) if the owner
accepts the literal `∅`. Otherwise it is an owner decision in Stage S.

Tests that task would change:
- the L9c `parts_integrated` premise and everything built on it (l9c, l9c_derivation, f_w1, and l9e reruns, which
  import l9c);
- the empty-share fixture branch in `_scenario.retained_output_units`;
- the l8b, partition and routes histories with an empty share (see the mutant counts).

Until then, record F-W2 as a known defect in `W` selection that qualifies F-W1's closure. Under F1 it has no
real-ledger effect.

## Notes

- N1. **Two mutants survive the targeted and full suites.**
  - `no-rebase-map` drops the line mapping a rebase to its `X` in `covers_outputs`. No test exercises a coverage
    question asked under `X'` (the item review term passes `latest.transformation`, which can be `X'` after a rebase
    integration).
  - `head-frame` replaces the base frame with `frame_of`, the old reading. In the tested histories, `frame_of`'s
    integration-fixed `k-1` coincides with the base. Codex's moving-frame mutant (raw `s.n`) is killed, but movement
    while `X` is pending is not discriminated.

  Both lines of code are correct as written, and the consequence of the gaps is low (currency and
  `supports_integration` gate the same histories). A future test could add an `X'` coverage case and a
  pending-movement case.
- N2. **Live-review liveness.** No production code tells a live reviewer which retained pieces of `W` to read: the
  basis is mechanical minimum plus recorded reads, and the brief does not list `W`'s pieces. Under F1 no `X` exists
  on a real ledger, so this has no effect now. It needs to be revisited when F1 lifts, so that a live review of a
  re-dispatch can satisfy the repaired minimum.
- N3. **Disclosure.** Codex's own report states F-W2 accurately, and its disclosure of variants and evidence is
  thorough. Its claim that no expected value changed is verified by the diff.

## Executed evidence

Interpreter `/tmp/claude-1000/ssds-runtime-20261115/bin/python`; mutants in copies inheriting the environment
(`claude-check-mutants.py`).

- **Full suite on 286011a9** (`run-full.sh`): `files: 200, failed: 0`.
- **Merge into `claude/l9e-r8`.** A merge of `codex/f-w1` into a copy of `claude/l9e-r8` (274e0497) is clean (merge
  c568a4be in `$TMPDIR/l9e-merge`). `test_gate_lift_l9e_reruns` then gives `Ran 61 tests in 623.609s OK`. F-W1 does
  not break the reruns.
- **`git diff --check 8ad1ba73..286011a9`**: clean. There is no diff under `source/`, `dist/`,
  `PROTOCOL-RELEASE-STATE.yaml`, `orchestrator/docs`, `workplans/` or PEM.
- **Targeted mutants** (`test_gate_lift_f_w1` and `test_gate_lift_l4c`):

  | Mutant | Result |
  |---|---|
  | `delta` (baseline method restored) | killed: 2 fail (empty and partial negatives) |
  | `no-containment` | killed: f_w1 containment and l4c `test_a_composite_s_entry_covers_its_changed_part` |
  | `qualifies-old` | killed: 2 fail |
  | `items-old` | killed: 2 fail |
  | `no-rebase-map` | survives (N1) |
  | `head-frame` | survives (N1) |
  | `noop` | survives, as it must |

- **Full suite on four mutants:**
  - `test_fitness` fails in every copy, the `noop` copy included. This is an artifact of copying without `.git`: its
    `git ls-files` call exits 128. I discount it.
  - `no-rebase-map`: no other failure.
  - `head-frame`: no other failure.
  - `fw2-keyed`: also `test_gate_lift_l9c`, where the premise history's part 1 integration is refused.
  - `fw2-plain`: 33 further modules fail, among them briefs, conformance, frames, l4b-l9e, phase_e/f, routes and
    runs. So making the empty scope plain is broadly disruptive, which is consistent with the `None`-vs-empty
    ambiguity in the context owner.
- **F-W2 probes:** `claude-check-fw2-probe.py` (candidate) and `claude-check-fw2-probe2.py` (candidate and
  `fw2-keyed`), with the outputs quoted in the F-W2 judgment.

Mutation adequacy is bounded to these chosen variants.

## Not examined

- The real ledger, and the SD-234 operator inventory.
- Protocol suite and `run_models.py --seeds`: I relied on Codex's runs and did not rerun them.
- The full set of context, rebase and adopt combinations, and the merge-branch `X'` coverage path, which no test
  exercises (N1).
- Whether a relief exempts more because of an over-inclusive `W`.
- What the review brief shows of `W` (N2).
- Performance.
- Stage S questions SC-SX-1 and SC-SX-2.

## Required answers

- **Material findings.**
  - F-W1 PASS, with no blockers.
  - F-W2 is a confirmed, pre-existing defect in `W` selection (`judgment.py:755`). Its consequences are executed:
    over-inclusion of `W`, over-exclusion of judges, adverse reach into the sibling part, and the empty part
    reopening when the sibling moves. Its repair depends on `_authors_of`'s empty-to-UNKNOWN rule and on
    `derived_context`'s `None`-vs-empty, so I recommend a separate task.
  - N1: two surviving mutants (rebase mapping, pending-movement frame).
  - N2: liveness of the live-review minimum after F1 lifts.
  - No tools or agents beyond my own shell runs were launched.
- **Realized results, gate evidence, variants.**
  - No scientific results or gate evidence were produced. I ran software tests and diagnostics on synthetic fixture
    histories only.
  - I evaluated more than one code variant:
    - the candidate;
    - 9 mutant copies (`delta`, `no-rebase-map`, `head-frame`, `no-containment`, `qualifies-old`, `items-old`,
      `fw2-keyed`, `fw2-plain`, `noop`);
    - 1 merged tree (`codex/f-w1` into `claude/l9e-r8`).
  - I chose the mutants to falsify each claimed property and to size an F-W2 repair. None was selected as a product
    change.
