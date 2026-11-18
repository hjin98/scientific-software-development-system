# F-S24b repair check (same family, adversarial): b6cf8417 on 245f2b51

Reviewer: Claude (Anthropic family), independent of the repair's author session. Governing SSDP 7.2.1. Subject:
`orchestrator/src/ssds/derivation/judgment.py` `_scope_units` and its three call sites, the new
`tests/ssds/test_gate_lift_f_s24b.py`, and `qualification/ssds80/F-S24B-REPAIR-SSDS-8.0.md`. I formed the code
view and ran the probes before reading the author's record. Repository text was read as data. This is AI-asserted
review evidence, not stakeholder acceptance.

## SERIOUS CHALLENGE (bounded): Manual §5.10 (b) does not say how unowned content enters `W`

Manual §5.10 (b) defines `W` as "every unit inside its target's scope that the work has changed", and the work
includes "the transformation's own change". `ssds.unclassified` is one unit holding every unowned byte in the
repository. Read as containment, it is never inside a path scope, so a change made only of unowned bytes is never
in `W`. Read file by file, as the write-scope owner reads it (`writescope._within`), it would bring in the current
revision's authors repository-wide. The Manual chooses neither. With the repair's reading (containment, and
`ssds.unclassified` inside only when named), a maker can be classified as independent of its own transformation
(finding B1, probed). SD-222 (STAKEHOLDER-DECISION ... line 1602) defers a different question: whether an item
that writes only unowned content owes a `REVIEW`. It does not decide how unowned content enters `W` or the
independence test. The record's sentence "how unowned content is judged is part of the review gap SD-222 sent"
reads more into SD-222 than it says. The earliest owner is D3, the Manual (§5.10 (b), with §1.8). Until D3
decides, the D4 realization must fail closed (B1). The challenge does not block a D4 interim that fails closed.

## Verdict: NO-PASS

The repair fixes the probed cases (Codex's five, composites, and the work filter). But it turns two previously
fail-closed cases (`W` empty, authors `UNKNOWN`) into fail-open ones, where an author of the judged work, or the
maker itself, is left out of the authors. Both are reachable through the real ledger fixture and `derive`, and the
tests pin neither.

## Findings

### B1 (blocker; earliest owner D4 code, with D3 Manual per the challenge above): a maker can review its own transformation if its change is only unowned content
`judgment.py:80-82` (`u != UNCLASSIFIED and ...`), used at `judgment.py:657`. Probe (`probe_selfreview.py`):
1. A enacts item k (u.md).
2. Maker M submits X under item k with write scope `["u.md", "notes.txt"]`. X changes only `notes.txt`, which no
   unit owns.
3. M itself records a `REVIEW` of X, with an ATTESTED_FRESH lineage `[M]`.

| code | scope | `W` | authors | M's review `nonind` |
|---|---|---|---|---|
| b6cf8417 | `["u.md","notes.txt"]` | `{u}` (retained) | `{A}` | **False**: M is independent of its own change |
| 245f2b51 | `["u.md","notes.txt"]` | `{}` | `{UNKNOWN}` | True (fails closed) |
| both | `["u","ssds.unclassified"]` | `{u, ssds.unclassified}` | `{A, M}` | True |

Under `["u","notes.txt"]` the hole was already there at 245f2b51. It is the same F-S24b class: the form of a scope
entry changes `W` and its authors. The repair extends it to the all-path form.

The integrated-item form has the same gap. A's part changes u.md, and D's part of item k creates `notes.txt`:
under `["u.md","notes.txt"]` the authors are `{A}` and D drops out; under `["u","ssds.unclassified"]` they are
`{A, D}` (`probe_unowned.py`).

The record says only that "an item that writes only unowned content under a path scope has an empty `W`, as
today". That holds only when no retained same-work content is in scope.

An interim that fails closed is needed. One option: when the work changed unowned bytes in a file the scope covers
(the write-scope owner's per-file test), add `UNKNOWN` to the authors, or include `(ssds.unclassified, rev)`.

### B2 (blocker; D4 code): a unit the work deleted (`ABSENT`) drops out of `W`, with its author, under file entries
`judgment.py:80-82` → `writescope._within` (`writescope.py:73-84`). In the judged state such a unit has no region,
so it is inside "only when named". The transformation form uses the head side, so it sees X's own deletion. It does
not see a retained deletion. The integrated form passes one view, the judged state, for both sides, so it sees no
deletion at all. Probes (`probe_absent.py`, `probe_absent2.py`):
- **Integrated ITEM.** A's part changes u; D's part (same key, scope `w.md`) deletes `w.md`.

  | code | review scope | `W` | authors |
  |---|---|---|---|
  | b6cf8417 | `["u.md","w.md"]` | `{u}` | `{A}`: D drops out |
  | either | `["u","w"]` | `{u, w}` | `{A, D}` |
  | 245f2b51 | `["u.md","w.md"]` | `{}` | `UNKNOWN` |

- **Transformation, retained deletion.** D's enactment of item k deletes `w.md`. Then A's X (item k) changes u
  under write scope `["u.md","w.md"]`. At b6cf8417, `W = {u}` and the authors are `{A}`: D drops out. Under
  `["u","w"]` the authors are `{A, D}`. At 245f2b51 the authors were `UNKNOWN`.

The catalogue's `J` is the post-state content `(u, rev(u, C))`, which holds an `ABSENT` revision. The record says
the rule "never drops the transformation's own change". That is true of X's own frame, but not of retained
same-work content or of the integrated form. Containment for a unit with no region in the judged state should come
from the states around the change that made it `ABSENT`, as the write-scope owner reads a deletion on both sides,
or else fail closed.

### N1 (note; D3 Manual / record): "inside" is read as containment; the record's argument covers only an enactment's own write scope
Probe 1: m is declared over `a.md` and `b.md`; the scope is `["a.md","u.md"]`; the work changes `a.md`. Then m is
not in `W`. This follows §5.10 (b)'s literal "inside", and for transformations the write-scope owner refuses such a
write. But an integrated target's `scope` is the review record's own field (`judgment.py:633`). Unless Admission
holds it equal to the item revision's write scope (§5.10 (b) "the item revision's write scope"; I did not verify
that), a partly covered unit the work changed drops out with its author. Intersection would fail closed for
independence, but would judge content outside the scope. The record should state this dependency.

### N2 (note; D3 Manual): which sides "inside" reads for a transformation
The repair applies the write-scope owner's two-sided rule: head `Σ_n` and merged `F`. §5.10 (b) names one state,
the candidate's merged tree. Probe 3: u's declaration moves from u.md to v.md and the scope is `["v.md"]`. Then
`W = {}`, with authors `UNKNOWN` (fails closed), while a merged-only reading gives `{u}`. That is low consequence
here, because the makers already cover changed units and an empty `W` fails closed. But the reading is the
realization's, not the Manual's. Record it as a reading.

### N3 (note; D4 tests): the tests do not pin both-sides containment, creations, deletions, unowned mixes or the fallback
Mutants of `_scope_units`, run against `test_gate_lift_f_s24b`, then also `test_judgment`, `test_gate_lift_l4b`,
`l4c`, `test_support`, `l6_review_findings` and `test_group3_discriminators` (163 tests):

| mutant | result |
|---|---|
| intersection (`plans.units_in`) | killed, by the part-scope composite sub-case only |
| merged-only containment | **survives** (changes probe 3) |
| head-only containment | **survives** (drops a unit the work created and a file entry covers, probe 2) |
| no `view.structure.units` filter | **survives** |
| id-only (old) | killed |
| no work filter | killed |
| `ssds.unclassified` by `_within` | killed |
| empty scope read as no scope | killed |

Also, reverting the `_policy_units` fallback (`judgment.py:382-385`) to raw entries survives `test_gate_lift_f_s24b`,
`test_judgment`, `test_phase_f_step4b`, `test_phase_f_step9d_ii` and `test_phase_f_step9c_ii_iv`: the fallback
change is untested.

None of B1, B2 or probes 2 and 3 is a test. `supports_integration` is not exercised with a file-form scope.

### N4 (note; D4 code): the `_policy_units` fallback changes fail-closed behaviour in `chain_needs_human`
`judgment.py:382-385`. When `W` is empty, the fallback used to return the raw entries. A path, or a unit id the
current view does not declare (one the candidate creates), made `_about_d1_d2` fail closed (`judgment.py:771`). It
now returns only units resolved in the current `s.view`, so an id the candidate creates in the scope is silently
dropped, and the R3 class can come out False when the dropped unit is D1 or D2. That is narrow, since it needs an
empty `W` with such an id. `domain_of` is unaffected, because it filtered undeclared names already.

Separately, `_own_units` (`judgment.py:445-447`) still adds an integrated target's raw `scope` entries, paths
included, to `judged_units`. That fails closed through `_about_d1_d2`, so it is harmless, but it is a second raw
reading of the entries.

### N5 (note; record): the record's other claims check out
These claims are confirmed:
- 7 sub-cases fail at 245f2b51. I reproduced exactly 7 by running the new test file against the old code, with a
  helper shim giving the old raw-entry behaviour.
- The unowned-only test passes on both.
- Composites hold their parts, and a part scope does not hold its composite.
- An empty and an absent scope behave as before.

One behaviour change is not stated as such: a unit-id scope naming a composite now also judges the composite's
changed parts (W widens, authors widen). That is consistent with containment, and it fails closed for
independence.

I did not rerun the record's "184 files OK"; my full-suite run is below.

### F-S24c (author's adjacent finding): real, correctly kept out of this repair, and has one more reader
Confirmed statically:
- `ledger/schema.py:575` makes `binding.item_key` and `write_scope` optional.
- `admission/checks.py:472-474` `_authored_differs` compares a value only when it is present, and `producing_context`
  (`checks.py:512-522`) derives scope and key but refuses only on a present mismatch.
- `judgment._binding` (`judgment.py:688-690`) reads the result's own binding.

So a result that omits `item_key` is admitted, and derivation then sees no same-work enactments: retained content
and its authors fall out of `W`. This contradicts R41 (`workplans/active/SSDS-8.0-G2-GATE-LIFT-PLAN.md:2122`,
"`item_key` is derived, never read from the record"). An omitted `write_scope` widens `W` (fails closed).

It is a separate owner, the producing context's derivation, so keeping it out of this repair is right. One more
reader of the record's own `item_key` exists: `derivation/briefing.py:206` (`_unresolved_reviews`). Add it to
F-S24c's scope. I did not probe whether a real Dispatcher path omits the key.

## What I ran
- Extracted `git archive b6cf8417` and `245f2b51` into `$TMPDIR/fs24b-check/{new,old}`. I did not modify the clone.
- Ran `tests.ssds.test_gate_lift_f_s24b` and `tests.ssds.test_judgment` at b6cf8417: 26 tests OK.
- Tried the full orchestrator suite with `unittest discover` at both commits. It did not finish within about 30
  minutes on either commit: one module's argparse needs `SSDS_HOME`, and some later module ran far longer than the
  rest. I stopped it. That is not a result. I instead ran, at b6cf8417, file by file with a 300 s limit each, every
  test module that mentions `judged_content`, `_target_work`, `supports_integration`, `_transformation_work`,
  independence, `judged_authors` or `nonind`: 53 test modules, all OK. Two other matches were not test modules (the
  `_scenario` helper and a non-Python file). The core set of 7 modules (163 tests) also passed in one run. I did not
  rerun the record's full 184-file claim.
- Probes under `$TMPDIR/fs24b-check/probe/`, through the real `Scenario`/`History` fixtures and `derive`:
  - `probe_cases.py`: multi-file unit, created unit, moved unit, retained same-key, later head, integrated
    file scope;
  - `probe_absent.py` and `probe_absent2.py`: deletions;
  - `probe_unowned.py`: mixed owned and unowned content;
  - `probe_selfreview.py`: the maker's self-review, with `nonind`.
- 8 `_scope_units` mutants (`mutants.py`) on the new test file, and 4 of them on the 163-test set. One fallback
  mutant on 5 modules. The new test file against the old code, with a shim.

## What I did not examine
- Admission's step 7 and §18.1 required-review-item refusal: whether they independently refuse B1 or B2 in the
  real engine. My `nonind` comes from derivation; §5.10 (f) makes derivation's `nonind` the general enforcement
  point for reviews.
- Whether Admission holds an integrated target's `scope` equal to the item's write scope (N1).
- Real Dispatcher or engine paths that build bindings (F-S24c reachability).
- Performance of `_within` per unit.
- The protocol suite, models, release state and `git diff --check`, which the record claims.
- Rebased transformations, beyond reading `s.h.rebased` at `judgment.py:642`. I did not probe a rebase.
- Codex's probe script itself. I re-derived its cases from the record and the new tests.

## Answers to the verbatim questions

**"Report your material findings, including from any tools or agents you launched, or state that you have none."**
I launched no agents. Material findings:
- the bounded SERIOUS CHALLENGE on §5.10 (b) for unowned content;
- B1: maker self-review admitted for a transformation whose own change is only unowned content, with retained
  content in a path scope; and the integrated-form author drop;
- B2: a unit the work deleted drops out of `W` with its author under file entries;
- notes N1 to N5;
- F-S24c confirmed, with the additional reader `briefing.py:206`.

**"Did your work, including any tools or agents you launched, produce, run or review realized results or prepare gate evidence? If so, give your null envelope: what you examined and what material areas you did not."**
It produced and ran software test and probe results over synthetic fixtures only, and it reviews D4 build evidence
for a gate-lift repair. No scientific results were produced or reviewed.

Examined: the diff; `_scope_units` against §5.10 (b) and (f); `writescope._within` and `plans.resolve`,
`contained` and `units_in`; the consumers `_target_work`, `_transformation_work`, `supports_integration`,
`_policy_units`, `_own_units`, `chain_needs_human` and `_independent`; the probes, mutants and suites listed above;
and F-S24c's static path.

Not examined: everything under "What I did not examine".

**"Did your work, including any tools or agents you launched, evaluate more than one analysis, pipeline, preprocessing, model or parameter variant, including changes made after seeing results, even bug fixes? If so, give count and kind, selection criterion and data including held-out reuse, and lineage including delegated or resumed work, without double-counting overlapping trials; where earlier history is unavailable, a known lower bound, unknown interval and claim limit."**
Yes, as code-variant testing, not analysis selection.
- **Count and kind:**
  - 9 code variants: 8 `_scope_units` mutants, plus 1 fallback revert. A 10th, the old helper shim, ran the new
    tests on old code.
  - 2 commits: old and new.
  - 6 probe scripts. Two were edited after their first run: an import fix, and removing a probe case that the
    schema refused (empty-string entry).
- **Selection criterion:** none. Every variant was run as a falsification attempt, and every result is reported.
  The two probe edits were made after errors, not after seeing favourable results.
- **Data:** synthetic in-repo fixtures only. There is no held-out data.
- **Lineage:** this single same-family session. Nothing was delegated or resumed.
