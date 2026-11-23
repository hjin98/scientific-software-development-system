# Cross-family check of the 7b-iii detailing draft at `f4c90405`

Governing SSDP **7.2.1**. Claude-family (Anthropic) independent reviewer, `software-design` Review contract. Read-only
of the repository; the only files written are this review and the probe under `review-7b-iii/`.

**Candidate.** `workplans/active/SSDS-8.0-G2-7B-III-DETAILING-DRAFT.md`, blob `7974a70c`, added at `f4c90405` on local
`codex/7b-iii-detailing` (Codex Astra, GPT family). `git diff cd6eb085 f4c90405` touches only that file. Code and
semantic baseline `de7ed2e0`. Upstream proposed drafts: 7b-i blob `a0cff120` (`da36ccba`), 7b-ii blob `83fbe311`
(`cd6eb085`). 7b-ii itself was not reviewed.

**Authority reconstructed from (at `de7ed2e0`):** GL §4.11 (rows 7a, 7b-i..iv, L9g, R198, L9f readings); PG step 7b and
§4 group 7; register revision-10 rows 1 and 3 and their "Effect on older rows"; SD-192, SD-226, SD-228..SD-232; round
batch 10, S-25 (a)-(e), the B9-G11/B9-G15/B9-G19 readings, and the A-B1/E-B1/Codex-recheck lineage; survey B
(B9-G11, G14, G15, G19, A11 #10); Manual §1.5-§1.6, §7.6, §19.1, §19.7; catalogue §8.3 step 4 (b); accepted 7a draft
(R2's staged RN9, T2/T3/T7); model `cutover_gl.py` (`record_form`, `subject_rollback`, `unit_origin*`) and
`cases_gl_cutover.py`. All eight owner-table blobs in the draft match `de7ed2e0`.

## SERIOUS CHALLENGE

None raised by this review. The draft carries SC-L9T1-1 and SC-G2 faithfully. B2 names a register-row-1 reading that
needs an answer from its owner. I raise it as a blocker routed to that owner (register row 1 / SD-228, Stage S if the
text proves insufficient), not as a Serious Challenge: the row's word "tenure" has a definite Manual meaning, and what
is open is whether that meaning was intended.

## Blockers

### B1 — the mixed-origin subject rollback is not fail-closed until C-7b-iii-1 is answered

**Owner text.** Register revision-10 row 1 ("A unit goes into any `LEGACY(p)` subject, unless its current `NATIVE`
stay began by a cutover from `UNGOVERNED`, its own or its subject's (provisional on SC-L9T1-1)"); round S-25 (c)
("Open, with SC-L9T1-1 ... Whether §19.1's 'no way back' bars such a subject rollback is open in the Manual"); SD-226
(today's text stays the baseline; the question is the Manual's). Handoff step 6: SC-L9T1-1 "kept open at its owner".

**Draft.** R3 admits a subject rollback on: an effective subject, full source equality, `ADMITTED`, a current tenure
begun by its own cutover from the target `LEGACY(p)`, and the signer. It checks no origin over the content the subject
covers. C-7b-iii-1 then says: "No new blanket refusal, per-unit latch or exception is authorized by this
recommendation", and that "any dependent producer requiring its decision must wait or return to the owner". The draft
does not say what the built subject-rollback producer does on that history.

**Scenario.** A nested subject `A` inside `P`'s declared scope, `P` `LEGACY(p)`, `A` `UNGOVERNED` (for example after a
promotion and an L8i-released carve-out, which leaves `P`'s frozen scope and tenure in place, Manual §19 "After
promotion"). On the `/4` fixture, `A` is cut over `UNGOVERNED` → `NATIVE` (allowed, SD-226) and `P` is cut over
`LEGACY(p)` → `NATIVE`. Then `A` is demoted into `P`. Both are `NATIVE`, so no transition is needed. `P`'s declared
terms, role, kind/domain and mode are unchanged. In `de7ed2e0`'s signature map (`derivation/s0.py:113-121`: kind,
domain, role, part_of, subject, `scope_id`, covered region) nothing of `P` need change, so `P`'s tenure still begins at
its own cutover. The designated human now signs `P`'s rollback to `LEGACY(p)`. Every R3 check passes, so the record is
admitted and `A`'s ex-`UNGOVERNED` content leaves `NATIVE`. That decides C-7b-iii-1 as "permit" by default, which is
the open leg. I did not execute this trajectory. Whether demotion really preserves `P`'s signature is a D4 fact that
the draft must settle. If it does not, B1 narrows to the routes B2's answer opens.

**Required.** Specify a fail-closed interim at the subject's own admission. Apply R4's derived origin to every retained
unit that `s` covers at `p_c-1`. If any unit's current native stay began from `UNGOVERNED`, refuse with
`ENACTMENT_ROLLBACK`, labelled provisional on SC-L9T1-1 and owner-bound. This is option 3 (defer) made executable, not
a decision for option 1. Alternatively, state an invariant that every route putting ex-`UNGOVERNED` content under
`s`'s scope ends `s`'s tenure, and prove it with a negative test. Add the row to T6 (the mixed-origin case is currently
"excluded to C1" with no expected refusal).

### B2 — R3's literal §1.6 tenure reading conflicts with the record behind row 1 and is settled as D4 rather than asked

**Owner text.** Register row 1: "A subject rolls back only to the `LEGACY(p)` its current `NATIVE` tenure was cut over
from". Manual §1.6: a tenure ends on "a scope change". §19.1 (units crossing): "The move changes the scope, and so the
triple, of each of them". SD-228: "A subject rolls back only to its own pre-cutover `LEGACY(p)`", with no tenure
qualifier. Round E-B1 and the Codex recheck (round, batch-10 lineage) frame the mixed-origin question as "a unit cut
over from `UNGOVERNED` into a `NATIVE` subject cut over from `LEGACY(p)` leaves `NATIVE` when that subject rolls
back". So the batch presupposed that a subject stays otherwise eligible for rollback after a unit cutover into it. The
model's `subject_rollback` reads `cut_over_from` as "the cutover that started the current NATIVE tenure" in a model
with no scope changes, so it cannot tell the two readings apart.

**Draft.** R3 reads "tenure" by §1.6 and treats a later scope or kind tenure start as "no matching cutover means
refusal". It discloses this as an applicability limit and says "No other stakeholder question is needed".

**Consequences.** Any 7b-ii unit cutover into `s` ends `s`'s tenure (7b-ii-R5: "its enlarged scope starts a new
tenure"), and so does any same-mode move, or a unit rollback out of `s` (this draft's R5: "A surviving S's reduced
scope ... new subject tenures k"). Each permanently removes `s`'s whole-subject rollback. That narrows §19.7 version
rollback and puts §31.1 G4's per-subject "demonstrated rollback" out of reach for every subject that ever changed
membership. Under R3, C-7b-iii-1's own scenario ("a unit later cut over from `UNGOVERNED`" into the subject) is not
"otherwise eligible", so the question as posed is vacuous on the history the round recorded. T5's row "new native
tenure from scope change ... `ENACTMENT_ROLLBACK`" cites SD-228 as owner, but SD-228 does not give that value. The
draft's reading gives it.

**Required.** Raise this as a stakeholder question, C-7b-iii-2, at register row 1 / SD-228 (Stage S first if the
register cannot settle it). Options: (a) the literal §1.6 tenure; (b) the current continuous `NATIVE` stay, read from
the last cutover that made `s` `NATIVE`, unbroken by scope or membership changes, which parallels the unit wording;
(c) another delimited rule. Keep the refusal meanwhile, as the draft does, but label T5's scope-change leg
provisional on the answer, not owned by SD-228. Restate C-7b-iii-1 so that it is well posed under each option. Under
(b), B1's interim guard becomes the only thing that keeps the round's recorded scenario closed.

### B3 — the challenge freeze is not applied to the subject rollback, and no reading is given

**Owner text.** Manual §19 (promotion, demotion and restoration paragraph): "every signature change is frozen while an
affected subject is under unresolved blocking challenge or revoked". Manual §1.6: the governance signature includes
the governance mode. Catalogue §8.3 step 4 (b): "No change to the signature ... of any subject is admitted ... while
its current revision carries an unresolved blocking challenge (overridden or not) or is `REVOKED`".

**Draft.** R4 retains the "challenge/revocation freeze" for units. R3's requirement list for subject rollback omits
it, and no test row covers it. The existing lifecycle subject path at `de7ed2e0` (`admission/engine.py:1050-1056`:
`subject_mode_problems`, `ADMITTED`, `subject_release_problems`) has no freeze check, so a builder who follows R3 would
admit the rollback silently.

**Scenario.** A `NATIVE` D1 subject `s`, cut over from `LEGACY(p)`, whose current revision carries an unresolved
blocking `CHALLENGE` or is `REVOKED`. The designated holder signs the rollback, R3 admits it, and the mode and tenure
change at `k` while the freeze holds.

**Required.** Give the reading. Either apply the freeze, with the refusal token at the lifecycle boundary on R198's
pattern and a negative test. Or, if version rollback must stay available as an emergency exit while the subject is
frozen, which is a real tension with §19.7's purpose, route the exemption to the Manual owner and fail closed
meanwhile. Either way, pin it in T4 or T5.

## Notes

- **N1 — the reachability of `ENACTMENT_ROLLBACK` at integration rests on an unstated classification.** R5 puts
  "native stay" into the approval identity, while R7's last row and T15 keep a non-merit `ENACTMENT_ROLLBACK` "if
  naturally reachable". One route keeps geometry and the full source mode intact. While unit-rollback carrier `X` is
  pending, `S` rolls back, goes `LEGACY(p)` → `UNGOVERNED` (6b, with release) and is cut over again from `UNGOVERNED`.
  `NATIVE /4` reappears byte-equal to the signed `from`, and `u`'s origin is now `UNGOVERNED`. Read as approval-identity
  drift, it is `REF_TARGET`, which `engine.py:2515-2518` adds to `integration_merits`, so it is merit and `X` ends. Read
  as a rollback-permission recheck, it is a non-merit `ENACTMENT_ROLLBACK` wait. Both fail closed, but they differ
  materially for Workflow. State which one applies (7b-ii's precedent: source-tenure drift → `REF_TARGET`). Make this
  route T15's reachability witness, or assign it explicitly to 7b-iv. The current sentence, "If all realistic drift
  routes fail geometry/source first", does not cover it.
- **N2 — native-side forms in the old unit shape.** The model's `record_form` gives `ENACTMENT_ROLLBACK` for
  `{unit, from: NATIVE, to: LEGACY(p)}` and `{unit, from: NATIVE, to: UNGOVERNED}`, both missing-baseline rollbacks.
  It gives `SCHEMA_RECORD` for `{unit, from: LEGACY, to: NATIVE}` (probe below). 7b-ii T2's "old unit shape with native
  side → SCHEMA_RECORD" must be split, and R7 row 1's "old native spelling" restricted to `{subject, mode}`. Also pin,
  or declare as D4 following the model, two multi-fault orders: an `UNGOVERNED` target with a malformed baseline, and
  a missing baseline plus an unknown member. The model gives `ENACTMENT_ROLLBACK` for both.
- **N3 — R4's origin-entry wording.** "u's own unit-cutover integration, or the subject-cutover integration when u was
  a member" omits `u`'s own subject cutover, when `u` was itself a subject and was later demoted (S-25 (c): "its own or
  its subject's"). Include it, and add it to T10.
- **N4 — §19.7's loss-boundary sentences have no row.** These are "an unrecoverable admitted loss adds a boundary,
  which composes with a later version rollback" and "A cutover lost inside an abandoned interval leaves the retained
  mode in force". PG §4 asks for a case for each §19.1-§19.7 behaviour. Add a row, or hand it to L9g by name. R6's
  "preserve" sentence is not a test.
- **N5 — the fresh import's evidence.** State whether a fresh `LEGACY_ACCEPTANCE` after rollback may cite the same
  pre-cutover legacy acceptance evidence for an unchanged revision (a new record, with the old import not revived).
  T7 and T18 read "fresh qualifying import" without saying so.
- **N6 — notation.** R3 names the subject rollback's position `k`, R6 names it `p_c`. Use one name.

## Examined with no finding

- **R1, baseline closure and refusal order.** These match the register, S-25 (d)/(e) and `record_form`. `is_commit` at
  `ledger/schema.py:31,60` is lowercase 40/64 only. `recovery` is never `NONE`. Protocol equality is required, and no
  release-state read is made.
- **R2, signer.** It correctly resolves SD-230/S-26 to **SD-231**. The holders are the source native subject's domain:
  `s`, or `S` for a unit. It reuses 7a's `AUTH_ACTOR` mapping and resolves at the original prefix.
- **R5, unit rollback at integration.** It correctly is not a §19.5 cutover into `T`. No native-source
  `LEGACY_RELEASE` is required, since Manual §19.1 requires one for a `LEGACY` source. The record is approval only, and
  the effect is atomic at `k`.
- **R7 placements.** A11 #10's two refusals are a lifecycle `EntryInvalid`. A move with no record stays
  `STRUCT_MODE_MIXED`. The B9-G14 survey wording is correctly treated as superseded by batch 10.
- **R6, "stop Admission".** It is batch 10's recorded reading. §19.1 has `LEGACY(p)` scopes recorded and derived but
  never adjudicated, and ordinary commits and integrations continue. I found no change of Manual meaning. For a unit,
  the boundary is at `k`, consistent with §19.1's unit transitions acting at integration.
- **C-7b-iii-1.** It is genuinely the inherited question: S-25 (c) "Open", E-B1, and the Codex recheck adding the
  mixed-origin history to SC-L9T1-1. The options are sound and the recommendation is reasonable. Its defects are B1
  (not fail-closed meanwhile) and B2 (posed vacuously under R3).
- **R9.** The staged refusals are replaced only on the new stage: 7a T2/T7/RN9 and 7b-ii T2, subject to N2. Old
  receipts are preserved.
- **R10, F1.** Its observation that carrier-free subject rollback is protected by F1 and activation is correct.
- **R11.** It absorbs nothing of 7b-iv (B9-G16/G17).
- **7b-ii reliance.** The draft relies on 7b-ii-R5/R9 (scope changes start new tenures) and on 7b-ii's approval
  identity. Both are faithful to Manual §1.6/§19.1, and I found no 7b-ii reading relied on that I think is wrong. B2
  comes from composing that correct reading with register row 1's word "tenure".

**Out-of-scope finding, for GL/L8k's owner.** The built GR29/6b lifecycle subject transitions (`LEGACY` ↔
`UNGOVERNED`, `engine.py:1050-1056`) also apply no challenge freeze, despite the Manual sentence quoted in B3. It may be
an existing gap. I did not verify whether an accepted reading exempts lifecycle mode records.

## Executed evidence

- `review-7b-iii/probe-form-order.py` and `.log`: one run, load 7.25. It runs the design model `cutover_gl.record_form`
  at `de7ed2e0` (archived to the scratchpad) on 10 fixed forms. Results: native-source old unit shapes give
  `ENACTMENT_ROLLBACK`; `{unit, LEGACY→NATIVE}` gives `SCHEMA_RECORD`; `{subject, from, to}` NATIVE→LEGACY gives
  `ENACTMENT_ROLLBACK`; an `UNGOVERNED` target with a malformed baseline gives `ENACTMENT_ROLLBACK`; a missing baseline
  plus an extra member gives `ENACTMENT_ROLLBACK`; baseline plus quiescence, a null baseline and `recovery: NONE` each
  give `SCHEMA_RECORD`; the valid form gives `OK`. Claim limit: design-model evidence only, no production code.
- Code read at `de7ed2e0`: `admission/engine.py` 1040-1075 (the lifecycle `MODE_TRANSITION` path) and 2510-2519 (merit
  of `move_approval_code`); `admission/checks.py` 60-76; `derivation/mode_moves.py` 115-196 and 264-290;
  `derivation/s0.py` 105-140; `content/view.py` 170-215. Binding check: all owner blobs equal `de7ed2e0`, and the draft
  blob is `7974a70c`.
- Reused, not rerun: Codex's `iii-probes` logs (24 model cases and 12 controls; four baseline tests). They support the
  model and the baseline mechanics only.

## Not examined

7b-ii as such, and 7b-i beyond the readings cited. The full 7a draft beyond R2/T1-T13. Catalogue §19 and §7.4 in full.
`cases_s5_14_25.py` and `cases_s5_7.py`. Whether demotion preserves the enclosing subject's signature in code (B1's
route, not executed). Workflow, Dispatcher, inspector and briefing consumers. T19-T24 were read but not falsified in
depth. No production build, real ledger, network or regression run.

## Verdict

**NO-PASS** (B1, B2, B3). Each needs a draft change or a stakeholder question. None needs code.

## Required answers

- **Material findings:** B1-B3, N1-N6 and the out-of-scope finding on the freeze in the lifecycle subject path, all
  above. No scientific finding. No agents or tools were launched beyond the one probe.
- **Realized results / gate evidence:** none produced, run or reviewed, and no gate evidence was prepared. Null
  envelope: I examined the draft, the owner texts listed above, the cited code at `de7ed2e0`, and one design-model probe
  of record forms. I did not examine assembled 7a/7b behaviour, any of the 24 proposed real-owner rows, real ledgers, G4
  or actual recovery. Materiality: whether a missing check could change rollback permission, authority, membership,
  tenure or F1.
- **Variants:** one probe script, written once and run once, over 10 fixed forms chosen before execution from the
  draft's unpinned orderings. Nothing was selected among variants, and no data, held-out set or tuning was involved.
  Lineage: this review only. No delegated or resumed work.
