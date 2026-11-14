**Verdict: bounded PASS** on the narrow closure items. I read the files only and ran nothing. The `test-receipt.txt` result ("Ran 24 tests … OK") is the receipt's claim; I didn't reproduce it.

## 1. S0 supersession edge across loss and upheld replacement

**Resolved by explicit text. No owner text is needed.** Five clauses all point the same way, and the opposite reading would need §5.4 to cover more than §23.6 lets it:

- **§19.3 (A11):** "A record stands until its own author supersedes it or an upheld challenge disposes of it." Standing ends when the author supersedes. Nothing makes that depend on what happens to the replacement later.
- **§5.2 / §5.1:** supersession is an S0 fact, and no stratum may read a stratum at or above it. §23.6 calls `cont` "the S1 predicate", and `REVOKED` is S1 status. So the S0 edge can't depend on either.
- **§5.3:** "restrictive records, supersessions and S0 facts are not gated (§23.6)."
- **§23.6:** "…restrictive adjudications, revocations and supersessions are unchanged". The same sentence lists "reconstruction … judgments" as withheld until requalified or held. That is exactly the split the build implements: the edge persists, and the replacement's own contribution is withheld.
- **§5.5:** "A record superseded in a state never becomes current again there."

**Why §5.4 and §5.10(e) don't reopen it.** §5.4 says "dispositions (a supersession, an upheld adjudication, an `IMMATERIALITY`) … withheld as dispositions". The surrounding text ties that to failing assessments and adverse judgments, and §23.6 states the scope directly: "failing assessments and their disagreements are unchanged, while *their* dispositions are withheld". §5.10(e) lists the routes that end an *objection*. A status proposal is not adverse: §23.6 classes reconstruction judgments as permissive.

The closest counter-text is §5.10(f), where a base-F record "supersedes … nothing". That applies only to `nonind` records, and §19.3 says a status record "carries no independence requirement", so it doesn't apply here.

**A consequence worth knowing (not a blocker).** Because status is a minimum and an empty set reads OPAQUE, removing a member can raise the result. Example: A records x = OPAQUE, B records RECONSTRUCTED, A supersedes x with y = RECONSTRUCTED. After a loss where x and B are held and y is not, the result is RECONSTRUCTED. If the edge lapsed, it would be OPAQUE. So a pre-loss supersession by a record that is not held still raises status after the boundary. That is what §§5.3/23.6 say, and B's RECONSTRUCTED must itself be held, so nothing revives. If the owner wants this stated, an optional sentence for §19.3 would be: "A supersession by a status record's author is an S0 fact; it survives a loss boundary and a revocation of the replacement, and the superseded record does not count again." Leaving it out doesn't block closure.

## 2. Executable tests

| Item | Result |
|---|---|
| Replacement lost and replacement revoked (`test_gate_lift_l8j_revisions.py:150-176`) | **PASS.** The scenario is A PARTIAL → B RECONSTRUCTED → A OPAQUE superseding A's first proposal. In the loss case, the COMPLEMENT attestation lists only the replacement; the test asserts the old proposal is held and the replacement is not. In the revocation case it asserts `status1 == REVOKED`. Both expect `RECONSTRUCTED, (other,)`. The expectation tells the readings apart: dropping the edge would give PARTIAL, and letting the replacement count would give OPAQUE. |
| Status target from an unadopted declaration (`test_gate_lift_l8j.py:72-87`) | **PASS.** The foreign manifest is quarantined, `unadopted` is not in Σ, and the triple is built from the observed manifest outside effective structure. Real signed Admission refuses with exactly `("REF_TARGET",)` and nothing is appended. |
| HARNESS vs unsigned, and verified co-signature (`test_gate_lift_l8j_bindings.py:77-108`) | **PASS.** All three envelopes are issued before the guide revision. Unsigned MANUAL and GIT_ENVELOPE are refused with `REF_TARGET`. The MANUAL request with a co-signature is admitted, and HARNESS with a credential signature is admitted. `_attested` checks `credential_signature` over `request_message` (`authenticate.py:239`), and `request_signed` is true for HARNESS or a co-signer (`:431`). Treating HARNESS as envelope-only would now fail this test. There is no negative test with a bad co-signature, but that case already ends at NOT_AUTHENTICATED (`:349-353`). |
| Retry (`test_gate_lift_l8j.py:40-70`) | **PASS.** The patch is applied to a copy of the writer. The competing scope change and return go through the unpatched `self.real`. Each attempt re-derives through `_admit_once` (`engine.py:766-780`), and `AppendRefused` is retried (`:755`). The test asserts the first attempt carried the proposal and the second didn't (`[True, False]`), that the proposal got `REF_BASE`, and that the report was admitted. Two seams to note: the compare-and-swap loss is simulated, and `_reconcile` is fed the current head as `obs`. The second only replaces the caller's observation, not the freshness check. |
| L8i cutoff and replay limitations | **PASS (recorded).** Both are stated in `L8J-BUILD-RESPONSE-406DA0C6.md:13-15`, matching the workplan's "Record that limitation" (`:10`). The replay statement matches the code: the entry records `base_commit: expected` (`engine.py:911`), and the issue bound is applied only before append (`:1281`). They are recorded only in the qualification response, not in code comments or the architecture doc. |

## 3. Limits

- I only re-checked the five areas above. My earlier gaps — the D1–D4 domain check mutation, `_resolved` with an unresolved term, and base before issue for envelope-only requests — were not re-checked and still have no tests.
- The revisions change at `test_gate_lift_l8j_revisions.py:136-141` now asserts both branches. It matches design `:8`, but I didn't trace it further.
- The derivation tests use synthetic S0 facts. Coverage remains UNINITIALIZED. None of this is evidence of real ledger operation, scientific results, or deployment.
