# L8l recheck: draft `ddc13edd` against the initial review of `14776c9b`

**Overall: still NO-PASS for turning on any writer.** As detailing, the change settles S2, S3 and most of S4 and S6. S1 now has a concrete proposal, but that proposal needs owner approval. S5 is mostly still open. Two things in the change need fixing before anyone relies on it:

- **The writer-activation rule is permissive, not binding.**
- **One receipt line looks wrong and the change doesn't explain it.**

**Scope.** I only read and searched files inside `recheck-ddc13edd/`: `change.diff`, the post-change draft, both new scripts and their logs, `engine.py`, `checks.py`, the stakeholder record and the gate-lift plan. I ran nothing, so none of this is executed evidence. The `tests/` fixtures are not in the archive.

## Receipts: CONTRACT copy and staging

**`principal-baseline.py/.log`** matches what the change says:
- The human offer request is signed explicitly (`sshsig`, line 20) and refused with `SCHEMA_UNSUPPORTED`.
- The principal CONTRACT then integrates at position 5. Its `plans/work.md` is byte-equal to the offered commit and differs from the base.
- The script asserts that no `REVIEW` exists.

The change correctly calls this a composition counterexample, not an escape through an admitted offer. Limits:
- It compares one path only.
- The principal request's signature comes from `case.principal(...)`, which isn't in the archive. "Signed CONTRACT" is therefore not verifiable here.
- As before, the log has no fixture identity and no signature artifact.

**`contract-staging.py/.log`** confirms that a clean `COMPLETE` CONTRACT with no `candidates` is refused with `SCHEMA_UNSUPPORTED`. That matches `contract_candidate_codes`, `engine.py:2018-2033`. With the candidate included, it is accepted and integrates. Two caveats:
- **Unexplained log line.** Log line 2 shows `pending <ContractCandidate …>` after a **REJECT**. If `candidate_reading()` reads the ledger, a rejected request has left a pending candidate before X exists. That is exactly the confusion the change's own line 28 warns about. If it reads fixture-side state instead, the line means nothing. The author should say which before this receipt supports any staging trajectory.
- **The staging receipt is not signed.** `contract-staging.py` signs nothing visibly. "A second signed fixture" rests entirely on the missing fixture.
- **It shows only the current refusal.** No staged route for a clean CONTRACT exists to test. The proposed route is unbuilt and has no evidence.

## Status of the initial findings

| Finding | Status | Remaining |
|---|---|---|
| **S1** one-request escape | **A design is proposed and needs owner approval** (draft:26-28) | See the owner questions below. The writer gate is too weak (next section). |
| **S2** two REF_REVIEW phases | **Settled as detailing** (draft:18). A review-admission REF_REVIEW leaves REVIEW(X) unanswered. An integration REF_REVIEW is a merit refusal, and `OBLIGATION_PREDICATE_UNMET` must not mask it. | Ordinary: the draft should state that integration-phase `REF_REVIEW` joins `MERIT_CODES` (`checks.py:67`). Mapping the reason code is C36 material, which the draft cites. |
| **S3** named adverse vs missing ABSORB | **Settled as detailing** (draft:15). No independent ABSORB means wait. A standing adverse disposition means merit refusal and a new iteration. Both use `REF_INTAKE`, and the held standing decides which. | Ordinary: `on_merits` judges by the code string alone (`checks.py:71-75`, used at `engine.py:837`). The draft should say that `refused_x` is set from the standing reader and recorded in the entry so replay doesn't recompute it. It also doesn't say what happens when the named offers are mixed, one adverse and one waiting. The register entry S3 asked for is not mentioned. |
| **S4** salvage and loss | **Mostly settled** (draft:10). The fix is scoped to offers, other kinds' salvage is unchanged, an unheld offer can't permit carrying or an ABSORB, and restrictive evidence survives a loss. | Ordinary: (a) the test list leaves out a check that other outcome-less kinds' salvage is unchanged. (b) The draft doesn't name the polarity row: `INTAKE_OFFER` is absent from `EVALUATED`, so `S3._permissive` gives no `REQUALIFY`. (c) Reporting the general `adverse()` misreading to another owner is not mentioned. |
| **S5** Dispatcher writer | **Mostly open.** Draft:22 now limits the signing fixtures to the writer boundary. | Still not addressed: the A05 ordering invariant (or re-checking authorship at integration), the base of a rejected result, classifying an unauthenticated collected task as another obligation's, snapshot scope, and the credential scan. Still NO-PASS. |
| **S6** routing | **Mostly settled** (draft:22). Typed items go in the existing briefs, review goes to the eligible human, and disagreements wait for L8m instead of going to a reviewer. | Ordinary: "or wait for an eligible human" is not stated. The §16.5 brief contents are covered only by reference. |
| Lesser: rebase audit | **Settled differently** (draft:16). It recomputes B→C from the validated transformation and separates a late offer from a copy made by the rebase. | Ordinary: it doesn't say whether a new matching blob produced during conflict resolution is audited. The old "target digests alone cannot discharge it" was dropped. |
| Lesser: equal offered/head, ancestry for replay, base mismatch after absorption | **Not addressed** | Unchanged; all delegated. |

## The writer gate (what you asked about)

The old line "Initial drafting covers the sound human recording path…" is gone. That was S1's direct trigger. But the replacements still allow turning the writer on before the guards exist:
- Draft:18 says "Do not enable the offer writer **without a guard or approved route** on this edge." An *approved* route that isn't built and running doesn't close the escape.
- Draft:22 says tranches "**may** preserve the existing writer gate".

Both should become one hard precondition: **no source writer for any offer kind until these guards are built, integrated and covered by tests:**
- the one-request guard (S1);
- offers excluded from never-lost and adverse classification (S4);
- the REF_INTAKE and REF_REVIEW merit wiring with no masking code (S2, S3);
- the check that other kinds' salvage is unchanged.

As it reads now, this is a serious finding that is still open.

## Design that needs owner approval

The draft recommends an answer (draft:28). I list the questions without assuming the answer.

1. **Clean CONTRACT and SD-179's scope.** SD-179 says a clean CONTRACT "integrates in one request". The proposal sends a clean CONTRACT with an uncovered exact unnamed match to the staged route. That route exists today only for SD-181's route-1 uncertainty (`engine.py:1405-1406`, `2018-2033`). This narrows SD-179 and adds a new trigger for SD-181's route. The owner must approve that, along with:
   - which REVIEW(X) template carries the required items;
   - whether the match is judged at the first request or again at integration;
   - how R124's pending reading and its ends apply.
2. **COORDINATE (C8) and SD-189's human AMEND.** The draft's facts check out:
   - COORDINATE has no review route anywhere (SD-180 also skips REVIEW(X)).
   - `coupling_codes` (`engine.py:1998-2015`) and SD-156/R119 tie the AMEND to its plan change in one request.
   - SD-189 keeps that constraint ("in the same request (C8, R119)").

   So "fail closed until cleared" is the only option without new design. The owner should see what it costs:
   - The refusal comes before X exists (`engine.py:1392-1393`), so a deterministic re-run can hit the same refusal on every retry.
   - A standing REJECT never clears the match. Only an ABSORB or different authored bytes do.
   - On SD-189, a human's AMEND copying content that human previously offered is also blocked, unless someone independent absorbs it.
   - SD-189's route is not built yet (it isn't on `principal_result`'s path). The guard therefore has to be carried into L8n's detailing as a precondition.
3. **Unchanged from before:** the general outcome-less `adverse()` reading for `RISK_OVERRIDE` and similar kinds is outside L8l.

## Evidence still owed

Everything from the initial review's list is still owed. Add:
- a positive and a negative control for whichever S1 route is approved;
- an explanation of the pending reading after the REJECT in the staging log.
