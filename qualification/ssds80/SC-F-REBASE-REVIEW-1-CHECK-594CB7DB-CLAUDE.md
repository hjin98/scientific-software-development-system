# Check of SC-F-REBASE-REVIEW-1 (Claude family, independent; governing SSDP 7.2.1)

Candidate: `CLAUDE-F-REBASE-REVIEW-1.md` and its `evidence/` (hashes verified against `evidence/SHA256SUMS`, all OK).
Clone: `$TMPDIR/r216` (`/tmp/claude-1000/r216`), branch `claude/round-216` at `594cb7db`, read-only. Nothing in the
repository was changed except this file. No commit, push, network or real ledger. One job at a time. I did not
launch agents. I checked and did not repair.

## Verdict: UPHELD NARROWER

Three parts of the challenge stand. The fourth, the framing that the Manual and catalogue say `X` cannot integrate,
does not stand.

1. **Upheld: a D3 gap with its direction already settled.**
   - When no passing review of `X` can support an integration, `X` waits with no derived end. In the refinement
     member nothing is derived at all.
   - That contradicts three owners:
     - catalogue §10.4, last paragraph: a `REVIEW(X)` family obligation "is derived only while what it judged can
       still be current … so none waits on a revalidation that no admissible answer can satisfy";
     - I1's own principle: the latches exist "so that no candidate waits on an integration Admission must refuse";
     - I6's claim "Every wait has a bound … a wait on a review has its `REVALIDATE` or `REVIEW(X)`", which is false
       here.
   - Manual §5.10 (b) and Manual §8.3 step 7 (architecture.md:661) settle the direction where content really
     differs: "is refused as a new iteration", and "like every refused integration of a pending candidate, is a new
     iteration (§10.4)".
   - I1's ends are an enumerated list, so D4 cannot add the missing latch. The earliest affected owner is the
     integration design I1, with I6's bound list (D3).
2. **Upheld: a real ambiguity in a stakeholder-accepted text, which decides the rescope member.**
   - G2 revision 11 row 3 and SD-244 say the minimum is "a `content` entry on every unit of its judged content `W`
     …, its coverage read in the state the review is admitted in".
   - Row 3's helper sentence says instead "reading `W` and I2's containment in `X`'s fixed base frame".
   - As built (`Workflow._covers_judged_content`, workflow.py:1118ff, called through `covers_outputs` at
     workflow.py:1091-1106), coverage needs an entry at the base-frame revision `bc30…`. Step 2 refuses that revision
     (`REF_REVISION`). So the two clauses diverge exactly on this member: SD-244's wording admits the renewed review
     (V1), and the helper sentence refuses it.
   - The analysis cites only the helper sentence.
   - The owner is row 3 (the stakeholder, through the register).
3. **Not upheld as an owner conflict: the "cannot integrate" camp.**
   - Manual §5.10 (b) fixes `W` by `id(X)`. It refuses support only "where the content the integrated state gives
     the same work in the same scope differs from `W`".
   - The texts read that as content, not as unit-revision labels:
     - Manual §1.5: "A unit's revision hashes its content and its semantic declarations", so a revision is not the
       content; and the Git tree entry is "the one representation … for every comparison of owned content";
     - R14: "what is compared is what each judged, never the name under which it was judged";
     - register §5.10 (a) RR-2 row: "the content, at the target's state";
     - Phase F plan 5d (line 2082): "judged the content the merged state integrates";
     - I2: "One structure, the frame's", "Coverage reads containment", and bullets 1-2;
     - row 3: "I2's containment".
   - The built `Judgments.supports_integration` (judgment.py:817-823) is a frozenset equality of `(unit, rev)` pairs.
     It computes one side at the base structure and the other at the head structure (judgment.py:784-793).
   - For the byte-preserving refinement (and, from reading the code, the new-unit case), that helper is the only
     thing blocking `X`: variant V4 below. That is a D4 realization defect against I2, row 3 and §5.10 (b). At most
     it needs I2's author to state the support check by containment. It is not a choice for the stakeholder between
     (A) and I2.
   - Recommending (A) for these members would override I2's bullets 1-2 and SD-241's answerable re-review. It would
     not reconcile them.

## Answers to the four checks

### 1. Reproduction

I reran all three supplied probes on the clone. Logs are in `$TMPDIR/chk/logs/`.

- `probe_q09_stuck_routes` matches `repro_594cb7db.log`.
- `probe_f_rebase_review_routes` matches its log.
- `probe_refinement_control` matches its log byte for byte (timing aside).
- The first two differ only in record ids (review ids and end-record ids), which depend on time. Every unit revision
  is identical: `bc302…`, `cdea5…`, `423c5…`, `5d101…`.
- Every refusal code and status line is identical.

### 2. Owner conflict, or a D4 defect?

- **Is the non-merit reading the owner's?** Yes; it is not a D4 mis-classification.
  - I6 lists `OBLIGATION_PREDICATE_UNMET` among the codes that "wait". F35's "every reason judges the candidate
    itself" is "kept as built".
  - The code matches I6: `MERIT_CODES` and `on_merits` (checks.py:71-79).
  - The `OBLIGATION_PREDICATE_UNMET` comes from `legality.request_codes` (legality.py:151-157, the claimed predicate
    in the trial). It does not come from `pending_codes`.
- **The classification is moot.**
  - The Dispatcher never submits. `integration_due` marks `review` unmet whenever no passing review
    `supports_integration` (requests.py:141-144). The analysis's own status lines show `due.unmet=('review',)`.
  - So in the Dispatcher-driven flow no integration is refused, and no end 2 fires in either member.
  - Reclassifying the code would not close the strand.
- **Texts the analysis did not cite.**
  - Manual §8.3 step 7 says that every refused integration of a pending candidate is a new iteration. That is in
    tension with I6's all-merit rule, but the tension is again moot.
  - The decisive text is catalogue §10.4's last paragraph, which already forbids the open, unanswerable
    `REVALIDATE` that I observed.
- **Does I1 or §10.4 already route the case?**
  - Catalogue §10.4 routes "an integration refused for stale retained units" to a new iteration. Its last paragraph
    stops `REVIEW(X)` and its revalidations from being derived once they cannot be satisfied.
  - The code fails to derive that stop, and I1's enumerated ends do not include it. Repairing it needs an I1 end, so
    it is D3, not a code-only D4 defect: part 1 of the verdict.

### 3. Alternatives

- **(A) New iteration, fail-closed.**
  - It is described correctly, and it is sound as a latch for real content differences.
  - It is minimal in text but not in effect. Its predicate inherits the label comparison, so it discards sound work
    on every byte-preserving refinement, new-unit declaration or term-only rescope made by any concurrent change.
  - It needs I2's bullets 1-2 and SD-241's "a re-review can answer" to be withdrawn.
- **(B) Re-review against the rebase.** It is described fairly. It is the largest option: it touches L4b and row 3's
  fixed `W`.
- **(C) Compare by bytes under one structure.** It is mis-scoped.
  - The analysis says (C) cannot fix the rescope member. That holds only if the minimum's coverage keeps the label
    reading.
  - Extend content/containment to the coverage helper as well, as SD-244's "coverage read in the state the review is
    admitted in" allows. Then the rescope member integrates after a re-review.
  - V1 shows that coverage is the only admission blocker. V3 below shows that the two helpers are the only
    integration blockers.
- **Better alternative (D) = (C') + (A').**
  - **(C'):** content and containment under one structure, in both `supports_integration` and the minimum's
    coverage, read by the Dispatcher gate as well.
    - This realizes I2 and row 3, and fits SD-244's wording.
    - Its open point is the rescope member's coverage clause (verdict part 2), which is the stakeholder's to
      settle.
  - **(A'):** an I1 latch keyed on the repaired support check failing, meaning the integrated content really
    differs. One example is an enactment with the same prose that integrates after `X` was issued: `_work_changes`
    is read at the head (judgment.py:791-793). That member was not probed.
    - Its direction is settled by Manual §5.10 (b) and §8.3 step 7 and by catalogue §10.4.
  - **Caveat for (C'):** a head change that moves `X`'s bytes under a unit of another domain or kind could change
    which reviewer is qualified. (C') must treat that as a support failure, which sends it to (A'), or as a
    re-review. It must not carry the old review across.

### 4. The interim (fail-closed, disclosed at L10)

- **It is safe for integrity.**
  - Nothing integrates wrongly. The Dispatcher does not submit, and Admission would refuse.
  - Row 3 states that no transformation or item-level review target reaches the real ledger under F1. I did not
    verify that statement.
- **It is not bounded.** The L10 disclosure must add four points:
  - the refinement member is a silent strand: no open obligation and no human attention;
  - in the rescope member, `REVALIDATE(review)` is open, held by `REVIEWER`, and cannot be answered. Whether the
    Dispatcher keeps issuing futile reviewer tasks was not probed;
  - the escape is an adverse `NO_PASS` or `ACCEPTANCE FAIL` recorded on sound work. That record is never lost, and
    under a content reach (§5.10 (c)) it would veto the next iteration's passing review of the same bytes until
    relief;
  - the unprobed new-unit and same-prose members.
- The interim is acceptable only until the transformation-review gate lifts. It does not replace the repair.

## Material findings

- **F1 (material). The refinement member is mis-stated.**
  - In the analysis, `X` "ends" only because the probe submits the integration by hand.
  - Through the Dispatcher, `integration_due` reports `('review',)`. `REVIEW(X)` is answered (`open=False`), no
    `REVALIDATE` is derived, and `X` strands silently.
  - So the strand is wider than reported.
- **F2 (material).** The "cannot integrate" owner camp is overstated (verdict part 3). The Manual and catalogue
  condition non-support on content differing.
- **F3 (material).** Row 3 has two divergent clauses on the minimum's coverage (verdict part 2). The analysis cites
  only the one that refuses.
- **F4 (material). (C) is mis-scoped**, and (D) is complete for the label-only members (V3, V4).
- **F5 (material). A member with a real content difference exists by code reading**: the retained same-prose
  enactment. It strands the same way, so a latch like (A') is needed under any reading. Not executed.
- **F6.** "Never ends except by an adverse human judgment" is overstated. Ends 3 (a later own-unit move), 5, 6 and 8
  can still fire by chance. The precise claim is that no derived route answers or ends `X`.
- **F7.** An `EQUIVALENCE` of s1 from `bc30…` to `cdea…` (REPRESENTATION, frame `X`) is admitted, but it does not
  restore the old review. `REVALIDATE` stays open and `due` is unchanged. So that route is closed as built.
- **F8 (material for the interim).** The adverse-judgment escape poisons the next iteration (check 4).

## Checker evidence

The checker's probes are in `$TMPDIR/chk/mine/` and were run from `orchestrator/` with `PYTHONPATH=src:.`:

| File | sha256 | Result |
|---|---|---|
| `probe_check_routes.py` | `adc0ccf0…7f3fca` | rescope: `REVALIDATE open=True holder=REVIEWER`, `REVIEW` answered, `due=('review',)`; after the EQUIVALENCE, unchanged. Refinement: only `REVIEW` (answered), `due=('review',)`, `pending=True` |
| `probe_check_v3.py` | `b9955688…c1d11f` | V3 (rescope, `covers_outputs` and `supports_integration` forced True): renewed review ACCEPT, `due=()`, integrate ACCEPT `()`. V4 (refinement, support forced True): `due=()`, integrate ACCEPT `()` |
| `logs/probe_check_routes.log` | `c1aeb9bd…388a55` | |
| `logs/probe_check_v3.log` | `543ba126…2a57cea` | |

A forced `True` stands in for a content comparison that would hold on these histories (the bytes are identical). It
is not that comparison, and no content-comparison implementation was run.

## Required answers

1. **Material findings:** F1-F5 and F8. F6 and F7 are minor.
2. **Realized results and gate evidence:**
   - I prepared no gate evidence.
   - I reviewed and reran diagnostic probe results on test fixtures only.
   - Null envelope, examined:
     - the three supplied probes, rerun;
     - the derived obligations and the Dispatcher's `integration_due` in the rescope and refinement histories;
     - one EQUIVALENCE route;
     - two throwaway variants.
   - Null envelope, not examined:
     - the new-unit and same-prose retained members;
     - the Dispatcher serve pass and how it issues tasks;
     - renames, splits, and domain or kind moves;
     - the `CONTRACT` and partition-part paths;
     - item-level reviews;
     - the real ledger;
     - any suite.
3. **Variants:** 2, both throwaway in-process monkeypatches with no file changed.
   - **Kind:**
     - V3: `Workflow.covers_outputs` and `Judgments.supports_integration` forced True, on the rescope history;
     - V4: `supports_integration` forced True, on the refinement history.
   - **Selection criterion:** whether anything besides the two label-reading helpers blocks integration. Neither
     variant is a candidate fix, and neither was selected.
   - **Data:** the fixture-built histories of the analysis's probes (PG12-Q slice 2a lineage), with no held-out
     data.
   - **Lineage:** imports from the analysis's probe tools, copied verbatim and hash-checked.
   - I also re-executed the analysis's own V1 and V2 inside its probe. Those are its variants, not new ones. The
     EQUIVALENCE route and the observation probe are controls, not variants.
   - Nothing was changed after seeing results, except fixing an import name (`Judgment` to `Judgments`) before the
     first successful run.
