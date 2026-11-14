# L8l detailing review: draft `14776c9b` against baseline `1878aa9b`

**Overall: NO-PASS.** The human offer recording path is sound as detailing. Everything else either needs a fix, has nothing to build on yet, or waits on an owner decision. One problem is serious enough to block even the human writer alone (S1).

**Scope.** I only read, searched and listed files inside `review-14776c9b/`. I ran nothing: no model, no tests, no mutants. Every point below is a reading of the Manual, A11, the model and the source, and none of it is executed evidence. The draft cites the baseline receipt at `/tmp/ssds-l8l-20261114/baseline.log`. I read the copy in the archive, `review-14776c9b/baseline.log`.

## Serious challenges

### S1. The principal's one-request path lets offered content in without any review (needs an owner decision)

- **What A11 says.** A11 controls unnamed offered content only through "every review of the candidate" and "a passing judgment it relies on" (Manual §18.1, §8.3 step 7, as amended).
- **What the source does.** The one-request path has no `REVIEW(X)` before integration: `engine.py:2263` skips `review_codes` when `one_request` is set, and `_one_request` at `engine.py:1388-1390` says the same.
- **Why that is an escape.** A principal candidate that writes plan units can copy a human offer's blob at the same path without naming the offer. Nothing checks it.
  - That makes not naming cheaper than naming, since naming requires an `ABSORB`. A11 says the opposite: "not naming buys no cheaper route".
  - The one-request path (SD-179) was decided after A11 was accepted (SD-138), so the Manual text never anticipated it. This is a D3 gap, not a catalogue detail.
- **Why it blocks the human writer.** The draft's last line enables "the sound human recording path while the Dispatcher and principal boundaries are under review". But once any human offer is admitted, this escape is live.
- **Delegated fix until the owner rules.** On the one-request path, refuse the integration (fail closed) whenever the candidate shares content with an unnamed, uncovered offer.
- **Options for the owner:**
  - (a) Refuse that case at Admission. This latches, but only for principals.
  - (b) Send such candidates to case C's reviewed route (R124/R125).
  - (c) Accept the gap as a §32.2 residual.

### S2. Draft line 18 mixes up two refusals, and the late one can get stuck

- **Two refusals, not one.** In the model, `REF_REVIEW` refuses the review judgment when the review itself is admitted (`a11_model.py:142-156`). `NEW_ITERATION` is what the later integration gets (`a11_model.py:198-200`). A11 §4.11 leaves the integration's reason code to G2.
- **Refusing a review does not start a new iteration.** `REVIEW(X)` just stays unanswered and is re-dispatched within budget (§10.3).
- **The late refusal must count as a merit refusal.** A late refusal only becomes a new iteration if its code is in `MERIT_CODES` (`checks.py:67`) and every other reason on the refusal is also a merit code (`on_merits`, `checks.py:71-75`). Otherwise the candidate stays pending, which is the "park" outcome the draft wants to avoid.
- **The specific thing that would hide it.** If the build makes a review that fails the item check stop counting toward `REVIEW(X)` discharge, `review_codes` returns `OBLIGATION_PREDICATE_UNMET` (`engine.py:2224-2225`). That code is non-merit, so the candidate is parked while `REVIEW(X)` reads as answered. A11's "reclassifies no judgment" rules this out, and the draft should name it as the thing to test against.

### S3. Holding on `REF_INTAKE` has no grounding and can park forever

- A11 §8.3 step 7 says "every refused integration of a pending candidate, is a new iteration". The source's F35 reading narrows that to merit codes.
- The draft's "intake hold" treats every `REF_INTAKE` as a hold. If a `REJECT` is standing, nothing ever lifts the hold, so the candidate is parked indefinitely.
- **Delegated fix, needs a register entry:**
  - No independent `ABSORB` yet → hold, waiting on the `INTAKE` disposition step.
  - A standing adverse disposition → merit refusal, new iteration.
- If the owner wants to hold even when an adverse disposition stands, that departs from the Manual's literal text and needs an explicit ruling.

### S4. The salvage problem's real cause is wider than offers

- **The bug.** `adverse()` at `outcomes.py:20-23` returns True for any kind missing from `ADVERSE` whose outcome is `None`. That is why `never_lost` (`request.py:171`) would salvage an offer.
- **Other kinds have the same outcome-less shape** (no outcome in `schema.py`): `RISK_OVERRIDE`, `WITHDRAWAL`, `CONTINUITY_ATTESTATION`, `ANALYZER_OUTPUT` and `CUSTODY_ENUMERATION`. Their salvage, veto and loss polarity rest on the same misreading. The docstring at `engine.py:120` explicitly keeps `RISK_OVERRIDE` salvaged, and salvaging a relaxer out of a rejected request is itself questionable.
- **Fix only offers in L8l.** Scope the fix to `INTAKE_OFFER`. Report the general misreading to a separate owner, and add a check that no other kind's salvage changes.
- **Loss polarity for offers.** `INTAKE_OFFER` is not in `EVALUATED` (`support.py:30`), so `S3._permissive` (`s3.py:251`) never derives `REQUALIFY` for it.
  - Manual §5.4 and §23.6 require the offer's permissive use (as the target an `ABSORB` permits) to be withheld after a loss boundary.
  - Its restrictive use (creating a required review item) should survive the boundary.
  - The draft has the right intent. It should name this polarity row and both of these effects.

### S5. The Dispatcher writer has nothing to build on (NO-PASS, and the draft concedes it)

- **Missing pieces in the source:**
  - `DISPATCHER_KINDS = {"EXTERNAL_CONSULTATION"}` (`authenticate.py:76`).
  - The task envelope records only `issued_at_position`, never the base the task actually ran from (`issue.py:117-122`).
  - `dispatcher/` contains no code that collects a task's workspace.
  - So "the task's base" is undefined and the no-candidate branch cannot be qualified.
- **Ordering invariant the draft must add.** The P2 re-review left mutant A05 equivalent only on histories where a snapshot is collected before its carrier task. The Manual, unlike the model, does not re-check snapshot authorship at integration. Either:
  - the Dispatcher must not issue the next task of an obligation until the collected task's snapshot is admitted (or recorded as none), or
  - integration must re-check authorship.
- **Open points to decide:**
  - What a snapshot's base is when the task's result request was rejected, so its candidate was never admitted.
  - A collected task that cannot be authenticated must be classified as another obligation's (which requires an item), never as the same obligation's.
  - Which workspace content is snapshotted (ignored files, size limits), and whether the §24.1 candidate-diff credential scan runs on it. Admitted content is retained for the ledger's lifetime (§21.4), so a captured secret becomes a §24.2 breach.

### S6. Routing to humans is missing, and disagreements go to the wrong holder

- **Disagreements.** `_disagreement_obligations` (`workflow.py:849-855`) together with `same()` (`judgment.py:134`) will derive `ADJUDICATE_DISAGREEMENT` with a REVIEWER holder for an `ABSORB` against a `REJECT` on the same `{offer}`. A11 §18.3 says these have no owner and wait with human attention. Human attention for intake is L8m's, not built yet (`workflow.py:102-105`), and the draft does not name that dependency.
- **Review routing.** The draft does not say that `REVIEW(X)` with required items must be dispatched only to an eligible attested human, or wait for one (§10.3). Otherwise every agent answer is refused, which §10.3 calls a defect.
- **Disposition routing.** The same applies to an offer's `INTAKE` disposition step.
- **Briefs.** The draft does not cover the §16.5 brief contents.

## Lesser points (all delegated)

- **Equality in the base rule.** The draft doesn't say what happens when the offered commit equals an admitted head, which gives an empty offered change. It should probably be refused.
- **What replay needs.** Replay needs the offered commit's ancestry back to its base, plus the newer heads. "Both exact objects" is not enough.
- **Base mismatch after an absorption.** If Admission appends an absorption first and revalidates (§8.3 step 9), the signed base may no longer match the derivation. That makes refusal the only outcome, a liveness cost worth stating.
- **Which change to audit after a rebase.** Line 16's "final effect" should say whether items come from X's change (B→C), from the final effect, or from both. A11 says B→C. Using both is the conservative choice.

## What is confirmed

- The base rule, the blob rule, the cover rule ("any offer giving that path that blob"), and selecting a review on a single record all match `a11_model.py:43-125`.
- The baseline receipt agrees with the draft's description: F1 refused the offer, the opted fixture rejected it with `SCHEMA_UNSUPPORTED`, and a mixed request admitted only the report.
- The receipt is four lines of output. It contains no fixture identity and no signature artifact, so it proves the refusal and nothing more.

## Decisions for the owner
1. The principal one-request escape (S1).
2. Whether to hold when an adverse disposition stands (S3), only if the owner wants to depart from §8.3's literal text.
3. Whether the general outcome-less `adverse()` reading of `RISK_OVERRIDE` and similar kinds should be reopened (S4). This is outside L8l.

## Delegated fixes
S2, the hold/merit split in S3, the kind-scoped fix and polarity row in S4, all of S5's mechanism (task base, collection owner, ordering, fallback, snapshot scope and scan), S6, and the lesser points.

## Evidence not yet produced
Nothing here has been run. Still owed:
- signed positive and negative controls for humans and the Dispatcher
- isolated local custody, and witnessed cold replay with the index discarded
- a late offer, and an `ABSORB` that lapses, each giving a new iteration with no non-merit code masking it
- recording and requalifying an offer across a loss boundary
- authorship of the same obligation's snapshot across tasks
- wrong-origin records (another machinery role, an agent)
- a principal one-request counterexample
- a check that no other kind's salvage changes

## PASS / NO-PASS by work boundary

| Boundary | Verdict | Why |
|---|---|---|
| Human offer recording (identity, base, custody) | **PASS** as detailing; **NO-PASS** to enable | Blocked by S1, S4 and the lesser points |
| Observations, salvage, standing, loss | **NO-PASS** | S4 |
| Dispatcher snapshot writer | **NO-PASS** | S5 |
| Classification and disposition | **NO-PASS** | S6 |
| Named-offer integration (`REF_INTAKE`) | **NO-PASS** | S3 |
| Unnamed same-path/same-blob rule | **PASS** on the rule; **NO-PASS** on routing | S6 |
| Late review, merit refusal, new iteration | **NO-PASS** | S2 |
| Principal one-request edge | **NO-PASS** | Owner decision (S1) |
