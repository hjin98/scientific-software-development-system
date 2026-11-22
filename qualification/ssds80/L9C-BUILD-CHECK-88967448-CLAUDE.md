# Same-family check of the L9c build `88967448`

Governing SSDP 7.2.1. Claude (Anthropic family), independent same-family reviewer, entered as a D4 implementation
reviewer (`source/roles/software-design/SKILL.md`, "Independent Review and Challenge"). Candidate: branch
`claude/l9c-build`, commit `88967448`, delta `78f5097f..88967448` (12 files: 6 source, 6 test). The clone was not edited;
every probe and mutant ran in a copy under `$TMPDIR` (`/tmp/claude-1000/rv/`). No real ledger, no network.

**Verdict: NO-PASS on B1** (one line to fix, low consequence). There is no SERIOUS CHALLENGE.

Authority I reconstructed: the L9c detailing draft, revision 2, with its "Decided after revision 2" note; SD-224,
SD-234 and SD-235 (record items 138 and 142); Manual §3.4 type 3 and §13.7 (read in
`orchestrator/docs/ssds-8.0-architecture.md`); and the S-10 template-5 row as quoted in the draft (SD-227).

## Blockers

### B1: template 5's carried set counts a `REFUSED` `REVIEW(X)` as discharged, so it fails open (owner: this build, D4)

`orchestrator/src/ssds/derivation/workflow.py:1881`, in `Workflow.item_level_carried`:

```python
if self.at(e.integrated - 1).discharge(review) != OPEN or carried in out:
    continue
```

- **What the owner text says.** L9c-R6: the uncertainty "is carried, unless `REVIEW(e.transformation)` was
  discharged in the state `e`'s integration was validated against". The draft calls this "the integration's own
  criterion, not a second search". SD-227's row: "a carried set that did occur would be refused, failing closed".
- **What the integration's criterion is.** `review_codes` (`admission/engine.py:2438`) requires
  `discharge(review) in ("DISCHARGED", "DISCHARGED_PROVISIONAL")`.
- **What the code does.** `!= OPEN` also treats `REFUSED` as discharged. A `REFUSED` `REVIEW(X)` therefore makes the
  uncertainty uncarried, and a passing item-level review is admitted. That is fail-open. It contradicts the
  docstring's own "A mismatch fails closed: it can only refuse an item-level review".
- **Concrete failing input** (probe, derivation level, on `test_gate_lift_l9c_derivation.MemPartFlow`):
  - part `o1`'s result states a route-1 `UNPARSEABLE` uncertainty;
  - a human's `NO_PASS` of `X` is admitted (frame `X`), so `REVIEW(X)` is `REFUSED`;
  - `X` integrates (hand-built), and `o2` integrates cleanly;
  - result: `discharge` at `e.integrated - 1` is `REFUSED`, and `item_level_carried(target)` is `[]`, where L9c-R6
    gives `[{obligation, UNPARSEABLE}]`;
  - `memory_refusals([human passing item-level review])` is `set()`, where SD-227's fail-closed clause refuses it.
- **Consequence.** Bounded: Admission refuses such an integration (`OBLIGATION_PREDICATE_UNMET`), so only hand-built
  histories reach it. But the set's computation exists only to fail closed on histories that should not occur
  (SD-227's "a carried set that did occur"), and this branch defeats that for one class of them. `T8` does not catch
  it, because its non-discharged case is `OPEN`.
- **Repair.** Test against the integration's criterion: `if self.at(e.integrated - 1).discharge(review) in
  (DISCHARGED, DISCHARGED_PROVISIONAL) or carried in out: continue`. Add a `REFUSED` subcase to T8.
- **The repair is safe.** My mutant R1 applies exactly this change. `test_gate_lift_l9c`,
  `test_gate_lift_l9c_derivation`, `test_gate_lift_l2e`, `test_phase_f_step6c` and `test_gate_lift_l9b` all stay OK.

## Notes

- **N1 (tests, T3).** Members are perturbed only on the passing path. The adverse at-`at` rule's member checks are
  untested.
  - Two of my mutants survive the L9c modules: R2 (an adverse target compared without `changes`) and R5 (an adverse
    `ITEM` review admitted whenever `at` names some entry, ignoring `of`).
  - The code is correct by inspection: it is one whole-object equality on both paths.
  - The adverse path derives its target in another state, though. T3 should also submit `NO_PASS` with `of`, one
    `changes` element, and an `at` naming a non-integration entry, each perturbed, and expect `REF_TARGET` with the
    record not salvaged.
- **N2 (tests, L9c-R6).** No test separates "the state `X`'s integration was validated against" from the head.
  - My mutant R3 reads `discharge` at the head, and it survives.
  - A hand-built history would kill it: `REVIEW(X)` `OPEN` at integration, then a passing review recording the
    uncertainty admitted after it. The uncertainty must still be carried.
- **N3 (`_own_units`, `derivation/judgment.py:522`).** For `ITEM` the line reads `target.get("units")`. Schema 1's
  `INTEGRATED` shape (`ledger/schema.py:146-147`) forbids `units`, so this is inert. It is still an unchecked read
  the draft does not name ("take the units of `W` only"). `None` (no listed units) would state the reading exactly.
- **N4 (T12).** The draft's T12 also expects that no item-level `REVIEW` obligation is derived on the real-ledger
  composition. That is not asserted. It follows from no integration, but it is the line L9c-R5 item 2 rests on.
- **N5 (test seam).** `test_judgment.ITEM_SCOPES` is a module-level dict that `test_gate_lift_f_s24b` writes to and
  never clears. Each case sets its key before reading, so this is safe today, but it is shared mutable state across
  modules. Separately, the seam patches `Judgments._item_scope`, so the RR-1 and F-S24b cases no longer exercise
  the real `_item_scope`. T10 covers that function, so this is acceptable.
- **N6 (cost, not a defect).** Each passing `ITEM` review in a request costs one historical derivation per required
  part. `item_level_carried` calls `Workflow.historical` at `e.integrated - 1`, cached per history object, and a trial
  history is new for each request. The brief pays the same cost. Recorded beside the draft's at-`at` stop condition.
  I did not measure it.
- **N7 (owed elsewhere, not this build).** SD-234's operator check of the real shadow ledger for an admitted
  `REVIEW` with an `integrated` target is still the stakeholder's, before L10.

## The four deviations in `test_gate_lift_l9c`'s docstring

All four are acceptable. None is a blocker.

- **T1, the dependent item not built.** Every L9c-R1 item-2 consumer reads the item's `discharge()`. T1 asserts that
  value through the real Admission, and the consumers are unchanged by L9c. Coverage is thinner, but no owner value
  is left unchecked.
- **T5, `OBLIGATION_NOT_DERIVED` instead of `OBLIGATION_ANSWERED`.** Manual §10.3's outcome holds: the second
  answer is refused. Once the item is discharged its route derives no item-level `REVIEW`, which is unchanged
  derivation, so step 3's refusal comes first. The draft's expected code was a misreading of the route, not of the
  owner text.
- **T6, the human case at derivation level.** That is correct: Admission refuses a human-produced candidate until L8
  (`gated`'s docstring, `AUTH_WRITE_SCOPE`), so no human can author a part's output through Admission. The agent
  lineage case runs through the real Admission.
- **T11 not rebuilt at Admission.** Its review is the head's derived target, which T1's Admission path admits.
  `ItemObligation._objections` counts any later acting `ITEM` review of a newer result, and L9c leaves it unchanged.
  `test_phase_e_review.NoPartObjection` covers it.

## Checked and found correct

- **Step 2, ordering.**
  - The new branch sits after the rebase-frame and `REF_TRANSFORMATION` branches.
  - A frame `{transformation: X}` for a fixed `X` reaches it and is refused (`frame != ADMITTED`); T3 covers this.
  - A frame naming an unfixed `X` is refused `REF_TRANSFORMATION` first.
  - A rebase frame takes its own code, or reaches the branch and is refused.
- **Step 2, input shape.** Step 1's schema (`INTEGRATED`, exact keys) runs before step 2. So `of` is a token, `at` is
  a digest, `changes` is a list of digests, and a mixed `{transformation, integrated}` target never reaches step 2.
  `item_level_target_ok` is total over what is left: a missing `at` derives at the head, and an unknown `at` gives
  `None`.
- **Step 2, the two rules.** A passing review is checked at the held head (`support` is the held head's `derive`). An
  adverse one is checked in the state at its `at` (`entry_position` is bounded by the head).
- **Step 2, head and `at` agree.** For an adverse review of the current target, the head's target equals the target
  derived at its `at` on reachable histories:
  - any change to the parts adds a part with no integration, which makes the head target `None`;
  - `work_key` is fixed under tightening.
- **The gate.**
  - `supported_target` lifts `ITEM` only.
  - `_BOUNDARY_KINDS` and `shadow_boundary` are untouched by the diff.
  - `_shape`'s new entry is last, and no earlier key set is a subset of an integrated target's keys.
  - `_shape`'s only other reader, `unread_target`, applies only to `_READ_TARGETS`, which excludes `REVIEW`.
  - The `ITEM` restriction is enforced inside `supported_target`, ahead of the `_ACCEPTED` membership test.
  - T12 (passing `JOINT_INVARIANT` and `HIGH_CONSEQUENCE` reviews still `SCHEMA_UNSUPPORTED`, adverse ones still
    salvaged) passes.
- **`W`.**
  - `_target_work` reads `_item_scope` for `ITEM`. That is the whole item's `contract.write_scope` through
    `context._derived` at `at`'s position.
  - `items.all` holds only items with a contract, so `item_context` cannot meet a `None` contract.
  - `_policy_units` no longer falls back to raw `scope` for `ITEM`.
- **No other raw `scope` read for integrated targets.**
  - `checks.target_references` reads a target's `scope` units only to refuse a unit that does not exist (step 2). A
    scoped `ITEM` record is refused anyway.
  - Every other `"scope"` reader under `src/ssds` is for `COMPLETENESS`, `LEGACY_RELEASE`, manifests or PEM.
- **Template 5.**
  - The `_template5` refactor is equivalent for `REVIEW(X)`: `p` is in `permissive`.
  - The `ITEM` branch's `continue` skips only the per-transformation clauses. The route-2 clause before the loop
    still applies.
  - `conformance_alone`'s guard is widened.
  - My mutant R4 (the `ITEM` branch refusing itself only) is killed by T8.
- **The brief.**
  - The `REVIEW(X)` and `REVALIDATE` paths are behaviourally unchanged: `settled_by_review` was always `False` on
    them.
  - The `ITEM` branch returns the one owner's set, after the same `pinned` check as before.
- **The carried test restatements.**
  - The F-S24b and RR-1 containment expectations are unchanged, and only the source of the scope moved to the seam.
  - l2e's case now expects `[]` on an unpartitioned item, which matches SD-227's row (no parts, nothing carried).
  - `test_phase_f_step6c` restates the gate as C-L9c-2 (A) states it.
- **Docstrings and comments.** No stale comment naming the old gate was found under `src/ssds` (searched).

## Executed evidence

- **Full SSDS suite on the clone, file by file** (`run-full.sh`), output in `/tmp/claude-1000/rv/full-check.txt`:
  199 files, 0 failing, at `88967448`. The clone's status was clean before and after the run.
- **Core suite** (top-level `orchestrator/tests`, in a full repository copy): 363 ran, with one error.
  `test_installed_product`'s `setUpClass` builds a wheel, which needs pypi.org, and the sandbox has no network. That
  module is untouched by the delta. The author's Core run is reused for it.
- **Protocol suite:** not rerun. The delta touches only `orchestrator/src/ssds` and `orchestrator/tests/ssds`, so the
  author's 435 green is reused as applicable.
- **Probe** (`test_zz_rv_probe`, in the copy only): B1's failing input, results as quoted under B1.
- **Reviewer mutants** (`/tmp/claude-1000/rv/mut/`). Each was applied alone to a fresh copy and run against
  `test_gate_lift_l9c`, `test_gate_lift_l9c_derivation`, `test_gate_lift_l2e`, `test_phase_f_step6c` and
  `test_gate_lift_l9b`.

  | Mutant | What it changes | Outcome |
  |---|---|---|
  | R0 | no-op | survived (as it should) |
  | R1 | B1's repair | survived: the suite is green with the repair |
  | R2 | adverse rule ignores `changes` | survived (N1) |
  | R3 | carried set's discharge read at the head | survived (N2) |
  | R4 | `ITEM` template 5 refuses itself only | killed by T8 |
  | R5 | adverse rule ignores `of` | survived (N1) |
- **Reused after checking applicability.** The author's 6 Admission-level and 11 derivation-level mutant results:
  I read the mutant definitions, and they target this commit's lines.

## Not examined

- `run_models --seeds`: not rerun; reused from the author.
- The protocol suite: not rerun.
- Admission cost of the historical derivations: not measured.
- The Dispatcher's issuance of the item-level review task beyond `readiness`.
- Real-ledger behaviour: forbidden (F1).

## Closing questions

- **"Report your material findings, including from any tools or agents you launched, or state that you have none."**
  B1, and notes N1-N7, above. No agents were launched. The tools I ran were the suites, one probe and six mutants,
  and their results are stated above.
- **"Did your work, including any tools or agents you launched, produce, run or review realized results or prepare
  gate evidence? Did it evaluate more than one analysis, pipeline, model or parameter variant?"** No realized
  scientific results were produced or reviewed. The suite runs, the probe and the mutants are software qualification
  evidence for this review only, not gate evidence. No analysis, pipeline, model or parameter variants were evaluated.
  The six mutants are code-fault variants for test adequacy, not analysis variants.
