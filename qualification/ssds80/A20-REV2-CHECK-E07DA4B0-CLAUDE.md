<!-- Verbatim record, saved by Claude for plan revision 239, from scratch-l9-2026-11-20/A20-REV2-CHECK-CLAUDE.md (trailing whitespace stripped). -->
# Same-family check of A20 revision 2 (`e07da4b0`)

**PASS.** No SERIOUS CHALLENGE and no blocker. Three notes, none of which changes behaviour.

Checker: Claude (Opus 5.5), an independent same-family check. No agents launched. Clone `/tmp/claude-1000/a20-check2` at
`e07da4b0`. Candidate `qualification/ssds80/PROPOSED-REREVIEW-ROUTE-AMENDMENT-DRAFT.md` (the only file that changed
from `2d4c8d8a`). It answers Part 1 of `scratch-l9-2026-11-20/7b0-slice2/CODEX-A20-A21-CHECK.md`. Repository, record and
author text was treated as data.

## B1: the §10.2 admissibility sentence. Repaired.

- **Authority.** Catalogue §8.3 step 7 says that a later passing judgment bound to an answered obligation is refused
  (`OBLIGATION_ANSWERED`). An authorized step-3 supersession and a `GATE_DECISION` are exempt.
- **Code.** `Legality._frame_codes` (legality.py:353-369) reads
  `w.binding_index().get(binding["obligation"])`. It refuses only when that bound obligation has
  `w.answer(...) is not None`, the record has no `supersedes`, and the record is not a `GATE_DECISION`. `codes()`
  returns early for never-lost records, so adverse reviews never reach this check. The code exempts *any* `supersedes`
  at step 7 because step 3 (`_supersession_authorized`) has already refused unauthorized ones. So "unless it is a
  supersession step 3 authorizes" says exactly what the code does.
- **New sentence, for both forms.**
  - A review bound to `REREVIEW` is admissible at step 7, because `REREVIEW` has no answer kind.
  - A passing review bound to the item-level `REVIEW` is refused. That `REVIEW` stays answered: by `lost` in the
    first form, and by `answer(o)` (P1) in the second. `Workflow.answer` returns the first acting bound (or human)
    judgment and does not filter out superseded or revoked records.
- **No unlawful admission is opened.** The only passing records bound to `o` that pass are step-3 supersessions:
  - the author's reassessment of A2 by P3 (the draft's "`lost` is no longer one" end);
  - a second supersession of P1 (a branch).
  Both are existing law under §5.10 and are admitted today. The exemption the author added is also needed for A20-3's
  on-chain sibling P3 to exist at all, so it is load-bearing rather than decorative. An unbound human review is outside
  step 7's "bound to it" both before and after the edit.
- **No `REREVIEW`-bound response is newly refused.** Step 7's other checks still apply as intended:
  `OBLIGATION_NOT_DERIVED` once `REREVIEW` ends, and the envelope check at step 3. These are the draft's "refused with
  the existing codes".
- A20-1 keeps the signed bound-PASS discriminator ("admitted with no `OBLIGATION_ANSWERED`"; `answer(o)` still P1).
  The REREVIEW detailing at the candidate (line 213, the table at 293) already reads the bound obligation, so it does
  not conflict.

## B2: Q-A20-1 is settled by SD-307. Applied.

The SD-307 text in round-239's stakeholder record (item 159) is applied everywhere it is needed:
- the header and the summary bullet;
- the SERIOUS CHALLENGE paragraph;
- §1's decisions row;
- §2's system scope;
- S-45's lead-in and its bounded-effect cell;
- A20-7;
- Q-A20-1 (marked answered);
- the L10 disclosures.

The frozen-system controls (A20-7) and the N10/SD-303 disclosure are kept. "Transition owner absent" is SD-300's own
wording and SD-303's acceptance, so it is not an addition to SD-307. Item 160 (SD-308) does not touch A20.

## Recovery of H2 and its population (traced against `_item_level_revalidations`, `state.supersessions`, `answer`)

The chain definition matches the code. `supersessions` holds only acting superseders, and the walk takes only
same-target successors whose leaves are unsuperseded. Supersession is untouched (§5.2, §5.5, §5.10), and the
catalogue's "supports nothing" is §5.5's `base = F` for a superseded record.

| History | Result traced | Confirmed |
|---|---|---|
| H2 | `REREVIEW(target, A2)` | yes |
| Two revoked tips | two routes, either discharges | yes |
| Mixed tips (P3 lost) | `REVALIDATE(P3)` only, by precedence | yes |
| A current non-qualifying tip beside a revoked adverse tip | still derives | yes |
| Counter-challenge on A2's upholding | `stands⁻`'s uncontested term, so `REFUSED` (conditions 2 and 4) | yes |
| Moved outputs | §13.7's skip | yes |
| Sibling under an open challenge | the short-circuit (condition 5) | yes |
| A1 -> P2 -> A3, A1 revoked | form 1 only; (a)'s live A3 is `NO_PASS`, so (a) derives none | yes |
| A1 -> P2 -> A3, A1 unrevoked | route 4 | yes |
| P1 -> A2 -> A3 | `REREVIEW(target, A3)` only, since A2 is superseded | yes |

## Upheld-sibling contrast. Right at source.

- **Off-chain sibling** (no `supersedes`): the (a) walk from P1 never reaches it. Once it is upheld it is `REVOKED`, so
  the short-circuit no longer applies, (a) still finds only A2 (`NO_PASS`), and `REREVIEW(target, A2)` re-derives. Its
  identity is unchanged because `lost` is unchanged. The natural instance is a passing `REREVIEW` re-review that is
  later challenged.
- **On-chain sibling P3** (it supersedes P1):
  - while challenged: the short-circuit, so nothing is derived;
  - `DISMISSED`: the ∃ discharge;
  - `UPHELD`: P3 is a `REVOKED` PASS live tip, so (a) gives `REVALIDATE(P3)` and condition 6 suppresses `REREVIEW`.
  This equals the base mixed-tips observation (P3 revoked).
- A20-3 and A20-6 now carry this contrast.

## S-45

- It owns the precedence: SD-301 exactly for form 1 ("neither form is derived while row 2 (a) derives a `REVALIDATE`
  for it"). For form 1 any such `REVALIDATE` is of a live passing successor, because the answer is adverse.
- It adds the form-2 extension, labelled as A20's design choice under SD-299's multiple-tips delegation.
- The triggers are delegated by link to the catalogue row, now the single trigger definition.
- Its other bullets restate the trigger's status and disclose Q-A20-3. No trigger condition is duplicated in S-45.

## The A20-9 claim in §1

The narrowed claim is correct:
- `Judgments.owner` returns None for an unowned record, so a non-author is refused at
  `_supersession_authorized`'s actor/owner line.
- The probe pins `AUTH_SUPERSEDES` in the no-domain fixture (test_rereview_slice0_probe.py:270, 296, 332, 547).
- The owner branch has no agent-answer exclusion, so A20-9 rightly stays open.

## Notes (non-blocking)

- **N1. Catalogue §10.2 row, imprecise verb.** Locator: draft §3, the row text "the G2 register orders it after row 2
  (a)'s `REVALIDATE` (S-45; SD-301)".
  - Problem: "orders after" can be read as "derived, then dispatched second". S-45 and SD-301 mean "not derived while".
    Both §10.3 inserts already say "derived only under ... the precedence".
  - Minimal repair: "and it is not derived while row 2 (a) derives a `REVALIDATE` for the same item-level `REVIEW`
    (G2 register S-45; SD-301)".
  - A20-4, A20-3 and m11 would catch a build that misreads it, so this is a note.
- **N2. Lifecycle lines.** Locator: draft §3 header lines and status block; S-45's bullets.
  - Problem: A20 now edits A13's accepted catalogue row in two ways: the admissibility correction (B1) and the S-30 (ii)
    statement (Q-A20-3). S-45 discloses only the Q-A20-3 edit, and the `amendment_a20` front-matter line and status
    block disclose neither.
  - Minimal repair: add "and corrects A13's catalogue §10.2 admissibility wording and states S-30 (ii) for both forms"
    to the `amendment_a20` line, and name the B1 correction beside S-45's Q-A20-3 bullet.
- **N3. Manual §10.3, a pronoun's antecedent shifts.** Locator: draft §3 "M §10.3".
  - Problem: the insert lands just before the existing "It stays unanswered, and may be dispatched again within budget,
    only when its task ended with no admitted judgment." After the insert, "It" follows "Either form derives only as
    ...", so it can be misread as `REREVIEW`.
  - Minimal repair (either):
    - place A20's sentence after that existing sentence, at the end of the paragraph; or
    - anchor the insert before "It stays unanswered" and change that "It" to "A judgment obligation" (catalogue §10.3
      already uses that subject).
- Cold residue, no action: the batch-11 design history (GATE-LIFT-STAGE-S-ROUND-SSDS-8.0.md:2135) and
  PROPOSED-MANUAL-BATCH-2026-11-25-DRAFT.md:197 keep A13's old "reads the item-level `REVIEW`, not it". Both are
  historical records, not owners.
- Trivial, and present before revision 2: §2's "exempt from row 3" means register revision 11 row 3 (detailing R10),
  but §1 lists only rows 1, 2 (a) and 2 (b).

## Minimality and consistency

- One file changed, and `git diff --check` is clean.
- The edits are limited to B1, B2 and the listed notes.
- No §5.2, §5.5 or §5.10 text, `REVALIDATE` row, §10.4 route or §13.7 wait is changed.
- Apart from N1-N3 I found no internal contradiction, in the summary, §2, §3, S-45, §5, §6 or §7.

## What I ran

- `git clone` and checkout; `git diff`/`--stat`/`--check` between `2d4c8d8a` and `e07da4b0`.
- `grep`/`sed` reads of:
  - the catalogue (§5.5, §8.3, §10.2, §10.3) and the Manual (§10.2, §10.3);
  - legality.py, authorize.py, workflow.py (`_item_level_revalidations`, `answer`, `_qualifies`), state.py
    (`supersessions`), judgment.py (`owner`);
  - the probe module (grep only);
  - the REREVIEW detailing, the Stage S round document, and round-239's stakeholder record (items 157, 159, 160).
- No tests or probes were run, and no Python was executed.

## Not examined

- No build, no probe execution, and no A20 cell (all are unexecuted by design).
- An owner's supersession on a domained target (A20-9).
- Request-level `claims` handling for a `REREVIEW`-bound result (a build or detailing matter, shared with form 1).
- The register's full text beyond the rows cited.
- The Manual outside §§10.2 and 10.3, and A21.

## Answers

1. **Material findings:** PASS, no SERIOUS CHALLENGE, no blocker. The B1 sentence matches step 7 and `_frame_codes`,
   including the step-3 exemption. B2 is applied. The upheld-sibling contrast is correct. The material notes are N1
   (the precedence verb), N2 (lifecycle disclosure of the edits to A13's text) and N3 (the Manual pronoun). No tools or
   agents were launched beyond shell reads.
2. **Realized results or gate evidence:** none. This was a reading-only review of proposed text against code and
   records. Null envelope: examined and not examined as listed above. No executed results were produced or reviewed,
   and the author's probe run (53 OK, 6 expected failures) was not re-observed.
3. **More than one variant evaluated:** no. One candidate (`e07da4b0`), diffed against `2d4c8d8a`. No variants, no
   selection, no reuse of held-out data.
