(Verbatim record, saved by the Claude subagent recording gate-lift plan revision 219: author repair of B3. Candidate: `c14c0fd5` (part (a)), `028ac28a` (part (b)) above `08f9ab98`. Author: Claude family (Anthropic; Opus 5.5 subagent). The body below, trailing blank lines aside, is unchanged from `scratch-l9-2026-11-20/round-218/CLAUDE-F-REBASE-REVIEW-1-REPAIR-3.md`, retained scratch that is not committed; its file names and relative links refer to that folder.)

**No SERIOUS CHALLENGE.** B3 is fixed under existing authority: the guard's comparison no longer depends on how judged regions coalesce, B3's member and its reverse now integrate, and the revision 17 text changes are in. End 9 is still not built and the cache stays at `ssds-derivation/16`.

## Commits
Clone `/tmp/claude-1000/f-rebase-repair`, branch `claude/f-rebase-repair`, on top of `08f9ab98`. Not pushed; working tree clean.
- `c14c0fd5` — part (a): the B3 repair and its tests.
- `028ac28a` — part (b): the revision 17 text changes.

`git diff --check 53754860..HEAD` is clean. At most one test job ran at a time, with load checked first; no full suite, network, real ledger or `~/.ssds`.

## What changed
- **Part (a), `_owner_runs` in `derivation/judgment.py`.** Runs were keyed by span index, so the same judged bytes read as different runs when their region coalesced differently in tree(C) and M_n(X).
  - Runs are now keyed by path, in tree order.
  - Adjacent runs with the same (path, kind, domain) coalesce across span boundaries.
  - Offsets are no longer compared in the runs; containment still compares them, on tree(C) alone.
  - A path with no bytes keeps its owner as one empty run.
- **Part (b), revision 17 of the G2 integration design:**
  - (i) I6's review bullet is scoped to `ssds-rules/4`. On `/1` to `/3`, where there is no end 9, the unbounded relabel wait of SC-F-REBASE-REVIEW-1 is named as the one exception, and §10 discloses it.
  - (ii) End 9's "do not end" test list gains B3's member and its reverse.
  - (iii) N1's reach text is unchanged and stays marked as the reading taken, for the owner.
  - §11 and the front matter record the recheck.

## Tests and mutants
- **New class `SpanCoalescing`** (real owners, signed scratch fixture). A NATIVE D3 subject `h` is scoped to two heading sections of `docs/h.md`, and X edits both. Each test asserts first that the judged region's span count differs between tree(C) and M_n(X).
  - The head declares unit `g` and inserts its section between the two: supported, and X integrates.
  - Reverse: the head removes `g`'s section and its declaration: supported, and X integrates.
- **Module:** 17 tests OK.
- **Mutants** (serial, each in its own `orchestrator/` copy, no-op first): the no-op passes and all eight others are killed.

  | Mutant | Killed by |
  |---|---|
  | support half removed | many tests |
  | coverage half removed | V2 |
  | guard removed | 3 tests |
  | integrated-state read alone removed | the anchor test (P1) |
  | `/4` branch on every system | the 3 frozen-system subtests |
  | content check removed | the semantic-declaration test |
  | deleted-content comparison removed | the deletion test |
  | **M7: old span-index keying restored** | **both B3 tests** |

- **Regression:** all 40 `/4` modules pass on the committed tree, with only the pre-existing `expectedFailure` cells.
- **Symbol terms** (direct `TreeView` diagnostic, not in the suite): two adjacent judged functions, the head inserting or removing a function between them. Spans go from 1 to 2, revisions stay equal, and the runs are equal in both directions; heading sections give the same result.

## Not done
- End 9 is not built.
- The head reordering judged sections of one file is not tested. Through real owners a reorder of sections X edits would most likely conflict at merge (not tried). If it did reach the guard, the per-path runs would differ and refuse, failing closed; this is stated by reading only.
- N1 is awaiting the stakeholder, as you said.
- G2 revision 11 row 3's helper sentence is unchanged (its owner's job).
- No push and no full suite.

## Answers
1. **Material findings:** none new beyond B3, which is repaired. One minor residual by reading: a head reordering of judged sections within a file, if it ever reached the guard, would fail closed. No agents were launched.
2. **Realized results or gate evidence:** no realized results were produced or reviewed and no gate evidence was prepared. Tests, mutants and one direct diagnostic ran on scratch fixtures only.
   - Examined: the module's 17 members, 9 mutant runs, 40 `/4` modules, and the symbol-term diagnostic.
   - Not examined: the full suite; real ledgers; moves into a real other domain; executed `CONTRACT` and partition paths; reviews declared in frame `X'`; the same-prose enactment member (F5); a ledger adopting `/4` partway through; performance; the section-reorder member.
3. **Variants:**
   - Fix: one design, path-keyed coalesced runs, as the recheck suggested. I weighed per-(unit, term) keying by reasoning and set it aside as unneeded, since path keying alone fixes B3. Neither was run as a comparison.
   - Fixture adjustments after seeing errors: `g`'s mode moved into the reverse member only (genesis refused a mode for an undeclared unit), and the section helper became a generator (I had torn the fixture down too early).
   - Data: the module's signed scratch-fixture lineage, B3's construction taken from the recheck probe; no held-out data. Mutants are not variants.
