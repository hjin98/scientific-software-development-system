# L9 survey B: Phase G step 7b and what is deferred to it

Read-only survey, governing SSDP 7.2.1, HEAD `50a8b284` (branch `ssds-8.0-graph-native-architecture`). Nothing
tracked was changed. Every repository text read is treated as data. Scope: step 7b (cutover enactment and rollback
at the carrier's integrating admission), step 7a (owed to L9 by SD-192), and what L8e defers to them (R156, R157).
The real-owner reruns and the miscellaneous carries belong to the other surveys.

**Paths used.** The Manual is `orchestrator/docs/ssds-8.0-architecture.md` (§19 at :1213-1296). The file
`workplans/active/SSDS-8.0-GRAPH-NATIVE-DETERMINISTIC-ORCHESTRATION-ARCHITECTURE.md` is the older design workplan,
whose cutover text is in §12.4 and §24; the plans' "Manual §19.x" cite the former. The catalogue is
`orchestrator/docs/ssds-8.0-mechanism-catalogue.md` (§19 at :1962-2040). A11 is
`qualification/ssds80/MANUAL-AMENDMENT-A11-PROPOSAL-SSDS-8.0-INTAKE-MIGRATION-EXTERNAL.md`. The other paths are
abbreviated below: GL = gate-lift plan, PG = Phase G plan, G2 = G2 shadow workplan, SR = stakeholder register.

**Tests run.** The named interpreter was missing at first, and the system `python3` (3.10) could not import the
suite (`tomllib` missing). Once the coordinator rebuilt the interpreter, four modules ran read-only from
`orchestrator/`, all OK:
- `test_gate_lift_l8k_l8n_activation` and `test_gate_lift_l8e`: 69 tests;
- `test_gate_lift_l8k_subject_transition` and `test_gate_lift_l8j`: 11 tests.

They confirm today's `NATIVE` refusals (§2.1) as tested behaviour. Every other code statement comes from reading the
source.

---

## 1. What step 7b (and 7a) must build, as accepted authority states it

### 1.1 Owners and their status

- **L9 row (GL:169).** After §5's cases, "Phase G step 7b ... is detailed and built under the Phase G plan, with what
  L8e defers to it". It cites R157 (unit transitions into or out of `NATIVE`, the quiescence and baseline members,
  `ENACTMENT_ROLLBACK`, `ENACTMENT_CUTOVER`) and R156 (the reconstruction minimum).
- **SD-192 (C41; SR:1395-1399):** "Phase G step 7a's window is owned by L9, together with 7b." The L9 row does not
  name 7a; GL:4878 records SD-192, and GL:4929-4930 still says "no plan now builds" 7a (the pre-answer wording).
  **7a is owed at L9.** No code for it exists (§2).
- **PG step 7a (PG:159).** Its precondition is D-C7-OBJECTS for `MODE_TRANSITION.mode` (done at 6a, GR28).
  - In `admission`, the cutover record's window: a designated authenticated human; the carrier's item of the right
    kind naming `s`; once per enactment; refused after the carrier integrated; refused when it declares the
    admitted frame.
  - In `derivation`, the source-mode existence condition (catalogue §7.4, :1156), and `REVIEW(s, r)`, `ACCEPT(s)`
    and the cutover gate derived in the carrier frame from the ledger alone.
- **PG step 7b (PG:160).**
  - In `admission`, conditions 1-6 checked at the carrier's integrating admission, with §7.6, the quiescence record
    and the human gate.
  - The rollback `MODE_TRANSITION` to `LEGACY(p)` ends tenure.
  - A re-cutover is a new enactment and run.
  - Sources: §19.5, §19.7, §7.6. Cases: 61cd09b N6 (b), f22b4dc N5, and the integration halves of 051cce3 N5,
    63ddf91 N5 and f03b15e N5.
- **The PG plan's standing.** Its status is "DRAFT ... proposed, not accepted" (PG:20). SR item 87 (SR:629) "accepts
  no Phase G plan revision as a whole". Each step was detailed, checked and built under that draft, so the L9 row
  hands 7b to a plan that is unaccepted as a whole. This is the existing practice, not a new defect, but each part
  needs its own detailing and check.

### 1.2 Manual (accepted text, A1-A11)

- **§19.1 (:1226).** Mode changes only by an admitted `MODE_TRANSITION`.
  - "a cutover's, and every unit's transition, at the integration that carries it (§19.5; such a record declaring
    the admitted frame is refused), any other at its admission. It ends the subject's tenure."
  - A unit entering `NATIVE` is a cutover of that unit.
  - A unit leaving `NATIVE` is a version rollback, "only to a `LEGACY(p)` subject, by a human-gated record naming the
    baseline from which that process resumes".
  - `NATIVE` to `UNGOVERNED` is refused. No transition into or out of `UNCLASSIFIED`.
- **§19.5 (:1254-1268).** Conditions (1)-(6).
  - (1) Reconstruction status at least the policy minimum (§0.6), "read on the subject's pre-cutover triple in the
    state against which the carrier's integration is validated" (A11).
  - (2) A current `MIGRATION`-class equivalence, or a separately governed change.
  - (3) The owner's prospective acceptance of the native revision in the carrying frame.
  - (4) For a carve-out, promotion first and the legacy owner's release (§19.6).
  - (5) A quiescence record listing every known in-flight legacy run on the subject as drained, pinned or migrated,
    "attested complete by the human gate (M6)".
  - (6) The human-gated cutover decision.
  - **The carrier.** A transformation of an accepted item naming the subject: `AUTHOR` for D1-D3, `MIGRATE`
    otherwise, possibly with an unchanged tree. The cutover `MODE_TRANSITION` is a human record in the carrier's
    frame, admitted only while that enactment has not integrated and only once per enactment. Conditions 1-6 are
    checked at the carrier's integration, which enacts the transition.
  - **Fencing.** A cutover whose carrier is then fenced or overtaken leaves the subject `NATIVE` on legacy bytes and
    invalid until re-applied as a new enactment or rolled back (§32.2).
  - **A unit's cutover (A11).** Conditions 1-6 are read on the subjects, never the unit:
    - (1) `S`'s status, at least `T`'s domain minimum;
    - (2) the equivalence on the moved unit's content;
    - (3) the prospective acceptance of `T`'s new revision;
    - (4) a `LEGACY_RELEASE` of the unit's scope, with no promotion first;
    - (5) the in-flight runs touching the unit;
    - (6) the decision.
- **§19.7 (:1274).** Rollback is "version rollback to the immutable pre-cutover baseline (B2): stop Admission for
  the affected scope, resume the pinned baseline process there (resolved from `PROTOCOL-RELEASE-STATE.yaml`, never
  guessed), repair SSDS separately".
  - The `MODE_TRANSITION` back to `LEGACY(p)` ends tenure, so pre-cutover imports never revive and a fresh
    `LEGACY_ACCEPTANCE` is needed.
  - A cutover lost inside an abandoned interval leaves the retained mode, with imports withheld.
- **§0.6 (:234).** "cutover reconstruction minimum | `RECONSTRUCTED` for D1-D3, `PARTIAL` for D4 | policy | §19.5".
- **§32.2 (:1895-1909).** Discloses the fenced-carrier residue, conditions 1 and 6 coming from one judge, and a
  unit from `UNGOVERNED` having no way back.
- **§19.9 (:1286, :1296).** Shadow genesis keeps every subject `LEGACY(p)`/`UNGOVERNED`; moving one to `NATIVE`
  is a cutover under G4.

### 1.3 Catalogue §19.5 (:2000-2016; binds through the register's §19 row)

- **Condition 5.** The cutover record itself lists the in-flight runs ("open workplans, branches and tasks bound to
  `p` that touch `s`"), each `DRAINED`, `PINNED` (an isolated workspace under `p`) or `MIGRATED` (explicitly
  re-bound by its owning authority). The human gate attests the list complete to its knowledge.
- **The record.** Once `X`'s `TASK_RESULT` is admitted, the human the actor policy designates records the cutover
  `MODE_TRANSITION` directly, declaring frame `id(X)`. Admission admits it only while `X` has no admitted
  integration, only for the carrier kind naming `s`, and only if no cutover record of `s` is already admitted in
  that enactment's frames; otherwise it is refused (`ENACTMENT_*`).
- **The integrating admission.**
  - It requires `s`'s admitted mode to equal the record's source mode.
  - A pending second carrier has no frame (§7.4).
  - If the carrier integrates first, the cutover needs a further iteration.
  - In the frame, `s` exists in its prospective `NATIVE` tenure, so `REVIEW(s, r)`, `ACCEPT(s)` and the cutover
    gate are derived there.
- **Runs.** The run the cutover starts is `X`'s enactment. A re-cutover after rollback is a new task, enactment
  and run.
- **Fencing.** After a fenced or `OVERTAKEN` carrier, `s` stays `NATIVE` and invalid. A re-application is an
  ordinary `NATIVE` change, with conditions 1-6 not re-checked.

### 1.4 G2 register rows

- **§19 row (G2:196), ACCEPT.** "the cutover record is admitted only while its carrier's enactment has not
  integrated, once, for a carrier of the right kind naming the subject". Case: S5 §19
  `cutover_record_after_carrier_integrated_refused`.
- **S-5 status row (G2:252), REPLACE.** "cutover condition 1 read on the pre-cutover triple in the integrating
  state"; "SC-G2's threshold stays its own amendment's (SD-125)".
- **S-5 units row (G2:253), REPLACE.**
  - `MODE_TRANSITION {unit, from, to}`, "with the quiescence list for a cutover and the resumed baseline for a
    rollback", in frame `id(X)` (`ENACTMENT_FRAME`).
  - Into `NATIVE`: a unit cutover with conditions 1-6 read on the subjects.
  - Out of `NATIVE`: only to `LEGACY(p)`, "by a human-gated rollback record naming the baseline"; to `UNGOVERNED`
    refused (`ENACTMENT_ROLLBACK`).
  - Without its record: `STRUCT_MODE_MIXED`.
- **G2 §2 item 1 (G2:90).** "No `NATIVE` mode, no cutover, no `MODE_TRANSITION` to `NATIVE`". GR1 (PG:347-349),
  confirmed by SD-105 (SR:599-603), reads it as binding real subjects only. Fixture and scratch cutovers are
  enacted; on a real ledger no subject changes mode.

### 1.5 A11 (accepted, SD-138)

- §4.6 (A11:172-186), as in §1.2.
- §4.11 (A11:258, :269): the reason codes `ENACTMENT_RELEASE`, `ENACTMENT_ROLLBACK`, `ENACTMENT_FRAME`, and the
  unit form "(`unit`, `from`, `to`; the quiescence list when it is a cutover; the resumed baseline when it is a
  rollback)".
- §5 (A11:322): SC-G2's amendment reads §19.3's status for its §19.5 leg. "A11 defines the status and only
  condition 1's use of it."
- §6 (A11:346): `NATIVE` to `UNGOVERNED` refused.
- **§8 discriminators for 7b** (A11:384-397):
  - **#8.** A downgrade admitted after the carrier's base fails condition 1 at integration; a status exactly at the
    minimum passes.
  - **#9, the `NATIVE` legs.** A unit out of `LEGACY(p)` into `NATIVE` needs the release. A domain move into
    `NATIVE` needs the domain release, which fails closed under SD-111.
  - **#10.** Every unit transition declaring the admitted frame is refused. A unit into `NATIVE` integrates only
    when each of conditions 1, 2, 3, 5 and 6 holds, and dropping any one refuses it. Out of `NATIVE` without a
    rollback record is refused; to `UNGOVERNED` it is refused even with one.
- **Model.** `qualification/ssds80/models/a11_model.py:274-318` (`condition_1`, `unit_move`; codes
  `ENACTMENT_ROLLBACK`, `ENACTMENT_CUTOVER`, `ENACTMENT_FRAME`). Cases in `cases_a11_model.py`:
  `condition_1_reads_the_integrating_state` :385, `condition_1_holds_exactly_at_the_minimum` :393,
  `cutover_gate_holder_records_status` :418, `every_unit_transition_declares_the_carriers_frame` :429,
  `frame_checked_whatever_the_modes` :439, `domain_release_needed_into_native_too` :446,
  `move_from_legacy_into_native_needs_the_release` :461, `move_out_of_native_is_a_rollback_to_legacy_only` :471,
  `move_into_native_reads_the_receiving_subject_and_the_source` :477, `unit_cutover_needs_each_condition` :484.
  Further cases: `cases_gl_offer_mode.py:85` (`cutover_condition_1_against_policy_minimum`) and `:103`
  (`move_into_native_is_a_cutover`). No test under `orchestrator/tests/ssds` names any of these cases (grep).

### 1.6 R156 and R157 (GL:6050-6092) and C36/SD-187

- **R156.** `cutover_holders` was added and confirmed. "Not added at L8e": the "cutover reconstruction minimum ...
  consumed only by L9's cutover". With `cutover_holders` absent there is "no additional designation ... L9's
  cutover consumer reads" the acceptance-eligibility branch (GL:6066-6067).
- **R157.**
  - Lifecycle target kept `none`, a disclosed tension with A11 §4.12's "target".
  - A unit form with `NATIVE` on either side is refused `SCHEMA_RECORD` until L9's 7b.
  - "Its quiescence list (catalogue §19's `DRAINED`, `PINNED`, `MIGRATED` runs) and its resumed baseline belong
    there, in one form shared with the subject-level cutover and rollback records."
  - "This leaves the baseline's identity type open rather than guessed: a commit, or a protocol-release token
    resolved from `PROTOCOL-RELEASE-STATE.yaml`. It is the weakest point the survey found."
- **R160 (GL:6138).** The codes "L9, with NATIVE (R157): `ENACTMENT_ROLLBACK`, `ENACTMENT_CUTOVER`". SD-187
  confirms the tokens (SR:1368).
- **SD-187 (SR:1369-1370).** "Not confirmed here, named as later: the reconstruction minimum (L9) ... and the
  quiescence and baseline members (L9)." So each needs a stakeholder schema confirmation like C36's before it is
  built.

### 1.7 Cutover condition 1 and L8j

- L8j's detailing (`workplans/active/SSDS-8.0-G2-L8J-DETAILING-DRAFT.md:14`): the status owner "must be usable by
  L9 at its held pre-cutover state".
- :28: "The actual cutover consumer, its policy minimum and mode transitions remain L9/L8k as allocated."
- L8 survey B (scratch `scratch-l8-2026-11-11/l8-survey/survey-B.md:127-141`) lists what 7b consumes:
  - the record;
  - `status(subject)` on any derived state;
  - the minimum and designation keys;
  - for a unit, `S`'s status against `T`'s domain minimum.

### 1.8 SC-G2's §19.5 leg

- SD-125 (SR:723-729): "its §19.5 leg needs a 'reconstructed ancestor' predicate". That is §19.5's first paragraph,
  where descendants relying on a proposed upstream unit stay provisional. It is not cutover condition 1.
- A11 §5 separates the two explicitly. SC-G2 is about validity of reliance (`P` against `F`), not an enactment
  condition.

### 1.9 Group 7 discriminators that need an integrating admission

PG §4 (:327-338) and GR8 (PG:368). All except 441cf5c N8 sit at 7a/7b.

| Discriminator | What it asserts | Step |
|---|---|---|
| S5 §19 `cutover_record_after_carrier_integrated_refused` (`cases_s5_14_25.py:25`) | the record window | 7a; "not in the test tree" (confirmed) |
| 051cce3 N5 | a refused second carrier | 7a frame half, 7b integration half |
| 362af9f N6 | obligations from the ledger alone | 7a |
| 61cd09b N6 | (a) and (c) at 7a; (b) conditions at integration, with "no retry within the enactment is asserted" | 7a, 7b |
| 63ddf91 N5 | (a) admitted frame; (b) parallel carriers | 7a, 7b |
| f03b15e N5 | the carrier integrating first | 7a record half, 7b end to end |
| f22b4dc N5 | re-cutover after rollback | 7b |

The review labels collide with group 3 and group 4 discriminators of the same names
(`tests/ssds/test_group3_discriminators.py:66,90,171,237,249`; `test_gate_lift_l6e_assembled.py:156,192`). Group 7
tests must cite "group 7" to stay traceable.

---

## 2. What exists in `orchestrator/src/ssds/`

### 2.1 Current refusals of `NATIVE`

- **Unit form, `SCHEMA_RECORD`.** `ledger/schema.py:806-820`, `_mode_transition_form_problems`, :818-819: "a unit
  MODE_TRANSITION to or from NATIVE waits for the cutover (L9)". The kind is declared at :525-526 with no
  quiescence or baseline member.
- **Subject form at `admit_lifecycle` and at replay.** `derivation/mode_moves.py:258-283`,
  `subject_mode_problems`, :279-280: "a transition to or from NATIVE is a cutover or a rollback (step 7)".
  - It is called by `admission/engine.py:1053`.
  - It is also called by `History._fold` at `derivation/history.py:144-160` under `/3`, which raises `Undecidable`.
  - Tested: `tests/ssds/test_gate_lift_l8k_l8n_activation.py:179-189`, `test_phase_g_step6.py:263-264`,
    `test_gate_lift_l8e.py:404-420`.
- **The `/3` subject form must declare `ADMITTED`.** `engine.py:1054-1055` and `history.py:766-767`. So a subject
  cutover record in frame `id(X)` is refused today.
- **Geometry.** `mode_moves.py:51` (`cross_mode_moves`) skips any edge involving `NATIVE`
  (`{before[0], after[0]} - OPERATIVE_MODES`), so a `NATIVE` crossing falls to `unexplained_mode_paths` (:85-119)
  and is refused as unexplained (`STRUCT_MODE_MIXED`).
- **Genesis.** Real genesis allows only `LEGACY`/`UNGOVERNED` (`admission/genesis.py:60, :102, :274`). Fixtures
  patch it (`test_phase_g_step6.py:464`).
- **Opt-in.** The lifecycle opt-in (`engine.py:1837`, `OPT_IN_LIFECYCLE`; :953-957) defaults closed. No production
  composition passes it (GR9). F1 refuses on real ledgers (GR13).

### 2.2 The carrier's integrating admission path (L7e and later)

- **`integration_codes`** (`engine.py:2410-2497`) computes steps 3-4 and later on `D_n[Y]`:
  - structural findings;
  - conformance;
  - offers;
  - reviews;
  - write scope;
  - `AUTH_PROTECTED`;
  - `ENACTMENT_MISSING` from `enactment_preflight` (:2471-2474);
  - L8k's `move_approval_code` (:2475-2479);
  - C34;
  - `CYCLE_SUPPORT`;
  - step 8.

  This is where a cutover-conditions check would join. Nothing in it reads a cutover record.
- **`derivation/enactment.py:28-40`, `enactment_preflight`.** The prospective-acceptance proof (Manual §7.6) covers
  only `frame.structural.tenure_starts`, which come from structure. A cutover changes mode without changing
  structure, so its tenure start is not among them.
- **`support.prospectively_accepted` and `prospective_witnesses`** (`derivation/support.py:420, :437`) exist and are
  reusable for condition 3.

### 2.3 `MODE_TRANSITION` handling

- **Unit form (L8k).**
  - `engine.py:1040-1051`.
  - `mode_moves.transition_problems` (:122-167): the frame `{transformation: X}`; a pending original carrier; exact
    `from` and `to`; a `LEGACY` source names one release by identity.
  - `move_approval_code` (:170-196) returns `ENACTMENT_MISSING` or `REF_TARGET` at integration.
  - `_current_approval` and `signed_mode_approval` (:229-256).
  - The fold records no unit-level mode (L8k detailing §4). Membership plus the endpoint modes give the part's mode.
- **Subject form (6b, aligned by SD-192).**
  - `engine.py:1052-1056`; `legacy_release.subject_release_problems` (`derivation/legacy_release.py:247`).
  - It acts at its own lifecycle entry: `history.py:193-195` sets `mode[subject]`.
  - Tenure includes the mode in its signature (`derivation/state.py:726-738`), so a `NATIVE` to `LEGACY(p)` move
    already ends tenure mechanically. The lock-2 test pattern is in 6b.

### 2.4 `LEGACY_RELEASE` (L8i, SD-194)

- `schema.py:527`; `engine.py:1057-1063`.
- `derivation/legacy_release.py`: `release_problems` :103, `applicable` :155, `eligible_releases` :211,
  `move_release_applies` :234.
- The designation is `[legacy_owners]` (`state.py:174, :202, :247-250`). With no designation, release is refused.

### 2.5 Reconstruction status (L8j)

- `derivation/reconstruction.py:162-222`, `reconstruction_status(support, subject)`. It reads `support.s`'s current
  view.
- For condition 1 it must be called on the held (integrating) state's pre-cutover triple. A frame state's view is
  the post-cutover one.
- Counting reads `acceptors` and `cutover_holders` (:178-179, :214-215); with `acceptors` absent every
  authenticated human counts (R156's disclosure).
- `Policy.parse` (`state.py:177-202`) has **no reconstruction-minimum key**.

### 2.6 The cutover-record-in-carrier-frame window

- **Unit records (non-`NATIVE`, L8k).** Built: `engine.py:1040-1050` requires the carrier to be pending;
  `transition_problems` requires an unintegrated submission.
- **Subject cutover records.** None. There is:
  - no carrier-kind check (`AUTHOR`/`MIGRATE` naming `s`);
  - no once-per-enactment check;
  - no source-mode clause in `Frame.exists` (`derivation/frames.py:116-124`);
  - no prospective `NATIVE` mode in the frame (`Frame.mode_spec`, `frames.py:188-191`, reads only `initial_modes`).
- `grep -i cutover|quiescen|rollback` over `src/ssds` finds only comments and the L8j/R156 key.

### 2.7 Reason codes

- `admission/checks.py:30-60` holds `ENACTMENT_MISSING` but no `ENACTMENT_CUTOVER` or `ENACTMENT_ROLLBACK`.
- `ENACTMENT_FRAME`, `ENACTMENT_RELEASE` and `REF_MODE`, which R160 allocated to L8k and SD-187 confirmed, also
  appear nowhere in `src/ssds`.
- L8k realized those refusals as `EntryInvalid` messages, `ENACTMENT_MISSING` or `REF_TARGET` (see the L8k
  detailing draft:17). This is an existing discrepancy for L10's disclosure list, not 7b's to resolve. 7b should
  decide explicitly which of its codes are `REASONS` members and which are lifecycle `EntryInvalid` reasons.

### 2.8 Activation

- `/3` (`L8KN_RULESET`, `schema.py:24`) cannot be adopted from or to another system (`history.py:775-780`).
- The fold rejects every `NATIVE` subject record and every unit record not admitted under `/3`.
- Precedent: SD-196 and SD-202 put each semantic widening behind a distinct system ID at signed fixture genesis.

### 2.9 Tests that exist for this area

`test_phase_g_step6.py`, `test_gate_lift_l8e.py` (R157 schema), `test_gate_lift_l8i_*.py` (release, enactment,
modes, integration), `test_gate_lift_l8j.py`, `test_gate_lift_l8j_revisions.py`, `test_gate_lift_l8j_bindings.py`,
`test_gate_lift_l8k_unit_transition.py`, `test_gate_lift_l8k_subject_transition.py`,
`test_gate_lift_l8k_l8n_activation.py`, `test_gate_lift_l7e.py`, `test_gate_lift_l7f*.py`. None exercises a
cutover, a rollback out of `NATIVE`, condition 1 at a consumer, or any group 7 discriminator.

---

## 3. Gaps

Each gap gives what is missing, its owner, what it depends on, and whether accepted authority fixes the behaviour
or a Stage S case (no row) or a Manual amendment (D3 semantics) is needed first.

- **B9-G1: the subject cutover record window (7a, admission).**
  - Missing: admit a subject `MODE_TRANSITION` into `NATIVE` declaring frame `{transformation: X}`. Admit it only
    from the designated human, after `X`'s `TASK_RESULT` is admitted, while `X` has no admitted integration, when
    `X`'s item is `AUTHOR` (D1-D3) or `MIGRATE` (D4) and names `s`, and when no cutover record of `s` is already in
    that enactment's frames. Refuse it when it declares `ADMITTED`.
  - Refusals to lift: `mode_moves.py:279-280`, `engine.py:1054-1055`, `history.py:766-767`.
  - Owner: PG 7a, owned at L9 by SD-192. Depends on B9-G2, B9-G6 and B9-G18.
  - Authority fixes it: Manual §19.5, register §19 row, `persistence.cutover_admissible`.
- **B9-G2: the subject cutover and rollback record form.**
  - The 6b form `{subject, mode}` has no source mode, but catalogue §19.5 and §7.4 compare "the record's source
    mode" with `s`'s admitted mode. R157 wants "one form shared with the subject-level cutover and rollback
    records" (quiescence and baseline).
  - No row gives the subject form's members.
  - Owner: GL (R157's deferral). Needs a closed form (D-C7-OBJECTS, L1 pattern) and the stakeholder's schema
    confirmation (SD-187 named it later).
  - Whether `from` is added or read from the held mode is a reading. A new member is a schema change, so it needs
    the confirmation.
- **B9-G3: the quiescence list's closed form.**
  - Catalogue §19.5 fixes the dispositions (`DRAINED`, `PINNED`, `MIGRATED`) and "attested complete" by the gate
    holder.
  - Open: the identity type of a "known in-flight legacy run" (a workplan path, a branch ref, a task id); whether
    an empty list is allowed (it should be, since "every known" can be none; the `PROJECT_FORK` empty-list precedent
    R158 applies); uniqueness.
  - Admission can check only the form. Completeness is the human's attestation.
  - Owner: GL. Needs a reading plus stakeholder confirmation. If the run identity needs semantics that no row
    gives, then Stage S.
- **B9-G4: the resumed baseline member and its identity type.**
  - Manual §19.1 (unit) and §19.7 (subject) say "naming the baseline ... resolved from `PROTOCOL-RELEASE-STATE.yaml`,
    never guessed". The register S-5 row gives "the resumed baseline for a rollback".
  - Open:
    - the type (a commit, or a protocol-release token, per R157);
    - its relation to the target `LEGACY(p)`'s `protocol` token (redundant, or an independent commit);
    - whether `p` must equal the subject's pre-cutover `p` ("the immutable pre-cutover baseline") or may be another
      accepted protocol;
    - how "never guessed" is checked, given that derivation is fed data and reads no release-state file (GR10).
  - Owner: GL. **Stage S at least; candidate SERIOUS CHALLENGE (§6).**
- **B9-G5: the reconstruction minimum policy key.**
  - Manual §0.6 fixes the default (`RECONSTRUCTED` D1-D3, `PARTIAL` D4) and the owner of a change (policy).
  - Missing: a `[domains.<D>]` key, its closed form (one status token), absent means default, and the parse
    refusals.
  - Owner: GL (R156). Behaviour is fixed. The key name and form need the stakeholder's confirmation (SD-187).
- **B9-G6: who may record the cutover decision and the rollback.**
  - Catalogue §19.5 says "the actor policy designates". `cutover_holders` exists (R156), but its absent-key meaning
    for the *decision record* is unsettled. GL:6066 says only that L9 "reads" the acceptance-eligibility branch.
  - Precedent SD-194: with no designation, release is refused.
  - The rollback record is "human-gated", with no designation key at all.
  - Owner: GL. A reading under the SD-194 precedent (fail closed). Rollback designation needs the stakeholder if
    it is anything beyond "a registered human".
- **B9-G7: condition 6 and "the cutover gate".**
  - Manual: "the human-gated cutover decision". Catalogue: the designated human "records the cutover
    `MODE_TRANSITION` directly", yet "`REVIEW(s, r)`, `ACCEPT(s)` and the cutover gate are derived there like any
    frame obligation".
  - `GATE(g)` (catalogue §10.2 :1293; `derivation/workflow.py:867-871`) exists only for policy-named `gates`.
  - No text names the cutover gate's identity, holder or answer kind. Nor does any text say whether the
    `MODE_TRANSITION` itself is the decision (with condition 5's attestation) or a separate `GATE_DECISION` is owed.
  - Owner: GL, then Stage S (no row). **Candidate SERIOUS CHALLENGE (ambiguous; §6).**
- **B9-G8: frame derivation for a cutover (7a, derivation).**
  - Missing:
    - the source-mode existence clause in `Frame.exists` (catalogue §7.4 :1156);
    - `s`'s prospective `NATIVE` tenure in the frame (`Frame.mode_spec` `frames.py:188-191`; `State.tenure`
      `state.py:737` reads history modes, so the frame needs its own mode);
    - the cutover tenure start counted by `enactment_preflight` and §7.6;
    - `NATIVE` `ACCEPTANCE` kinds in the frame (`state.py:31`);
    - `rid_G(s)` = `X`'s enactment for a D1/D2 subject (`support.py:503-505`; catalogue §19.5);
    - obligations derived from the ledger alone (362af9f N6), with no journal.
  - The target `NATIVE` mode's `ruleset` must equal the system in force (`authenticate.py:333-335`; GR29's latent
    ruleset-only difference).
  - Owner: PG 7a. Authority fixes it (register §7.3-§7.5 and §19 rows, catalogue §19.5).
- **B9-G9: the conditions at the integrating admission (7b).**
  - Missing: a cutover check in `integration_codes` (`engine.py:2410-2497`):
    - (1) `reconstruction_status` on the held state's pre-cutover triple against the domain minimum (B9-G5; for a
      unit, `S` against `T`'s domain);
    - (2) B9-G10;
    - (3) prospective acceptance in the frame (B9-G8);
    - (4) carve-out promotion first plus release (B9-G22);
    - (5) the quiescence list present and attested (B9-G3);
    - (6) B9-G7.
  - Emits `ENACTMENT_CUTOVER`, a confirmed token not yet in `checks.py`.
  - Owner: PG 7b. Fixed by Manual §19.5 and A11 #8 and #10, except 2, 5 and 6's open forms.
- **B9-G10: condition 2's semantics.**
  - Open:
    - which unit(s) and revisions a "current `MIGRATION`-class equivalence" names for a (composite) subject
      (`EQUIVALENCE` targets `(u, r_from, r_to, class)`, catalogue :481);
    - whether it holds vacuously when `tree(C) = tree(B)` (§19.5 allows an unchanged tree);
    - what record establishes "a separately governed change".
  - Owner: GL, as a reading. If neither register nor catalogue text settles it, Stage S.
- **B9-G11: the merit class and retry of `ENACTMENT_CUTOVER` and `ENACTMENT_ROLLBACK`.**
  - 61cd09b N6 (b) asserts no retry "since no owner text states one".
  - Precedent: `ENACTMENT_MISSING` and L8k's missing approval are non-merit waits (`checks.py` `MERIT_CODES`; L8k
    detailing).
  - Owner: GL, as a reading, with a test that pins the chosen behaviour.
- **B9-G12: the mode fold at integration (7b, derivation).**
  - A framed cutover must set `mode[s] = NATIVE` at `X`'s integrating `ADMISSION` entry, not at the record's
    lifecycle entry (`history.py:193-195` today).
  - A record whose carrier integrated never acts. A second pending carrier has no frame (051cce3 N5, 63ddf91 N5 (b)).
  - Replay and checkpoints must agree (`history.py` checkpoint tables).
  - Owner: PG 7b. Fixed by Manual §19.1 and §19.5. Depends on B9-G18.
- **B9-G13: a unit into `NATIVE` (B-G6).**
  - Lift `schema.py:818-819` for `to`. Admit `NATIVE` edges in `cross_mode_moves` (`mode_moves.py:51`). Read
    conditions on `S` and `T` (A11 §4.6). `transition_problems` and `move_approval_code` cover the new edge.
  - Owner: GL L9 (R157), built with 7b. Fixed by A11 §4.6, the S-5 row and `unit_move`. Depends on B9-G3, B9-G5,
    B9-G7 and B9-G9.
- **B9-G14: a unit out of `NATIVE` (unit rollback).**
  - Only to a `LEGACY(p)` subject, with a record naming the baseline, in frame `id(X)`, acting at integration. To
    `UNGOVERNED` it is refused `ENACTMENT_ROLLBACK`, and so is a missing rollback record.
  - Owner: GL L9. Fixed except the baseline (B9-G4).
- **B9-G15: a subject rollback `NATIVE` to `LEGACY(p)`.**
  - At its admission (Manual §19.1: "any other at its admission"), human-gated, naming the baseline. Lift
    `mode_moves.py:279-280` for this edge only. To `UNGOVERNED` it is refused.
  - Tenure end is already mechanical. A fresh `LEGACY_ACCEPTANCE` is needed (lock 2, as in 6b).
  - §19.7's "stop Admission for the affected scope" needs a reading: the mode change itself, or an additional
    refusal of requests on that scope.
  - Owner: PG 7b. Fixed except B9-G4 and B9-G6 and the "stop Admission" reading. If that reading needs more than
    the mode change, it goes to the Manual owner.
- **B9-G16: re-cutover after rollback (f22b4dc N5).**
  - A new task, enactment and run. The earlier prospective acceptance counts for no later tenure, and pre-cutover
    imports never revive.
  - Mostly falls out of enactment identity and the tenure signature. Tests are owed.
  - Owner: PG 7b. Fixed (catalogue §19.5, Manual §19.7).
- **B9-G17: a fenced or `OVERTAKEN` carrier after cutover.**
  - `s` stays `NATIVE` on legacy bytes and is invalid. A re-application is an ordinary `NATIVE` change (1-6 not
    re-checked). Resumed legacy edits are foreign changes.
  - The fence and publication machinery exists (L6 and L7). Cutover-specific consumer tests are owed.
  - Owner: PG 7b. Fixed (catalogue §19.5, Manual §32.2).
- **B9-G18: the activation system.**
  - Which ledger system ID carries 7a and 7b's fold semantics. `/3`'s fold today treats a `NATIVE` subject record
    as `Undecidable`; widening `/3` in place changes replay meaning. The SD-196 and SD-202 precedent is a distinct
    system ID at signed fixture genesis.
  - Owner: GL. **A stakeholder decision**, as SD-202 was.
- **B9-G19: the reason tokens.**
  - Add `ENACTMENT_CUTOVER` and `ENACTMENT_ROLLBACK` at their boundaries (integration `REASONS` against lifecycle
    `EntryInvalid`).
  - Note the existing absence of `ENACTMENT_FRAME`, `ENACTMENT_RELEASE` and `REF_MODE` (§2.7) for L10.
  - Owner: GL. Tokens fixed (SD-187). Their placement is a reading.
- **B9-G20: group 7's integration-distinguishing cases.**
  - The S5 §19 case and the six review-named discriminators (§1.9). A11 #8, #9's `NATIVE` legs and #10 at the real
    Admission on fixture ledgers, with the derived index discarded and replay identical.
  - None exists in the tree.
  - Owner: PG 7a and 7b, executed at L9, assembled at PG step 12.
- **B9-G21: governance residue.**
  - The L9 row omits 7a (SD-192). GL:4929-4930 still says no plan builds 7a.
  - PG §6 (:391, :396) still says "step 7b is not built until the gate lift" and "`LEGACY_RELEASE` waits for 7a"
    (superseded by L8i and SD-194).
  - PG's status block (:48-57) lists 7b as blocked.
  - Owner: GL and PG revisions at L9's detailing. Document hygiene only.
- **B9-G22: carve-out cutover ordering (condition 4).**
  - Whether "promotion first" means an earlier admitted promotion or may share the carrier. L8i's promoted subject
    inherits `LEGACY(p)` (SD-191) and needs the release.
  - Owner: GL, as a reading (catalogue: "the subject promoted first"). Stage S only if contested.

**Count: 22 gaps (B9-G1 to B9-G22).**
- Need stakeholder confirmation or decision before build: G2, G3, G4, G5, G6 (rollback), G18.
- Need Stage S: G4, G7, and conditionally G3 and G10.
- No gap needs a Manual amendment on present evidence, unless G4's "pre-cutover baseline" binding or G15's "stop
  Admission" proves to need D3 semantics (§6).

---

## 4. What SC-G2's amendment and the later Manual batch block

- **SC-G2 (SD-125).** It blocks nothing in 7b's enactment.
  - Condition 1 uses A11's status, and A11 §5 says it defines "only condition 1's use of it". SC-G2's §19.5 leg is
    descendants' provisional reliance, not a cutover condition.
  - Effect on 7b: after a cutover, a `NATIVE` subject whose `validity` reliance names a `LEGACY(p)` subject without
    a current import derives `F` (`support.py` `_valid`), not §19.2's `P`. That is stricter, so it fails closed.
  - 7b is buildable with it. Every case whose expected value depends on `P` there is reported unexecuted, and L10
    discloses it.
- **SD-120 (clarification batch).** No listed reading bears on cutover, rollback or the quiescence list.
  - GR29's "designation from silence" covers only the non-cutover subject transition.
  - Not blocking.
- **SD-222 and SD-223 (unowned content and `W`, SC-F1).** A cutover carrier with `tree(C) = tree(B)`, or one
  writing unowned content, meets the SC-F1 interim.
  - Such content enters `W` only if the scope names it. Makers of changes to it are counted among authors.
  - SD-222's open question is whether such an item owes a `REVIEW`.
  - Both fail closed. 7b can be built. L10 discloses any cutover carrier whose review depends on them.
- **SD-111 (domain changes).** A unit or carve-out into `NATIVE` that also changes domain stays `SCHEMA_UNSUPPORTED`
  (A11 #9). This fails closed.

---

## 5. Proposed split of 7b, with order and governing workplan

0. **L9-0, forms and decisions (GL, L9's detailing).**
   - The closed forms and readings for B9-G2, G3, G4, G5, G6, G10, G11, G19 and G22.
   - Stage S cases for G4 and G7 (and G3 or G10 if needed).
   - One stakeholder batch:
     - the schema confirmations SD-187 named as later (the reconstruction minimum, quiescence and baseline);
     - the activation system (G18);
     - the rollback designation;
     - G7's Stage S result.
   - Nothing is built before the answers. GL owns it because these are R156/R157's deferrals and C36's "later"
     list.
1. **7a, the record window and frame (PG §3.x, invoked from L9 under SD-192).**
   - B9-G1 and B9-G8. Fixture ledgers on the new system.
   - Cases: the S5 §19 case, 051cce3 N5 (frame), 362af9f N6, 61cd09b N6 (a, c), 63ddf91 N5 (a, frame half),
     f03b15e N5 (record half).
2. **7b-i, a subject's cutover enacted at integration (PG).**
   - B9-G9 and B9-G12.
   - Cases: 61cd09b N6 (b); the integration halves of 051cce3, 63ddf91 and f03b15e; A11 #8 at its consumer.
3. **7b-ii, a unit into `NATIVE` (PG detailing, with L9-0's R157 forms).**
   - B9-G13. Cases: A11 #9's `NATIVE` legs and #10 (into).
4. **7b-iii, rollback (PG).**
   - B9-G15 (subject, at admission) and B9-G14 (unit, at integration).
   - Cases: A11 #10 (out of `NATIVE`), lock 2 through `NATIVE`.
5. **7b-iv, re-cutover and fencing (PG).**
   - B9-G16 and B9-G17. Case: f22b4dc N5.
6. **Hand-back (GL L9, then PG step 12).**
   - B9-G20's assembly with the group 7 results at their real owners. B9-G21's revisions of both plans.
   - L10 disclosures: SC-G2, SD-222/223, SD-111, §2.7's code discrepancy.

Each part is detailed, checked by a fresh same-family reviewer, built and checked, as in L1-L8. F1 and the
lifecycle opt-in stay closed for every production composition (GR9, GR13). Steps 3 and 4 could swap, since a
`NATIVE` fixture genesis exists without a cutover, but f22b4dc needs 7b-i.

---

## 6. Candidate SERIOUS CHALLENGEs (not resolved here)

- **SC-cand-1, the rollback baseline (ambiguous, possibly inadequate).**
  - Manual §19.1 and §19.7 require the rollback to name "the baseline from which that process resumes ... resolved
    from `PROTOCOL-RELEASE-STATE.yaml`, never guessed", to "the immutable pre-cutover baseline".
  - No accepted text gives:
    - its identity type (R157 calls it "the weakest point");
    - whether it must equal the subject's pre-cutover `LEGACY(p)` or the repository-wide pre-cutover baseline
      (7.2.1 today);
    - how Admission could verify "never guessed", given that derivation is fed data and cannot read the release
      state (GR10).
  - Earliest owner: the G2 register S-5 row (Stage S). If the binding of "pre-cutover baseline" to `p` is itself
    undecided, Manual §19.7 (D3).
- **SC-cand-2, condition 6 and "the cutover gate" (ambiguous).**
  - Manual §19.5 (6) says "the human-gated cutover decision", and condition 5 says "attested complete by the human
    gate".
  - Catalogue §19.5 has the designated human record the `MODE_TRANSITION` directly, yet also derives "the cutover
    gate" in the frame "like any frame obligation".
  - §10.2's `GATE(g)` exists only for policy-named gates. No text fixes whether condition 6 is the signed record
    itself or a separate `GATE_DECISION` on a derived gate, nor that gate's identity, holder or currency.
  - Earliest owner: the G2 register §19 row (Stage S). Manual §19.5 only if Stage S finds the D3 sentence
    insufficient.
- **Not challenges, noted.**
  - §19.7's "stop Admission for the affected scope" (B9-G15) is probably satisfied by the mode change itself. If the
    reading is contested, it goes to the Manual owner.
  - The L9 row's hand-off to a PG plan that is "proposed, not accepted" (§1.1) is existing practice.

---

## Required answers

- **Report your material findings, including from any tools or agents you launched, or state that you have
  none.**
  - Material findings are §3's 22 gaps (B9-G1 to B9-G22) and §6's two candidate SERIOUS CHALLENGEs.
  - In short: no 7a or 7b code exists; 7a is owed at L9 (SD-192) though the L9 row omits it; the subject cutover
    record's form, the quiescence list, the baseline, the reconstruction minimum key and the activation system need
    forms and stakeholder decisions first; condition 6 and the rollback baseline are ambiguous in accepted text.
  - SC-G2, SD-120 and SD-222/223 block nothing in 7b, which can fail closed under them.
  - Also: L8k's R160 codes (`ENACTMENT_FRAME`, `ENACTMENT_RELEASE`, `REF_MODE`) are absent from `src/ssds`.
  - No agents or other tools were launched.
- **Did your work produce, run or review realized results or prepare gate evidence?**
  - It ran four existing test modules read-only (80 tests, all OK; §0) to confirm current refusals. It prepared no
    gate evidence and ran nothing against a real ledger or the network. An earlier `python3` attempt failed on
    import (`tomllib`) and ran no test.
  - Null envelope, examined: the documents and code cited above, by grep and section reads, and those four modules.
  - Not examined: the full GL plan (about 9000 lines; only the L8 and L9 sections, R150-R160 and §1), the remaining
    PG revisions' review records, the Phase F plan, `derivation/frames.py` beyond `exists` and `mode_spec`,
    `workflow.py` beyond gate derivation, the L8i, L8j and L8k closeouts and receipts, and the whole test suite.
    No behavioural verification of the cited code was done.
- **Did your work evaluate more than one analysis, pipeline, preprocessing, model or parameter variant?**
  - No. There was one survey pass, no variants, no selection on results, and no delegated or resumed work.
