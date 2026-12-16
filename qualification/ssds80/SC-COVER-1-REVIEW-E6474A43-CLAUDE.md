# Independent Claude Opus 5.5 review of A22 coverage

**SERIOUS CHALLENGE SC-1.** The review found that an earlier deletion can still be credited after a temporary
return under another selector. The exact candidate received a scoped technical **NO-PASS**. A22 stays before freeze.

The user authorized sending the pinned packet to Claude. The API verified `claude-opus-5-5` as the sole model.
The reviewer had Read, Grep and Glob access to a snapshot without the object store or command access. There were
no permission denials. The packet manifest SHA-256 was
`1e98e8f8175b27f23dda306441cf72b9a0ce8a9f1200b1b8c3ccaa3a9e2676f7`. The unchanged API receipt is
`manual-contain/CLAUDE-OPUS55-A22-E6474A43-RECEIPT.json`, SHA-256 `d1a0f25800c486cb09d217d45c8d13cc1a15f892ffaa05b9366984cba0c81789`.

The implementer separately verified the object identities and byte-identical production source from `c0a56951`
through `e6474a43`. The accepted detailing already distinguishes the fixed item target, the admitting state,
and evaluated current support. Its rule that a later state cannot supply missing evidence at admission resolves
B-1 for this build: a later restored witness may regain support only if the review met the admitting-state
minimum. This remains subject to follow-up independent review. SC-1's trajectory needs an unrelated admitted
scope integration to change selectors. Absorption alone does not adopt changed scope declarations here.

## Reviewer's report

**Verdict: NO-PASS (scoped technical).** One serious challenge breaks the accepted SD-329 provenance constraint. There is also an owner-reading gap and an evidence-binding defect. All findings come from reading the source; I executed nothing.

## Bindings checked

- **Candidate:** `e6474a43…` / tree `099fc05c…` (from `owner-decisions.md`). I have no git tool here, so I could not verify these against the object store.
- **Blob chain:** the `repair.diff` index lines match the proposal's baseline blobs: catalogue `f3be9c40→40760a77`, `TreeView` `efbcf032→5808596f`, `Workflow` `726e441d→a8e7bac2`. They also chain from `a22-before-repair.diff`: workflow `d281e06e→726e441d`, history `6bb9aa5c→fd8a573d→(repair)`, Manual `451bf5f3→2a68b0b2`.
- **I2 change not in the packet diff:** I2 now contains the SD-329 text (`SSDS-8.0-G2-INTEGRATION-DESIGN.md:675-687`), but `repair.diff` doesn't include that change. I reviewed only the current I2 text.
- **Product tree unverified:** the qualified product tree `c0a56951…` can't be tied to tree `099fc05c` with the tools allowed.

## Serious challenge

**SC-1: An earlier deletion by the same work is still credited after the piece came back under a changed selector.**

- **Owner:** `ReviewCoverage._before_deletion`, `orchestrator/src/ssds/derivation/review_coverage.py:181-201`.
- **What the rule requires:** detailing 3 asks for "uninterrupted verified absence through the judged state. If the piece returns before that state, an earlier deletion is no longer the cause." Detailing 4 defines "returns" to include a live region for the same unit under another selector, or a rename continuation. I2:678 and SD-329 require work provenance.
- **What the code does:** the backward loop (`:190-200`) only tests `after.resolution(term).missing` for the original term at each position. `_restored` (`:203`) is applied only at `work.position` and at the evaluated state (`:170-171`), never in between.

**Smallest desk trajectory** (item review; one whole-file cover `c` on `records.md`; member `m` declared with `anchor "m"`):
1. k1: part A of item K removes `m`'s markers and keeps the dead declaration.
2. k2: a foreign absorb rescopes `m` to `heading ["M"]` and adds that section. `m` is live, so `m` has returned.
3. k3: a foreign absorb rescopes `m` back to `anchor "m"` and removes the section.
4. k4: part B of K integrates elsewhere.

An item PASS with target `at = k4` and basis only `content(c, rev_k4)`:
- The loop sees `anchor m` missing at k4, k3 and k2, and credits the k1 transition (same key `K`).
- `_restored(m, …, view(k4), k4)` is false, because the scope is unchanged and no successor exists.
- So the PASS is admitted and supported. SD-329 says it should be refused with `REVIEW_BASIS_MINIMUM`, because the judged absence comes from the foreign change at k3.
- A rename variant also works: k2 adds `m2` with `renamed_from: [m]` and content, and k3 removes it.

**Materiality:** the cover still measures the judged state, so I don't think unmeasured bytes get certified. The breach is that the deletion is attributed to work that didn't produce the judged absence, which is the constraint SD-329 accepts.

**Fix discriminator:** at every k in the loop, apply the member-level and continuation test that `_restored` applies (a live effective region of `m` under any selector, or a live lineage successor). Then add the trajectory above as a signed fixture.

**Evidence status:** source inference only. No retained signed evidence covers an interruption before the judged state.

## Other blockers

**B-1: For already-admitted `/4` item reviews, "initial coverage at admission" is not read in the admission state.**
- **Rule:** I2:680 says "Read initial coverage at the review's admission (SD-268(c))". The catalogue §5.5 text (repair.diff line 10) says "the witnessed minimum at admission".
- **Code:** `ReviewCoverage.item` (`:88-94`) sets the historical state to the target's `at`. `missing` (`:110-128`) then checks only that state and the evaluated state. A fresh admission gets the admission-state check because the trial view is the evaluated state (`engine.py:2051-2067`). A review admitted under `/34` never gets it.
- **Trajectory:**
  1. k1: target state; the dead member's absence is validly witnessed.
  2. k2: a foreign marker-only restoration; the cover revision is unchanged.
  3. k3: the item PASS is admitted under the baseline reader, which accepted whole-file containment.
  4. k4: a foreign marker-only re-removal.
  - Result: the corrected reader shows `current = F` at prefix k3 but `T` at k4. The same review submitted fresh at k3 would be refused.
- This conflicts with detailing 5's "same derived predicate as newly admitted ones." It is arguably harmless in content terms, since k4 equals k1 after normalization. **An owner ruling is needed:** either latch an admission-state failure for pre-repair reviews, or say explicitly that it is a non-latched current read. Transformations are not affected, because `_transformation` uses the review's own position (`:96-107`).

**B-2: The qualification is not fully hash-bound.**
- The digest given for `61-codex-a22-repair-regression.log` (proposal line 101) is 70 hex characters, so it can't be a SHA-256. That leaves the "Component and workflow regressions" row unbound.
- Rows of the acceptance matrix with no evidence in the Build qualification:
  - pending-transformation re-review after witness loss (needed for the "stop at I1/I4" condition);
  - an open challenge with a qualifying sibling;
  - the offer-specific two-sibling split;
  - unrelated deletion and reappearance under a surviving alternative selector;
  - a zero-length file;
  - missing versus ungoverned or unreadable controls at the signed level (`LookupEvidence` is a unit test);
  - only three of the seven "drop each discriminator" mutations.
- `test_sc_cover.py` contains no interruption-before-judged-state case. SC-1 would have been caught by one.

**B-3:** The full A22 suite has not run. Freeze, integration and L10 are not approved, per the request.

## Hypotheses and review limits (no concrete trajectory)

- **H-1:** `Workflow.covers_outputs` (`workflow.py:1222-1230`) uses `self.s.view` whenever `self.s.frame is not None`, even when the frame belongs to a different transformation Y. A REVIEW(X) for a pending X ≠ Y, evaluated from a frame-Y workflow, would compare against a tree without X's candidate. I found no consumer that matters: `collateral` reads evidence only. Recommend the guard `self.s.frame.x.id`/enactment == X's.
- **H-2:** `_successor_edges` reads admitted structures and S0 relations. Relations authored only in a frame (`ssds:rel REPLACES` inside another candidate) are not continuations there. This matches the existing `queries.lineage` reader, so I did not pursue it further.
- **H-3:** The class-level `lru_cache` on `ReviewCoverage.missing`, `_before_deletion`, `_successor_edges`, `_transformation` and `item` keeps every instance, `TreeView` and `Frame` alive for the life of the process. This is a performance concern for long replays; `Judgments._target_work` already does the same.
- **Dispatcher offer merit:** `requests.py:140-146` has no per-review offer-merit test, so a Dispatcher-issued integration can still be refused `REF_REVIEW` by Admission. This predates the repair and is out of the claim.
- **Behaviour change to flag to the owner:** on `/4` heads, `integration_reviews` (`workflow.py:1923-1931`) now requires `current ≥ T` unless provisional is allowed. It applies to every integration, including ones whose reviews were admitted under `/1-3`. A P-current review that has offer merit no longer satisfies `REF_REVIEW`, and some cases that used to be admitted (discharging review ≠ supporting review) now get `OBLIGATION_PREDICATE_UNMET`. This matches the proposal, but it goes beyond the coverage defect.

## Counterexample attempts that held (source inference)

**Container certifies bytes it doesn't measure:**
- `_measured` (`:28-57`) reads `term_resolutions`, the same regions `cid` hashes (`view.py:284-313`). It adds `_owner_runs`, which carries normalized member bytes plus kind and domain.
- Duplicate heading: a term with multiple matches gives `None` and no interval.
- `MEMBER_OUTSIDE` or overlap leave the member with no effective region, so the check fails (`:150`).
- `ssds.unclassified` and pins are excluded (`:143`, `:150`).
- Deletion requires a resolved file/path term on the same file, or a covering prefix (`_covers_lookup` `:60-74`). A prefix `cid` binds the file list under it.

**Marker-only changes:**
- A present piece is compared by normalized offsets relative to the term, so moving markers is detected (the signed `MoveBetweenEqualSpans` confirms this).
- For absence, the lookup is re-read directly (`:167`).
- `_anchor_missing` (`resolve.py:114-132`) uses the same classifier as `_anchor`. It gives no credit for C-like or comment-leader-only types, fails closed on an extra argument or an unterminated `<!--`, and requires the file to parse for `.py`.

**Changed successor selectors at the evaluated state:** `_restored` treats any non-missing new term, or a live successor, as a return; an unresolved one counts as live, which is conservative.

**A later head rescuing an inadequate basis:** `alternatives` and `_witness` require the historical and evaluated checks together. Transformations are read at `D_p[X]`, including `same_work_content`.

**Unrelated deletion:** a same-selector return followed by a foreign re-deletion is rejected by the key check (`:196`). Only the changed-selector case escapes (SC-1).

**Cutting support and dependent records:**
- The S2 guard (`support.py:286-287`) and `judgment_lost` (`:330-338`) do the cut.
- `record` mode propagates it through `value(current)`. `standing` reads `base` and `identity` is `T`, so both are preserved.
- Answer identity is unchanged, because `answer()` does not test coverage.

**Same-review conjunction:** in Admission (`engine.py:2712-2720`) and the Dispatcher (`integration_review_ready`), with the `STALE_RETAINED → OBLIGATION_PREDICATE_UNMET → REF_REVIEW` order kept.

**Same-state cycles:**
- For items, the guard descends through `_target_work → _item_scope → Workflow.historical(at < position_of(rid))`. That path is already reached by `base → nonind → judged_authors`.
- For transformations, `State(h, p)` reaches only `producing_context` at the issue position, which is strictly earlier, plus frame and tree readers.
- `lineage_edges` uses the `h.view(k)` structures for `k ≤ through` and S0, without going through S2.

**Recovery:**
- Row 2(a) `REVALIDATE` uses `judgment_lost` (`workflow.py:1604`), keeps the HUMAN holder, and keeps S-30 (ii) and S-45 precedence.
- A22 §13.7 derives `REVALIDATE` only while the item is reviewable, so it does not compete with route 4.
- The principal-only end `_extra_end` (`items.py:1673-1689`) and `_review_revalidations` both include coverage loss.

**`/1-3` compatibility:**
- `applies` gates on the ruleset at admission.
- `resolve` regions, `cid` and `rev` are unchanged: the `governed` callable change only adds the `missing` flag.
- The legacy Dispatcher predicate is equivalent (`self.d.passing` ≡ `passing`).
- The `item_review_coverage` consumers are gated to `/4` (`render.py:808`, `items.py:1283`).

## Retained signed evidence vs. inference

The proposal reports signed scratch evidence for:
- baseline false discharges, by three trajectories;
- corrected-reader fresh refusal, support cut, `STALE_BASIS` on the dependent record, standing/identity controls, the revalidation-ready path and route 4 at schema 1 and early schema 2;
- authenticated replay of four captured chains, and three mutations.

I relied on those summaries only as far as the given hashes allow, and log 61's hash is invalid. Everything in SC-1, B-1 and H-1 to H-3 is inference from source.

## Not exercised

- Anything executed: no tests, no git object verification, no bundle or `evidence.json` digests.
- Pending transformation frames after rebase (`h.rebased`) with indirect witnesses.
- Multi-file composite covers where a member spans covers.
- Frame-role `role_sat` interaction for output entries after the head edits a covering file.
- Schema-2 A21 interactions.
- The I2 text delta from `41457e2f`.
- The Manual's §5.10(b) wording, which is unchanged by the repair.

## Required follow-up

1. Fix SC-1 in `_before_deletion` and add the signed interruption fixture.
2. Get an owner ruling on B-1.
3. Correct and re-bind the log 61 digest, and provide signed evidence for the unevidenced acceptance-matrix rows (especially the pending-transformation stop condition).
4. Resolve or close H-1.
5. Then run the full A22 suite on the frozen candidate.
