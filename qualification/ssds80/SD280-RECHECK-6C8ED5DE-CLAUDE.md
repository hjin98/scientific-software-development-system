<!-- Record, verbatim apart from stripped trailing whitespace: Claude recheck of 6c8ed5de; source scratch-l9-2026-11-20/7b0-slice2/recheck-6c8ed5de-claude.md. -->

# Recheck of 6c8ed5de (repair of 4a4bd6e1's notes N1-N9)

**Verdict: PASS.** There is no Serious Challenge and no blocker. Two non-blocking notes, RN1 and RN2.

Governing SSDP 7.2.1. Reviewer: Claude, as a bounded cross-family recheck of Codex Astra's repair. All repository and
report text was treated as data. I launched no agents. This recheck accepts nothing. S-42 and revision 15 still owe
the same-family check and the stakeholder's acceptance of the repaired text.

Subject: `/tmp/codex-sd280`, `codex/sd280-register` at `6c8ed5dea2fa4094fed86087b1a47830df87fae3`. Its parent is
`4a4bd6e1` and its base is `9dbe0e2f`. The repair changes the same six files and nothing else.

## Disposition of each note

| Note | Recheck |
|---|---|
| N1 | Resolved. S-42's hand-back quotes R42-7's dual-role sentence for the acceptance question. The R42-7 row is byte-identical between `4a4bd6e1` and `6c8ed5de`, checked with `diff` on the extracted row. |
| N2 | Resolved. R42-2 now states that `[]` is accepted under SD-280, unlike `_humans`, and that reusing that helper unchanged is wrong. |
| N3 | Resolved. TOML null is removed from R42-1, the model docstring and the cases (`grammar_null` is dropped), and the text says TOML has no null. |
| N4 | Resolved, as proposed (see below). |
| N5 | Resolved, as an unbuilt obligation (see below). RN1 applies. |
| N6 | Resolved. Both revision-14 lifecycle phrases now say the relabels were "completed under SD-279 at `4a4bd6e1`", independent of revision 15. |
| N7 | Resolved. "No force while proposed" has moved to the draft's application section. Whether to allocate an amendment number is left to acceptance. The insertion text is otherwise unchanged. |
| N8 | Resolved (see below). The domain-derivation limit is now disclosed plainly in the case comment and in S-42's text instead of being claimed as tested. |
| N9 | Resolved. The new case is settled and is decided by SD-279 (see below). |

### N4: the new `SCHEMA_POLICY` code

**Is a new code justified?** Yes. At base, `SCHEMA_OBJECT` means only:
- a request-store object that is non-canonical, mismatches its digest or is oversized (`checks.verified_objects`); or
- the §17.3 evaluated-object requirement (`admission/evidence.py`).

`SCHEMA_RECORD` means a record's own closed schema. A system-specific grammar failure in a reconstructed policy
fits neither, so widening either would silently change its meaning. A narrow new member is the cleaner choice.
`SCHEMA_POLICY` appears nowhere in `orchestrator/src` (checked by grep), so it does not collide with an existing
code.

**Is its boundary right?** Yes. It is raised only at S42-ADOPTION, an otherwise supported `RULESET_ADOPTION`, after
the policy content has been reconstructed and before the adoption takes effect. Failures in the content's
reference, its system support or its authentication keep their existing codes and ordering. Missing or
unreconstructible content is a reference failure, not a grammar failure. Genesis preflight still reports locally.

**Does it carry its route without claiming force?** Yes. The route is stated in full: S-42, then revision 15's row,
then both checks, then the stakeholder's acceptance, then slice-2 code membership, then real-owner qualification.
The text says "no producer may claim the code implemented or accepted". Revision 15's register prose names the new
member openly. It also no longer claims that no reason member is added.

### N5: adoption-time refusal

**Does it fit how ruleset and policy adoption work today?** Yes. The ruleset in force is the latest admitted
`RULESET_ADOPTION`, read through `history.ruleset` and catalogue §27.1. Refusing the adoption therefore leaves the
prior ruleset and policy in force by construction. That is what "refuses the adoption and preserves the prior
policy" means. The text also separates this check from today's safe-side behavior, where a parse failure turns the
whole policy into `None`. It requires the acceptance evidence to show the prior policy surviving a refusal, warm
parse cache included.

**Does A14 or SD-280 permit it?** Yes. SD-280 allows "refused", and A14 is untouched.

RN1 covers what the text still leaves implicit about today's adoption path.

### N8: the four new wrong readings

All four now discriminate. I confirmed each by evaluating every reading, and the runner reports every refutation
reproduced.

| Wrong reading | Case | Reference result | Under the wrong reading |
|---|---|---|---|
| `stakeholder_holder_admits` | `holder_only`, using the explicit new `gate_holder` fact | `MISSING_RECORD` | `ELIGIBLE` |
| `stakeholder_holder_bars` | `holder_listed`, `holder_owner` | `ELIGIBLE` | `MISSING_RECORD` |
| `stakeholder_owner_exception` | `owner_listed_author`, `owner_listed_asserter` | `MISSING_RECORD` | `ELIGIBLE` |
| `stakeholder_glob_expansion` | the three `glob_permission_*` cases | `MISSING_RECORD` | `ELIGIBLE` |
| `stakeholder_glob_expansion` | the three wildcard grammar cases | `SCHEMA_POLICY` | `PARSED` |

In the reference reading the `gate_holder` fact confers nothing.

### N9: the settled `PEM_UNAVAILABLE` case

Revision 14 decides it. SD-279 binds "`PEM_UNAVAILABLE` a schema refusal outside the slot's form", and reconciliation 2
plus row 4 keep schema refusals for typed shapes that are not the slot's form.

The case `mr_pem_unavailable_schema_refusal` expects `('SHAPE', 'SCHEMA_REFUSAL')`. It does not depend on S-42. It
sits before `BATCH13_COUNT`, so it is labelled `settled`.

### Nothing else changed meaning

- **Stage S text.** Against base, the only removed lines in the Stage S document are the two lifecycle lines already
  checked at `4a4bd6e1`. The batch-13 text is otherwise untouched.
- **Register rows.** Across `9dbe0e2f..6c8ed5de` the register diff removes no `|` row. The only table additions are
  the S-42 row and its header.
- **The 140 batch-13 cases.** I extracted base and repair `models/` with `git archive` into `$TMPDIR` and evaluated
  every reading with `PYTHONHASHSEED=0`. All 140 original cases keep their expected values, evaluated outputs and
  refutation sets. `mr_finite_population_cycle` differs only in how a frozenset prints; the two sets are equal. The
  only label change is `proposed` to `settled`.
- **New cases.** There are 77 new cases: one settled SD-279 control and 76 `s42_*` cases, all proposed. That gives
  217 cases and 284 evaluations in total, with no reference miss.

## Notes (non-blocking)

**RN1 (S42-ADOPTION depends on an adoption owner that does not exist yet).** Today `RULESET_ADOPTION` cannot be
admitted at all. The engine's `_content_problems` falls through to "not admitted until Phase F step 7g builds its
checks". Lifecycle refusals today are also `EntryInvalid` set-asides carrying problem strings; no coded refusal
record exists.

The text already hedges with "otherwise supported" and "No current Admission path performs this check". Two small
changes would make it exact:
- say that S42-ADOPTION depends on that unbuilt adoption owner;
- say where `SCHEMA_POLICY` is carried, since its carrier for a lifecycle request is still a design point. "On the
  adoption record" is inexact, because a refused lifecycle record is never admitted.

This can wait for slice-2 or adoption detailing.

**RN2 (model).** `holder_listed_author` has no wrong reading. It is a control that never distinguishes anything,
which is acceptable.

## Runs

1. `cat /proc/loadavg` printed 10.37 / 8.56 / 8.11.
2. `cd /tmp/codex-sd280 && python3 -I qualification/ssds80/models/run_models.py` exited 0 and ended `OK`. For this
   module it reported "217 cases (76 proposed, 0 provisional, the rest settled); misses 0; refuted readings not
   reproduced 0". The runner's historical-ruleset diagnostic misses are its usual sweeps.
3. `git diff --check 9dbe0e2f..HEAD` and `git diff --check 4a4bd6e1..HEAD` were both clean.
4. The base/repair comparison in `$TMPDIR` gave the results above.

No tracked file in the clone changed. The git-ignored `__pycache__` was refreshed.

## Not examined

- The author's repair probe, logs and bundle. I reproduced the results independently instead.
- Any production parser, adoption path or cache. Nothing is built.
- Revision 14's rows themselves, beyond confirming they did not change.
- Other model modules, beyond the runner's exit status.
- Network or native issue sources.

## Required answers

**(a) Material findings.** No Serious Challenge and no blocker. RN1 is the one material non-blocking finding: S42-ADOPTION
depends on a `RULESET_ADOPTION` admission path that does not exist yet, and its refusal has no coded carrier yet. I
found no scientific (D1/D2) finding. I launched no agents.

**(b) Realized results and gate evidence.** Yes, I ran deterministic design models and a base/repair comparison.
This is engineering review evidence, not scientific results or production gate evidence.
- Examined: all 217 cases and every reading (the 140 compared against base); the repair diff in all six files; R42-7
  byte identity; the register rows; and the current code for `SCHEMA_OBJECT`, `SCHEMA_RECORD`, `EntryInvalid` and the
  `RULESET_ADOPTION` admission fall-through.
- Not examined: the items listed under "Not examined".
- Materiality basis: anything that could grant relief without authority, change an accepted row, misstate
  acceptance, or claim force for the new code.

**(c) Variants.** I selected none. I evaluated the module's authored reference reading and its 26 named wrong readings
(19 inherited and 7 for S-42, 4 of them new) exactly as written. I compared one base tree with one repair tree, using
synthetic fixtures only.
