# Proposed amendment A21 — provisional reliance on a subject with no acting acceptance (SD-125, SD-302)

**Draft revision 1, not accepted, not applied, no authority to build. BLOCKED as a whole by SERIOUS CHALLENGE
SC-A21-1 (§0) on its §19.5 leg.** Legs 1 (§19.2, `LEGACY(p)`) and 3 (§20.2, `EXTERNAL`) are drafted exactly
(§4). Leg 2 (§19.5, the reconstructed ancestor) is not drafted: the stakeholder is choosing among §0's options.
SD-297 (A19's Q3, accepted as recommended) asks for one complete amendment covering §§19.2, 19.5 and 20.2, so legs
1 and 3 are not offered for acceptance alone. SC-G2 stays open, failing closed (SD-302), until A21 is accepted and
built.

**Revision 1 change note (answers the same-family check of revision 0 at `e13c84ba`,
`scratch-l9-2026-11-20/A21-CHECK-CLAUDE.md`).** The check sustained SC-A21-1 and reproduced it (probes P1 and P3).
It found legs 1 and 3 NO-PASS on B1-B3.
- **B1:** the fallback now keys on "no member of `ACC(s)` acts in the evaluated state", not on an empty `ACC(s)`.
  `ACC` keeps pending and abandoned frame imports.
- **B2:** leg 3 now excludes an `EXTERNAL` subject on which an adverse consultation of its current triple acts
  unsuperseded (row X5).
- **B3:** the Manual §5.5 sentence now keys on `ACC(s)`, as the catalogue does.
- **§0, the status's direction:** it is non-monotone, not only antitone, so option (C) inherits both directions.
- **§0, option (B):** its tenure clause uses `ACC`'s own tenure term, with P3's evidence.
- **§0, new option B-flat:** added.
- **§0, option (D):** reworded.
- **Notes N1-N5:**
  - N1: R-1's monotonicity argument is corrected; R-1 stays on its text and Q3 grounds.
  - N2: `prov`'s inputs are stated with `bind(j)`.
  - N3: the `EQUIVALENCE` basis row is cited from C §4.3.
  - N4: §5 states that rollback and loss differ by design.
  - N5: §0 adds the carry-only discriminator.
- **§6:** the pin list is marked sample-verified by the check's mutant run.

Governing SSDP 7.2.1. Author: Claude (Opus 5.5), Claude-family AI, D3 author. Base `0044ef3c`. **M** =
`orchestrator/docs/ssds-8.0-architecture.md` (blob `1741c8a5`); **C** = `orchestrator/docs/ssds-8.0-mechanism-catalogue.md`
(blob `1ef3aa4b`), both at that base. The A20 (`REREVIEW`) amendment is drafted in parallel; this draft touches no
`REREVIEW` or row 2 text.

## 0. SERIOUS CHALLENGE SC-A21-1: the §19.5 leg cannot read §19.3's status inside S2

**Owner and scope.** The Manual (D3): §5.5/§5.6/§5.8 against §19.3 (A11) as SD-125, SD-134 and A11 §5 compose them.
Only leg 2 is affected. No accepted text states the conflict alone; it arises from composing the directives below.
The same-family check sustained it (A21-CHECK-CLAUDE §1).

**Basis.**
- SD-125: the §19.5 leg "needs a 'reconstructed ancestor' predicate". SD-134: "A11 supplies the
  reconstruction-status predicate it needs". A11 proposal §5: SC-G2's amendment "reads §19.3's status for its §19.5
  leg"; only the threshold is left to it.
- M §19.3 (A11): the status is "the minimum over the counting records that stand there and apply to its current
  triple"; across a revision a record applies only through "a path of current, unvetoed `EDITORIAL`,
  `REPRESENTATION` or `MIGRATION` equivalences". Currency is S2.
- An `EQUIVALENCE`'s mechanical minimum carries `validity` on `gov(u)` (C §4.3 table), so the status reads `valid`
  of upstream subjects. The code agrees: `derivation/reconstruction.py` `_equivalence_paths` keeps an edge only if
  `support.current(rid) == T`.
- M §5.6: "S2 is monotone on a finite lattice … It therefore has exactly one least fixed point"; cycles are forced
  to `F`, so "a cycle is never presented at `P` or `T`". M §5.8: "S3 holds the non-monotone functions nothing below
  reads".

**Contradiction (concrete).** The status is a minimum over a set that grows with equivalence currency, and it is
`OPAQUE` for the empty set. It is therefore **non-monotone** in that currency.
- With a record on the exact current triple, the set is never empty, and the status is antitone: it falls as
  currency rises.
- With carried records only, it rises as currency rises, from the empty set to a non-empty one.

Both directions break §5.6 if S2 reads the status.

- **Antitone case (check probe P1a).** Take subject `s` with unit `u` governed by `g`. A counting record says
  `PARTIAL` on revision `r1` and another says `RECONSTRUCTED` on `r2 = cur(s)`. `q` is an `EDITORIAL` equivalence
  `r1 → r2` whose basis has `validity(g)`. The threshold is `RECONSTRUCTED` (the D1-D3 default, M §0.6).
  - `valid(g) = T` ⇒ `current(q) = T` ⇒ both records apply ⇒ status `PARTIAL` ⇒ reliance on `s` is `F`.
  - `g` loses its acceptance ⇒ `current(q) < T` ⇒ only `r2`'s record applies ⇒ status `RECONSTRUCTED` ⇒ reliance
    becomes `P`.
- **Monotone, carry-only case (check probe P1b).** Without the `r2` record, the status is `PARTIAL` with
  `valid(g) = T` and `OPAQUE` once `g` fails.

The antitone case also fails open under §5.6's clamp: if `q` lies on a support cycle, forcing it to `F` *raises* the
status and presents a dependent at `P` (argued, not probed). Reading the status as §19.3 defines it inside
`valid(s)` is not realizable under accepted §5.6/§5.8. It also explains why every S0/S1 surrogate below requires a
record on the exact current triple.

**Second collision (scope; check probe P3).** A status-only leg 2 reaches a fenced or overtaken cutover. In
`test_phase_g_7biv_fence` T9's fenced state:
- `s1` is `NATIVE` in tenure 10 and back on the returned bytes `r0`;
- `ACC = []` and `valid = F`;
- yet `reconstruction_status(s1) = RECONSTRUCTED`, because the cutover's condition-1 record names `r0`.

M §19.5 (A13, SD-252) says such a subject "is invalid on the returned bytes until an ordinary native acceptance"
(pinned at l.62 and l.217). A status-only leg 2 would make it `P`.

**Consequence.** Every way to realize leg 2 departs from accepted text in a way only its owner can choose. Until
then E-4 and GR6's reconstructed half stay UNEXECUTED, and SC-G2 stays open.

**Options** (the stakeholder's call; the challenged texts remain the baseline):
- **(A) Exact-triple surrogate.** A standing counting record on the exact current triple with status ≥ the minimum,
  and none there lower. S0/S1 only, so §5.6 holds. But it is not §19.3's status: in P1a it says `RECONSTRUCTED`
  where §19.3 says `PARTIAL` (it fails open against A11). It also turns P3's fenced subject `P`.
- **(B) Conservative surrogate (recommended, moderate confidence).** (A), plus two conditions:
  - every standing counting status record of `s`'s current scope whose revision is bridged to the current one by
    acting, unvetoed (`base > F`) equivalences of A11's three classes has status ≥ the minimum;
  - a tenure clause, worded with `ACC`'s own tenure term: no `ACCEPTANCE` of any outcome, on any triple of `s`,
    admitted at or after `τ(s)` or bound to it (§7.6).

  The bridged set copies §19.3's S0 applicability exactly:
  - same scope;
  - for every unit whose revision differs, an undirected per-unit path;
  - the code's endpoint-resolution and recorded-before conditions;
  - a record "stands" when neither its own author has superseded it nor an upheld challenge has disposed of it.

  Why it holds:
  - Soundness: `current(q) = T` implies `base(q) = T`, so §19.3's applying set is contained in (B)'s. The
    exact-triple record makes §19.3's set non-empty, so (B) implies §19.3's status ≥ the minimum.
  - §5.6: (B) reads only S0/S1 facts, so it keeps monotonicity.
  - Tenure clause: it must see the carrier's bound prospective acceptance. In P3 that acceptance was admitted at
    position 8 and counts for tenure 10 only through `bind(j) = τ(s)`; revision 0's wording, "admitted in its current
    tenure", missed it. The clause keeps A13's fenced case at `F`. It also stops a qualified human from lifting an
    unreviewed edit of a `NATIVE` subject accepted earlier in its tenure from `F` to `P` by recording a fresh status.
    That protects M §5.5's early-cutoff doctrine, so the leg reaches only never-accepted units, as §19.5 says.

  Further terms:
  - modes `NATIVE` and `UNGOVERNED` (`LEGACY` is leg 1's);
  - kinds other than `UNCLASSIFIED` and `EXTERNAL`;
  - no standing adverse `ACCEPTANCE` on the triple.

  Costs:
  - one S0/S1 predicate beside A11's status, and two notions that agree only one way;
  - an accepted fail-closed overreach: a bridged older, lower record whose equivalence is acting but not current
    still blocks, until its author supersedes it or a challenge is upheld.

  A11's "makes nothing valid" sentence (M §19.3) is amended to name this reader.
- **(B-flat) Flat conservative surrogate.** As (B), but every standing counting status record of `s`'s current
  scope, on any revision and whether bridged or not, must be ≥ the minimum. The exact-triple record and the tenure
  clause are kept.
  - It has no equivalence walk in the S2 predicate.
  - It still implies §19.3's status ≥ the minimum, is S0/S1 only, and is never more permissive than A11.
  - Cost: a stale lower record on a meaning-changed revision blocks until its author supersedes it.

  It trades precision for less mechanism; choose it or (B).
- **(C) Amend §5.6/§5.8** so S2 reads §19.3's status, with static edges and Admission acyclicity. This keeps "reads
  §19.3's status" literally, but gives up monotonicity in both directions above and opens the clamp fail-open. A
  lagged read (the status at `n-1`) keeps a fixed point but not the substance: downstream still rises after upstream
  falls. Not recommended.
- **(D) Narrow SD-125's §19.5 twin.** Reliance *on* an unaccepted `NATIVE` or `UNGOVERNED` unit stays `F`, whatever
  the consumer's mode. A reconstructed `LEGACY(p)` unit is covered by leg 1 anyway. M/C §19.5's "stay provisional"
  is reworded to "are not valid".
  - This is SD-125's option (a) applied to this leg alone. It reverses part of SD-125 ("the same for its §19.5 and
    §20.2 twins"), so only the stakeholder can choose it.
  - It is the cheapest option.
- **(E) Two-pass stratification** (read the status from an S2 solve without leg 2). It is well defined but is no
  least fixed point and doubles the solve. Not recommended.

**Discriminating evidence for the check.** Each as a signed `/4` schema-2 history under each option:
- P1a's antitone pair: `F` with `valid(g) = T`; under (C), `P` after `g` loses its acceptance.
- P1b's carry-only pair: the monotone direction, which only (C) reads.
- P3's fenced-carrier history with the cutover's status record and the carrier's bound prospective acceptance: A13's
  `F` is kept under (B), B-flat and (D), and lost under (A) and (C).
- A clamp probe with `q` on a forced component.

## 1. Purpose and the decision implemented

SC-G2 (Phase G plan §3.6): M §19.2 says "Native work relying on a legacy subject without an imported acceptance is
provisional" (`P`), but M §5.5 and C §5.5 give `F`: empty `⋁` over `ACC(s)` (`support.py` `_valid`: "best is F
without an acceptance"). The same wording recurs in §19.5 and §20.2. SD-125 chose option (b), keeping §19.2: "a
`validity` entry on a `LEGACY(p)` (or `EXTERNAL`, or reconstructed-ancestor) subject with an empty `ACC` is
satisfied at `P`, changing catalogue §5.5's `sat(validity)`" (Q-G15 (b), Phase G plan line 480). SD-302 orders the
amendment drafted now as A21, checked by both families, and brought for acceptance before L10. SD-304 (c): if A21 is
accepted and built before L10, SC-G2's `P` cases are built and executed instead of disposed.

## 2. Readings this draft takes (each confirmed in §7)

- **R-1, no acting member of `ACC`, not "no current acceptance".**
  - *Text.* SD-125's summary says "no current acceptance". The option it adopted says "an empty `ACC`". The draft
    follows the option's own words, in their acting form.
  - *Why not the literal summary.* It would turn a non-current import into `P`: one withheld after a loss boundary,
    superseded, under a standing challenge, or made non-current by §20.2's mandatory supersession. SD-297's accepted
    Q3 forbids that ("must preserve adverse/loss/quarantine restrictions"). That reading would be monotone
    (`max(⋁_j(current(j) ∧ R), P ∧ R)`), so the ground for rejecting it is fidelity to the option text and Q3, not
    §5.6. Revision 0 argued otherwise; the check's note N1 corrected it.
  - *Why "acting" (B1).* `ACC(s)` holds every admitted passing acceptance of the mode on the exact triple in tenure,
    acting or not, so a pending or abandoned frame import is a member with `base = F` in the admitted state (check
    probe P2). Keying on an empty `ACC` would let a candidate's mere proposal of an import switch the fallback off,
    and an abandoned one keep it off for the tenure. That contradicts M §5.2 ("a record of an enactment that never
    integrates never acts in an admitted state") and §5.5's gate-term principle that no pending or abandoned
    candidate moves the admitted state. So the fallback reads "no member of `ACC(s)` acts in the evaluated state".
    `acts` is S0 (§5.2). In a frame where the import acts, the import itself decides.
  - *Not verified.* That a frame `LEGACY_ACCEPTANCE` or `EXTERNAL_ACCEPTANCE` on an unchanged triple is admissible on
    signed `/4`. Admission accepts frame forms of both kinds (`authorize._acceptance_target(record, _in_frame(...))`),
    but P2 used synthetic facts.
- **R-2, every other factor unchanged.** The fallback stands in only for the missing acceptance. Required judgment
  kinds, the required human gates under A19's mode rule, required evidence, `base`, `ok` and `qual` still bind, as
  A19 effect 1 keeps "every other support factor". So a later acting import never lowers a subject below its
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
  *with* a current import (its gate conjunct is empty). SD-125 concerns a subject with none. The cases are disjoint.
  A19 effects 2 and 3 are item-level.
- **A19 is what keeps leg 1 monotone in the import.** Without effect 1, a never-imported `LEGACY` subject would be
  `P` under A21, while an imported one lacking a policy gate would be `F`. With effect 1 and R-2, an acting import
  never lowers it.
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

> **A21 — reliance on a subject with no acting acceptance [SD-125, SD-302].** In `valid(s)` only, when no member of
> `ACC(s)` acts in the evaluated state (§5.2) and `prov(s)` holds, the disjunction over `ACC(s)` is evaluated as if
> it had one more member `j₀` with `current(j₀) = P`. Every conjunct beside `current(j)` (the required judgment
> kinds, the required human gates under A19's mode rule, the required evidence obligations) and every factor
> outside the disjunction (`base`, `ok`, `qual`) is unchanged. `prov(s)` holds when one of these holds:
> 1. the evaluated state's mode of `s` is `LEGACY(p)` and `s` is not of kind `UNCLASSIFIED` (§19.2);
> 2. `s` is of kind `EXTERNAL`, its mode is not `UNCLASSIFIED`, and no `EXTERNAL_CONSULTATION` of its current triple
>    with an adverse outcome (`NOT_ACCEPTED`, whatever its reason, `FORK`, `ROLLBACK` or `RETIRED`) acts unsuperseded
>    in the evaluated state (§20.2);
> 3. *[§19.5's reconstructed ancestor: reserved, SC-A21-1]*.
>
> When some member of `ACC(s)` acts, `j₀` is absent and the value is as before. So an acting import that is not
> current gives `F` and is never replaced by `P`: one withheld after a loss boundary, under a standing challenge, or
> made non-current by a mandatory supersession of its consultation. So does a superseded import: it still acts,
> and supersession makes its `base` `F`.
>
> `prov` and the acting test read only constants of the solve: S0 and S1 facts (mode, kind, `ACC`'s membership,
> `acts`, the consultations' outcomes, acting and supersession), together with `bind(j)`, which reads an earlier
> integration's derivation. So they are S2 constants and §5.6's monotonicity holds. `sat(validity)` is unchanged in
> form and reads the amended `valid`. A21 applies only where A19 does (schema-2 `ssds-rules/4`).

In **M §5.5**, after "… whether or not that obligation is still required." append:

> Where catalogue §5.5's A21 rule is in force, a `LEGACY(p)` or `EXTERNAL` subject none of whose acceptances in
> `ACC(s)` acts, and whose other terms hold, is provisional (`P`) instead, unless, for an `EXTERNAL` subject, an
> adverse consultation of its current triple acts unsuperseded. An acceptance in `ACC(s)` that acts but is not
> current still leaves it invalid.

In **M §19.2 and C §19.2**, replace the two sentences beginning "Catalogue §§5.5 and 10.4 own A19's subject and item
rules." with:

> Catalogue §§5.5 and 10.4 own A19's subject and item rules; catalogue §5.5's A21 rule makes that reliance `P`
> (SD-125). An acting import that is no longer current leaves it `F`.

In **M §20.2 and C §20.2**, replace "Without one, native reliance on the external unit is provisional." with:

> Without one, native reliance on the external unit is provisional (catalogue §5.5, A21), unless a consultation of
> its current triple with an adverse outcome acts unsuperseded. With an import that is no longer current, as after
> a mandatory supersession below, it is invalid.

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
| L1 | `LEGACY`, exact current-tenure import, acting and current | `T` | `T` |
| L2 | `LEGACY`, current import, a required judgment kind missing | `F` | `F` |
| L3 | `LEGACY`, import withheld after a loss boundary | `F` | `F` |
| L4 | `LEGACY`, import superseded or under a standing blocking challenge | `F` | `F` |
| L5 | `LEGACY`, quarantined, or its triple revoked or blocked | `F` | `F` |
| L6 | `LEGACY`, never imported (E-1) | `F` | `P` |
| L7 | `LEGACY`, import names an older revision (GR6; A19 "stale") | `F` | `P` |
| L8 | `LEGACY`, import names another scope, or comes from an ended tenure (after rollback) | `F` | `P` |
| L9 | `LEGACY`, only an unqualified actor's import (not in `ACC`) | `F` | `P` |
| L10 | `LEGACY`, no import, a required judgment kind or evidence missing | `F` | `F` (R-2) |
| L11 | `LEGACY`, no import, blocking challenge on the triple, with a risk override | `F` | `P` |
| L12 | `LEGACY`, no import, an undisposed failing assessment about it | `F` | `P` (capped at `P` anyway) |
| L13 | `LEGACY`, only a frame import of a pending enactment (in `ACC`, not acting in the admitted state) | `F` | `P` in the admitted state; in its own frame as L1 |
| L14 | `LEGACY`, only a frame import of an abandoned or replaced enactment | `F` | `P` |
| X1 | `EXTERNAL`, import acting and current | `T` | `T` |
| X2 | `EXTERNAL`, no import, no adverse consultation (E-3) | `F` | `P` |
| X3 | `EXTERNAL`, import whose consultation was mandatorily superseded, or signed by a compromised key | `F` | `F` |
| X4 | `EXTERNAL` in `UNCLASSIFIED` mode; any `UNCLASSIFIED`-kind subject | `F` | `F` |
| X5 | `EXTERNAL`, no import, an acting unsuperseded consultation of its current triple with an adverse outcome (`NOT_ACCEPTED` including `REPOSITORY_NOT_DECLARED`, `FORK`, `ROLLBACK`, `RETIRED`) | `F` | `F` (B2) |
| X6 | `EXTERNAL`, no import, only `UNQUALIFIED` or since-superseded adverse consultations | `F` | `P` |
| R1 | `NATIVE` or `UNGOVERNED` unit, never accepted in tenure, status ≥ minimum on the exact triple (E-4) | `F` | (A) `P`, (B) `P`, (B-flat) `P`, (C) `P`, (D) `F` |
| R2 | as R1, status below the minimum or `OPAQUE` | `F` | `F` under every option |
| R3 | as R1, status only carried by an equivalence (no record on the exact triple; P1b) | `F` | (A), (B), (B-flat), (D): `F`; (C) `P` while `current(q) = T` |
| R4 | exact `RECONSTRUCTED` and an older `PARTIAL` bridged by a current equivalence (P1a) | `F` | (A) `P`; (B), (B-flat), (D): `F`; (C) `F`, but `P` once `g` loses its acceptance |
| R5 | fenced changed cutover subject on the returned bytes, status record names them, the carrier's prospective acceptance bound to the tenure (A13; P3) | `F` | (A) `P`, (B) `F`, (B-flat) `F`, (C) `P`, (D) `F` |
| R6 | as R1, standing adverse `ACCEPTANCE` on the triple | `F` | `F` (every option must keep it) |
| N1 | `NATIVE`, accepted, all terms | `T` | `T` |
| N2 | `NATIVE`, no acceptance, no status record | `F` | `F` |
| N3 | `NATIVE`, acceptance not current (superseded, withheld, run-excluded) | `F` | `F` |
| N4 | `NATIVE` consumer acceptance relying on L6 | refused `STALE_BASIS` | admitted, `current = P`; its subject `P` |
| N5 | `NATIVE` consumer acceptance relying on L3, X3 or X5 | refused `STALE_BASIS` | refused `STALE_BASIS` |

**Rollback and loss differ by design (L8 against L3).** A version rollback ends the tenure (M §19.7), so the old
import leaves `ACC` and the subject is in the never-imported state: `P`. A loss boundary keeps the import in `ACC`,
acting but withheld (`base = F`): `F`. The loss is an adverse fact about an existing import, which SD-297 Q3
requires to keep restricting. The rollback asserts nothing about the content's acceptance, so a fresh import is
still needed for `T` and the old one never revives.

## 6. What changes at build (legs 1 and 3; leg 2 adds its own)

**Production.** `derivation/support.py` `_valid`: replace the early `return F` on an empty `ACC` with one `P` term
when no member of `ACC` acts, `prov` holds and A21 is active (reuse `a19(state)`'s activation). `R` and `qual` are
kept. Leg 3 reads the acting, unsuperseded adverse consultations of the current triple (`ADVERSE_CONSULTATION`,
`admission/authorize.py`). The static support graph is unchanged, since `prov` and the acting test are constants
of the solve. No Admission code changes (R-4). No schema or record changes.

**Pins.** Found by static reading. The same-family check **sample-verified** the list by a legs-1-and-3 mutant over
ten module targets. It found it complete there: no pin was reached through a helper that the list missed, and every
pin listed as unchanged passed.
- **`F` → `P` on the A21 route:**
  - `test_a19_legacy_approvals`:
    - `Subject.test_d1_d4_exact_current_import_makes_the_legacy_subject_valid` l.92: `(F, F)` → `(P, P)`; its
      message "no P fallback" is reversed.
    - `Subject.test_a_native_validity_consumer_reads_the_import` l.121: `REJECT`/`STALE_BASIS` → admitted at `P`.
    - `Subject.test_stale_wrong_scope_or_missing_import_gives_no_validity_and_a_gate_never_substitutes` l.141 and
      l.149 (l.149 was masked by l.141 in the mutant run; the test needs a rename, and the "gate never substitutes"
      half stays).
    - The `Work` helper at l.185.
    - `Reuse` l.224 and l.249.
    - `Across` l.286 (its message changes).
  - `test_phase_g_7bii_consumers` l.136 and `test_phase_g_7biii_unit` l.856; both comments change.
  - `test_phase_g_7biii_unit` T18's docstring ("not declared P (SC-G2)"): docstring only.
- **Unchanged:**
  - `test_a19_legacy_approvals`: l.385, l.393, l.404, l.410-411, l.518, l.556, l.598, the l.610 parity and l.633;
  - `test_gate_lift_l8g` l.547 (X3; not run by the check);
  - the `/1` characterizations `test_gate_lift_l9g_group7` `Section19Exclusions.test_sc_g2_today_pins_f` (E-2) and
    `Section19Findings.test_e_2_native_consumer_is_refused_stale_basis` (F-Q13-E2), and `test_phase_g_step8c_ii`
    `Import` (E-3), which stay `F` under R-3, with docstrings to cite A21's scope;
  - the NATIVE fence pins in `test_phase_g_7biv_fence`, unless leg 2 takes (A) or (C).
- **Not run by the check:** other `/4` modules read statically, such as `test_gate_lift_l9g_round2`. The B1 and B2
  repairs add only `F`-keeping conditions and the L13 and L14 frame rows, so they move no listed pin. The build
  re-runs the modules.

**New cells (to qualify).**
- E-1 on `/4` schema 2: L6 and N4, the status view "provisional", contrasts L3, L4 and N5.
- L13 and L14 frame-import cells, including the `/4` admissibility of such a frame import (unverified, R-1).
- E-3 on `/4`: X2, X1, X3, X5 (each adverse outcome) and X6.
- GR6's L7 on a fixture.
- Frozen-system and schema-1 contrasts.
- Cold and warm replay agree.
- Mutants: each `prov` leg, the acting-versus-membership key (B1), leg 3's adverse-consultation clause (B2), the
  non-acting-versus-non-current distinction, the `UNCLASSIFIED` exclusion, R-2, the activation.
- E-4 waits on SC-A21-1.

**Cache.** Derived values change on `/4` histories, so `history.DERIVATION_VERSION` is bumped (A19 took `/31`). The
seven version pins move:
- `test_gate_core_slice2` l.57;
- `test_sd264_ordinary_deltas` l.170;
- `test_a18_binding` l.24;
- `test_gate_slice2b_g14_g15` l.51;
- `test_phase_g_7biv_replay` l.80;
- `test_phase_g_7biii_replay` l.45;
- `test_gate_lift_l7b` l.368.

The check confirmed the list by grep. The number is assigned at build in order with the `REREVIEW` build. Old gate
cores keep their recorded version (A19's `g14_g15` precedent).

**Register.** G2 §5.5, §19 and §20 rows ACCEPT those catalogue sections wholesale, so legs 1 and 3 need no new
row (as A19). The S-5 row's last cell ("SC-G2's threshold stays its own amendment's (SD-125)") is reconciled once
leg 2 is decided. Options (A), (B) and (B-flat) add a mechanism and owe a row, provisionally **S-46** (S-45 may go
to A20).

**Hand-back and plan text.** Hand-back §3 SC-G2, the HB5 entry, S1 and Q13's E-1, E-3 and E-4 rows; Q14 line 218;
Phase G plan GR6 ("today the derived value is `F`").

**Real ledger.** `ssdp-shadow-3` runs on `/1`-`/3` (Q50, N10). Under R-3, GR6 there stays `F` until a `/3`-to-`/4`
transition exists, which has no owner yet (SD-303).

## 7. Open sub-questions, each with a recommendation

1. **SC-A21-1:** which option for leg 2? Recommend (B) with the repaired tenure clause, or B-flat for less
   mechanism; (D) if the stakeholder prefers the cheapest change.
2. **Threshold** (A11 §5 leaves it to this amendment): recommend the policy's cutover minimum per domain (M §0.6,
   `reconstruction_minimum`), one knob shared with condition 1. Alternatives: `PARTIAL`, or `RECONSTRUCTED`
   everywhere.
3. **R-1** (no acting member of `ACC`): confirm. Recommend yes.
4. **R-2** (other factors bind the fallback): confirm. Recommend yes. The alternative, a bare `P`, ignores standing
   adverse required-kind judgments and lets an import lower validity.
5. **R-3** (A21 only where A19 is in force; `/1`-`/3` and the real ledger keep `F` as a known limitation, with
   cutover to `/4` as the remedy, as SD-267 and SD-300 did): recommend yes.
6. **Kinds for leg 1:** every `LEGACY(p)` kind except `UNCLASSIFIED` (`PLAN`, `MANIFEST` and `POLICY` included, since
   §19.2 is unconditional). Recommend yes.
7. **Leg 3's adverse-consultation clause (B2):** an acting, unsuperseded adverse consultation of the current triple
   keeps `F`; an `UNQUALIFIED` one does not (it supersedes nothing, §20.2). Recommend yes, on SD-297 Q3.
8. **Discharge** of `P` from A21 stays as M §10.4/§10.5 say (provisional only where policy or an override permits).
   Recommend no change.
9. **Inspectability default** (§4): accept the proposed default (no new field). Recommend yes.
10. **Register:** none for legs 1 and 3; S-46 (provisional number) if leg 2 takes (A), (B) or (B-flat). Recommend
    as stated.

## 8. Not examined

- No code was run by the author. The check ran the mutant and probes P1-P3 on synthetic or test fixtures; this
  revision relies on its report.
- No signed `/4` schema-2 build of P1 or P2. The `/4` admissibility of a frame import is unverified (R-1).
- Not checked:
  - the clamp fail-open of (C) (argued only);
  - brief and gate-core rendering of an A21 `P`;
  - Dispatcher scheduling;
  - the admissibility of a native adverse `ACCEPTANCE` on a `LEGACY` subject;
  - PEM `UNGOVERNED` publications, which never enter `ACC` (`admission/authorize.py`; leg 1 does not reach them,
    since their mode is `UNGOVERNED`);
  - §16.11.
