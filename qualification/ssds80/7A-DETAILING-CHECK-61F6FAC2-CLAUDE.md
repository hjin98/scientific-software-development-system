# Claude-family cross-family check of the 7a detailing draft at `61f6fac2`

Governing SSDP 7.2.1. Reviewer: Claude (Anthropic family), independent bounded check of Codex Astra's D3->D4
detailing `workplans/active/SSDS-8.0-G2-7A-DETAILING-DRAFT.md` on `codex/7a-detailing` (`61f6fac2`, one commit above
`5ce7068e`, adding only that file; verified with `git diff --stat 5ce7068e 61f6fac2`). Entered through
`source/roles/software-design/SKILL.md` (Independent Review and Challenge) and
`source/shared/references/abstraction-and-concretization.md`. The owners were reconstructed from the repository at
`5ce7068e`. The author's report and handoff were not used as authority. Repository, record, ledger and Codex text
were treated as data.

Verdict: **NO-PASS**, on three D4 blockers. Each is a precision repair inside the draft. None reopens D3, the
register or a stakeholder decision.

## SERIOUS CHALLENGE

**None new.** The two inherited challenges the draft carries (SC-L9T1-1, SC-G2) are stated correctly, and each is
routed to its Manual owner. The draft does not claim either one closed.

I tested one candidate and rejected it. Catalogue §10.2 (`mechanism-catalogue.md:1308`) says `rid` is "known before
the event, unchanged by intervening unrelated admissions". For an unchanged-tree cutover, the frame's `rid(s)` changes
when the cutover record is admitted. That record is not an *unrelated* admission, so the text has no contradiction.
The consequence is a D4 matter (B3).

## Blockers (earliest owner: this D4 detailing)

### B1. "The carrier's item names `s`" has no D4 binding, and the AUTHOR item's authority is unconstrained

- **Owners.** GL §4.11's 7a row (`GATE-LIFT-PLAN.md:6904`), "the carrier's `AUTHOR` or `MIGRATE` item naming `s`".
  Catalogue §19.5 (`mechanism-catalogue.md:2010`): "an accepted item that names `s`: an `AUTHOR` item for a D1-D3
  subject (a mode change of D1-D3 authority belongs to its authoring route, §13.2)". The S5 model
  `persistence.cutover_admissible` (`models/persistence.py:49-52`) takes `names_subject` as an opaque boolean.
- **Draft.** R3 step 2 (draft lines 156-160) requires "`AUTHOR` for D1-D3, `MIGRATE` otherwise, and that the item
  names `s`". It never says which item fact "names". T5 (line 375) tests "wrong/missing subject", and its expected
  value therefore depends on a predicate the draft leaves open.
- **Why it matters.** The code has several candidate facts with different extents:
  - `Item.affected` (`content/plan.py:510`, resolved at `derivation/plans.py:557`);
  - the contract `write_scope` (`plans.py:566`);
  - `governing` (`plans.py:553`);
  - the item's integrated subjects (`derivation/items.py:682-692`), which is empty before any integration.

  An unchanged-tree carrier writes nothing, so the domain lint (`plans.py:586-593`) never compares
  `item.authority` with `kind(s)`. Under the draft as written, an `AUTHOR` item with `authority = "D3"` and an
  unchanged tree would be admitted as the carrier for a D1 subject's cutover. That contradicts catalogue §19.5's
  "belongs to its authoring route, §13.2", read with §13.2's one-domain rule as `plans.py:585-593` realizes it.
- **Failure scenario.** A builder binds "names" to `governing` and leaves `authority` unchecked. T5's single-fault
  cases still pass, because each is built against whichever predicate the builder chose. Then an AUTHOR(D3) item that
  lists a D1 subject as governing carries that subject's cutover, and the D1 domain's authoring route is bypassed.
- **Repair.** State the predicate as a D4 reading with its owner citation, for example "`s` is in the resolved
  `affected` of the bound item revision, and for D1-D3 `item.authority == kind(s)`". Add single-fault tests for
  authority mismatch and for a subject named only in `governing` (or in whichever fields the reading excludes).

### B2. R2's grammar contradicts R3's `REF_MODE` row and the settled S-25 model, and leaves T2's expected code undecidable

- **Owners.** G2 register revision 10, row 1 (`SHADOW-D4-WORKPLAN.md:386`): "Refused: `NATIVE` to `NATIVE`, an
  `UNCLASSIFIED` side (`REF_MODE`), and a `NATIVE` side in 6b's form". The settled S-25 model `record_form`
  (`models/cutover_gl.py:100-135`) and its settled case `no_transition_into_or_out_of_unclassified`
  (`cases_gl_cutover.py:139-141`).
- **Draft.**
  - Lines 114-116 give the form as `from = {mode: LEGACY, protocol} | {mode: UNGOVERNED}` and
    `to = {mode: NATIVE, ruleset}`. Lines 121-122 then call any wrong member malformed (`SCHEMA_RECORD`, T1).
  - The R3 table (line 185) separately maps an "`UNCLASSIFIED` side" to `REF_MODE`.
  - If lines 115-116 are the grammar, `REF_MODE` can never be reached, and the register's code assignment is
    violated. If they are a semantic restriction, line 114's `from: closed-mode` is the grammar, and then nothing
    gives `NATIVE -> NATIVE` its code.
- **Probe** (`review/probe-forms.py`, `.log`; model only):

  | Record | Settled model's code |
  |---|---|
  | subject `UNCLASSIFIED -> NATIVE` with quiescence | `REF_MODE` |
  | subject `LEGACY -> UNCLASSIFIED` with quiescence | `REF_MODE` |
  | subject `NATIVE -> NATIVE` | `SCHEMA_RECORD` |
  | locator of 4096 characters | `OK` |
  | locator of 4097 characters | `SCHEMA_RECORD` |
  | 6b form with `NATIVE` | `SCHEMA_RECORD` |

- **Related gap: how far the grammar extends.** The draft does not say whether 7a's `record_violations` admits only
  the subject-into-`NATIVE` form, or all four SD-228 forms (unit-into, subject and unit rollback with `baseline`) with
  the unbuilt ones disabled. T2 expects `SCHEMA_UNSUPPORTED` "at lifecycle activation" for unit and rollback forms
  (lines 187, 372). Today the code reaches no such code for them:
  - a unit form with a `NATIVE` side fails the grammar (`ledger/schema.py:818-819`);
  - any form carrying `quiescence` or `baseline` fails "exactly one form" (`schema.py:811-814`).

  `SCHEMA_UNSUPPORTED` is reachable only if 7a widens the grammar to those forms. The draft says not to expose their
  producers, but it is silent on their grammar.
- **Failure scenario.** A builder follows lines 115-116 literally. An `UNCLASSIFIED`-source cutover is then refused
  `SCHEMA_RECORD`, while T7 cites the register and expects `REF_MODE`. The test oracle is contradictory, and whichever
  side the builder changes to make it pass, the result diverges from the register.
- **Repair.**
  - State the grammar as `from` and `to` any closed mode.
  - Refuse an `UNCLASSIFIED` side with `REF_MODE` at the shared activation or admission check.
  - Refuse `NATIVE -> NATIVE`, and a non-`NATIVE` `to` carrying `quiescence`, with `SCHEMA_RECORD`, exactly as the
    settled `record_form` does.
  - State whether the unit and rollback `NATIVE` forms enter the grammar in 7a. If they do, the disabled ones give
    `SCHEMA_UNSUPPORTED`. If they do not, give T2's expected code as `SCHEMA_RECORD`.

### B3. R6's claim that "a carrier `AUTHOR` result can already supply the counting revision assessment" is false for an unchanged-tree D1/D2 cutover under §10.2

- **Owners.**
  - Catalogue §10.2 (`mechanism-catalogue.md:1309`): an assessment entry names "`rid` of `s` in the frame the record
    declares, **at its admission**".
  - Catalogue §19.5: the cutover record is admitted only "once `X`'s `TASK_RESULT` is admitted".
  - §10.2 (`:1308`): in a frame where `X` "starts `s`'s tenure", `ι` is `X`'s enactment, and "where `X` changes
    neither" the admitted run applies.
- **Code.** `Runs.named` (`derivation/runs.py:95-111`) evaluates `frame_state` at the record's own position.
  `counting_premise` (`runs.py:162-171`) reads `in_run` through it.
- **Why it fails.** For an unchanged-tree carrier, at the `TASK_RESULT`'s position the frame holds no cutover record.
  `Runs.rid` (`runs.py:82-93`) therefore returns `admitted_run`, since revision, scope and kind are unchanged. After
  the record, R6 makes the frame run `(s, 'enactment:' + task)`. The carrier's own assessment names the earlier run,
  so it never counts in the cutover frame.
- **Draft.** Line 270-272 asserts the opposite: "A carrier `AUTHOR` result can already supply the counting revision
  assessment". T9 (line 379) then leaves the unchanged-tree expectation unpinned.
- **Failure scenario.** A builder makes the sentence true by computing a record's named run with later cutover
  records visible, so the run changes retroactively. That breaks "at its admission" and SD-25's no-mapping property,
  and T13's determinism cannot detect it, because two histories agree with each other. A builder who follows the
  owner literally instead gets the draft's statement wrong, and has no expected value to test against.
- **Repair.**
  - Pin the expected values. For an unchanged-tree D1/D2 cutover, a revision assessment admitted before the cutover
    record names the pre-record run and does not count. `REVIEW(s, r)` stays derived until a counting record
    admitted after the cutover record answers it: a task answering `REVIEW(s, r)`, or a later carrier result.
  - For a changed-tree carrier, the result's run is `X`'s enactment both before and after the record. Say whether the
    LEGACY-mode AUTHOR brief and slot even require `revision_assessments` there (mode at issue).
  - Add the "earlier assessment does not count after the record" case to T9, citing §10.2, and add the retroactive
    run naming as a mutant.

## Notes

- **N1. The `/3`-exact readings `/4` widens.** R1 says `/4` keeps `/3`'s attention, carrier and offer semantics. The
  predicates that are literally "exactly `ssds-rules/3`" are accepted readings with their own owners: R181 (attention
  activation), R186 (request classification), R189 and SD-212 (resume gate), L9e's per-system suspension branch
  (R193), and `fixture_collection_admission`'s `/3` entry. Name each as a reading revised for `/4`, with an
  old-system counterexample. "Audit individually" alone leaves the change silent.
- **N2. Old-system fold of the new form.**
  - Today `History._fold` validates `MODE_TRANSITION` only on `/3` (`history.py:144`). On `/1` and `/2` it folds
    `fields["mode"]` directly (`history.py:193`).
  - If `record_violations` accepts `{subject, from, to, quiescence}` on every system (R2's "one canonical grammar"),
    then a manufactured `/1` or `/2` fixture history carrying it would raise `KeyError`, not `Undecidable`.
  - State that `_entry_system_problem` refuses the new form on every system other than `/4` (on `/3` as well), and
    add a `/1` and `/2` case to T2 or T15.
- **N3. Revision-11 dependency.** The draft makes 7a consume `codex/g2r11-build`'s final behaviour (lines 30-34).
  That branch is not in the repository, and GL's 7a row waits only on L9f and L9e. Make it an explicit build
  precondition of slice 4, or name the obligation identities that shift with it, so no slice is accepted against the
  baseline strand.
- **N4. `/4`'s meaning changes in place at 7b-i.** R8's readback `Undecidable` and the integration refusal flip at
  7b-i under the same system ID (the precedent is L8m on `/3`). Disclose that 7a-era fixture ledgers are not
  replay-stable across 7b-i, and tag those tests as the draft already intends.
- **N5. Slice and test mapping.**
  - T15 is listed under slice 1, but its replay, corruption and premature-integration halves need slice 2's record
    and guard.
  - T9 sits in both slices 3 and 4.
  - Give each test one slice, the first at which its real owner exists.
- **N6. Designation domain when the carrier changes `s`'s domain or scope.** R3 step 4 reads
  `[domains.<domain(s)>]` without saying whether that is the domain at the held head or in the carrier frame. That
  case combines a domain change with a cutover. Name which, or refuse it.
- **N7. `ENACTMENT_FRAME` for window refusals.** It is a reasonable D4 choice, since GL's 7b-i row puts
  `ENACTMENT_CUTOVER` at integration. The register still refuses rollback-window failures at the record's own
  admission with `ENACTMENT_ROLLBACK`, and B9-G19's placement is open. Tag the 7a window tests as possibly re-coded by
  7b-i.
- **N8. A `/4` Dispatcher composition for T13.** `fixture_collection_admission` stays `/3`-only (R1;
  `admission/request.py:87-88`). T13's "real Dispatcher/brief consumer" therefore needs a named scratch composition,
  as L9d used. Name it, so the consumer is the production `schedule` and `brief_for` path.

## What I verified (at `5ce7068e`, code read in a read-only clone)

- **R1.** SD-229 (`STAKEHOLDER-DECISION-…:1718-1720`) authorizes a new system ID at signed fixture genesis, and "the
  ID's name is the detailing's". So `ssds-rules/4` is a D4 choice, not a Manual or D3 change. The register's "Where
  they are built" (`SHADOW-D4-WORKPLAN.md:358-362`) agrees. `/4` inheriting `/3` follows SD-202's precedent
  (`/3` = `/2` + L8k/L8n). The activation inventory covers all 22 files that reference the system constants
  (`SUPPORTED_SYSTEMS` and the rest, at `ledger/schema.py:22-27`). `_system_problem` (`history.py:773-779`) refuses
  adoption to or from `/3` only, so `/4` needs its own refusal, as R1 says.
- **R2.** `is_mode` is closed (`schema.py:135-139`), and `MODE_TRANSITION.mode`, `from` and `to` use it
  (`schema.py:525-526`). `record_violations` applies kind-field grammars (`schema.py:723-725`) and the form check
  (`:765`, `:807-820`). D-C7-OBJECTS for `mode` is met as the draft says. The construction argument for the new
  `quiescence` member holds: an unknown kind field is refused at admission and at authenticated read (the probe log
  shows it), so no readable ledger can carry it.
- **R3.**
  - `admit_lifecycle` (`engine.py:928-1104`) holds the opt-in and F1-first order (`:951-955`), the human approval
    over ledger, position and head (`:1013-1022`), and the `/3` subject rule `frame == ADMITTED` (`:1053-1055`).
  - The generic duplicate check follows field validation (`:1080-1082`). The draft's order (semantic duplicate
    first) is compatible with it.
  - `cutover_holders` exists in policy (`state.py:185-195`).
- **R4 and R5.**
  - `History._fold` folds `fields["mode"]` for any subject form (`history.py:193`), so the draft's warning is
    correct.
  - `Frame.exists` and `no_frame` both read `structural.findings` (`frames.py:117-124`, `:165-175`), so placing the
    source mismatch there keeps them consistent. `STRUCT_MODE_MIXED` is a merit prefix (`checks.py:67`), so at 7b
    the carrier takes a new iteration, matching catalogue §19.5's "the work needs a new iteration".
  - `_release_and_modes` emits `STRUCT_MODE_MIXED` on a mode change (`structural.py:185-206`), and
    `Frame.mode_spec` reads only mode assignments (`frames.py:188-191`).
  - `ACCEPTANCE_KINDS["NATIVE"] == ("ACCEPTANCE",)` (`state.py:31`).
  - `enactment_preflight` is gated on `MODE_INHERITANCE_SYSTEMS`, and `_proof` is promotion-specific (needs a
    `source_subject`; `enactment.py:28-71`).
- **R6.** `Runs.rid` has no mode clause (`runs.py:82-93`). Catalogue §10.2 makes the cutover's run `X`'s enactment,
  including an unchanged tree (`:1308`), so R6's run identity is faithful. See B3 for its counting consequence.
  SD-230 and register row 3 read "the cutover gate" as the ordinary gates, with no separate `GATE`, as R6 says.
- **R7.** Task authentication checks `governs.ruleset == system` under `MODE_INHERITANCE_SYSTEMS`
  (`authenticate.py:332-334`).
- **R8.**
  - `SCHEMA_UNSUPPORTED` is in `REASONS`, but it is neither a member of `MERIT_CODES` nor matched by
    `MERIT_PREFIXES` (`checks.py:29`, `:67-76`). The engine's merit test (`engine.py:837-839`) therefore treats it as
    non-merit, consistent with batch 10's B9-G11 reading.
  - It is the established token for unbuilt capability (`engine.py:6`), and `integration_codes` exists
    (`engine.py:2450`).
  - The guard therefore spends no retry budget and records no refused `X`. Code reading only; nothing was built.
- **R9.** `Admission.lifecycle_kinds` defaults to empty (`engine.py:216`), with `OPT_IN_LIFECYCLE` at `:1840`.
  Neither `observe_only` (`request.py:50-61`) nor `retire_shadow.admission` (`scripts/retire_shadow.py:42-43`) opts
  in. `shadow_boundary` refuses any non-Phase-F kind (`engine.py:148-150`). `admit_genesis` admits non-default systems
  only with `fixture_ruleset=True` (`genesis.py:384-413`), and its production callers (`scripts/shadow_genesis.py:138`,
  `scripts/difference_study.py:104`) pass the default. The unreachability argument holds without opening a real
  ledger. The draft rightly also lists the shared code that is reachable.
- **Completeness against the 7a row** (GL `:6904`; PG `:163`).
  - Each window element (designated human, carrier kind and naming, once per enactment, after integration, admitted
    frame) has a refusal row, a check site and a test, except the definition of "naming" (B1).
  - Each derivation element (source-mode clause, prospective `NATIVE` tenure, §7.6 tenure start, `REVIEW`/`ACCEPT`,
    the cutover decision from the ledger alone, `rid_G`, GR29's ruleset) is present, with B3's counting gap.
- **Boundary with 7b.** R10's table matches GL's 7b-i to 7b-iv and L9g rows (`:6905-6909`). Nothing is absorbed:
  conditions 1-6, `ENACTMENT_CUTOVER` and its placement, the integrating fold, unit, rollback, re-cutover and fencing
  all stay deferred. The temporary guard covers the gap.
- **Group 7 cases** (PG `:318-345`). The 7a halves all have a test: the S5 §19 case (T5), 051cce3 N5 (frame half,
  T11), 362af9f N6 (T4, T9, T13), 61cd09b N6 (a) and (c) (T3, T5), 63ddf91 N5 (a) and the frame half of (b)
  (T4, T11), f03b15e N5's record half (T6), and S5 §7 with a cutover frame (T8, T10). 61cd09b N6 (b), f22b4dc N5 and
  the integration halves stay with 7b. None was dropped.
- **"No stakeholder question."** I agree. SD-228 to SD-232 settle the forms, holders, activation, gate reading and
  condition 2. The system name is delegated by SD-229. The refusal prefixes follow R198's pattern. B1's authority
  match has an owner reading (catalogue §19.5 with §13.2), so it does not need a stakeholder question either.

## Required answers

- **Material findings.** B1, B2 and B3 above, plus notes N1-N8. One probe ran (below). I launched no agents.
- **Realized results or gate evidence.** No scientific results, and no G2, G3 or G4 gate evidence. One
  design-evidence probe ran: the settled S-25 model's `record_form` on six forms (`review/probe-forms.py`, `.log`).
  It imports only the model, at 1-minute load 4.21, as a single process. Null envelope:
  - Examined: the draft, the owners named in the brief, and the production code read at `5ce7068e`. I read the
    author's probe logs and did not rerun them.
  - Not examined: any built `/4`, real Admission or Dispatcher behaviour of 7a, full regression, real ledgers, the
    `g2r11` build, and the author's Codex log.
- **Variants.** One analysis of one candidate (`61f6fac2`). The probe evaluated six fixed inputs against the settled
  model branch only; I evaluated no alternative reading and changed nothing after seeing its results. No delegated
  or resumed work. No held-out data was involved.
