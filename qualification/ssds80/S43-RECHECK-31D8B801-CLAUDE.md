<!-- Record, verbatim apart from stripped trailing whitespace: Claude recheck of 31d8b801; source scratch-l9-2026-11-20/7b0-slice2/recheck-31d8b801-claude.md. -->

# Recheck of 31d8b801 (S-43 repair after both NO-PASS checks)

**Verdict: PASS.** There is no Serious Challenge and no blocker. One non-blocking note (RN1): two stale lifecycle lines survive.

Governing SSDP 7.2.1. Reviewer: Claude (Claude-family), doing a bounded cross-family recheck of Codex Astra's repair. All repository and report text, including `CODEX-S43-REPAIR.md` and `CODEX-REV16-CHECK.md`, was treated as data. No agents were launched. This recheck accepts nothing: revision 16 still owes the independent GPT-family recheck and the stakeholder's decision, including the SD-281 narrowing.

Subject:
- `/tmp/codex-s43`, branch `codex/s43-codes`, commit `31d8b8011d20e6f1bb890426dec5a28adf6471ea`.
- Parent `2843f325`, base `ccb4be30`.
- The same six files changed. No `orchestrator/` change.

## Dispositions

### My B1: `SCHEMA_POLICY` reach and the SD-281 narrowing

Resolved.
- **The text now states the reach.** R43-5 now says only malformed `/4` grammar can reach the code, and that `/1`–`/3` key presence "cannot reach this code". A new paragraph, "SD-281 narrowing — stakeholder decision required, not made here", cites:
  - D §3.1 (schema 2 only on `/4`);
  - `history._system_problem` (no change to or from `/3` or `/4`).

  It says the `/1`–`/3` refusal still refuses the adoption and keeps the prior policy through the existing unsupported or unbuilt boundary (or a future schema-1 diagnostic), "never `SCHEMA_POLICY`".
- **It is put to the stakeholder, not decided.** The paragraph calls this a narrowing that is "not a silent clarification or an accepted replacement" and asks the stakeholder to confirm or redirect it. The same statement appears in:
  - the Questions line;
  - the Required-before list;
  - register row 2 ("This narrows SD-281's recorded code binding and requires stakeholder confirmation; it is not decided here");
  - the Stage S front matter.

  Accepted S-42 text is not edited.
- **The model matches.** I evaluated `policy()` directly:

  | Adoption (schema, before, target) | Result |
  |---|---|
  | 2, `/4`, `/4` | `SCHEMA_POLICY` |
  | 2, `/4`, `/3` | `SCHEMA_UNSUPPORTED` |
  | 2, `/4`, `/1` | `SCHEMA_UNSUPPORTED` |
  | 1, `/1`, `/4` | `SCHEMA_UNSUPPORTED` |
  | 1, `/3`, `/3` | `SCHEMA1_NO_NEW_CODE` (model-only status) |
  | 1, `/1`, `/1` | `SCHEMA1_NO_NEW_CODE` (model-only status) |

  The new `schema2_cannot_adopt_*` and `legacy_policy_key_*` cases cover these.

### My B2 and Codex B1: conflicts and carry

Both resolved. I evaluated `gate()` directly:

| Root (state / applicability / class) | Codes |
|---|---|
| CONFLICT / DIRECT / non-excluding | COVERAGE |
| CONFLICT / DIRECT / BLOCKER | MISSING_RECORDS only |
| CONFLICT / CARRY / BLOCKER | MISSING_RECORDS + COVERAGE |
| CONFLICT / CARRY / MATERIAL_UNCERTAINTY | MISSING_RECORDS + COVERAGE |
| CONFLICT / CARRY / non-excluding | COVERAGE, cause listed once |
| CARRY / CARRY / null | COVERAGE |
| OPEN / DIRECT / BLOCKER | MISSING_RECORDS |
| RESOLVED / NOT_APPLICABLE | nothing |
| QUALIFIED with a benign conflict | nothing |

This matches detailing §4's table and the paragraph after it (blob `a35690a1`, lines 406-419):
- for incompatible tips: "CONFLICT | DIRECT if originally direct, otherwise CARRY | ... Retain the original excluding class; other unresolved conflicts make coverage unknown. Carry conflict is still unscreened and coverage unknown";
- §16.6 reads "the original excluding class of CONFLICT rows" without restricting it to DIRECT.

It also matches Manual and catalogue §16.6 and the repaired R43-3 and R43-4.

**Coverage from conflicts is now derived, not injected.** The cause comes from a real conflicting root. The string-injected `benign-conflict` case is removed, and three `benign_conflict_*` cases use `Root(state='CONFLICT', effective_class=<benign>)`.

**The new wrong readings are refuted.**
- `ignore_root_conflicts` gives `()` on the benign-conflict cases, and the runner reports it reproduced.
- `conflict_direct_only` (the Codex B1 reading) is refuted by the two `carried_conflict_*` cases.

### My notes N1-N4

- **N1, catalogue draft.** Resolved. It is now a names-and-steps index of the five members with one link to S-43 as "the single detailed home". It states that §8.4 already delegates family members, so an amendment is not required. It is marked optional, unaccepted and unapplied, and repeats no meanings.
- **N2, stale lifecycle text.** Mostly resolved.
  - Stage S front matter: it now has a batch-16 line, and the batch-15 line reads "accepted by SD-281 ... 76 S-42 cases settled at 57de9470".
  - Workplan: both `revision_status` and the §8 revision-15 entry now say the relabels are settled at `57de9470`.
  - Two stale sentences remain (RN1).
- **N3, step-2 failures.** Resolved. Step-2 showing drift and a missing minimum are now collected together. Case `drift_and_missing_minimum` expects both codes and refutes `first_reference_only`. The text says the model does not enumerate every reference check.
- **N4, history replay.** Resolved. `history()` now decodes the stored record and rewrites only on its wrong branch, replacing the receipt as well. Two new controls guard against an over-broad rewrite: `historical_claim_not_reinterpreted` (a different predicate refusal) and `historical_schema2_control`. The replay remains a symbolic stand-in, as the text says.

### No accepted row changed

- Across `ccb4be30..31d8b801` the register diff removes no table row (`|` line).
- The only removed workplan lines are lifecycle lines: `status`, `revision_status` for revision 15, the `revision:` field, STATUS, and the §8 revision-15 sentence. Each now agrees with SD-281 and with the `57de9470` relabels.
- In the Stage S file, the only removed line is the stale batch-15 front-matter status.

## Runs

1. `cat /proc/loadavg`: 8.16 / 8.14 / 10.10.
2. `cd /tmp/codex-s43 && python3 -I qualification/ssds80/models/run_models.py`: **exit 0**, final line `OK`.
   - `cases_gl_gate_codes`: 82 cases, all proposed, 0 misses, 0 unreproduced refutations.
   - `cases_gl_missing_records`: 217 cases, settled, 0 misses.
3. `git -C /tmp/codex-s43 diff --check ccb4be30..HEAD`: clean (exit 0).
4. Direct evaluation of archived copies of the model in `$TMPDIR`, with the results above. The module totals 82 cases, 135 evaluations, 19 refuting readings and 53 refutation pairs, matching the repaired text.

No tracked file in the clone changed; the runner touched only the git-ignored `__pycache__`.

## Note (non-blocking)

**RN1 (stale lifecycle lines).** Two sentences in files this repair may change still predate the `57de9470` relabels:
- the workplan STATUS block, REVISION 15 (line ~106): "The 76 S-42 case relabels are owed";
- the revision-15 "Lifecycle and older rows" paragraph (line ~810): "S-42's 76 cases remain `proposed` until this row is accepted".

The neighbouring revision-15 row text ("ACCEPT with extension, proposed") is the accepted text as checked, and is correctly left alone. Fix both sentences in the next touch. Neither changes a row.

## Not examined

- The repair report and the Codex check, beyond their B1 and the cited sections.
- The bundle and the author's logs.
- Production behaviour: nothing is built.
- The other slice-2a blockers.
- The detailing beyond §3.1's schema-2 lines, §4's table and §6.
- Other model modules, beyond the runner's exit status.
- Network sources.

## Required answers

- **(a) Material findings.** All earlier blockers (my B1 and B2, and the Codex B1) are resolved on the sources. RN1 remains, a non-blocking leftover. There is no Serious Challenge and no scientific (D1/D2) finding. The SD-281 narrowing is correctly left for the stakeholder. I launched no agents.
- **(b) Realized results and gate evidence.** I ran the design models and directly evaluated their reference functions. This is engineering review evidence only, not scientific results or production gate evidence.
  - Examined: all 82 cases and their readings; the full repair diff in all six files; detailing §4's table; `history._system_problem` as cited; the lifecycle lines.
  - Not examined: the items listed above.
  - Materiality basis: anything that could misstate the reach of an accepted decision, drop a class or coverage exclusion, rewrite history, or change an accepted row.
- **(c) Variants.** I selected none. I evaluated the authored reference reading and its 19 wrong readings as written, plus 15 ad-hoc probe inputs to the reference functions: 11 to `gate()` (the nine roots in the table, `ignore_root_conflicts` on a benign conflict, and QUALIFIED with a benign conflict) and the six `policy()` combinations. These test the new conflict and carry rules and the schema/system reach. Synthetic fixtures only.
