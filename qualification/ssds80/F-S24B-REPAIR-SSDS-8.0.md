# F-S24b repaired: a work judgment's judged content under path-scoped write scopes

**Status: repaired on the scratch branch, checks below; not integrated.** Governing SSDP 7.2.1. Claude (Anthropic
family) wrote the repair and this record on 2026-11-18, on `245f2b51` (C39's closed round). It is AI-asserted
build evidence, not stakeholder acceptance. The finding and its probe are in
[C39's batch 9](GATE-LIFT-STAGE-S-ROUND-SSDS-8.0.md#batch-9-an-integrations-uncovered-paths-c39-s-24-raised-2026-11-17)
and [Codex Astra's check](C39-DECISION-CHECK-E68A4A88-CODEX.md) (F-S24b, high consequence, earliest owner D4).

## The defect

Manual §5.10 (b): a judgment about work "judges the content, in the state its target fixes, of every unit inside its
target's scope that the work has changed", and the authors of that content are whom the judge must be independent
of (§5.10 (f)). `derivation/judgment.py` built `W` as `work & scope`, with `scope` the raw entries of the task's
write scope (`_transformation_work`) or of an integrated target's `scope` (`_target_work`). A write-scope entry may
be a unit, a file or a prefix (`plans.resolve`), so a unit covered only by a file entry fell out of `W`, and its
authors with it. Codex's probe, through the real fixture and `derive`: under scope `["u.md"]` both target forms had
an empty `W` and `UNKNOWN` authors; under `["u.md", "v"]` a transformation review's `W` kept `v` and its author B
and dropped `u` and its author A.

## The repair

One helper, `judgment._scope_units`, now gives both target forms and the policy-domain fallback their units inside
the scope. "Inside" is the one write-scope owner's rule (`writescope._within`, the rule `AUTH_WRITE_SCOPE` and
conformance's write-scope template read): a unit is inside when the scope names it or its region is contained in the
entries' byte regions on both sides. So:
- a unit is inside whether the scope names it, a file holding it or a prefix above it;
- a scope naming a composite holds its members (they lie inside its region, as I2's coverage by containment reads);
  one naming a member does not hold the composite;
- the work filter is unchanged: a covered unit the work did not change is not judged and does not widen the
  authors (§5.10 (b)'s "content in the scope that the work never changed");
- no scope still means every unit, and an empty integrated scope still holds none, as before.

**Reading, for the review to check.** `ssds.unclassified` is inside only when the scope names it, as before. Its
write rule is per file and judges a change, not a content: its region is every unowned byte in the tree, so
judging it whole would bring in unrelated content and authors. How unowned content is judged is part of the review
gap SD-222 sent to a later Manual amendment batch, disclosed at L10. Until then an item that writes only unowned
content under a path scope has an empty `W`, as today.

**Why containment and not intersection.** The write-scope owner refuses a write to a unit not wholly inside the
scope, so every unit a transformation changes is inside by containment, and the rule never drops the
transformation's own change. Intersection (`plans.units_in`) would also take a composite whenever one of its parts
is named, judging content outside the scope.

## Tests

`orchestrator/tests/ssds/test_gate_lift_f_s24b.py`, six tests:
- Codex's five probe cases through the real fixture and `derive` (unit and file forms, both target kinds; the
  mixed scope keeps both authors), as assertions;
- a covered unit the work did not change is not judged;
- a composite scope holds its part, and a part scope not its composite;
- the helper's rule for a prefix and a nested path, which the ledger schema does not yet admit in a binding (below),
  and for no scope and an empty scope;
- unowned content is judged only when named.

Against the code at `245f2b51` seven sub-cases fail (the file forms, the mixed scope, the uncovered-unit case, the
composite scope, the prefix and the nested path); the unowned-content test passes on both, pinning the unchanged
behaviour.

## Evidence

At the repair, in the scratch clone:
- the new module: 6 tests OK;
- the full orchestrator suite, file by file: see `scratch-c39-2026-11-17/f-s24b/full-repair.txt`;
- release state coherent; the protocol suite 435 tests OK, 3 skipped; models `seeds: OK`; `git diff --check` clean.

## Found on the way, not repaired here

- **F-S24c (D4; static reading, not probed).** `_binding` reads `item_key` and `write_scope` from the submitting
  result's own binding. Reading R41 says `item_key` is "derived, never read from the record", and Admission refuses a
  binding whose values differ from the derived ones only when they are present (`admission/checks.py`
  `_authored_differs`). A result that omits them is admitted, and derivation then judges with no work key, so no
  same-work enactments, and with no scope, so every changed unit. Omitting the key would drop retained content and
  its authors from `W`, the same consequence as F-S24b. The fix belongs where the producing context is derived:
  one owner read by Admission and by derivation, not a second reading in `judgment.py`. Owed before L10, with a probe
  through a real item obligation first.
- **The binding grammar (Codex's prefix qualification).** `ledger/schema.py` admits a result's `binding.write_scope`
  and an integrated target's `scope` only as unit-grammar names (`list_of(is_unit)`), so a prefix or a nested path
  is refused there, while a contract's write scope may hold them. A task whose contract names such a scope cannot
  echo it in its binding; under F-S24c's current reading it omits it. This fails closed or widens `W`, never
  narrows it. Widening the grammar is an in-place schema-1 change, which needs the stakeholder's confirmation as
  SD-187 confirmed L8e's; it is best decided with F-S24c's repair.

PEM stays cold: a first clean repair of a local defect, with no recurrence. No D1 or D2 authority is read or
changed. The run is over synthetic fixtures; no scientific result is produced or reviewed.
