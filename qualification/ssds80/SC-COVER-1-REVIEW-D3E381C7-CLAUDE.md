# Independent Claude Opus 5.5 follow-up on A22 coverage

Claude returned a scoped technical **PASS** for `d3e381c785ca46c7c5167ae0fbe47f8dd8338a78`.
The source review upheld the fixes for interrupted deletion provenance and original admission-time coverage.
It found a frame-isolation defect in `_successor_edges` and identified signed evidence still owed before the
candidate is ready for freeze. It ran no tests and conferred no acceptance or integration authority.

The implementer verified the commit, its tree `79bfa8c69c2d63fccccf90cd1b933f98b4487243`, and its production
`orchestrator/src/ssds` subtree `fec480ac4d41fe9716be3e1a8eba9be54358274a` in the isolated clone. The original
log 61 hash was independently recomputed as `b73069b9a27eee07ea6d78bdfafcb35e7b851e6f01d47d1f8ba9caf8f77ac742`.
The mutually exclusive target shapes in `ledger/schema.py` (`TRANSFORMATION`, `INTEGRATED`, and `shape`)
reject a target containing both discriminator keys, resolving F-7 for admitted records.

The stakeholder authorized disclosure of the selected packet to Claude. The receipt reports only
`claude-opus-5-5`, 25 turns, zero web searches and no permission denials. The packet was read-only through
Read, Grep and Glob and carried the exact production delta, fixture source, prior findings, accepted I2 and
support deltas, and relevant owner snippets. The packet manifest SHA-256 was
`8260ea6680ff5970b60b6261d7f50274498ad5792742ca88b900ccabb18ee1e6`; the request SHA-256 was
`05a7c43f1b99ea9f7f617a30ac106f8c791bbd862e236bf75ab5a0d1e59c1066`.
The unchanged API receipt is `manual-contain/CLAUDE-OPUS55-A22-D3E381C7-RECEIPT.json`, SHA-256
`3b5544667c77d43b750275c1196deecdf07d772835b6cad0024a87a11082bd74`.

## Reviewer's report

**Verdict: scoped technical PASS** for the d3e381c7 follow-up source. This means the patch's code is correct as far as I can tell from reading it. It does not mean the code is qualified. I ran nothing: no tests, no replay, no git checks of object identities. This does not approve freeze, integration, release or L10.

## Serious challenges

I found no serious challenge. Both SC-1 and B-1 now hold up in the source.

## Material findings

**F-1 (minor, not blocking): during evaluation inside a pending Y frame, the admission-time check can pick up Y's own declared links.**
- **Earliest owner:** `ReviewCoverage._successor_edges` (`review_coverage.py:250`). It reuses `self.s` whenever `through == self.s.n`.
- **What goes wrong:** inside a Y frame state, `s.n` is the head and `s.s0` is built from Y's frame view (`state.py:497-498`). For an item review admitted at the head, `missing` takes the new admission-state branch (`:136-138`), because the frame view is a different object from the head view. `lineage_edges(self.s)` then includes REPLACES/SUPERSEDES links written inside Y's frame, and checks whether those successors are live in `h.view(n)`.
- **Desk counterexample:**
  1. Item review R is admitted at head n. It relies on a cover's credit for member m's deletion.
  2. Y's candidate writes `u REPLACES m` and removes u's content.
  3. Inside Y's frame, the current check passes because u is dead there. The admission check fails because u is still live in `h.view(n)`. So R loses support in Y's frame only.
- **Effect:** this fails closed, and the trajectory is contrived. An Admission trial runs at a later position, so `State(h, admitted)` is used there and Admission is unaffected. It still breaks frame independence for the reading that is supposed to be fixed at admission.
- **Fix:** use `State(self.s.h, through)` whenever `self.s.frame is not None`.

**F-2: B-1 is already decided by the accepted wording, and the patch implements that decision.**
- The proposal at lines 21 and 29 says:
  - read the initial coverage "in the state where the review was admitted";
  - "a later state cannot supply missing evidence";
  - each piece needs "at least one historically valid witness that still holds";
  - the same predicate applies to previously admitted `/4` reviews;
  - detailing 4 adds "no loss latch".
- `missing` (`:134-141`) now intersects, for each piece, the witnessing entries at evaluation with those at `h.view(admitted)`. So both views must share one valid entry witness.
  - The admission set is computed once and never changes, so later heads cannot add to it.
  - If the witness later fails and then recovers, support comes back. There is no latch.
  - The patch only ever removes witnesses, so it cannot bring back a defective basis.
- **Legacy receipts:** the B-1 trajectory (a review admitted while the marker was restored) is now refused for good, which is what fresh admission would do. That is the decided rule, not a false hold.
- Transformation reviews were already read at the admission position.

**F-3: SC-1 is closed for both the selector-change and the rename variants.**
- `_before_deletion` (`:207-215`) now runs `_restored(member, scope, after, k)` at every changed view between the judged state and the deletion. That covers both:
  - a live term on the same unit outside the final scope;
  - a live successor, using lineage through k plus `renamed_from` in `after`.
- Skipping repeated identical views is sound:
  - `lineage_edges` builds up `renamed_from` from views 0..k, so it only grows.
  - S0 links come only from the view's own files (`s0.py:171-174`), so they are the same for the same view object.
- **Signed scope integration vs byte-only absorption:** only a signed scope integration can rescope a unit or declare a successor. A byte-only absorption can still bring a piece back: it can restore the anchor (the term-missing check catches this), or make an already-declared successor live (caught at that k).
- **Possible new holds:** a member that was live under a selector it later dropped is now refused. That matches detailing 3, because the member was never absent, so I count it as correct rather than a false hold.
- A return after the judged state followed by a foreign re-deletion is not latched. This matches detailing 4's "head-relative" reading.
- **Earlier prefixes and alternatives:** `item_review_coverage` and briefs share the corrected `_before_deletion`. The default `through=s.n` keeps their behaviour.

**F-4: H-1 is resolved.**
- `covers_outputs` (`workflow.py:1223-1234`) now uses `s.view` only when X is integrated, or when the frame is X's own (same id, or same enactment for a rebase).
- Otherwise it builds X's own frame with `frame_at(h, n, …)`, so a pending Y frame no longer affects REVIEW(X).
- This can make coverage pass where it wrongly failed before (X's pieces were compared against Y's tree). That fixes the earlier misreading; it does not bring back a defective basis.

**F-5: the caches are sound.**
- Moving from a class-level `lru_cache` to a per-instance `cache` keeps the same keys, because `self` was part of the old key. Each `Support` gets its own `ReviewCoverage` (`support.py:90`), and `s.n` is fixed per `Support`.
- `_before_deletion` depends only on `h` and the work, not on `n`.
- `_successor_edges` keys on `(evaluated, through)`. Apart from F-1, this keeps prefix results separate.

**F-6: no same-state fixed point.** The new paths only reach `h.view`, `State(h, k)`, `lineage_edges`/S0 (which read the view) and the existing calls in `j`. Nothing reaches S2 or S3 (support and current-support derivation).

**F-7: branch order.** Item handling now takes precedence when a target has both `integrated == "ITEM"` and `transformation`. Before, transformation took precedence. I did not confirm that no target can carry both. This only matters if such a target exists.

**F-8: I2 delta and the log 61 digest.**
- The I2 delta (`41457e2f→62c77702`) matches SD-329/330 and the catalogue's "witnessed minimum at admission" (§5.5, line 744).
- The log 61 digest is now 64 hex characters, which is the right length for SHA-256. It is not simply the old 70-character value with characters dropped (`…eee025baa97fa6d…` became `…eee07ea6d…`), so it must have been recomputed. The log is not in the packet, so I could not verify it.
- The `/36` version bump and the stale-checkpoint update to `/35` are consistent.

## Evidence obligations this desk review cannot close

1. Run the full A22 suite on d3e381c7. Nothing here has been executed.
2. A signed fixture for B-1 using an authenticated receipt from the earlier (`/34`) reader, where the review was admitted in the restored state and later re-removed. `RestorationAtAdmission` only tests fresh refusal, which `/35` already enforced.
3. A signed fixture for the same-unit selector-change variant of SC-1. `InterruptedDeletion` covers only the successor case: a scope integration followed by byte-only absorption.
4. A fixture for H-1: REVIEW(X) evaluated from a pending Y frame, plus a rebase X′ that shares X's enactment.
5. Hash `61-codex-a22-repair-regression.log` and bind it to the corrected digest.
6. The acceptance-matrix rows the previous review listed as unevidenced: the pending-transformation stop condition, the offer-specific sibling cases, the zero-length file, signed lookup controls, and the four remaining discriminator mutations.
7. Fix F-1 and add a frame-state fixture for it.
8. Verify the object identities: candidate, tree `79bfa8c6`, and production subtree `fec480ac`.

## Covered and omitted

- **Covered:** the entire follow-up diff; the `review_coverage.py` call flow (Admission `review_minimum_codes` → `covers_*` → `missing` → `alternatives`/`_witness`/`_deletion`/`_before_deletion`/`_restored`); the `Support` guards; `lineage_edges`/S0; how `State` builds frame views; the I2 and evidence deltas; the accepted proposal wording.
- **Omitted:**
  - rebased transformations (`h.rebased`) with indirect witnesses;
  - multi-file composite covers;
  - Schema-2 A21 interactions;
  - whether Admission integration trials are ever frame states (assumed not);
  - the Manual and the Dispatcher's offer merit;
  - the performance cost of building `State(h, k)` at each step.

## Variants and lineage

- **SC-1 variants checked:** a rename to a successor via `renamed_from`; S0 REPLACES/SUPERSEDES links; rescoping the same unit; restoring the anchor by absorption; making a declared successor live by absorption.
- **B-1 variants checked:** legacy `/34` and `/35` receipts; fresh trials, where the admission state is the evaluated state.
