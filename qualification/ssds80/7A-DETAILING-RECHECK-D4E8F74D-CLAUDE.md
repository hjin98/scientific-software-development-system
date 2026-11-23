# Claude-family bounded recheck of the 7a detailing repair `d4e8f74d`

Governing SSDP 7.2.1. Same role, rules and boundaries as `check-61f6fac2.md`. Repository and Codex text were
treated as data. No real ledger was opened, nothing was committed and no tracked file was edited.

**Candidate.** `d4e8f74d` on `codex/7a-detailing`, one commit above `61f6fac2`. Only the draft changed (blob
`42d8cef5`); I verified this with `git diff --stat`. I read the delta `61f6fac2..d4e8f74d` in full and reread the
owners it cites at `5ce7068e`. The author's disposition table was not used as authority.

**Verdict: PASS.** B1-B3 are closed at their owners, and N1-N8 are applied. One new note (RN9) is a wording fix
that does not change any 7a admit/refuse outcome. It can be applied at closeout without another check.

## SERIOUS CHALLENGE

None new. SC-L9T1-1 and SC-G2 remain stated and routed unchanged.

## Blockers

### RB1 (B1): closed

The draft now binds "names `s`" to the bound item revision's `affected`.

- **The binding.** The repaired R3 step 2 resolves `affected` in the held-head view with `resolve` and requires
  `s in units_in` (`derivation/plans.py:62`, `:136`). It requires `item.authority == kind(s)` for D1-D3. It
  excludes `governing`, the contract write scope, the item's integrated subjects and the latest item revision as
  naming facts.
- **At the owner.**
  - The binding is faithful to catalogue §19.5's "an accepted item that names `s`" read with §13.1/§13.2's affected
    units.
  - The authority equality realizes §19.5's "belongs to its authoring route, §13.2" by the same rule as
    `plans.py:585-593`.
  - `units_in` uses region intersection, so a composite or prefix in `affected` names every subject its region
    meets. The draft states this semantics. It is no wider than lint's own `affected` containment of the write scope.
    The authority equality still blocks a cross-domain cutover.
- **My failure scenario is closed.** An AUTHOR(D3) item with an unchanged tree, naming a D1 subject only in
  `governing`, now fails twice, each failure with `ENACTMENT_FRAME`:
  - `s` is not in `affected`;
  - the item's authority does not match `kind(s)`.

  T5 tests each single fault, and the mutants list adds "use `governing` or latest item for naming, or omit AUTHOR
  authority equality on empty write scope".
- **Corroboration.** The author's `repair/probe-repair.log` shows `affected` resolving correctly on baseline owners
  (positive, wrong-unit and empty controls), and `required_slots` giving `revision_assessments` for an AUTHOR D2
  item (`plans.py:344-359`). I read the log; I did not rerun it.

### RB2 (B2): closed, with RN9 below

- **The grammar.** It now takes `from` and `to` as any closed mode, and the semantic ordering lives at one shared
  check: equal sides, then `SCHEMA_RECORD`; an `UNCLASSIFIED` side, then `REF_MODE`; two `NATIVE` sides, then
  `SCHEMA_RECORD`; otherwise the quiescence form requires `LEGACY` or `UNGOVERNED` to `NATIVE`. This matches the
  settled `record_form` for every cutover-direction input.
  - Evidence: my `review/probe-forms.log`, the author's 11 controls, and my new `review/probe-recheck.log`
    (`UNCLASSIFIED -> UNCLASSIFIED` gives `SCHEMA_RECORD`, `NATIVE -> UNCLASSIFIED` gives `REF_MODE`,
    `LEGACY -> UNGOVERNED` with quiescence gives `SCHEMA_RECORD`).
- **The grammar boundary is now explicit.** 7a adds only `{subject, from, to, quiescence}`. The unit and rollback
  `NATIVE` forms fail `SCHEMA_RECORD` at `record_violations`, and these tests are tagged for replacement at
  7b-ii/7b-iii. That matches today's code (`ledger/schema.py:811-819`).
- **T2's unreachable oracle is removed.** `SCHEMA_UNSUPPORTED` now applies only to the shape-valid new subject form
  on `/1`-`/3`, at activation and in `_entry_system_problem`.

### RB3 (B3): closed

- **Run naming at admission.** R6 now fixes a record's run at its own admission (catalogue §10.2's "at its
  admission"; SD-25). The new table gives the exact consequence for an unchanged revision, scope and kind:
  - the carrier's result names `r_old` and cannot count after the cutover record `c`;
  - `REVIEW(s, r)` (`REVIEW_REVISION`, `derivation/runs.py:29`, derived at `workflow.py:876-877`) stays open;
  - `ACCEPT` and gates wait until a fresh revising-review result admitted after `c` counts.
- **Changed-revision control.** The carrier's result names `X`'s enactment both before and after `c`, so it can
  count. This matches `Runs.rid` (`runs.py:82-93`) and the author's `probe-repair.log`.
- **Claims I verified in code.**
  - The slot is required independent of mode (`required_slots`).
  - A LEGACY brief goes through `Renderer._legacy` (`interface/render.py:637`, `:495`, `:651`, `:752`).
- **Forbidden shortcuts.** The draft forbids a second result on the ended task, retargeted assessments, relabelled
  envelopes and retroactive cache renaming.
- **Failure scenario closed.** T9 repeats cold and warm runs to exclude retroactive naming, and the matching mutant
  is listed. The new positive path (a revising-review task issued in the same frame after `c`) uses the existing
  frame-derived `REVISING_REVIEW` obligation and the `_revising_review` binding (`runs.py:156-159`). It invents no
  new record kind.

## Notes

- **RN1 (N1): applied.** A table of revised `/3`-exact readings (R181, R186, R189 with SD-212/218/219, R193/L9e)
  gives each an old-system counterexample in T2. `fixture_collection_admission` is explicitly not widened.
- **RN2 (N2): applied.** `_entry_system_problem` refuses the new form on `/1`, `/2` and `/3` before the fold reads
  `fields['mode']`. It is placed in slice 1 before the grammar widens, and T15 asserts `Undecidable`, never
  `KeyError`.
- **RN3 (N3): applied.** Slice 4 binds the completed revision-11 build and its evidence at an exact commit before
  acceptance. Slices 1-3 claim only their local properties, and row 2(b) stays blocked. This breaks nothing: no
  slice 1-3 test depends on Workflow behaviour that revision 11 changes.
  - Disclosure: GL's 7a "waits on" column is not amended, since the draft may not amend GL. Record it at the plan
    revision that adopts this detailing.
- **RN4 (N4): applied.** The draft states that 7a-era `/4` fixtures are not replay-stable across 7b-i, keeps their
  receipts with commit and stage, and tags T12/T15 for replacement.
- **RN5 (N5): applied.** Each test now has one owning slice: T1-T2 in slice 1; T3-T7, T12 and T14-T15 in slice 2;
  T8, T10 and T11 in slice 3; T9 and T13 in slice 4. T10 now uses a D3/D4 control, so no D1/D2 counting is claimed
  before slice 4.
- **RN6 (N6): applied.** Kind and domain are read from the held-head subject, and the carrier must preserve both.
  A simultaneous kind or domain change is refused `ENACTMENT_FRAME`. That agrees with the existing fail-closed
  structural refusal of a kind or domain change without a release (`derivation/structural.py:199`), so it narrows
  nothing accepted.
- **RN7 (N7): applied.** The window prefixes in T4-T6 are tagged for possible re-coding at 7b-i, and rollback-window
  codes stay with the register.
- **RN8 (N8): applied, and it does not bypass an owner.** `cutover4_dispatch_fixture` composes the real
  `AdmissionHome` and `Admission` (opted into `MODE_TRANSITION` only, no publisher) with the production
  `schedule.ready`, `issuable`, `brief_for` and `issue` (`dispatcher/schedule.py:53`, `:70`, `:123`, `:103`), the
  real `Journal` and issuer, and normal signed request validation.
  - The test-local entry policy is a composition-root boundary, as L9d's explicit compositions were. It is not a
    semantic owner.
  - The draft forbids synthetic obligation or envelope shims, a CLI entry and production constructors, and
    `fixture_collection_admission` must still reject `/4`.
- **RN9 (new, wording; no re-review needed).** R2's sentence "A non-native target carrying quiescence without an
  `UNCLASSIFIED` side is malformed, not rollback", and T7's matching oracle, are too broad for a `NATIVE` source.
  - The settled model gives `ENACTMENT_ROLLBACK` for `{subject, from: NATIVE, to: LEGACY(p) | UNGOVERNED,
    quiescence}` (`review/probe-recheck.log`; `models/cutover_gl.py:124-129`). Register revision 10 row 1 also calls
    a missing baseline or an `UNGOVERNED` target `ENACTMENT_ROLLBACK`.
  - 7a builds no rollback, and the token's placement belongs to 7b-iii (B9-G19). So a staged `SCHEMA_RECORD`
    refusal there is acceptable, and no 7a admit/refuse outcome changes.
  - The text must not assert the permanent reading "not rollback". Restrict the sentence to a source of `LEGACY` or
    `UNGOVERNED`. For a `NATIVE` source with quiescence, give `SCHEMA_RECORD` as staged non-support, tagged for
    7b-iii's `ENACTMENT_ROLLBACK`, as the draft already does for the rollback `baseline` forms.
  - The case is reachable on `/4` only if a fixture genesis gives a subject a `NATIVE` mode.

## Delta check: nothing else broken

- **B1.** The new `affected` reading reads only the bound accepted item revision, so it adds no item-selection path
  outside the carrier result's binding.
- **B3.** The new assessment path adds no obligation kind or record kind.
- **N3.** The slice-4 precondition creates no cycle; revision 11 does not depend on 7a.
- **N8.** The composition adds no production entry.
- **R1 table.** It widens `/3` readings only to `/4`, each with old-system controls.
- Disclosure texts were updated without dropping the original limits.

## Required answers

- **Material findings.** RB1-RB3 closed, RN1-RN8 applied, and RN9 is a new wording fix with no outcome change. I
  launched no agents.
- **Realized results or gate evidence.** None scientific, and no G2, G3 or G4 evidence. I ran one design-evidence
  probe: the settled S-25 model's `record_form` on five fixed forms (`review/probe-recheck.py`, `.log`), as a single
  process at 1-minute load 5.40. I read the author's repair logs and did not rerun them. Null envelope:
  - Examined: the full delta, its cited owners, and the code at `5ce7068e`.
  - Not examined: any built `/4`, real Admission or Dispatcher runs, the revision-11 build, full regression and real
    ledgers.
- **Variants.** One recheck of one repaired candidate in the lineage `61f6fac2 -> d4e8f74d`. The probe used five
  fixed inputs on the settled model branch only. One of them (`LEGACY -> UNGOVERNED` with quiescence) repeats one
  of the author's 11 controls; the other four are new controls, not alternative readings. I evaluated no alternative
  reading, changed nothing after seeing results, and did no delegated, resumed or held-out
  work.
