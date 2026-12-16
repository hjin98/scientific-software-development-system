# Independent Claude Opus 5.5 review of A22 frame isolation

**SERIOUS CHALLENGE SC-A.** The exact candidate received a scoped technical **NO-PASS**.
The frame isolation change keeps unrelated relations away from a fixed admitted view, but also omits
`REPLACES` and `SUPERSEDES` relations authored in the frame under evaluation. A pending frame can then
credit a deletion witness that the integrated reading would discard. Claude inspected source and ran no tests.
The signed reachability of the pending integration variant remains unproved.

The earliest owner is I2 under SD-329 and SD-330. Detailing 4 of the accepted proposal requires the
evaluated pending frame, cites the existing lineage reader, and specifies a continuation in admitted
rename lineage. Catalogue §1.11 distinguishes admitted `renamed_from` from recorded
`SUPERSEDES`/`REPLACES`; the existing operational lineage reader combines them using S0 relations in its
selected view. Selecting relation authority for this new proof can change which signed judgments count.
The implementer held the candidate here for the stakeholder's decision.

**Recommendation.** Keep admitted rename history in both reads. For current pending work, add applicable
lineage relations from the frame that owns the evaluated tree. For the original admission and integrated
history, use the S0 relations of the corresponding admitted tree. Pending Y's relations should affect
neither X's evaluated frame nor a fixed admitted prefix. This reads one tree and its corresponding
relations each time, and allows a genuine removal to take effect without consulting stale head relations.
Qualify with live and absent successors, relation removal, Y-to-X isolation, and same-enactment rebasing.
An alternative is to permit only admitted continuations. That reading needs an explicit treatment of
evaluated structural renames and a decision on the possible integration-time loss of a witness relied on
to authorize integration.

The packet identified commit `827214f85fee9cebbe7c82460dbe4e1443be305d`, tree
`f9bc0f9c7b3a7d5f02080b44d7d522a4e764d478` and production `orchestrator/src/ssds` subtree
`c8360479570200ae78f98f958dfaa9c2af51a01a`. The implementer verified all three Git objects locally.
The stakeholder authorized sending the selected packet. The read-only Claude receipt reports
`claude-opus-5-5` as the sole model, eight turns, zero web searches and no permission denials.
Packet SHA-256 `be9403e64296d647233643eb8199205ab6ef5f678460a4e853223c8f57752ff5`.
Request SHA-256 `c1450d9a3c71ea4a05e18f3fd113b001b04d750a4f991841dd63be4970c3d4e2`.
Unchanged API receipt `manual-contain/CLAUDE-OPUS55-A22-827214F8-RECEIPT.json`, SHA-256
`e01e4ad6da7c3e2346644320625df96293cd186e540b83dd3edc3e2afb1654af`.

## Implementer reproduction

The serial retry at `ddaf87f8c6b1404e50561d5eecdcd30c3fbb1858` held the reviewed production
subtree constant. All six checks ran in 131.103 seconds. The first batch of test fixtures failed in
genesis because the new unit was declared as a part with no parent. The retry defines it as a root
evidence-record subject.

- **SC-A comparison.** The fixture signs the original item review and constructs a valid pending Y frame.
  It adds a live `replacement REPLACES records.body` relation only inside Y. The current reader gives
  no missing coverage. Restoring the earlier lineage-selection predicate on the same objects reports
  `records.body` missing. The test passes when it observes that discrepancy. It does not admit Y or
  integrate a pending X affected by the discrepancy.
- **Fixed admission.** A Y-only relation from a successor with no effective extent in Y no longer
  contaminates the historical admitted view, where the successor is live and the relation absent.
- **Pending recovery.** In each schema, a signed PASS of X evaluates its own pending frame despite an
  unrelated projection. A separate absorbed return of an admitted successor makes the indirect PASS
  stale while X's work remains equivalent. A ready revalidation accepts a direct replacement, and an
  open challenge on the earlier PASS leaves the qualifying replacement usable for signed integration.
  This proves a recovery path for the live admitted successor used in the fixture.

`manual-contain/done/70-codex-a22-frame-diagnostics.log`, SHA-256
`1dd4ab4abb6064e6b553029e52f02d89bd3c1360f47f62127a9b1ca25bcc6ad5`.
The scratch comparison source `manual-contain/done/test_codex_a22_frame_lineage.py` has SHA-256
`5d99eaf6d498739ed7d353dfa7aee0f0c6d725a733dfd615b40adad96b364b10`.

## Reviewer's report

## Verdict: scoped technical NO-PASS

The patch fixes F-1 as reported, but it over-corrects. In a framed state, the **current** check no longer sees live REPLACES/SUPERSEDES successors declared by the evaluated frame itself. The old code caught these, so this is a new fail-open reading.

This is a desk review. I ran nothing, and `lineage_edges`, `State`, S0, Admission and the Dispatcher are not in the packet. For S0 behaviour I rely on the fixture's own assertions and on the earlier report, which says S0 links come only from the view's own files.

## Serious challenge

**SC-A: lineage from the evaluated frame is dropped along with foreign lineage.**

**Earliest owner:** `ReviewCoverage._successor_edges` (`review_coverage.py:246-257`). It receives a view and a position, but not the state or frame that owns the view.

**Cause:** `_deletion` uses the function for two different readings:
- **Fixed admission:** `h.view(admitted)`. Excluding the pending frame is correct here.
- **Current evaluation:** the frame view with `through = s.n`. Line 250 now substitutes the unframed head here too. Lines 254-256 add back only the frame's `renamed_from`, not its S0 relations.

**Counterexample**, a small change to the new `AdmissionFrameIsolation` fixture:
1. Item review R is admitted at head n. It relies on `records` to cover the deletion of `records.body`. `replacement` is live, with no lineage edge.
2. Pending Y adds `replacement REPLACES records.body` but leaves `replacement.md` **live**. The fixture instead makes it dead.
3. Evaluate R in Y's frame:
   - **Before the patch:** the frame edge reaches a live successor, so `_restored` is true and the piece is missing.
   - **After the patch:** the head has no edge and `renamed_from` is empty, so `missing(rid)` is empty.
4. If Y were integrated, `State(h, n+1)` would contain the edge and R would lose the witness. The framed reading therefore disagrees with the state it represents.

**More consequential variant:** pending X itself deletes `m` and declares live `u REPLACES m`.
- `frame_support(X)` previously rejected the indirect deletion witness. It can now accept it, then lose it on integration.
- This could remove a hold on `integration_due`. I can't confirm reachability through signed Admission, because the manifest-change rules and Admission code are absent.
- When Admission passes X's view with an unframed state, X's S0 relations are also invisible. That gap predates this patch.

**Normative basis:** detailing 4 requires pending work to be read in the evaluated frame and rejects live continuations. One could argue that "admitted rename lineage" excludes a pending REPLACES. However, the code counts pending `renamed_from`, and counts REPLACES once integrated. If the exclusion is intended, the owner needs to state it and explain the flip at integration.

**Repair direction:** pass the state or frame that owns each view. Admission should use unframed `State(h, admitted)`. Current evaluation should use admitted history plus the **evaluated** frame's S0 relations. Reverting to `self.s` is wrong, because it restores F-1 and can apply Y's relations to X.

## Answers to your questions

| Question | Finding |
|---|---|
| Fixed admission under an unrelated pending frame | Holds for lineage. Y's edges no longer enter. |
| Older prefixes | Hold. `through < s.n` already used an unframed state, so it is unchanged. |
| Admitted rename continuations | Hold. Admitted history is retained, and renames in the evaluated view are added. |
| Evaluated state with S0 relations | **Fails** (SC-A). |
| Acyclic dependency | Yes, on the visible code and the earlier account of `lineage_edges`. The new path goes from framed coverage to unframed `State(h, n)` and then structural lineage, without entering Support or Workflow. At `through == n`, this rests on layering, not strict prefix descent. |
| Valid current behavior lost | Yes, in two ways. SC-A loses a valid rejection. Conversely, if the head has a live REPLACES edge that Y removes, Y's frame still applies the head edge. That can falsely withhold support that integrating Y would restore. |

The per-`Support` cache is not a separate problem: its key omits the frame, but each instance has one fixed state.

## Fixture discrimination

- **`test_pending_relationship_cannot_change_a_fixed_admission`** is a real discriminator for F-1. Because it makes the successor dead in Y, it cannot detect SC-A. It uses a hand-built transformation and checks only `missing`, not signed admission of Y.
- **`test_pending_review_uses_its_own_frame`** distinguishes X's tree from Y's, because `records.body` is still live in Y. It does not test this production change: Y adds no lineage relation, so the old predicate should pass too.
- **`test_pending_witness_loss_has_an_admissible_recovery`** is written to exercise loss, revalidation, an exact-basis replacement and integration. Its continuation is an already admitted `renamed_from`, so it doesn't discriminate this change either.

## What remains unproved

- **Substitution across frames:** there is no case where Y declares a conflicting S0 relation while X is evaluated, where X declares its own live successor, or where a rebased X′ shares X's enactment. The fixture also checks only `covers_outputs`, not every support or offer consumer.
- **Fixed work selection:** `item()` still calls the possibly framed `self.j`, while `_transformation()` builds unframed `Judgments`. The packet does not show whether `_target_work`, `judged_content` or `_key_of` are frame-independent. This is an open check, not a finding.
- **I1/I4 stop condition:** the recovery fixture describes one recoverable path where the deleted unit stays declared and has an exact revision. It does not show that every reachable, still-equivalent frame has an admissible basis. Removed declarations, ambiguous or malformed continuations, unavailable exact entries and rebases remain open. The stop condition is neither triggered nor discharged.
- **Schema 2:** the diff adds a schema-2 variant for `PendingDeletion`, but none for `AdmissionFrameIsolation`.
- **Identity:** I could not bind the three IDs in `git-identities.txt` to Git objects. The supplied `review_coverage.py` does contain the patched line.

**Minimum follow-up:** resolve SC-A, then add live-successor cases for both an unrelated Y and X's own frame, with a comparison before and after integration. Include the relation-removal case and Y-to-X substitution.

This verdict covers only the supplied source delta. It does not establish test results, freeze the candidate or authorize integration.
