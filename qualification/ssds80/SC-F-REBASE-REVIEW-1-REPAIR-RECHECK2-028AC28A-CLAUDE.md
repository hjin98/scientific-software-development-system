(Verbatim record, saved by the Claude subagent recording gate-lift plan revision 219: independent same-family second recheck. Candidate: `028ac28a`: part (a) NO-PASS (new B4), part (b) PASS on its text (note R-b1). Author: Claude family (Anthropic; Opus 5.5 subagent). The body below, trailing blank lines aside, is unchanged from `scratch-l9-2026-11-20/round-218/recheck-2-f-rebase-repair-claude.md`, retained scratch that is not committed; its file names and relative links refer to that folder.)

# Recheck of the B3 repair (SD-268 (a)) and design revision 17 (b)

Claude subagent; governing SSDP 7.2.1; `software-design` independent Review.

Candidate: `claude/f-rebase-repair` at `028ac28a`. The delta from `08f9ab98` is `c14c0fd5` for part (a) and `028ac28a` for part (b).
- Read-only clone: `/tmp/claude-1000/rechk-f-rebase-2`. Its working tree is still clean at `028ac28a`, and the main repository is unchanged.
- Nothing was committed or pushed, there was no network use, and I touched no real ledger or `~/.ssds`.
- I launched no agents.
- **Process deviation:** one job (the reorder member on `d60c87da`, a single 9-second test) started at load 16.75, above your ceiling of 16. After that the load stayed between 17 and 24 for over 30 minutes, so I did not start the two remaining jobs (see "Not examined").

**No SERIOUS CHALLENGE.** The authorities (SD-268, the Manual §1.5, I2) are consistent. The new blocker is a realization defect in D4.

**Verdicts: (a) NO-PASS on a new blocker, B4. (b) PASS on its text**, with one wording note and a dependency on B4.

## B3 — CLOSED
- My B3 member ran through the real owners on `028ac28a`: the head inserts a declared D3 section `g` between two judged heading sections of `h`. The region is one span in `tree(C)` and two in `M_n(X)`, yet support is `[True]` and Admission returns **`ACCEPT ()`**. On `08f9ab98` it was `REJECT STALE_RETAINED`.
- The control (the section appended at the end of the file) gives `ACCEPT ()`.
- I did not run the reverse (the head removes the section) through the real owners myself, because of the load. By reading, path keying removes the dependence on span index in both directions, and the author's `SpanCoalescing` test covers the reverse.

## New blocker B4 (part (a); owner D4: `orchestrator/src/ssds/derivation/judgment.py` `_owner_runs`, as `same_work_content` reads it)

**The guard refuses work whose judged content did not move when the head reorders judged bytes inside one file. It is a regression from `d60c87da` and the same class as B3.** The author's report assumed this member would conflict at merge. Executed, it merges cleanly.

*Why it happens:*
- The runs now compare the per-path sequence of normalized bytes, so the order of the judged bytes in the file is part of what is compared.
- A unit's content identity is per term, in term order: `cid` and `rev`, Manual §1.5. So a head that reorders a unit's judged sections leaves every revision equal.
- Containment, which is read on `tree(C)`, is also unchanged, and no byte changes owner or kind.
- SD-268 (a)'s rule (content and containment under one structure, plus the guard on kind and domain) therefore supports `X`, but the runs differ.

*Executed* (`/tmp/claude-1000/rechk-probe/orch2/tests/ssds/test_probe_recheck.py`, class `Reorder`, a copy):
- Fixture: subject `h` is scoped `[heading H1, heading H2]` in `docs/h.md`. `X` edits only H2's section. The head moves the H1 section after H2.
- The merge is clean: `# H2 … mine two … tail\n# H1 … buf\n`.
- Result on `028ac28a`:
  - `exists=True`, `own_unit_moved=[]`;
  - `W_fixed == W_now`, with equal `rev(h)`;
  - support `[False]`, `due ('review',)`, and Admission returns **`REJECT ('STALE_RETAINED',)`**.
- The same member on `d60c87da`: support `[True]`, `ACCEPT ()`.

*Consequence:* today it is a false refusal that leaves sound work stranded. Once end 9 is built, it would end sound work, and end 9's "do not end" list does not include this member.

*Repair direction (not implemented):* make the comparison independent of where judged bytes sit in the file. For example, key the runs per unit of `W` and per term region, which the author weighed and set aside. Alternatively, if the stakeholder prefers to refuse such reorders, that is an owner decision, to be disclosed in end 9's text and in §10.

## Escape search: new misses from dropping offsets or coalescing across spans
- P1, P1c and P2, re-run on `028ac28a`, all return `REJECT STALE_RETAINED`.
- P3 is still refused by the structure owner before the guard is reached (`SCHEMA_UNSUPPORTED`, Q-F6 (ii)). The other two P3 routes were refused earlier by structure code (`STRUCT_SIBLING_OVERLAP`, `STRUCT_CONTAINMENT`), which this delta does not touch.
- By reading:
  - The runs carry the normalized bytes, so a kind or domain change of any judged byte changes its run's label at that point of the per-path sequence. Equal sequences require a permutation of byte-identical content, which §1.5 cannot distinguish. Coalescing joins only runs with the same (path, kind, domain), so it cannot hide a kind change.
  - Bytes swapping between owners of the same kind, and a carve that splits a run into two same-kind units, integrate by design (R14, and the same-kind control). They are not escapes under a guard on kind and domain.
  - A head moving bytes between two judged paths changes those files' contents, so the file and prefix units' revisions differ and check 1 refuses.
- I found no new escape. The only defect is the over-refusal, B4.

## Part (b)
- **I6's `/4` scoping is correct.** The latch wording matches I1.
- **End 9's test list** is consistent with `SpanCoalescing`. It will need B4's member once B4 is decided.
- **N1's reach** is unchanged and still marked as the reading taken, for the owner to confirm.
- **Note R-b1 (non-blocking; by reading, not executed because of the load).** The new `/1`-`/3` bullet calls "a candidate whose labels the head changed without moving its bytes" "the one exception", and §10 says "only relabelled". That understates the frozen strand:
  - a file-scoped carve of `X`'s bytes into another kind (P1c) also changes the labels there, since `W_now` gains `k2`;
  - it has no end 9 and no own-unit move;
  - so it also waits with no bound, wherever the head's new unit lies inside `X`'s write scope. Otherwise end 5 ends it.
  - Suggested wording: "a candidate whose labels the head changed, whether or not its bytes moved into a unit of another kind". It can be fixed in the B4 pass.
  - Probe written, not run: `FrozenCarve` in the same probe file.

## Not disturbed (by reading; the delta touches only `_owner_runs`)
- SD-268 (c) coverage.
- `/4` scoping: the `/1`-`/3` branch is unchanged.
- Cache: `ssds-derivation/16` is sufficient, since it exists only on this branch and no real ledger was used.

## Executed evidence (one job at a time, serial)

| Run | Result |
|---|---|
| Copy of `028ac28a` | B3 member `ACCEPT`; control `ACCEPT`; reorder `REJECT STALE_RETAINED`; P1, P1c, P2 `REJECT STALE_RETAINED`; P3 refused by the structure owner |
| Copy of `d60c87da` | reorder `ACCEPT ()` |

## Not examined
- **Because of the load:**
  - the module's 17 tests on the clone (the author reports 17 OK);
  - the B3 reverse through the real owners;
  - the frozen-system P1c probe (`FrozenCarve`);
  - mutants (none of my own).
- **Otherwise:**
  - reorders across two distinct `W` units (expected to behave as B4, by reading);
  - symbol-term members;
  - moves into a real other domain;
  - `CONTRACT` and partition paths;
  - frame `X'`;
  - F5;
  - a ledger adopting `/4` partway through;
  - performance, the full suite and real ledgers.

## Required answers
1. **Material findings:**
   - B4, a new blocker on (a): a reorder of judged sections is refused, a regression, and end 9 would end that work.
   - Note R-b1 on (b): the frozen-system exception is understated.
   - B3 is closed.
   - No agents were launched.
2. **Realized results or gate evidence:** none. No scientific realized results were produced, run or reviewed, and no gate evidence was prepared. I ran only probes on signed scratch fixtures.
   - Null envelope, examined: the B3 member and control, the reorder member on two code states, P1, P1c, P2 and P3.
   - Null envelope, not examined: the list above.
3. **Variants:**
   - No product variants. Two code states (`028ac28a` and `d60c87da`) were run on the reorder member as a regression diagnostic; nothing was selected.
   - No mutants were run in this pass.
   - The probe scenarios are not variants. No fixture changes were needed after seeing results in this pass.
   - Data: the module's lineage of signed scratch fixtures, continuing from my first recheck's probes; no held-out data.
