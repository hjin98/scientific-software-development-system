# Bounded recheck of the 7b-iii repair at `a7baebe9`

Governing SSDP **7.2.1**. Claude-family (Anthropic) reviewer, bounded recheck after my NO-PASS of `f4c90405`
(`check-7b-iii-f4c90405.md`). Repository, report and log text was read as data. No tracked edits, push, network or real
ledger. Written: this file and `review-7b-iii/recheck-a7baebe9-greps.log`.

**Candidate.** Local `codex/7b-ii-iii-repair` at `a7baebe9`, parent `9df9de1c` (the 7b-ii repair, which another
reviewer checks). `git diff 9df9de1c a7baebe9` changes only `workplans/active/SSDS-8.0-G2-7B-III-DETAILING-DRAFT.md`,
blob `5ce0ab73`. Read: the full repaired draft, the diff from `f4c90405`, and Codex's `CODEX-7B-II-III-REPAIR.md`
(its 7b-iii table, C1/C2, the 7b-iv reconciliation list and the GR29/6b observation). The rest of the repair report
and the `repair-ii-iii-1/` logs were listed, not re-run.

## SERIOUS CHALLENGE

None. SC-L9T1-1 and SC-G2 are carried unchanged.

## Disposition of the earlier findings

| Finding | Status | Where and why |
|---|---|---|
| **B1** mixed-origin interim not fail-closed | **Closed** | R3 adds the "Mixed-origin interim, independent of C2". It applies R4's origin query before any otherwise eligible subject rollback, covering former subjects demoted into `s`, and refuses with provisional `ENACTMENT_ROLLBACK`. Missing or undecidable history grants nothing. C1's option 3 makes it the executable deferral interim, not ratification of option 1. T6 now builds the nested-demotion route and requires either the guard to refuse on its own or an explicitly retained unmet-coverage obligation; the guard may not be dropped as redundant. See RN1 for one coverage-set wording issue. |
| **B2** literal tenure settled as D4 | **Closed** | C-7b-iii-2 is posed at register row 1 / SD-228, with Stage S first and Manual §19.7/§31.1 if the rollback contract must change. Its evidence is right: §1.6, §19.1, row 1's "tenure", SD-228's "own pre-cutover", and the E-B1 and Codex-recheck presupposition. Options (literal tenure; continuous NATIVE stay, recommended; another delimited rule) are sound, and the recommendation is correctly labelled proposed. The literal-tenure refusal stays as a provisional interim. T5's scope-change leg is now owned by "C2 interim R3", not SD-228. |
| **C-7b-iii-1** vacuous under R3 | **Closed** | C1 is now posed per C2 option. Under literal tenure it bites on the tenure-preserving demotion (T6); under continuous stay it decides the round's recorded unit-import history. The draft states that neither question closes the other. |
| **B3** challenge freeze omitted | **Closed** | R3 applies Manual §19.4's "every signature change is frozen" with §1.6's mode component and catalogue §8.3 step 4 (b)'s overridden case. It uses the existing `FROZEN` meaning (`REVOKED`, `BLOCKED`, `PROVISIONAL`; `structural.py:51`), at `k-1` on replay. The lifecycle `EntryInvalid` prefix is `FREEZE_SOURCE`. The placement is sound: `FREEZE_SOURCE` is an existing §8.4 token in `REASONS` (`checks.py:46`), already used structurally for "its signature ... changes" (`structural.py:285`). R198's pattern puts §8.4 tokens at the lifecycle boundary, and no integration REJECT or merit class is invented. T4 has blocking, overridden-blocking and `REVOKED` controls. Declining an emergency exemption follows the current owner text and is disclosed at L10. |
| **N1** reachability classification | **Closed** | R5 and R7 choose: an eligible approval whose source-tenure or native-stay identity drifts gets `REF_TARGET`, merit, checked before the rollback-permission check. It is labelled an explicit native D4 widening carried from 7b-ii, not existing L8k behaviour. The full rollback, 6b, re-cutover witness goes to 7b-iv inside B9-G16's existing trajectory. No isolated natural `ENACTMENT_ROLLBACK` wait is claimed, and the defensive classification stays. |
| **N2** native-source old unit shape and fault order | **Closed** | R1 and T2 pin the old native-source `{unit, from, to}` shape and both combined-fault orders as a declared D4 choice following `record_form`. These match my earlier model probe (`probe-form-order.log`). |
| **N3** origin wording | **Closed** | R4 and T10 add "u's own subject cutover when u was a subject later demoted". |
| **N4** §19.7 loss-boundary sentences | **Closed** | T25 covers both sentences, in slice 1, with named L9g accounting. |
| **N5** fresh import evidence | **Closed** | R6, T7 and T18 allow the same evidence only if it accepts the exact current triple under the resumed `p`, with no revival of the old import. This is consistent with §19.2/§19.7. |
| **N6** notation | **Closed** | `k` is the subject's effect position; `p_c` is only the unit's approval position. |

## New or remaining blockers

None.

## Notes

- **RN1 — the mixed-origin guard's coverage set may over-refuse. Apply at closeout.** R3 checks "every retained unit
  whose content s covers ..., including s itself, covered descendants". A nested **effective subject** `A` inside `s`'s
  declared scope keeps its own mode and does not leave `NATIVE` when `s` rolls back. If "covered descendants" is read
  to include `A`, then `s`'s otherwise permitted rollback is refused whenever `A` is ex-`UNGOVERNED`. T6 builds exactly
  that state before `A`'s demotion. Such a refusal would narrow SD-228's settled positive rather than defer C1. Fix:
  define the set as the units whose effective subject at `k-1` is `s` (`s`, its parts, and former subjects demoted into
  it), excluding nested effective subjects. Add a T6 positive control: `P` rolls back while ex-`UNGOVERNED` `A` is still
  a nested subject, and `A` stays `NATIVE`. This fails closed, so it is not a blocker.
- **RN2 — 7b-iv must take up the repaired obligations.** The report states that the parallel 7b-iv run starts from
  `f4c90405`. 7b-iv must consume blob `5ce0ab73`: the T15 witness, C1/C2 interims in its examples, and the freeze. It
  must not conform to the unrepaired reading. This is within B9-G16/G17, so no new 7b-iv scope is created, but it is a
  hand-off the coordinator must carry.
- **RN3 — the native-exit asymmetry should be in L10's list.** A native exit with no record gets
  `STRUCT_MODE_MIXED` (merit, `X` ends). A recorded approval that is ineligible (loss or compromise) gets
  `ENACTMENT_MISSING` (non-merit, possibly a permanent wait). This follows GL and L8k, and T14/T15 test both sides. The
  build must tell "no record" from "ineligible record". Today `move_approval_code` returns `ENACTMENT_MISSING` for
  both. R11's disclosure list should name this asymmetry explicitly.

I found no new defect elsewhere in the diff. Specifically:
- R2's observation that SD-111 makes the S/T holder contrast unrealizable is correct.
- Unit approval controls are now taken from 7b-ii Repair 1 R7 / L8k `_current_approval`. That 7b-ii reading is the
  other reviewer's to judge. Its use here is coherent: the subject path has no pending interval, and later controls do
  not undo an enacted rollback.
- The `integration_due` extension for an emitted `ENACTMENT_ROLLBACK` is within slice 2's files.
- No 7b-iv work is absorbed.

## GR29/6b freeze observation (for the gate-lift owner)

**Agree.** At `de7ed2e0`, the lifecycle subject `MODE_TRANSITION` path (`admission/engine.py:1050-1056`) applies only
`subject_mode_problems` (`mode_moves.py:264-290`) and `subject_release_problems` (`legacy_release.py:247`). Neither
contains any challenge-freeze term (`status1`, `FROZEN`, `FREEZE_*`: zero hits, logged). So a frozen subject's
`LEGACY` ↔ `UNGOVERNED` transition is admitted, against Manual §19.4's "every signature change is frozen" and §1.6's
mode component. I found no accepted exemption either, though my search was bounded to the same passages. Owner: GL
(GR29/6b, L8k's subject-transition detailing), through the repair pattern with a negative test, or a recorded owner
reading that exempts lifecycle mode records. It is correctly kept out of this repair.

## Executed evidence

- `review-7b-iii/recheck-a7baebe9-greps.log` (load 8.49): candidate identities; `FREEZE_SOURCE` in `REASONS`; the
  `FROZEN` set and structural `FREEZE_SOURCE` uses; zero freeze terms in both GR29 subject predicates; the
  engine.py:1050-1056 excerpt.
- Reused: my `probe-form-order.log` (model `record_form` orders), which still applies because the model is unchanged.
- Not re-run: Codex's `repair-ii-iii-1/` probes and tests.

## Not examined

- The 7b-ii repair `9df9de1c` as such.
- 7b-iv's parallel run.
- The full re-cutover witness.
- Whether demotion preserves the enclosing subject's signature in code (T6 now asks the build to query it).
- The repair report's 7b-ii sections.
- No production code, build, regression or real ledger.

## Verdict

**PASS.** B1-B3 and N1-N6 are closed at their owners. C-7b-iii-1 and C-7b-iii-2 are correctly posed, with fail-closed
interims. RN1 should be applied at closeout; RN2 and RN3 are hand-off and disclosure items. Stakeholder answers to
C1/C2 and the build remain owed.

## Required answers

- **Material findings:** RN1-RN3 above, and agreement with the GR29/6b freeze finding for the gate-lift owner. No
  scientific finding. No agents or tools were launched beyond read-only greps.
- **Realized results / gate evidence:** none produced, run or reviewed, and no gate evidence was prepared. Null
  envelope: I examined the repaired draft, its diff, the repair report's 7b-iii parts and the cited code at
  `de7ed2e0`. I did not examine assembled behaviour, any proposed test row, real ledgers, G4 or the 7b-ii repair.
  Materiality: whether a gap could change rollback permission, authority, tenure or F1.
- **Variants:** none evaluated. One read-only grep script was run once, with no selection, data or held-out reuse.
  Lineage: this recheck follows my earlier check of `f4c90405`; nothing was delegated.
