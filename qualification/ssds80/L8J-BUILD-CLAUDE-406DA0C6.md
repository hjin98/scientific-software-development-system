# L8j review: 406da0c6 against design b362b567 and Manual §19.3/A11

I only read the code; nothing was run. I found no concrete counterexample that breaks the Admission writer boundary as the design describes it. The challenges below are an open reading that the build settled without saying so, plus design-required evidence that is missing.

## Serious challenges

**1. A replacement that no longer stands still removes the proposal it superseded.** This is an open reading the build chose silently; the design says such choices go to Stage S (workplan :22).
- `_superseded` (`derivation/reconstruction.py:74-79`) reads `State.supersessions` (`derivation/state.py:583-591`). That field only checks `acts()`. It never checks whether the replacement is held across the loss boundary (`cont`) or has been revoked (`status1`).
- **Counterexample (loss):**
  - A (eligible human) records x = PARTIAL on T.
  - B records RECONSTRUCTED on T.
  - A supersedes x with y = OPAQUE on T.
  - A ledger loss follows, then a COMPLEMENT continuity attestation that lists [y], so x and B are held and y is not.
  - Result: x is skipped as superseded (:194), y is skipped for lack of continuity (:195), and status = RECONSTRUCTED.
  - The other reading of §23.6 ("recompute the minimum over the remaining records", workplan :10) gives PARTIAL.
- **Counterexample (revocation):** the same shape, with y revoked by an upheld challenge instead of lost. A drops out entirely.
- The Manual supports both readings. §19.3 says a record "stands until its own author supersedes it", which reads supersession as mere existence. `Judgments.stands_adverse` (`judgment.py:82-95`) instead requires the superseder to stand. No test combines supersession with loss or revocation.

**2. Some design-required evidence and recording is missing.**
- **Unrecorded limitation.** The workplan says to "Record that limitation" (:10): the L8i compromise cutoff is not applied to status signers. The diff touches no docs, and `reconstruction.py` doesn't mention it. Proposals from a human key declared compromised later keep counting.
- **No test that submitted structural declarations carry no authority**, although the workplan requires one (:27).
- **Coverage gaps.** Each change below would still pass the current suite:
  - Treating HARNESS as envelope-only (`authenticate.py:431`): no test uses the HARNESS route or GIT_ENVELOPE.
  - Dropping the D1–D4 domain check in `_subject_scope` (:32-33): only `ssds.manifest` and a part are tested, so a PLAN or EXTERNAL subject's triple would be admitted.
  - Dropping `_resolved` from `_vector` or the endpoint evidence: no test has an unresolved term.
  - Using `<=` instead of `<` at :197 (the same-entry boundary). As far as I can tell this only fails safe, because of how the interval is built.
  - Base before the issue position for an envelope-only request.
- **No test of the re-check on retry.** `_admit_once` does re-derive on each compare-and-swap retry (`engine.py:752-769`), but no race is exercised.

**3. SD-200 can't be re-verified from the ledger.** The admission entry records `base_commit: expected` (`engine.py:911`), not the request's base or the envelope's issue position. Replay therefore can't recheck the base-to-head freshness rule or the issue-position lower bound. Correctness rests entirely on the pre-append check at `engine.py:1279-1291`.

## Lower-severity points (consistent with the design, but untested or worth stating)

- **A REF_BASE on one record rejects the whole request.** The per-record refusal counts as blocking, so the request is REJECTed and only never-lost records are salvaged. Co-submitted records that aren't never-lost (an EQUIVALENCE, an ACCEPTANCE) are dropped. This matches "never-lost salvage", but `test_signed_scope_return…` never asserts the decision.
- **Kind or domain changes don't interrupt the interval.** A D3→D2 change with the same scope does not break it in `_scope_interval`, even though §1.6 (arch.md:296) says it ends tenure. The design only names scope, demotion, and mode. Untested.
- **A lowering supersession on the old triple can drop the author out.** Example: x is recorded on r1 under member set M1; refinement goes to M2 and back to M1; content moves to r2; equivalence edges exist. y = OPAQUE superseding x has sources {M1, M2}, so it never applies. A drops out and status rises to B's value. The design accepts this ("needs a fresh proposal").
- **A lost upholding adjudication still revokes.** A revoked low proposal stays revoked across loss (`status1` has no continuity check), which can raise status. This is the design's explicit reading of §§5.3 and 23.6.
- **Possible slow status reads on long ledgers.** Status scans every historical view (`_equivalence_paths` over 0..n, for each D1–D4 subject in `Session.status`) against a 256-entry view cache (`history.py:320`). That could make Interface status reads slow on long ledgers.

## Checked and held

- **Signed bases.** `request_message` covers both base fields. Human signatures and co-signatures set `request_signed`; MANUAL and GIT_ENVELOPE alone do not (`authenticate.py:431, 490`).
- **Lower bounds.** Both bounds share one interval, enforced by the minimum-position check (:58-62). Rewriting the base breaks authentication, and the issue bound kills the unsigned-rebase test.
- **Form and frame gates.** Schema requires status if and only if the target is a triple (`schema.py:789-797`). Triples are only admitted on the admitted frame (`engine.py:2061-2063`). F1 still refuses the kind.
- **Supersession authority.** Only the status proposal's own author can supersede it (`authorize.py:377-378`). The independence check is skipped there, as it must be for the owner-replacement test to admit.
- **Sources and currency.** Source vectors come from the current interval and positions before the entry. Units are sorted by ID (`structure.py:94`), so order isn't a hazard. Equivalence edges need T currency and endpoints evidenced in a single scope. Views use effective structure Σ (`history.py:324-327`).
- **Isolation from acceptance.** Status proposals aren't in PASSING, so they stay out of required judgments, REVALIDATE, and acceptance validity.
- **Policy.** Counting reads policy at the evaluated position, and the domain lookup matches the Interface's kind filter.

## Verdict: bounded NO-PASS

This is not based on a demonstrated code defect. It rests on:
1. The open supersession-versus-continuity choice, which wasn't routed to Stage S.
2. The missing limitation record.
3. The missing structural-declaration test.

Any of these could flip it to PASS: a Stage S decision on item 1 (with a test), recording the limitation, and adding the structural-declaration test plus the HARNESS-route test.

## Limits of this review

- I read the code and the diff's tests. I didn't read `_scenario.py`, the step-2d or step-6 fixtures, or `TreeView`'s hashing in full, and I executed nothing.
- The derivation tests use synthetic S0 facts. Coverage status remains UNINITIALIZED.
- None of this is evidence of real ledger operation, scientific acceptance, or deployment.
