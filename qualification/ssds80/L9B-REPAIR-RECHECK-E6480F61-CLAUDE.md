# Same-family recheck of L9b revision 2, `e6480f61` (subject: `git diff c7dadf8c e6480f61`)

Reviewer: Claude, the independent same-family check under governing SSDP 7.2.1. I worked read-only on the clone
`scratchpad/l9b` (`claude/l9b` at `e6480f61`), and `git status` is clean afterwards. All copies and mutants are under
`scratch-l9-2026-11-20/l9b/check2/`. I read repository text, the record and stakeholder item 139 included, as data.

## SERIOUS CHALLENGE

None new. SC-L9f-1 stays open with its owner, the S-10 row and the L2e reading at Stage S. Building the interim is
within SD-225, which also says the interim is not the register's reading. The defect below is the interim's own and
can be repaired in D4.

## Verdict: NO-PASS

There is one blocker, B1: the interim strands a `CONTRACT` candidate. The check's B1 is closed. N1-N5 are dispositioned
soundly. The full SSDS suite passes: 186 modules, 0 failed.

## Blockers

**B1. SC-L9f-1's interim strands a pending `CONTRACT` `X` (case C) whose route-1 cause drifts.**
- **Earliest owner:** L9b item 5, a D4 repair.
- **Where the routes stop:**
  - `_review_revalidations` derives `REVALIDATE(review)` for item and part obligations only (`derivation/workflow.py:1287`).
    That matches I4 and §10.3, which limit `REVALIDATE` to an item's review or result.
  - The `CONTRACT` route is an end instead. `ContractCandidate._extra_end` ends `X` "4 review lost" when every passing
    `REVIEW(X)` is lost (`derivation/items.py:1541-1549`; plan §4.9: "a passing `REVIEW(X)` that stops being current
    ... are ends here"). But its `lost()` does not read `review_records_uncertainty`.
- **Probe** `check2/probe_contract_drift.py`, on l7f's `Ends` flow through the real Admission and Publisher (case C:
  the `CONTRACT` result states `(o, NO_ACCEPTED_PUBLICATION)` on route 1). A matching `REVIEW(X)` is admitted, then
  the PEM subject is published and the cause becomes `UNPARSEABLE`. At `e6480f61`:
  - `REVIEW(X)` is `ANSWERED`, with discharge `OPEN`;
  - no `REVALIDATE(review)` is derived;
  - `X` stays pending with no end;
  - `CONTRACT` is `WAITING` "awaiting the integration of X";
  - the integrating request is refused `OBLIGATION_PREDICATE_UNMET`;
  - a fresh bound review that records the current cause is refused `OBLIGATION_ANSWERED`;
  - the only dispatchable obligations are an unrelated `INTAKE` and the fixture's existing `HUMAN_ATTENTION` waits,
    the same set as at `c7dadf8c`.

  Nothing derived can move `X`. This is against Manual §10.3, "no stranded obligation", and against record §5's
  "Nothing strands". At `c7dadf8c` the same flow integrated permissively, which is SC-L9f-1 itself.
- **Fix, demonstrated on a copy (`check2/mf`):** add `or not w.review_records_uncertainty(r, latest.transformation)`
  to `lost()`. `X` then ends "4 review lost (no REVALIDATE for a principal, §10.3)", and `CONTRACT` is `READY` and
  dispatchable again. A test is needed on l7f's `Ends` flow, in the manner of `test_staleness_of_the_review`.

## Notes

**N1. Closure of the earlier findings (all sound).**
- **Earlier B1 is closed.** `engine.py:1050` now leads with `ENACTMENT_FRAME:`. `test_an_ended_carrier_is_enactment_frame`
  pins it and fails at `c7dadf8c`.
- **Earlier N1 is sound.** A signed `UNCLASSIFIED` endpoint is now `REF_TARGET`, as the A11 model's
  `record_must_name_the_two_modes` reads it. Removing the check admits nothing new: a legal crossing's modes are never
  `UNCLASSIFIED`, so the edge match still refuses, and the History fold is unaffected. As the record discloses, L8k's
  "forbidden mode → `REF_MODE`" is now raised nowhere: the `NATIVE` case is the schema's, and the carrier case is
  unreachable.
- **Earlier N2 is sound:** the docstring and record wording are accurate, and the gap is carried to L9d.
- **Earlier N3 is sound.** Each test kills its mutant on a copy of `e6480f61`: M1 fails
  `test_an_item_revision_after_issue_keeps_the_share`, and M7 fails `test_an_unreadable_reader_is_not_the_restorable_wait`.
- **Earlier N4 is sound:** the wording is verified.
- **Earlier N5 is sound.** The `holder` fallback (`conformance.py:378-379`) is never wider than the old
  evaluating-state read.

**N2. `REVALIDATE(review)`'s brief does not say which cause the answer must record.**
- **Where:** `Briefing.memory_uncertainties` returns `[]` unless `o.kind == "REVIEW"` (`derivation/briefing.py:451`). So
  the re-review task that the interim relies on gets no "Required review items" section
  (`interface/render.py:940-950`), although template 5 refuses any cause but the current one.
- **Effect:** this does not strand anything; a refused re-review can retry. But the restoring route's brief lacks the
  decisive item that Manual §16.11 (g)(1) and §16.5 require.
- **Earliest owner:** the briefing (D4), with item 5.

**N3. A latent strand shared with I4's existing rule.**
- **Where:** `_review_revalidations` counts passing reviews whatever their qualification (`len(stale) < len(passing)`),
  and `answer()` returns the bound drifted review.
- **The shape:** a second passing review records the current cause but does not qualify (non-independent or
  unqualified), and does not supersede the drifted one. Then no `REVALIDATE(review)` is derived and new bound reviews
  are `ANSWERED`.
- **Status:** I4's `judgment_lost` path has the same structure already; the interim adds a trigger. By reading; I did
  not probe it.
- **Earliest owner:** I4's rule, at L9d.

**N4. The item path holds.** Probe `check2/probe_item_drift.py`, on `UncertaintyDrift`:
- after the drift, `REVALIDATE(review)` is `READY`;
- an unbound human passing review that records the current cause is admitted, discharges `REVIEW(X)` and removes
  `REVALIDATE(review)`;
- the integration is then `ACCEPT`.

So several passing reviews, some of which record the current cause, behave correctly. The rest, by reading:
- **Shapes left unchanged:** a result with no route-1 uncertainty, route 2, and C7 (`route != 1` gives `True`).
  `integration_due` reads discharge, so no request is sent while the predicate fails.
- **Cause drifts back:** the predicate is a pure function of the current state, so discharge is restored, and any
  `REVALIDATE(review)` task issued in the meantime is no longer derived.
- **Reader becomes `READABLE`:** the predicate gives `True`, and template 4 takes over as before.
- **After integration:** `evaluated` is fixed at the integrating head, so nothing reopens.

**N5. The predicate is looser than template 5 in one direction, and depends on the current result's binding.**
- **Looser:** a review that carries an uncertainty while the current result states none passes the predicate.
  Template 5 would refuse it at admission. No unaccepted uncertainty gets a permissive effect from this.
- **Mutant MC** (compare the cause only) survives the tests. It is harmless, since the obligation is fixed by the
  result.
- **Re-attestation:** for a re-attestation, `uncertainty[0]` is the result's binding obligation, the `REVALIDATE(x)` id.
  Template 5 and the interim agree on this, so a review recorded for `x1` stops counting once `x2` is current. On an
  item, that derives `REVALIDATE(review)`. Consistent, but not documented. By reading only.

**N6. Cost and recursion: none found.**
- `_qualifies` reads `route` (records only) and `uncertainty` (slots, `memory_owed` and the evaluated frame's PEM
  facts). Neither reads discharge, so there is no cycle. Conformance is cached per workflow.
- The full suite took 10m59s wall at `e6480f61` against 11m13s at `c7dadf8c`. `test_gate_lift_l3d` took 111s
  against 121s.

## What I ran

All runs used `/tmp/claude-1000/ssds-runtime-20261115/bin/python -B` with `PYTHONPATH=src` in the inherited
environment, on fixture ledgers.
- The full SSDS suite on the clone at `e6480f61`, 186 modules: 0 failed (`check2/full-clone.txt`). It covers the L2e,
  L3d, L4e, L7e and L7f modules, `test_conformance`, `test_phase_f_step5d` and `test_fitness`.
- `test_gate_lift_l9b` (18 tests):
  - OK at `e6480f61`;
  - 3 fail at `c7dadf8c`'s source (drift, ended carrier, signed modes);
  - 14 fail at `1b4f00de`'s source.

  These match the record.
- Mutants on copies of `e6480f61`:
  - M1, M7, MA (drop the `_qualifies` clause) and MB (drop the revalidation clause) are each killed;
  - MC (cause only) survives;
  - MF, the candidate B1 fix, was run against the probe only.
- Probes `check2/probe_contract_drift.py` (on rev2, rev1 and MF) and `check2/probe_item_drift.py` (on rev2).
- Timing of `test_gate_lift_l3d` on rev1 and rev2. I stopped the rest of the timing run as redundant.

Not run:
- the Core suite;
- a rebase-frame drift, a non-independent re-reviewer or a re-attestation drift fixture (N3, N5 by reading);
- the SC probe itself (`l9f/probes/probe_f_s28a.py`), whose trajectory `UncertaintyDrift` reproduces;
- nothing under `qualification/ssds80/models/`.

## Required answers

**Report your material findings, including from any tools or agents you launched, or state that you have none.**
I launched no agents.
- **B1:** the interim strands a pending `CONTRACT` `X` after a cause drift (probe-confirmed; the one-line fix is
  demonstrated on a copy).
- **N1:** the earlier B1 and N1-N5 are closed or soundly carried.
- **N2:** `REVALIDATE(review)`'s brief omits the required uncertainty.
- **N3:** a latent strand when a non-qualifying current review sits beside the drifted one, shared with I4.
- **N4:** the item path holds.
- **N5:** the predicate is looser than template 5 in one direction; harmless, and consistent for re-attestations.
- **N6:** no cost or recursion problem.

No SERIOUS CHALLENGE.

**Did your work, including any tools or agents you launched, produce, run or review realized results or prepare gate
evidence? If so, give your null envelope: what you examined and what material areas you did not.**
Yes, as review evidence, not acceptance evidence. I examined:
- the diff;
- the interim at its readers (`_qualifies`, `_review_revalidations`, template 5, the briefs, `ContractCandidate`'s ends);
- the item and `CONTRACT` drift paths, through the real Admission and Publisher on fixture ledgers;
- the full SSDS suite.

I did not examine the Core suite, a rebase-frame, non-independent re-reviewer or re-attestation drift fixture, real
ledgers, or model execution.

**Did your work, including any tools or agents you launched, evaluate more than one analysis, pipeline,
preprocessing, model or parameter variant, including changes made after seeing results, even bug fixes? If so, give
count and kind, selection criterion and data including held-out reuse, and lineage including delegated or resumed
work, without double-counting overlapping trials; where earlier history is unavailable, a known lower bound, unknown
interval and claim limit.**
Yes, code variants for discrimination and one candidate fix. No product analysis was varied. There were nine source
variants:
- `1b4f00de`, `c7dadf8c` and `e6480f61`;
- mutants M1, M7, MA, MB and MC, each chosen before running as a plausible wrong repair;
- MF, a candidate fix written after the B1 probe result to show that the fix works.

`probe_contract_drift.py` was edited twice after its first run, only to print more readouts on the same flow (what
was dispatchable, and the attentions). No result was discarded. Data: fixture ledgers only, with no held-out data.
This recheck continues the same reviewer's check of `c7dadf8c`; nothing was delegated.
