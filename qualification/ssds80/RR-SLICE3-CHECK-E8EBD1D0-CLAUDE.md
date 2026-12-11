> **Filed check record.** Verdict: **PASS**, no blockers, notes C1-C5 (no SERIOUS CHALLENGE). Candidate:
> `a520cc051..e8ebd1d04` (slice 3 and the coordinator's F11 repair). Same-family (Claude) check, filed unchanged below from
> `scratch-l9-2026-11-20/RR-BUILD-SLICE3-CHECK-CLAUDE.md` by the coordinator. Notes C1, C2 and C5 are applied in the build
> record [RR-BUILD-1E371ECC-CLAUDE.md](RR-BUILD-1E371ECC-CLAUDE.md); C3 is recorded there; C4 (the model text cites
> `5f0347f89`, valid only if the build is merged rather than rebased) is a note for integration.

# RR-BUILD slice 3: same-family check (Claude, 2026-12-11)

**Verdict: PASS.** No SERIOUS CHALLENGE, and no blocker against the slice-3 candidate `a520cc051..e8ebd1d04`.
Acceptance is still blocked by required checks that are already known and owed. They are not defects of this
candidate:
- the full suite has to run again at the final commit `e8ebd1d04`, after the F11 repair (§10);
- the build record has to say so (note C1);
- B3 is still unexecuted;
- the Sol review is still owed.

Candidate: `claude/rr-build` at `e8ebd1d044ced46c5dcc8eea032c8ae193916d6f` (HEAD confirmed), from the bundle
`scratch-l9-2026-11-20/claude-rr-build.bundle`. The clone is `/tmp/claude-1000/rr-s3-check`.
Governing: SSDP 7.2.1, detailing `workplans/active/SSDS-8.0-G2-REREVIEW-DETAILING-DRAFT.md` revision 3d (§7.1, §7.2
RR-15, §7.4 C2-14, §8-§11).

I committed nothing and pushed nothing. There was no network use, `~/.ssds` was not touched and no agents were
launched. At most two test processes ran at once (load 0.9 to 3.6).

## SERIOUS CHALLENGE

None. Each claim below is traced to its accepted owner text, and none conflicts with it.

## Blockers

None against slice 3.

**Owed before acceptance** (§10, §7.1). These are required checks that have not been executed, not findings:
1. **The full suite at `e8ebd1d04`.** The only full-suite run was at `1e371ecc9`. §10 says "After any repair, the full
   suite runs again at the final commit". `scratch-l9-2026-11-20/rr-suite-e8ebd1d0/` suggests that a run is under way.
   I did not read it.
2. **B3** (§11 item 15) stays an unexecuted required variant for the acceptance gate.
3. **The Sol review** of the assembled build.

## Findings, by question

**Replay (RR-15, A20-8, C2-14, R18): they test what §8 requires.**
- `_rr_replay.assert_replay` works at each head `h`:
  - it builds a cold `History` of the prefix through `h`;
  - it builds a warm `History` of the same prefix from `cold.checkpoint(h)`, which folds no entry, so every S0 table
    comes from the checkpoint body;
  - it resumes the full chain from that checkpoint;
  - it compares derived obligations (with discharge and readiness), item routes, validity, reliance, `blocked`
    reasons, and record currency and status.
- The `/31` rejection is live. `_resume` compares the whole key with `checkpoint_key(position)`. The body digest
  does not cover the key, so the edited checkpoint is rejected for its `system` alone. The builder's M-cache result
  agrees.
- The heads match §8:
  - `/4` at both schemas: before the revocation, after it, and after the `REREVIEW` completes (form 1 and H2).
  - `/1`-`/3`: before and after the revocation.
  - Schema-2 `/4` (`Leg2.test_c2_14_replay`; the `_a21_fixture.Ledger` is `CUTOVER_RULESET` with `SCHEMA2 = True`):
    before and after a status record, after a consumer at `P`, and after a passing acceptance.
  - R18: the cutover record is the last entry, with no acceptance of its enactment. Its frame values from the cold
    and warm states are equal and pinned to `(NATIVE, True, True, True, False, [], (P, (3, proposal)))`.
- "Rejected and recomputed": no production module catches `CheckpointInvalid`; `grep` finds no checkpoint consumer
  in `src`. Recomputation is therefore the cold replay, as the helper's docstring says. This is adequate for §8.
- **My mutant mA** (`_resume` does not restore `integrations`) was **killed** on all three REREVIEW replay cells I
  ran (`Build4` RR-15, `Build4Schema2` A20-8, `Frozen1` RR-15). The kills are by value (subtests at heads 14, 16,
  17, 18 and 19: `READY` against `WAITING "no eligible judge"`, and differing obligation sets) and by `KeyError`.
  So the warm path really reads the checkpoint body.
- mA **survived** `Leg2.test_c2_14_replay` and `NewTenureFrameReplay`: those fixtures have no integration the values
  read.
- **My mutant mB** (`_resume` does not restore `boundaries`) **survived** all five replay cells. No replay fixture
  carries a loss boundary the observation reads. §8 names no loss-boundary head, so this is a coverage note (C3),
  not a blocker.

**Cache digests: genuine base values and the right invariants.**
- I ran `git archive 1f5436bed orchestrator/src` and recomputed the digests there.
  - `REASONS`: 75 codes, `eb4f2706…`.
  - `SCHEMA2_GATE_REASONS`: 5 codes, `d3eaa262…`.
  - `read_declarations()`: `c6b32394…`.
  - `DERIVATION_VERSION`: `/31` at the base.
- The build gives the same three digests with `/32`.
- The builder's base tree `/tmp/claude-1000/rr-s3-base/orchestrator/src` is byte-identical to that archive
  (`diff -r`, ignoring `__pycache__`).
- The invariants match RR-15's discriminator: the refusal sets byte-equal, and record kinds and field paths
  unchanged.
- The declaration map does not cover field value domains. However, `git diff --stat 1f5436bed..e8ebd1d04 --
  orchestrator/src` touches no file under `ledger/` and does not touch `admission/checks.py`, `admission/legality.py`
  or the Dispatcher. So on source evidence, the wire grammar is unchanged.

**N2 cell (`OutOfTenureAdverse`): the premise holds, and `P` is the value SD-308 implies.**
- SD-308 (stakeholder record, item 160) says three things:
  - an adverse acceptance "keeps the literal in-tenure or bound test";
  - "the tenure test for a prospective `/4` frame is stated explicitly through the existing own-enactment filter";
  - the exact-triple standing-adverse protection is unchanged.
- `Support.counts_for_tenure` takes the `_prospective_candidate` branch under `prospective_tenure`. The FAIL
  acceptance was made in e1's frame, and e2 is a new carrier, so it is a new enactment (`_recutover_fixture.carrier`).
  The acceptance therefore neither counts for nor binds to e2's tenure.
- The cell also asserts the remaining facts:
  - the acceptance stands adverse on r1, not on the frame triple r0, so (d) does not read it;
  - (a) holds on r0, and e2 carries unchanged bytes;
  - `ACC` is empty.
- `reconstruction.ancestor_records` (c) reads an adverse acceptance only when `counts_for_tenure` holds. The result
  is term (3) with the status proposal, `P (3, (proposal,))`, which matches SD-306's condition as SD-308 narrows it.
- The builder's MC3 log shows the cell gives `F` instead of `P` when the tenure term is dropped for adverse
  acceptances. I re-ran the cell: OK.

**Differential: sound, and the positive control is meaningful.**
- `diff_base.py` builds each cell's ledger with the build's `src`. It then observes every position of the persisted
  ledger in two subprocesses, one with `PYTHONPATH` set to the build's `src` and one to the base's `src`.
- The recorded `system` (`/31` against `/32`) proves that each side imported the intended tree.
- It also compares the final checkpoint body, digest and key without `system`.
- Coverage: `/1`-`/3` (`Frozen1`-`Frozen3`, `Histories1`, g2r11 `Passing` and the `AdverseStopped` premises,
  `Leg1Frozen*`, `Leg3Frozen`) and the schema-1 `/4` contrasts (`Leg1Schema1`, `Leg3Schema1`, `Passing4`).
- I re-ran the differential with my own paths on more ledgers:
  - **`Passing4Schema2`** (7 ledgers, schema-2 `/4` with no A21 population): all EQUAL.
  - **`Histories4` and `Histories4Schema2`** (12 each):
    - EQUAL on H1, the unrevoked-answer cells, H2 with an agent answer, and the two H3 cells
      `before_revocation_then_revoked` and `stale_with_no_part_moved`;
    - DIFFER only by added `REREVIEW` obligations, at heads holding a revoked adverse answer (form 1) or an H2
      shape;
    - in `h3_successor_superseding_a_revoked_answer` the only difference is at the head after A1's revocation and
      before P2 exists, which is a plain form-1 state; the H3 end state equals the base's (one `REVALIDATE(P2)`).
  - This confirms §8's "change only on" claims on these samples.
  - **A21 positive control** (`Leg1` E-1, schema-2 `/4`): DIFFER at positions 2 and 3 in `valid` (`guide`, then
    `code`, at `P`), `blocked` (the A21 lines) and record currency. So the observer does detect validity and
    `blocked` changes, and the builder's EQUAL results on the A21 contrasts carry weight.
- Limitation (C5): the observer's `History` has no `ancestry`/`parents`. The same holds on both sides, and the build
  does not touch publication.

**F11 repair (`e8ebd1d04`): one owner, no cycle.**
- `ADVERSE_CONSULTATION` is defined once, in `derivation/outcomes.py` l.16, with the same value as the base's
  `authorize.py` definition.
- It is re-exported from `ssds.derivation` (the import and `__all__`).
- `authorize.py` imports it from `ssds.derivation`, which it already imported from. `support.py` keeps its intra-package
  import.
- No other source or test refers to it.
- `outcomes.py` imports nothing from `admission`. All four modules import cleanly in a fresh interpreter.
- `test_fitness`: OK (6.3 s).

**The four records.**
- The three check records are byte-identical to the scratch originals below a 4-6-line header:
  `RR-BUILD-SLICE1-CHECK`, `-SLICE1-RECHECK` and `-SLICE2-CHECK` (checked with `diff`).
- The headers' verdicts match the originals: NO-PASS B1-B3; PASS (bounded) with B3 open; PASS with N1-N5.
- The build record leads with B3 as "a stop disposition, not D4 closure… blocks acceptance… the acceptance gate (the
  Sol review and the stakeholder) must dispose of it explicitly". This meets the requirement.
- It discloses every survivor and equivalence claim in the three check records: m4, m5/m5r, c2p and n7 survived; M-currency and
  M-status killed only by error, with MC1 killed by value; MC3 survived slice 2; the no-ops.
- It routes the §11 limitations as "items 1-16", naming 15 and 16.
- It restates the closing list (§10) correctly.
- The commit count (twelve on `cf712cbd1`), the source stats (293/85) and the differential count (56 = 61 rows less 3
  `expectedFailure` and 2 positive controls) all check out.

**Model wording (`cedbb614f`): conforms to §9.**
- All three clauses are changed: the module docstring and both companions' why-texts. No "until row 2 (b) is built"
  remains.
- The wording gives the system split: `/1`-`/3` frozen (SD-300), and `/4` since `5f0347f89`, the commit that adds
  the derivation.
- Only strings changed. My `run_models.py` output is identical to the builder's `run_models.txt` (the builder appended
  an `exit 0` line). It exits 0 with 56 cases, 7 proposed, 0 misses.
- No test pins the wording.

## Notes (non-blocking; owners named)

- **C1 (D4 builder, before the Sol review).** `RR-BUILD-1E371ECC-CLAUDE.md` at HEAD still reports F11 as "reported
  and not patched", and names `1e371ecc9` as the candidate and the full-suite commit. It must be updated with:
  - `e8ebd1d04`, the repair;
  - the full-suite result at `e8ebd1d04`;
  - the slice-3 check row.
- **C2 (D4 builder).** The record's m4 row says "equivalent on the reachable histories". The slice-1 check accepted
  this "with a caveat": no search was made for a history where outputs move while the part stays discharged. The
  caveat lives only in the linked filed check. A short "(not searched exhaustively; slice-1 check §2.3)" would carry
  it.
- **C3 (detailing owner, low).** No replay head includes a loss boundary, although A21's (a) and `cont` read
  boundaries (mB survives). §8 does not require one. This could be disclosed, or one head added.
- **C4 (model owner, low).** The model text cites the unintegrated hash `5f0347f89`. It stays valid only if the build
  is integrated by merge, not rebase.
- **C5 (D4 builder, low).** The record could add that the differential's `History` has no ancestry or parents, and
  could cite this check's added `/4` samples (`Passing4Schema2`, `Histories4`, `Histories4Schema2`, `Leg1` control).

## What I ran (exact results)

All runs are from `/tmp/claude-1000/rr-s3-check/orchestrator`, as `PYTHONPATH=src
/tmp/claude-1000/ssds-runtime-20261115/bin/python -B -m unittest …`. Logs are in `/tmp/claude-1000/rr-s3-check-logs/`.

| Run | Result |
|---|---|
| `tests.ssds.test_fitness` | Ran OK, 6.3 s |
| `test_rereview_build`: `Build4` and `Build4Schema2` `test_rr15_replay_form_1` and `test_a20_8_replay_form_2`; `Frozen1`, `Frozen2`, `Frozen3` (whole classes); `Cache` | Ran 26, OK, 297.6 s |
| `tests.ssds.test_a21_frames` (whole module) and `test_a21_reliance.Leg2.test_c2_14_replay` | Ran 11, OK, 75.2 s |
| `run_models.py` (`python -I`) | exit 0, `OK`; `cases_gl_review_x` 56 cases, 7 proposed, misses 0; identical to the builder's output |
| Digest script at the base archive and at the build | identical digests (above); `/31` and `/32` |
| Differential (my copy of `diff_base.py`/`obs_one.py`, my paths): `Passing4Schema2`, `Histories4`, `Histories4Schema2`, `Leg1` E-1 | 7 EQUAL; `Histories4`/`Histories4Schema2`: 7 EQUAL and 5 DIFFER each, `REREVIEW` additions only at form-1/H2 heads; `Leg1` DIFFER at 2 and 3 (`valid`, `blocked`, records), as A21 intends; 12 m 31 s |
| Mutant mA (`history.py` `_resume`: integrations not restored) on 5 replay cells | killed: 3 errors (`KeyError`) and failures by value in the three REREVIEW cells; `Leg2`/R18 replay unaffected |
| Mutant mB (`_resume`: `boundaries = []`) on the same 5 cells | survived, Ran 5, OK (C3) |
| `git diff --check a520cc051..e8ebd1d04` | clean |

The mutants are copied `src` trees in `/tmp/claude-1000/rr-s3-check-scripts/mA` and `mB`, each with one edit,
verified by `diff`.

## What I did not examine

- The full suite, at any commit. I ran none, and I did not read the in-progress run at `e8ebd1d04`.
- `test_a21_reliance` beyond `Leg2.test_c2_14_replay`. That includes the N3 edits (C2-3's `REF_TARGET` assertion and
  the `Gated` docstring), which I read but did not run.
- `test_gate_lift_l8e` and `test_gate_lift_l8g`. I did not run them; they do not pin the changed strings.
- The root protocol tests (detailing §11 item 16). I read item 16 against `queries._provisional_reliance` and found it
  accurate.
- Slice 1's and slice 2's production code, cells and mutant sets beyond what slice 3 depends on. The builder's MC3 and
  M-cache runs I took from logs, except that I re-ran the N2 cell itself.
- B3's variants; real ledgers; Dispatcher scheduling; gate cores.
