# Proposed amendment A21 — provisional reliance on a subject with no acceptance (SD-125, SD-302)

**Draft revision 0, not accepted, not applied, no authority to build. BLOCKED as a whole by SERIOUS CHALLENGE
SC-A21-1 (§0) on its §19.5 leg.** Legs 1 (§19.2, `LEGACY(p)`) and 3 (§20.2, `EXTERNAL`) are drafted exactly
(§4). Leg 2 (§19.5, the reconstructed ancestor) is not drafted: its owner must first choose among §0's options.
SD-297 (A19's Q3, accepted as recommended) asks for one complete amendment covering §§19.2, 19.5 and 20.2, so legs
1 and 3 are not offered for acceptance alone. SC-G2 stays open, failing closed (SD-302), until A21 is accepted and
built.

Governing SSDP 7.2.1. Author: Claude (Opus 5.5), Claude-family AI, D3 author. Base `0044ef3c`. **M** =
`orchestrator/docs/ssds-8.0-architecture.md` (blob `1741c8a5`); **C** = `orchestrator/docs/ssds-8.0-mechanism-catalogue.md`
(blob `1ef3aa4b`), both at that base. The A20 (`REREVIEW`) amendment is drafted in parallel; this draft touches no
`REREVIEW` or row 2 text.

## 0. SERIOUS CHALLENGE SC-A21-1: the §19.5 leg cannot read §19.3's status inside S2

**Owner and scope.** The Manual (D3): §5.5/§5.6/§5.8 against §19.3 (A11) as SD-125, SD-134 and A11 §5 compose them.
Only leg 2 is affected.

**Basis.**
- SD-125: the §19.5 leg "needs a 'reconstructed ancestor' predicate". SD-134: "A11 supplies the
  reconstruction-status predicate it needs". A11 proposal §5: SC-G2's amendment "reads §19.3's status for its §19.5
  leg"; only the threshold is left to it.
- M §19.3 (A11): the status is "the minimum over the counting records that stand there and apply to its current
  triple"; across a revision a record applies only through "a path of current, unvetoed `EDITORIAL`,
  `REPRESENTATION` or `MIGRATION` equivalences". Currency is S2. An `EQUIVALENCE`'s basis carries `validity` on
  `gov(u)` (C §4.1 table), so the status reads `valid` of upstream subjects. The code agrees:
  `derivation/reconstruction.py` `_equivalence_paths` keeps an edge only if `support.current(rid) == T`.
- M §5.6: "S2 is monotone on a finite lattice … It therefore has exactly one least fixed point"; cycles are forced
  to `F`, so "a cycle is never presented at `P` or `T`". M §5.8: "S3 holds the non-monotone functions nothing below
  reads".

**Contradiction (concrete).** The status is a minimum over a set that grows with equivalence currency, so it is
antitone in that currency. Take subject `s` with unit `u` governed by `g`; a counting record says `PARTIAL` on
revision `r1` and another says `RECONSTRUCTED` on `r2 = cur(s)`; `q` is an `EDITORIAL` equivalence `r1 → r2` whose
basis has `validity(g)`; the threshold is `RECONSTRUCTED` (the D1-D3 default, M §0.6).
- `valid(g) = T` ⇒ `current(q) = T` ⇒ both records apply ⇒ status `PARTIAL` ⇒ leg 2 off ⇒ reliance on `s` is `F`.
- `g` loses its acceptance ⇒ `current(q) < T` ⇒ only the `r2` record applies ⇒ status `RECONSTRUCTED` ⇒ reliance
  on `s` becomes `P`.

Downstream reliance rises because upstream validity fell. That breaks §5.6's monotonicity. It also fails open under
§5.6's clamp: if `q` lies on a support cycle, forcing it to `F` *raises* the status and presents a dependent at `P`.
Reading the status as §19.3 defines it inside `valid(s)` is therefore not realizable under accepted §5.6/§5.8.

**Second collision (scope).** Any status-based leg also reaches a fenced or overtaken cutover. A cutover needs a
status record on the pre-cutover triple (condition 1), and after the fence the tree returns to those bytes, so the
record names the returned triple again. M §19.5 (A13, SD-252) says such a changed subject "is invalid on the
returned bytes until an ordinary native acceptance"; pinned at `test_phase_g_7biv_fence` lines 62 and 217
("immediate missing-acceptance F"). A status-only leg 2 would make it `P`. Whether a fenced subject is a
"reconstructed ancestor" is decided by no current text.

**Consequence.** Every way to realize leg 2 departs from accepted text in a way only its owner can choose. Until
then E-4 and GR6's reconstructed half stay UNEXECUTED, and SC-G2 stays open.

**Options** (the stakeholder's call; the challenged texts remain the baseline):
- **(A) Exact-triple surrogate.** A standing counting record on the exact current triple with status ≥ the minimum,
  and none there lower. S0/S1 only, so §5.6 holds. But it is not §19.3's status: in the example it says
  `RECONSTRUCTED` where §19.3 says `PARTIAL` (it fails open against A11). It also loses A11's carry across
  meaning-preserving changes.
- **(B) Conservative surrogate (recommended, moderate confidence).** (A), plus every standing counting status record
  of `s`'s current scope whose revision is bridged to the current one by acting, unvetoed (`base > F`) equivalences
  of A11's three classes has status ≥ the minimum. This set contains §19.3's applying set, and the exact-triple
  record makes that set non-empty, so (B) implies §19.3's status ≥ the minimum. It is S0/S1 only, never more
  permissive than A11, and keeps §5.6. Add a tenure clause, "no `ACCEPTANCE` of any outcome admitted for `s` in its
  current tenure", which keeps A13's fenced case at `F` and limits the leg to never-accepted units, as §19.5 says.
  Modes `NATIVE` and `UNGOVERNED` (`LEGACY` is leg 1's); kinds other than `UNCLASSIFIED` and `EXTERNAL`; no standing
  adverse `ACCEPTANCE` on the triple. Cost: one S0/S1 predicate beside A11's status, and two notions that agree only
  one way. A11's "makes nothing valid" sentence (M §19.3) is amended to name this reader.
- **(C) Amend §5.6/§5.8** so S2 reads §19.3's status, with static edges and Admission acyclicity. This keeps "reads
  §19.3's status" literally, but gives up monotonicity and opens the clamp fail-open above. Not recommended.
- **(D) Narrow SD-125's §19.5 twin.** A reconstructed `LEGACY(p)` unit is already covered by leg 1. `NATIVE` and
  `UNGOVERNED` descendants of an unaccepted unit stay `F`, and M/C §19.5's "stay provisional" is reworded to
  "are not valid". This changes SD-125's decision for one leg, and is the cheapest.
- **(E) Two-pass stratification** (read the status from an S2 solve without leg 2). It is well defined but is no
  least fixed point and doubles the solve. Not recommended.

**Discriminating evidence for the check.** The example above as a signed `/4` schema-2 history under each option
(`F` with `valid(g) = T`; under (C) `P` after `g` loses its acceptance); the fenced-carrier history with a cutover
status record (A13's `F` kept under (B) and (D), lost under (A) and (C)); a clamp probe with `q` on a forced
component.

## 1. Purpose and the decision implemented

SC-G2 (Phase G plan §3.6): M §19.2 says "Native work relying on a legacy subject without an imported acceptance is
provisional" (`P`), but M §5.5 and C §5.5 give `F`: empty `⋁` over `ACC(s)` (`support.py` `_valid`: "best is F
without an acceptance"). The same wording recurs in §19.5 and §20.2. SD-125 chose option (b), keeping §19.2: "a
`validity` entry on a `LEGACY(p)` (or `EXTERNAL`, or reconstructed-ancestor) subject with an empty `ACC` is
satisfied at `P`, changing catalogue §5.5's `sat(validity)`" (Q-G15 (b), Phase G plan line 480). SD-302 orders the
amendment drafted now as A21, checked by both families, and brought for acceptance before L10. SD-304 (c): if A21 is
accepted and built before L10, SC-G2's `P` cases are built and executed instead of disposed.

## 2. Readings this draft takes (each confirmed in §7)

- **R-1, empty `ACC`, not "no current acceptance".** SD-125's summary says "no current acceptance". The option it
  adopted says "an empty `ACC`". The literal summary would turn a non-current import into `P`: one withheld after a
  loss boundary, superseded, or made non-current by §20.2's mandatory supersession. That breaks SD-297's accepted Q3
  ("must preserve adverse/loss/quarantine restrictions"). It is also non-monotone: an acceptance forced `F` would
  raise its subject to `P`. The draft follows the option's own words. `ACC(s)`'s membership is S0 (admitted,
  passing, exact triple, tenure or binding, qualified actor), so leg 1's and leg 3's predicate is an S2 constant.
- **R-2, every other factor unchanged.** The fallback stands in only for the missing acceptance. Required judgment
  kinds, the required human gates under A19's mode rule, required evidence, `base`, `ok` and `qual` still bind, as
  A19 effect 1 keeps "every other support factor". So a later current import never lowers a subject below its
  fallback.
- **R-3, system scope.** A21 is in force exactly where A19 is: `ssds-rules/4` with activated schema 2 (code
  `derivation/state.py` `a19`). Frozen `/1`-`/3` (SD-229, SD-267) and unactivated schema-1 `/4` keep `F`; old cores
  and receipts acquire no new meaning.
- **R-4, Admission.** A `P` basis entry is satisfied. M §8.3 step 6's stale test is `F` only
  (`support.py` `stale_entries`, Phase F readings F10/F26). A record relying through `validity` on such a subject is
  admitted with currency `P` instead of refused `STALE_BASIS`. Its obligations discharge only provisionally, where
  policy or an override permits, else stay `OPEN` (M §10.4, §10.5, unchanged).

## 3. Composition with A19 (SD-297, `3e69545c`)

- **Nothing of SD-125 is realized or made moot by A19.** A19 effect 1 changes `valid(s)` for a `LEGACY(p)` subject
  *with* a current import (its gate conjunct is empty). SD-125 concerns an *empty* `ACC`. The cases are disjoint.
  A19 effects 2 and 3 are item-level.
- **A19 is what keeps leg 1 monotone in the import.** Without effect 1, a never-imported `LEGACY` subject would be
  `P` under A21, while an imported one lacking a policy gate would be `F`. With effect 1 and R-2, an import never
  lowers it.
- **A19 text and cells A21 supersedes on its route.** M/C §19.2's two sentences "Catalogue §§5.5 and 10.4 own A19's
  subject and item rules. The missing-acceptance … remains owed as a separate amendment; A19 supplies no such
  fallback." are replaced (§4). A19's acceptance cells "Remove/stale/wrong-scope/old-tenure import: no T or new P
  fallback" and "content remains invalid until import" were A19-local, as its §19.2 sentence says. After A21,
  stale, wrong-scope, old-tenure and missing imports give `P`; a removed (superseded) import still gives `F` (R-1);
  "a gate never substitutes" stays true, since a gate still supplies no validity.
- **A19 effect 2's** "until a current legacy acceptance is imported, the changed content lacks that acceptance for
  validity" holds unchanged: the content lacks it and is `P`, not `T`.

## 4. Exact owner edits (legs 1 and 3; leg 2 reserved)

Append to **C §5.5**, after the paragraph "A19 effect 1 — LEGACY subject validity.":

> **A21 — reliance on a subject with no acceptance [SD-125, SD-302].** In `valid(s)` only, when `ACC(s)` is empty
> and `prov(s)` holds, the disjunction over `ACC(s)` is evaluated as if it had one member `j₀` with
> `current(j₀) = P`. Every conjunct beside `current(j)` (the required judgment kinds, the required human gates under
> A19's mode rule, the required evidence obligations) and every factor outside the disjunction (`base`, `ok`,
> `qual`) is unchanged. `prov(s)` holds when (1) the evaluated state's mode of `s` is `LEGACY(p)` and `s` is not of
> kind `UNCLASSIFIED` (§19.2), or (2) `s` is of kind `EXTERNAL` and its mode is not `UNCLASSIFIED` (§20.2), or (3)
> *[§19.5's reconstructed ancestor: reserved, SC-A21-1]*. A non-empty `ACC(s)` none of whose members is current
> gives `F` as before. So an import withheld after a loss boundary, superseded, under a standing challenge, or made
> non-current by a mandatory supersession of its consultation is never replaced by `P`. `prov` reads only S0 facts
> (mode, kind and `ACC`'s membership), so it is an S2 constant and §5.6's monotonicity holds. `sat(validity)` is
> unchanged in form and reads the amended `valid`. A21 applies only where A19 does (schema-2 `ssds-rules/4`).

In **M §5.5**, after "… whether or not that obligation is still required." append:

> With no acceptance at all on that triple in that tenure, a `LEGACY(p)` or `EXTERNAL` subject whose other terms
> hold is provisional (`P`) instead (catalogue §5.5, A21); an acceptance there that is not current still leaves it
> invalid.

In **M §19.2 and C §19.2**, replace the two sentences beginning "Catalogue §§5.5 and 10.4 own A19's subject and item
rules." with:

> Catalogue §§5.5 and 10.4 own A19's subject and item rules; catalogue §5.5's A21 rule makes that reliance `P`
> (SD-125). An import that is no longer current leaves it `F`.

In **M §20.2 and C §20.2**, replace "Without one, native reliance on the external unit is provisional." with:

> Without one, native reliance on the external unit is provisional (catalogue §5.5, A21); with one that is no
> longer current, as after a mandatory supersession below, it is invalid.

**M §19.5 and C §19.5 first paragraph, M/C §19.3's "makes nothing valid" sentence:** reserved for leg 2 (SC-A21-1).

**Lifecycle lines on acceptance**, in A19's format: a front-matter line `amendment_a21: accepted (SD-…; stakeholder
decision record item …); …` and an `AMENDMENT A21: ACCEPTED (…)` status block naming the checks, SC-G2 answered,
and the catalogue text applied with it.

**Inspectability (within this amendment's proposed scope).** The existing status view already returns "provisional"
for `valid = P` (`derivation/queries.py` `status`). A never-imported `LEGACY` or `EXTERNAL` subject moves there from
"stale", and every dependent record's currency shows `P`. Proposed default: briefs and the inspector name the subject
whose missing acceptance makes a value provisional. This uses the existing provisional labelling (M §10.5); no new
field or format. Retention: nothing new is retained; no destructive boundary changes.

## 5. Populations: before and after

"Before" is today on every system. "After" is on the A21 route (schema-2 `/4`); on `/1`-`/3` and schema-1 `/4`
every row stays as "Before". `R` = required kinds ∧ gates (A19's mode rule) ∧ evidence. Each row assumes every
other term holds unless stated.

| # | Population | Before | After |
|---|---|---|---|
| L1 | `LEGACY`, exact current-tenure import, current | `T` | `T` |
| L2 | `LEGACY`, current import, a required judgment kind missing | `F` | `F` |
| L3 | `LEGACY`, import withheld after a loss boundary | `F` | `F` |
| L4 | `LEGACY`, import superseded or under a standing blocking challenge | `F` | `F` |
| L5 | `LEGACY`, quarantined, or its triple revoked or blocked | `F` | `F` |
| L6 | `LEGACY`, never imported (E-1) | `F` | `P` |
| L7 | `LEGACY`, import names an older revision (GR6; A19 "stale") | `F` | `P` |
| L8 | `LEGACY`, import names another scope, or comes from an ended tenure (after rollback) | `F` | `P` |
| L9 | `LEGACY`, only an unqualified actor's import | `F` | `P` |
| L10 | `LEGACY`, no import, a required judgment kind or evidence missing | `F` | `F` (R-2) |
| L11 | `LEGACY`, no import, blocking challenge on the triple, with a risk override | `F` | `P` |
| L12 | `LEGACY`, no import, an undisposed failing assessment about it | `F` | `P` (capped at `P` anyway) |
| X1 | `EXTERNAL`, import current | `T` | `T` |
| X2 | `EXTERNAL`, no import (E-3) | `F` | `P` |
| X3 | `EXTERNAL`, import whose consultation was mandatorily superseded, or signed by a compromised key | `F` | `F` |
| X4 | `EXTERNAL` in `UNCLASSIFIED` mode; any `UNCLASSIFIED`-kind subject | `F` | `F` |
| R1 | `NATIVE` or `UNGOVERNED` unit, never accepted in tenure, status ≥ minimum on the exact triple (E-4) | `F` | (A) `P`, (B) `P`, (C) `P`, (D) `F` |
| R2 | as R1, status below the minimum or `OPAQUE` | `F` | `F` under every option |
| R3 | as R1, status only carried by an equivalence (no record on the exact triple) | `F` | (A) `F`, (B) `F`, (C) `P` if `current(q) = T`, (D) `F` |
| R4 | exact `RECONSTRUCTED` and an older `PARTIAL` bridged by a current equivalence (§0 example) | `F` | (A) `P`, (B) `F`, (C) `F`, but `P` once `g` loses its acceptance, (D) `F` |
| R5 | fenced changed cutover subject on the returned bytes, status record names them (A13) | `F` | (A) `P`, (B) `F` (tenure clause), (C) `P`, (D) `F` |
| R6 | as R1, standing adverse `ACCEPTANCE` on the triple | `F` | `F` (every option must keep it) |
| N1 | `NATIVE`, accepted, all terms | `T` | `T` |
| N2 | `NATIVE`, no acceptance, no status record | `F` | `F` |
| N3 | `NATIVE`, acceptance not current (superseded, withheld, run-excluded) | `F` | `F` |
| N4 | `NATIVE` consumer acceptance relying on L6 | refused `STALE_BASIS` | admitted, `current = P`; its subject `P` |
| N5 | `NATIVE` consumer acceptance relying on L3 or X3 | refused `STALE_BASIS` | refused `STALE_BASIS` |

## 6. What changes at build (legs 1 and 3; leg 2 adds its own)

**Production.** `derivation/support.py` `_valid`: replace the early `return F` on an empty `ACC` with one `P` term
when `prov` holds and A21 is active (reuse `a19(state)`'s activation). `R` and `qual` are kept, and the static
support graph is unchanged (`prov` is S0). No Admission code changes (R-4). No schema or record changes.

**Pins found by static reading (each `F` → `P` on the A21 route).** The build must confirm them by running each
module named.
- `test_a19_legacy_approvals`:
  - `Subject.test_d1_d4_exact_current_import_makes_the_legacy_subject_valid` l.92: `(F, F)` → `(P, P)`; its
    message "no P fallback" is reversed.
  - `Subject.test_a_native_validity_consumer_reads_the_import` l.121: `REJECT`/`STALE_BASIS` → admitted at `P`.
  - `Subject.test_stale_wrong_scope_or_missing_import_gives_no_validity_and_a_gate_never_substitutes` l.141 and
    l.149 (needs a rename; the "gate never substitutes" half stays).
  - The `Work` helper at l.185.
  - `Reuse` l.224 and l.249.
  - `Across` l.286 (its message changes).
- `test_phase_g_7bii_consumers` l.136 (`'LEGACY', [], F`) and `test_phase_g_7biii_unit` l.856 (`valid('s4')`); both
  comments change.
- `test_phase_g_7biii_unit` T18's docstring ("not declared P (SC-G2)"): docstring only.

**Unchanged by reading:**
- `test_a19_legacy_approvals`: l.385, l.393, l.404, l.410-411, l.518, l.556, l.598, the l.610 parity and l.633.
  They have a non-empty `ACC`, quarantine or a frozen system, or are gate terms.
- `test_gate_lift_l8g` l.547 (superseded import, X3).
- The `/1` characterizations:
  - `test_gate_lift_l9g_group7` `Section19Exclusions.test_sc_g2_today_pins_f` (E-2) and
    `Section19Findings.test_e_2_native_consumer_is_refused_stale_basis` (F-Q13-E2), both on `ssds-rules/1`'s
    `RequestFixture`;
  - `test_phase_g_step8c_ii` `Import` (E-3 on `/1`).

  They stay `F` under R-3. Their docstrings should cite A21's scope rather than "waits on SD-125".
- The NATIVE fence pins in `test_phase_g_7biv_fence`, unless leg 2 takes (A) or (C).

**New cells (to qualify).**
- E-1 on `/4` schema 2: L6 and N4, the status view "provisional", contrasts L3, L4 and N5.
- E-3 on `/4`: X2, X1, X3 (mandatory supersession `F`); an `UNQUALIFIED` re-consultation supersedes nothing (stays
  `T`).
- GR6's L7 on a fixture.
- Frozen-system and schema-1 contrasts.
- Cold and warm replay agree.
- Mutants: each `prov` leg, the empty-versus-non-current distinction, the `UNCLASSIFIED` exclusion, R-2, the
  activation.
- E-4 waits on SC-A21-1.

**Cache.** Derived values change on `/4` histories, so `history.DERIVATION_VERSION` is bumped (A19 took `/31`). The
version pins at `test_gate_core_slice2` l.57, `test_sd264_ordinary_deltas` l.170, `test_a18_binding` l.24,
`test_gate_slice2b_g14_g15` l.51, `test_phase_g_7biv_replay` l.80, `test_phase_g_7biii_replay` l.45 and
`test_gate_lift_l7b` l.368 move. The number is assigned at build in order with the `REREVIEW` build. Old gate cores
keep their recorded version (A19's `g14_g15` precedent).

**Register.** G2 §5.5, §19 and §20 rows ACCEPT those catalogue sections wholesale, so legs 1 and 3 need no new
row (as A19). The S-5 row's last cell ("SC-G2's threshold stays its own amendment's (SD-125)") is reconciled once
leg 2 is decided; options (A) and (B) add a mechanism and owe a row, provisionally **S-46** (S-45 may go to A20).

**Hand-back and plan text.** Hand-back §3 SC-G2, the HB5 entry, S1 and Q13's E-1, E-3 and E-4 rows; Q14 line 218;
Phase G plan GR6 ("today the derived value is `F`").

**Real ledger.** `ssdp-shadow-3` runs on `/1`-`/3` (Q50, N10). Under R-3, GR6 there stays `F` until a `/3`-to-`/4`
transition exists, which has no owner yet (SD-303).

## 7. Open sub-questions, each with a recommendation

1. **SC-A21-1:** which option for leg 2? Recommend (B) with the tenure clause; (D) if the stakeholder prefers the
   cheapest change.
2. **Threshold** (A11 §5 leaves it to this amendment): recommend the policy's cutover minimum per domain (M §0.6,
   `reconstruction_minimum`), one knob shared with condition 1. Alternatives: `PARTIAL`, or `RECONSTRUCTED`
   everywhere.
3. **R-1** (empty `ACC`): confirm. Recommend yes.
4. **R-2** (other factors bind the fallback): confirm. Recommend yes. The alternative, a bare `P`, ignores standing
   adverse required-kind judgments and lets an import lower validity.
5. **R-3** (A21 only where A19 is in force; `/1`-`/3` and the real ledger keep `F` as a known limitation, with
   cutover to `/4` as the remedy, as SD-267 and SD-300 did): recommend yes.
6. **Kinds for leg 1:** every `LEGACY(p)` kind except `UNCLASSIFIED` (`PLAN`, `MANIFEST` and `POLICY` included, since
   §19.2 is unconditional). Recommend yes.
7. **Discharge** of `P` from A21 stays as M §10.4/§10.5 say (provisional only where policy or an override permits).
   Recommend no change.
8. **Inspectability default** (§4): accept the proposed default (no new field). Recommend yes.
9. **Register:** none for legs 1 and 3; S-46 (provisional number) if leg 2 takes (A) or (B). Recommend as stated.

## 8. Not examined

- No code was run: the pins in §6 come from static reading of the modules that use schema-2 `/4` fixtures (20
  modules searched), so pins reached only through helpers or indirect assertions may be missing.
- Not checked:
  - the full catalogue §5.10 reach of an adverse `ACCEPTANCE` on an empty-`ACC` triple;
  - brief and gate-core rendering of an A21 `P`;
  - Dispatcher scheduling;
  - PEM `UNGOVERNED` publications, which never enter `ACC` (`admission/authorize.py`; leg 1 does not reach them,
    since their mode is `UNGOVERNED`);
  - §16.11.
