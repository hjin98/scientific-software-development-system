> **Filed check record.** Verdict: **PASS (bounded)**, with B3 left as an explicitly recorded open stop (no
> SERIOUS CHALLENGE). Candidate: `51e1373fe` (slice 1, repair 1). Same-family (Claude) recheck, filed unchanged below
> from `scratch-l9-2026-11-20/RR-BUILD-SLICE1-RECHECK-CLAUDE.md` by the slice-3 builder. Check rechecked:
> [RR-SLICE1-CHECK-F749838D-CLAUDE.md](RR-SLICE1-CHECK-F749838D-CLAUDE.md); build record
> [RR-BUILD-1E371ECC-CLAUDE.md](RR-BUILD-1E371ECC-CLAUDE.md).

# REREVIEW/A20/A21 build, slice 1, repair 1: bounded same-family recheck (Claude)

- Governing SSDP 7.2.1. Candidate `51e1373fe`: one commit on `f749838df`, fetched from
  `scratch-l9-2026-11-20/claude-rr-build.bundle` into the read-only clone `/tmp/claude-1000/rr-s1-check`.
- Scope: `git diff f749838df 51e1373fe`, checked against my check's B1, B2, B3 and note 7
  (`RR-BUILD-SLICE1-CHECK-CLAUDE.md`).
- Nothing committed or pushed, no network, `~/.ssds` untouched, no agents.

## Verdict: PASS (bounded), with B3 left as an explicitly recorded open stop

**SERIOUS CHALLENGE: none.** No blocker remains in what the repair touched.

B3 is acceptable as a recorded stop, with the conditions in §1. It is not closed: it remains an unexecuted required
RR-11 variant. The acceptance gate (the assembled build's checks, the Sol review and slice 3's records) must see it
and dispose of it explicitly.

## 1. Disposition of B1 to B3 and note 7

**B1: resolved.**
- `Cells.test_rr8_earlier_objection_restands` follows my `Restand` history through signed Admission at both schemas
  and pins the end:
  - `stands_adverse(e)` and `_objections == [e]`;
  - parts `['DISCHARGED', 'OPEN']` and route `partitioned:*`;
  - the item-level `REVIEW` of T1 is not derived, and there is no `REREVIEW`.
- Its docstring says correctly that C4 never decides. Only the production code was mutated; the cell is unchanged.

**B2: resolved.**
- `Provisional4` and `Provisional4Schema2` (`[workflow] provisional_kinds = ["REVIEW"]`) pin:
  - sibling `PROVISIONAL`, current `P`;
  - `provisional_allowed(o)`;
  - `DISCHARGED_PROVISIONAL`;
  - no `REREVIEW`.
- The override cell's docstring no longer calls the state unreachable. It names the override's non-reach as a
  pre-existing owner item.
- New note R-1: my mutant `c2p` (C2 without its `DISCHARGED_PROVISIONAL` member) survives `Provisional4`.
  - By source, that member is redundant with C5. A qualifying answer is current at `P` only if it is unsuperseded,
    unvetoed, not `REVOKED` and not lost, so C5 already suppresses.
  - So the cell pins the required end state, but no cell discriminates C2's member. This is the same equivalent-mutant
    situation as m4 and m5. Disclose it; it is not a blocker.

**B3: acceptable as a recorded stop. I see no reason it should be refused.**
- The repair's reasoning is now right: both variants need `UNKNOWN` item-level authorship.
- The builder's code-path analysis matches my reading of `judged_authors` (l.2175-2186):
  - (a) an output revision with an unrecorded producer;
  - (b) unpieced or unowned work.
- The three observed attempts are classification, not proof:
  - Admission refused the empty re-integration with `OBLIGATION_PREDICATE_UNMET`;
  - the write-back of an absorbed revision ran into recurrence, PEM slots and `CONFORMANCE_FAILED`;
  - one attempt was the builder's own fixture fault.
- So reachability is honestly recorded as open ("not ruled out"), not as unreachable.
- Residual risk is low. `REREVIEW` shares the item-level `REVIEW`'s `judged_authors` branch and the generic
  `eligible_judges` path, RR-11 asserts equal authors and judges, and m8 is killed.
- Conditions, none of them blocking for this recheck:
  - Carry B3 into §11's L10 disclosures. The repair edited only RR-11's row, and §11 has no B3 entry.
  - Carry it into slice 3's records and the Sol review as an unexecuted required variant.
  - Record who disposes of it. §10's stop rule returns such cells to S-45's owner, or to the detailing author for
    this proposed draft. The D4 author's acceptance should be recorded under that authority, not as D4 closure.

**Note 7: honest as recorded.**
- `kind = ANSWER_KIND.get("REVIEW" if o.kind == "REREVIEW" else o.kind)` makes the `REREVIEW` brief reach exactly as
  the item-level `REVIEW`'s brief does, which is R9 and B1's principle.
- The new `assert_brief` line compares the loop's entries for both obligations and is labelled a consistency check.
- I reproduced `n7` (the change reverted) independently: it survives `test_rr12_brief_form_1` and `_form_2`. The loop
  is empty for both kinds on these histories.
- The report says "a consistency check, not a discriminator", and that the residual state was "not shown reachable and
  not attempted". That matches the evidence. Nothing is overclaimed.

## 2. Other notes on the repair

- R-2, the detailing's body was edited inside the build commit, and its front matter still says `revision: 3c`.
  - The edits are §6's "the request is rejected with", and the RR-5, RR-8 and RR-11 rows.
  - They agree with what my check and the repair establish, and none changes accepted text.
  - But the governing draft's content changed under an unchanged label. A revision tag or a short changelog line would
    let a reader tell which body governs. Provenance only.
- R-3: RR-8's row now records that an Objective-only `AMEND` derives form 1. That is consistent with the catalogue row.
- R-4: the note-7 change alters only brief content (`Briefing.carried`). Briefs are not part of the checkpoint body or
  of gate cores, which read `queries.blocked`, so `/32` needs no further bump.

## 3. What I ran (at `51e1373fe`, from `orchestrator/`, `PYTHONPATH=src`, at most 3 processes)

| Run | Result |
|---|---|
| `Build4.test_rr8_earlier_objection_restands`, `Build4Schema2.test_rr8_earlier_objection_restands`, `Provisional4`, `Provisional4Schema2` | Ran 4, OK (124 s) |
| `Build4.test_rr12_brief_form_1`, `Build4.test_rr12_brief_form_2_names_the_superseded_answer`, `Build4Schema2.test_rr12_brief_form_2_names_the_superseded_answer` | Ran 3, OK (48 s) |
| Own mutant `c2p`, C2 without `DISCHARGED_PROVISIONAL`, on `Provisional4` | survived (equivalent to C5, R-1) |
| Own mutant `n7`, note 7 reverted, on the two `Build4` RR-12 cells | survived (consistency check only, as recorded) |

The mutants are copied `src` trees with exact one-occurrence edits
(`/tmp/claude-1000/s/893777197565/scratchpad/mymut2.py`), logs in `/tmp/claude-1000/rr-s1-check-runs/mut2/`.

## 4. Not examined

- The full `Build4` and `Build4Schema2` modules, and the other classes at `51e1373fe` (I rely on the builder's
  results).
- The builder's `m5r`, `m3p` and `nonlive` reruns.
- Whether `UNKNOWN` item-level authorship is reachable (B3), and whether note 7's residual state is reachable.
- Slices 2 and 3, and the full suite.
