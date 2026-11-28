(Verbatim record, saved by the Claude subagent recording gate-lift plan revision 219: author repair of B4 and R-b1. Candidate: `64a63513` (part (a)), `d6fdc743` (part (b)) above `028ac28a`. Author: Claude family (Anthropic; Opus 5.5 subagent). The body below, trailing blank lines aside, is unchanged from `scratch-l9-2026-11-20/round-218/CLAUDE-F-REBASE-REVIEW-1-REPAIR-4.md`, retained scratch that is not committed; its file names and relative links refer to that folder.)

**No SERIOUS CHALLENGE.** B4 is fixed by taking the key from the content owner rather than patching it a third time: across trees, the guard now reads each judged byte per term of its unit, as Manual §1.5's content identity does. Both reorder members integrate, every earlier member still passes, and the revision 17 text changes are in. End 9 is still not built and the cache stays at `ssds-derivation/16`.

## Commits
Clone `/tmp/claude-1000/f-rebase-repair`, branch `claude/f-rebase-repair`, on top of `028ac28a`. Not pushed; working tree clean.
- `64a63513` — part (a): the B4 repair and its tests.
- `d6fdc743` — part (b): the revision 17 text changes.

`git diff --check 53754860..HEAD` is clean. At most one test job ran at a time, with load checked first; the load stayed at 15–29 from other work. No full suite, network, real ledger or `~/.ssds`.

## Part (a): what changed
- **The content identity really is per term.** `TreeView.content(uid)` hashes one `cid` per term, over `TreeView.term_resolutions[uid]`, in the unit's declared term order. Both are public on the content owner, so nothing new had to be invented. The one exception is `ssds.unclassified`, whose identity is its owned bytes per path; it keeps that reading.
- **On one tree, a byte is its offset.** These comparisons are unchanged:
  - tree(C) under the base structure against tree(C) under F;
  - tree(B) for deleted content.
- **Across trees, a byte is its place in a judged term's content.** tree(C) against M_n(X), both under F, now uses the new `_term_runs`: per unit of W, per term in term order, the runs (innermost owner kind, domain, normalized bytes) over that term's resolution. Per-term regions never coalesce across terms, so this answers B3 and B4 together.
- **Why equal runs mean exactly "every judged byte keeps its owner's kind and domain"** (stated in the docstrings): check 1 first finds every unit's revision equal, so each term's content is the same bytes in the same order in both trees. Equal per-term runs then say that each byte position of each term keeps its owner's kind and domain, and file position plays no part.

## Tests and mutants
- **New class `Reorder`** (real owners, signed scratch fixture). In both members the merge is clean, revisions are equal, there is no own-unit move, and the result is supported and integrates:
  - subject `h` scoped [heading H1, heading H2]; X edits only H2 and the head moves H1 after H2;
  - two units of W, `h1` and `h2`: X edits `h2`'s section and adds a semantic declaration on `h1` (so neither edit is inside the moved block), then the head reorders the sections.
- **Module:** 19 tests OK on the final tree, including every earlier member: P1, P1c, P2, both deletion members, the semantic-declaration member, both `SpanCoalescing` members, V1–V4 and the frozen subtests.
- **Mutants** (serial, each in its own `orchestrator/` copy, no-op first): the no-op passes and all nine others are killed.

  | Mutant | Killed by |
  |---|---|
  | **span-index keying restored** | both `Reorder` and both `SpanCoalescing` tests |
  | **path-order keying restored** | both `Reorder` tests |
  | support half removed | many tests |
  | coverage half removed | V2 |
  | guard removed | 3 tests |
  | integrated-state read alone removed | P1 |
  | `/4` branch on every system | 3 frozen subtests |
  | content check removed | the semantic-declaration test |
  | deleted-content comparison removed | the deletion test |

- **Regression:** all 40 `/4` modules pass on the committed tree, with only the pre-existing `expectedFailure` cells.
- **`FrozenCarve`, executed** (one job, in a scratch copy): on `/2`, a file-scoped carve into an `EVIDENCE_RECORD` subject gives support `[False]` and `due ('review',)`; the candidate stays pending and no end fires.

## Part (b): what changed in revision 17
- **(i) Note R-b1.** I6's `/1`–`/3` bullet and §10's frozen-system residual now read "a candidate whose labels the head changed, whether or not its bytes moved into a unit of another kind", which waits with no bound unless another end (end 5, say) ends it. The `FrozenCarve` result above is cited as executed.
- **(ii) End 9's "do not end" list** gains B4's members: a reorder of judged sections within one unit and across two units of W.
- §11 and the front matter record the second recheck.
- N1's reach is unchanged; only one docstring line containing it was rewrapped.

## Not done
- End 9 is not built.
- N1 is awaiting the stakeholder.
- G2 revision 11 row 3's helper sentence is unchanged (its owner's job).
- Symbol-term placement was not re-run through real owners this round; the previous round's direct diagnostic covered coalescing.
- No push and no full suite.

## Answers
1. **Material findings:** none new. B4 is repaired; the content owner's per-term identity was available, so there was no reason to stop. R-b1 is confirmed by execution on `/2`. No agents were launched.
2. **Realized results or gate evidence:** no realized results were produced or reviewed and no gate evidence was prepared. Tests, mutants and one probe ran on scratch fixtures only.
   - Examined: the module's 19 members, 10 mutant runs, 40 `/4` modules, and `FrozenCarve` on `/2`.
   - Not examined: the full suite; real ledgers; moves into a real other domain; executed `CONTRACT` and partition paths; reviews declared in frame `X'`; F5; a ledger adopting `/4` partway through; performance; symbol-term members through real owners.
3. **Variants:**
   - Fix: one design, per-term keying, as you directed; no alternative was evaluated.
   - Two-unit reorder fixture: one route, chosen by reasoning that X cannot edit inside the moved block without a merge conflict, so X makes `h1` part of W through a manifest semantic declaration.
   - No fixture changes after seeing results.
   - Data: the module's signed scratch-fixture lineage, with the Reorder construction taken from the recheck probe; no held-out data. Mutants are not variants.
