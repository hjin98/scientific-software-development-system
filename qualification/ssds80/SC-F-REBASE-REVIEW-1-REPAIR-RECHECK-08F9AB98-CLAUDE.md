(Verbatim record, saved by the Claude subagent recording gate-lift plan revision 219: independent same-family recheck. Candidate: `08f9ab98`: part (a) NO-PASS (new B3), part (b) PASS on its text. Author: Claude family (Anthropic; Opus 5.5 subagent). The body below, trailing blank lines aside, is unchanged from `scratch-l9-2026-11-20/round-218/recheck-f-rebase-repair-claude.md`, retained scratch that is not committed; its file names and relative links refer to that folder.)

# Recheck of the SD-268 repair (a) and G2 integration design revision 17 (b)

Claude subagent; governing SSDP 7.2.1; `software-design` independent Review.

Candidate: `claude/f-rebase-repair` at `08f9ab98` (delta from `d60c87da`).
- Read-only clone: `/tmp/claude-1000/rechk-f-rebase`. Afterwards its working tree was clean and HEAD was still `08f9ab98`.
- Nothing was committed or pushed, there was no network use, the main repository is unchanged, and I never touched `~/.ssds`.
- Every test job ran serially, one at a time, with the load average checked first. No full suite was run.
- I launched no agents.

**No SERIOUS CHALLENGE.** SD-268, the Manual §1.5 and §5.10 (b), and I2 are consistent. The new defect below is a realization defect in D4 against that authority.

**(a) is NO-PASS on a new blocker, B3, which this delta introduced.** B1 itself is repaired. **(b) is PASS on its own text**, but end 9 cannot be built until B3 is repaired.

## New blocker

**B3 (part (a); owner D4: `orchestrator/src/ssds/derivation/judgment.py` `_owner_runs`, as read by `same_work_content`). The repaired guard refuses work whose judged content did not move. This is a regression from `d60c87da`.**

*Why it happens:*
- `_owner_runs` keys each run by the span's index within the coalesced region: `(index, path, kind, domain, bytes)`.
- The region read in `M_n(X)` is coalesced by `_merge` separately from the one in `tree(C)`.
- So a concurrent head change that adds or removes bytes outside `W`, but between two contiguous judged regions, changes the number of spans. The runs then differ, even though every byte, revision, containment and owner kind is the same.
- This falsifies the docstring's claim that the runs are equal "exactly when every byte keeps its owner's kind and domain".

*Where it can occur:*
- It needs judged units of one file whose regions coalesce, with no `W` composite covering the gap. Inside a `W` composite, check 1 already refuses any head byte change.
- Anchor regions exclude their own anchor lines, so anchored units never coalesce. Heading sections do.

*Executed through the real owners* (`/tmp/claude-1000/rechk-probe/orch/tests/ssds/test_probe_recheck.py`, a copy):
- Fixture: a NATIVE top-level D3 subject `h` scoped `[heading H1, heading H2]` in `docs/h.md`. `X` edits both sections and is accepted and reviewed.
- The head declares a top-level D3 unit `g` (`heading W`) and inserts `# W` between the two sections.
- Result:
  - `exists=True`, `own_unit_moved=[]`;
  - `W_fixed == W_now`, with equal `rev(h)`;
  - region in `tree(C)` is one span; in `M_n(X)` it is two spans;
  - support `[False]`, `due ('review',)`, and Admission returns **`REJECT ('STALE_RETAINED',)`**.
- Control: the same head addition appended at the end of the file gives support `[True]`, `ACCEPT ()`.
- Pre-repair `d60c87da` (a copy) on the identical member gives support `[True]`, `ACCEPT ()`.
- The reverse direction (the head deletes a section between the two) also gives unequal runs. I showed that directly on `TreeView` and `_owner_runs` (`/tmp/claude-1000/rechk-probe/direct_split.py`), not through Admission.

*Consequence:*
- Today it fails closed, but sound work is refused and strands as §10 describes.
- Once end 9 is built as `same_work_content`, it would **end** sound work. SD-268 (a)'s rule says this work is supported: content and containment are equal under one structure, and no byte moved.

*Repair direction (not implemented):* make the run comparison independent of how spans coalesce. For example, compare per path and coalesce same-kind runs across span boundaries. Add this member and its reverse as tests.

## Prior blockers and notes

- **B1 — CLOSED.**
  - Re-running the first check's probes on the repaired code: P1 (anchor carve, other kind) is now `REJECT STALE_RETAINED` (it was `ACCEPT ()`); P1c and P2 still refuse.
  - My own escape attempt, P3: `X` empties an anchored part `z`, whose region stays present but empty, so it is never read in `tree(B)`. I then gave `z`'s bytes a unit of another kind. All three legitimate routes are refused by the structure owner:
    - `STRUCT_SIBLING_OVERLAP`;
    - `STRUCT_CONTAINMENT`;
    - `SCHEMA_UNSUPPORTED` (a kind change needs the old owner's release, Q-F6 (ii)).
  - A fourth route, a symbol term resolving only in `tree(B)`, is caught by the deleted-content containment comparison (by reading). Not a finding.
  - The §1.5 normalization is the owner's: `owned_pieces` calls the same `lines.normalized` as `cid` and `owned`. Ownership cuts fall on line boundaries, so an anchor line is never split, and only classified anchor lines are dropped, exactly as in `rev`. It cannot hide a content change.
  - `TreeView.owned_pieces` is a purely additive method of the content owner; no existing method or caller changed.
- **N1 (reach) — CLOSED as disclosed; an owner decision is still needed.**
  - SD-268 (a)'s primary rule ("content and containment under one structure") does not refuse P2: `W` and its content and containment are unchanged.
  - Only the guard as extended refuses it. The guard's text says "`X`'s bytes", which can mean the bytes `X` wrote or the bytes of `X`'s judged `W`.
  - Under the narrower reading, P2 is work SD-268 lets through and the code refuses (fail-closed).
  - The wide reading is coherent with check 1, which already refuses any head byte change anywhere in a `W` composite. But it is a choice, and the text marks it "the reading taken, for the owner to confirm" (I1, §10).
  - It must be put to the stakeholder before end 9 is built, because end 9 would then end `X` on it.
- **N2 — CLOSED.** Mutant M1 (deleted-content comparison dropped) is killed by `test_deleted_bytes_moved_into_a_unit_of_another_kind_are_changed`; the no-op passes.
- **B2 — CLOSED on its text.**
  - On `/4`, §10's restatement is true as scoped ("on the members probed"). It now covers: no attempt being made, the unbounded wait, the escapes, the `REVALIDATE` that no answer can satisfy, the silent strand (F1), and the adverse-judgment reach (F8).
  - On `/1`-`/3`, by reading: the frozen branch compares `_transformation_work(...)[0] == judged_content(rid)`, so P1, whose labels are equal, is supported and integrates. The claim is true and correctly marked as by reading.
  - §10 does not name B3's strand. That is a defect of (a) to repair, not a residual to disclose. If B3's repair is deferred, §10 must add it.
- **N3 — CLOSED.**
  - The build site `PendingReading._end_at` exists (`items.py:291`), and `ContractCandidate(PendingReading)` inherits it (`:1541`).
  - The `CONTRACT` reach is marked **Proposal**, for the owner to confirm, beyond SD-268 (b), with a test planned.
- **N4 — CLOSED, with a small residue (non-blocking).**
  - I6 now matches I1's latch: the check held at every admitted head, and end 9 latches at the first failure, with no revival.
  - Residue: the bullet is not scoped to `/4`. On `/1`-`/3` there is no end 9, so "every wait has a bound" does not hold for the relabel strand. §10 discloses that explicitly, which is why it is non-blocking.
- **End 9 against SD-268 (b) — sound.** It fires on `not same_work_content(X, k)` on `/4` and routes the next iteration with the Manual §5.10 (b), §8.3 step 7 and catalogue §10.4 citations. It is a latch, as end 3.
  - It inherits B3 through "built as `Judgments.same_work_content`".
  - Its "do not end" test list should gain B3's member and the reverse.

## Not disturbed
- **Coverage "where admitted" (SD-268 (c)):** the module's V2 and V4 renewed-review members pass.
- **`/4` scoping:** the `/1`-`/3` branch is unchanged, and the frozen subtests plus the `/4` control pass.
- **Cache:** `DERIVATION_VERSION = "ssds-derivation/16"` is sufficient for this delta. `/16` exists only on this unmerged branch, so no persisted checkpoint is keyed to the earlier `/16` behaviour (no real ledger was used). The design leaves the merged number to the merge.

## Executed evidence

| Run | Result |
|---|---|
| `tests.ssds.test_phase_g_judged_content_one_structure` on the clone | 15 OK (160 s) |
| First check's probes, in my copy | P1 `REJECT STALE_RETAINED`; P1c `REJECT STALE_RETAINED`; P2 `REJECT STALE_RETAINED` |
| B3 member / control on `08f9ab98` | `REJECT STALE_RETAINED` / `ACCEPT ()` |
| B3 member on `d60c87da` | `ACCEPT ()` |
| Direct `_owner_runs` probe | runs unequal both ways, with equal revisions |
| P3 (three routes) | refused by the structure owner, as listed under B1 |
| No-op, then M1 (two deletion members, in `/tmp/claude-1000/rechk-probe/mut-m1`) | no-op OK; M1 killed |

## Not examined
- moves into a real other domain (D1, D2, D4);
- executed `CONTRACT` and partition paths;
- reviews declared in frame `X'`;
- the same-prose enactment member (F5);
- a ledger adopting `/4` partway through;
- the Dispatcher serve pass, performance, the full suite and real ledgers;
- the other 39 `/4` modules (the repair reports them passing; not re-run);
- symbol-term coalescing variants of B3. Only heading sections were exercised.

## Verdicts
- **(a): NO-PASS** on B3. B1, N1 (as disclosed) and N2 are closed.
- **(b): PASS** on its text: B2, N3 and N4 are closed, with the residue above. Before end 9 is built:
  - B3 must be repaired;
  - N1's reach must be confirmed by the owner;
  - B3's member must be added to end 9's tests.

## Required answers
1. **Material findings:**
   - B3, a new blocker on (a): a regression that refuses unmoved work, and that would end sound work once end 9 is built.
   - N1's reach needs a stakeholder decision before end 9 is built.
   - The I6 bullet is not scoped to `/4` (minor).
   - I launched no agents.
2. **Realized results or gate evidence:** none. No scientific realized results were produced, run or reviewed, and no gate evidence was prepared. I ran tests, probes and one mutant on signed scratch fixtures only.
   - Null envelope, examined: the new module; P1, P1c, P2, P3 (all three routes), B3 with its control and the pre-repair run; the direct `_owner_runs` probe; M1 with its no-op.
   - Null envelope, not examined: the list above.
3. **Variants:**
   - One product mutant (M1, the deleted-content comparison removed) plus a no-op, and one pre-repair code state (`d60c87da`) run as a regression diagnostic.
   - Selection criterion: test discrimination and regression classification. Nothing was selected; these are diagnostics, not candidates.
   - Fixture routes were adjusted after seeing results:
     - B3's head change was first refused for writing `ssds.unclassified` (outside the AUTHOR D3 domain), then rebuilt with a declared D3 unit `g`;
     - the control first hit a merge conflict and was given a tail buffer line;
     - P3 tried three routes, all refused.
   - Data: the module's signed scratch-fixture lineage, with no held-out data.
   - Probe files (scratch, not product): `/tmp/claude-1000/rechk-probe/orch/tests/ssds/test_probe_recheck.py`, `/tmp/claude-1000/rechk-probe/orch/tests/ssds/test_probe_recheck_empty.py`, `/tmp/claude-1000/rechk-probe/direct_split.py`.
