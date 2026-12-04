<!-- Verbatim record, saved by Claude for plan revision 235, from scratch-l9-2026-11-20/7b0-slice2/check-a18-build-0155961b-claude.md (trailing whitespace stripped). -->
# Claude review of the A18 build `0155961b` (base `922b8a55`): NO-PASS

Reviewer: Claude Opus 5.5 (Claude family), independent of the Codex implementer. Governing SSDP 7.2.1. Two blockers, B1 (false relief) and B2 (a test that fails outside the author's machine), and one reading question, Q1.

## Blockers

**B1. After a clean rebase that touches the same subject, the subject's own author can witness its gate's coverage.**
- Locator: `derivation/coverage_requests.py`, `CoverageRequests.reader`: `authors = self.w.d.j._authors_for(probe, None)(subject, rev)`.
- Authority: catalogue §10.2 Reader: known authors of the entire target content; a known author, or a session that continues one, must not read. "Unknown authors do not disqualify" adds to this and does not replace it.
- Cause: `_candidate_pieces` / `_transformation_work` give `X`'s makers only for the revisions in `X`'s base frame. When the head also moved inside the subject, the merged revision is another `(unit, rev)`, so the answer is exactly `{UNKNOWN}`. For a judgment `UNKNOWN` is a veto, so this fails closed there. A18 does not veto `UNKNOWN`, so the same answer fails open here.
- Signed probe (through the real request, `schedule.issue`, Admission and gate decision; the only fixture change is that the record's lineage is its true closure): `gated_recut('D3')`; cutover task writes `pkg/a.py`; foreign absorption adds `pkg/b.py` (also in `s1`); clean rebase declared; request; reader launched with `input_sessions=[the author's session]`.
  - Authors before the move: the author's session. After it: `{UNKNOWN}`.
  - `reader(lineage=[author session])` is eligible. `schedule.issue` hands the task out, the result is admitted and the witness is eligible. Coverage is `COMPLETE`, exclusions are `{}`.
  - The `UNQUALIFIED` gate `ACCEPT` is **admitted**.
  - On D1 the reading also gives `COMPLETE` and no exclusions. Only the missing revision assessment refuses that gate (`OBLIGATION_REVIEW_OPEN`).
- Minimal repair, in `reader` only (judgment authorship unchanged): for a request in a frame, add the makers of the transformation (through `rebased`) when it changes the subject, and the recorded producers of the head's revision of the subject that the merge kept. Keep `UNKNOWN` as disclosure. Add this probe as a test for D1 and D3: the author's session and a continuation of it are refused at issue, at admission and at witness use.

**B2. `test_a18_binding.Cache` fails outside the implementer's machine.**
- Locator: `tests/ssds/test_a18_binding.py`, the block from `dest = Path('/tmp/codex-a18-evidence')`.
- It writes evidence to a fixed path in `/tmp`, never removes it, and runs `git diff 922b8a55`. Here: `OSError: Read-only file system`. It would also need that commit in every later checkout.
- Repair: delete that block; the cold/warm and old-cache assertions before it are the test.

## Question for the coordinator (settle it with B1's repair)

**Q1. Does an absorbed edit remove the earlier author from "the entire target content"?** Signed probe, D1: the author's revision of `s1` is integrated and recorded as theirs; a foreign commit then adds one file to `s1`. The authors become `{UNKNOWN}` and the author's session is an eligible reader, though every other byte is theirs. By §5.10(b)'s letter (producers of exactly this revision) that is correct. "Entire target content", "unknown portions" and the detailing's §5 ("all content, not just the delta") read the other way. The same happens when B edits A's unit: only B is excluded (from the code, not probed). I recommend the wider reading: exclude recorded producers of the unit's earlier revisions too. Cost: one such author without session proof would make the request wait for a human. If the narrow reading is kept, record it.

## Notes

- **N1.** A request in `X`'s own frame on a moved head is `READY`, but every answer is refused `STALE_BASIS` until a clean rebase is declared; the same request is then answered (probed). Show it waiting on the rebase, or record it as the ordinary frame behaviour.
- **N2.** A known author without a recorded session (for example one bound as a bare actor id) blocks every reader. It is visible as waiting and reported to a human, as the text requires.
- **N3.** `A18-BUILD-MUTATIONS.json` (1240 lines) and `A18-MUTANTS.py` do not belong in the repository: the script patches source text at fixed strings and names `/tmp` paths, so it will not survive the next edit. Keep them in the evidence archive and cite its hash in `A18-BUILD-QUALIFICATION.json`.
- **N4.** Behaviour outside A18: none found by reading. Requests parse only on `ssds-rules/4` with schema 2, and `request_workflow` falls back to `cutover_workflow`. `INTAKE` is a separate kind, so `schedule.issue`'s new check does not reach it, and ordinary `INVESTIGATE` items carry an item contract. `context.py`'s direct item lookup gives the same item, because every item and part obligation is always derived.
- **N5.** The helper is of reasonable size; I would not ask for a smaller one.

## Ran

- Four signed probes and their variants, in the session's temporary `probe/` directory: merged-frame reader on D1 and D3 to the gate; request before the rebase; absorbed edit.
- `test_a18_coverage`, `test_a18_edges.Restore` and two reader tests in `test_a18_controls`: OK. `test_a18_binding.Cache`: error (B2).
- One mutation: with the reader check removed from `authorize.py`, `test_a18_2_admission_rejects_a_signed_reader_with_author_inputs` fails as it should.

## Not examined

The full suite, the 7b-iv modules, `test_a18_recovery`, `test_a18_compatibility`, `test_a18_human_transport` and most of `test_a18_controls` (not run); `REVALIDATE` of a reading; measured performance; crash and concurrency behaviour; most of the mutation records.

## Disclosures

1. **Material findings:** B1, B2, Q1 and N1 above. No agents were launched.
2. **Realized results or gate evidence:** yes, software results only: I ran the probes and tests above on signed scratch fixtures, including scratch gate decisions. Examined: request, reader eligibility, coverage and the gate decision. Not examined: the list above. No scientific result was produced or reviewed.
3. **Variants:** yes. Four probe scripts in about nine versions, changed after seeing results: fixture errors, the lineage closure, adding the rebase, adding the cutover, and the domain. Plus one deliberate source mutation, reverted. Selection: the history most likely to make a known author look unknown. No data or held-out set. Lineage: all from `0155961b`, unmodified except that mutation.

## Recheck 79606361: NO-PASS, one small repair (R1)

- **B1, B2 and Q1 are closed** for an unrenamed subject. My D3 gate probe now stops at issue (`NotIssuable`: reader overlaps known authors), so no reading or gate follows. My absorbed-edit probe refuses the earlier author. `Cache` and the new B1 test pass.
- **R1. The rename gap is real.** Signed D1 probe: A's revision of `s1` is integrated; a task submits a candidate that renames `s1` to `s9` (`renamed_from`); a foreign commit adds `pkg/b.py`; coverage of `s9` is requested in that frame.
  - Authors are `{UNKNOWN}`. **A's session and the renaming task's own session are both eligible readers.**
  - The loop reads only the new name, and `_candidate_pieces` is empty for this candidate, so its maker is missed too.
  - This is the same rule as B1 and Q1, not ordinary authorship: A's bytes are all still there.
  - Limits: shown at `reader`, not carried to a gate. The candidate's result was BLOCKED, and I did not check whether such a candidate can integrate.
- **Repair, tried in my clone and reverted**, inside `if UNKNOWN in authors:`, replacing both loops:

```python
if isinstance(request.frame, dict):
    authors |= set(s.h.makers(request.frame['transformation'], s.n))
names = subject_names(self.w, target['subject'])   # import from .missing_records
for unit, rev in {(u, s.h.view(k).rev(u)) for k in range(s.n + 1) for u in names
                  if u in s.h.view(k).structure.units}:
    authors |= s.h.authors(unit, rev, s.n)
```

  With it both sessions are refused, a fresh reader stays eligible, and the new B1 test passes. Add the rename as a test.
- **False exclusion: none that blocks an ordinary project.** A fresh session stays eligible. One narrow case: an earlier author without a recorded session, followed by an unrecorded edit, makes the request wait for a human until the next fully recorded revision. The accepted text requires that.

**Ran:** the two earlier probes, the rename probe (with and without the repair), `Cache`, and the B1 test (with and without the repair). **Not examined:** the other new tests, `test_a18_recovery`, the 7b-iv modules, the full suite, performance.

1. **Findings:** R1. No agents launched.
2. **Realized results:** yes, software results only, on signed scratch fixtures. Examined: reader eligibility and issue. Not examined: as above, and R1 at a gate.
3. **Variants:** yes. A foreign-rename probe (that rename was not adopted into the structure), then the candidate-rename probe, and two trial repairs, the second chosen because the first was not tested against the renaming task's session and left its empty-pieces cause in place. No held-out data. All from `79606361`; trial edits reverted.
