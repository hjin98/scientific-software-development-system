<!-- Verbatim record, saved by Claude for plan revision 239, from scratch-l9-2026-11-20/A21-REV5B-CHECK-CLAUDE.md (trailing whitespace stripped). -->
# Same-family delta check of A21 draft revision 5b (`8145cf8a`)

**PASS, with notes.** Revision 5b fully repairs Sol's blocker. I found no binary shortcut left in an acting-member
context. The C2-10 `T`/`P`/`F` controls are well-formed.

The R18 fixture route exists, and a schema-2 probe confirms it. However, the draft describes it inaccurately in two
respects (N1). That one sentence should be fixed before the candidate is frozen. It is not a blocker: the cell's own
specification is correct, and its shape assertions would refuse the wrong shape.

There is no SERIOUS CHALLENGE and no new contradiction in the normative text.

Checker: Claude (Opus 5.5), Claude-family AI, independent same-family checker, governing SSDP 7.2.1. This is a
bounded delta check:
- `8145cf8a` was fetched into `/tmp/claude-1000/a21-check4` and diffed against `46bd0ee7` (revision 5a).
- Only the draft changed (+39/-25).
- `git diff --check` is clean.
- The owner blobs are unchanged: Manual `1741c8a5`, catalogue `1ef3aa4b`.

The input was Sol's recheck, `7b0-slice2/CODEX-A20-A21-RECHECK.md`, Part 2.

## Sol's blocker: repaired everywhere

Sol located the defect at four places in 5a (lines 258-263, 365-368, 385-393 and 431-436). Each is now stated as the
full ordinary §5.5 equation, factors outside the join included:
- **§2 R-6:** `T`, `F` with a gate missing, and `P` where an ordinary factor caps it.
- **§3:** the value is `F`, `P` or `T`, and X9 uses `current(old) = F`.
- **The catalogue paragraph:** "the full equation above, unchanged … the value is whatever the other members and
  factors give".
- **The M §5.5, M/C §19.2 and M/C §20.2 summaries:** "supports nothing; validity then follows the ordinary rule".

Elsewhere:
- **R10:** now `T`, `P` or `F`.
- **S-46:** "the full ordinary §5.5 equation".
- **The row note:** "the ordinary equation gives the value".

**Grep sweep.** I searched the whole draft for "else `F`", "invalid unless", "gives `F`", "not valid", "join gives",
"ordinary join", "ordinary validity", "stays `F`" and "is invalid", then for "join" and "supports nothing". No hit
leaves a binary shortcut in an acting-member context:
- line 60 is the revision-4 change note (history);
- line 307 is X9, where the join does give `T`;
- line 314 is the required-kind conjunct in `j₀`'s term;
- line 572 says the production join is unchanged;
- the remaining "gives `F`" and "stays `F`" hits are leg-2 cells and rows where no member acts, or (d)/(c) cases.

The §19.5 summaries' "otherwise are not valid" (lines 424 and 439) sit in the "meanwhile", not-yet-accepted context.
There, with no acting member and no reconstructed ancestor, the value is `F`. They are outside Sol's locators; see N3
for an optional tightening.

## C2-10 controls: well-formed

- **The `P` control.** It uses a required gate whose only eligible decision is `QUALIFIED`.
  - `Support.gterm` (support.py l.553-560) returns `min(current, P)` for a `QUALIFIED` decision.
  - `test_support.py` `GateTerm` asserts `P` for an ordinary acceptance with a `QUALIFIED` decision (l.226-227).
  - A21's term-(3) gate exception touches only `j₀`'s term, so the acting member's gates still bind. The control
    therefore yields an ordinary `P` with `j₀` absent, distinct from the fallback's `P`.
- **The `T` and `F` controls.** `T` is the natural carrier configuration. `F` is a missing gate, labelled as checking
  the equation only, not (c).
- **Isolating (c).** This stays in the enacted state, using R9's older-triple shape.

On `/4`, eligibility requires the domain's `gate_holders` (S-34/SD-259), so the gated fixture must designate a holder
(N2).

## R18 fixture route: exists, but cited inaccurately (N1)

`test_a18_edges.py` `Tenure` (l.78-99) does compose `SchemaTwo` (`_gate_decisions.py` l.87) with `Recut`, calls
`activate()`, and sets `entry_policy=None`. So a schema-2 `Recut` composition exists. Two parts of the draft's
description do not fit R18:
- **The acceptance kind.** Its "pre-cutover admitted acceptance" is `f.acceptance('s1', legacy=True)`, which is a
  `LEGACY_ACCEPTANCE` import (`test_gate_lift_l8i_integration.py` l.139-142). Term (3)(c) reads `ACCEPTANCE` records
  only, so that record cannot give R18's divergence.
- **The use of `first()`.** It also admits the carrier's own frame acceptance `j1` and integrates. R18 needs the cutover
  frame with "no acceptance of that enactment", that is, after `proposal()`, `prepare()` and `cutover(...)` and before
  `j1`. That can be done with those steps, or with `first()` and evaluation at the earlier prefix.

**Probe on schema 2.** On the `Tenure` composition I admitted `f.acceptance('s1')` (an `ADMITTED` passing
`ACCEPTANCE`, record schema 2), then ran `proposal()`, `prepare()` and `cutover(cutover_record())`. Results:
- **Admitted state:** `a19` true, mode `LEGACY 7.2.1`, acceptance at position 5.
- **Cutover frame:** mode `NATIVE`, `prospective_tenure` true, `State.tenure` returns 0, the acceptance acts,
  `counts_for_tenure` is false, and `ACC` is `[]`.

So R18's predicate holds on activated schema 2 through the real owners.

**Minimal repair (N1).** Reword the pointer as: "`test_a18_edges.py` `Tenure`'s `SchemaTwo`+`Recut` composition, with
`acceptance('s1')` (an `ACCEPTANCE`, not `Tenure`'s `legacy=True` import) admitted before `proposal()`, `prepare()`
and the cutover record, evaluated in that cutover frame before any acceptance of its enactment."

## Notes

- **N1.** The R18 route description, as above. Fix it before freezing.
- **N2.** The C2-10 `P` control on `/4` needs the domain policy to designate `gate_holders`; otherwise
  `eligible_gate_decisions` is empty and the term is `F` (S-34/SD-259). The cell should assert that the eligible set
  holds exactly the `QUALIFIED` decision and that every other factor is `T`.
- **N3 (optional wording).**
  - *M §5.5's new sentence.* "An acceptance in `ACC(s)` that acts disables this fallback even when it is not current;
    validity then follows the ordinary rule above, in which that acceptance supports nothing." The antecedent of
    "that acceptance" can be read as any acting acceptance, including a current one. Suggest "in which a non-current
    one supports nothing". The §19.2 and §20.2 sentences name the non-current import and are fine.
  - *M/C §19.5.* "Provisional while it is a reconstructed ancestor, and otherwise … not valid" leaves the other terms
    to the catalogue. Consider "(the catalogue's ordinary rule otherwise)".

## What I ran

- `git fetch` and `checkout` of `8145cf8a`, and `git diff`/`--check` against `46bd0ee7`.
- A grep sweep of the whole draft.
- Static reads of `Support.gterm` and `eligible_gate_decisions`, `test_support.py` `GateTerm`, `test_a18_edges.py`
  `Tenure`, `_gate_decisions.SchemaTwo`, and the `acceptance(...)` helper in `test_gate_lift_l8i_integration.py`.
- Sol's recheck, Part 2.
- One throwaway probe, the R18 route on schema 2 (see above): one unittest process, run from `orchestrator/` with
  `PYTHONPATH=src`. It passed and has been deleted.

Nothing was committed, `~/.ssds` was not touched, and the clone is clean at `8145cf8a`.

## What I did not examine

- A21 is not built, and no mutants were run.
- (a) and (b) inside the cutover frame; the probe recorded no status proposal before the frame.
- The `P` control's admissibility on `/4` with gate holders.
- Anything outside the 5a → 5b delta beyond my earlier checks.
- A20 and S-45.

## Required answers

1. **Material findings.** Sol's blocker is repaired everywhere it occurred, and the C2-10 controls are well-formed.
   The R18 route exists: the probe showed the prospective-filter/admitted-ordinal divergence on activated schema 2
   with an `ACCEPTANCE`. The draft's pointer misstates the acceptance kind and the use of `first()` (N1). N2 and N3 are
   minor. No agents were launched.
2. **Realized results and gate evidence.** One synthetic owner-level probe result (the R18 route on schema 2), used as
   D3 check evidence only. It is not gate evidence and was not committed.
   - *Null envelope, examined:* the `SchemaTwo`+`Recut` composition with an admitted `ACCEPTANCE`, a proposal, a
     carrier and a cutover record, read in the cutover frame with the pre-A21 code.
   - *Not examined:* (a) and (b) there, the gated `P` control, signed A21 builds, and mutants.

   No D1 or D2 claim and no scientific gate was evaluated.
3. **Variants.**
   - One candidate (`8145cf8a`) against its predecessor (`46bd0ee7`).
   - One probe configuration, chosen deliberately: an `ACCEPTANCE` instead of `Tenure`'s import, and the frame before
     `j1`. It was chosen to test R18's stated predicate, with no rerun and no fix.
   - Lineage: `539bb5cb` → `f30e2381` → `ceb291e5` → `46bd0ee7` → `8145cf8a`.
