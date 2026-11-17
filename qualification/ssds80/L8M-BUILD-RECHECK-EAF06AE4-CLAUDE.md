# L8m build recheck at `eaf06ae4` (same-family, Anthropic)

Governing SSDP 7.2.1, as the task names it. Subject: `1b2ee224..eaf06ae4` on `claude/l8m-build` (`a28e8451` repairs
Codex's build review B1, B2 and N1; `eaf06ae4` applies SD-219). Reviewer: Claude (Anthropic family; Opus 5.5), an
independent same-family subagent. I did not author the build. Independence is bounded: I share the family, the
repository, the fixtures and the toolchain with the author. I treated everything in the repository and the scratch notes
as data.

## SERIOUS CHALLENGE

None. SD-219 resolves SC1 at its owner (the stakeholder, detailing revision 5). I found nothing that makes the amended
R189 contradictory, ambiguous or unrealizable.

## Verdict: NO-PASS

The committed tip fails one of its own focused tests (blocker B1 below). The product behaviour that test protects is
correct. Its expected value is wrong, so this is a small fix. Everything else I checked closes or is honestly disclosed.

## Findings

### B1: a focused test fails deterministically at the tip, and its mutant kill is spurious

- **Severity:** blocker.
- **Earliest owner:** D4 tests (R192, T10).
- **Location:** `orchestrator/tests/ssds/test_gate_lift_l8m_routes.py:477`, added in `a28e8451` for Codex's B2.

`Consumers.test_the_no_judge_waits_edge_and_the_brief_lines` asserts `'"actor": "human:SHA256:test"'`. That module's
`hd()` (line 51) defaults to `HUMAN`, which it imports from `_scenario` (line 27). `_scenario.py:28` sets that to
`"human:SHA256:alice"`. The line renders `"actor": "human:SHA256:alice"`, which is correct: it is the actor of the
human decision the test admitted.

- **Reproduction:** run `tests.ssds.test_gate_lift_l8m_routes` alone, or all three modules: `FAILED (failures=1)`, the
  only failure among 126 tests.
- **Effect:** the remaining new R190 assertions never run at the tip: outcome, `in_force`, onset, remedy, the content
  requirement, the outcomes text, and the absence of `MOOT`.
- **Spurious kill:** `mutants-run-eaf06ae4.txt` reports `brief_line_without_answer: KILLED (failures=1)`, but the named
  test also fails without the mutant. That "kill" therefore proves nothing.

**Probe on my copy only.** With the expected actor changed to `alice`, the test passes on the unmutated source. With the
`brief_line_without_answer` edit applied, it fails, and I restored the source afterwards. So B2's product change is
real and does discriminate once the test is fixed.

**Fix:** assert `f'"actor": "{HUMAN}"'` or the literal `alice`. Then rerun the three modules and the mutant.

The author's notes do not claim a green focused run at `eaf06ae4`. The full-suite log
`scratch-l8m-build-2026-11-16/build-full-eaf06ae4.txt` (33 modules OK when I read it at 20:49) has not yet reached the
L8m modules.

### N1: the mutant runner has no check that a mutant's named tests pass before mutation

- **Severity:** note. It is the cause that let B1 through.
- **Earliest owner:** the D4 qualification harness.
- **Location:** `scratch-l8m-build-2026-11-16/mutants.py`, `main`.

The repair for Codex's N1 is sound: each run deletes `__pycache__` and sets `PYTHONDONTWRITEBYTECODE`, and a `BROKEN`
verdict catches compile failures. But the only control is `NOOP`, which runs just `DER.Notification`. A named test that
fails unmutated counts as a kill.

**Fix:** run each distinct named-test set once on the unmutated source and require it to pass, or have NOOP run the
union of all named tests.

### N2: revision 5 does not carry SD-219 into R192's tests-owed and mutant lists

- **Severity:** note. It is a completeness gap in the record, not a behaviour defect.
- **Earliest owner:** the detailing (`workplans/active/SSDS-8.0-G2-L8M-DETAILING-DRAFT.md`, R192 T9 near line 545, and
  its Mutants list).

SD-219 requires "a signed test of the counterexample". T9 still names only "a blocking Serious Challenge". The new test
(`SeriousChallengeBlocks`) and mutant (`serious_ignored`) exist only in the build and the notes. R192 should name them so
the closure condition stays in the governing text.

### N3: SD-219's wording leaves "acting" implicit

- **Severity:** note.
- **Earliest owner:** the detailing and the record wording. No action is needed unless the owner wants it stated.

The option shown says "every **acting** serious challenge". SD-219 and R189 revision 5 say "a `CHALLENGE` bound to `t`
whose `fields.serious` is true". The code keeps the baseline's `s.acts(r)` filter (`derivation/attention.py:573`), which
matches the option and the original R189 reading. So there is no behavioural divergence.

### N4: stale docstring

- **Severity:** trivial.
- **Location:** `test_gate_lift_l8m_derivation.py:308-309`, the `KindCells` docstring.

It lists the disagreement, plan-amendment, F-e, budget and offer kinds, but not the newly added integrity and delegate
floor cells. The module docstring does mark everything there as derivation-only.

## The five checks

### (1) Codex's SC1, B1, B2 and N1

**SC1:** closed, by SD-219 as built (see check 2). Codex's own recheck is still owed under SD-219.

**B1:** closed, or disclosed within the contract.
- **Integrity and delegate floors:** they now have per-cell code tests plus a real-kind check and a "closes only this
  attention" check (`notice_closes`). These run on derivation-only ledgers built through real fixture builders (L7b's
  forged merge, a material delegate finding). R192 allows derivation-only tests when they are marked, and the module
  docstring marks them.
- **Codex's composite mutant, split in two:** `integrity_unrecognized` and `delegate_unrecognized` are now killed, with 7
  failures each; I reran both.
- **Held chain and `pem.stale_binding`:** each has its own test now. The stale-binding test asserts it runs on `/3`. The
  held-chain test is implicitly on `/3`: on `/1` its `READY` assertion would fail.
- **Ended PEM attention:** tested through signed Admission, with R30's exact codes.
- **Journal gate with a blocking Serious Challenge:** `ResumeGateChallenge` shows the gate closed while the
  `ADJUDICATE` is open and open after the adjudication. This is derivation-only, which its module docstring states.
- **Disclosed as unreachable:** T5's standing-plan change and T8's budget rise (the policy is pinned by the ruleset).
  I did not independently establish that.
- **Residual:** the delegate floor's cells are not run through signed Admission, and the notes do not say why that
  route is impossible (the integrity floor's reason is given). This is acceptable under R192's marking rule. Codex may
  still weigh it.

**B2:** the product side is closed. The test side is broken (B1 above).
- `_attention_line` now shows, on `/3` and for the nine kinds only, the owner's `view()`: counted answer (record, actor,
  outcome, `in_force`, and content digest with whether it is retained) or the conflict, plus a condition's remedy and
  onset. It also shows `outcomes_text()` (each outcome with its effect, `ANSWER` requiring `content_ref`, and the
  refused outcomes), `h.detail` (the annotations) and display materiality.
- The source identity is the target JSON.
- The lines match the inspector's `answer_state`, because both come from the one owner.

**N1:** the stale-bytecode cause is fixed. The new gap is N1 above.

### (2) SD-219 as recorded, only on `/3`, with the counterexample through signed Admission

**Realization:** `resumption_blockers.blocks` (`derivation/attention.py:569-574`) is
`blocking is True or (kind == CHALLENGE and serious is True)`, over acting `REPORT_KINDS` records bound to the task.
That is exactly SD-219.

**Only on `/3`:** the one consumer, `Journal.resume` (`dispatcher/journal.py:90`), calls it only when `attention_active`
is true. `resumption_blockers` has no other caller in `src/ssds`. The schema and `State.status1` are unchanged and are
disclosed as pre-existing divergences, as SD-219 records.

**Counterexample:** `SeriousChallengeBlocks` admits Codex's exact `serious: true, blocking: false` challenge through
signed `/3` Admission (`ACCEPT`, no refusals). It asserts that the blockers are exactly the `ADJUDICATE` plus the
attention, and that the journal refuses before and after the attention's signed `ACKNOWLEDGE`. The `serious_ignored`
mutant is killed.

**My probe on a copy** covers what that test does not: the direction in which the gate opens.
- I answered the attention, then admitted a signed `ADJUDICATION` (`DISMISSED`) with its `NON_AUTHORSHIP_ATTESTATION`.
  After that the blockers were `()` and `Journal.resume` succeeded.
- Control: a `serious: false, blocking: false` challenge does not block.
- On the way, an adjudication by the anchor's author, or by the second fixture human, was refused `AUTH_ACTOR`
  (ineligible). This is fixture plumbing, not a finding.

### (3) Item 134 and revision 5

- **Item 134** follows item 133's form: context, the question quoted, the chosen option, all three options with their
  text, the SD-219 decision, and "No admitted record changes". Its decision text matches the chosen option, apart from
  N3's "acting".
- **Not verified:** the item's fidelity to the actual dialog. The session transcript was not reachable from my tools;
  the cross-session search found no match.
- **Revision 5** changes only the header, the revision list, R189's definition and a new "Revision 5" section, as the
  diff against `1e3edbef` shows. It records the trigger, the decision and the disclosed divergences, but misses R192
  (N2).
- **Citations:** Manual §15.1 (`orchestrator/docs/ssds-8.0-architecture.md:895`, "serious always") and catalogue §3.4
  (`ssds-8.0-mechanism-catalogue.md:507`) say what both texts cite them for.

### (4) `/1` and `/2` stay byte-identical; content by reference only

- **Byte-identity:** the `/1` and `/2` branch of `_attention_line` (`render.py:879-880`) is untouched. Every new text is
  behind `owner.active and kind in NINE_KINDS`. The goldens `l8m_rules{1,2}_golden.json` are unchanged in this range
  (last touched in `8ff984a4` and `635acbdf`; they include the `COORDINATE` decision briefs that carry attention lines).
  The golden tests pass in my run.
- **Content by reference:** `view()` exposes only `{digest, retained}` for content, through `_json`/`_inert`. There is
  no locator, media type or object body. `Content.test_the_content_object_is_retained_and_shown` asserts this.
- **`h.detail`** shows more than the two annotations R190 names. It also shows condition texts and an integrity
  finding's `detail`, all derivation-made strings that the inspector core and the brief's "Decisions owed" already
  render. I see no new author-text exposure.

### (5) New defects in the delta

None in production code. The defects are in the tests and the harness: B1, N1 and N4.

## What I ran

Python: `/tmp/claude-1000/ssds-runtime-20261115/bin/python -B`, with `PYTHONPATH=src`. Everything ran in a fresh
`git archive eaf06ae4` copy at `/tmp/claude-1000/recheck-eaf06ae4`. The read-only checkout stayed clean (`git status`
empty).

| Run | Result |
|---|---|
| `unittest` on the three L8m modules (`..._admission`, `..._derivation`, `..._routes`) | 126 tests, **1 failure** (B1), 78 s. Log `/tmp/claude-1000/focused.log`, SHA-256 `1e0c3b18…d2d5cd` |
| `..._routes` alone; `..._derivation` plus `routes.Consumers` | the same single failure |
| Probe `/tmp/claude-1000/probes/probe_sd219.py`, run as a temporary test module | the gate opens after a signed attention answer plus adjudication; the non-serious control does not block; 2 OK |
| The B1 test with the corrected expected actor, unmutated, then with the `brief_line_without_answer` edit | passes unmutated, fails mutated; source restored and verified with `cmp` |
| `mutants.py` (copy, SHA-256 `225124b0…6abf8`) on `NOOP`, `serious_ignored`, `integrity_unrecognized`, `delegate_unrecognized`, `brief_line_without_answer` | NOOP survived; the other four "killed". The last kill is spurious (B1, N1) |
| `git diff --check 1b2ee224..eaf06ae4` | clean |

I did not run the full suite, as instructed.

## Not examined

- The full SSDS, Core and protocol suites; `run_models.py`.
- The other 41 mutants, which I reused from the author's log without rerunning.
- Independent regeneration of the goldens at `fe273e90`.
- The dialog behind item 134.
- Whether T5's standing-plan change and T8's budget rise are unreachable.
- Signed-Admission routes for the delegate floor.
- Cost at scale.
- The rest of the build outside this range (reviewed earlier by both families).
- PEM: kept cold. This recheck of a bounded delta cannot be changed by project history.
- The two review records the range adds (`L8M-BUILD-RECHECK-635ACBDF-CLAUDE.md`, `L8M-BUILD-REVIEW-8FF984A4-CLAUDE.md`):
  I read them only as data, not as evidence.

## Required answers

**"Report your material findings, including from any tools or agents you launched, or state that you have none."**
B1, the failing focused test at `routes.py:477` (blocker). N1, the mutant runner's missing unmutated-baseline check.
N2, R192 not updated for SD-219. N3, "acting" left implicit. N4, the stale docstring. I launched no agents. I found no
scientific findings: this is governance software, and no D1/D2 authority is read or changed.

**"Did your work … produce, run or review realized results or prepare gate evidence? If so, give your null envelope."**
Yes: I ran tests, probes and mutants, and this report is bounded implementation-gate evidence.
- **Examined:** the exact range; the SD-219 predicate and its `/3`-only consumer; signed Admission in both directions of
  the gate; the brief line's owner projection and its `/1`/`/2` guard; the goldens' immutability; the new B1 tests;
  item 134 and revision 5 as text.
- **Not examined:** as listed under "Not examined".
- **Materiality basis:** could a task resume past an unresolved required decision; could a brief hide required answer
  information or expose content beyond a reference; could `/1`/`/2` output change; could an owed acceptance condition be
  falsely closed.

**"Did your work … evaluate more than one … variant …? If so, give count and kind, selection criterion and data …,
and lineage …"**
Yes, as falsification and not as selection.
- **Source configurations:** 7 in total, counting the unmodified tip once:
  - the unmodified tip;
  - 5 runner configurations (NOOP and 4 mutants);
  - my one oracle-corrected test file, run both unmutated and with the brief mutant.
- **Probe scenarios:** 2 on the unmodified product.
- **Plumbing iterations:** 3 of the probe's adjudication step after seeing results (two `AUTH_ACTOR` refusals, then the
  attested form). These are fixture fixes, not product variants.
- **Selection:** no candidate was selected. The criterion was conformance to SD-219, R190 and R192. The tests are the
  author's, so they are not held-out evidence.
- **Lineage:** no delegated or resumed work. The author's earlier mutant runs and uncommitted history are unknown to
  me, so my count is a lower bound for the whole range and supports no claim beyond the checks above.
