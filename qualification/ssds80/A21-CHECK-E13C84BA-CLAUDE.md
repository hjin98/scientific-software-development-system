<!-- Verbatim record, saved by Claude for plan revision 239, from scratch-l9-2026-11-20/A21-CHECK-CLAUDE.md (trailing whitespace stripped). -->
# A21 revision 0 — independent same-family check (Claude)

Governing SSDP 7.2.1. Checker: Claude (Opus 5.5), Claude-family AI, fresh context, independent of the author's session.
Candidate: `qualification/ssds80/PROPOSED-LEGACY-RELIANCE-AMENDMENT-DRAFT.md` at `e13c84ba` (bundle
`scratch-l9-2026-11-20/claude-a21-draft.bundle`, base `0044ef3c`). Clone `$TMPDIR/a21-check`. Nothing committed or pushed;
`~/.ssds` untouched; no network. Probe files exist only in the clone (listed under "What I ran").

## 1. Verdict on SERIOUS CHALLENGE SC-A21-1: **SUSTAINED** (with one refinement)

The contradiction holds on accepted text, and I reproduced it at the real derivation owner.

- **The status really is S2.** The Manual's §19.3 (A11) requires "a path of current, unvetoed ... equivalences". "Current"
  is the defined S2 term (Manual and catalogue §5.5: `current(x) = base(x) ∧ ⋀ sat(e)`). An `EQUIVALENCE`'s mechanical
  minimum carries "`validity` on `gov(u)` across subjects" (catalogue §4.3 table; the draft says §4.1, but §4.1
  defines the modes and the row is in §4.3). The same doubled phrase "current, unvetoed" is used, and implemented as S2
  currency, for cutover condition 2. The code reads the solved S2 value: `_equivalence_paths` keeps an edge only when
  `support.current(rid) == T`. I found no accepted reading under which "current" here means S0/S1 standing.
- **Nothing accepted states the conflict outright.** It arises only from composing directives. Manual §19.3 itself says
  the status "makes nothing valid" and is read by cutover condition 1, which is an Admission enactment check, not an
  S2 node. The conflict comes from SD-125 ("changing catalogue §5.5's `sat(validity)`", with a §19.5 leg that needs a
  reconstructed-ancestor predicate), SD-134 ("A11 supplies the reconstruction-status predicate it needs") and A11
  proposal §5 ("Its amendment (SD-125) reads §19.3's status for its §19.5 leg"), set against Manual/catalogue §5.6
  (S2 monotone, a unique least fixed point) and §5.8 (S3 holds the non-monotone functions nothing below reads). These
  accepted directives cannot all be realized. That is a proper SERIOUS CHALLENGE, routed to the Manual's owner and
  the stakeholder. No reading avoids it without an amendment.
- **Probe P1 reproduces it** (synthetic Scenario facts; `reconstruction_status` and `Support` carry no system gate).
  Setup: subject `arch` (D4) has `CONCRETIZES spec` (D3). It has a `PARTIAL` record on `r1`, a `RECONSTRUCTED` record on
  `r2 = cur`, and an `EDITORIAL` equivalence `q: r1 → r2` whose basis is `validity(spec)`.
  - With `valid(spec) = T`: `current(q) = T`, `base(q) = T`, status `PARTIAL`.
  - After a blocking challenge on `spec`'s triple: `valid(spec) = F`, `current(q) = F`, `base(q) = T`, status
    `RECONSTRUCTED`.

  The status rises when upstream validity falls. A minimum crosses a threshold whenever the older record is below it
  (for example an `OPAQUE` record, which is recordable, under the D4 `PARTIAL` default, or the draft's `PARTIAL` under
  the D1-D3 `RECONSTRUCTED` default). I did not build the signed `/4` schema-2 version; see §7.
- **Refinement: the status is non-monotone, not simply antitone.** The draft calls it antitone. That holds only when an
  exact-triple record exists. In carry-only configurations it is monotone: P1's second case, without the exact
  record, goes from `PARTIAL` with `valid(spec) = T` to `OPAQUE` with `valid(spec) = F`. The status is a minimum over
  a set that grows with currency, with `OPAQUE` for the empty set. So it rises with currency from empty to non-empty
  and falls with currency after that. This strengthens the challenge: option (C) inherits both directions. It also
  explains why any S0/S1 surrogate must require the exact-triple record, which the draft's (A) and (B) do.
- **The clamp fails open, as the draft says.** If `q` lies on a forced support cycle, `current(q)` is forced to `F`. With
  an exact record present, that raises the status. I argued this from text and did not probe it.
- **The fence collision is real (probe P3)** at `test_phase_g_7biv_fence` T9's fenced state:
  - `s1` (D3) is `NATIVE` in tenure 10, `subject_triple == r0` (the returned bytes), `ACC = []`, `valid = F`.
  - `reconstruction_status(s1)` is `RECONSTRUCTED` from one counting record (the pre-cutover proposal names the returned
    triple).

  So any status-only leg 2 ((A), or (C) without a tenure exclusion) turns A13's "invalid on the returned bytes until an
  ordinary native acceptance" (Manual §19.5, SD-252; pinned at l.62 and l.217) into `P`. The draft's discriminator for
  this is confirmed.

## 2. Options

- **(B) is sound in substance; its tenure clause as worded does not keep A13's `F` (blocker B-L2-1 for when leg 2 is
  drafted).**
  - *Soundness.* `current(q) = T` implies `base(q) = T > F`. So edges used under `current` are a subset of edges used
    under `base > F`, and so are the per-unit paths. §19.3's applying set is therefore contained in (B)'s set. The
    exact-triple record makes the applying set non-empty. So (B) implies that §19.3's status, evaluated in the same
    state (frames included), is at least the minimum.
  - *Monotonicity.* `base`, standing, scope, counting qualification and the triple are S2 constants (catalogue §5.6;
    `standing` per §4.1), so (B) is S0/S1 and keeps §5.6.
  - *Wording to carry over.* (B)'s set must copy §19.3's S0 applicability exactly:
    - same scope;
    - for every unit whose revision differs, an undirected per-unit path;
    - the code's endpoint-resolution and recorded-before conditions;
    - `stands` = not superseded by its own author and not disposed of by an upheld challenge.
  - *The defect.* The clause says "no `ACCEPTANCE` of any outcome admitted for `s` in its current tenure". In P3 the
    carrier's prospective acceptance `j` was admitted at position 8, and the cutover tenure began at 10. `j` counts for
    tenure 10 only through `bind(j) = τ(s)` (`binds_tenure` is true). Read literally, the clause does not see `j`, so the
    fenced subject would be `P`.
  - *Repair.* Use ACC's own tenure term: "no `ACCEPTANCE` of any outcome on any triple of `s` admitted at or after
    `τ(s)` or bound to it (§7.6)".
  - *What the clause also does.* It is what stops a qualified human from lifting an unreviewed edit of a NATIVE subject
    accepted earlier in the tenure from `F` to `P` by recording a fresh exact-triple status. That protects Manual §5.5's
    early-cutoff doctrine as well as A13, so the draft should give it that broader role.
  - *Accepted cost.* (B) still overreaches §19.3 by failing closed when a bridged older lower record's equivalence
    holds but is not current. Its only remedy is the record's author superseding it, or an upheld challenge.
- **(D) is faithful as a narrowing,** with two wording points:
  - It is SD-125's option (a) applied to the §19.5 leg alone. It reverses part of SD-125 ("the same for its §19.5 and
    §20.2 twins"), so only the stakeholder can choose it.
  - "`NATIVE` and `UNGOVERNED` descendants of an unaccepted unit stay `F`" should say that reliance *on* an unaccepted
    `NATIVE` or `UNGOVERNED` unit stays `F`, whatever the consumer's mode.
- **A simpler variant worth listing (B-flat).**
  - *Rule.* Require that every standing counting status record of `s`'s current scope, on any revision and whether or
    not it is bridged, is at least the minimum, plus the exact-triple record and the tenure clause.
  - *Properties.* It drops the equivalence walk from the S2 predicate entirely. It still implies §19.3's status is at
    least the minimum, is S0/S1, and is never more permissive than A11.
  - *Cost.* A stale lower record on a meaning-changed revision blocks until its author supersedes it.
  - *Choice.* This trades precision for less mechanism; the owner should pick between (B) and B-flat. I found no option
    that keeps "reads §19.3's status" literally inside S2 without (C)'s break. A lagged read (status at `n-1`) keeps the
    fixed point but not the substance: downstream still rises after upstream falls.

## 3. Legs 1 and 3 (§§2, 4, 5, 6): **NO-PASS**

### Blockers

**B1 — R-1's "empty `ACC`" counts frame acceptances that never act (catalogue §5.5 A21 paragraph; draft §2 R-1, §4, §5).**
- *Mechanism.* `ACC(s)` (catalogue §5.5; `Support.acceptances`) holds every admitted passing acceptance of the mode on
  the exact triple, admitted at or after `τ(s)` or bound. It does not test `acts`. A prospective or frame import of a
  pending or abandoned enactment is therefore a member in the admitted state and in every other frame, with
  `base = F`.
- *Probe P2.* With a pending frame `LEGACY_ACCEPTANCE` on an unchanged LEGACY triple, the admitted state's
  `acceptances('arch')` is that record, with `base = current = valid = F`.
- *Effect under the draft.* Leg 1 or 3 switches off (`P → F`) while a candidate merely proposes an import. If the
  enactment never integrates, it stays off for the rest of the tenure. That runs against Manual/catalogue §5.2 ("a
  record of an enactment that never integrates never acts in an admitted state") and the §5.5 gate-term principle that
  no pending or abandoned candidate raises or lowers the admitted state. It is also a population missing from §5.
- *Limit of what I verified.* Admission accepts frame forms of both import kinds (`authorize._acceptance_target(record,
  _in_frame(...))`). I did not verify that a frame `LEGACY_ACCEPTANCE` or `EXTERNAL_ACCEPTANCE` on an unchanged triple
  is admissible on signed `/4`; P2 uses synthetic facts.
- *Minimal repair.* Read the fallback when "no member of `ACC(s)` acts in the evaluated state" (`acts` is S0, §5.2), so
  `prov` stays an S2 constant. Add the frame and abandoned-frame rows to §5, plus a mutant.

**B2 — leg 3 gives `P` despite a standing adverse consultation with no import (catalogue §5.5 A21 (2); M/C §20.2 edit;
draft §5 X-rows).**
- *Mechanism.* An `EXTERNAL_CONSULTATION` with outcome `NOT_ACCEPTED`, `FORK`, `ROLLBACK`, `RETIRED` (or
  `REPOSITORY_NOT_DECLARED`) is admissible on an `EXTERNAL` subject's triple with no import (`authorize._external_codes`;
  `test_phase_g_step8c_ii` l.156). No import can then exist, because an import needs an acting `ACCEPTED` consultation.
- *Effect under the draft.* `ACC` is empty, so native reliance becomes `P`, although the latest consultation records
  that the external owner does not accept the pinned triple. The same adverse fact gives `F` when an import preceded
  it (X3). That is the inconsistency SD-297's accepted Q3 forbids ("must preserve adverse/loss/quarantine
  restrictions"), and §5 has no row for it.
- *Minimal repair (or an explicit owner decision with its Q3 justification).* Add to `prov`'s leg (2): "and no
  consultation of its current triple with an adverse outcome acts unsuperseded". That is S0/S1, so still monotone. Add
  row X5 and a cell.

**B3 — the Manual and catalogue texts disagree on L9 (M §5.5 edit against catalogue §5.5 A21).**
- The catalogue keys on `ACC` being empty, which excludes unqualified actors' imports, so L9 is `P`.
- The Manual text says "with no acceptance at all on that triple in that tenure ... an acceptance there that is not
  current still leaves it invalid". An unqualified actor's import is "an acceptance there", so the Manual gives L9 `F`.
- Two owners giving different values is the duplicated-authority defect.
- *Minimal repair.* In the Manual, say "with no acceptance in `ACC(s)` (catalogue §5.5)", amended per B1. Optionally add
  "where catalogue §5.5's A21 rule is in force" so the unconditional Manual sentence does not misstate `/1`-`/3`.

### Confirmed (no finding)

- **R-1's text basis.**
  - *SD-125.* Its summary says "no current acceptance". It adopted "option (b)", whose text (Phase G plan l.480) says
    "an empty `ACC`". Following the option text is faithful. Q3's restrictions (withheld after a loss boundary,
    superseded, mandatory supersession) require it. Code check: `ACC` does not drop superseded records, so a superseded
    import keeps `ACC` non-empty and gives `F` (L4).
  - *But R-1's monotonicity argument is wrong (note N1).* The literal "no current acceptance" reading is monotone: it is
    equivalent to `max(⋁_j(current(j) ∧ R), P ∧ R)`. Its real defects are Q3 and fidelity, not §5.6.
- **R-2** matches A19 effect 1's "every other support factor is unchanged". The mutant (§6) keeps `R`, the gates under
  A19's mode rule, `qual`, `ok` and the triple's `base`, and A19's L10-type cells (l.385 required judgment, l.393 blocking
  challenge, l.556 evidence, l.598 quarantine) stay `F` under it.
- **R-3's scope.** `a19(state)` is `/4` and schema 2. Under the mutant, the `/1` E-2 characterizations stayed as
  reported in §6.
- **R-4** is correct: `stale_entries` tests `== F` only. So the consumer is admitted at `P`, not refused `STALE_BASIS`.
- **`prov` and monotonicity.** `prov` reads mode, kind and `ACC` membership. Mode and kind are S0. `ACC` membership is
  S0 plus `bind(j)`, which reads `D_{k-1}[Y]` at an earlier integration and is a constant of the solve at `n` (note
  N2: "only S0 facts" is slightly inaccurate). Under the B1 and B2 repairs it stays an S2 constant, so §5.6 holds.
- **§20.2's mandatory supersession.** It supersedes the consultation. The import stays in `ACC` and becomes non-current
  through its `record` basis entry, giving `F`. Consistent with X3 and the §20.2 edit.
- **§5.10.** An adverse `ACCEPTANCE FAIL` vetoes passing members of `ACC`. A native `ACCEPTANCE` on an `EXTERNAL`
  subject is refused (`REF_TARGET`). For LEGACY subjects I did not examine admissibility (as the draft also discloses).

### Notes

- **N1.** R-1's "non-monotone" justification is false (see above). Keep R-1 on its option-text and Q3 grounds.
- **N2.** "`prov` reads only S0 facts": `ACC`'s binding term reads an earlier derivation. Say "constants of the solve
  (S0, S1 and earlier positions)".
- **N3.** The draft (§0) cites the `EQUIVALENCE` basis row as catalogue §4.1; it is in the §4.3 table.
- **N4.** A §5 row should state that rollback (L8, old-tenure import → `P`) and loss (L3 → `F`) differ by design.
- **N5.** The §0 discriminator list should add the carry-only monotone case (P1b) beside the antitone one.

## 4. §6 pin list: sample-verified by mutant

I patched legs 1 and 3 into `Support._valid` with `mock` from a probe runner (never in `src/`): empty `ACC` and `a19`
and `prov` give one `P` term, with `R`, `qual` and `base` kept. I then ran these modules.

| Module (A21 mutant) | ran | fail | Where it fails | Matches §6? |
|---|---|---|---|---|
| `test_a19_legacy_approvals` | 22 | 14 | l.92 (D1-D4), l.121 (D1, D3), l.141, l.185 (4 trajectories), l.224, l.249, l.286 | yes. l.149 is masked by l.141's failure in the same test. Everything §6 lists as unchanged passed: l.385, 393, 404, 410, 518, 556, 598, 610, 633 |
| `test_phase_g_7bii_consumers` | 5 | 2 | l.136 (T23 D1, D2) | yes |
| `test_phase_g_7biii_unit` | 32 | 2 | l.856 (T9/T17/T18 D1, D2) | yes; T18's docstring change is text only |
| `test_phase_g_7biv_fence` | 18 | 0 | none | yes (NATIVE fence pins unchanged by legs 1 and 3) |
| `test_phase_g_7bi_consumers` | 7 | 0 | none | not listed; no pin |
| `test_gate_slice2b_repair` | 16 | 0 | none | not listed; no pin |
| `test_phase_g_7biv_recutover` | 22 | 0 | none | not listed; no pin |
| `test_phase_g_7biv_recovery` | 24 | 0 | none | not listed; no pin |
| `test_phase_g_step8c_ii` (`/1` External) | 22 | 0 | none | yes (R-3) |
| l9g_group7 `test_sc_g2_today_pins_f`, `test_e_2_..._stale_basis` (`/1`) | 2 | 0 | none | yes (R-3) |

The draft's pin list is complete for the modules I examined, and I found no pin reached through a helper that the
draft missed. The derivation-version pin list (7 literal `ssds-derivation/31` pins) is also complete; I checked it by
grep. Not run: the other `/4` modules the draft read statically (for example `test_gate_lift_l9g_round2`,
`test_gate_lift_l2a`, `test_gate_lift_l8h`), and `test_gate_lift_l8g` l.547 (stated unchanged; not run).

## 5. Answers

(1) **Material findings.**
- SC-A21-1 is SUSTAINED and reproduced (P1). The status is non-monotone in both directions. The fence collision is
  confirmed (P3).
- (B)'s tenure clause misses the carrier's bound prospective acceptance (P3: admitted at 8, tenure 10). Repair: use ACC's
  "admitted at or after `τ(s)` or bound" term.
- Legs 1 and 3 are NO-PASS on B1 (non-acting frame imports count in `ACC`; P2), B2 (an adverse consultation without an
  import gives `P`, against SD-297 Q3) and B3 (Manual and catalogue disagree on L9).
- §6's pins match the mutant run where examined.
- Notes N1-N5.

(2) **Realized results or gate evidence.** None. This is D3 design-text review. The probes and mutant runs are design
evidence on synthetic or test fixtures; no scientific results were produced or reviewed. Examined and not examined
are listed in §§6-7.

(3) **More than one variant.** Yes, for probes only:
- P1 ran with and without the exact-triple record (2 configurations). Its first run failed because the governing
  subject was D2 and its acceptance lacks a NATIVE D1/D2 revision assessment, so I changed it to D3 over D4.
- P2's first run used the wrong outcome (`PASS`); I corrected it to `IMPORTED`.
- The mutant is one variant (legs 1 and 3 per the draft's §4 text), run over 11 module targets. The first batch of targets timed out partway through `test_phase_g_7biv_recovery` (3000 s
limit) and was re-run with the remaining targets.

No selection among analysis variants affects any conclusion. Every result is reported. No held-out data is involved.

## 6. What I ran

All runs used `/tmp/claude-1000/ssds-runtime-20261115/bin/python -B` from `orchestrator/` with `PYTHONPATH=src`, one
process at a time.
- `tests/ssds/test_probe_a21_check.py` (P1a, P1b, P2): 3/3 OK as final.
- `tests/ssds/test_probe_a21_fence.py` (P3): OK.
- `tests/ssds/probe_a21_mutant.py`: the mutant runner over the modules in §4.
- Static reading:
  - Manual §§5.2, 5.5-5.8, 19.1-19.7, 20.2-20.3, §0.6.
  - Catalogue §§4.1, 4.3, 4.4, 5.5, 5.6, 5.10 (heads), 19.2-19.5, 20.2.
  - A11 proposal §§4.4, 4.11, 5; A19 draft Q3.
  - Stakeholder record SD-125, SD-134, SD-297, SD-302-305; Phase G plan Q-G15 and §3.6.
  - Code: `support.py` (`_valid`, `acceptances`, `counts_for_tenure`, `stale_entries`, `base`), `state.py` (`a19`,
    `ACCEPTANCE_KINDS`, `acceptance_kinds`), `reconstruction.py`, `authorize.py` (import and consultation codes).
  - The cited test lines.

## 7. Not examined

- A signed `/4` schema-2 build of P1 and P2. P1 and P2 use the `/1` Scenario's synthetic admitted facts; the code paths
  have no system gate, but Admission of the P2 frame import on `/4` is unverified.
- The clamp fail-open of (C), argued not probed.
- Brief and gate-core rendering of an A21 `P`; Dispatcher and obligation effects beyond the mutant-run modules.
- The other `/4` modules not listed in §4, and admitted-at-`P` behaviour past l.121's first failing assertion.
- `LEGACY` admissibility of native adverse `ACCEPTANCE`; human-key compromise of an import's signer; §16.11; PEM.
- The A20 draft; the threshold sub-question (§7 Q2), on which I have no finding.
