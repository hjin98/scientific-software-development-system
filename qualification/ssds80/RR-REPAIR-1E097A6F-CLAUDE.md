# REREVIEW, A20 and A21: repair record after the Sol review, to `1e097a6f9`

**Repaired and checked by the same family (Claude) on signed scratch fixture ledgers; rechecked once by the other
family (Codex Sol at `c7441ce3a`: NO-PASS, [RR-RECHECK-C7441CE3-CODEX.md](RR-RECHECK-C7441CE3-CODEX.md)); not
integrated, not accepted.** Governing SSDP 7.2.1. Plan: the build detailing
[`SSDS-8.0-G2-REREVIEW-DETAILING-DRAFT.md`](../../workplans/active/SSDS-8.0-G2-REREVIEW-DETAILING-DRAFT.md),
revision 3g, a proposed draft. This record continues the build record
[RR-BUILD-1E371ECC-CLAUDE.md](RR-BUILD-1E371ECC-CLAUDE.md) (slices 1-3, to `62016c390`). Claude (Opus 5.5) wrote it
for the coordinator from git and the filed and scratch records named below; where a later check corrected a builder's
claim, the corrected state is recorded. It is AI-asserted, adds no PASS of its own, and is not stakeholder acceptance.
**The second repair round** (the Sol recheck, three further checks and the repairs to `75d905410`, detailing revision
3j) is in [RR-REPAIR2-75D90541-CLAUDE.md](RR-REPAIR2-75D90541-CLAUDE.md), which governs wherever this record differs;
it adds a second open SERIOUS CHALLENGE (SC-A8-CYC). Apart from this paragraph, the "Owed" leading item and the
`1e097a6f9` full-suite lines, the body below is as filed at `c7441ce3a`.

**The candidate.** Branch `claude/rr-build` at `1e097a6f900a921bf9a591b2baf791b8a17f9ab1` (detailing revision 3g),
20 commits (four of them merges) on `62016c390`. Its final code and test commit is `2879bc181`; `c3ad8c7f7` to
`1e097a6f9` change only the detailing. The commit that files this record and the four check records changes only
`qualification/ssds80/*.md`, which no SSDS test reads.

## Leading items

- **SERIOUS CHALLENGE: one open** (detailing §2.1 and §11 item 17). **Question: must a `REVIEW`'s judged-content
  (output) entries be `EXACT` under catalogue §4.3?** It is a stakeholder question for the catalogue §4.3 owner; the
  coordinator recommends **yes**. Catalogue §4.3 says "target entries take `EXACT`", but the catalogue's `REVIEW` row
  marks `(EXACT)` only on the contract item revision, and Admission's review minimum checks unit and revision
  coverage, not class (`admission/engine.py` `review_minimum_codes` -> `workflow.covers_outputs`).
  - If **yes**: the covered-move strand is a pre-existing D4 Admission gap (enforce the class, or have derivation read
    such entries as `EXACT`), and `CoveredMove4`'s premise is inadmissible. m4 then returns to an equivalence
    question: the RR-fix check's mutant C3-reopen ("a part reopened" for "outputs moved") fails only the two
    `CoveredMove4` cells, so with `EXACT` part reviews C3 is redundant with the route on every built path.
  - If **no**: the challenge stands against catalogue §13.7 / §10.2's end condition and includes row 2 (a)'s
    revocation-free strand (an item-level PASS lost by a covered move leaves the item `OPEN` with no route), which
    predates this build.
  - SC-RR-1 on `/4` closes only as §10 qualifies it. The challenge was first raised against §13.7 in
    `RR-FIX-QUAL-CLAUDE.md`; [the RR-fix check](RR-FIX-CHECK-C8B73865-CLAUDE.md) narrowed and re-aimed it (its
    blockers 3 and 4), and item 17 states it as re-aimed.
- **Sol's NO-PASS** ([RR-BUILD-REVIEW-62016C39-CODEX.md](RR-BUILD-REVIEW-62016C39-CODEX.md), no SERIOUS CHALLENGE):
  all four blockers are repaired as the same-family checks found. The last of three checks
  ([RR-FIX-RECHECK2-7FCFDDC9-CLAUDE.md](RR-FIX-RECHECK2-7FCFDDC9-CLAUDE.md)) is PASS with text notes N2 and N3,
  applied at `1e097a6f9`. Blocker 4 is discriminated only on a history whose admissibility is the open challenge.
- **Open for owners, not granted here:** the stops on a widened genesis (`/1`-`/3` contrasts, X4's `UNCLASSIFIED`
  mode; item 18), the newly-declared-subject question (Manual §7.6 / §19.4; item 18), and the further items under
  "Open or recorded for owners". Under §7.1 and §10, acceptance is blocked until the owners dispose of them.
- **Owed when filed, now overtaken:** the narrow Sol recheck of the repairs is done (NO-PASS: blockers 1 and 2
  closed, 4 conditional on item 17, 3's N5 widening residual, an equivalence path limit); the run at `1e097a6f9` was
  stopped as superseded. What is owed now is in [RR-REPAIR2-75D90541-CLAUDE.md](RR-REPAIR2-75D90541-CLAUDE.md).

## Sol's blockers and their final dispositions

| Blocker | Final disposition | Commits | Closed by |
|---|---|---|---|
| 1. A-8 misattributes provisional support | **Repaired.** The walk follows every node whose `P` carries the value at the evaluated head (the chain rule, detailing §4 A-8 "The criterion"), with term (3)'s status records on every line, and continues through A21 subjects. Signed gate cores carry the corrected lines (`gate_core.py` unchanged). No narrowing of SD-313's default | `2b8d1fd59`..`38bf0cd1a` (rev 3e), `f337fd6d4`, `d185bd183` (rev 3f), `2879bc181` (rev 3g, docstring and text) | [Recheck](RR-FIX-RECHECK-1CCCCE20-CLAUDE.md) Q1; N1 closed by [recheck 2](RR-FIX-RECHECK2-7FCFDDC9-CLAUDE.md) |
| 2. B3, RR-11's two edge variants | **Executed; no longer a stop.** `UNKNOWN` authorship reached through signed Admission by absorbing part `o1`'s output away and back; humans-only and none-eligible, both forms, both schemas, beside the item-level `REVIEW`'s own behaviour; m8 and m8u killed. Item 15 closed | `5789481a0`, `fa728e375` | [Check](RR-FIX-CHECK-C8B73865-CLAUDE.md), judgment 2 |
| 3, part 1. C2-10's own-frame and enacted controls | **Repaired.** `test_a21_frames.OwnFrameAndEnactedGates` (P and F controls in the own frame and the enacted state); mutant `mgp` killed at the own-frame value; the head controls kept as additional evidence | `5789481a0` | [Check](RR-FIX-CHECK-C8B73865-CLAUDE.md), judgment 3 |
| 3, part 2. N5, genesis widening | **Repaired for every A21 `/4` cell:** each starts from a deployed-mode genesis (a cover subject `nat3`/`nat4` cut over, then a manifest-only carrier declaring the `NATIVE` subjects over its bytes); no pinned value moved against the pre-N5 pins; C2-9's (b) list and C2-14's guard narrowed to their premise. **Stops left** for the owner (item 18) | `5789481a0` (narrowed patch), `9ba161137`, `2b7790999` (rev 3f), `2879bc181` (rev 3g) | [Recheck 2](RR-FIX-RECHECK2-7FCFDDC9-CLAUDE.md), claims 1-3 |
| 4. RR-7's m4 | **Discriminated on an admitted history:** `CoveredMove4` (and `Schema2`) kills m4 at both schemas; m4 on the two earlier RR-7 cells survives, as Sol said. Closure depends on item 17 (see the leading item) | `5789481a0`; row 2 (a) strand cell `9ba161137` | [Check](RR-FIX-CHECK-C8B73865-CLAUDE.md), judgment 4 and opening judgment |

Corrected builder claims, recorded in their corrected state:
- **A-8 narrowing.** Revision 3e attributed "directly or through validity entries at `P`" to SD-313; it was the
  detailing's own revision 3a B4. The check found the required-judgment channel unnamed (its blocker 1); revision 3f
  follows every channel. The earlier "fails closed" characterization is withdrawn (item 16). Revision 3f's threshold
  exclusion argued from a counterfactual; revision 3g justifies it by the chain rule (recheck N1).
- **"Unreachable" claims.** `RR-FIX-QUAL-CLAUDE.md` said `/4` `NATIVE` needs a carrier from a `NATIVE` plan and that
  cutover re-realization "still rests on a widened genesis"; the check's probes refuted both (its blocker 2).
  `RR-FIX-N5-CLAUDE.md` then said no deployed `/4` history reaches term (3) on a `NATIVE` subject at the admitted
  head; the recheck refuted it (R1, a newly declared subject over `NATIVE` bytes is no tenure start). Revision 3g
  withdraws it everywhere.
- **m4 and B3 in the build record.** The m4 equivalence claim is replaced by the `CoveredMove4` discriminator; B3 is
  executed, not a stop.
- **Manual l.395.** `RR-FIX-N5B-CLAUDE.md` cited it as listing a new subject's acceptance "as judged"; it is §1.10's
  "never implies" column (recheck 2's N2, applied in item 18).

## Open or recorded for owners

- **Item 17**, the SERIOUS CHALLENGE (leading item). `INTAKE` dispositions at `CoveredMove4`'s end state were not
  executed.
- **Item 18, the stops.** The `/1`-`/3` `NATIVE` contrasts (`Leg1Frozen`, `Leg1Frozen2`, `Leg1Frozen3`,
  `Leg3Frozen`; no cutover there) and X4's `UNCLASSIFIED` mode leg (`Leg3Unclassified`; no writer) stay on a genesis
  the deployed genesis refuses. The patch widens exactly the declared modes, and each cell pins the unpatched
  refusal. Claim limit: the real downstream owners from a starting state the deployed genesis refuses, not how that
  state is reached. Owner: the S-46/S-45 qualification owner; not granted.
- **Item 18, the newly declared subject.** The revision 3g term (3) cells reach `NATIVE` through a subject declared
  over a cut-over subject's bytes, which starts its tenure with no acceptance and is then `P` on status records alone.
  Manual §7.6 and §19.4 name promotion, restoration and cutover only; the text is silent, not contradictory, so not a
  SERIOUS CHALLENGE. Possible production gap: first owner Manual §7.6/§19.4, then D4
  `tenure_starts`/`ENACTMENT_MISSING`; S-46's owner is affected. If an acceptance is required, those cells return to a
  stop.
- **The `l3c` carrier genesis family** (`test_gate_lift_l3c.PlanLedger` l.77, widened to `NATIVE`), a pre-existing
  owner item: `ItemLevelBuild4` under the `REREVIEW`/A20 cells (B3's and m4's included), `Recut` under
  `test_a21_frames` (C2-10's own-frame controls included) and `FalsePathPendingImport`. Every `/4` cell also shares
  the fixture ruleset opt-in.
- **Item-level override reach** (§10.5's owner; predates the build): `provisional_allowed` cannot permit an
  integrated-item target's review discharge; `provisional_kinds` can. Sol verified the routing.
- **Item 16's residue** (no-node `P`s, threshold reads, ties) carries no A21 subject's `P`. No cell reaches a
  disposition (`IMMATERIALITY`) or an execution entry's reads at `P`: M-no-qual and M-noexec survive for want of a
  cell.
- **Item 15** (B3) is closed.
- Notes without an owner action: C2-14's guard is bypassed by a reader bound to the package re-export of
  `reconstruction_status` (none exists), and M-statusread is killed by the guard only on C2-1 (recheck 2). Sol's
  non-blocking limits stand (A21-I4 does not establish live-head freshness of the explanatory lines; n7 is a
  consistency check; m9's later refusal assertion is not isolated). The build record's mutant row says M-status
  recurses on C2-4 and C2-5; the slice-2 report and Sol's log reading give one cell, C2-4.

## Commits (`62016c390..1e097a6f9`)

| Commit | Branch, revision | Content |
|---|---|---|
| `2b8d1fd59`, `cd491d88a`, `8d2c94cb0` | `claude/rr-fix-a8` | A-8 carrying walk (`support.py`, `queries.py`), guard cells, breadth-first order |
| `7ccac133c`, `38bf0cd1a` | `claude/rr-fix-a8`, 3e | Detailing A-8 text; a trailing blank line |
| `5789481a0`, `fa728e375` | `claude/rr-fix-qual`, 3e | Tests only: B3, C2-10, `CoveredMove4`, narrowed genesis patch; detailing rows |
| `c20faa36f`, `c8b738655` | merges, 3e | Merge of both repairs; front matter 3e |
| `f337fd6d4`, `d185bd183` | `claude/rr-fix-a8b`, 3f | `carrying_support` over every channel (`support.py`, `assessment.py`, `queries.py`); five channel cells; detailing |
| `9ba161137`, `2b7790999` | `claude/rr-fix-n5`, 3f | Cutover-realized fixture (later replaced); row 2 (a) strand cell; detailing |
| `ace77a5df`, `1cccce200` | merges, 3f | Merge of both repairs; front matter 3f |
| `2879bc181`, `c3ad8c7f7`, `3dc2e7d85` | `claude/rr-fix-n5b`, 3g | Newly-declared-subject fixture; `dispute_carriers` docstring; detailing |
| `7fcfddc9a`, `1e097a6f9` | coordinator, 3g | Front matter 3g; recheck 2's N2 and N3 in item 18 |

## Production diff

`git diff --stat 62016c390 1e097a6f9 -- orchestrator/src`: three files in `ssds/derivation/`, 291 insertions and 56
deletions: `support.py` (`_members`, `_terms`, `carrying_support`, `factor_carriers`, `carrying_members`,
`carrying_premises`, `entry_carriers`, `carrying_equivalences`; `execution`'s optional `trace`), `assessment.py`
(`supports`, `held`, `immaterialities`, `ev_carriers`, `dispute_carriers`, `qual_carriers`) and `queries.py`
(`_provisional_reliance`, `_status_records`, the activation fast path). They come from `2b8d1fd59`, `8d2c94cb0`,
`f337fd6d4` and `2879bc181` (docstring only). Values are unchanged: the recheck judged the `_terms`, `ev`,
`immaterialities` and `execution(trace=None)` refactors pure; the change is in the A-8 lines that `blocked`, briefs,
the inspector and gate cores show. One deliberate behaviour change: the walk no longer stops at a subject with
`reliance`. The cache key stays `ssds-derivation/32`; `gate_core.py`, Admission, the ledger and the wire schema are
unchanged. Tests: `test_a21_attribution.py` (new, 13 tests), `_a21_fixture.py`, `test_a21_frames.py`,
`test_a21_reliance.py` (one narrowed assertion list, the guard and docstrings), `test_rereview_build.py`.

## Full suite

- **`e8ebd1d04`** (the build record): 291 modules, 5342 tests, failures 0, errors 0, skipped 11, expected failures 5.
- **`c8b738655`:** stopped during the 114th module (`test_gate_lift_l8n_consumers`); the 113 completed modules all
  exited 0, OK: 2371 tests, expected failures 3 (`test_gate_lift_g2r11_item_level`), no skip. Untracked
  `scratch-l9-2026-11-20/rr-suite-c8b73865/`.
- **`1cccce200`:** stopped during the 132nd module (`test_gate_lift_l9g_group7`); the 131 completed modules all
  exited 0, OK: 2806 tests, expected failures 3, no skip. Untracked `rr-suite-1cccce20/summary.txt`.
- Neither partial run reached `test_rereview_build` (sorted order). Both ran `test_a21_attribution`,
  `test_a21_frames`, `test_a21_reliance` and `test_fitness`, at their candidates.
- **`1e097a6f9`:** stopped as superseded during the 7th of 292 modules (`test_a18_reader_history`); the 6 completed
  modules all exited 0, OK: 54 tests, no skip. Untracked `rr-suite-1e097a6f/`. Later runs:
  [RR-REPAIR2-75D90541-CLAUDE.md](RR-REPAIR2-75D90541-CLAUDE.md).

## Checks

| Subject | Same family (Claude) | Other family |
|---|---|---|
| The assembled build, `62016c390` | slices: see the build record | [NO-PASS: blockers 1-4](RR-BUILD-REVIEW-62016C39-CODEX.md) |
| Repairs, `62016c390..c8b738655` (rev 3e) | [NO-PASS: blockers 1-4; SERIOUS CHALLENGE re-aimed](RR-FIX-CHECK-C8B73865-CLAUDE.md) | — |
| Repairs, `c8b738655..1cccce200` (rev 3f) | [NO-PASS: R1; note N1](RR-FIX-RECHECK-1CCCCE20-CLAUDE.md) | — |
| Repair, `1cccce200..7fcfddc9a` (rev 3g) | [PASS; notes N2, N3 (applied at `1e097a6f9`)](RR-FIX-RECHECK2-7FCFDDC9-CLAUDE.md) | — |
| The repairs, `62016c390..1e097a6f9` | — | owed (one narrow Sol recheck) |

Builder reports, untracked in `scratch-l9-2026-11-20/`: `RR-FIX-A8-CLAUDE.md`, `RR-FIX-QUAL-CLAUDE.md`,
`RR-FIX-A8B-CLAUDE.md`, `RR-FIX-N5-CLAUDE.md`, `RR-FIX-N5B-CLAUDE.md`, with mutant drivers and logs beside them or in
the session scratchpad they name.

## Not done

- The Sol recheck of the repairs; the full suite's result at `1e097a6f9`.
- The owners' dispositions: item 17, item 18's stops and new-subject question, the `l3c` family, §10.5's override
  reach.
- Cells for `IMMATERIALITY` or execution reads at `P`; `INTAKE` dispositions at the strand's end state; A21-I5 (ii).
- Real-ledger anything; `~/.ssds` untouched. No push, no network.

The records named here are synthetic signed fixture trajectories for developers and reviewers. No D1 or D2 meaning
is used or judged.
