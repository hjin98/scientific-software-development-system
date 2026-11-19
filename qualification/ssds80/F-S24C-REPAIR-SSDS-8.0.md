# F-S24c repaired: derivation reads the producing context from its one owner

**Status: repair revision 1 on the scratch branch `claude/f-s24c`, for its same-family check; not integrated.**
Governing SSDP 7.2.1. Claude (Anthropic family) wrote the repair and this record on 2026-11-19, on `24653438`
(F-S24b integrated, gate-lift plan revision 176). It is AI-asserted build evidence, not stakeholder acceptance. The
finding is the author's, from the F-S24b repair
([record](F-S24B-REPAIR-SSDS-8.0.md#found-on-the-way-not-repaired-here)), confirmed statically by that repair's
same-family check ([report](F-S24B-REPAIR-CHECK-B6CF8417-CLAUDE.md), which added the briefing's reader). Earliest
owner D4: reading R41 already states the rule; no accepted text changes.

## The defect

Reading R41 (gate-lift plan §4.6): a submitted transformation's producing context `(write_scope, item_key)` is
"derived, never read from the record": from the bound item obligation's contract or partition share, and its item's
prose and fixed fields (§13.4), resolved at the stored envelope's issue position. A record's own
`binding.item_key` or `write_scope`, when present, must equal the derived values, else `REF_PRODUCING_CONTEXT`.
Admission built that (`admission/checks.py`, `producing_context`). Derivation did not. Five readers took the
record's own values:
- `derivation/judgment.py`, `_binding`: a transformation's write scope and work key for its `W` and same-work
  changes (`_transformation_work`), the work key of each earlier integration (`_key_of`), and the policy-domain
  fallback's scope (`_policy_units`);
- `derivation/items.py`, `retained_subjects`: the results carrying the item's work key;
- `derivation/briefing.py`, `_unresolved_reviews`: the results keyed by work key, for item-level reviews.

**Reachable on the production path.** Both values are optional in the schema (`ledger/schema.py`), and Admission
refuses them only when present and different. The Dispatcher's issued binding authors neither: a probe through a
real item obligation (`PlanLedger`, the plan fixture of `test_gate_lift_l3c`) admitted a result whose binding holds
only `envelope`, `item`, `lineage`, `lineage_class`, `obligation`, `role` and `task`. Admission derived its context
as `(("records.md",), <the item's key>)`; derivation read no key and no scope.

**The consequence.** With no work key, a judgment selects no same-work integrations, so retained content and its
authors fall out of `W`: the consequence of F-S24b, by another route. The accepted L7e case `STALE_RETAINED`
(`test_gate_lift_l7e`, `StaleRetained`) holds only because its fixture authors the key: without it, `X2`'s review
supports the integration it never judged, and the integrating request is not refused. With no write scope, `W` is
every changed unit, which widens it and fails closed. An item's retained subjects and the briefing's earlier
item-level reviews lose work found only by its key.

## The repair

- **One owner.** `derivation/context.py` holds the producing context's derivation, moved unchanged from
  `admission/checks.py`: the issue position, the re-attestation chain, the item obligation at that position, the
  authored-value comparison and the "nothing to derive" fallback (R41 revision 40). Derivation never imports
  Admission, so the owner sits in derivation, as `reattest.py` does for the `REVALIDATE` chain. Admission reads it
  through the package (`ssds.derivation.producing_context`), as the fitness rule F11 requires; the first full run
  caught a direct import of the module.
- **Admission's part.** `admission/checks.producing_context` keeps its signature. It adds only the pending request's
  binding: for a result whose envelope is not yet stored, the binding object whose digest matches the record's
  `binding.envelope` (`_pending_envelope`), as before.
- **Derivation's readers.** `derived_context(state, record)` gives an admitted submitting result's `(write_scope,
  work_key)`, or `((), None)` for a result that submits nothing. Judgment's `_context` replaces `_binding`, and the
  items and briefing readers call it. The briefing's key map is now its own method, `work_results`.
- **Cost.** An admitted record's context is a function of the ledger's prefix, so it is cached per state.
  `Workflow.historical` was already cached per history.

**Unchanged, by design.**
- Fixtures that bind obligations no state derives (`test_judgment`'s `History`, the `Scenario` flows) keep their
  authored context, per R41's "nothing to derive" rule. So the catalogue cases read exactly what they read before.
- **The binding grammar.** `ledger/schema.py` admits `binding.write_scope` only as unit-grammar names, while a
  contract's write scope may hold a prefix or a nested path. Derivation now reads the contract's scope, so the
  grammar no longer limits what a judgment covers: a task whose contract names such a scope simply omits the value,
  and Admission derives it. Widening the grammar, an in-place schema-1 change needing the stakeholder's
  confirmation, is therefore not needed for F-S24c, and is not done. The F-S24b record's grammar note is answered
  here.
- `_own_units` (an integrated target's raw `scope` entries) and N1 (an integrated target's scope not checked
  against the item revision's write scope, owed at L9) are not this repair's.

## Tests

`orchestrator/tests/ssds/test_gate_lift_f_s24c.py`, 6 tests:
- **`DerivedReaders`** (a real item obligation, `PlanLedger`): judgment reads the derived context and it equals
  Admission's; equal authored values derive the same context; the briefing keys a result by its derived key; a
  result naming another candidate has no context.
- **`UnkeyedStaleRetained`**: the accepted `STALE_RETAINED` case, run with results that author no work key, still
  refuses the integrating request `STALE_RETAINED`; and an item's retained subjects find `X1`'s integration by the
  derived key alone, with its obligation identities taken away.

**Discrimination.** Against `24653438`'s source, both `UnkeyedStaleRetained` tests fail: the review is submitted
("'review' not found in ()"), and the retained subjects are empty. The `DerivedReaders` tests name the new owner,
so they cannot run there; the mutants below stand in for them.

## Evidence

At revision 1, in the scratch clone (run logs in the untracked `scratch-c39-2026-11-17/f-s24c/`):
- the new module: 6 tests OK; `test_gate_lift_l4e_r41`, `test_gate_lift_l4e`, `test_gate_lift_f_s24b`,
  `test_judgment` and `test_admission_requests` OK;
- mutants (`mutants_c.py`, `mutants-c1.txt`, over the new module, `test_gate_lift_l4e_r41`, `test_gate_lift_l4e`,
  `test_admission_requests`, `test_judgment` and `test_gate_lift_f_s24b`): 10 of 11 killed, the no-op survives,
  every replacement applied.
  - Killed: judgment's context, key or scope read from the record; `_key_of` always empty; the items and briefing
    readers reverted to the record's key; the derivation never run; the authored-value check dropped; a
    non-submitting result given a context; the pending binding dropped.
  - **Survives, equivalent: `pending_always`** (the pending binding used even when an envelope is stored). Admission
    passes a pending object only when its canonical digest equals the record's `binding.envelope`; a stored
    envelope under that digest holds the same bytes, so the issue position read is the same.
- the full orchestrator suite, file by file: 185 files, none failed (`full-c1.txt`). The first run failed one file,
  `test_fitness` (F11, the direct module import above; `full-c1-f11.txt`); the mutants ran before that one-line
  import change, which touches none of their targets;
- release state coherent; the protocol suite OK, 3 skipped; models `seeds: OK`; `git diff --check` clean.

PEM stays cold: a first clean local defect in a reader, with no recurrence, migration or memory-bound plan. No D1
or D2 authority is read or changed, and no realized result is produced or reviewed.
