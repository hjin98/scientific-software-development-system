(Verbatim record, saved by the Claude subagent recording gate-lift plan revision 219: independent same-family third recheck. Candidate: `d6fdc743`: part (a) PASS, part (b) PASS (test-gap note: P2a). Author: Claude family (Anthropic; Opus 5.5 subagent). The body below, trailing blank lines aside, is unchanged from `scratch-l9-2026-11-20/round-218/recheck-3-f-rebase-repair-claude.md`, retained scratch that is not committed; its file names and relative links refer to that folder.)

# Recheck of the B4 repair: SD-268 (a) and design revision 17 (b)

Claude subagent; governing SSDP 7.2.1; `software-design` independent Review. Candidate: `claude/f-rebase-repair` at `d6fdc743`, delta from `028ac28a`: `64a63513` for part (a), `d6fdc743` for part (b).

**No SERIOUS CHALLENGE.** B4 is closed, B3 is still closed in both directions, and I found no new blocker.

**Verdicts: (a) PASS. (b) PASS.** One non-blocking test-gap note on (a).

Boundaries kept:
- Read-only clone at `/tmp/claude-1000/rechk-f-rebase-3`; afterwards its working tree is clean at `d6fdc743`, and the main repository is unchanged.
- Nothing was committed or pushed, there was no network use, and I touched no real ledger or `~/.ssds`.
- Every job ran serially with the load checked first; it was between 7 and 13 throughout.
- I launched no agents and ran no full suite.

## (1) B4 — CLOSED; B3 — still CLOSED both ways
- **Reorder member** (my probe: `X` edits H2's section, the head moves H1 after H2, the merge is clean): now support `[True]`, **`ACCEPT ()`**. It was `REJECT STALE_RETAINED` on `028ac28a`.
- **B3 insertion member:** `ACCEPT ()`; its appended control: `ACCEPT ()`.
- **Module on the clone: 19 tests OK (225 s).** They include:
  - `SpanCoalescing`: the head inserting a section between two judged sections, and its reverse, removing one, through the real owners;
  - `Reorder`: two sections of one unit, and two units of `W`.

## (2) The derivation
- **Per-term identity is the content owner's.**
  - `TreeView.content` hashes, for each unit, one `cid` per term over `term_resolutions`, in declared order.
  - `cid` hashes that term's normalized body: one span for file, heading, symbol and anchor terms, and path, mode and body per file for a prefix term.
  - `_term_runs` reads exactly those resolutions.
- **Equal revisions mean each term's content is the same bytes in the same order.**
  - Check 1 compares `rev` for every unit in `W_now ⊇ kept_now`.
  - `rev` hashes `content` and `sem`, so equal revisions give equal `cid`s and equal bodies, up to hash collision.
  - The pieces from `owned_pieces` concatenate to the same normalized body, because ownership cuts fall on line boundaries and anchor lines are never split.
  - Edge cases:
    - **empty resolution:** an `ABSENT` term gives no runs in either tree, and its `cid` would differ if it resolved in only one;
    - **emptied span:** `Span(p,a,a)` gives no pieces in a non-empty file, in both trees;
    - **pin term:** no bytes;
    - **symbol term:** one span;
    - **residual parts:** read as their composite, unchanged from before;
    - **`ssds.unclassified`:** keeps its owned-bytes region, and its `content` encodes owned bytes plus the other owners' identities, so a kind move there already fails check 1.

## (3) Reach and escapes
- **The reach is not narrowed.** `_partition_tests` gives each unit either its `initial_regions` region (the `_merge` of all its resolved terms) or `ABSENT`. For every kept unit, the union of its term resolutions is therefore exactly its region, the bytes the earlier cross-tree reading covered, including composite prefix terms (N1's reach).
- **Probes re-run on `d6fdc743`:**
  - P1, P1c and P2: `REJECT STALE_RETAINED`.
  - **P2a (new):** the head wraps `pkg/b.py`, inside `s1` and never touched by `X`, in `k2` anchors (`EVIDENCE_RECORD`). That owner is visible only across trees: in `M_n(X)` the line belongs to `k2`, in `tree(C)` to `s1.~`. Result: support `[False]`, `due review`, `REJECT STALE_RETAINED`.
  - P3: still refused by the structure owner before the guard is reached (`SCHEMA_UNSUPPORTED`, Q-F6 (ii)).
- **My mutant M-R** (the cross-tree read skips composite units), after a no-op: killed by the module's anchor test. Under it, P2a flips to `ACCEPT ()`.
- **Test-gap note (non-blocking).** No module member pins the cross-tree reach over composite bytes `X` did not write. The module's reach test uses a file-scoped carve, which the one-tree reading already catches. So a mutant narrowing the cross-tree read to paths `X` changed would likely survive the module (by reading, not run). Suggest adding P2a as a test; N1's reach is still awaiting the owner anyway.
- **Splitting the cross-tree and one-tree readings opens no escape that I found.** Base versus `F` on `tree(C)`, and the deleted content in `tree(B)`, are each compared on a single tree, where position equals offset.

## (4) Part (b)
- B4's members (one unit, and two units of `W`) are in end 9's "do not end" list.
- R-b1 is fixed in both I6's `/1`-`/3` bullet and §10: "whether or not its bytes moved into a unit of another kind … unless another end (end 5, say)". My `FrozenCarve` on `/2` agrees: support false, `due review`, pending, no end.
- I6's `/4` scoping is unchanged and correct.
- N1's reach is still marked as the reading taken, for the owner to confirm.

## (5) Not disturbed (by reading)
- The delta touches only the guard's cross-tree reading in `same_work_content`, so SD-268 (c) coverage and the `/1`-`/3` branch are unchanged. The frozen-system and coverage members pass in the module.
- Cache: `ssds-derivation/16` is sufficient, since it exists only on this branch and no real ledger was used.

## Executed evidence

| Run | Result |
|---|---|
| Module on the clone | 19 OK |
| Probes in copy `/tmp/claude-1000/rechk-probe/orch3` | Reorder and B3 with its control `ACCEPT`; P1, P1c, P2, P2a `REJECT STALE_RETAINED`; FrozenCarve pending, no end; P3 refused by the structure owner |
| No-op (2 tests) | OK |
| M-R (`/tmp/claude-1000/rechk-probe/mut-r`) | killed (anchor test) |

## Not examined
- the narrowed-to-paths-`X`-changed mutant (by reading only);
- moves into a real other domain (D1, D2, D4);
- `CONTRACT` and partition paths;
- frame `X'`;
- the same-prose enactment member (F5);
- a ledger adopting `/4` partway through;
- symbol-term reorders;
- performance, the full suite and real ledgers;
- the other 39 `/4` modules.

## Required answers
1. **Material findings:** none blocking. B4 is closed and B3 stays closed. The one non-blocking note is that the module lacks a test pinning the cross-tree reach over composite bytes `X` did not write (P2a). No agents were launched.
2. **Realized results or gate evidence:** none. No scientific realized results were produced, run or reviewed, and no gate evidence was prepared. I ran probes, the module and one mutant on signed scratch fixtures only.
   - Null envelope, examined: the module's 19 members; Reorder; B3 and its control; P1, P1c, P2, P2a, P3; FrozenCarve; M-R with its no-op.
   - Null envelope, not examined: the list above.
3. **Variants:**
   - One product mutant (M-R) plus a no-op, as a discrimination diagnostic. Nothing was selected.
   - The probes are scenarios, not variants. P2a is new in this pass; the others continue from my earlier rechecks.
   - No fixture was changed after seeing results.
   - Data: the module's lineage of signed scratch fixtures; no held-out data.
