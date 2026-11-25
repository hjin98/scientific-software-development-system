# Bounded recheck of the Phase G 7b-0 detailing repair at `da2744d4`

Governing SSDP **7.2.1**. Reviewer: Claude (Anthropic, Claude-family AI, Claude Opus 5.5), the same cross-family
reviewer who wrote `check-844def0f.md`. I followed the `software-design` Review contract and read repository and
report text as data only. I edited nothing tracked. There was no push, no network access and no real ledger. I
launched no subagents.

| Item | Identity (verified) |
|---|---|
| Candidate | local `codex/7b0-detailing` at `da2744d4…`, parent `844def0f` |
| Change | only `workplans/active/SSDS-8.0-G2-7B0-DETAILING-DRAFT.md` (+214/-173); base-to-tip `A` of that one file; blob `36eabb84…` (matches the report); `git diff --check` clean |
| Bundle | `codex-7b0-r1.bundle` verifies okay; head `da2744d4` |
| Owners | as in my first check, at `bc9b8dc7` |

**Verdict: PASS.**
- B1-B3 and N1-N4 are closed at their owners.
- The coordinator's three dispositions are sound at the owners.
- I found no new blocker. Two notes for implementation follow.
- This is a recheck of a detailing draft. It accepts nothing, and the draft stays unaccepted until the stakeholder
  or integrator accepts it.

## Findings closed

| Finding | Closure, owner check |
|---|---|
| B1 | Former 2Q is merged into slice 2. Neither ACCEPT qualification is admitted before batch 13 is accepted and its source built and qualified: §1 l.31-34, the dependency table, the R4 row `SCHEMA_UNSUPPORTED`, the slice table and G18. This matches SD-255 (C70 A, "with a reviewed source/projection contract before positive gating") rather than the unchosen C70 D. SD-257's "run in parallel" is read correctly as parallel work, not as an interim. |
| B2 | R3 l.185-192 keeps exact reconstruction at the named rendering head plus ordinary target, authorization, currency and legality checks. It explicitly drops the held-head projection comparison. G10 now expects an appended report or challenge to leave the ACCEPT admissible, a new REJECT to veto by existence, and `STALE_BASIS` only for a relied-on premise. This matches SD-35, the catalogue l.599 minimum row and Manual §5.10 (d). There is no remaining `OBLIGATION_PREDICATE_UNMET` reuse. The §16.6 UNQUALIFIED code binding is visibly unresolved and blocks closure of slice 2 (R4 l.265, 269-273), which is the right place for it. |
| B3 | R4 l.215-222 adds exactly SD-258's three conditions to REJECT (gate exists, holder, retained core present), with `REF_TARGET`/`REF_OBJECT`/`AUTH_ACTOR` reconciled against the `b12-repairs` receipt. It uses one validator. The four extra grounds are tabled as deferred candidates that need a decision under R25 (GL l.1055-1058; rev 141 l.5983), each with its owner and its lost-veto effect, and none is built. R3 l.194-197 and G02, G06, G12 and G17 agree. |
| N1 | The non-empty qualifying-list rule is now confined to `/4` QUALIFIED ACCEPT, at step 1 `SCHEMA_RECORD`. Unknown or only co-submitted references are refused at step 2 `REF_RECORD`. REJECT and `/1`-`/3` controls are added (R4 l.257/260, R5, G05). |
| N2 | §5's subcell table accounts 7a N4 and L9d T9 separately: earlier-run exclusion, new-run prerequisite, and fresh gate with discharge. It states where a QUALIFIED decision discriminates and where it cannot close a cell. |
| N3 | No interim format freeze and no `/2`. One source-complete `/1` freezes before slice 2. A pre-source REJECT keeps a retained object with no permanent reader (R2 l.139-145, `format` row). |
| N4 | G09 covers holder removal: the ACCEPT becomes ineligible, which matches `Support.eligible_gate_decisions` reading current policy, while the REJECT's veto persists under §5.10 (d). G17 covers undeclaring and re-declaring the gate. G06 and G13 contrast `decide`'s minimum with a hand-built ACCEPT that omits it. |

My first check's other confirmations (N5) are preserved unchanged: `/4` and F1 placement, no arbitrary-human
default, no independence for holders, supersession, the further-gate exemption, revision-first and `NOT_SETTLED`
for ACCEPT only, the P cap, run as a projection, the L8e legacy control, and the L10/G3 carry. A grep for leftover
2Q/2U, `/2`, `OBLIGATION_PREDICATE_UNMET` and held-head wording finds only the negating or historical mentions.

## Notes (non-blocking; for slice 1 and 2 implementation)

- **N1r.** Today `record_problems` (`schema.py`) does not know the ledger's system. The `/4`-only step-1 check for
  an empty qualifying list must therefore sit where the system is known. Putting it in `record_problems` would
  change `/1`-`/3` and salvage, which G05 and G18 forbid. G18's old-system control should be shown to catch this.
- **N2r.** Slice 1's pre-source REJECT core is a "partial preview" with no format token. Give it a fixed,
  self-describing marker distinct from `ssds-gate-core/1`, so that:
  - the inspector and earlier-decisions displays (§16.6 section 2, §16.8) can show it;
  - an ACCEPT can never cite it. R2 already refuses an unknown format for ACCEPT; the marker makes that refusal
    explicit.

  This is D4-delegated and adds no REJECT refusal ground.

## Evidence

- Read the full repaired draft (512 lines), the diff from `844def0f`, the repair handoff and the repair report.
  Re-read the owner passages behind each disposition: batch 12 S-31 l.2908/2925; SD-255/257/258; GL R25 and
  rev 141; catalogue l.496/599/1221; Manual §§4.3, 5.5, 5.10, 8.3, 16.6; `legality.py`; `support.py`;
  `schema.py`.
- Bundle verify, list-heads, changed paths and `git diff --check`, all after `cat /proc/loadavg` =
  `10.22 8.90 9.76`.
- No probe, suite or mutant was run, and nothing was built.

## Not examined

- `repair-1-evidence.json` and the repair log beyond the report.
- The parallel branches: `codex/b12-repairs` (its receipt is to be rebound at slice 1), `codex/stage-s-batch-13`
  (being repaired, and slice 2 waits on it) and `codex/7b-i-s23`.
- The real ledger, `/tmp` records and native issues.
- The PEM record: reused by the author, not revalidated here.

## Required answers

1. **Material findings:** none new. B1-B3 and N1-N4 are closed. Notes N1r and N2r are for implementation. There is
   no Serious Challenge and no scientific finding, and I launched no tools or agents beyond the read-only git
   commands.
2. **Realized results or gate evidence:** none produced, run or reviewed. This was a documentary recheck.
   - Null envelope: I examined the draft, the diff, the report and the owner passages listed above. The areas
     under "Not examined" were not examined.
   - Materiality basis: could the issue grant unauthorized positive support, lose a valid veto, misstate what a
     holder saw, enact an unchosen option, or falsely close a gate cell?
3. **Variants:** none. I reviewed one candidate, with no selection, data or held-out reuse. Lineage: my first
   check of `844def0f`, then this recheck in the same session. The author's search history is theirs and is not
   recounted here.
