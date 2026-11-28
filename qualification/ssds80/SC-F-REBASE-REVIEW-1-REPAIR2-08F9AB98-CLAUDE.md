(Verbatim record, saved by the Claude subagent recording gate-lift plan revision 219: author repair of B1 and B2. Candidate: `d655ecba` (part (a)), `08f9ab98` (part (b)) above `d60c87da`. Author: Claude family (Anthropic; Opus 5.5 subagent). The body below, trailing blank lines aside, is unchanged from `scratch-l9-2026-11-20/round-218/CLAUDE-F-REBASE-REVIEW-1-REPAIR-2.md`, retained scratch that is not committed; its file names and relative links refer to that folder.)

**No SERIOUS CHALLENGE.** B1 is a realization gap, and the SD-268 guard is realizable under existing authority: it needed no new decision. Both parts are repaired, each in its own commit. The new tests pass, every non-no-op mutant is killed, and the part (b) text is ready for its re-check. End 9 is still not built, and the cache stays at `ssds-derivation/16`, as you asked.

## Commits
Clone `/tmp/claude-1000/f-rebase-repair`, branch `claude/f-rebase-repair`. Nothing pushed; the working tree is clean.
- `d655ecba` — part (a) repair (B1, N1, N2).
- `08f9ab98` — part (b) repair (B2, N1, N3, N4).

These sit on top of my earlier `c777835a` and `d60c87da`. `git diff --check 53754860..HEAD` is clean. I used at most one test job at a time, ran no full suite, and touched no network, real ledger, `~/.ssds` or `PROTOCOL-RELEASE-STATE.yaml`.

## Part (a): what changed
- **B1, the guard now reads the integrated state.** It compares runs of (innermost owner kind, domain, normalized bytes) over the bytes of W in three readings:
  - tree(C) under the base structure;
  - tree(C) under F;
  - M_n(X) under F.

  Runs carry bytes in the §1.5 representation, with anchor lines removed, so the trees are matched by content, not by offset. An anchor-scoped owner added by the head is now seen.
- **New public method.** The runs come from `TreeView.owned_pieces` in `content/view.py`. The content component owns ownership and normalization, so derivation imports nothing private.
- **N2, deleted content.** A unit of W with no region in tree(C) was compared by id. It is now read in tree(B), where its bytes are, under both structures, with the same containment and guard. A unit with a region in neither tree is compared by kind and domain.
- **N1, reach.** The guard covers every byte of W, including bytes of a composite that X did not write. That is the reading taken; it is stated in the docstring and pinned by a test.

## Tests and mutants
Six new tests in `orchestrator/tests/ssds/test_phase_g_judged_content_one_structure.py`, on signed scratch fixtures (the module now has 15 tests, all passing on the committed tree):

| Member | Expected and observed |
|---|---|
| Anchor carve of another kind (the check's P1) | unsupported; `due` shows `review`; refused `STALE_RETAINED` |
| Same-kind anchor control | integrates |
| Carve of another kind over composite bytes X never wrote (P2, the reach) | unsupported |
| Deleted bytes carved into another kind | unsupported |
| Deleted bytes carved into the same kind (new label) | supported |
| Semantic declaration added on `s1`, no byte of W moved | unsupported |

The deletion members needed a legitimate route. Deleting a declared file is refused `AUTH_ILL_FORMED`, and editing the manifest on both sides is an own-unit move. So an earlier change declares a prefix part `q`, and X deletes only its file.

Mutants ran serially, each in its own `orchestrator/` copy, with the no-op first:

| Mutant | Killed by |
|---|---|
| support half removed | 7 tests |
| coverage half removed | V2 |
| guard removed | 3 tests |
| integrated-state read alone removed (B1) | the anchor test |
| `/4` branch on every system | the 3 frozen subtests |
| content check removed | the semantic-declaration test |
| deleted-content comparison removed (the check's M1) | the deletion test |

The content-check mutant first survived the round-2 run. The byte-carrying runs already catch byte changes, so check 1 now matters only for semantic declarations; the new semantic-declaration test kills it on rerun.

**Regression:** all 40 `/4` modules pass (job D), with only the pre-existing `expectedFailure` cells. A docstring-only rewrap landed after job D had loaded the new module; that module passes again on the committed tree.

## Part (b): what changed in revision 17
- **B2, §10 restated:**
  - with part (a) repaired, Admission refuses `STALE_RETAINED` on the members probed;
  - in the Dispatcher-driven flow no attempt is made, so the wait is unbounded in practice;
  - how it can still end: a hand-made request (refused on merit, end 2), another latch, or an adverse judgment;
  - while it waits there is either an unanswerable `REVALIDATE(review)` or, where the old review stays current, a silent strand (F1);
  - the adverse-judgment escape: a `NO_PASS` review's content reach vetoes the next iteration's passing review of the same bytes, while an `ACCEPTANCE FAIL` stays on its triple (F8);
  - on `/1` to `/3`, frozen: the relabel strand remains, and the anchor-carve member integrates there. That last point is by reading, not executed.
- **N1:** end 9's text states the reach as the reading taken, for the owner to confirm. §10 discloses its churn.
- **N3:** the build location is corrected to `PendingReading._end_at`.
  - `ContractCandidate` inherits it.
  - A non-one-request principal integration reads `review_codes`, so the support check applies there too.
  - Proposal: end 9 applies to `CONTRACT` candidates. A test is planned; the one-request path is unchanged.
- **N4:** I6 now says the bound holds while the check has held at every admitted head; end 9 latches at the first failure.
- The cache is worded as "the next version; the merge sets it". The front matter and §11 record the check and these answers, marked not yet re-checked.

## Not done
- End 9 is not built.
- G2 revision 11 row 3's helper sentence is unchanged (its owner's job).
- No rename-of-a-deleted-unit member: it conflicts with X removing `u`'s block. The same-kind new-label control stands in for it.
- No full suite, push or bundle.

## Answers
1. **Material findings:**
   - B1, B2 and N1–N4 are answered.
   - The content-check mutant survived the round-2 run because the runs carry bytes, so check 1 is now only needed for semantic declarations; a new test kills it.
   - Deletion members are only reachable through a prefix part whose files X deletes, and not when both sides edit the manifest.
   - No agents were launched.
2. **Realized results or gate evidence:** no gate evidence was prepared. Tests and mutants ran on scratch fixtures only.
   - Examined: the new module's 15 members, 8 mutants, and 40 `/4` modules.
   - Not examined:
     - the full suite;
     - real ledgers;
     - the same-prose enactment member (F5);
     - moves into a real other domain;
     - executed `CONTRACT` and partition paths;
     - reviews declared in frame `X'`;
     - a ledger adopting `/4` partway through;
     - performance;
     - the `/1`–`/3` anchor-carve claim, which is by reading.
3. **Variants:**
   - Guard representation: 1 design, normalized owner runs, chosen from the check's suggested direction. The empty-run rule was refined by reasoning before any run (keep an empty run only for a byteless span).
   - Deletion fixture: 3 routes tried — deleting a declared file (refused `AUTH_ILL_FORMED`), removing `u`'s declaration (an own-unit move through the manifest), and an empty prefix part `q` (selected, because it is constructible through real owners).
   - Data: the same lineage of signed fixtures, with no held-out data. Mutants are not variants.
