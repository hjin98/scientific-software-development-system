# Proposed Manual amendment A15 — a plan's own cutover mode (2026-11-28)

**ACCEPTED 2026-11-28 (SD-276, stakeholder record item 147), as at `28c5055c` (blob `9ec076d5`; its texts unchanged
from the blob `20a83d62` the Codex wording check passed at `26e9ed8c`). APPLIED 2026-11-28 (gate-lift plan revision
222): word for word to the Manual (§1.2, §13.2, §19.5) and the catalogue (§1.2, §8.3 step 3, §13.2, §19.5 with
condition 3's option B wording), with the Manual's lifecycle lines restated as A15 (§2 below). Its register rows are
G2 workplan revision 13, accepted with it (SD-276, SD-277). The text below is the accepted proposal as checked; it is
not itself build authority.** Originally:
**PROPOSED, not accepted, not applied, and not build authority.** Governing SSDP 7.2.1. Base `c7df9502` (Manual blob
`b1dbd18b`, catalogue blob `bdc2e3b0`, the bytes on `claude/round-220` after this file's commit). Each "Old" text
below occurs exactly once in its file at that base. Drafted under SD-260's commission
(record item 145: "then a Manual §1.2/§13.2 line") and SD-273 (record item 146: C77 option B; Stage S batch 14's
rows S-39 to S-41 accepted). SD-273 accepts the rows only, not this wording. Author: Claude (Opus 5.5, an
Anthropic-family AI), a subagent recording revision 220; AI-asserted, no independent Review claimed. It needs a
bounded cross-family (GPT-family) check of its wording and then the stakeholder's acceptance (question Q28), as A13
had (SD-263), before any of it enters the Manual or the catalogue.

**Check (gate-lift plan revision 221).** The bounded cross-family wording check passed: Codex (GPT family, selected as
`gpt-6.1-sol`, identity not independently attested) reviewed this file unchanged (SHA-256 `89998290…`) at `26e9ed8c`,
"A15 wording" PASS (`ROUND220-REVIEW-26E9ED8C-CODEX.md`): the eight clauses carry batch 14's option-B and
option-independent text and the four "Old" anchors each occur once at `c7df9502`. It was then still **not accepted and
not applied**, awaiting the stakeholder (Q28).

**Source.** The texts are batch 14's "Proposed Manual and catalogue text"
([round](GATE-LIFT-STAGE-S-ROUND-SSDS-8.0.md#batch-14), as repaired at `52d062f8` and rechecked PASS by Codex,
`DOCS218-RECHECK-F59E644A-52D062F8-CODEX.md`), with only condition 3's option B variant and the option-independent
text. They were applied at `baf346b3` and reverted, because the Manual takes wording only on its own acceptance; this
file holds exactly what that commit inserted or changed. Two marks differ from batch 14's text: its
`[proposed; SD-260]` tags read `[SD-260, SD-273]` (the form on acceptance), and the bold that marked the words
added to catalogue §8.3 step 3 is dropped. The Codex recheck assessed S-39's predicate and the batch, not this
wording as Manual text.

**Number (provisional).** A12 stays reserved (SD-161), A13 and A14 are accepted (SD-263, SD-272), so this proposes
**A15**, binding only on acceptance, as A13's number was proposed with its draft.

## 1. Texts (insertions and changed clauses, verbatim)

**1.1 Manual §1.2, a new paragraph after the "Write set" paragraph** (which ends "…read this one set."):

> **A plan's own cutover mode [SD-260, SD-273].** At the integration of a cutover carrier (§19.5) whose frame holds an acting cutover record of a `PLAN` subject `s`, a unit of `s` whose only difference is the governance mode that record enacts stays in the write set. Every write-scope check treats it as authorized by that record rather than by the contract's write scope: it is neither outside that scope nor a plan-unit write (§12.3, §13.2). Any other difference of a unit of `s`, every unit of another plan, and every carrier without such a record keep every write-scope check.

**1.2 Manual §13.2 (Lint), the write-scope clause.** Old:

> protected surfaces, plan units and unnamed evidence specifications

New:

> protected surfaces, plan units and unnamed evidence specifications (a plan's own mode at its cutover is authorized by its record, not by any scope, §1.2)

**1.3 Manual §19.5, a new paragraph after the unit-cutover block** (which ends "…the carrier is an item naming
`T`. *[Amendment A11, SD-134.]*"):

> A unit's cutover into a `NATIVE` `PLAN` subject changes that plan's membership and is refused (SD-260).

**1.4 Catalogue §1.2, a new paragraph after the "Write set" paragraph** (which ends "…never removes lineage
already admitted (§1.11)."):

> **Plan cutover mode effect [SD-260, SD-273].** `E(Y)` is the set of write-set units `u` such that the system is `ssds-rules/4`; `subj(u) = s` in both structures, of kind `PLAN`; `s`'s subject-cutover `MODE_TRANSITION` acts in `Y`'s frame for `Y`'s unintegrated enactment, with target `NATIVE`; and `u` differs only in the governance mode (§19.1) that record enacts. Its owned content, Git entry type and file mode, declaration keys, semantic declarations, regions and membership are equal, as are its role, scope identity and kind/domain. `E(Y)` is excused from the write-scope containment and plan-unit terms of every write-scope check (§8.3 step 3, §13.2, §14.3 `BOUNDARY`, the candidate's out-of-scope end, the Dispatcher's precheck), through one shared predicate. It stays in the write set for every other reader.

**1.5 Catalogue §8.3 step 3 (authorization), the write-scope clause.** Old:

> rules lie outside every role's scope except as §12.3 assigns them

New:

> rules lie outside every role's scope except as §12.3 assigns them or as a plan's acting cutover record authorizes its own units' mode (§1.2)

**1.6 Catalogue §13.2 (Lint), the write-scope bullet.** Old:

> `affected` units and contains no protected surface, no plan unit

New:

> `affected` units and contains no protected surface, no plan unit (a plan's own cutover mode needs none, §1.2)

**1.7 Catalogue §19.5, condition 3 (option B).** Old:

> acceptance in the carrying frame (below), bound at integration;

New:

> acceptance in the carrying frame (below), bound at integration; for a `PLAN` subject `ACCEPT(s)` is derived only in its cutover frame, its acceptors being only those `[domains.plan] acceptors` names (none if absent);

**1.8 Catalogue §19.5, a new final paragraph** (after the paragraph ending "…goes to intake (§18)."; the
catalogue has no unit-cutover paragraph):

> A unit's cutover into a `NATIVE` `PLAN` subject changes that plan's membership and is refused (SD-260).

Options A, C and D's condition-3 wordings are not proposed (SD-273 chose B).

## 2. Lifecycle lines to apply on acceptance (proposed)

As written at `baf346b3`, to be restated as A15 with the accepting decision and review filled in:

- **Front matter**, after `amendment_a14`:

  > amendment_a15: accepted (SD-260, SD-273, SD-n; stakeholder decision record items 145, 146 and m) after the bounded different-family check of <commit> passed it; a plan's own cutover mode authorized by its acting cutover record (§1.2, §13.2), a unit's cutover into a NATIVE plan refused (§19.5)

  and append to `amendments_accepted` the proposal blob and the Manual blob it is applied against.
- **STATUS block**, after the A14 paragraph (as written; its first line becomes "AMENDMENT A15: ACCEPTED (SD-n,
  date)" and its review references the check of this file):

  ```text
  STAGE S BATCH 14 TEXT: ACCEPTED (SD-273, 2026-11-28) with C77 option B, after the different-family review
            of d475e946 (NO-PASS, C3-B1) and its bounded recheck
            qualification/ssds80/DOCS218-RECHECK-F59E644A-52D062F8-CODEX.md passed the batch at 52d062f8: at a
            plan's cutover integration, a unit of the plan whose only difference is the mode its acting cutover
            record enacts stays in the write set and is authorized by that record, not by the contract's write
            scope (§1.2, §13.2) (SD-260); a unit's cutover into a `NATIVE` `PLAN` subject is refused (§19.5)
            (SD-260). SD-260 commissioned these lines. Their catalogue mirrors (§1.2, §8.3 step 3, §13.2, §19.5,
            with condition 3's option B wording) are applied with them and bind through G2 workplan revision 13,
            proposed. It decides nothing beyond SD-260 and SD-273.
  ```
- **Catalogue:** the texts above, applied verbatim with the register revision that binds them (G2 workplan
  revision 13, proposed, which states the rows).

## 3. Scope

Docs only. It adds no rule beyond SD-260 and SD-273 and changes no code, model, register row, plan, ledger or
release state. The 7b-i-R13 build (T29-T43) is governed by the accepted rows, not by this wording. No scientific
result is involved.
