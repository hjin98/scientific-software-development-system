---
kind: ssds-stage-s-round-record
governing_protocol_version: 7.2.1
target_system_version: 8.0.0
plan: workplans/active/SSDS-8.0-G2-GATE-LIFT-PLAN.md (§3; SD-131 lets the round run before P1 and P2)
status: >-
  batch 17 (S-44, A18 coverage investigation on request) proposed 2026-12-03; detailing and G2 revision 18 drafted; no check, model execution or build; A18 itself accepted and applied by SD-295 (record item 155);
  batch 16 (S-43, schema-2 gate reason codes) proposed 2026-11-29; first draft 2843f325 NO-PASS in both bounded checks; repaired at 31d8b801, both rechecks PASS; accepted by SD-284 (record item 150) with the SD-281 code-binding narrowing confirmed; no build;
  batch 15 (S-42, SD-280 missing_record_stakeholders) accepted by SD-281, record item 149 after both checks; G2 revision 15 accepted, not built; 76 S-42 cases settled at 57de9470; catalogue amendment A16 applied; no C78; batch-13 relabels completed under SD-279;
  batch 14 (S-39 to S-41, C77: a plan's mode-only cutover, SD-260, with F1 and F2) proposed 2026-11-27 (Claude draft on claude/b14-plan-cutover); Codex Astra review NO-PASS (C3-B1), repaired at 52d062f8, Codex recheck PASS; decided 2026-11-28 by SD-273 (C77 B; record item 146), rows S-39 to S-41 accepted, its Manual and catalogue text amendment A15 (PROPOSED-MANUAL-BATCH-2026-11-28-DRAFT.md; its bounded cross-family wording check passed), accepted 2026-11-28 by SD-276 (record item 147) and applied, its register rows G2 workplan revision 13, accepted by SD-276 and SD-277 (row 2's absent-list rule over every /4 plan-domain ACCEPTANCE), 7b-i-R13 built on ssds-rules/4 (gate-lift plan revisions 221 and 222);
  batch 13 (S-35 to S-38, C75-C76) proposed 2026-11-24; Claude check of 25546748 NO-PASS (B1-B5); Repair 1 (dd7be1bf) rechecked PASS; decided 2026-11-27 by SD-261 (C75 A) and SD-262 (C76 A with C) (record item 145); its amendment text brought to that decided form as proposed amendment A14 (branch claude/b13-decided): Claude check PASS, Codex Astra review NO-PASS (C2-B1), repaired at f59e644a, Codex recheck PASS; A14 accepted 2026-11-28 by SD-272 (record item 146) and applied to the Manual and catalogue (gate-lift plan revision 220), S-38's register rows accepted by SD-279 as G2 revision 14; 140 batch-13 cases relabelled settled in batch 15;
  batch 11 (S-30, SD-237: REVIEW(X) answered by a review that cannot discharge it) decided 2026-11-22 by SD-241 to SD-246 (record item 143), its rows accepted as G2 workplan revision 11 on blob 2aed7f93 at f8c2f819 after the bounded GPT-family check (G2-REV11-CHECK-F8C2F819-CODEX) and a same-family check (G2-REV11-CHECK-F8C2F819-CLAUDE) passed, rows 1, 2(a) and 3 binding and row 2(b) waiting for the Manual §10.2 amendment, 24 cases relabelled settled; proposed 2026-11-22, raising SERIOUS CHALLENGEs SC-SX-1 and SC-SX-2 (confirmed, SC-SX-2 narrowed), its same-family check of revision 0 NO-PASS (B1-B4), revision 1 repaired, its bounded recheck NO-PASS (RB1), revision 2 repaired, its bounded recheck NO-PASS (RB2), revision 3 states the trade-off (C66 split: (a) B-i; (b) REREVIEW through the later Manual batch, a Manual question, interim a fail-closed strand), its same-family recheck PASS (RN6, RN7 applied at 2a7b6087), Codex GPT-family review of 2a7b6087 NO-PASS (B1-B4; F-W1 routed to a separate D4 repair), revision 4 repaired, its same-family recheck PASS (RN8, RN9), Codex bounded recheck NO-PASS (R1, a model blocker), revision 5 repaired, both families' bounded rechecks PASS at 0d5d7d93 (records at 7771d483), its questions C65-C69 answered by record item 143; batch 10 (S-25 to S-28, L9f) proposed 2026-11-20, its same-family check NO-PASS B1-B4 with SERIOUS CHALLENGE SC-L9f-1 (template 5 under a cause drift, confirmed by probe), revision 1 repaired, its recheck NO-PASS R-B1 and R-B2, revision 2 repaired, Codex GPT-family review NO-PASS (B1, B2, B4, B5) raising SERIOUS CHALLENGE SC-L9T1-1 (routed by SD-226), revision 3 repaired, its bounded check NO-PASS C-B1, revision 4 repaired, not re-checked, its questions C53-C58 not asked; batch 9 (C39, S-24) raised SERIOUS CHALLENGE SC-S24 against SD-190's premise, decided by SD-221 (SD-190 replaced: an ADMISSION entry is not an intake object) and SD-222 (the review gap to a later Manual amendment batch), record item 136, its reading and cases accepted after the bounded GPT-family check passed at e68a4a88 (register blob 8c0ccd28); batch 8 (S-18 to S-23) decided by SD-210 to SD-216 (record item 132), Claude cross-family review PASS, the application's bounded GPT-family check NO-PASS B1 repaired and rechecked PASS at 33c646f1, rows accepted; batch 7 (S-15 to S-17) proposed, not checked; batch 6 (L4's S-11 to S-14), decided by SD-161, SD-162; its revision 1: its check NO-PASS B1-B4 repaired (S-11 and S-13 decided by accepted texts, S-12 settled, S-14 a tension for the stakeholder), not re-checked; batches 1-5 complete for P2 (batches 1-5 checked and repaired; S-4, S-5, S-6 and S-10's genesis mapping routed to a Manual amendment (Q-L4); recurrence's firing points to the stakeholder (Q-L5); Reviewed in the gate-lift plan's P2, PASS at 20b4830b; its register rows accepted with G2 workplan revision 5, SD-136; S-4 to S-6 settled by A11, SD-138)
---

Governing SSDP version: 7.2.1.

# SSDS 8.0 — the gate-lift plan's Stage S round

This record holds the proposed settlement of each item of the gate-lift plan's §3, its design-model evidence and
its proposed register row. G2 workplan revision 5 takes the rows into its §4.2 and cites this record for the
reasoning; the different-family Review (plan P2) and the stakeholder's acceptance (P3) judge both. Nothing here is
accepted, and no production code changes before P3.

Evidence: `python3 -I qualification/ssds80/models/run_models.py --seeds`, module per batch, run with the SSDS
runtime interpreter. Expected values are written from the Manual, the stakeholder's decisions and the Phase F and G
readings cited per case, never from running the rules; each refuted reading is a rule a case must fail.

## Batch 1: intake (S-1, S-2, S-2b, S-3)

Model `models/intake_gl.py`; cases `models/cases_gl_intake.py` (45 cases; settled misses 0, refuted readings all
reproduced). Revised after its check (§Checks, batch 1).

### S-1. Realignment after an upheld objection to an enacted `ABSORB` (SC-G1, SD-113)

**Settlement.** After an enacted `ABSORB` of delta `(a, k)`, when the owner upholds a standing adverse disposition
of it (GR26: the owner's standing adverse disposition superseding the vetoed `ABSORB`), derivation derives a
`COORDINATE` decision.
- **Who owes it:** the standing plan's principal, or the human where there is none (§12.5).
- **Key:** `(REALIGN, (a, k))`.
- **Outcomes:**
  - `AMEND`, whose plan change follows in the same request (§15.5): an ordinary item restoring `v0` (SD-113), the
    value `Σ[k]` held just before the adopting admission, in both `Σ[k]` and the declaration. That item is a
    `REPAIR` item, an `AUTHOR` item when `k` belongs to a D1-D3 unit, or, for a cross-domain, kind or domain key,
    a human change (Manual §13.2's domain rule; a kind or domain change also needs SD-111's release);
  - `CHALLENGE`, against the upholding;
  - `ESCALATE`.
- **Existence:** only while the upholding stands and the adopting admission is still the last admission, authored
  or adopted, that set `Σ[k]`.
  - The restoring admission ends it, by ending that fact.
  - An authored change or a later adoption ends it too: the absorbed value is no longer in effect, and restoring
    `v0` would revert later work.
  - A later foreign delta on `k` is its own intake object with its own `INTAKE`, never a reopened realignment, so
    nothing latches (SD-36).
- **After an answer (P2 attempt 2, GB1).** Answering a decision does not end the duty. The route is one chain, as
  the register's post-answer rule makes an item route's (the §10.2/§15.5 row): the first decision is keyed
  `(REALIGN, (a, k))`, each later one `(REALIGN, (a, k), d)`, where `d` is the answer it follows.
  - `AMEND`: the route waits, visibly, while its plan change is pending and then while the restoring item it adds
    is open. The item's integration restores `v0` and ends the duty. If the item closes without that (withdrawn by
    a later amendment, its obligation ended otherwise), or the integrated plan change adds no restoring item, the
    chain's next decision is owed.
  - `CHALLENGE`: the route waits for its adjudication. An upheld challenge relieves the upholding, which ends the
    duty; a dismissed one leaves it, and the chain's next decision is owed.
  - `ESCALATE` answers the decision, and from then on every decision of the chain is held for an authenticated
    human: only a human's answer counts for it. This is the author's proposal, not derived: it realizes §15.5's
    "`ESCALATE` (human attention)" with the register's held-decision pattern. It differs from the item-route rule,
    where "`ESCALATE` answers nothing": §15.5 says that only of an item route, which realignment is not.

  So the restoration SD-113 requires is always carried by restoring work, a pending answer, or an owed decision,
  never by an answer alone. Nothing is redispatched while an answer's work is pending, and the duty ends only as
  above.

This is Manual §16.11 (e)'s own pattern for a reverse-impact duty (a principal's `COORDINATE` decision with
`AMEND`, `CHALLENGE`, `ESCALATE`). It adds no obligation kind, no holder and no `HARD` template: only a trigger
in catalogue §10.2's `COORDINATE` row. The restoring item's write set, domain rule, challenge freeze and
quarantine state are its own ordinary checks. While `k` is quarantined again by a later foreign change, that item's
candidate is refused `STRUCT_REVALIDATE` and iterates (S-2b, Phase F 4c-ii) until the new delta is disposed.

If the upholding is later relieved, no realignment is owed, and the `ABSORB`'s support follows §5.10's relief
rules; that is disclosed.

**Weighed against.**
- The catalogue's literal "realignment makes `decl(T)[k] = Σ[k]`", met at once (SC-G1;
  `realignment_owed_after_upheld_adoption`).
- Deriving on the veto alone (`veto_without_upholding_derives_no_realignment`).
- Restoring after later work (`authored_change_after_adoption_ends_realignment`,
  `restored_then_new_foreign_change_does_not_reopen`).
- Revision 3's one-shot decision, answered once with nothing after it (`answered_once`, P2 attempt 2 GB1), a blind
  redispatch while an answer's work is pending (`redispatch`), and an `ESCALATE` that ends the route
  (`escalate_ends`): `realignment_continues_after_a_dismissed_challenge`,
  `realignment_continues_after_its_item_closes_unrestored`, `realignment_route_waits_on_its_answer`,
  `escalated_realignment_goes_to_a_human`, `restoration_ends_the_chain`; and, after the repair's check, a hold
  released after one human answer (`hold_once`) or answered by an agent (`any_answerer`):
  `realignment_held_for_a_human_stays_held`, `realignment_first_answer_naming_the_key_counts`,
  `amend_without_a_restoring_item_owes_the_next_decision`.
- Revision 0 of this record proposed a new `REALIGN` kind held by an implementer under a system contract. Its
  check (B1) showed that it would be inadmissible:
  - the effect-keyed write set includes `u` and every unit whose regions change, not only `ssds.manifest`;
  - Manual §13.2 gives an agent no non-item route to D1-D3 or cross-domain structure;
  - it would strand while `k` is quarantined again.

**Proposed register row.** catalogue §18.4 "realignment" and §10.2's `COORDINATE` row: **REPLACE** "Realignment is
an ordinary change that makes `decl(T)[k] = Σ[k]`", after an enacted `ABSORB`, by the decision above. Realizes
Manual §18.4 under SD-113; the meaning's wording is already in the clarification batch (SD-120). Evidence: S-1's
sixteen cases (`realignment_answered_only_by_a_decision_naming_it` added after P2 attempt 1, the chain's eight
after attempt 2, below). Closes: SC-G1's obligation half; 53669a5 B3 (ii) once built (plan L8).

### S-2. A foreign change's disposition (SD-115)

**Settlement.** A disposition of a foreign change names the target `{absorption}`: the digest of an absorption entry
that moved the observed tree and for which an `INTAKE` obligation was derived (GR14). Admission checks five rules:
- **target:** a target naming any other absorption, or one carrying a key (that is a delta), is refused
  `REF_TARGET`;
- **basis:** the request needs an `identity` basis entry on this target (SD-115: the minimum is the target). The
  `identity` grammar gains the `{absorption}` type for it, a closed-schema change at L1. The refusal is the
  model's `BASIS_MINIMUM`; the real code is fixed at L8. Checking a §4.3 minimum for this kind alone is an
  asymmetry (Phase G F-f), disclosed;
- **paths:** a `QUARANTINE` is admitted only with non-empty `paths` naming paths the change changed or added
  (catalogue §18.4), never a path it removed. `paths` on any other outcome is refused (GR24). The model's code is
  `REF_PATHS`, fixed at L8;
- **supersession:** a superseding disposition must name the same target, of the same type; the model writes
  `REF_SUPERSEDES`;
- **owner:** a foreign change names no unit, so it has no owner. Its disagreements have no owner adjudication and
  wait with human attention, as SD-117 routes an ownerless delta. The policy's `[domains.""]` table does not
  serve it, which narrows GR26's "records whose target names no unit" for this target.

Standing follows §5.10: an adverse disposition stands by existence; an `ABSORB` stands only when independent, and
only an attested human is independent of content of unknown authorship (SD-115; F-b). An agent's or unattested
human's `ABSORB` is admitted, since admission needs no independence, and stands for nothing. An `ABSORB` of a
foreign change enacts no structural change.

**Weighed against.**
- Quarantining removed paths (`quarantine_of_a_removed_path_refused`).
- Supersession across targets (`supersession_names_the_same_target`, `supersession_across_target_types_refused`).
- Counting an agent as independent (`only_a_human_absorb_stands`).

**Proposed register row.** catalogue §3.4 `INTAKE_DISPOSITION` target and §4.3's basis row: **REPLACE** "observed
content" by the `{absorption}` target with the rules above. Realizes Manual §18.3, §18.4 and §5.10 under SD-115.
Evidence: S-2's thirteen cases. Closes: GR14's foreign-change target; Phase G §6's "a foreign change's `INTAKE` is
shown and not answered", once built.

### S-2b. A quarantined key a candidate sets to the foreign value (Phase F 4c-ii, §6)

**Settlement.** For a key `k` in `Q_n` (observed `decl(T_n)[k] ≠ Σ_n[k]`), on the request's own facts (base `B`,
candidate `C`, head `T_n`, merged `M`), the candidate is an **echo** iff both hold:
- `k ∈ Δ_Σ(X)`, that is, `decl(C)[k] ≠ decl(B)[k]`;
- `decl(M)[k] = decl(T_n)[k]`.

That is exactly where `Σ_n ⊕ Δ_Σ(X) ≠ Σ_{n+1}`, which `structural.py` already checks. An echo is refused
`STRUCT_REVALIDATE`. Rebased onto `T_n`, the key is untouched and carries the quarantine, and only an `ABSORB`
adopts it. Otherwise Phase F 4c-ii's rule is unchanged:
- a candidate that leaves `k` untouched carries the quarantine, whatever its base;
- a merged value equal to `Σ_n[k]` realigns;
- another value authored over the key revalidates;
- a both-sides change to different values is a §7.2 merge conflict.

**Why.** Adoption needs an R2 disposition (catalogue §18.4). Reading the echo as authoring would let any candidate
adopt foreign structure without one, and presence never confers authority (Manual §18.5). The cost is one
revalidation, plus a human `ABSORB` if the requester wants the value.

This settles a §7.2 / §8.3 step 4 tension: §7.2 counts "authors" as a permitted class, and the frame
un-quarantines the candidate's declarations. Phase F sent the catalogue's precedence to Stage S; the Manual-level
wording goes to the clarification batch (SD-120).

**Weighed against.** The echo read as authoring (`echo_of_foreign_value_from_older_base_revalidates`).

**Proposed register row.** catalogue §8.3 step 4 per-key classification: **ACCEPT** with the echo rule above, making
Phase F's interim stronger rule the rule. Realizes Manual §7.2, §18.4 and §18.5. Evidence: S-2b's six cases.
Closes: Phase F §6 and Phase G §6's "until Stage S" line.

### S-3. `INTAKE`'s two steps (SD-116; GR17, GR18)

**Settlement.** For an intake object `o` (a quarantined delta, or a foreign change, GR14):
- **the investigator step:** `INTAKE(o)` with `params` `{step: investigate}`.
  - It is derived while `o` exists. A delta exists while its key is quarantined in that run; a foreign change
    always exists.
  - It is **discharged** when a classification bearing on `o` (GR19), admitted at or after `o`'s position,
    stands, or when a disposition of `o` stands. This is GR18's missing completion rule.
  - The investigator's `TASK_RESULT` closes the task, not the step. A result with no classification leaves the
    step open for the next iteration or its escalation (catalogue §13.7).
  - A delta whose run no absorption began (F-e) can be neither classified nor disposed, so its step waits with
    human attention (Manual §10.3) rather than spending budget;
- **the disposition step:** `INTAKE(o)` with `params` `{step: dispose}`.
  - It is derived once such a classification stands, held by a human (SD-116) and ready at once.
  - It is discharged when a disposition of `o` stands (S-2's standing).

Both steps vanish when `o` stops existing (a delta adopted or realigned). They share kind and target and differ by
`params`, as GR17 requires.

**Narrowings, disclosed for P3:**
- **"Bearing on":** SD-116 says "a classification bearing on" the object, and GR19's view reading includes earlier
  positions. The trigger keeps only classifications admitted at or after the object's position, since an earlier
  one judged older bytes. Not covered: a classification of an earlier change admitted after a later change
  overwrote the same paths. It also judges bytes no longer in the tree, but it bears on the earlier change, whose
  own `INTAKE` it moves.
- **The holder:** the human holder follows SD-116. It narrows Manual §10.2's "a disposition reviewer" and §12.3's
  Reviewer row ("`INTAKE` dispositions"). That wording goes to the clarification batch (SD-120) with SD-116 as its
  authority.

**Weighed against.**
- The investigator's result as the trigger (GR17's alternative; `inconclusive_result_does_not_move_intake`).
- A classification from before the object as the trigger (`stale_classification_does_not_move_a_new_change`).

**Proposed register row.** catalogue §10.2 `INTAKE(δ)` row: **REPLACE** "investigator, then a disposition reviewer"
by the two steps above. Realizes Manual §10.2 and §18.2 under SD-116, with the Manual wording point above. Evidence:
S-3's ten cases. Closes: GR17; GR18's completion rule. Every `INTAKE` still waits until L3 admits `TASK_RESULT`s.

## Batch 2: offers and migration (S-4, S-5)

Model `models/offer_mode_gl.py`; cases `models/cases_gl_offer_mode.py` (21 cases; settled misses 0, refuted
readings all reproduced).

### S-4. Offered-candidate intake (SD-124; GR27)

**Routed to the Manual (Q-L4), with S-5 and S-6.** What follows is the design input for that amendment, not a
register row.
- **From its check (batches 2-4, B1):** an offer cannot be classified. SD-70 fixed `INTAKE_CLASSIFICATION`'s
  target as an observed path set or a quarantined delta, so the investigator step below would strand. The
  amendment must give classification an `{offer}` target or read "bearing on" over the offered tree.
- **Its notes:**
  - a standing `ABSORB` is stronger than §18.1's "obligations discharged", since a standing `REJECT` also
    discharges them;
  - a `RECONCILE`d offer can never integrate when named;
  - `ARCHIVE`, `MARK_GENERATED` and `DISPOSABLE` have no meaning for an offer;
  - uncommitted workspace content needs a Dispatcher snapshot on an isolated ref to have a commit to name;
  - the model's codes (`REF_INTAKE`, `REF_OUTCOME`) are names, not settled codes.

**Settlement.** GR27's open points, one by one:
- **what records an offer:** a record kind, which needs the Manual: §3.4 closes the kind list (D3), so it joins Q-L4
  below. Proposed: an observation kind `INTAKE_OFFER`, recorded by a human (an external or
  foreign-agent branch offered for import) or by the Dispatcher as machinery (agent work outside its result,
  found when a workspace is collected). An agent's own work enters through its `TASK_RESULT`, so an agent cannot
  record an offer (`AUTH_ROLE`). Its target names the offered commit; its provenance is closed, `{offered_by,
  commit}` (D-C7-OBJECTS); the offered objects are stored like a candidate's;
- **the basis rule when the merge base is not admitted:** the offer's basis position is the latest admitted
  position whose head commit is an ancestor of the offered commit. Absorption entries count, since each records
  its observed head. The offered change is the difference from that position's tree, so any change between it and
  the true merge base widens the offer: Manual §18.1's "conservatively from its merge base". With no admitted
  ancestor the offer is refused `REF_BASE`: unrelated history is offered again rebased;
- **its intake identity and `INTAKE` trigger:** the admitted offer record is the intake object; its admission
  derives S-3's investigator step, and a classification moves it to the human disposition step;
- **its disposition target and basis:** `{offer}` naming the record, with an `identity` basis entry on it.
  `QUARANTINE` is refused (`REF_OUTCOME`): an offer has no observed paths to isolate, and `REJECT` is its adverse
  disposition. Standing is S-2's: authors unknown, so only an attested human's `ABSORB` stands. An offer names no
  unit, so it has no owner, and its disagreements wait with human attention (S-2, SD-117);
- **"agent work outside its result":** uncommitted workspace content the Dispatcher finds at collection, recorded
  as an offer. It is not a write-scope breach: a breach is a candidate path outside the contract, which
  `AUTH_WRITE_SCOPE` already refuses;
- **the carrier:** offered content reaches the integration ref only as an ordinary candidate. An implementer task
  under an accepted item submits it, its `TASK_RESULT` names the offer (a closed `offers` field, L1), and Admission
  validates it as that task's authored change with the offer's widened basis. An `INTAKE` task never carries it:
  its write scope is empty.

**Needs the Manual (Q-L4).** Two points are D3 text that Stage S cannot settle alone: the record kind (Manual
§3.4's closed list) and whether "after its intake obligations are discharged" (Manual §18.1) is an integration
condition (GR27). Proposed: the `INTAKE_OFFER` kind, and yes to the condition. A candidate whose result names an offer
is refused `REF_INTAKE` unless a standing `ABSORB` of that offer stands (case
`named_offer_integrates_only_after_standing_absorb`), added to §8.3 step 7 by a Manual amendment drafted with
SC-G2's (SD-125). Disclosed limit: a candidate that copies offered content without naming the offer is reviewed as
the implementer's own work, as any authored change is. It gets no authority from presence, but nothing detects the
copy.

**Weighed against.** Basing on the first admitted ancestor, which widens past need (`offer_base_is_latest_admitted_ancestor`); an
empty base for unrelated history (`offer_with_no_admitted_ancestor_refused`); a `TASK_RESULT` marker instead of a kind. A
marker would let only agents offer, and an external branch has no task.

**No register row** until Q-L4's amendment is accepted. Until then an offer stays refused (Phase G 5a), and
plan L8 builds nothing for it. Realizes Manual §18.1 under SD-124. Evidence:
S-4's ten cases. Closes: GR27's points, except the Manual condition.

### S-5. Reconstruction status and mode-crossing membership (SD-126)

**Routed to the Manual (Q-L4).** What follows is design input, not a register row. Its check (batches 2-4,
B2-B4) found the settlement below cannot stand as a catalogue row:
- **B2. The owner rule.** It cannot be met where a domain's owner is an agent. No obligation binds an owner to
  record a status; Manual §12.3's Reviewer template (D3) does not permit `RECONSTRUCTION_PROPOSAL`; and the row
  silently changes the kind's producer class and target type.
- **B3. When the status is read.** Reading the status at the carrier's base ignores a later downgrade, while Manual
  §19.5 checks conditions 1-6 "at the carrier's integration". The status must be evaluated in the integrating
  state, on the pre-cutover triple.
- **B4. Membership moves.** A moved unit is a part, and parts hold no acceptance or status, so "conditions 1-6 read
  for `u`" can never hold. A move out of a `LEGACY(p)` subject changes its `scope_id` and bypasses §19.4/§19.6's
  carve-out. A move out of `NATIVE` needs §19.7's rollback rules. A lifecycle record travelling "in the same
  request" with an integration has no route in §7.5's frame list.
- **Notes.** The model's `STRUCT_MODE` is the code's `STRUCT_MODE_MIXED`. Binding the status to the triple resets
  it after a representation-only change made under a `MIGRATION`-class equivalence.

The amendment must decide who can record an accepted status (a judgment the owner can actually give, or a qualified
human), and how a part crosses modes: read on the receiving `NATIVE` subject's new revision, plus the source's status
and release, and routed under §19.7 out of `NATIVE`.

**Settlement, reconstruction status.**
- **The record:** a `RECONSTRUCTION_PROPOSAL` whose target is a subject triple carries a closed field `status` in
  `OPAQUE` < `PARTIAL` < `RECONSTRUCTED`. The existing outcomes (`PROPOSED`, `PROVISIONAL`, `UNKNOWN`) stay for
  proposed units and relations.
- **"Accepted through the subject's owner":** the status of a triple is that of the latest standing proposal on
  it by the subject's owner (the owner of its domain, GR26). With no owner, it is the latest standing proposal by
  an attested human, as SD-117's no-owner rule routes judgments. An investigator's proposal enacts nothing (Manual
  §19.3) and is shown as a candidate; the owner records the status, citing it by `record`.
- **Default:** with no counting proposal the status is `OPAQUE`.
- **Binding:** the status binds to the triple, so a new revision starts at `OPAQUE` until recorded again. Cutover
  condition 1 reads it on the subject's triple at the carrier's base, against the policy minimum (Manual §0.6:
  `RECONSTRUCTED` for D1-D3, `PARTIAL` for D4).
- **SC-G2:** this also supplies the "reconstructed ancestor" predicate SC-G2's §19.5 leg needs (SD-125).

**Settlement, membership across modes.** A membership change that moves unit `u` between subjects of different
modes needs, in the same request, a `MODE_TRANSITION` targeting `u` whose `from` and `to` equal the two subjects'
modes. Without it the change is refused `STRUCT_MODE` (Manual §19.1: never silently); with mismatched modes,
`REF_TARGET`. The record is admitted under the rules of a subject's transition between those modes: into `NATIVE`
only as a cutover carried by an integration (Manual §19.5, conditions 1-6 read for `u`); any other transition at
its admission (Phase G 6b). A move between subjects of one mode needs nothing.

**Weighed against.** Any proposal setting status (`investigator_proposal_enacts_nothing`). A move between modes
without a record (`cross_mode_move_needs_its_record`).

**No register rows** until Q-L4's amendment is accepted. Until then:
- reconstruction status is not recorded, and cutover condition 1 cannot hold, so Phase G step 7b's cutover cases
  wait on this too;
- a membership change across modes stays refused, as today.

SC-G2's §19.5 predicate waits with them.

## Batch 3: external units (S-6, S-7)

Model `models/external_gl.py`; cases `models/cases_gl_external.py` (16 cases; settled misses 0, refuted readings
all reproduced).

### S-6. The git-repository-to-ledger link (SD-128's fallback; GR37)

**Routed to the Manual (Q-L4).** Manual §19.9 [D3: genesis procedure] lists what genesis records, so a `repository`
member changes that text. What follows is design input. Its check (batches 2-4, B5-B6) adds three requirements:
- **Record link failures.** Run the link check only for subject-reading outcomes. Record a failure as a consultation
  (`NOT_ACCEPTED` without `of`, with a reason) rather than submitting nothing. Otherwise `RECONSULT`'s first trigger
  strands on every ledger that declares no repository, `ssdp-shadow-3` included.
- **Read the identities at the qualified head.** A ledger's repository identities can change: a human-gated
  change, or a `PROJECT_FORK` copy that carries the producer's identity. They are the consulted ledger's own
  assertion, so they must be read at its qualified head and disclosed as self-asserted.
- **Cases to add:** a shared-genesis fork and a repository move.

**Settlement.** A ledger's genesis declares the identities of the product repository it governs, `repository`: a
closed list of exact locator strings. Today genesis keeps the repository only in a workspace file (GR37).
- **The Dispatcher:** a consultation of a git pin proceeds only when the pin's `git` is one of the consulted
  ledger's declared identities. Otherwise the Dispatcher submits nothing, as for a wrong genesis digest (8d's
  `WrongLedger`).
- **The record:** an `ACCEPTED` or `NOT_ACCEPTED` consultation records the matched identity in a closed member
  `repository`.
- **Admission:** refuses a consultation whose `repository` differs from the local pin's `git` (`REF_TARGET`).
  `UNQUALIFIED`, `FORK`, `ROLLBACK` and `RETIRED` read no subject: they need no link and carry none.
- **A ledger declaring no repository:** it can still be consulted to those four outcomes. It can never yield
  `ACCEPTED`, so it is never an import's basis.

**Why the commit is not enough.** GR37's mapping already requires the pinned commit to be a head the consulted
ledger holds. But a fork's ledger can hold the same commit, and Manual §20.1 makes the repository identity part of
the pin. Without the declared identity, an import could cite a fork's acceptance as the producer's
(`fork_ledger_holding_the_same_commit_refused`).

**Schema.** The genesis member and the consultation member are each a closed-schema change. The genesis member is
optional and no admitted genesis holds it, and no real ledger holds an `EXTERNAL_CONSULTATION`, so both fit the
in-place correction SD-67, SD-69 and SD-127 made. That correction is still the stakeholder's to decide, at L1. A
real ledger's genesis, `ssdp-shadow-3`'s included, then declares nothing, so it can be consulted but never imported
from. F1's lift for `EXTERNAL_*` on a real ledger stays the stakeholder's (GR13).

**No register row** until Q-L4's amendment is accepted. Until then the link stays the operator's unchecked
statement (GR37), and F1 keeps refusing `EXTERNAL_*` on every real ledger.

### S-7. `RECONSULT(external)` and the newer-revision obligation (Phase G step 8's disclosures)

**Settlement.**
- **`RECONSULT(e)`** (Dispatcher, advisory; Manual §10.2, §20.2) is derived for an `EXTERNAL` unit with a git pin
  in three cases:
  - no standing consultation of its current triple exists;
  - the latest standing one is `UNQUALIFIED`;
  - only where policy sets the trigger `external.reconsult_after`: the latest is that many local admitted
    positions old.

  Each is a ledger fact. Wall-clock age is unrecorded variation (SD-87) and is not used. With no policy value, an
  `ACCEPTED` consultation stands until a pin change or another event.
- **The newer-revision fact:** an `ACCEPTED` consultation gains a closed member `newer`. It holds the consulted
  ledger's current accepted triple for the subject the pin maps to (GR37's mapping at the qualified head), when
  that differs from `of`. The Dispatcher reads it in the same derivation that yields `of`.
- **The newer-revision obligation:** a standing consultation whose `newer` differs from the pinned revision derives
  an advisory `COORDINATE` decision. It is held by the principal, or the human with no standing plan (§12.5), and
  keyed `(NEWER_EXTERNAL, e, newer)`, since a pin change is ordinary planned work.
  - **It adds no kind:** Manual §10.2 lists the system kinds (batch 1's lesson).
  - **It blocks nothing** (Manual §20.4).
  - **Answering it:** as a decision owed with no report, it is answered by the first admitted decision naming it
    (Manual §15.5). Its outcomes are `AMEND`, `DECLINE` and `ESCALATE`.
  - **No latch:** a further revision is a new key and a new decision.
  - **When it is no longer owed:** after a pin change, or a later consultation without `newer`.

  Manual §15.5's parenthetical list of reportless decisions gains this decision and S-1's, which is a wording
  point for the clarification batch (SD-120).
- **A standing adverse status** (`FORK`, `ROLLBACK`, `RETIRED`, `NOT_ACCEPTED`) does not re-trigger `RECONSULT`.
  That is a design choice: the ledger's state changed, not the network.
- **`newer` is a closed-schema change.** It is an in-place correction like SD-127's, for the stakeholder to confirm
  at L1.

**Weighed against.** A wall-clock staleness trigger (`reconsult_after_policy_positions`). A Dispatcher-held
"observed newer" memory outside the ledger, which would not replay.

**Proposed register rows.**
- catalogue §10.2: **ACCEPT** `RECONSULT` with the trigger above.
- catalogue §10.2's `COORDINATE` row and §20.4: **REPLACE** the unnamed newer-revision obligation with the keyed
  decision and its fact.
- catalogue §5.1's trigger parameters: add the optional `external.reconsult_after`, unset by default.

They realize Manual §15.5, §20.2 and §20.4. Evidence: S-7's eleven cases. Closes: Phase G step 8's two
disclosures. While S-6 is unsettled, a consultation records the operator's link as 8d does, so `RECONSULT`'s
first trigger is answerable.

## Batch 4: the gate's own items (S-8, S-9)

Model `models/adoption_result_gl.py`; cases `models/cases_gl_adoption_result.py` (14 cases; settled misses 0,
refuted readings all reproduced).

### S-8. The element form of the adoption set `A` (SD-69, SD-111)

**Settlement.** An element of `A` is Phase F's form `{absorption, key, value}`: `key` is the `[unit, field]` pair,
and `value` is the observed value, which Admission checks against the key's current delta (`adoption_codes`,
`structural.py`). `A` enters `id(X)` as the JCS encoding of its elements sorted by their JCS bytes, so the encoding
does not depend on order. Two elements on one key are refused.

**Why keep the value.** The form is kept, with its redundant `value`, because a real ledger already holds it.
`ssdp-shadow-2` (now retired) admitted eight adoptions in this form at position 2 (Phase F 10d evidence), and
records-only adoptions (`X = (B, B, A)`) have been admitted in it on fixture ledgers since 4c-iv. Dropping `value`
would change admitted transformation identities, which no correction may do.

**Rebase.** A rebase keeps `A` (`A' = A`, Phase F 5e) only while each adopted delta is still its key's current delta
at the new head. Otherwise the rebase is refused `REF_TRANSFORMATION`, and the work is a new transformation that
adopts the current delta if it still wants it. SD-111 kept the form failing closed "through Phase G"; this plan
settles it, since L3 and L4 reach it. Adoption with a candidate stays refused until L3 (plan revision 15 of Phase F;
SD-70, SD-71).

**Weighed against.**
- `{key, value}`, which conflates two runs of one key with the same value
  (`same_value_in_a_later_run_is_another_delta`).
- `{absorption, key}` without `value`. Revision 0 of this record proposed it; it would change admitted identities
  (`admitted_identity_preserved`).

**Proposed register row.** catalogue §7.1 `A`: **ACCEPT** with Phase F's element form and the rebase rule above.
Realizes Manual §7.1 and §18.4. Evidence: S-8's seven cases. Closes: SD-69's residual and the Phase F 5e note.

### S-9. `TASK_RESULT` outcome `INCOMPLETE` (SD-67)

**Settlement.** The catalogue is consistent once §13.7 is read with §13.5 and §14.4. `INCOMPLETE` is a conformance
class: a `HARD` obligation check failed, a required execution is missing, or a required slot is empty without a
typed reason. It is never a `TASK_RESULT` outcome, and no §12.3 template permits it. §13.7's "an `INCOMPLETE`
result" is a result whose conformance contains `INCOMPLETE`: the next iteration within budget, the principal
(`COORDINATE`) beyond it.

Schema 1's `TASK_RESULT` enumeration keeps `INCOMPLETE` only as SD-67's placeholder. The settlement drops it, by the
in-place correction SD-67 used (no ledger holds a `TASK_RESULT`); that correction is the stakeholder's to confirm at
L1. A role cannot claim `INCOMPLETE` to buy an iteration: iterations follow derived conformance only.

**Weighed against.** `INCOMPLETE` as an implementer outcome (`incomplete_is_no_role_outcome`).

**Proposed register row.** catalogue §3.4 `TASK_RESULT` outcomes and §13.7 budgets: **ACCEPT** with the reading
above, and schema 1's enumeration corrected. Realizes catalogue §12.3, §13.5, §13.7 and §14.4 together. Evidence:
S-9's seven cases. The code agrees: `roles.py` permits `INCOMPLETE` to no role, and `schema.py` keeps it only as
SD-67's placeholder. Closes: SD-67's Stage S residual.

## Batch 5: A10's mechanism (S-10)

**Where it lives.** S-10 is large enough to keep its own file: `qualification/ssds80/GATE-LIFT-STAGE-S-S10-DRAFT.md`
(revision 5). It holds the catalogue §16.11 mechanism item by item (the reader, occasions and the revert predicate,
route resolution, the staleness query, freshness, the cap, slot schemas, templates, decision keys, closeout
learning) and the open points (§O). Model `models/pem_gl.py`; cases `models/cases_gl_pem.py` (95 cases; settled
misses 0, 38 refuted readings all reproduced). Its register rows are in the G2 workplan's revision-5 block.

**Two points it leaves to the stakeholder:**
- **Q-L4:** which genesis field a PEM root's project is compared with. The real genesis names the protocol
  project in owner/repo form, and the PEM uses a hyphenated token. Until this is settled, every entry is foreign,
  read as an interim stricter-than-Manual default, so A10's owner-bound and stale-binding discriminators stay owed
  at L2.
- **Q-L5:** recurrence's firing points (§O-8): answered by SD-133 (record item 93) and applied in S-10's revision 3
  (91 cases).

**Open points for the PEM schema owner** (§O-1 to §O-5; fail closed until answered):
- the overlay's base identity;
- partition coherence;
- "owner-recorded" promotion;
- route aliases;
- typed bindings.

**Disclosed costs:**
- every reconciliation that rewrites the PEM root stales every open HAS;
- until P1's memory is imported, the reader is `UNREADABLE`, and records-only work waits per obligation on a human
  `ACCEPT`;
- a revert made by deletion goes undetected.

## Batch 6: L4's items (S-11 to S-14), revision 1

Gate-lift step L4, the rebase. C9 (SD-157) sent `HEAD_MOVED` here before L4's detailing, under §3's rule. A read-only
survey at `1ac4ee3c` raised three more points. Revision 0 proposed settlements for all four. Its same-family check
(NO-PASS B1-B4, below) showed two of them misread accepted texts that already decide the point, and one hiding a
tension in accepted authority. Revision 1's re-check (NO-PASS B1-B2) corrected S-11's evidence and C13's options.
Model `models/rebase_gl.py`; cases `models/cases_gl_l4.py` (revision 2: 11 cases; settled misses 0; 4 refuted
readings, each reproduced).

### S-11. A rebase is a distinct `X'`: decided by the accepted texts, no row change

Catalogue §7.6 says "A rebase produces `X' = (B', C', A')` for the same task, in the same enactment", and §8.3 step 2
checks `tree(C') = merge3(B, B', C)` for a record declaring `X'`'s frame. SD-69 put the rebase frame in schema 1, and
Phase F's 5e (deferred by SD-71) and the gate-lift plan's L4 row build it. So:
- a second rebase is of `X'`;
- a frame-`X` record counts for `X'` only where each entry holds in its role computed from `(B', C')` (F33);
- a structural record also needs `Δ_Σ(X') = Δ_Σ(X)`.

Revision 0's reading, that a rebase is just the direct merge of `C` onto the latest head, is refuted by that text: no
`X'` would exist, so no record could declare the frame step 2 checks. Revision 1 also argued from different trees after
two head moves and from `Δ_Σ` never differing, but those histories change the candidate's own units, which S-13 makes
a new iteration. On every rebase §10.4 admits, chaining and the direct merge agree and `Δ_Σ(X') = Δ_Σ(X)`. So L4's
chaining and `Δ_Σ` checks are defensive there (the re-check's B1). The cases check step 2's reference to a declared
`X'`.

Left open, which no text names: who produces `C'`. Phase F's 5e says "step 8's machinery", but no Dispatcher part builds
it. L4's detailing takes it.

### S-12. `HEAD_MOVED` (F38; C9, SD-157)

**Settlement.** Never emitted. It stays a reserved member of §8.4's closed list, as `CYCLE_WARRANT` is (F25):
- a step-9 race absorbs and revalidates (§8.3 step 9; Manual §9.1, "never rejected outright");
- a stale base is rebased (S-11) or, on a conflict, is a new iteration;
- an absorption needed while the head entry's publication is pending halts under §22.3 (F39).

**Weighed against.** `reject_on_move`, which refuses a request whose observed head moved, against step 9.

**Proposed register row.** §8.4 `HEAD_MOVED`: **ACCEPT** as reserved and never emitted. Evidence: S-12's two cases.

### S-13. A rebase's iteration: decided by the accepted texts, no row change

Manual §10.4 makes catalogue §10.4 the one statement of an item obligation's route. Manual §8.3 step 7 refuses, as a
new iteration, an integration "whose judged content no longer matches what its judgments judged", and §5.10 (b)
takes `W` from the candidate's merged tree. So a head change to one of the candidate's own changed units is a new
iteration even when it merges cleanly. The built `STALE_RETAINED` covers this only inside an integrating request with a
passing review; the derivation route is unbuilt (L4's detailing check, B1). Catalogue §10.4's first clause says
exactly that. A clean rebase over a change to a unit the records only read derives `REVALIDATE`, the task result's
first; that is unbuilt, and is D4 at L4. Revision 0's reading, that a clean merge only revalidates, misquoted Manual
§11.5 and is refuted.

### S-14. The adopting integration: a tension in accepted authority, for the stakeholder

**The tension.** An adopting integration, a candidate whose `X` has `A ≠ ∅` adopting a governance-affecting delta,
cannot be realized under the accepted texts taken together. (`intake.neutral_auto`'s R0 disposition could carry a
governance-neutral delta, but SD-106 keeps it off and unbuilt.) Every place the `ABSORB` could be recorded fails one
of them:
- **A human's records-only `ABSORB` admitted first** enacts at its admission (catalogue §18.4, "An `ABSORB` enacts at
  its admission"), so the key leaves the quarantine. At integration the delta is no longer its key's current delta,
  and S-8 refuses the transformation (`REF_TRANSFORMATION`).
- **An agent's `ABSORB` in the result's request:** only a human's disposition stands (F-b, SD-117), and no
  implementer template holds one (§12.3).
- **An `ABSORB` in the integrating request:** that request carries no new judgment (§11.5 (3)).
- **No `ABSORB` at all**, the reading behind R32, under which a result's `A` carries none: that is authority by
  presence (Manual §18.5).

The case `no_placement_of_the_absorb_admits_an_adopting_integration` enumerates these. It illustrates the argument
and is no evidence beyond its cited texts. A reviewer-role agent's disposition fails twice over: it enacts at its own
admission, and it is not independent (F-b). A frame-`X` `ABSORB` is excluded by §7.5's closed list.

**For the stakeholder (C13 in the gate-lift plan's §4.4).** No row is proposed. Revision 0 proposed a standing
human `ABSORB`, which cannot stand without enacting.

## Batch 7: the rebase's mechanisms (S-15 to S-17)

L4's detailing (gate-lift plan revision 30) was NO-PASS a third time on how a rebase is realized. Its check found
four mechanisms the accepted texts need but do not specify. This batch models them. Model `models/rebase2_gl.py`;
cases `models/cases_gl_l4b.py` (9 cases; settled misses 0; 3 refuted reading-case pairs, all reproduced).

### S-16. The own-unit route (catalogue §10.4's first clause; Manual §8.3 step 7, §10.4)

**The gap.** S-13 holds that a head change to one of the candidate's own changed units is a new iteration. The built
code realizes only part of that: `STALE_RETAINED`, which fires inside an integrating request with a passing review,
when the merged content differs from what was judged. No derivation route ends such a pending candidate. L4's check
kept one pending, with a revalidation no record could answer.

**Settlement.** A pending candidate `X` (its result admitted, not integrated) is a new iteration once the head has
changed any unit of `Δ(X)` since `B`, meaning `rev(u, T_n) ≠ rev(u, B)` for some `u ∈ Δ(X)`. Three readings follow:
- each revision is read under its own view's structure, so a region change counts;
- `ssds.manifest` is a unit (§1.8);
- an identical change by the head counts too, as catalogue §10.4 reads.

Derivation routes the item to its next iteration (Manual §11.5's K3). Admission refuses such an integration on its
merits, so F35 names `X`.

**Weighed against.** `content_equality`, the built `STALE_RETAINED` alone, which leaves the candidate pending when the
merged content equals the judged one. That is against catalogue §10.4.

**Proposed register row.** §10.4's own-unit route: **ACCEPT** as above. Evidence: S-16's five cases.

### S-15. How a rebase is realized: for the stakeholder

**The fact the models establish.** With S-16, every rebase that can still integrate changes the head only outside
`Δ(X)`. On such a history `X` and its rebase `X' = (T_n, C')` give every entry the same role (catalogue §7.3), have
the same `Δ` and `Δ_Σ`, and integrate the same tree (`both_realizations_integrate_the_same_on_every_reachable_history`).
So the choice changes no outcome. It changes which texts are realized.

**Two realizations:**
- **Merged:** catalogue §11.5 (3)'s "the candidate is rebased" is the integration's own merge `M_n(X)` (§7.6). SSDS
  produces no `C'`, and a record declaring a rebase frame stays refused `REF_TRANSFORMATION`. Left unrealized, and
  disclosed at L10 and in the SD-120 batch:
  - catalogue §5.2 and Manual §5.2, "with its clean machinery rebases": the set is empty;
  - catalogue §7.6, "A rebase produces `X'`";
  - catalogue §8.3 step 2's rebase-frame check;
  - Phase F 5e's "producing `C'` is step 8's machinery".
- **Materialized:** the Dispatcher's machinery (R0) makes `C'` with `tree(C') = merge3(B, B', C)`, as a commit object in
  the product repository kept by a non-governed `refs/ssds/` ref; G2 §5.1 item 2 forbids only governed refs.
  Something must then carry `X'`:
  - a new machinery record kind declaring `X'`'s frame;
  - or a request field naming the rebase on the integrating request (catalogue §8.1).

  Either needs catalogue text, and a new kind is a schema-1 in-place correction as SD-69 was. All four texts above
  are then realized.

### S-17. Re-attestation (catalogue §4.3, §10.2, §10.3, §10.4, §12.3, §13.6; F73)

**The gap.** Catalogue §4.3 says a stale task result of a pending candidate "derives `REVALIDATE` of that result for
its implementer or investigator (§12.3), which re-attests the same candidate". The built owners read the first
submitting result, and no rule ends the original's dependence.

**Settlement.** Four steps:
- `REVALIDATE(x)` of the candidate's stale result is held by the result's role. A `REVALIDATE` task binds "the
  contract of the original record's task" (catalogue §13.6), so its result `x2` resubmits the same `X` with the same
  producing context, and `REF_PRODUCING_CONTEXT` does not refuse it. It is a new task, so C11 does not bar it. F73's
  "for the same task" means the same candidate.
- Derivation reads `X`'s current result as the latest admitted re-attestation: in conformance, in the item's
  pending candidate, and in the integration's checks. So `x` is "no longer depended on", which ends `REVALIDATE(x)`
  (§10.2). No supersession of a `TASK_RESULT` is needed.
- A review whose `record` entry names `x` is shown waiting while `REVALIDATE(x)` is open (§10.3). Once `x2` is
  admitted, the review derives its own `REVALIDATE`, held by a reviewer and answered by a re-review naming `x2`.
  That is "the task result's first" (§10.4).
- None of this happens after integration (SD-40).

Catalogue §12.3's investigator row lists no `REVALIDATE`, though §4.3 names the investigator, so this goes to the
SD-120 batch. §4.3's R1-tightening clause ("revalidated with the new checks run") is built where a contract tightening
stales the result.

**Weighed against.** `first_result`: the owners keep reading `x`, so `REVALIDATE(x)` never ends.

**Proposed register row.** §10.2 `REVALIDATE` of a pending candidate's task result and review: **ACCEPT** as above.
Evidence: S-17's three cases.

**`A ≠ ∅`.** Under SD-161 an adopting integration stays refused until A12. S-8's rebase rule (`A' = A` only while
each delta is current) goes with A12, and a rebase of an `X` with `A ≠ ∅` stays refused until then.

## Batch 8: R30's widening (S-18 to S-23), proposed 2026-11-15, decided 2026-11-15

<a id="batch-8-r30s-widening-s-18-to-s-23-proposed-2026-11-15"></a>

**Status: decided by SD-210 to SD-216 (stakeholder record item 132).** Governing SSDP 7.2.1. Codex (GPT family)
drafted this batch at `cb55780a`; Claude reviewed it cross-family
([review](L8M-STAGE-S-REVIEW-CB55780A-CLAUDE.md)) and applied the decisions below. The rows bind on the exact
text that a bounded GPT-family check of that application passes; the bounded GPT-family check passed at `33c646f1` ([Codex check](L8M-STAGE-S-DECISION-CHECK-DADD6DDB-CODEX.md), [B1 recheck](L8M-STAGE-S-B1-RECHECK-33C646F1-CODEX.md)), so they bind at that text. No Stage D step, refusal lift or real-ledger
answer follows until L8m is detailed and built; R92, R145, R147 and F1 remain in force until then.

**The decisions, and what they change below.** The text below keeps the questions and readings as drafted.
Where it says "conditional", "C42" to "C48" or "proposed", read the decision.
- **SD-210 (C42):** S-19's table and counting rule, with every `REDIRECT` cell refused (`X`) by SD-214.
- **SD-211 (C43):** one member only, `fields.content_ref`, required for `ANSWER` and absent otherwise. There is no
  `redirect` member.
- **SD-212 (C44) and SD-213 (C45):** S-20's report resolution and S-21's persisting conditions are register
  readings under SD-188. Neither waits for a Manual amendment; a wording clarification may come with a later
  amendment batch.
- **SD-214 (C46):** `REDIRECT` stays refused (`OBLIGATION_OUTCOME_INVALID`) for every attention. Every `D` and
  `W(D)` cell, the redirect rules in S-20 and S-22, and the `REF_TARGET` mapping are not adopted.
- **SD-215 (C47) and SD-216 (C48):** as recommended.
- **The Serious Challenges.** SC-S18 is survey C's PC-1, routed by SD-188, and SD-210's semantics resolve it once
  built. SC-S19 is resolved by SD-212 and SD-213 as register readings. Neither stays open.

### Serious Challenges and decision boundary

- **SC-S18 (PC-1), D3 inadequacy:** Manual §15.6/§16.8 and the register's accepted §3.4/§15 rows require
  answerable human attention, but give no per-kind meaning to `ACKNOWLEDGE`, `ANSWER` or `REDIRECT`.
  A blocking question can be marked answered with no answer content, or an acknowledged missing judge can
  disappear while the veto persists. Current Admission instead refuses every answer for these targets.
  Neither behavior establishes the required mechanism. SD-188 already routes the inadequacy to Stage S;
  C42/C43/C46 ask for its missing choices. This is a proposed resolution, not closure of the Challenge.
- **SC-S19 (PC-4/PC-5), consequential D3 ambiguity:** Manual §15.2 says a resolving record targeting a report
  closes its obligations, §15.3 separately derives adjudication and attention, and §16.8 names a
  `HUMAN_DECISION`. A human adjudication can therefore be read as closing both or only adjudication.
  Separately, §5.10 (f), (h)(4) and §10.3 require attention in every no-eligible-judge state, while a
  notification-style reading of §15.6 closes it after acknowledgment. The permanent-close implementation
  does not adjudicate these readings. C44/C45 recommend explicit Manual clarification/amendment, through its
  D3 owner before dependent implementation. The counterexamples are `adjudication_is_not_attention_answer`
  and `no_judge_ack_keeps_visible_wait`; the opposite readings are executable below.

These are documentary counterexamples and model results, not empirical ratification. They do not reopen the
independence rule, disposition authority, or the accepted distinction between attention and held decisions.
No D1/D2 scientific or numerical authority is changed or used to judge scientific results.

### Bindings, inspected surface and memory

Baseline repository commit: `688bac934422866483fcc8e4bc58c1ba80720c80`. Exact source blobs at that commit:

| Source | Git blob; locators used |
|---|---|
| Manual, `orchestrator/docs/ssds-8.0-architecture.md` | `38f75696a94a3eb8565fccb3f09f2eba6bbc09c9`; §3, §5.2, §5.10 (f)/(h)(4), §8.3, §10.3, §15, §16.8, §18, §22.3 |
| Catalogue, `orchestrator/docs/ssds-8.0-mechanism-catalogue.md` | `90bf3eae031966bc7f2324082428ef33c381fd46`; §3.4, §6.8, §10.2-§10.3, §15.2-§15.6, §16.8; input through accepted register rows only |
| G2 register | `59e15449b511ad2f1b3f67ceaf459f17fe7a3b22`; §4.2 closed kinds, §15, held-chain/S-1/S-3/S-7 and revisions 5-7; §5.6 |
| Gate-lift plan revision 163 | `bc2d96c5f9483b017d7192c88be05e1eed9ed5a9`; R30/R81/R82/R84/R92/R145/R147, §4.10, §6, carry inventory below |
| Stakeholder record | `de50d6ed0f89cb13b2682e6041fb95532108fe07`; SD-168, SD-187/188/189, SD-204 and SD-209 |

Survey C at `scratch-l8-2026-11-11/l8-survey/survey-C.md` is a finding inventory of `e56062f9`, not authority;
its old line numbers were not reused as current code locators. Production source inspection includes
`admission/{authorize,legality}.py`, `derivation/{reports,workflow,items}.py`, `interface/render.py`, and the
closed `HUMAN_DECISION` form in `ledger/schema.py`. Existing model framework, runner, intake model and cases
supply the evidence convention, not the answer oracle. Model expectations below precede execution.

The plan's P1 memory publication is independently resolved by SD-144 and the designated integrated `main`:

```yaml
pem_basis:
  accepted_project_state: af02a1ac6236e51e99fec3b981f88c0fa3317699
  accepted_pem: "af02a1ac6236e51e99fec3b981f88c0fa3317699:PROJECT-ENGINEERING-MEMORY.md (blob e389eea6f0820760d7fe8e0b9ea1d7e4b923b621)"
  candidate_overlay_semantic_candidate: NONE
has:
  - id: DS-001
    disposition: APPLICABLE
    reason: external evidence only; synthetic model agreement cannot qualify production owners or prose adequacy
  - id: PC-001
    disposition: NOT_APPLICABLE
    reason: no frozen resource or protocol successor changes; preservation required independently by this task
  - id: SP-001
    disposition: NOT_APPLICABLE
    reason: no source-router or generated-package repair
  - id: SP-002
    disposition: NOT_APPLICABLE
    reason: no protocol publication
  - id: FF-001
    disposition: NOT_APPLICABLE
    reason: no public-source bootstrap publication
```

All five canonical family metadata blocks were searched, including summary-cold ones; schema validation passes.
The candidate's older protocol-project PEM blob `15617971…` is not a validated overlay over SD-144 and was not
composed as one. The accepted memory has `UNINITIALIZED` local-history coverage and external entries with
`REVIEW_REQUIRED` binding health. DS-001 is a caution, not promoted authority or independent corroboration.
The bounded historical fallback is the SD-188 source chain, batches 1-7, survey C, the register and the plan's
complete L8m/C37 carry search. Unsearched history is not evidence of absence. No PEM is modified.

### S-18. Inventory at the baseline

`READY` below is derivation readiness, not end-to-end admissibility; F1 still refuses these records on real
ledgers. `HD-any` means `Reports._resolved_by_human`: any acting, authenticated-human `HUMAN_DECISION` with the
exact attention id, not superseded/revoked/blocked/withheld, regardless of outcome. It is reachable in direct
fixtures even when Admission rejects that form. A judgment about the underlying problem is not HD-any.

| SD-188 kind and key | Derivation owner today | What discharges/removes it today | Readiness today and why | Semantic owner |
|---|---|---|---|---|
| Report `{report: rid}` | `Reports.obligations`, `_attention` | HD-any; non-floor withdrawal/reclassification moves to digest, not human discharge; changed target alone never closes | READY by default; target gate refuses it; non-ACCEPT/REJECT also unsupported | Manual/catalogue §15.2-§15.6 |
| Escalation `{escalated: decision}` | `Reports._escalations` | HD-any; code visits every acting ESCALATE, including S-1's (duplicate realization to remove under SD-188) | WAITING under R92, because no admitted HD answer | §15.5; SD-188; held register rows |
| No eligible judge `{waiting: obligation}` | `Reports.waiting_attention`, called by `Workflow.obligations` | HD-any permanently suppresses attention while missing judge persists; absence of underlying wait also removes derivation | READY by default although Admission refuses; underlying obligation WAITING | Manual §5.10 (f)/(h)(4), §10.3; PC-5 |
| Other integrity floors `{floor: integrity:CODE:about}` | `Reports._floor_events`, `Consequences.findings` | HD-any; underlying INTEGRITY remains while finding holds, except late-publication's separate R83 rule | READY by default; refused by R82 | §15.4, §10.2; Phase H owns recovery |
| Plan amendment `{floor: objective:…}` / `{floor: criteria:…}` | `Reports._amendment_events`, `_plan_amendments` | HD-any; event latched across subsequent acceptance | READY by default; refused by R82 | §15.4, §11/§13.4; SD-182 remains |
| Disagreement floor `{floor: disagreement:assessment}` | `Reports._disagreement_events`, `_disagreement_floor` | HD-any; later failure staleness or disposition does not erase the latched event | READY by default; refused by R82 | catalogue §6.8; Manual §6, §15.4 |
| Delegate `{floor: delegate:result:slot:index}` | `Reports._delegate_floor` | HD-any for material findings under scientific=APPLIES; system results excluded | READY by default; refused by R82 | §15.4 delegate floor; §13.5 |
| F-e's attention (delta run has no absorption) | No attention today; `Workflow._intake_waits`, `FE_WAIT` | no answer form; intake object ending ends step | investigator WAITING; no attention to rate, R147 deviation | S-3; Manual §10.3; R147 |
| Spent INTAKE budget's attention | No attention today; `Workflow._intake_waits`, `intake_iterations` | standing classification/disposition discharges investigation before budget check; answer alone cannot | investigator WAITING; no attention, R145 deviation | S-3; R145 (system-step budget), catalogue §13.7 pattern |
| Carried disagreement subtype: unowned offer `{offer, adverse, vetoes}` | `Workflow._disagreement_obligations` | standing pair ending removes it; currently reads no HD answer at all | WAITING explicitly for L8m | L8l, SD-117/S-2 ownership rule applied to offers; §5.10 |

Unowned delta/foreign-change disagreements are not the §6.8 D1/D2 floor: they reach the **no-eligible-judge** row
through `ADJUDICATE_DISAGREEMENT`; an offer has its own direct attention above. The proposal preserves both
underlying derivations and their typed targets. The non-standing passing foreign ABSORB reading is carried at L10,
not "fixed" by an attention answer.

Already settled controls, outside the nine-kind widening: PEM uses latest in-force ACCEPT/REJECT, no supersedes
(R30); fence and late publication use first in-force ACCEPT/REJECT, no supersedes, one per event/request
(R81/SD-168). Fence waits until settled; late's answer also answers its INTEGRITY (R83). Keep R84's
NOT_SETTLED-before-target order and SD-204's exact recovery-event base-prefix check. None is generalized away.
Operator-journal HUMAN_ATTENTION, GATE_DECISION, and human-held COORDINATION_DECISION remain different objects.

### Questions C42-C48 (no SD numbers assigned)

Each recommendation is **conditional**, not silently selected as accepted authority. The executable `settled`
label means the recommended branch of this draft only. Rejection or amendment of an option requires re-deriving
its dependent cases/rows before detailing; model success does not select the option for the stakeholder.

| Question | Recommended option | Alternatives and consequence | Dependent settlement |
|---|---|---|---|
| **C42 — per-kind outcomes and counting** | Adopt S-19's narrow notification/answer table; first in-force answer, with only its author's exact-target supersession permitted; one HD per attention per request | Keep all waiting pending a different design; or add ACCEPT/REJECT as endorsement/rollback for plan/report events, which needs explicit scope and effects at the Manual owner. A one-shot no-supersession rule would prevent human correction; latest-any-human could silently replace another human's decision | S-19; all new HD admissibility, counting and effect rules |
| **C43 — answer content and in-place schema 1** | Confirm `fields.content_ref: {digest}` required for ANSWER and REDIRECT, absent otherwise; `fields.redirect: {obligation}` required only for REDIRECT; existing content-object retention and secret checks; R160-style guards until consumers built | Outcome-only ANSWER (cannot recover the answer); existing report content as the answer (mutable/ambiguous authorship); or new schema version with migration. No form accepted by SD-187 is implicitly widened | S-19/S-22; C-G6, L1c closed-object audit and refusal mappings |
| **C44 — resolving record and blocking tasks (PC-4)** | Manual owner explicitly states separate human-attention acknowledgment and adjudication/coordination decisions: a HUMAN_DECISION targets the derived attention, which resolves to the report identity; an ADJUDICATION resolves only adjudication. A blocking task resumes as a new attempt only after all its required resolving decisions are in force | One authenticated, independent in-force ADJUDICATION could also answer that report's attention, reducing two records to one; it needs explicit outcome mapping and inspector behavior. Reading any resolving record as closing all obligations would let a principal close an R3 floor, forbidden by A8 | S-20; report/challenge double-record rule, resumption; requires accepted Manual clarification/amendment |
| **C45 — persistent condition attentions (PC-5)** | Keep no-judge, unowned-offer, F-e and spent-budget entries visible after a human response, WAITING on the actual remedy with the response shown; no repeated READY answer prompt, no manufactured closure. Condition ending removes the condition entry; a new occurrence is a new event | A single notification closed forever hides continuing no-judge attention; immediate re-prompting spends human effort without changing eligibility; a human override of judge/budget/intake rules requires upstream authority changes and is not offered here | S-21; Manual §5.10/§10.3/§16.8 clarification/amendment, S-3 restoration and carried waits |
| **C46 — REDIRECT** | A pointer only to an already-derived, causally corresponding COORDINATE, ADJUDICATE or ADJUDICATE_DISAGREEMENT obligation; existing holder and allowed outcomes unchanged; never creates/reopens a route. With no such target, refuse REF_TARGET | Keep REDIRECT refused (OBLIGATION_OUTCOME_INVALID) until a later design; or create a new coordination/held chain, requiring a new Manual decision. Never route to an arbitrary person, URL, task, plan, candidate or different event | S-19/S-22; schema redirect member, per-kind conditional D cells |
| **C47 — merged inspector judgment** | One signed request explicitly carries one separate HD per listed member, all independently admissible with a common allowed outcome; duplicates refused, no wildcard/implicit members. The UI groups their one human judgment; no new multi-target record | Add a closed multi-obligation target (larger schema/identity change); or retain display-only merges and ask once per member (does not realize §15.6's one judgment). Preserve never-lost salvage outside the refused HD batch | S-22; C-G5 merged-entry realization |
| **C48 — identity under materiality change** | Key new attention identities on their typed source event/condition occurrence, excluding display materiality and routing-plan choice. Higher/lower display priority cannot lose an answer; a distinct event can | Keep current parameter hash, so upgrading the same event re-prompts even after a human answer; or historical alias matching (more machinery). Confirm fixture-only identity change and rebuild affected fixtures; never silently rewrite old target ids or real ledgers | S-19/S-21/S-22; future L8m closed-object/identity audit; existing PEM/fence/late identities preserved |

For C43 the digest denotes a retained, secret-checked content object carrying the human's answer narrative in its
canonical home. It is inert data, not executable instructions. A digest alone is not evidence of content presence:
missing object -> `REF_OBJECT`; wrong closed shape -> `SCHEMA_RECORD`. Presence is mechanically checked; adequacy
and meaning of the prose are the human's responsibility and challengeable. C43/C48 are explicit in-place schema-1
and obligation-identity changes for opt-in fixture rules only, pending stakeholder confirmation and L1c audit.
No claim is made that every stored scratch fixture can be migrated without regeneration.

### S-19. Six outcomes, effects, counting and loss

The table is exhaustive over the six accepted vocabulary tokens for each of SD-188's nine kinds. A report
question is split because acknowledgment does not answer it. Symbols below include the admissibility condition,
meaning and effect; common counting/supersession/loss rules immediately after the table apply to **every cell**.

- **A**: admit ACKNOWLEDGE, human has seen this event; closes only its notification, never its underlying work.
- **Q**: admit ANSWER with C43 content; human supplies the requested decision/explanation, closes notification only.
- **D**: admit REDIRECT with content and C46 target iff the matching route already exists; closes notification only,
  exposes the unchanged route. Without target/ref correspondence refuse `REF_TARGET`.
- **M**: admit MOOT, explicit human judgment that this event needs no further attention; closes notification only.
  Machinery does not infer mootness from a moved target or a now-stale failure.
- **W(A/Q/D)**: same admissibility and recorded meaning, but under C45 the still-present condition stays visible
  WAITING on its remedy, with this answer; it is not discharged and does not become READY again merely to ask twice.
- **X**: refuse `OBLIGATION_OUTCOME_INVALID`: this kind has no accepted/proposed domain choice or effect for that
  token. ACCEPT/REJECT cannot stand for an acceptance, disposition, repair or rollback record. For live condition
  rows MOOT cannot assert that a still-derived structural condition has vanished.

| Kind | ACKNOWLEDGE | ANSWER | ACCEPT | REJECT | REDIRECT | MOOT |
|---|---|---|---|---|---|---|
| Report, notification (including Serious Challenge's attention) | A | Q | X | X | X (SD-214) | M |
| Report, HUMAN_QUESTION | X (question unanswered) | Q | X | X | X (SD-214) | M |
| Escalation attention, any attention route in S-20 | A | Q | X | X | X (SD-214) | M |
| No eligible judge | W(A) | W(Q) | X | X | X (SD-214) | X |
| Other integrity floors | A | Q | X | X | X (SD-214) | M |
| Plan amendment | A | Q | X | X | X (SD-214) | M |
| Disagreement floor (§6.8 event) | A | Q | X | X | X (SD-214) | M |
| Delegate floor | A | Q | X | X | X (SD-214) | M |
| F-e | W(A) | W(Q) | X | X | X (SD-214) | X |
| Spent INTAKE budget | W(A) | W(Q) | X | X | X (SD-214) | X |
| Carried unowned-offer disagreement | W(A) | W(Q) | X | X | X (SD-214) | X |

As drafted, the `REDIRECT` column read `D` (`W(D)` for the persisting conditions); SD-214 refuses it.

**What effects do not follow.** An integrity acknowledgment leaves INTEGRITY and Phase H recovery; disagreement
acknowledgment/MOOT leaves the failure, its veto and admissible disposition routes; amendment acknowledgment
leaves PLAN_ACCEPT and issuability, does not reject/accept a plan revision or create an AMEND. A Serious Challenge
attention answer leaves ADJUDICATE and its freeze. A delegate answer does not erase its material finding. An
escalation answer changes neither the originating coordination's counted answer nor any item/realignment chain.
C42 deliberately offers no general-purpose human plan mutation through HUMAN_DECISION. L8n's accepted narrow
human AMEND carrier remains its own route, including SD-209's current-Objective acceptance requirement.

**Counting (C42).** Per typed attention identity, choose the first admitted in-force authenticated human answer
whose outcome and fields are admissible for that kind. In-force = acting in the evaluated state (Manual §5.2),
not superseded, REVOKED, BLOCKED, or withheld by loss (§15.2/§3.4). Two records in one request naming the same
attention refuse the entire HD batch with `OBLIGATION_RESULT_DUPLICATE`, regardless of order or outcome;
record-id sorting cannot choose a human decision. On later requests, a counting answer makes an ordinary second
answer `OBLIGATION_ANSWERED`, including a condition entry still visible in WAITING. The counted answer's author
may replace it by one explicitly superseding HD on exactly that attention (`AUTH_SUPERSEDES` otherwise); this
exception resolves the historical target even after a notification leaves the open list. It changes no source
report or judgment. If no answer is in force, an otherwise-derived attention is answerable anew. Unauthorized,
wrong-target, nonacting and unsupported-outcome records never count. No new generic authority to supersede
another human is proposed. The special R30/R81 control families retain their different rules.
Catalogue R8 lets a support-tier record such as `HUMAN_DECISION` be superseded by its own author's reassessment or
by the owner's adjudication on the same target. The author's route is therefore R8's; excluding every other route,
the owner's included, is C42's choice, adopted by SD-210. *[Cross-family review, Claude; corrected after the
GPT-family check's B1.]*

**Identity (C48).** Report and escalation keys name the source record; immutable amendment/disagreement/delegate
events keep their current event components; materiality and selected standing plan are display/routing data.
A condition key names the waiting obligation (or exact offer/adverse/vetoes triple), reason and occurrence:
the first admitted position where this condition became continuously present. This is a pure historical
derivation, not a new counter or operator-state latch. Across uninterrupted waiting, unrelated admissions,
policy display changes and loss of the answer, identity stays fixed. When the condition genuinely ends and
later returns, its new onset distinguishes a new attention; an old acknowledgment must not suppress it.
F-e/spent attention keys additionally name the intake object's exact run and investigator-step identity.

**Loss/reopen, all nine kinds.** A retained source event outlives a pre-boundary HD, which is no longer in force:
notification reopens READY, persistent-condition attention becomes READY for a fresh response while the
underlying obligation remains WAITING. The old answer is not revived by matching bytes. The same rule holds on
blocking/revocation of the sole answer; authorized supersession counts its replacement only while in force.
Already completed integrations/repairs are not undone by loss of the notification answer; their own owners
re-evaluate their records. Reports lost inside an abandoned interval cannot be enumerated (§15.2); no invented
reopening of unknown ids. A now-absent condition creates no attention merely because an old answer was lost.

**Readings weighed/refuted.** `today_gate` keeps R82's target/outcome restrictions; `any_outcome` treats all six
as interchangeable; `last_wins` permits another human to overwrite a response; `record_order` resolves a
same-request conflict; `no_supersession` forbids author correction; `foreign_supersession` accepts another
human's; `loss_keeps_answer`, `nonacting_counts` and `materiality_rekeys` lose the identity/force distinctions.
The case module names a discriminator for each. Owner text fixes force, human class, loss and separate work;
C42/C43/C48 choose the remaining semantics. Neither the code's HD-any nor its separate first/latest readers
supply that authority.

### S-20. ESCALATE routes, PC-2 and report resolution

SD-188 decides coexistence, so no question reopens it. The route that produced the decision, not its outcome
spelling alone, determines the realization:

| Origin | After ESCALATE | After the attention's human answer |
|---|---|---|
| Item route: kept fence, spent item budget, out-of-scope NO_PASS, DISCREPANCY, adverse item-level no-part | Attention plus the same still-owed COORDINATE; ESCALATE answers no item decision (§15.5/R85/SD-54) | principal/held-human still owes its permitted AMEND/PARTITION, kept-fence DECLINE; attention answer cannot count as one |
| Item chain already held by recurrence threshold | Held COORDINATE remains held; an ESCALATE still does not answer it; its notification may coexist | HD is never the held answer; only an eligible human COORDINATION_DECISION advances the chain |
| S-1 realignment chain | ESCALATE answers that decision; next and every later chain decision is human-held (S-1/R142) | No additional escalation attention for that same S-1 transition; code's blanket `_escalations` must not duplicate it |
| Report COORDINATE | decision answered; escalation attention owes human response (§15.5/R92) | no new COORDINATE invented; underlying challenge/plan work stays on its existing route |
| Detected recurrence (template/family/revert/discrepancy), REFUSED integrated-result/specification review, pem.stale_binding | decision answered once; escalation attention remains (R92/S-10) | no held chain silently substituted; stale-binding/review consequences still derive under their owners |
| Late-revert/re-apply coordinations | ESCALATE answers nothing; AMEND-only route stays derived (R86/R91) plus attention | only the actual bound AMEND answers the coordination; R30 widening cannot shortcut publication recovery |
| NEWER_EXTERNAL advisory (S-7/R177-R178) | decision answered once; attention, no S-1 chain | same newer triple stays answered; different newer triple is a new decision; no restoration/post-answer chain |
| pem.update_proposed | no ESCALATE in its allowed set | unchanged; cannot acquire an escalation via this widening |

`all_held` and `all_attention` are refuted by item-route and S-1 cases; `human_answers_item` by the unchanged
item decision after HD; `advisory_reopens` by the unchanged newer-triple decision. Revision 7's proposed
recurrence.discrepancy register wording is **not accepted by revision 8**. If/when that subtype is present under
SD-150/SD-151, its once-answered decision has the same attention behavior as the other event recurrences.
No revision-7 threshold, firing point or disposition is altered or used to authorize a Stage D step here.

**PC-4 and resumption, conditional C44.** Keep ADJUDICATION and HD as separate typed answers. A principal's
coordination cannot close a floor; a human adjudication cannot silently close a different R3 decision. The
report identity is reached through HD's exact attention target, satisfying persistence by typed indirection
only after the Manual owner confirms it. If a blocking HUMAN_QUESTION's only required decision is its
attention, ANSWER or MOOT enables a new attempt (subject to current eligibility and other waits). REDIRECT
keeps the task waiting for its named route. If a BLOCKER or AMENDMENT_REQUEST also needs COORDINATE, HD alone
never resumes it; if a Serious Challenge needs ADJUDICATE, neither HD alone nor mere acknowledgment does so.
All blocking reports of the same task must be resolved; one answer cannot release a task still blocked by
another report. Reopened decisions suspend dependent work again; no existing attempt's execution is rewritten.
As drafted: "C44's Manual amendment is needed before choosing between these readings". SD-212 adopts the reading
above as a register reading instead, with no amendment precondition; the `REDIRECT` sentence above is not adopted
(SD-214).

### S-21. Condition waits, F-e, spent budget and unowned disagreements

Conditional C45, acknowledgment and resolution are distinct observables: `(attention displayed, answer state,
underlying wait)`. Before any answer they are `(true, READY, remedy)`; after a counting A/Q/D response
`(true, WAITING, remedy)`, with actor/content/target and missing remedy shown. A new response is permitted only
by C42 supersession, or after the old answer loses force. No perpetual fresh prompt is generated.

- **No judge:** remedy is an eligible route under Manual §5.10 in this state, or legitimate changed/withdrawn
  work. A human answer never changes independence, policy, frame acting or basis validity. The veto persists.
- **Unowned delta/foreign/offer disagreement:** response is to the attention, not a disposition or owner
  assignment. It never makes an ABSORB stand or lifts an adverse disposition. Existing admissible reassessment
  and challenge routes remain exactly their owners'; R161/R166's challenge-route discrepancy stays at L10.
- **F-e:** restore S-3's `waits: HUMAN_ATTENTION` and actually derive an answerable attention, but the investigator
  still cannot classify a delta with no absorption-origin run. Answering lifts only the *staging wait on L8m*,
  after acceptance/build, not the F-e impossibility. No classification/disposition form is invented; normal
  realignment/object termination ends that instance. C39's admission-entry intake design stays separate.
- **Spent INTAKE budget:** derive the attention when the investigator step remains undischarged and its R145
  count reaches the current budget. Answering lifts only the L8m staging wait, never resets iterations or
  grants another task. A standing classification/disposition discharges first; a legitimate policy budget
  increase may make it ready under R145's count without changing that count. A new return to spent after the
  condition ceased is a new occurrence. No item-style principal/AMEND chain is invented for a system step.

`permanent_close` and `repeat_prompt` respectively hide or endlessly re-ask a persistent problem;
`answer_repairs` clears its underlying wait; `reset_budget` grants another iteration; `reuse_episode` lets a
past acknowledgment silence a later condition. Each has an explicit case. These choices restore the carried
attention assertions in the **design** only; real-owner assertion migrations belong to L8m detailing/build.

### S-22. Closed forms, REDIRECT and inspector

**Decided.** SD-211 adds one member, `content_ref`, required for `ANSWER` only. SD-214 refuses `REDIRECT`, so
this section's redirect member, its target rules and the `REF_TARGET` mapping are not adopted; a `redirect`
member on any record is `SCHEMA_RECORD`. The text as drafted follows.

C43 adds only two closed optional members to HUMAN_DECISION fields; conditionally required as specified above.
Target stays `{obligation: id}`. Extra fields or content on ACKNOWLEDGE/ACCEPT/REJECT/MOOT are
`SCHEMA_RECORD`. C46 redirect target must already be derived at the admitting head, be one of the three named
kinds, and be linked by the actual derivation to the same source report/event/condition; mere matching plan,
unit or textual similarity is not linkage. A consumed coordination is not derived and cannot be revived by a
pointer. A cross-frame route that cannot act for the source is not matching. Record uses no new envelope,
authority holder or role. On a persistent condition D records a pointer and leaves the condition visible; on
other notifications it closes only the attention. The destination is never answered by the redirect itself.

Proposed refusal mappings: `AUTH_ACTOR` for nonhuman; `AUTH_SUPERSEDES` for invalid replacement;
`OBLIGATION_NOT_DERIVED` for nonexistent or not-current event (except the exact authorized replacement);
`OBLIGATION_ANSWERED` for a second answer without replacement; `OBLIGATION_RESULT_DUPLICATE` for duplicate HDs
in one request; `OBLIGATION_OUTCOME_INVALID` for table X; `REF_TARGET` for an invalid redirect; `REF_OBJECT`
for missing retained content; `SCHEMA_RECORD` for malformed/extra fields; `SCHEMA_UNSUPPORTED` for the unchanged
F1/staging boundary. Existing unrelated step codes, authentication, secret checks, NOT_SETTLED ordering and
SD-204's REF_BASE condition still apply. The proposed mappings and widened duplicate meaning require C43
confirmation; no new reason-code token is introduced.

Inspector (§16.8): show each kind's allowed outcomes **and effects**, required content/redirect fields, counted
answer and in-force state, source identity and revision, related still-open obligations, missing remedy,
changed-target/withdrawn annotations, confidential-content limits and qualified head. C45 condition entries
remain in the visible wait list, not a cold digest. C47 merges enumerate exact members; one HD cannot discharge
an unlisted member or a later event. A mixed merge offers only the intersection of allowed outcomes; with an
empty intersection it cannot be answered as one judgment and must be split. A refused member refuses all HDs
of the batch; unrelated never-lost reports still follow existing salvage. No multi-target wildcard, hidden
cross-member supersession, agent answer, or outcome inferred from a prose reference.

**Consumers of the open attention set.** An answered notification leaves the derived set, so every reader
that infers a fact from that set must read the event instead. The one found: `Briefing.unfloored_failures`
(`derivation/briefing.py`) lists a counting failure as "failure counted, no floor event" (rendered by
`interface/render.py`'s digest) whenever no current `HUMAN_ATTENTION` names its `disagreement:` floor. After a
human answers that floor, the failure would be shown as never having raised one. The floor event is latched
(§6.8) and must still count as raised whatever its attention's answer state; L8m detailing inventories every such
consumer at the real owners. *[Cross-family review, Claude.]*

Material realized record retained/projected (within requested design scope, not a new product expansion):
the source event, human actor, outcome, content/redirect references, admission/frame/force/loss status and related
unresolved work, through the existing ledger and inspector (§0.5/§16.8). The intended reader is the deciding
human or reviewer asking what was answered, what still waits and why. The design models retain only abstract
facts and expected/observed case results; they omit real human narratives, credentials and live ledger data.
No new production storage/export surface or retention change is authorized; implementation remains pending.

### S-23. Carry closure and evidence contract

This inventory covers **all** baseline `L8m|C37` matches and the named nonliteral carries. Line numbers here
refer only to immutable baseline `688bac93`; use rule/section identifiers after editing. Repeated status/history
mentions route to the substantive row, not separate obligations silently dropped.

| Baseline plan locator(s) | Carry | Disposition in this draft |
|---|---|---|
| status line 6 (revisions 124, 129, 143, 154, 156, 163); §4.10 rows 4817, 4821, 4825-4826; 4836-4837; 4865-4876 | Stage S before detailing; C37 nine-kind scope; interim waits | S-18/S-19/S-21, conditional C42-C48; no build/acceptance claim |
| R30 §4.3; R81/R82/R84/R92 §4.8; §6 at 6805 | authorization/target gate, count, duplicate code, NOT_SETTLED, ready-but-unanswerable defect | S-19/S-22; current gates unchanged until build; R81 widening note retained for L10 |
| 5147 (L8b), survey PC-4/PC-5 | report resolving record; persistent no-judge attention | SC-S19, C44/C45; S-20/S-21 |
| R145 at 5557-5560; R147 at 5577-5582 | spent-budget escalation and F-e | S-21; explicit attention plus unchanged semantic wait; A-G15 closes only as a proposed design |
| 5636, 5653 (L8d test 1); R147 original assertion | S-3 `unanswerable_delta_waits_with_human_attention`, `waits: HUMAN_ATTENTION` | model discriminator restored; future real derivation case must replace R147 substitution; tests 4/5 must add answered-but-still-waiting and no-budget-reset cases |
| 5782, 5795, 5859 (checks/C36 pointer) | same F-e/C37 carry and C36-C41 batch | same S-21 disposition; C36 remains SD-187; no re-asking accepted forms |
| 6235 (R161), 6317, 6398 (L8f) | route-less delta/foreign disagreement; non-standing ABSORB; challenge-route discrepancy | S-18/S-21 answers only attention; eligibility/veto semantics and R161/R166 inconsistency stay at L10 |
| 6590, 6650, 6690, 6697 (L8h R177/R178) | newer-external ESCALATE and attention-answer closure | S-20 attention, no S-1 chain; exact L8h end-to-end answer scenario still owed at build; human-AMEND scenario stays L8n/L9 |
| 4825, 6708, 6741-6748, 6920 (tranche closeout) | L8l unowned-offer disagreement; all attention waits still open | direct offer subtype in S-18/S-21, no invented owner/disposition; closeout and final acceptance remain open |
| §4.9 C34/SD-182 | amendment attention cannot repair a missing Objective | S-19; no lift of missing-Objective refusal; L8n/SD-209 boundaries unchanged |
| survey C-G1/C-G2/C-G3 | target sets, per-kind outcomes, counting/supersession/materiality | S-19/S-21, C42/C45/C48; future shared derivation owner consumed by Admission/inspector |
| survey C-G4/C-G5/C-G6 | escalation route, inspector/merged answers, content member | S-20/S-22, C43/C44/C46/C47; L1c audit owed |
| survey C-G7; R148; §6 final line | real-ledger F1 and shadow-3 open attention | unchanged; L10 disclosure, no production qualification |
| cross-family review of `cb55780a` | readers inferring facts from the open attention set (`unfloored_failures`) | S-22 consumer paragraph; inventoried and tested at L8m detailing |

**Design evidence.** `models/attention_gl.py` and `models/cases_gl_attention.py`, wired into `run_models.py`.
The authored candidate had 196 cases and 23 distinct refuted readings. Applying SD-211 and SD-214 leaves 191 cases:
the five `REF_TARGET` cases and four other redirect cases are replaced by three refusal cases and one closed-form
case, and the `invent_redirect` reading by `redirect_admitted` (C46's pointer reading), so 23 readings remain. They exercise all six outcomes per kind, the separate control families, answer histories, loss and frame-force,
per-request duplication, supersession, existing-route redirects, merged members, recurring conditions, blocking
resumption, held versus attention escalation and the original F-e assertion. Every refuted reading has a
counterexample that the runner requires it to fail. The proposed branch's expected values are written from the
named owners and conditional settlements, not generated by evaluating that branch. Table admissibility and
state effects are separate observations, so an admitted response cannot hide an unchanged wait.

The `today_gate`, `today_intake`, `permanent_close`, `all_attention` and `materiality_rekeys` readings model narrow observed
baseline behaviors; they are not whole production implementations. A model failing them is not a failing
production test. Production qualification remains owed at the real authenticated Admission, derivation,
inspector and Dispatcher boundaries, including both record orders, retained content, challenge/loss replay,
frames, condition disappearance/return, and signed fixture compositions. No orchestrator source or test changes
are part of this round. Cross-family Review must challenge both the prose and the author-chosen oracles.

**Baseline owner probe (read only).** In the unchanged `test_reports` Scenario fixture, a HUMAN_QUESTION's
attention reads READY; `Legality.codes` on its human ACCEPT returns `{OBLIGATION_NOT_DERIVED}`. Directly
injecting a human ACKNOWLEDGE of a no-judge attention removes that attention while the underlying obligation
still reads `WAITING ('no eligible judge',)`. This probes real derivation and the Legality target gate, not
signed Admission: fixture injection deliberately bypasses authorization, so it proves no admitted human answer.
The report retains the reproduction recipe. No live ledger, agent execution or orchestrator suite was run.

## Batch 9: an integration's uncovered paths (C39, S-24), raised 2026-11-17

<a id="batch-9-an-integrations-uncovered-paths-c39-s-24-raised-2026-11-17"></a>

**Status: decided by SD-221 and SD-222 (stakeholder record item 136); the reading is accepted.** The bounded
GPT-family check of the application passed at `e68a4a88` ([Codex check](C39-DECISION-CHECK-E68A4A88-CODEX.md)), so the S-24 row binds on register blob
`8c0ccd28`. That check also confirmed F-S24b by a real-derivation probe, and its note N1 (a clause below presumed
a review) is repaired here. SERIOUS CHALLENGE SC-S24 was raised against SD-190's premise and is resolved by SD-221,
which replaces SD-190 with option B below. Governing SSDP 7.2.1. Claude (Anthropic family) wrote this batch; it is AI-asserted and not stakeholder acceptance. A same-family
adversarial check found it sound with corrections, applied below ([check](C39-SC-S24-CHECK-CLAUDE.md)). SD-190 (record
item 118) asked for a Stage S round extending S-2 with an `ADMISSION`-entry intake target. Starting that round, the
author found accepted text that C39 did not cite and that points the other way. The choice between the two options
below changes everything the round would build, so it goes to the stakeholder before any row, model case or
detailing is drafted (C51). Until then SD-190's interim holds: such an entry derives no `INTAKE`, as today.

**The decisions.** The text below keeps the challenge and options as put to the stakeholder.
- **SD-221 (C51):** option B. An `ADMISSION` entry is not an intake object, whatever paths its change gives
  `ssds.unclassified`. Its uncovered content is its own admitted work, `UNCLASSIFIED` and out of governing use until
  an ordinary change declares a unit over it. Catalogue §10.2's and §18.4's "uncovered or foreign observed change"
  is an observed (absorbed) change, its uncovered paths flagged. No row of S-2 changes. Option A is not adopted.
- **SD-222 (F-S24a):** the review gap goes to the next Manual amendment batch as a question, disclosed at L10
  meanwhile.
- **F-S24b** stays the author's to repair. Codex's probe confirmed it: under a write scope naming `u.md` and `v`, a
  review's `W` keeps `v` and drops the path-scoped unit `u`, and with it `u`'s author.
  **Repaired (gate-lift plan revision 175):** at `bfdba29a`, not integrated; see the
  [repair record](F-S24B-REPAIR-SSDS-8.0.md), which also raises SERIOUS CHALLENGE SC-F1 against §5.10 (b) and
  §1.8; SD-223 (record item 137) routes it to the later Manual amendment batch with SD-222. The frozen candidate
  `3edc764b` passed its GPT-family review (plan revision 176, [report](F-S24B-REVIEW-3EDC764B-CODEX.md)).

**The reading (S-24).** Catalogue §10.2 `INTAKE(δ)`'s objects and §18.4's "an uncovered or foreign observed change":
**ACCEPT as read** (SD-221): an observed change is an absorption entry (GR14's foreign change), its uncovered paths
flagged (GR2); an `ADMISSION` entry is never an intake object, so no `{admission}` target or identity type exists.
Realizes Manual §18.1, §1.8, §18.2 and §18.5. Evidence: `cases_gl_intake` S-24, four cases (the refuted reading
`admission_entry` is SD-190's option). Closes: survey A's C-A1 and A-G25; the plan's §4.10 row. The settled behaviour
is the current code's (`State.foreign_changes` derives objects only from `ABSORPTION` entries); a production test
pinning it for an integration that adds an unowned file is owed with L10's disclosures.

### SC-S24: is an integration's uncovered content an intake object?

**Earliest owner:** the Manual's §18 (D3), through the register's §18 row. **Kind:** consequential ambiguity of
accepted authority, and a decision taken on an incomplete premise.

C39 was asked, and SD-190 decided, on this premise: "Catalogue §10.2 and §18.4 and GR14 make such an `ADMISSION`
entry an intake object". The accepted texts below put that premise in doubt.
1. **Manual §18.1**, and catalogue §18.1, which register row 191 accepts: intake is a set of rules "over any content
   not produced by an admitted request." An integration's content is produced by an admitted request.
2. **Manual §1.8 (A9, SD-61):** "An item that may write content no other unit owns names that content in its write
   scope (§13.1)." Writing uncovered content is a route of ordinary, authorized work, and the write scope bounds it
   (`derivation/writescope.py` judges `ssds.unclassified` file by file). The section names no intake for it. A
   review of it is not assured, though: see the gap below.
3. **Manual §18.5:** "uncovered content is `UNCLASSIFIED` and excluded from governing use." This is an S2 effect. It
   holds whether or not an `INTAKE` exists, so the protection does not depend on an intake object.
4. **Section 18's own title** is "one route for every change of unknown provenance". Manual §19.1 says changes
   to `LEGACY(p)` or `UNGOVERNED` subjects "are absorbed and derive only intake classification for uncovered
   paths". The catalogue's minimum basis for a disposition is "`identity` on the absorption entry and delta key"
   (§4.3). GR14's Case C bullet classifies genesis-owned `ssds.unclassified` content with no intake object.
5. **The phrases the premise cites all sit inside §18's intake domain.** §18.2's pipeline runs on intake content
   and ends "INTAKE per delta, per uncovered or foreign change, and per offer". Catalogue §10.2 names "each uncovered
   or foreign observed change", and §18.4 "an uncovered or foreign observed change". Read inside §18.1's domain, an
   uncovered change is an observed change at uncovered paths. GR14 and GR2 already realize that: one `INTAKE` per
   foreign change, with its uncovered paths flagged.
6. **The texts naming an `ADMISSION` entry or an unclassified change** are all in the Phase G plan, a draft
   reading: the aside after §3.1's step 2 table (an entry "whose integration adds uncovered paths would also be an
   intake object (GR14)"), §6's "An `ADMISSION` entry is not an intake object until the gate lift (GR14)", and the
   package table's "per foreign or unclassified change". None cites owner text, and GR14's own bullets name "two
   kinds of intake object", deltas and absorptions.
7. **C39's alternative was framed** as "amending §18.4's reading". On the texts above, it needs no amendment; it is
   the Manual's own reading.

**The strongest text for A.** In "an uncovered or foreign observed change", reading B makes "uncovered" a subset of
"foreign", so the word adds nothing. "Observed change" is defined nowhere, and the observed tree also advances at
admissions (§18.2: "the last admitted observed tree"). One explanation fits B: before A9, `ssds.unclassified` was
optional (catalogue §1.8), and an admitted structure change could leave bytes in the uncovered region (catalogue
§1.4 rule 4, a composite set to `ABSENT`). So the word may be residue of the pre-A9 model. That does not settle it,
which is why this is an ambiguity, but §18.1's domain sentence is the governing definition.

**A case neither option covers.** An admitted structure change can move existing, unchanged bytes into
`ssds.unclassified`, by removing or narrowing a unit. Option A's object, the paths an admission changed or added,
misses it; option B leaves it unprompted, as today. The answer should cover the whole class.

**A gap found on the way, not part of C39.** Manual §13.3 requires a `REVIEW` for `IMPLEMENT` or `REPAIR` only when
D4 units change, and `UNCLASSIFIED` has no layer. So an item that writes only unowned content may carry no review. And
`derivation/judgment.py` builds a work judgment's content `W` from `work & scope`, the units the write scope names
directly (`_target_work`, `_transformation_work`). A write scope naming paths therefore leaves `ssds.unclassified`,
and possibly any unit covered only by a path term, out of `W`. That second point is a static reading, not yet probed.
Both are routed to their owners below, whichever option is chosen; under either, unowned content an integration
adds can reach the tree unreviewed, though excluded from governing use (§18.5).

**What depends on it.** Option A below builds a new closed target type and identity type (in-place schema-1
changes needing confirmation, as SD-187 confirmed L8e's), an Admission branch, a derivation of the new objects with
a publication-class rule, and S-3's two steps for each such integration, so a human disposition of each such
integration's unowned content. That is a detailing part and a build part, each checked by both families. Option B builds
nothing: today's behaviour becomes the settled behaviour, and the waiting part in the plan's §4.10 table closes.

**Not challenged:** S-2, S-2b, S-3, GR14's foreign changes, R139's diff base, the offer route (S-4) and R162.

### The options (C51)

**Option B, recommended: an integration's uncovered paths are its admitted work, not intake.**
- **The settlement.** A register reading, with no row change to S-2. Catalogue §10.2's and §18.4's "uncovered or
  foreign observed change" means an observed (absorbed) change, whose uncovered paths are flagged (GR14, GR2). The
  Phase G plan's aside is withdrawn. R162's "an intake object of the foreign kind" stays the only foreign form.
- **The content.** It stays `UNCLASSIFIED` and excluded from governing use (§18.5) until an ordinary change declares
  a unit over it, and that change is reviewed like any other. A classification needs no intake object (GR14), so the
  content can still be classified.
- **The cost.** Nothing prompts a human to classify an integration's uncovered content, and, by the gap above, it
  may not be reviewed either. The write scope bounds it, and §18.5 keeps it out of governing use.
- **The wording.** A Manual clarification may follow with a later amendment batch (the SD-120 pattern). It is not a
  precondition.
- **What changes.** SD-190 is replaced. The plan's §4.10 row for A-G25 closes as settled, with no part and no L10
  deviation, because the behaviour is then the rule rather than an interim refusal. The plan's mentions of C39's
  round (§4.10's notes, R139, R162's wording, the L8h and L8m carry lists, the closeouts' open lists) and the Phase G
  plan's §6 line are updated to say so.

**Option A, SD-190 as decided: an `ADMISSION` entry adding uncovered paths is an intake object.** The round would
then draft S-24 roughly as follows, for review and acceptance.
- **Target:** a new closed type `{admission: d}`, naming an accepted admission with an effect. It is also an
  `identity` basis type, and the minimum basis is an `identity` entry on the target.
- **The object and its paths:** the paths the admission's own change (`tree(view(n-1))` to `tree(view(n))`) changed
  or added that `ssds.unclassified` owns in `view(n)`, judged at `n`. Removals and covered paths are not intake.
- **Publication:** an admission classified `OVERTAKEN` is not an object, since its content never reached the tree
  and a revalidated request is a new admission. An `UNKNOWN` class keeps the object, so there is more intake, never
  less.
- **`QUARANTINE`:** names only those paths. Supersession names the same target. There is no owner, so disagreements
  wait with human attention.
- **Standing:** unlike S-2, the authors are known. Independence follows §5.10 (b) and (f) against the integration's
  recorded authors, and offered or shared content counts as of unknown authors. So a fresh agent outside the
  authors' lineage can stand.
- **Steps:** S-3's two steps, with a human-held disposition step.
- **Then:** a Manual clarification of §18.1 ("or uncovered content an admitted request added"), the schema
  confirmation, and an L8o detailing and build.

**Not offered: a third option.** B plus a non-intake prompt, such as a classification task after an integration
that adds unowned content, or a rule that an item writing unowned content owes a `REVIEW`. Either is a Manual change
for its owner, and the second is what the review gap above asks about. It is better decided there than folded into
C39.

**Why B.** It is what Manual §18.1 and §1.8 say. It adds no schema, no Admission branch and no human disposition. A
does not close the review gap either: its human step comes after integration, and it misses bytes a structure change
leaves unowned. The gap is better closed where it arises, at §13.3 and the review's judged content.

### Bindings

Repository commit `af5a2c428a376134b7ba02615cde382df1e48bcc`. The Manual is blob `38f75696` (§1.8, §5.10 (b) and
(f), §13.1, §18.1-§18.5). The catalogue is blob `90bf3eae` (§10.2, §18.1-§18.4). The G2 register is blob `ba9e74a1`
(rows 191 and 225-227). The Phase G plan is blob `f68fbc3d` (GR2, GR14, and the aside after step 2's table). The
stakeholder record is blob `bad05396` (item 118, SD-190). The C36-C41 draft and survey A's C-A1, in
`scratch-l8-2026-11-11/`, are finding inventories, not authority.

**Routed findings (either option).**
- **F-S24a, D3 (Manual §13.3):** no `REVIEW` is required of an item whose change writes only unowned content.
  Proposed: put to the stakeholder with C51, as a question for a later Manual amendment batch.
- **F-S24b, D4 (`derivation/judgment.py`, `_target_work` and `_transformation_work`):** `W` keeps only units the
  write scope names, so a unit covered only by a path term may be left out, which would shrink a review's judged
  content and its authors. To be probed against a fixture before any repair; if confirmed, a defect owed before L10.

PEM stays cold: no trigger fires. This raises a reading of accepted text; it reworks no mature mechanism and recovers
nothing. No D1 or D2 authority is read or changed, and no realized result is produced or reviewed.

## Batch 10: the cutover and rollback forms (S-25 to S-28), proposed 2026-11-20, decided 2026-11-20, bound 2026-11-21

**Decided** (stakeholder record item 141): every recommendation was taken. SD-227 (C58: option A, adopting SD-225's
interim as template 5's register reading), SD-228 (C53: the shared forms, the reconstruction-minimum key, a subject's
rollback to its own pre-cutover `LEGACY(p)`), SD-229 (C54: a new system ID at signed fixture genesis), SD-230 (C55: the
signed record is the decision), SD-231 (C56: `cutover_holders` record a rollback), SD-232 (C57 (a)-(d), literal, (d)
as proposed). G2 workplan revision 10 carries the rows, accepted on blob `4ca9ffba` at `5bd71a21` after the bounded
GPT-family check (`G2-REV10-CHECK-5BD71A21-CODEX.md`). The cases this batch's text calls `proposed` computed the
recommended branches; at that acceptance the selected branches' 31 cases were relabelled `settled` in the case file.
One keeps `proposed`: `the_unchanged_alternative_keeps_class_veto_and_endpoints`, a diagnostic of C57 (d)'s
unselected `needs_equivalence_on_unchanged` alternative (Codex's recheck of `58c27957`, A2). SC-L9T1-1 (SD-226)
and its `provisional` cases stay open for the later Manual batch, with T2, W1-W3 and the mixed-origin history Codex
added.


<a id="batch-10-the-cutover-and-rollback-forms-s-25-to-s-28-proposed-2026-11-20"></a>

**Status: decided 2026-11-20 (record item 141), after its same-family checks, Codex's review and bounded recheck,
each NO-PASS repaired, and the last repair's same-family check (PASS at `f53b90b3`).** Governing
SSDP 7.2.1.
- **Who drafted it:** Claude (Anthropic family), for the gate-lift plan's L9f (§4.11). It is AI-asserted, not
  stakeholder acceptance.
- **Revision 0** (`d9ccbcce`) was checked by an independent same-family reviewer: **NO-PASS**, blockers B1-B4 and
  notes N1-N11. The check's record is `check-d9ccbcce.md` and its probe `probes/probe_f_s28a.py`, both in the
  untracked scratch directory `scratch-l9-2026-11-20/l9f/`. This revision repairs them (§Checks, batch 10).
- **Revision 2** (`63bef938`, as frozen in the reviewed tranche) was reviewed by Codex (GPT family): **NO-PASS** on
  B1, B2, B4 and B5 for this batch. The review also raised SERIOUS CHALLENGE SC-L9T1-1 (T1, below). Its B3, the
  restoring review's brief, is L9b's. The review is in the untracked `scratch-l9-2026-11-20/CODEX-L9-T1-REVIEW.md`.
  This revision repairs those findings (§Checks, batch 10).
- **When rows bind:** the stakeholder answered C53-C58 (record item 141). G2 workplan revision 10 carries the rows;
  the bounded GPT-family check of that application passed at `5bd71a21`, so they bind on blob `4ca9ffba`.
- **S-29** is not drafted: it is conditional on L9e's reading.

**SERIOUS CHALLENGE SC-L9f-1: the accepted template-5 design does not realize Manual §16.11 (g) when the reader's
cause drifts.** It is confirmed on a fixture ledger through the real Admission and Publisher (S-28 below; C58 leads
the batch).
- **What the probe showed:** a passing `REVIEW(X)` recorded `(o, NO_ACCEPTED_PUBLICATION)`. A publication then moved
  the cause to `UNPARSEABLE`, and the integration was `ACCEPT` with no reason. That integrated an uncertainty no
  judgment accepted, against §16.11 (g)'s "No permissive effect of a result that states an uncertainty therefore
  exists before the uncertainty is accepted".
- **Earliest owner:** the G2 register's S-10 row (template 5) and the gate-lift plan's §4.2 L2e reading, at Stage S.
  It is not the Manual, which states the requirement.
- **Recommended:** option A, an integration-time re-read of the uncertainty that refuses as a non-merit wait.

**SERIOUS CHALLENGE SC-L9T1-1 (T1): G4 cannot be met for a subject cut over from `UNGOVERNED`.**
- **Raised by:** Codex's GPT-family review of the tranche.
- **The conflict:** §31.1's G4 row needs, "per subject: ... demonstrated rollback (§19.7)". §19.1 ("an `UNGOVERNED`
  subject cut over has none") and §32.2 give such a subject no rollback, so a Case C subject can never pass G4 as
  written. That may be intended, but no text says so.
- **Earliest owner:** the Manual (D3), §19.1 and §19.5 composed with §31.1.
- **Routing:** the stakeholder routed it by SD-226 (record item 140) to the later Manual amendment batch, with SC-F1
  and SD-222, and today's text stays the baseline. SD-226 is quoted from the stakeholder record, item 140.
- **Under SD-226,** 7a and 7b may build fixture cutovers from `UNGOVERNED`. Each is marked never G4-qualifiable under
  the current text and is disclosed at L10.
- **Which of this batch's claims depend on it.** These stand as read from today's text, and are provisional on the
  Manual owner's answer to SC-L9T1-1:
  - S-25 (c)'s settled leg (a subject cut over from `UNGOVERNED` has no rollback);
  - S-25's unit origin guard (a unit that entered `NATIVE` from `UNGOVERNED` has no way back);
  - any G4 reading in S-25 (c) and S-26.

  Nothing else in the batch depends on it. The forms, S-26's condition 6, S-27 and S-28 hold whatever the answer.

**What else needs the stakeholder.**
- **No item of this batch stopped as a Manual question,** apart from SC-L9T1-1, which the review raised. Three points
  are choices between readings of open accepted text. Each is put to the stakeholder with its alternatives computed,
  never refuted:
  - S-25 (c)'s baseline binding (C53 (c));
  - S-26's condition 6 (C55);
  - S-27's condition 2 (C57).

  Choosing C55 (b) or any of C57's alternatives would make it a Manual question.
- **Survey B's SC-cand-1 and SC-cand-2** are left as stakeholder choices (C53 (c), C55), not SERIOUS CHALLENGEs. Each
  recommended branch can be built and fails closed.
- **For the later Manual amendment batch:**
  - **SC-L9T1-1 (T1)** is a SERIOUS CHALLENGE, routed there by SD-226 (above).
  - The rest are a conditional tension and wording clarifications (the SD-120 and SD-222 pattern), none a
    precondition.
  - **T2, conditional on C53 (c)'s recommended reading:** a subject `NATIVE` at genesis has no version rollback, and
    §32.2 does not disclose it.
  - **W1:** "the pre-cutover baseline", repository-wide in §0.4 B3 and §29.7, beside a subject's own `LEGACY(p)`
    (S-25 (c)).
  - **W2:** catalogue §19.5's "the cutover gate" (S-26).
  - **W3:** §19.5 (2)'s class, its "a separately governed change", and whether an unchanged revision needs an
    equivalence (S-27's C57 (a)-(d)).

**Model and case counts.** Model `models/cutover_gl.py`; cases `models/cases_gl_cutover.py`.
- **Cases:** 48. They fall into three labels, and `run_models.py` checks all three expected values alike and reports
  the split:
  - **14 `settled`**, decided by owner text;
  - **2 `provisional`**, settled on the baseline text SD-226 keeps but open under SC-L9T1-1 (the two ex-`UNGOVERNED`
    rollback cases);
  - **32 `proposed`**, the expected value of this draft's recommended branch, not a settlement.
- **Refuted readings:** 10, all reproduced.
- **Alternatives** put to the stakeholder, computed and never refuted: `repository_baseline`, `any_legacy` (on the
  legacy-origin leg), `separate_gate`, `per_part`, `covering_classes`, `needs_equivalence_on_unchanged`,
  `authoring_route`, and the held source mode.
- **Scratch mutation pass:** rerun at revision 3 with 15 mutants, all killed. Three were new: the origin guard, the
  no-uncertainty branch, and the principal branch; one was retargeted. It was not rerun after revision 4's change to
  the unit origin. It is evidence about the cases, not about the
  readings.

### Bindings

Repository commit `1b4f00de1bf129e8d9b44ca50a81b403ce87f9d8`. Blobs:
- the Manual `38f75696`: §0.4 (B1-B3, M6), §0.6, §3.5, §8.3 step 7, §16.11 (g), §19.1, §19.3, §19.5-§19.7, §19.9, §28,
  §29.7, §31.1 (G4), §32.2;
- the catalogue `90bf3eae`: §3.4, §4.4, §7.4-§7.6, §10.2, §13.3, §19.5-§19.7, and :2791 (part and composite
  equivalences);
- the G2 register `ff133c5d`: §19 row, S-5 status and units rows, §5.6;
- the gate-lift plan `36580370`: §4.2's L2e reading, R46, R156-R158, R160, §4.11;
- the stakeholder record `3acecd08`: SD-146, SD-187, SD-192, SD-194, SD-196, SD-202, SD-224;
- A11 `da406246`: §4.6, §4.11, §4.12, §8 #10;
- the Phase G plan `f68fbc3d`: GR10, GR28, GR29, §4's 61cd09b N6;
- the S-10 draft `eebda3b9`: item 5, §8.

Code read, at the same commit:
- `admission/legality.py` `memory_refusals` (blob `a7811f70`);
- `derivation/briefing.py` `memory_uncertainties` (`d0562b11`);
- `derivation/conformance.py` `evaluated` and `uncertainty` (`333d4582`);
- `admission/engine.py` `review_codes` (`553a7009`);
- `ledger/schema.py` (`is_mode`, `COMMIT_RE`, the `MODE_TRANSITION` forms);
- `derivation/items.py` (`Enactment`, `item_level_target`);
- `derivation/workflow.py` `_review_obligations`.

The same-family check's probe `probe_f_s28a.py` (scratch, untracked) is evidence for SC-L9f-1. Surveys B and C
(`6fac10e9`, `9f4711c0`) and `PROTOCOL-RELEASE-STATE.yaml` are read as data, not authority. PEM
stays cold: no trigger fires. This designs new forms; it reworks no mature mechanism and recovers nothing. No D1 or D2
authority is read or changed. No empirical scientific result is produced or reviewed; the realized results are
synthetic design diagnostics, the model harness runs and model calls each revision records.

### S-25. The cutover and rollback record (B9-G2 to B9-G4; Manual §19.1, §19.5, §19.7; catalogue §7.4, §19.5)

**Sources.** Manual §19.1, §19.5, §19.7, §0.4 B1-B3, §29.7; catalogue §7.4, §19.5; A11 §4.6, §4.11; the register's
S-5 units row; R157; SD-187's "later" list.

**The question.** The 6b subject form `{subject, mode}` names no source mode, yet catalogue §7.4 and §19.5 compare
"the record's source mode" with `s`'s admitted mode. R157 puts the quiescence list and the resumed baseline in "one
form shared with the subject-level cutover and rollback records", and leaves open the baseline's identity type.
Five sub-questions:
- (a) the source mode;
- (b) the quiescence list's run identity, emptiness and uniqueness;
- (c) whose baseline a rollback resumes;
- (d) the baseline's identity type;
- (e) what Admission can check of "never guessed" when derivation reads no release-state file (GR10).

**(a) The source mode.** The two readings give the same frame on every admitted history. That holds by construction,
since the member's admission check forces `from` to the held mode, so it is a definitional remark and not evidence
(`source_mode_readings_agree_by_construction`):
- **a signed `from` member**, checked against `s`'s admitted mode at the record's own admission;
- **the held mode**, `s`'s mode read at the record's position, with no member.

They differ in one way. A record that misnames the mode it leaves is refused at once under the member, while under the
held reading no such record can be written (`a_wrong_source_mode_is_refused_at_the_records_own_admission`).
**Recommended (proposed): the member.** It lets the human's signature name the `LEGACY(p)` it leaves, which is the `p`
the quiescence list is about ("runs bound to `p`"). It makes the subject's record the unit form's twin (§19.5:
"recorded and admitted as a subject's cutover record is"). It also gives S-25 (c) a ledger fact to read. It is an
in-place schema-1 change, so C53 asks for it.

**The form (proposed, C53 (a)).** Its cases are `proposed`. Every record with `NATIVE` on one side uses one shared
form; 6b's `{subject, mode}` stays for non-`NATIVE` subject moves only (GR29), as does `{unit, from, to}`.
- **Into `NATIVE`:** `{subject | unit, from, to, quiescence}`, with `from` `LEGACY(p)` or `UNGOVERNED`.
- **Out of `NATIVE`:** `{subject | unit, from, to, baseline}`, with `to` `LEGACY(p)`.
- **Refused:** `NATIVE` to `NATIVE` (a ruleset-only change is neither a cutover nor a rollback; GR29's latent
  difference stays unreachable); any `UNCLASSIFIED` side (`REF_MODE`); a `NATIVE` side in 6b's form.
- **The target `NATIVE`'s ruleset** equals the system in force (B9-G8, GR29). That is 7a's check, not modelled here.

**(b) The quiescence list.** Catalogue §19.5 (5): "every known in-flight legacy run on `s` (open workplans, branches
and tasks bound to `p` that touch `s`)", each `DRAINED`, `PINNED` or `MIGRATED`, "attested complete by the human
gate".
- **Entry:** `{run: {kind, locator}, disposition}`, where `kind` is `WORKPLAN`, `BRANCH` or `TASK` and `locator` is an
  exact string, compared by equality and never normalized (A11's repository-identity rule).
- **Empty allowed:** `[]` states that no run is known. "Every known" can be none, and R158 set the precedent for the
  fork's list.
- **Absent refused:** an absent member states nothing, which is not an attestation (`SCHEMA_RECORD`).
- **No run twice:** a duplicate is refused even with another disposition. This rests on precedent, not owner text:
  the round record's batches 1-4 check B8 (S-8's duplicates refused) and the gate-lift plan's R3 and R9 uniqueness
  rules (as R157 applies them to `LEGACY_RELEASE.scope`). `duplicates_allowed` is refuted on that precedent.
- **Unknown disposition refused.**
- **The attestation is the signed record itself.** No separate member is added: the designated human signs it (S-26).
- **What SSDS does not check.** Completeness is the human's attestation "to its knowledge" (M6), and SSDS verifies no
  locator. The list names legacy-process runs, those bound to `p`. SSDS's own open or suspended tasks are governed by
  derivation, and nothing derives an entry from them. The plan's L9e note gives a reason to build before 7a: "suspended
  tasks are open tasks for the quiescence list". Under this reading that reason falls away, though L9e's other
  reasons for preceding 7a may stand.

Weighed against: `nonempty_quiescence`, `optional_quiescence` and `duplicates_allowed`, each refuted by a case.
Not offered: a mechanical completeness check over SSDS tasks touching `s`. No text gives one, and it would be new
semantics.

**(c) Whose baseline: a choice for the stakeholder (C53 (c)).** The texts point two ways.
- **For the subject's own process:**
  - §19.7 says "version rollback to the immutable pre-cutover baseline (B2) ... resume the pinned baseline process
    there ... The `MODE_TRANSITION` back to `LEGACY(p)`".
  - §19.1 has a unit go "only to a `LEGACY(p)` subject, by a human-gated record naming the baseline from which that
    process resumes".
  - §0.4 B1 keeps older version-bound work "under its declared version and immutable source".
- **For one repository-wide baseline:**
  - §0.4 B3: "Protocol 7 inheritance is final at 7.2.1; the pre-cutover baseline is resolved from
    `PROTOCOL-RELEASE-STATE.yaml`";
  - §29.7's row: "pre-cutover baseline | resolved from `PROTOCOL-RELEASE-STATE.yaml`, currently 7.2.1".
- **G4 bears on both.** §31.1's G4 row needs, "per subject: §19.5 cutover conditions, demonstrated rollback (§19.7),
  human and project approval".

**The readings.**
- **Proposed (recommended): the subject's own pre-cutover `LEGACY(p)`.** A subject rolls back only to the
  `LEGACY(p)` that its current `NATIVE` tenure was cut over from (the enacting cutover record's `from`). A unit goes
  into any `LEGACY(p)` subject, whose process is its baseline, unless it entered `NATIVE` from `UNGOVERNED`. Both
  parts are §19.1's.
  - The first is settled.
  - The second is provisional on SC-L9T1-1. It is the model's `unit_origin` with `unit_origin_guard`, composed in
    `unit_rollback`.
  - The unit's origin is its mode before the cutover that began its current `NATIVE` stay, its own or its subject's,
    since parts share their subject's mode (§19.1, M3). A later move between `NATIVE` subjects does not erase it, and
    an earlier stay does not decide it.
  - **Open, with SC-L9T1-1 (SD-226):** an earlier stay can end without the unit's own rollback. A unit cut over from
    `UNGOVERNED` into a `NATIVE` subject that was cut over from `LEGACY(p)` leaves `NATIVE` when that subject rolls
    back. Whether §19.1's "no way back" bars such a subject rollback is open in the Manual; the model admits the
    unit's later rollback after a re-cutover from `LEGACY(p)` and claims nothing for it.
  - A `NATIVE`-at-genesis unit is barred by no text.
  - **Why:** "back", "resume" and "pre-cutover", with §19.5's reuse of the symbol `LEGACY(p)`, and B1. Version-bound
    older work then resumes under its own version.
  - **Under it,** a subject that no cutover made `NATIVE` (a `NATIVE` genesis) has no version rollback. That is
    disclosed as T2.
- **Alternative `repository_baseline`:** every subject rolls back to the repository's pre-cutover baseline, B3's
  and §29.7's value.
  - **Why:** B3 and §29.7 name one baseline. It would also make a demonstrated rollback the same act for every
    subject, which serves G4's demonstration.
  - **Buildable the same way.** Admission reads no release state under either reading. Here the human's signed
    baseline attests that `p` is the repository's baseline. If a mechanical check is wanted, a ledger fact naming the
    baseline (a genesis or policy member) would be a schema question, not a Manual one.
  - **Under it,** a subject under an older `p` resumes the newer process, against B1's version binding. A `NATIVE`
    genesis subject could roll back to it.
- **Alternative `any_legacy`:** any `LEGACY(q)` with a release entry. Its target is not tied to any pre-cutover
  process.

**Settled under every reading:** a subject cut over from `UNGOVERNED` has no rollback ("an `UNGOVERNED` subject cut
over has none", §19.1; §32.2: "has no way back, which inherits the subject-level gap"). `any_legacy` is refuted on
that leg alone. The same holds for a unit that entered `NATIVE` from `UNGOVERNED`, by its own cutover or by its
subject's (§19.1: "a unit that entered `NATIVE` from `UNGOVERNED` has no way back"; §32.2: it "inherits the
subject-level gap"). Otherwise a part of an ex-`UNGOVERNED` subject could escape the subject-level rule by a
membership change.
- **The prohibited legs:** `a_unit_that_entered_native_from_ungoverned_has_no_rollback` gives `ENACTMENT_ROLLBACK`
  for the unit's own cutover, its subject's, and its subject's followed by a later own cutover.
- **The allowed origins:** `a_unit_rolls_back_into_a_legacy_subject` admits a cutover from `LEGACY(p)` (its own or
  its subject's) and a `NATIVE`-at-genesis unit, beside `REF_TARGET`.
- **Labels:** both ex-`UNGOVERNED` cases are `provisional`.

Against G4's "demonstrated rollback", such a subject can therefore never pass G4. That is SERIOUS CHALLENGE
SC-L9T1-1, routed by SD-226. Both legs are provisional on its answer.

The case `a_subject_rolls_back_to_the_process_it_was_cut_over_from` is `proposed`, and computes both alternatives
without refuting them.

**(d) The baseline's identity type.** `baseline: {protocol, public_source, recovery}`:
- `protocol` equals the target `LEGACY(p)`'s `p`;
- `recovery` is a full commit identity (`COMMIT_RE`'s 40 or 64 hex digits);
- `public_source` is a full commit identity or `NONE`, as the release state's historical entries allow (5.16.0 and
  6.0.0 have none); §29.7 keeps "public fallback and recovery distinct".

These mirror the release state's entry for `p`. They are the immutable identities the process resumes from, and SSDS
owns neither them nor their meaning (§28's version table). Refused:
- a ref name such as `main` (`SCHEMA_RECORD`; `ref_names` is refuted, "never guessed");
- a protocol other than the target's (`ENACTMENT_ROLLBACK`);
- a missing baseline (`ENACTMENT_ROLLBACK`, A11 §4.11's "a missing rollback");
- a target of `UNGOVERNED` (`ENACTMENT_ROLLBACK`).

Alternative: `{protocol, source}`, a single commit. It is simpler, but it conflates the two identities §29.7 keeps
apart.

**(e) "Never guessed".** Admission checks what it can without reading the release state:
- the baseline is present and names no default;
- its protocol is the target's and, for a subject under C53 (c)'s recommended reading, the pre-cutover `p`;
- its references are immutable identities, never a branch, tag, "latest", accepted-current or a host's
  installation.

The resolution from `PROTOCOL-RELEASE-STATE.yaml` is the signing human's attestation, shown by the inspector. That is
the `LEGACY_ACCEPTANCE` pattern (§19.2: it "cites" the release-state entry; its built form records the citation).
- **Not recommended:** Admission reading the release-state blob at a cited commit. SSDS would parse a file the SSDP
  release process owns, and in the protocol repository, which is not always the product repository.

**What it realizes.** Manual §19.1, §19.5 (5), §19.7, M6 and B2. It fixes A11 §4.11's unit-form members and gives the
6b form its `NATIVE` twin.

**Proposed register row.** §19.1 and §19.7, §3.4 `MODE_TRANSITION`'s `NATIVE` forms (S-25): **REPLACE**, adding the
shared form above to the S-5 units row and the §19 row:
- the `quiescence` and `baseline` members and the subject's `from`;
- a subject's rollback as C53 (c) decides: proposed, only to its pre-cutover `LEGACY(p)`. It is refused from an
  `UNGOVERNED` origin under every reading, and with no cutover under the proposed one (`ENACTMENT_ROLLBACK`);
- the record's form refusals at its own admission.

Evidence: S-25's 21 cases (17 `proposed`, two `provisional`). Closes B9-G2 to B9-G4. C53 was
answered by SD-228, which gives SD-187's later confirmation.

**Still failing closed meanwhile:**
- every `NATIVE` record, refused `SCHEMA_RECORD` (`schema.py:818-819`), or at `admit_lifecycle` and replay
  (`mode_moves.py:279-280`; `history.py`'s fold raises `Undecidable` under `/3`);
- `cross_mode_moves` skipping `NATIVE` edges, so a crossing is `STRUCT_MODE_MIXED`.

### S-26. Condition 6 and the cutover gate (B9-G7; Manual §19.5 (5)-(6); catalogue §19.5, §7.5, §10.2)

**The question.** Is the signed cutover `MODE_TRANSITION`, with condition 5's attestation, the cutover decision? Or
is a separate decision owed on a derived "cutover gate", and if so with what identity, holder and currency?

**The reading (proposed, C55): the record is the decision.**
1. **"Human-gated" is the Manual's word for a lifecycle record by an authenticated human.** See §3.5 and §19.9's "Like
   every lifecycle record it is human-gated", and §19.6's "a human-gated lifecycle record". Catalogue §19.5 calls the
   cutover record "a lifecycle record, so an authenticated human".
2. **The designations match.** §19.3 designates a human "for its cutover decision (§19.5 condition 6)". Catalogue
   §19.5 has "the actor policy designates" record the `MODE_TRANSITION` directly.
3. **The gate the frame derives is the subject's ordinary one.** Catalogue §19.5 says that once the record acts,
   "`REVIEW(s, r)`, `ACCEPT(s)` and the cutover gate are derived there like any frame obligation". The same section's
   re-application needs "fresh acceptance and gate" while "conditions 1-6 are not re-checked". So its "gate" is the
   native subject's ordinary gate: the carrier item's gates on `s`'s revision (§7.5, §10.2's `GATE(g)` for a
   policy-required gate). It is not a seventh mechanism.
4. **No text gives a system cutover gate** its identity, its readiness, its evidence core, or how its term would stay
   out of `s`'s validity after the cutover.
5. **§31.1's G4 row does not change this.** G4 needs, "per subject: §19.5 cutover conditions, demonstrated rollback
   (§19.7), human and project approval", and §19.9 says "Moving any subject to `NATIVE` is a cutover under G4". G4
   is a program gate, as G1-G3 are, and its row lists the evidence the gate needs. The reading is:
   - **its "human ... approval"** for a subject is the in-ledger cutover decision, condition 6, which is this record;
   - **its "project approval"** lives outside SSDS, as the project's gate decision on that subject, as G1-G3's are
     recorded in the stakeholder record. On shadow and fixture ledgers no G4 is reached: real subjects never change
     mode (G2 §2 item 1, GR1, F1);
   - **catalogue §19.5's "the cutover gate"** is not G4, which is not a ledger obligation.

   If the stakeholder wants the project's approval inside the ledger, that is C55 (b) with the project authority as
   holder. It is a Manual question.

**Identity, holder and currency under the reading:**
- **Holder:** the subject's domain `cutover_holders` (for a unit's cutover, `T`'s domain). With none designated, the
  record is refused (B9-G6 below).
- **Currency:** the enactment. The record acts only in its enactment's frames, once per enactment, and never after
  the carrier integrates, so a new iteration needs its own record (`condition_6_is_current_only_in_its_own_enactment`).
- **Gates:** the carrier item's ordinary gates on `s`, in the run `rid` that is `X`'s enactment.

**The alternative (C55 (b)): a separate system gate, a Manual question if chosen.** `GATE(cutover)` on `(s, σ, r)`
would be derived only in a frame where the record acts, held by `cutover_holders` or by G4's project authority,
answered by a `GATE_DECISION` in frame `id(X)`, in the run that is `X`'s enactment, with its term read by condition 6
alone.
- **What it buys:**
  - the decision comes last, on the gate brief's evidence core (§16.6);
  - the gate gives `REJECT`, supersession and qualification;
  - it could carry G4's approval in the ledger.
- **What it costs:** the gate's identity, holder, readiness, frame-only scope and `QUALIFIED` rule are D3 semantics
  the Manual does not state. Choosing it goes to the Manual owner (W2), as C57's `authoring_route` would.

**The costs of the reading, disclosed:**
- **The decision comes first.** The record must be admitted before `ACCEPT(s)` is derived in the frame, so the
  decision precedes the owner's acceptance. Conditions 1-5 stay mechanical enactment conditions at integration, and
  condition 3 is a separate judge's.
- **No decline route of its own.** Before integration the human can stop the cutover only by ordinary routes: a
  report, a challenge, or withholding a gate the item requires. Afterwards there is a rollback.

**Model.** The cases show:
- the integration enacts with the record and conditions 1-5, and no gate decision
  (`the_signed_record_is_the_cutover_decision`, `proposed`; `separate_gate` computes `PENDING`);
- the frame derives `ACCEPT(s)`, `REVIEW(s, r)` for D1/D2 and the item's gates, and nothing before the record acts;
- condition 6's currency is the enactment;
- only the designated human records it, and never twice in an enactment or after integration.

**Proposed register row.** §19 row, condition 6 (S-26): **ACCEPT as read**, adding the reading above, with G4's
project approval stated as outside SSDS. Evidence: S-26's six cases, two of them `proposed` (B9-G6's and B9-G11's
included). Closes B9-G7 and survey B's SC-cand-2; C55 was answered by SD-230.

**Still failing closed meanwhile:** no subject cutover record is admissible (`engine.py:1054-1055` requires the
`ADMITTED` frame), so no cutover frame or condition exists.

### S-27. Condition 2 for a subject (B9-G10; Manual §19.5 (2); catalogue §3.4, §4.4, §13.3, §19.5)

**Settled by the texts:**
- **The revisions.** Condition 2 runs from the subject's pre-cutover revision to its native revision, `X`'s. By S-16,
  a head change to one of `X`'s own units sends `X` to a new iteration, so the pre-cutover revision is `rev(·, B)`.
- **A consumer-class equivalence does not state it**, and a standing `NOT_EQUIVALENT` vetoes one that would (§4.4).
- **A unit's cutover** reads the moved unit's content only (§19.5 item 2, A11).

**Open, put to the stakeholder (C57).** Four questions. Each recommendation reads the text literally where it can:
- **(a) The class.** Manual §19.5 (2) says "a current `MIGRATION`-class equivalence", and catalogue §19.5 (2) "a
  current `EQUIVALENCE` of class `MIGRATION`".
  - **Proposed: `MIGRATION` only.** Catalogue §4.4's covering rule ("`EDITORIAL` and `REPRESENTATION` ... cover every
    class") is stated for entries of a class. It names the cutover condition only for `MIGRATION` ("`MIGRATION`
    covers only `MIGRATION` entries and the cutover condition"). Manual §19.3 lists all three classes explicitly for
    status, and §19.5 does not.
  - **Alternative `covering_classes`:** an `EDITORIAL` or `REPRESENTATION` equivalence also states it, as a
    fortiori meaning-preserving. It is a Manual question if chosen (W3), because it widens the literal D3 text of
    condition 2.
- **(b) The subject or its parts.** An `EQUIVALENCE` targets one unit, `(u, r_from, r_to, class)` (§3.4), and a
  composite is a unit. "Part and composite equivalences do not entail each other" (catalogue :2791; Manual §32.2).
  - **Proposed (literal): one equivalence on the subject itself,** from its pre-cutover revision to its native one.
    Condition 2 speaks of "a ... equivalence" for "a cutover of a subject", and condition 3's acceptance is of that
    subject's revision.
  - **Alternative `per_part`:** one equivalence on each changed part instead, A11's per-unit pattern, which A11
    states for status. It is a Manual question if chosen (W3), because it reads condition 2's "a ... equivalence" for
    the subject differently. So is requiring both.
  - **Neither entails the other,** so the choice can matter. Under the literal reading, a standing objection to one
    part's change does not reach the composite's equivalence (:2791). Under `per_part`, an objection to the
    composite's change does not reach the parts'. Requiring both would be stricter than either text. It is not
    offered as recommended, but the stakeholder may choose it.
  - For a leaf subject the readings coincide.
- **(c) "A separately governed change".** No text says what record establishes one.
  - **Proposed: a change other than the carrier.** A carrier that changes meaning fails condition 2, and the meaning
    change is made under the legacy process before the carrier's base, or as a native change after the cutover. This
    needs no new record and fails closed.
  - **Alternative `authoring_route`:** an `AUTHOR` carrier's own governance (its review and domain-class acceptance,
    §13.3) is the separately governed change. Condition 2 would then hold for every D1-D3 carrier, beside condition 3.
    It is a reading of D3 text, so it is a Manual question if chosen (W3).

- **(d) An unchanged revision.** Catalogue §19.5 allows a carrier "for a mode change with no content change, ...
  `tree(C) = tree(B)`". It does not say whether condition 2 then needs an equivalence.
  - **Proposed:** it holds with none, since no revision changed; a judgment relating the equal revisions could still
    exist, and the alternative requires one. Revision 2 cited §4.4's
    `sat`, which the review rightly found to be about a content basis entry, not condition 2, so it is not cited as
    owner text here.
  - **Alternative `needs_equivalence_on_unchanged`:** an equivalence relating the unchanged revisions is still
    required. A `MIGRATE` carrier's review records one anyway (§13.3), so the choice binds only an unchanged `AUTHOR`
    carrier. It is a Manual question if chosen, or if the proposed exemption is to bind as D3 text (W3).

**The direction.** Under the proposed reading the equivalence states that representation changed from the
pre-cutover revision to the native one (§4.4: a judgment's `r_from` and `r_to` keep their recorded direction).
`an_equivalence_states_its_recorded_direction` is `proposed`.

**Model.** Eight cases (at `58c27957`): six `proposed`, computing `per_part`, `covering_classes`,
`needs_equivalence_on_unchanged` and `authoring_route` without refuting them, and two `settled`. Revision 0 refuted
`strict_class` and modelled `whole_subject` as "any one changed part has a path", which the check found to be a
strawman. Both are withdrawn: the literal reading is now the proposal, and the composite alternative is computed as
stated.

**Proposed register row.** §19 row, condition 2 (S-27): **ACCEPT as read**, giving the proposed answers to (a)-(d)
with C57's alternatives recorded. Evidence: S-27's eight cases.

**Still failing closed meanwhile:** no cutover integrates (S-26's refusal), so condition 2 is never read.

### S-28. Template 5 and SERIOUS CHALLENGE SC-L9f-1 (survey C's SC-C9-1; plan §4.2's L2e reading; S-10 item 5; SD-146)

**SC-L9f-1, confirmed.** An integration admits a route-1 memory uncertainty that no judgment accepted, when the
reader's cause drifts between `REVIEW(X)` and the integration.
- **The probe** (the same-family check's `probe_f_s28a.py`, on a fixture ledger through the real Admission and
  Publisher, using `l7e.Seventeen`'s route-one flow). The check's reviewer ran it. The author, the coordinating Claude
  session, reran it and reproduced its output. The drafter of this batch did not rerun it:
  1. A result states `(o, NO_ACCEPTED_PUBLICATION)`.
  2. A passing `REVIEW(X)` carrying exactly that is admitted.
  3. A human publishes the PEM subject. The reader stays `UNREADABLE`, now with cause `UNPARSEABLE`.
  4. The integration is `ACCEPT` with no reason, and the integrated result states `(o, UNPARSEABLE)`.
- **The control** (no drift) integrates with matching causes. A drift to `ABSENT` leaves no uncertainty.
- **The mechanism is the built code at `1b4f00de`:**
  - template 5 checks a passing `REVIEW(X)` against `X`'s current result in the frame at the review's head
    (`legality.py:437-447`);
  - once integrated, the result is evaluated at the head its integration merged onto (`conformance.py:839-849`);
  - `review_codes` checks discharge and judged content only (`engine.py:2382-2407`).
- **Why it is against owner text.** Manual §16.11 (g) says "The reader state that counts is the one in the state
  the result is evaluated in", "The work's permissive effects all pass through that judgment", and "No permissive
  effect of a result that states an uncertainty therefore exists before the uncertainty is accepted". An acceptance
  binds one uncertainty, and route 2's is "the same uncertainty, the same reader-state cause".
- **Why the accepted authority, not D4.** The code realizes R28 and R29 faithfully. No accepted text asks the
  integration to re-read the uncertainty. The accepted L2e reading sends the residue to an item-level review
  ("unless a passing review of that transformation records the same `memory_uncertainty`"). That route does not exist
  for an item that owes no item-level review, as in the probe's single unpartitioned item. It is refused for every
  item today (C9-G1).
- **Earliest owner:** the G2 register's S-10 row (template 5) and plan §4.2's L2e reading, at Stage S, with the
  decision C58. Not the Manual.
- **Claim limit:** shadow and fixture only (F1 stays closed). One drift path is confirmed (a publication between
  review and integration). Other paths, such as an absorbed memory edit or a rebase, are not examined. It qualifies
  the mechanics only (DS-001).

**S-28's own question, answered.** Can two uncertainties be outstanding at one item-level review? On the built rules,
yes. The same drift in two parts of a partitioned item leaves one uncertainty per part
(`two_drifted_parts_leave_two_uncertainties_on_the_built_rules`; `at_most_one_fails_on_the_built_rules`, over every
history of up to two parts with one enactment each). SC-C9-1's hypothesis `review_guarantees` is refuted. The
two-part case is unreachable at runtime today, because item-level reviews are gated (C9-G1).

**Settled readings, whichever option is chosen** (they correct the L2e reading's literal "each enactment", for the
stakeholder's review with C58):
- **Only judged work is carried.** The review carries an uncertainty "where an independent review judges the
  result's work" (Manual §16.11 (g)(1)), and the item-level target names each part's latest integration (catalogue
  §3.4 type 3; `items.py:1020-1035`). An unintegrated iteration's uncertainty is therefore not carried, though the
  brief carries it today (`briefing.py:456-459`). `as_built` is refuted. An earlier integration of the same part is
  not carried either.
- **The current result is read.** Each enactment is read on its current result (R46, and template 5's
  `current_result`), not its first (`briefing.py:458` reads `e.result`). `first_result` is refuted. Re-attestation
  itself is S-17's, proposed and not checked.

**The options (C58).**
- **Option A, recommended: re-read the uncertainty at integration.** The integration re-reads the result's route-1
  uncertainty in the integrating state against the passing reviews it relies on. While none records it, the
  integration is refused as a non-merit wait, so `X` stays pending until a review records the current cause.
  - **The precedent** is A11's offer re-read at integration (Manual §8.3 step 7: "The items are read again in the
    state against which an integration of the candidate is validated ... an integration is refused while a passing
    judgment it relies on would be refused there").
  - **When no current uncertainty is stated,** the integration proceeds. SD-225's predicate is then true
    (`workflow.py` `review_records_uncertainty`), as the probe's drift-to-`ABSENT` control integrated
    (`option_a_integrates_when_no_current_uncertainty_is_stated`).
  - **What it closes:** SC-L9f-1 for items and principal candidates on route 1. With the judged-work reading, the
    item-level carried set is empty, so template 5 on an item-level review requires the member to be absent. A carried
    set of two or more cannot be reached; one that occurred would be refused, fail closed, as a defect.
  - **Its cases are proposed dispositions, not settled:** `option_a_refuses_the_drifted_integration_as_a_wait`,
    `option_a_integrates_once_a_review_records_the_current_cause`, and `option_a_leaves_nothing_carried`. The last is
    a tautology of the proposed rule (its integration and its carry read the same records), not independent evidence.
  - **The re-review route: SD-225's.** `REVIEW(X)` is answered once and never dispatched again (Manual §10.3, R9;
    integration design I4), so it is not reopened. Instead:
    - a passing review of `X` that does not record `X`'s current route-1 uncertainty neither discharges `REVIEW(X)`
      nor stays current;
    - the integration is refused `OBLIGATION_PREDICATE_UNMET`, which is non-merit, so `X` stays pending;
    - `REVALIDATE(review)` is derived, held by a reviewer, and its answer is the re-review, which template 5 makes
      record the current cause.

    That is the item branch.
  - **The principal branch.** A principal's `CONTRACT` candidate has no `REVALIDATE(review)` (§10.3). So such a review
    is lost, and once every passing review of `X` is lost, `X` ends "4 review lost" and `CONTRACT` is ready again.
  - **Both branches** are SD-225's built interim (record item 139; the l9b repair's item 5, revision 3), and option
    A's row adopts them as the register's reading
    (`the_interim_holds_an_items_candidate_and_ends_a_principals`, `proposed`).
  - **Exclusions:** route 2, where a standing human acceptance cites the cause, and C7's route-2-with-a-candidate are
    unchanged and outside these models. Nothing here qualifies them.
  - **Bounds of the model:** S-28's model represents an item's candidate and the two branches' outcomes as states
    only. Its `rereview=True` flag and `interim_lifecycle` prove no derivation, dispatch, issuability or recovery.
    Those are the l9b tests' (`UncertaintyDrift`, `ContractUncertaintyDrift`), through the real Admission.
  - **It re-decides plan §4.2's accepted L2e design,** which carried such residue to the item-level review.
- **Option B: a list member, only together with A's closure.** A, plus `memory_uncertainty` as a list `[{obligation,
  cause}, ...]` on item-level reviews. That is an in-place schema-1 change on SD-146's precedent, for a stakeholder
  who wants the item-level review to keep carrying several (L2e's literal "each enactment"). Under the settled
  judged-work reading it carries nothing more than A does. B alone is not offered: it leaves SC-L9f-1 open wherever
  no item-level review is owed.
- **Not offered: survey C's interim,** refusing a passing item-level review when several are owed. It leaves a ready
  obligation no answer can pass (a defect, Manual §10.3), and it does not touch SC-L9f-1.

**Proposed register row.** The S-10 row's template 5 and plan §4.2's L2e reading (S-28, SC-L9f-1): **REPLACE**,
adding:
- an integration-time re-read of the route-1 uncertainty against the relied-on passing reviews. A passing review not
  recording `X`'s current uncertainty neither discharges `REVIEW(X)` nor stays current. The integration is refused
  `OBLIGATION_PREDICATE_UNMET` (non-merit). For an item's candidate, `REVALIDATE(review)` is derived, its re-review
  recording the current cause. For a principal's `CONTRACT` candidate, `X` ends "4 review lost" once every passing
  review is lost, and `CONTRACT` is ready again. With no current uncertainty stated, nothing changes. Route 2 and C7
  are unchanged. This is SD-225's interim mechanism, both branches, adopted;
- the item-level carry over judged work on current results;
- template 5 on an item-level review requiring the member absent.

Option B adds the list member. Evidence: S-28's 13 cases (seven `proposed`).

**In force meanwhile: SD-225's fail-closed interim** (record item 139, built with L9b, integrated at `65e8d629`).
- **What it does:** the drifted integration is refused as a non-merit wait. Then an item's candidate waits with
  `REVALIDATE(review)`, and a principal's `CONTRACT` candidate ends "4 review lost". It is disclosed at L10.
- **Its restoring review's brief** carries `X`'s current uncertainty as a required review item (L9b revision 4,
  closing the review's B3; `briefing.py`'s `memory_uncertainties`).
- **SC-L9f-1, resolved at the register:** C58 was answered by SD-227 (option A adopts the interim's mechanism). G2
  workplan revision 10's S-28 row is that change, bound at `5bd71a21`. L9c aligns the item-level brief (F-S28b).
- **Still refused:** an item-level review, by `gated` on every system (C9-G1). F1 keeps every real ledger out of
  reach.

### Readings without a Stage S item (§4.11), each checked with the part that consumes it

- **B9-G5, the reconstruction minimum (Manual §0.6, §19.5 (1); R156).**
  - A `[domains.<D>]` key, `reconstruction_minimum` (the name confirmed by SD-228).
  - Its value is one status token: `OPAQUE`, `PARTIAL` or `RECONSTRUCTED`.
  - Absent, it means §0.6's default: `RECONSTRUCTED` for D1-D3, `PARTIAL` for D4.
  - A wrong type, an unknown token or a list raises `ValueError` in `Policy.parse`, as R156's keys do.
  - §0.6 makes policy the owner of a change, and the default is a default, not a floor. So any of the three tokens is
    allowed. §0.6's contrast supports this: its secret-detection row says "policy, never lower than the system
    list", and the reconstruction-minimum row has no such limit.
  - For a unit's cutover the key is read for `T`'s domain (A11 §19.5 item 1).
  - It is a policy-schema widening, so C53 (b) asks for it.
- **B9-G6, who records the cutover decision (catalogue §19.5; R156; SD-194).**
  - The subject's domain `cutover_holders`; for a unit's cutover, `T`'s domain.
  - With no designation the record is refused, as SD-194 refuses a release with none. "The actor policy designates"
    then designates nobody, and where the Manual has a default it states one (§19.9's `REPOSITORY_IDENTITY`).
  - R156's sentence, "Qualification comes from the separate acceptance-eligibility branch, and L9's cutover consumer
    reads that", is read as being about condition 1's status counting, not the decision record's author.
    `acceptance_branch` is refuted. A plan note should say so.
  - The rollback's designation is C56.
- **B9-G11, the merit class.**
  - **`ENACTMENT_CUTOVER`** is a non-merit wait at integration, like `ENACTMENT_MISSING`. Conditions 1-6 are records
    outside the candidate that a later record can supply (F35: merit codes judge the candidate itself).
    `on_merits` is refuted.
  - **61cd09b N6 (b)** does not say otherwise. Its Phase G row reads "no retry within the enactment is asserted,
    since no owner text states one", meaning its test asserts nothing about a retry, either way.
  - **Disclosed:** a condition that cannot become true within the enactment, such as a standing `NOT_EQUIVALENT` on a
    changed unit, leaves the candidate waiting on that judgment's ordinary disposition routes (§5.10), not ended.
  - **`ENACTMENT_ROLLBACK`.** Under S-25's shared form, A11 #10's two rollback refusals (no baseline; to `UNGOVERNED`)
    arise at the record's own admission, as a lifecycle `EntryInvalid` reason with no merit class. At integration, a
    move out of `NATIVE` with no record at all stays `STRUCT_MODE_MIXED`. L9a's index maps
    `cases_a11_model.py`'s `move_out_of_native_is_a_rollback_to_legacy_only` accordingly (R198's pattern). If 7b-iii
    finds an integration-time case, it is non-merit.
- **B9-G19, the reason tokens' placement, deferred.** Survey B's L9-0 listed the placement of `ENACTMENT_CUTOVER`
  and `ENACTMENT_ROLLBACK` (integration `REASONS` or lifecycle `EntryInvalid`) among the forms L9-0 settles. §4.11
  assigns it to 7b-i and 7b-iii ("B9-G19 (its `ENACTMENT_CUTOVER`)", "(its `ENACTMENT_ROLLBACK`)"), so this batch
  records only the reading above and defers the placement there, on R198's pattern.
- **B9-G22, "promotion first" (catalogue §19.5 (4)).** It means an earlier admitted promotion, as the catalogue says
  "the subject promoted first". The cutover record names an effective subject at the held head (GR29's pattern), the
  carrier's item names `s`, and the source-mode comparison reads `s`'s admitted mode. None of these exists for a
  subject that the same carrier promotes. Each is "one admission" (§19.5). The promoted subject inherits `LEGACY(p)`
  (SD-191) and needs the release (L8i).
- **7b-iii, "stop Admission for the affected scope" (Manual §19.7).** Read as the mode change itself. In `LEGACY(p)`,
  SSDS "records and derives but never adjudicates" (§19.1), so Admission's governing authority over the scope ends
  with the rollback's admission. That is B2's "never dual authority". Ordinary SSDS integrations over `LEGACY(p)`
  subjects continue, as they do in shadow mode. The `NATIVE` tenure's frame acceptances count for nothing once tenure
  ends (§19.7, lock 2). No further refusal is needed, so no Manual question.

### Routed findings

- **SC-L9f-1 (formerly F-S28a), accepted design (the S-10 row's template 5 and the L2e reading):** an integration
  admits an uncertainty no judgment accepted when the cause drifts (S-28). It is confirmed by the check's probe through
  the real Admission. C58; option A closes it.
- **F-S28b, D4 (`derivation/briefing.py:456-459`):** the item-level brief lists unintegrated enactments and reads each
  enactment's first result. It has no live effect while item-level reviews are refused (C9-G1). It is aligned at L9c
  with whichever template 5 C58 chooses.
- **Plan notes:** R156's absent-`cutover_holders` sentence (B9-G6); L9e's "before 7a, since suspended tasks are open
  tasks for the quiescence list" (S-25 (b)); L9a's index mapping of A11 #10 (B9-G11); B9-G19's deferral to 7b-i and
  7b-iii.
- **SERIOUS CHALLENGE SC-L9T1-1 (T1)** goes to the later Manual amendment batch under SD-226, with T2 (conditional)
  and W1-W3 (the batch head).

## Batch 11: `REVIEW(X)` answered by a review that cannot discharge it (S-30), proposed 2026-11-22, revision 5

**Decided 2026-11-22** (stakeholder record item 143): every recommendation was taken.
- **SD-241 (C65):** B.
- **SD-242 (C66 (a)):** B-i.
- **SD-243 (C66 (b)):** `REREVIEW` after the later Manual §10.2 amendment, the adverse leg a disclosed fail-closed
  strand meanwhile.
- **SD-244 (C67):** C alone.
- **SD-245 (C68):** the Dispatcher preference.
- **SD-246 (C69):** L9c does not wait.
- **SD-247:** F-W2's reading, outside this batch.

**Accepted 2026-11-22 as G2 workplan revision 11** on blob `2aed7f93` at `f8c2f819`, after the bounded GPT-family
check (`G2-REV11-CHECK-F8C2F819-CODEX.md`, PASS, notes N1, N2) and a same-family check
(`G2-REV11-CHECK-F8C2F819-CLAUDE.md`, PASS, notes A1-A5) passed. Rows 1, 2 (a) and 3 bind; row 2 (b), `REREVIEW`,
waits for the later Manual §10.2 amendment and a catalogue §10.2 kinds-table row, its members a disclosed
fail-closed strand meanwhile (SD-243). Row 3 is built with SD-247's repair (F-W2).

**The cases at that acceptance** (revision 11's rule, with the checks' N1 and A1). The 24 `proposed` cases whose
expected value is a chosen branch were relabelled `settled`; Codex's check found all 24 hold under the binding
interim design too, and a new `settled` case (`every_relabelled_case_holds_under_the_binding_interim`) checks that
for every `settled` case. Twelve keep `proposed`:
- the four whose value is row 2 (b)'s `REREVIEW`, until the Manual amendment: P8, the part-naming and human adverse
  members, and `c66b_table`;
- seven diagnostics that also pin unselected alternatives: `c65_table`, `c66a_table`, `c67_table`, `c68_table`,
  `unclosed_members_table`, `d_replays_its_end_condition_not_a_revocation_flag` and
  `the_named_components_compute_the_minimum_on_w`;
- the post-amendment aggregate, `the_recommended_design_strands_no_member_and_no_component_closes_them`, relabelled
  from `settled` to `proposed`, since it computes the design with `REREVIEW`.

A `settled` companion, `the_binding_interim_design_strands_exactly_the_disclosed_adverse_members`, pins the
interim's three disclosed strands: P8, P8_part and human_il_adverse. Final counts: 56 cases, 44 `settled`, 12
`proposed`, 35 refuted readings, all reproduced. The text below is unchanged except its status line.

<a id="batch-11-review-x-answered-by-a-review-that-cannot-discharge-it-s-30-proposed-2026-11-22"></a>

**Status: proposed 2026-11-22; revision 0 (`54ae4564`) checked same-family NO-PASS (B1-B4, N1-N8); revision 1
(`e75bc2dc`) repaired them, and its bounded recheck closed all twelve and found RB1 (notes RN1-RN4); revision 2
(`3b037d57`) repaired RB1, and its bounded recheck closed it and found RB2 (note RN5); revision 3 (`6b29a3b0`) stated
RB2's trade-off instead of adding a mechanism (the stakeholder's standing rule: step back rather than keep patching),
and its bounded same-family recheck passed it, with wording notes RN6 and RN7 applied at `2a7b6087`; Codex's
GPT-family review of `2a7b6087` is NO-PASS (B1-B4, N1-N3, no new SERIOUS CHALLENGE); revision 4 (`f427d6a7`) repaired
them, its bounded same-family recheck passed (notes RN8, RN9), and Codex's bounded recheck is NO-PASS on one model
blocker (R1; notes N4, N5); this revision 5 repaired R1, N4, N5, RN8 and RN9, and both families' bounded rechecks
passed it at `0d5d7d93` (records at `7771d483`); decided by record item 143 and accepted as G2 workplan revision 11
(above).** Governing SSDP 7.2.1.
- **Who drafted it:** Claude (Anthropic family), as D3 under `source/roles/software-design/SKILL.md`, for SD-237's
  Stage S item (stakeholder record item 142). It is AI-asserted design evidence, not stakeholder acceptance, and it
  changes no accepted text and no code.
- **Input:** the same-family survey `STAGE-S-REVIEW-X-SURVEY-B4CF6171-CLAUDE.md` (blob `fec1792a`), read in full and
  re-verified here against the owner text it cites. Where the text does not support it, this batch corrects it
  ("Corrections to the survey", below). Since the survey, plan revision 195 (`b81769b0`) repaired NF-1 and NF-2.
- **Re-observed at `b81769b0`:** the survey's three probes and one drafting probe (`probe_sx4.py`: the item-level
  coverless twin, and P7 with the minimum), all through signed Admission on scratch ledgers, no real ledger, no
  network. The probes and their output (`draft/probe-run-b81769b0.txt`) are in the untracked
  `scratch-l9-2026-11-20/stage-s-review-x/`. Every survey row reproduced except where NF-1's or NF-2's repair changed
  it (P7, the twin; below).
- **Revision 0's check:** an independent same-family reviewer found no new SERIOUS CHALLENGE (SC-SX-1 and SC-SX-2
  hold, owners correctly named) and four blockers in the batch's own designs, rows and questions. Its record is the
  untracked `scratch-l9-2026-11-20/stage-s-review-x/check-54ae4564.md`, its probes and mutants in
  `check-54ae4564-work/`. Revision 1's and revision 2's bounded rechecks are `recheck-e75bc2dc.md` and
  `recheck-3b037d57.md` beside it; the four same-family records are committed as
  `STAGE-S-BATCH-11-*-CLAUDE.md`, and Codex's review is the untracked `CODEX-BATCH-11.md` beside them. The
  dispositions are in
  §Checks, batch 11.
- **NF-1's and NF-2's repair has passed both families' bounded checks** since revision 0: the same-family check
  `L9C-BUILD-CHECK-B81769B0-CLAUDE.md` (blob `c97ad7cb`) and Codex's recheck `L9C-BUILD-RECHECK-B81769B0-CODEX.md`
  (`05224db9`), both PASS, recorded as gate-lift plan revision 196 (`8ad1ba73` on `claude/l9c-build`, plan blob
  `4b53285d`; "L9c ready for integration on the stakeholder's yes; not integrated"). This branch is not merged with
  it and cites it only.
- **When rows bind:** only after the stakeholder answers C65-C69, the rows are applied as G2 workplan revision 11,
  and a bounded GPT-family check of that application passes. Every recommended branch binds that way except one:
  C66 (b), B-ii's `REREVIEW` for a lost adverse item-level answer, is a new system obligation kind (Manual §10.2), so
  its part of row 2 binds only after a Manual §10.2 amendment is accepted in the later Manual amendment batch; until
  then that leg stays a disclosed fail-closed strand (revision 3). C68's alternative, an eligibility exclusion
  (Manual §5.10 (f)), and C67's alternatives with A2 (Manual §10.3's answer) would each wait for a Manual amendment
  the same way (revision 4). Until then the family's members stay stopped,
  recorded and disclosed at L10 (SD-237), with the member F-W1's fail-closed repair predictably adds (RN9, below), and
  `test_gate_lift_l9_review_family.py`'s two cells stay `expectedFailure`.
- **S-29** stays reserved for L9e.

**SERIOUS CHALLENGE SC-SX-1 (confirmed against the owner text, widened): the accepted texts disagree on whether a
pending candidate's review that loses currency for a cause other than its basis derives a route, and the reading the
code takes leaves a revoked review with none.**
- **Texts that derive one.** Catalogue §10.3: "A passing answer that later stops being current derives
  `REVALIDATE`, a separate obligation". Catalogue §4.1: "a non-current judgment that a current obligation depends on
  derives `REVALIDATE` (§10.2)". Catalogue §10.2's `REVALIDATE` row: "a judgment acting in the state (§5.2), no
  longer current there, that a current obligation depends on". Catalogue §10.3's no-stranding paragraph lists among
  the restoring routes "`REVALIDATE` (for an item obligation's review or task result, only of a pending candidate,
  §10.4)": a limit by the holder's state, not by the cause.
- **Texts that narrow it.** The same `REVALIDATE` row: "for an item obligation's review or task result, only where
  §10.4's routes give it". §10.4's pending-candidate routes give a review's only for "a clean rebase that makes the
  candidate's task result or review non-current". Catalogue §11.5 (3): "review is re-requested only where the
  review's basis no longer holds, by the routes §10.4 gives a pending candidate". I4 widens §10.4 to "a context move
  that stales only the review" and says it realizes §11.5 (3)'s basis wording; it is silent on revocation.
- **The defect the narrow reading leaves.** A revoked review is acting (§5.2), its base is `F` (§5.3, §5.5), and
  `REVIEW(X)` depends on it, so under the narrow reading P1, P2 and P5 below hold "a non-current judgment that a
  current obligation depends on with neither a ready nor a waiting route" (catalogue §10.3; Manual §10.3: "with no
  ready or waiting route"), a defect by the owner's own words.
- **The code takes the narrow reading:** `_review_revalidations` (`workflow.py:1307-1338` at `b81769b0`) reads
  `judgment_lost` and the SD-227 uncertainty only.
- **Earliest owner:** catalogue §10.4, "the one owner of an item obligation's route", with the `REVALIDATE` row's
  clause and §11.5 (3)'s "where the review's basis no longer holds" that point to it. I4 realizes them and is the
  owner SD-237 names for the item. Manual §10.4 and §11.5 (3) need no change if they are read as summaries ("by the
  routes §10.4 gives a pending candidate").

**SERIOUS CHALLENGE SC-SX-2 (confirmed, narrowed for the passing half): after integration, a partitioned item's
item-level review that loses currency has two simultaneously applicable readings, and an adverse item-level answer
whose objection ends has no route in any accepted text.**
- **The passing half is an ambiguity, not a silence** (the survey said "no route in any accepted text"). The
  general `REVALIDATE` rule above applies literally unless the item-level review is "an item obligation's review"
  under the row's restriction. An item obligation is an implementer's or investigator's (§10.4: "For an item
  obligation `o` (implementer or investigator)"), and the item-level review judges the item revision's integrated
  result (§13.7, target type 3), so the literal restriction may not reach it. SD-40's "no `REVALIDATE` ... for an
  integrated enactment's review" names an enactment's review, which this is not. §10.4's closing paragraph ("A
  judgment obligation keyed on a past event (... a partitioned item's item-level review) is derived only while what it
  judged can still be current ..., so none waits on a revalidation that no admissible answer can satisfy")
  presupposes such an obligation can wait on a revalidation. The opposite reading treats the item-level review as
  the item's review under the restriction, and §13.7 then gives it only "waits on a part's re-dispatch" and "derived
  anew when a part integrates again". The code takes the second reading.
- **The adverse half has no route.** Catalogue §10.3's adverse closure names "a new candidate or revision (a new
  target, hence a new obligation), the adverse judgment's own author's reassessment, or the owner's adjudication"
  (Manual §10.3: "a new target, the adverse judgment's author's reassessment or the owner's adjudication"). Once an
  upheld challenge has revoked the adverse answer, the target is unchanged and nothing derives either of the other two.
  `REVALIDATE` is for a passing judgment. Route 4's `COORDINATE(plan)` reads a standing adverse review, so it ends with
  the objection (P8).
- **Earliest owner:** catalogue §13.7 with §10.4's composite route, the register's REPLACE row "§10.4 route 4 for an
  item-level review naming no part; §13.7 partition" (RR-6).

**Decision boundary.**
- **Decided by owner text, not asked:** invariants (i)-(v) below, the controls, and the principal path's close of
  revocation (O1's "4 review lost").
- **Put to the stakeholder,** each with its alternatives computed, never refuted: C65 (SC-SX-1), C66 (SC-SX-2), C67
  (F1 and its item-level twin), C68 (the judge after revocation) and C69 (L9c's integration).
- **Not offered, refuted by owner text:** A1 and A3 (they make "answered" depend on state, against §10.3 and I4), E
  (re-dispatching `REVIEW(X)` after a loss, which is A3 by another route), and revision 0's B-ii (a re-keyed
  `REVIEW` that a human's lost answer answers at once, against §10.3's no-strand rule). Each partial design alone (A2,
  B, C or D) strands some member, so none is offered alone; the one-predicate proposal alone does not close the family,
  as Codex's B1 said.
- **One recommended branch is a Manual question; the rest are register REPLACE rows** on catalogue text the register
  already governs (corrected in revision 3; revision 2 recommended existing kinds only, and revision 1 wrongly called
  `REREVIEW` a register row):
  - **C66 (b), recommended:** B-ii's `REREVIEW` for a lost adverse item-level answer is a new system obligation kind.
    Manual §10.2 [D3 decision] enumerates "The system kinds and their holders", and its last addition, `REQUALIFY`,
    needed amendment A10 (SD-63); catalogue §10.2 enumerates "The system ruleset's obligation kinds" too. It goes to
    the later Manual amendment batch with W-SX1; the interim until then is a disclosed fail-closed strand.
  - **C68's alternative,** an eligibility exclusion, would amend Manual §5.10 (f)'s eligible judge (SD-51) (the
    check's B4).
  - **C67's alternatives with A2** (C + A2, A2 alone) would amend Manual §10.3's answer definition, "the first
    judgment acting there of its kind on its exact target that is bound to it or recorded on its target by an
    authenticated human", by adding an exclusion of a coverless pass. Coverage read at admission keeps A2 monotone
    within its own rule; it does not make that rule the existing one (Codex's B2; revision 1 to 3 offered A2 as a
    register-only alternative). The same boundary makes the literal A1 and A3 unavailable under unchanged §10.3.
- **One Manual wording point, not a precondition (W-SX1, the check's N2):** Manual §10.3's "a passing answer
  discharges it (§10.4)" is false read as universal (below). This batch reads it as the catalogue's "A passing answer
  discharges it per §10.4", a pointer to §10.4's predicate, which keeps the Manual unchanged; the wording goes to the
  later Manual amendment batch beside SC-L9T1-1, T2 and W1-W3.

- **Outside this batch, routed (revision 4): F-W1.** Codex's review found that `covers_outputs` checks only
  `frame.changed`, so a review missing `W`'s retained units on an empty or partial re-dispatch discharges and
  integrates (design C, below). It is a pre-existing D4 defect against coherent owner text (the register's §4.3 row;
  Manual §5.10 (b)), a wrong discharge rather than a strand, so it is not a member of SD-237's family and no
  SERIOUS CHALLENGE; it is repaired separately as its own bounded D4 repair. This batch only states C's minimum on
  `W` so that C does not inherit it.

### Corrections to the survey

1. **SC-SX-1 rests on four texts, not two** (above). The survey omitted catalogue §10.3's no-stranding parenthesis
   ("only of a pending candidate"), which supports option B, and catalogue §11.5 (3)'s "only where the review's basis
   no longer holds", which supports the narrow reading and which option B must replace. It also quoted the Manual's
   §11.5 (3), which lacks the basis words, as I4's source; I4 cites the catalogue's.
2. **SC-SX-2's passing half is an ambiguity** between two current readings, not a silence (above). B-i (C66 (a),
   recommended since revision 2) is therefore a reading of present text, not a stretch of it; the adverse half is
   still unrouted, and C66 (b) gives it a route only through a Manual amendment.
3. **NF-1 is repaired, fail-closed** (`b81769b0`): `covers_judged_content` is now required by `_qualifies` and by the
   item predicate's review term. The minimum it enforces is the register's §4.3 row (SD-46's REPLACE: "a `content`
   entry on every unit of `W`"), which governs, not the catalogue §4.3 row's "output `content` on every unit the parts'
   latest integrated enactments changed" that the survey quoted. The repair creates the **item-level coverless twin of
   F1**: re-observed, a coverless item-level `PASS` is admitted (`ACCEPT`), answers, discharges nothing, and a fresh
   covering `PASS` on a fresh envelope is refused `OBLIGATION_ANSWERED`. It joins the family as a member.
4. **P7's row is stale.** Its premise (an empty basis discharging the item) no longer holds. Re-observed with the
   minimum, the covering item-level `PASS` discharges, its revocation strands, and NF-2's repair closed the
   fixture-envelope exit the survey recorded (a second bound `PASS` is now refused `OBLIGATION_ANSWERED`). The strand
   is unchanged; the escape is gone.
5. **A2 must reach item-level targets too,** or the twin stays open under A2 alone. (Revision 0 also called A2's
   coverage admission-fixed. It is so for `covers_judged_content`, which reads the target's own `at`, but not for
   `covers_outputs`, which reads the current head's frame; revision 1 states the coverage state, invariant (v).)
6. **B change 1's "the short-circuit's 'another current' must also exclude `REVOKED`" is implied,** not separate: the
   short-circuit counts only reviews outside the lost set, and B widens that set to `REVOKED`. The scratch mutant
   that adds the separate clause back (`separate_revoked_clause`) survives for that reason.
7. **Survey question 4** (wait for C, or integrate L9c with NF-1 open) is superseded by the repair and is restated as
   C69.

### S-30. The family: members, invariants, designs (SD-237; Manual §4.2, §5.3, §5.10, §10.3, §10.4, §13.7; catalogue §4.1, §4.3, §10.2-§10.4, §11.5 (3), §13.7; I1, I4; register SD-227 row)

**What "answer", "discharge" and "current" mean (verified; survey §1).**
- **Answer** (Manual and catalogue §10.3, R9): the first judgment acting there of its kind on its exact target, bound
  to the obligation or recorded on its target by an authenticated human; a non-independent passing judgment does not
  answer an obligation that requires independence. Nothing makes an answer depend on currency, status, coverage or
  uncertainty, and "answered" is monotone: "never dispatched again" (§10.3); "`REVIEW(X)` itself is answered once" (I4).
  The only exception is a task that ended with no admitted judgment. `Workflow.answer` and `_answers` implement this.
- **Discharge** (Manual and catalogue §10.4): some current qualifying passing judgment of its kind on its subject,
  read over all judgments, not the answer; `REFUSED` for an answered obligation under a standing adverse judgment;
  not latched (SD-36).
- **Current** (§5.5): base `F` for a `REVOKED` or `BLOCKED` record, a failed basis entry, a vetoed or non-independent
  one; `P` when `PROVISIONAL`. Coverage is not a currency term: it is the kind's mechanical minimum (Manual §4.2:
  "An actor can add to the mechanical minimum, never remove from it"; catalogue §4.3; the register's §4.3 row).
- **The family's root:** "a passing answer discharges it (§10.4)" (Manual §10.3) is false as a universal statement.
  A passing answer can be non-covering (F1, the twin), stale, revoked or blocked, or lack the current uncertainty
  (SD-227). Of these, only staleness and the uncertainty drift have a stated route today; `BLOCKED` and `PROVISIONAL`
  are waits by design. Read as the catalogue's "per §10.4" (W-SX1, above), the sentence is a pointer, and the batch
  relies on no stronger reading.

**The member table (observed at `b81769b0` unless marked).** Every history uses signed Admission on scratch ledgers.
"Revoke" is a human's blocking `CHALLENGE` then an attested human `ADJUDICATION UPHELD`.

| # | Holder and history | At `b81769b0` | Strands? | Recommended route, completed |
|---|---|---|---|---|
| P1 | item; a covering `PASS` revoked (B1 alone) | answered, `OPEN`, no `REVALIDATE`, no end | yes | `REVALIDATE(r)`, a different judge's re-review, `DISCHARGED` |
| P2 | item; `R1` stale, `R2` bound to `REVALIDATE(R1)` revoked | answer `R1`; no `REVALIDATE` (the short-circuit counts `R2`) | yes | `REVALIDATE(R1)`, `REVALIDATE(R2)`; the first qualifying re-review ends the other; `DISCHARGED` |
| P3 | item; independent `PASS`, basis misses `X`'s outputs (F1) | admitted, answers, `qualifies` False; a covering one refused `OBLIGATION_ANSWERED` | yes | refused at admission (C); `REVIEW(X)` stays `READY`; `DISCHARGED` |
| P4 | principal `CONTRACT` candidate; as P3 | `CONTRACT` `WAITING`, no end (O1 needs a lost review) | yes | as P3 |
| P5 | part's pending candidate; covering `PASS` revoked | as P1 | yes | as P1 |
| P6 | part; as P3 | as P3 | yes | as P3 |
| P7 | item level; covering `PASS` revoked (re-observed with the minimum) | answered, `OPEN`, item `OPEN`, parts `DISCHARGED`; a second bound `PASS` refused `OBLIGATION_ANSWERED` | yes | `REVALIDATE(lost)` (B-i), `DISCHARGED` |
| P8 | item level; `NO_PASS` naming no part, revoked | `COORDINATE` gone with the objection; answered, `OPEN` | yes | `REREVIEW` after the Manual amendment (C66 (b)), `DISCHARGED`; until then a fail-closed strand |
| — | item level; a human's **unbound** covering `PASS` revoked (the check's B1; its probe `probe_check_human_il.py`) | answers and discharges; revoked, still the answer: `OPEN`, item `OPEN`, no `REVALIDATE`, no `COORDINATE` | yes | `REVALIDATE(lost)` held by a human (B-i), `DISCHARGED`; revision 0's re-keyed `REVIEW` strands (the human record answers it) |
| — | item level; a human's unbound `NO_PASS` naming no part, revoked (inferred, not probed) | as the passing one | yes (inferred) | as P8 |
| — | item level; a human's covering `PASS` R1 superseded by the same human's R2, then R2 revoked (Codex's N1, probed by Codex at `b81769b0`) | answer R1 (`CLEAR`, superseded, currency F); R2 `REVOKED`; `OPEN`; no `REVALIDATE`, no `COORDINATE` | yes | `REVALIDATE(R2)`, the unsuperseded lost successor (B-i), `DISCHARGED` |
| — | item level; as the row above, with R1 also challenged (`BLOCKED`) before R2 is revoked (Codex's recheck R1, its input reached through signed Admission at `b81769b0`) | answer R1 (superseded, `BLOCKED`, currency F); R2 `REVOKED`; `OPEN`; nothing derived for `REVIEW` | yes | `REVALIDATE(R2)` (B-i), `DISCHARGED`; R1's `ADJUDICATE(c)` stays its own obligation |
| — | an item's or a part's pending candidate; R1 superseded by its author's R2 (`CLEAR` or `BLOCKED`), then R2 revoked (the same-family recheck's RN8; inferred from `_review_revalidations`, which excludes superseded reviews, not probed) | answered by R1, `OPEN`, no `REVALIDATE` (no revocation route) | yes (inferred) | `REVALIDATE(R2)` (B), `DISCHARGED` |
| — | an item's or a part's pending candidate after F-W1's predictable fail-closed repair: a review missing `W`'s retained units (the same-family recheck's RN9; inferred, not built) | answers `REVIEW(X)` and discharges nothing; a covering re-review is refused `OBLIGATION_ANSWERED` (F1's P3 on retained units, as NF-1's repair created the item-level twin) | yes, once F-W1 is repaired fail-closed (today it discharges wrongly) | refused at admission by C on `W` once built; `REVIEW(X)` stays `READY`, `DISCHARGED` |
| twin | item level; coverless `PASS` (new at `b81769b0`) | admitted, answers, item `OPEN`; a covering one refused `OBLIGATION_ANSWERED` | yes | refused at admission (C), `READY`, `DISCHARGED` |
| — | item; a human's **unbound** non-covering `PASS` (inferred, not probed) | answers by its second clause | yes (inferred) | as P3 |
| — | item level; stale with no part moved (inferred: the reviewer's own recorded read moves) | no route | yes (inferred) | `REVALIDATE(lost)` (B-i) |
| — | item level; revoked `NO_PASS` naming a part (inferred, not built) | the part's predicate holds again; nothing re-derives | yes (inferred) | as P8 |

**Not members** (survey §2, verified): a stale review (I4's `REVALIDATE`); an uncertainty drift (SD-227's row); a
`BLOCKED` or `PROVISIONAL` review (the `ADJUDICATE(c)` wait); a vetoed one (`REFUSED`, end 4 and
`ADJUDICATE_DISAGREEMENT`); a revoked principal review (O1's "4 review lost"); a review revoked after its candidate
integrated (the check's N5, `probe_check_integrated.py`: `REVIEW(X)` is no longer derived, no `REVALIDATE` follows
(SD-40), and the item takes route 6, `re-dispatch`, `READY`). Not examined: supersession of a revoked
review, `LEDGER_LOSS` and `REQUALIFY`, rebase frames, `JOINT_INVARIANT` and `HIGH_CONSEQUENCE` (SD-235), and the
other judgment kinds (`ACCEPT`, `GATE`, `PLAN_ACCEPT`, `SPEC_REVIEW`), of which only `_revalidations`' handling of a
revoked `ACCEPT`/`GATE`/`PLAN_ACCEPT` was read.

**Invariants every design keeps (each with its control, all `settled`).**
- (i) An adverse answer closes the obligation and stays `REFUSED` while it stands: an item's in-scope `NO_PASS` ends
  `X` (I1 end 4) and takes the next iteration; an item-level one naming no part goes to `COORDINATE(plan)` (route 4).
- (ii) `BLOCKED` and `PROVISIONAL` stay waits on `ADJUDICATE(c)`, with no route around a pending challenge (P10, P11);
  `PROVISIONAL` discharges as `DISCHARGED_PROVISIONAL` only "inside an override's scope or where policy permits
  provisional continuation for its kind" (Manual §10.4; catalogue §10.5; not probed, and the model has the override
  leg only). **A wait, not a loss, only where the open challenge is the review's sole defect** (revision 4, Codex's
  B4): an otherwise-qualifying review (passing, independent, covering W, recording `X`'s current uncertainty, its
  basis and context satisfied) whose only failing term is an open challenge (`BLOCKED`, or `PROVISIONAL` outside the
  override) waits on `ADJUDICATE(c)`, is not lost, and suppresses `REVALIDATE` of its stale siblings while the
  challenge is open (`proposed`). A `BLOCKED` review that also fails another term independently (a moved basis or
  context, I4; the SD-227 uncertainty) is lost for that term and takes its `REVALIDATE` as a `CLEAR` one would, and
  it suppresses nothing (`settled` for SD-227 alone; `proposed` beside a stale sibling). A **superseded** review is
  never otherwise-qualifying: it can never be current again (Manual §5.5), so an open challenge on it is no wait for
  the review obligation and suppresses nothing, while its `ADJUDICATE(c)` stays its own obligation (revision 5,
  Codex's recheck R1).
- (iii) The independence classification stays fixed at admission (§5.10 (f)); a non-independent `PASS` does not answer.
- (iv) I1's latches revive nothing: a revoked in-scope `NO_PASS` after end 4 leaves `X` ended and the item
  re-dispatching (P9).
- (v) "Answered" stays monotone: revocation leaves the same record the answer, and a cause drift keeps the answer and
  derives one route (SD-227's row). Wherever coverage enters (C's refusal, A2's skip, the discharge term), it is read
  in the state the review was admitted in (revision 1, the check's B2): `covers_outputs` reads the current head's
  frame while `X` is unintegrated (`frames.py:315-322`), so a review admitted covering could later read non-covering,
  stop discharging under C (a strand) and, under A2, stop answering (against "answered once"). The row states the D4
  obligation: read coverage there, or show that no admitted head changes `X`'s frame containment while `X` is pending
  without ending `X` (I1 ends 3, 3a, 5).
- **Controls also kept:** P12, a human's unbound covering `PASS`, discharges `REVIEW(X)` but is an exit outside
  derivation, not a §10.3 route; the real-ledger entry policy (`shadow_boundary`) still refuses candidates and
  `TASK_RESULT`s.

**The designs.** Each is computed in `models/review_x_gl.py`. Its real-ledger effect under F1 is none in every case:
`REVIEW` passes `shadow_boundary` by kind, but a transformation or item-level target needs a candidate or an
integration, and every candidate and `TASK_RESULT` is refused at the boundary (`admission/engine.py`,
`_BOUNDARY_KINDS`). That rests on a code reading, not the ledger's contents; SD-234's operator check stays owed.

- **A2: one predicate's admission-time part.** `answer` skips a passing review of a transformation or item-level
  target that lacked its minimum (every unit of W) at its admission. Currency stays discharge's alone. It changes
  Manual §10.3's answer definition, so it is a Manual question (revision 4, Codex's B2; decision boundary above).
  - Closes F1 (P3, P4, P6), the human unbound variant and the twin. It keeps (i)-(v) only with coverage read at
    admission (invariant (v)): `covers_judged_content` already reads the target's own `at`, but `covers_outputs`
    reads the current head's frame, so a head that alters I2's containment would flip A2's answer.
  - Its cost (the check's N6): a second rule beside C, carrying the same monotonicity obligation, for records admitted
    before C, of which none exists (C67).
  - Leaves B1 (P1, P2, P5) and the item level (P7, P8) stranded.
  - Must be scoped to those targets: applied to `ACCEPT` or a subject-triple `REVIEW` (boundary kinds on the real
    ledger) it would change Admission's `OBLIGATION_ANSWERED` and `HUMAN_ATTENTION`'s `_open`.
  - Tests owed: after the non-covering review, `REVIEW(X)` reads `READY` with an eligible reviewer; the real
    Dispatcher issues it (`would_issue`, not a fixture envelope); a covering review bound to it is admitted through
    signed Admission with no `OBLIGATION_ANSWERED`, reads `DISCHARGED`, and the integrating request is `ACCEPT`ed
    (for the principal: the integration, or `CONTRACT` ready again; for the twin: the item `DISCHARGED`).
- **B: keep the answer, add the route after loss.**
  - Change 1: for an item's or a part's pending candidate, the loss predicate becomes `judgment_lost ∨
    ¬review_records_uncertainty ∨ status1 = REVOKED`, over unsuperseded passing reviews, so a superseded review is
    neither revalidated nor counted as another qualifying review (RN8). An open challenge alone
    (`BLOCKED`, `PROVISIONAL`) is not a loss: a review whose only failing term it is waits and suppresses its
    siblings; one that also fails `judgment_lost` or the uncertainty term is lost for that term (invariant (ii)).
    The short-circuit is "another passing, unsuperseded review of `X` that qualifies (independent, covering W,
    recording the current uncertainty) and is not lost"; a `BLOCKED` one that meets it suppresses, one that does not
    suppresses nothing. A later successful
    counter-challenge makes the review current again and its `REVALIDATE` ends ("current again", §10.2): nothing
    latches. The principal path is unchanged (O1). It aligns the review path with `_revalidations`, which already
    derives `REVALIDATE` for a revoked `ACCEPT`/`GATE`/`PLAN_ACCEPT` answer.
  - Change 2, B-i (recommended since revision 2): `REVALIDATE` of a lost passing item-level review (revoked, or stale
    with no part's outputs moved), held by a reviewer (by a human for a human's, as `_revalidations` holds a human's
    `REVALIDATE`). It is §10.2's general trigger, with the row's item restriction read as not reaching an item-level
    review (SC-SX-2's first reading of present text), so it adds no kind. The record revalidated is the live one: the
    answer, or, once the answer is superseded, its unsuperseded lost successor (Codex's N1: a human's item-level
    `PASS` R1 superseded by the same human's R2, then R2 revoked; R1 stays the answer, and revalidating it would end
    at once, since catalogue §10.2 ends a `REVALIDATE` whose target is superseded). Its re-reviewer follows C68: for a
    human's lost review, whose `REVALIDATE` a human holds, the preference means another authenticated human (the
    recheck's RN5). B-i has no leg for a lost adverse answer: no `REVALIDATE` can take one (it is not depended on).
  - **The adverse leg, and why `COORDINATE(plan)` does not serve it** (revision 3, the recheck's RB2). Giving a lost
    adverse item-level answer `COORDINATE(plan)` (revision 2's recommendation) does not complete without redoing the
    item's work. The item-level target is keyed on the item's work key and the parts' latest integrations
    (`items.py:1020-1035`), so "a lost adverse answer answers the item-level `REVIEW`" keeps holding while the item
    and its parts' integrations are unchanged. Through SD-54's chain (the register's §10.2/§15.5 row):
    - an `AMEND` elsewhere waits, then derives the chain's next decision, looping to the recurrence hold;
    - a `DECLINE` is route 4's own open point (the recheck's RN1);
    - an R1 tightening keeps the obligation and the parts' integrations, so, as far as the code shows, the same
      answered target (not probed);
    - only an R2 amendment or a withdrawal (a new obligation) or a `PARTITION` (new parts) completes, each
      re-executing work no one found wrong. That is the cost this batch holds against D ("the candidate, whose review
      and not whose work was found wrong, is discarded").
  - Change 2, B-ii (C66 (b)'s recommendation since revision 3, for the adverse leg only; restated in revision 1, the
    check's B1): after an item-level
    answer is lost (revoked, passing or adverse; or passing and stale with no part's outputs moved),
    `REREVIEW(target, lost)`, shaped as `REVALIDATE`:
    held by a reviewer, it has **no answer kind**, so nothing answers it, and a review bound to it is admissible
    (step 7's answered refusal reads the item-level `REVIEW`, not it). Its re-review discharges the item-level
    `REVIEW` when it qualifies; it ends when that `REVIEW` discharges, when a standing adverse item-level review
    exists (then route 4 or the named parts' routes), or when a part's outputs move (§13.7's wait). Its brief carries
    the challenge and its upholding, or the moved read. It is B-i with the adverse leg given a review route instead of
    the principal. It is a new system obligation kind (above), so it needs a Manual §10.2 amendment and a new row in
    catalogue §10.2's kinds table; and after an adverse re-review it reaches route 4 and the same `DECLINE` point.
  - **Revision 0's B-ii is refuted:** a fresh item-level `REVIEW` re-keyed on the same target and the lost answer is
    an answered judgment obligation, and §10.3's answer rule ("bound to it or recorded on its target by an
    authenticated human") makes a human's lost answer its answer at once, so the strand recurs (the check's probe;
    `Bii0` in the model).
  - Closes P1, P2, P5, and with change 2 the passing item-level members at once and the adverse ones once B-ii's
    amendment is accepted (until then they stay fail-closed strands). Leaves F1 and the twin (nothing is lost), so it
    needs C or A2 beside it. Keeps (i)-(v).
  - Tests owed: P1, P2, P5: `REVALIDATE(<revoked>)` (and `REVALIDATE(R1)` in P2) is derived and `READY` with an
    eligible judge; the Dispatcher issues it; a re-review bound to it is admitted through signed Admission;
    `REVIEW(X)` reads `DISCHARGED`; the integrating request is `ACCEPT`ed, the integration entry being the completing
    route. P7, the stale one and the human passing member: `REVALIDATE(lost)` is `READY` and issued; a re-review bound
    to it is admitted with no `OBLIGATION_ANSWERED`; the item reads `DISCHARGED`; for the human member, another
    authenticated human re-reviews where one is eligible; for the superseded answer's revoked successor (N1), the
    `REVALIDATE` names the successor, not the answer, and its re-review discharges. P8, the part-naming one and the
    human adverse member: in the interim, a test asserts the fail-closed strand (the item `OPEN`, nothing discharged,
    the strand disclosed); after the amendment, `REREVIEW` is `READY` and a fresh review bound to it discharges the item
    (or, for a fresh `NO_PASS`, `REFUSED` then route 4's chain). Each test carries a mutant control restoring today's
    predicate, which must fail.
- **C: enforce the review's minimum at Admission.** A passing `REVIEW` of a transformation or item-level target whose
  basis lacks the minimum is refused, at step 6 or by step 2's existing `BASIS_MINIMUM` reading, with a named code.
  **The minimum is the accepted owner's, not a helper's** (revision 4, Codex's B1): a `content` entry on every unit of
  `W` for the target's type (the register's §4.3 row, SD-46), in the target's state, retained work included (Manual
  §5.10 (b): an empty or partial re-dispatch keeps earlier work in `W`). Which helper computes it is D4's. It is
  read in the admitting state, and every discharge consumer (`_qualifies`, the item predicate's review term) reads
  the same set in the same state (invariant (v)).
  - **F-W1, a pre-existing D4 defect, separate from this batch.** At `b81769b0` `covers_outputs` iterates
    `frame.changed` only, so a review that misses `W`'s retained units passes it on an empty or partial
    re-dispatch. Codex executed it through signed Admission and the scratch publisher: a part's empty re-dispatch,
    a passing review whose only `content` entry is `plan.work.item`, `W` holding the retained `records`;
    `covers_outputs` is `True`, `REVIEW(X)` reads `DISCHARGED`, and the integration is `ACCEPT`ed. That is a wrong
    discharge, not a strand, so it is outside SD-237's family; it is being repaired separately as its own bounded
    D4 repair (F-W1). C stated as "the coverage `covers_outputs` reads" (revisions 0-3) would not refuse that review
    (`c_refuses_a_review_missing_ws_retained_units`, `C_delta` refuted); C stated on W does. Adverse reviews are exempt
    (§5.10 (d):
  they object by existence). Scoped away from subject-triple `REVIEW` and `ACCEPTANCE`.
  - Closes F1, the human unbound variant and the twin at the source, so no reader of admitted records sees a pass
    that discharges nothing; it is Manual §4.2's "never remove from it" made an Admission refusal, which
    `admission/checks.py:35-37` today calls "a reading".
  - Leaves a coverless record admitted before C stranded unless A2 is beside it. None persists: fixture ledgers are
    rebuilt per test run, and no real ledger reaches these targets (F1); "none exists" is bounded to that
    environment, not a live-ledger observation. Not every fixture carries the minimum: `b81769b0` gave it to the
    item-level verdicts (`PartFlow.item_level`, L9c's `item_verdict`), but `ItemLevelBuild.part_verdict` builds the
    contract and the candidate's changed outputs only, which is how Codex's F-W1 review was made (corrected from
    revision 3). Any test history that builds a non-covering passing review on purpose (the survey's P3,
    P4 and P6) changes premise: the review is refused.
  - Fixture consequence: tests that admit coverless reviews must carry the minimum, as `b81769b0` already did for
    `PartFlow.item_level` and L9c's `item_verdict`. That is test data, not a regression.
  - Tests owed: the non-covering review is refused with the named code; `REVIEW(X)` is still `READY`, a covering
    review discharges it, and the integration is `ACCEPT`ed; at item level the coverless `PASS` is refused and a
    covering one discharges the item; an empty and a partial re-dispatch whose review omits a retained unit of `W` is
    refused, with a full-W control admitted and discharging.
- **D: a revoked review ends `X`.** I1's end 4 gains "the review on which `REVIEW(X)` rests revoked, with no other
  current qualifying review", for an item's and a part's candidate (O1's principal rule); at item level the parallel
  is `COORDINATE(plan)`.
  - Its end is the historical end condition, replayed: it occurs at a state where a qualifying review is revoked
    with no other current qualifying review, and stays once it occurred. A revocation while another qualifying
    review stayed current ends nothing, and still ends nothing when that other review later goes stale **provided the
    revoked review was restored first** (by a successful counter-challenge): then no state met the condition. If the
    revoked review is still `REVOKED` when the other goes stale, that state meets the condition and `X` ends, as the
    rule says (Codex's recheck N5; Codex's B3 trajectory,
    `d_replays_its_end_condition_not_a_revocation_flag`; revision 3's model read a per-review revocation flag and
    invented an end, the refuted `D_flag`).
  - Closes P1, P2, P5 uniformly. At item level its `COORDINATE(plan)` meets RB2's cost: the decision completes only by
    re-executing the item. It latches like R56's "4 current result revoked",
    so a later counter-challenge restores nothing: the candidate, whose review and not whose work was found wrong, is
    discarded, iteration budget is spent, and a spent budget goes to `COORDINATE(plan)`. R56's reason ("a
    re-attestation would bypass the ruling") does not carry over: a fresh review does not bypass a ruling on the old
    review.
  - Tests owed: after revocation the end is latched, the next iteration's task is issuable through `would_issue`, and
    its result is admitted.
- **Refuted, not offered:** A1 (`answer` requires the whole of `_qualifies`) makes `REVIEW(X)` ready again beside
  SD-227's `REVALIDATE` after a drift, two routes for one loss; A3 (and currency) and E (re-dispatch `REVIEW(X)` after
  loss) break "answered once" (§10.3, I4) and would re-dispatch past a `BLOCKED` wait unless they duplicated (ii).

**Recommendation (revision 3): C + B; at item level, C66 (a) B-i for a lost passing answer and C66 (b) B-ii's
`REREVIEW` for a lost adverse one through the later Manual batch (interim: a disclosed fail-closed strand); coverage
read at admission; the Dispatcher preferring a judge other than any revoked review's.**
- **Plan §8's rule weighs here** (the check's N6): "A failure family that recurs after a repair triggers
  simplification before another additive repair", and this family has recurred (F1, B1, then the twin that NF-1's
  repair created). Each recommended piece is therefore the least additive one that closes its members:
  - **C alone** closes F1 and the twin at the source, the record's basis, where Manual §4.2 puts the duty. A2 is
    dropped from the recommendation: it guards only records admitted before C, of which none exists, and it would
    carry its own monotonicity obligation (B2). It stays an alternative (C67).
  - **B** reuses the `REVALIDATE` that catalogue §10.3 and §4.1 already name, keeps the answer, latches nothing, and
    aligns the review path with the general `_revalidations`.
  - **B-i** adds no obligation kind for a lost passing item-level review, which takes `REVALIDATE` (C66 (a)).
  - **The adverse leg is the real trade-off** (C66 (b)). No existing kind completes it without redoing work no one
    found wrong (RB2), and this is the third round on it, so the batch states the trade-off rather than adding a
    mechanism: the recommended route, `REREVIEW`, needs a Manual §10.2 amendment; until it is accepted the leg is a
    fail-closed strand, which discharges nothing wrongly; the item cannot pass by any derived route (an authenticated
    human's unbound covering `PASS` remains a legitimate exit, RN6).
  - **The judge** is a Dispatcher preference, the selection pattern Manual §5.10 (f) already gives it ("The Dispatcher
    selects reviewers outside the authors"); eligibility is unchanged, so nothing new waits (C68).
- D is the conservative fallback if the stakeholder wants no new route.

**Questions for the stakeholder (none asked yet).** Each quoted value is pinned by a `proposed` table case
(`c65_table` to `c68_table`), so it is checked, not only computed.
- **C65 (SC-SX-1). May a pending candidate's revoked review derive `REVALIDATE(review)`?**
  - **Recommended: yes (B).** The register replaces catalogue §10.4's pending-candidate review route ("a clean
    rebase") and §11.5 (3)'s "where the review's basis no longer holds" with "a passing review that stops being
    current, for any cause but an open challenge or a veto", for items and parts. Computed: P1, P2 and P5 take
    `REVALIDATE` and discharge; after a counter-challenge the review discharges again.
  - **Alternative: D,** revocation ends `X` as it already does for a principal's candidate. Computed: P1, P2 and P5
    take the next iteration; after a counter-challenge the candidate stays discarded (latched).
- **C66 (SC-SX-2). After an item-level answer is lost, which route?** Split in revision 3 into its two legs, each
  pinned separately (`c66a_table`, `c66b_table`).
  - **(a) A lost passing answer** (revoked, a human's included, or stale with no part moved).
    - **Recommended: B-i,** `REVALIDATE(lost)`, reading §10.2's restriction as not reaching an item-level review, an
      existing kind. Computed: P7, the stale one and the human passing member discharge. For the human member the
      re-reviewer is, under C68's preference, another authenticated human (RN5).
    - **Alternative: B-ii's `REREVIEW`** for it too. Computed: the same discharges, with a new kind (a Manual
      question).
    - **Alternative: `COORDINATE(plan)`.** Computed: a decision that completes only by re-executing the item (RB2).
  - **(b) A lost adverse answer** (revoked, naming no part or a part, a human's included).
    - **Recommended: B-ii's `REREVIEW(target, lost)`** through the later Manual amendment batch: a Manual §10.2
      amendment and a catalogue §10.2 kinds-table row, routed with W-SX1. Computed after the amendment: P8, the
      part-naming one and the human adverse member discharge on a fresh review. After an adverse re-review it reaches
      route 4 and route 4's `DECLINE` point (RN1).
    - **The interim, until the amendment:** each adverse member stays a disclosed fail-closed strand. It discharges
      nothing wrongly; the item stays `OPEN` and cannot pass by any derived route (computed: `stranded`, the item
      `OPEN`). An authenticated human's unbound covering item-level `PASS` is still admitted and discharges it (P12's
      exit, a legitimate judgment, not a derived route; the recheck of `3b037d57`'s revision, RN6). It is disclosed at
      L10 with SD-237's other stopped members.
    - **Alternative: `COORDINATE(plan)` now,** existing kinds. Its cost (RB2): the decision's chain completes only by
      an R2 amendment, a withdrawal or a `PARTITION`, each re-executing work no one found wrong; an `AMEND` elsewhere
      loops to the recurrence hold, and a `DECLINE` is route 4's open point. Computed: `reaches a decision`.
    - **Not available:** B-i's `REVALIDATE`, which cannot take an adverse answer.
  - **Not offered:** revision 0's re-keyed `REVIEW`, refuted (above).
- **C67 (F1 and the twin). Is Manual §4.2's "never remove from it" an Admission refusal?**
  - **Recommended: C alone,** the minimum stated on W (Codex's B1) and read at admission. Computed: P3, P4, P6, the
    human variant and the twin are refused and stay `READY`; an adverse non-covering review is untouched; a pre-C record
    would strand, and none exists.
  - **Alternative: C + A2, a Manual question** (Manual §10.3's answer definition; sequencing: its A2 part binds only
    after that amendment). Computed: the same, and a pre-C record is skipped by `answer`; cost: a second rule, its
    monotonicity obligation and the Manual amendment.
  - **Alternative: A2 alone, a Manual question** as C + A2, the minimum a derivation term only. Computed: every member
    closes, but the coverless pass stays admitted and visible to every reader of admitted records
    (`c67_c_keeps_a_coverless_pass_off_the_ledger_and_a2_alone_does_not`).
  - **SD-237's own proposal, one predicate for answering and discharging,** in its literal forms (the check's N8):
    A1 (`answer` requires the whole of `_qualifies`) closes F1 but not B1 (P1 still strands), and after a cause drift
    makes `REVIEW(X)` ready again beside SD-227's `REVALIDATE`, two routes for one loss; A3 (and currency)
    re-dispatches an answered `REVIEW(X)`. Both contradict Manual and catalogue §10.3 ("never ready again", "never
    dispatched again") and SD-227's settled row; each changes Manual §10.3's answer rule, so neither is available under
    unchanged §10.3, and neither is offered. A2 is its sound remainder (answer and discharge share the admission-time
    eligibility, currency stays discharge's), and it too changes §10.3's answer, hence its Manual routing above.
- **C68 (under B, at both levels). Who re-reviews after a revocation?**
  - **Recommended: a Dispatcher preference** for a judge other than the judges of every revoked review of the target,
    falling back to any eligible judge. It is D4 selection, as Manual §5.10 (f) and §16.5 already give the Dispatcher;
    eligibility (§5.10 (f), SD-51) is unchanged and nothing waits. It covers P2: the revoked R2's judge is not
    preferred for either `REVALIDATE`, while R1's judge (R1 is stale, not revoked) is not excluded (corrected in
    revision 4, Codex's N2; revision 0's row excluded only the targeted review's judge, so R2's judge could answer
    `REVALIDATE(R1)`, the check's B4). The brief carries the challenge and its upholding.
  - **Alternative: an eligibility exclusion** of those judges. Computed: with only a revoked judge left, the
    obligation waits on an eligible judge (human attention, SD-51). It amends Manual §5.10 (f), so choosing it is a
    Manual question for the later Manual amendment batch.
- **C69. Does L9c's integration wait for this batch's rows to be built?**
  - **The premise, restated** (the check's B3): L9c is where the item-level members live (P7, P8, the human members,
    the twin that NF-1's repair created, and the inferred ones). NF-1's and NF-2's repair has passed both families'
    bounded checks (plan revision 196, `8ad1ba73`), so on the checked build none of these members discharges wrongly
    or admits a second answer (a bounded premise about these members only: F-W1 shows that not every review minimum
    is enforced at that build); each leaves the item `OPEN`, a liveness loss on fixture and shadow ledgers only (F1).
  - **Recommended: no.** L9c integrates on the stakeholder's yes, with these members disclosed at L10 as fail-closed
    strands carried by L9c and with the stopped tests extended to them. The disclosure also names the member F-W1's
    repair predictably creates if it is fail-closed (RN9): a review missing `W`'s retained units then answers
    `REVIEW(X)`, discharges nothing, and a covering re-review is refused `OBLIGATION_ANSWERED`; C on `W` closes it
    once built, so F-W1's repair record should carry it too. Under C66 (b)'s recommendation the adverse
    ones stay so until the Manual amendment, longer than the rest. Their repair is this batch's rows, built after
    the answers.
  - **Alternative:** hold L9c until the rows are built, so that no integrated build carries an item-level strand.

**Proposed register rows (G2 workplan revision 11; text only, the workplan is not edited).**

| Catalogue § | Disposition | Realizes Manual § | Evidence | Closes once built |
|---|---|---|---|---|
| §10.4 "Routes of an item obligation", the pending-candidate ordinary routes; §10.2's `REVALIDATE` row ("only where §10.4's routes give it"); §11.5 (3); the integration design I4 (S-30, SC-SX-1, C65) | **REPLACE** (C65 option B). For an item's or a part's pending candidate, a passing review of `X` that is no longer current, for any cause (basis or context moved, I4; `X`'s current route-1 uncertainty not recorded, SD-227; `REVOKED` by an upheld challenge), derives `REVALIDATE(review)`, held by a reviewer, over unsuperseded passing reviews, while no other passing, unsuperseded review of `X` qualifies (independent, covering W, recording the current uncertainty) and is not lost. An open challenge alone is not a loss: a review whose only failing term is an open challenge (`BLOCKED`, or `PROVISIONAL` outside the override) keeps `ADJUDICATE(c)`'s wait, and if it otherwise qualifies, no `REVALIDATE` of a stale sibling is derived while the challenge is open. A `BLOCKED` review that also fails a basis, context or SD-227 uncertainty term is lost for that term, takes its `REVALIDATE` as a `CLEAR` one would, and suppresses nothing. A review current again ends its `REVALIDATE`. The brief carries the challenge and its upholding. Who re-reviews follows C68: under its recommended answer the Dispatcher prefers a judge other than the judges of every revoked review of `X` (for a human-held `REVALIDATE`, another authenticated human), eligibility unchanged; under its alternative those judges are ineligible (a Manual §5.10 (f) amendment, routed with it). `REVIEW(X)` stays answered. The principal's `CONTRACT` candidate is unchanged (O1, "4 review lost"). §11.5 (3) reads "where the review is no longer current". Option D instead adds to I1's end 4 "the review on which `REVIEW(X)` rests revoked, with no other current qualifying review", latched once that condition has held at some state | §10.3, §10.4, §11.5 (3) | `cases_gl_review_x` S-30 (P1, P2, P5, `c65_table`, `d_replays_its_end_condition_not_a_revocation_flag`, `c68_table`, invariants (ii), (v), the stale-beside-blocked-and-drifted state); the stopped `test_gate_lift_l9_review_family.py` cells replaced by completing-route tests | Codex's B1 (c4b15bea), both histories; P5 |
| §13.7 the item-level review; §10.4 route 4 for an item-level review naming no part (the RR-6 REPLACE row); §10.2's `REVALIDATE` row (its item restriction); for (b), §10.2's kinds table, after the Manual §10.2 amendment (S-30, SC-SX-2, C66) | **REPLACE**, adding, (a) (C66 (a), B-i, an existing kind): after a partitioned item's item-level answer is lost, a lost passing one (`REVOKED`, a human's included, or no longer current while no part's outputs have moved) derives `REVALIDATE(lost)`, the `REVALIDATE` row's restriction "for an item obligation's review or task result" read as not reaching an item-level review; it is held by a reviewer (by a human for a human's), ends as `REVALIDATE` ends, and its brief carries the challenge and upholding or the moved read; who re-reviews follows C68 (for a human-held one, another authenticated human). (b) (C66 (b), B-ii, binding only after a Manual §10.2 amendment and a catalogue §10.2 kinds-table row, routed with W-SX1): a lost adverse one (`REVOKED`, naming no part or a part, a human's included) derives `REREVIEW(target, lost)`, held by a reviewer, with no answer kind, so nothing answers it; a qualifying re-review bound to it discharges the item-level `REVIEW`; it ends when that `REVIEW` discharges, when a standing adverse item-level review exists (route 4 or the named parts' routes), or when a part's outputs move. Until the amendment, (b)'s members are a disclosed fail-closed strand. Route 4 and §13.7's waits are unchanged. (b)'s alternative, `COORDINATE(plan)` now, would add a condition to the `COORDINATE(plan)` row; its chain completes only by an R2 amendment, a withdrawal or a `PARTITION`, each re-executing the item | §10.2, §10.3, §13.7 | `cases_gl_review_x` S-30 (P7, P8, the human and inferred item-level members, `c66a_table`, `c66b_table`, `unclosed_members_table`, the superseded answer's revoked successor) | (a): P7, the stale and human passing members; (b), after the amendment: P8, the part-naming and human adverse members |
| §4.3 the `REVIEW` row and the register's §4.3 row (`W`); §8.3 steps 2 and 6; §10.3's answer (S-30, F1, C67) | **REPLACE**, adding (C67, C alone): Admission refuses, with a named code, a passing `REVIEW` of a transformation or item-level target whose basis lacks its mechanical minimum in the admitting state: a `content` entry on every unit of `W` for the target's type (the register's §4.3 row, SD-46), in the target's state, retained work included (Manual §5.10 (b)); which helper computes it is D4's (at `b81769b0` `covers_outputs` reads `frame.changed` only, the separate D4 defect F-W1). Adverse reviews are exempt. A subject-triple `REVIEW` and `ACCEPTANCE` are untouched. Every discharge consumer (`_qualifies`, the item predicate's review term) reads the same set in the state the review was admitted in; D4 either reads it there or shows that no admitted head changes `X`'s frame containment while `X` is pending without ending `X` (I1 ends 3, 3a, 5), since `covers_outputs` reads the current head's frame while `X` is unintegrated (`frames.py:315-322`). Option C + A2 adds: a passing review of those targets that lacked its minimum at its admission answers nothing, for records admitted before the refusal, under the same coverage state; that changes Manual §10.3's answer definition, so its A2 part binds only after a Manual §10.3 amendment. Option A2 alone has that skip without the refusal, with the same Manual dependence | §4.2, §8.3, §10.3 | `cases_gl_review_x` S-30 (P3, P4, P6, the twin, the human variant, the pre-C record, the flipped review, the F-W1 review and its full-W control, `c67_table`) | F1 (O1's recheck), the item-level twin (`b81769b0`) |

C69 is a sequencing decision and adds no row. The SD-227 row and the RR-6 row's route 4 keep their dispositions.

**Model and case counts.** Model `models/review_x_gl.py`; cases `models/cases_gl_review_x.py`, registered in
`run_models.py` after `cases_gl_cutover`.
- **Cases:** 54. **19 `settled`**, decided by owner text, each computed on the recommended design (with `built`
  beside it) so the case also shows that design keeps the invariant; **35 `proposed`**, the recommended branch's
  expected value, not a settlement. Seven of the `proposed` cases are tables (`c65_table`, `c66a_table`, `c66b_table`,
  `c67_table`, `c68_table`, `unclosed_members_table`, `supersession_controls_table`) pinning every value the
  questions quote for an alternative.
- **Revision 4 added** (Codex's review of `2a7b6087`): coverage split into the delta and `W`'s retained units
  (`covers_retained`, the `W_full` feature), with the F-W1 review refused by C on W and admitted by C on the delta
  (`C_delta`, refuted), its full-W control (`settled`), and discharge reading the same W; D's latch replayed over a
  `history` of states, with Codex's four-state trajectory (no end) and the counter-challenge history (an end
  occurred and stays), revision 3's flag model refuted as `D_flag`; Codex's stale-beside-blocked-and-drifted state;
  the superseded answer's revoked successor as a member, with revalidating the superseded answer refuted as
  `Bi_first`; and C68's P2 pick with R1's judge available.
- **Revision 5 adds** (Codex's recheck of `f427d6a7`; the same-family recheck's notes): `_waits` takes B's
  short-circuit condition, so a superseded `BLOCKED` review never suppresses (R1), with Codex's signed history, its
  `CLEAR`-superseded and unsuperseded-`BLOCKED` controls and the item and part pending-candidate versions (RN8) in
  `supersession_controls_table`; the components C and A2 and `c_refuses` carry the minimum on W, pinned by
  `the_named_components_compute_the_minimum_on_w` (N4); and the member F-W1's fail-closed repair predictably creates,
  computed as `built_fw1` (refuted by §10.3) and refused by C on W (RN9).
- **What "closed" means** (revision 3, the recheck's RB2). `complete` follows one step. A route that stops at an
  item-level `COORDINATE(plan)` decision reports `decision only`, and `unclosed_members_table` labels such a member
  "reaches a decision", not closed: no answer short of re-executing the item completes it. The interim's adverse
  members are labelled "stranded, fail-closed, until the amendment". The `settled` case
  `the_recommended_design_strands_no_member_and_no_component_closes_them` holds §10.3 for the recommended design
  after the amendment only.
- **Refuted readings:** 35, all reproduced: `built` by §10.3 on each of the 17 member cases and on the §10.3 case
  (18); the components and `Bii0` on the §10.3 case (2); `Bii0` on the two human item-level members (2); B alone on
  P3 and the twin (2); D alone on P4 (1); A3 and A1 on invariant (v) (2); `cov_now` and `C_A2_cov_now` on the
  flipped review (2); `built` and `C_delta` on the F-W1 review and `built` on discharge reading W (3); `D_flag` (1);
  `Bi_first` (1); `built_fw1` on the predicted F-W1 member (1). The interim is not refuted: it is the recommended
  branch's disclosed state before the amendment.
- **Alternatives** computed and pinned by the tables, never refuted: `interim`, `Bi_coord`, `D_route`, `Bii`,
  `coord`, `C_A2`, `A2_only` (the last two Manual questions), and the judge rules `exclude_all` and `exclude_own`
  (revision 0's row).
- **Scratch mutation pass** (untracked `draft/mutants_review_x.py`, output `draft/mutants-r5.txt`): 49 mutants, the
  revision 0-4 set and four for revision 5 (the wait counting a superseded review, a superseded review counted in
  B's passing set, `c_refuses` and the component C reading the delta only). **46 killed. Three survive:** a no-op;
  `REFUSED` without "answered" (an unanswered obligation under a standing adverse review is not modelled); and the
  separate `REVOKED` clause added back to B's short-circuit, which survives because it is redundant (Correction 6's
  evidence, the check's N4). It is evidence about the cases, not the readings.
- **Bounds:** the model is an abstract state with one review obligation and the reviews on its target. Its
  `complete` follows one step with a fresh covering independent answer, and stops at a `COORDINATE(plan)` decision.
  It proves no derivation, dispatch, issuability, admission or integration; those are the tests each design owes,
  through signed Admission and the real Dispatcher. Its `built` reading is transcribed from probe observations
  (Codex's F-W1, N1 and R1 histories included), not derived from the code; its `covers` and `covers_retained` Booleans
  assume the coverage question answered, which is the F-W1 repair's to realize. RB2's chain reading (an R1
  tightening keeps the answered target) rests on a code reading of `items.py:1020-1035`, not a probe.

### Bindings

Candidate `b81769b0460ee2b4f6a31221738c213da21bf080`. Blobs:
- the Manual `38f75696`: §4.2, §10.2 (the system kinds; A10's `REQUALIFY`), §5.3, §5.10 (f)-(g), §8.3 step 7, §10.3,
  §10.4, §11.5 (3), §13.7;
- the catalogue `90bf3eae`: §4.1, §4.3 (the `REVIEW` row), §10.2 (the kinds table, the `REVALIDATE` and
  `COORDINATE(plan)` rows), §10.3 (no stranded
  obligation; answered judgment obligations), §10.4 (discharge; routes 1-6 and the closing paragraph), §10.5,
  §11.5 (3), §13.7;
- the integration design `c05e3980`: I1, I4;
- the G2 register `6de907ee`: §4.2's §4.3 row (SD-46), the RR-6 row, the §10.2/§15.5 row (SD-54's chain) and §4.13,
  revision 10's SD-227 row;
- the stakeholder record `6ce06b20`: SD-40, SD-54, SD-63, SD-227, SD-234, SD-235, SD-237;
- the gate-lift plan `c903cf12`: revisions 190-195;
- the survey `fec1792a`; Codex's review `b357a494` (B1) and recheck `bad284dd` (its oracle limit);
- for C69 only, at `8ad1ba73` (`claude/l9c-build`, not merged here): the gate-lift plan `4b53285d` (revision 196), the
  same-family check `c97ad7cb` and Codex's recheck `05224db9` of `b81769b0`.

Code read, at the same commit: `derivation/workflow.py` (`fe92b374`: `answer`, `_answers`, `_qualifies`,
`discharge`, `_revalidations`, `_review_revalidations`, `covers_outputs`, `covers_judged_content`, `binding_index`),
`derivation/items.py` (`a0a08517`: the item predicate's review term, the item-level target's keying at `:1020-1035`,
`ContractCandidate`'s lost reviews) and `admission/legality.py` (`043bb774`: step 7's answered refusal), and
`derivation/frames.py:315-322` (`frame_of` at the current head while `X` is unintegrated, the check's B2). Stopped tests
read: `orchestrator/tests/ssds/test_gate_lift_l9_review_family.py`. The same-family check's record and probes
(`check-54ae4564.md`, `check-54ae4564-work/`, untracked) are read as review evidence, not authority.

PEM stays cold: SD-237 already admitted the family to Stage S, and its history is the cited records; no memory
question changes this batch's decision. No D1 or D2 authority is read or changed. No empirical scientific result is
produced or reviewed; the realized results are the probe runs on scratch ledgers, the model harness and the scratch
mutation pass, all design diagnostics.

## Checks

**Batch 1, revision 0: same-family check NO-PASS (B1-B4).** The checker ran the harness: 28 cases, seeds OK, case
counts accurate.
- **B1. S-1's implementer holder was inadmissible and could strand.**
  - The effect-keyed write set includes `u` and region-changed units, not only `ssds.manifest`.
  - Manual §13.2 gives an agent no non-item route to D1-D3 or cross-domain structure.
  - A kind or domain key needs SD-111's release.
  - A re-quarantined `k` makes every answer `STRUCT_REVALIDATE`.

  Repaired: S-1 is a principal's `COORDINATE` decision (Manual §16.11 (e)'s pattern), answered by an ordinary item
  of the right kind.
- **B2. Manual D3 text presented as catalogue rows.** That was a new kind and holder for S-1, and the human holder
  narrowing §10.2 and §12.3 for S-3. Repaired: S-1 adds no kind or holder; S-3's narrowing is routed to the
  clarification batch under SD-116.
- **B3. A discharged realignment reopened on a new foreign change.** The model also did not represent a later
  adoption. Repaired: existence while the adopting admission is the last setter of `Σ[k]`, with cases for
  restoration, a later adoption and a new foreign change.
- **B4. S-2b's echo was ill-defined and misjudged an untouched key.** Repaired: the echo is stated on the request's
  facts (`k ∈ Δ_Σ(X)` and the merge equal to the observed value), with the merge and the untouched-key case
  modelled; the §7.2 / §8.3 tension is disclosed.
- **Notes taken:**
  - N1: the `{absorption}` target has no owner;
  - N2: the `identity` grammar change; the model's code names; the F-f asymmetry;
  - N3: the narrowing disclosed;
  - N4: the F-e wait;
  - N5: relief disclosed;
  - N6: the cost;
  - N7: the citation fixed;
  - N8: moot, since no new template.

  The mutants that survived are now killed by new cases: an empty `QUARANTINE`, an unattested human's `ABSORB`, a
  basis on another target, and supersession across target types. "Discharge on `decl = v0` alone" is moot, since
  S-1 is no longer discharged by state.

**Batches 1-4 at `fed232dc`: same-family check NO-PASS (B1-B8).** The checker reran the harness (seeds OK, counts
accurate) and 17 mutants. Batch 1's B1-B4 are closed. The new blockers fall in two groups.

**Three items need the Manual (Q-L4).** Each design hit D3 text:
- **S-4** (B1): an offer cannot be classified (SD-70's target);
- **S-5** (B2-B4): the owner rule, the reading point, and parts across modes;
- **S-6** (B5-B6): self-asserted identities; RECONSULT stranding; genesis contents (§19.9).

These are taken out of the register and routed. Their findings are listed under each item as what the amendment
must solve. Iterating catalogue designs against D3 text would not converge.

**The rest are repaired:**
- **B7, S-7's latch.** The decision is now answered by the first decision naming it (§15.5), with `DECLINE`, keyed on
  `newer`, held by the principal or the human.
- **B8, S-8's accuracy.** A real ledger holds the interim form, so S-8 now keeps `{absorption, key, value}`. That
  reverses revision 0's choice; duplicates are refused.

**Notes:**
- N1: S-1's "waits" corrected;
- N2: Q-L4 added to the plan;
- N3: S-4's notes listed for the amendment;
- N4: S-7's schema member disclosed; the S-5 codes named;
- N5: listed for the amendment;
- N6: S-9 PASS;
- N7: duplicates refused.

**Surviving mutants:** S-7's boundary mutant and S-9's two are now killed by new cases. The "reconsult after any
adverse" mutant is stated as a design choice. The S-4, S-5 and S-6 survivors move with their items to the
amendment.

**S-10 revision 0: same-family check NO-PASS (B1-B6).** The blockers:
- B1: the foreign predicate failed against the real genesis;
- B2: recurrence had no firing point, and the revert was detected at the wrong time;
- B3: a whole-memory bind bound nothing;
- B4: an undeclared schema member;
- B5: 20 of 24 mutants survived;
- B6: the "Closes" column overclaimed.

Repaired by the drafter in revision 1 (79 cases). The author re-ran the checker's harness: all 24 mutants killed.

**S-10 revision 1: narrow re-check NO-PASS (R-B1 to R-B3).**
- **R-B1:** the recurrence row contradicted itself, and two §15.7 signals had no firing point. The rows were
  rewritten and reconciled, and the conflict was routed as Q-L5.
- **R-B2:** the genesis mapping was not yet in Q-L4. It was added at plan revision 4, and the owed discriminators are
  listed.
- **R-B3:** 11 of 26 new mutants survived. Cases were added (87).

The author verified revision 2 with the re-checker's own harness, per the review allocation's stop rule: 25 of 26
killed. The 26th no longer matches the revised code; the drafter rebuilt it two ways and both are killed. The author
also checked the reconciled register rows. This is the third NO-PASS on one item, but each round narrowed: the last
found only test gaps and one Manual-level conflict, now routed. A further same-family round is not run; the
different-family Review (plan P2) sees it.

**P2 different-family Review, attempt 1 on `e0610200`: no record.** It stopped at its usage limit before writing a
verdict (gate-lift plan §9). Its scratch mutants and probes are leads, not findings; each was checked against the
Manual and repaired at the author's level:
- **S-1:** whether the decision is answered was a passed-in flag (mutant M01 survived). The model now derives it
  from the admitted decisions naming its key, as §15.5 states; `realignment_answered_only_by_a_decision_naming_it`
  refutes "any decision answers it".
- **S-10:** the frame union of candidates and the route predicate were wrong in the model, and normative notices
  untested (M10). The draft's revision 4 records the repairs.
- **A11:** three leads, repaired in its revision 3 (§10 there): the required items re-read at integration, the
  snapshot exemption keyed on the obligation, and an untested coverage condition (M11).

These repairs (`57512b06`) were checked same-family, fresh context: **NO-PASS on two A11 blockers**, both in the
repair text, repaired in A11 revision 3 as amended (§10 there): the refusal at integration is now §10.4's new
iteration, not an invented `REVALIDATE`, and the snapshot-author rule moved into the §5.10 (b) edit. The checker's
consistency points (stale counts here and in S-10) are fixed, and its surviving mutants got cases (a named offer at
integration, a review refused at its admission, snapshot authors only for carried and unnamed content, a base-only
typed match in a frame, a realignment decision on another key). The models: intake 37 cases, PEM 94, A11 99,
`run_models.py --seeds` OK. The attempt's 16 mutants, my seven and the checker's 17 are killed, except three the
checker judged equivalent or ranking-only (a human judge sharing an agent's lineage; `<=` on an equal path; the
count used to order typed matches).

**P2 attempt 2 (`cc7117f5`): NO-PASS**
(`qualification/ssds80/GATE-LIFT-P2-REVIEW-SSDS-8.0-CC7117F5-DIFFERENT-FAMILY.md`). The attempt-1 repairs held, and
its 16 mutants are killed. Three blockers:
- **GB1, S-1.** Realignment's one decision was answered once, so after a dismissed `CHALLENGE` (or an `AMEND` whose
  item closed unrestored) the restoration SD-113 requires was still owed with no route. Repaired in S-1 ("After an
  answer"): the route is one chain, as the register's post-answer rule; it waits on each answer's own work and owes
  the next decision when that work ends without ending the duty; after `ESCALATE` the chain is held for a human.
  Eight cases, with readings `answered_once`, `redispatch`, `escalate_ends`, `hold_once` and `any_answerer`
  refuted.
- **GB2, S-10, a SERIOUS CHALLENGE to Manual §16.11 (e) and §32.2.** Settled as D3 text in A11 §4.13 by the
  stakeholder's SD-135; S-10 revision 5.
- **GC1, A11.** Repaired in A11 revision 4 (§10 there).

These repairs (`b91bfe7c`) were checked same-family, fresh context: **PASS on GC1, GB2 and GB1, no blockers.** Its
21 mutants left six survivors, two equivalent. The four others were missing cases, now added and killed: a late item
under a human judge with no typed acceptance; stale in a frame; a second answer to a consumed key (two mutants).
Its notes are taken: an `AMEND` adding no restoring item is named; the escalation hold is stated as the author's
proposal, sticky for the chain and answerable only by a human, with its difference from the item-route rule; stale
lines in S-10 and the A11 model are fixed. One model over-reach is kept and disclosed: `integrate_later` re-checks
snapshot authorship at integration, which A11's text does not, on histories the Manual cannot produce (a Dispatcher
offer of the same obligation is recorded before any later task of it exists).

The models: intake 45 cases, PEM 95, A11 101; `run_models.py --seeds` OK.

**Batch 6, revision 0: same-family check NO-PASS (B1-B4).** The checker ran the harness (14 cases, seeds OK).
- **B1:** S-13 misquoted Manual §11.5, which ends "by the routes §10.4 gives a pending candidate"; Manual §10.4 makes
  catalogue §10.4 the route's one statement, and Manual §8.3 step 7 with §5.10 (b) decides the case as a new
  iteration.
- **B2:** S-11 with S-13 left a `REVALIDATE` no record could answer, since §7.3's roles computed from `(B, C)` fail
  for a unit the head changed.
- **B3:** S-11 rewrote catalogue §7.6 and §8.3 step 2 and L4's accepted row while calling it ACCEPT. Its "same tree"
  claim fails after two head moves, and its refuted reading was a strawman.
- **B4:** S-14's standing human `ABSORB` cannot stand without enacting (catalogue §18.4).

Notes N1-N7 are taken or routed as the gate-lift plan's §4.4 records.

**Batch 6, revision 1.** S-11 and S-13 are recorded as decided by the accepted texts, and their cases are corrected.
S-12 stays settled. S-14 goes to the stakeholder as a SERIOUS CHALLENGE. 11 cases; settled misses 0; 6 refuted
readings reproduced.

**Batch 6, revision 1: re-check NO-PASS (B1-B2).**
- **B1:** S-11's two-move and `Δ_Σ` cases ran on histories S-13 sends to a new iteration. Over 899 reachable two-move
  histories, chaining and the direct merge never differ. The refutation is now rested on catalogue §8.3 step 2's text.
- **B2:** C13 was stated unfairly. Option (a)'s "nothing practical is lost" is false: §8.3 step 4 (a) validates authored
  and adopted changes together, so a delta well formed only with an authored change cannot be adopted first. The option
  also left out the A11 offer pattern, an `ABSORB` that enacts nothing until that integration.

Notes:
- the count of refuted readings is corrected;
- a case is added for the head making the candidate's own change (N2);
- S-14's enumeration is labelled an illustration (N3);
- `neutral_auto` is noted.

**Batch 6, revision 2.** It repairs both blockers. 11 cases; settled misses 0; 4 refuted readings reproduced.

**Batch 7, revision 0: same-family check NO-PASS (B1-B5).** S-16 fixes no structure for its comparison and names no
existing refusal code. S-17's binding is unrealizable as built: a `REVALIDATE` task's system contract id leaves a
candidate-submitting result with no contract, which is possibly a SERIOUS CHALLENGE (catalogue §4.3 against §13.6 and
SD-77). It also leaves the non-clean re-attestation unrouted. C16 was stated unfairly, and the S-15 equivalence case
is a tautology in its model. The gate-lift plan's §4.4 records the detail. The round stopped on non-convergence.

**Batch 10, revision 0 (`d9ccbcce`): same-family check NO-PASS (B1-B4), raising SERIOUS CHALLENGE SC-L9f-1.** The
checker ran the harness (39 cases, seeds OK) and probe `probe_f_s28a.py` on a fixture ledger through the real
Admission. That probe confirmed F-S28a, which became SC-L9f-1. Revision 1 repairs:
- **B1** (S-25 (c) refuted readings that C53 (c) puts to the stakeholder): `repository_baseline` and `any_legacy` are
  now computed alternatives on the legacy-origin leg, and §0.4 B3 and §29.7 are cited for the first. The alternative
  is stated as buildable by attestation. The ex-`UNGOVERNED` leg stays refuted (§19.1).
- **B2** (S-27's covering classes and per-part reading presented as settled; `whole_subject` a strawman): the literal
  reading is proposed (`MIGRATION` only, one equivalence on the subject). `covering_classes` and `per_part` are
  computed alternatives, the strawman is withdrawn, and C57 asks all three questions.
- **B3** (G4 omitted): §31.1's G4 row is read into S-26 (its "human approval" is condition 6; "project approval" lives
  outside SSDS) and into S-25 (c) (demonstrated rollback). G4's tension with §19.1's ex-`UNGOVERNED` subjects is
  Manual tension T1.
- **B4** (F-S28a under-classified, option B offered standalone): S-28 and C58 now lead with SC-L9f-1. The owner is the
  S-10 row and the L2e reading. Option A is recommended, with A11's §8.3 step 7 offer re-read as precedent, and option
  B is offered only with A's closure. Three drift-path cases are added: one `settled`
  (`a_drifted_cause_integrates_unaccepted_on_the_built_rules`) and two `proposed`.

Notes:
- **N1:** the source-mode agreement is stated as definitional.
- **N2:** the enumeration docstrings are corrected (one enactment per part), and option A's emptiness is stated as a
  tautology.
- **N3:** the re-review route is stated. Revision 1 said "`REVIEW(X)` derived open again", which the recheck's R-B1
  corrected to SD-225's `REVALIDATE(review)` route (below).
- **N4:** C55 (b) is a Manual question.
- **N5:** the citations are corrected (`briefing.py:456-459`, `:458`; `legality.py:437-447`).
- **N6:** the quote is attributed to §19.1.
- **N7:** T1 and T2 are added.
- **N8:** B9-G11 is rephrased.
- **N9:** §0.6's secret-detection row is cited.
- **N10:** B9-G19's deferral to 7b-i and 7b-iii is recorded.
- **N11:** no finding.

Cases: 42 (16 `settled`, 26 `proposed`). `run_models.py` now checks a `proposed` expected value exactly as it checks
a `settled` one, and reports the split. 11 refuted readings, all reproduced. A scratch mutation pass ran 12 mutants,
all killed. Not re-checked.

**Batch 10, revision 1 (`9659a3cc`): bounded same-family recheck NO-PASS (R-B1, R-B2).** B1-B4 and N1-N10 are
closed, and no new SERIOUS CHALLENGE was raised. Revision 2 repairs:
- **R-B1:** option A's route reopened `REVIEW(X)`, which Manual §10.3 (R9) and design I4 forbid. It is now SD-225's:
  a non-recording passing review neither discharges `REVIEW(X)` nor stays current, the integration is refused
  `OBLIGATION_PREDICATE_UNMET` (non-merit), and `REVALIDATE(review)` is derived.
- **R-B2:** the probe statement now says who ran it. The check's reviewer ran it, and the author (the coordinating
  Claude session) reran and reproduced it. The drafter did not.
- **N-R1:** SD-225's interim is named as in force; SC-L9f-1 stays open and C58 decides the register change.
- **N-R2:** this record's revision-1 entry now says one drift case is `settled` and two are `proposed`.
- **N-R3:** `run_models.py`'s label now reads "misses (settled and proposed)".
- **N-R4:** `covering_classes`, `per_part` and `authoring_route` are each a Manual question if chosen, with the
  reason.
- **N-R5:** `duplicates_allowed` is refuted on precedent, now cited as such.

Not re-checked.

**Batch 10, revision 2 (`63bef938`): Codex GPT-family review NO-PASS (B1, B2, B4, B5; B3 is L9b's), raising SERIOUS
CHALLENGE SC-L9T1-1.** Revision 3 repairs:
- **SC-L9T1-1 (T1):** presented as a SERIOUS CHALLENGE with SD-226's routing (record item 140). The dependent
  claims are bounded: S-25 (c)'s ex-`UNGOVERNED` leg, the unit origin guard, and the G4 readings. T2 stays conditional
  on C53 (c).
- **B1:** `unit_rollback` composes `unit_origin_guard`, a unit that entered `NATIVE` from `UNGOVERNED`. The case is
  renamed `a_unit_rolls_back_into_a_legacy_subject_unless_it_entered_from_ungoverned`, with the prohibited-origin leg
  beside the control. The "any `LEGACY(p)` subject" wording is qualified.
- **B2:** option A integrates when no current uncertainty is stated
  (`option_a_integrates_when_no_current_uncertainty_is_stated`). Route 2 and C7 are kept out of the models' claims.
- **B4:** "an unchanged revision needs no equivalence" is now C57 (d), `proposed`. `needs_equivalence_on_unchanged`
  is an alternative, no longer refuted, and §4.4's `sat` is no longer cited for it.
- **B5:** both interim branches are stated: an item waits with `REVALIDATE(review)`, and a `CONTRACT` candidate ends
  "4 review lost". So are the no-current-uncertainty and route-2 exclusions, and the model's bounds. One `proposed`
  case is added. The restoring brief's gap, the review's B3, is L9b's: closed in L9b revision 4, whose re-review brief
  carries `X`'s current uncertainty as a required review item.

Cases: 44 (15 `settled`, 29 `proposed`), with 10 refuted readings, all reproduced. Not re-checked.

**Batch 10, revision 3 (`afda4da6`, with the coordinator's B3 lines): bounded same-family check NO-PASS (C-B1).**
Codex's B2, B4 and B5 are closed, the B3 lines are accurate, and SC-L9T1-1's routing is correct. Revision 4 repairs:
- **C-B1:** a unit's origin is now its mode before it first became `NATIVE` by any cutover, its own or its subject's
  (`unit_origin` over the unit's history). The subject-cutover-origin case and a later-own-cutover case are added
  (`ENACTMENT_ROLLBACK`). The docstring no longer says §19.1 leaves it undecided; only a `NATIVE`-at-genesis unit is
  unbarred by text.
- **N1:** SD-226 is cited from record item 140.

**Batch 10 at `a8055110`: bounded check NO-PASS (A-B1), repaired by the author.** `unit_origin` read the unit's
first cutover, so a unit whose earlier `NATIVE` stay (from `LEGACY(p)`) ended in a rollback, and which then entered
`NATIVE` from `UNGOVERNED`, was admitted. The origin is now the mode before the cutover that began the current stay
(the last). The third refused leg is replaced by the two histories the check named, and an allowed two-stay
history is added. Under the first-cutover reading the case misses, as the harness shows.

**Batch 10 at `e55ae8b9`: bounded check NO-PASS (E-B1), text only.** `e55ae8b9` justified the last-cutover reading by
"an earlier stay can only have ended in a rollback from a non-`UNGOVERNED` origin". That is false: a unit cut over
from `UNGOVERNED` into a `NATIVE` subject cut over from `LEGACY(p)` leaves `NATIVE` when the subject rolls back.
Whether §19.1's "no way back" bars that subject rollback is a Manual question, routed with SC-L9T1-1 (SD-226); the
sentence is corrected and the model states it decides nothing there. This mechanism took four rounds (C-B1, A-B1,
E-B1 after Codex's B1); what remains is the Manual's open question, not the model's.

**Batch 10 at `c49cbce5`: Codex's bounded recheck NO-PASS (R1, R2; N1, N2), repaired by the author.** B1-B5's
original counterexamples are closed, SC-L9T1-1 is recorded faithfully to SD-226, and the E-B1 correction is sound;
Codex adds the mixed-origin history (a unit cut over from `UNGOVERNED` into a subject cut over from `LEGACY(p)`) to
SC-L9T1-1's question for the later Manual batch.
- **R1:** C57 (d)'s computed alternative checked only the unit name. It now changes only the exemption: the subject's
  own current, unvetoed `MIGRATION` equivalence relating its unchanged revisions; a new case carries Codex's six
  discriminators (no equivalence, a valid one, another class, other endpoints, a vetoed one, a part's only).
- **R2:** `interim_lifecycle` read "no integration attempted" as every review lost. It now reads qualification from
  the uncertainties, as the real owners do; a new case covers both holders with and without an attempt.
- **N1:** the docstring and the questions draft no longer justify C57 (d) by §4.4. **N2:** this batch's bindings
  say "no empirical scientific result" and name the synthetic diagnostics.
Both new cases fail on the earlier model (the harness shows two misses there) and pass now.
- **N2:** the two ex-`UNGOVERNED` cases are labelled `provisional` (a third label, which `run_models.py` checks and
  reports).
- **N3:** `interim_lifecycle` returns `PENDING` with no route when there is no passing review, its domain is
  stated, and a new `proposed` case (`the_interim_needs_a_passing_review`) pins it.
- **N4:** the questions draft's header is fixed.
- **N5:** W3 names C57 (d).

Cases: 46 (14 `settled`, 2 `provisional`, 30 `proposed`), with 10 refuted readings, all reproduced. Not
re-checked.

**Batch 11, revision 0 (`54ae4564`): same-family check NO-PASS (B1-B4; N1-N8), no new SERIOUS CHALLENGE.** The
checker confirmed SC-SX-1 and SC-SX-2 and their owners, reproduced every member row and the author's mutation pass,
and added two probes (`probe_check_human_il.py`, `probe_check_integrated.py`) and 19 mutants. Record:
`scratch-l9-2026-11-20/stage-s-review-x/check-54ae4564.md` (untracked). Revision 1 repairs:
- **B1 (high):** B-ii's re-keyed item-level `REVIEW` was answered at once by a revoked human's unbound record under
  §10.3's answer rule. B-ii is restated as `REREVIEW(target, lost)`, shaped as `REVALIDATE` with no answer kind;
  revision 0's form is kept as the refuted `Bii0`; the human item-level members (passing, probed; adverse, inferred)
  join the table and the model; C66 is recomputed (`c66_table`).
- **B2 (medium):** A2's coverage was called admission-fixed, but `covers_outputs` reads the current head's frame
  while `X` is unintegrated (`frames.py:315-322`). Invariant (v), designs A2 and C and row 3 now read coverage in the
  admitting state and carry the D4 obligation; the model's `cov_adm` with two flipped-review cases, refuting the
  head reading.
- **B3 (medium):** C69's premise now cites the repair's two bounded checks (both PASS, plan revision 196 at
  `8ad1ba73`) and names L9c as carrying the item-level members; "unrelated integration" is dropped.
- **B4 (medium):** the judge exclusion left P2's revoked R2's judge free to answer `REVALIDATE(R1)`, and an
  eligibility change is Manual §5.10 (f)'s (SD-51). C68 now recommends a Dispatcher preference covering every revoked
  review's judge, eligibility unchanged; the eligibility exclusion is its alternative and a Manual question; the
  decision boundary is corrected; the model's three judge rules are pinned (`c68_table`).
- **N1:** the §10.3 adverse closure is quoted from the catalogue, with the Manual's wording beside it; invariant (ii)
  quotes §10.4's "or where policy permits provisional continuation for its kind". **N2:** Manual §10.3's "a passing
  answer discharges it (§10.4)" is read as the catalogue's "per §10.4" and routed as wording point W-SX1.
  **N3:** the table cases pin every quoted alternative; a non-covering `NO_PASS` case runs C's and A2's exemption
  through `acting` and `answer`; all five of the check's surviving mutants are killed. **N4:** Correction 6's mutant
  (`separate_revoked_clause`) is in the recorded pass and survives, as stated. **N5:** the after-integration
  revocation is listed as a non-member and modelled as a `settled` control. **N6:** plan §8's simplification rule is
  weighed; C alone is now recommended, A2 an alternative with its cost, the pre-C residual disclosed (`C_only` no
  longer a separate offer). **N7:** row 1's re-reviewer follows C68 with both answers. **N8:** C67 shows SD-237's
  literal proposal (A1, A3) and why it is not offered.

Cases: 40 (17 `settled`, 23 `proposed`), 26 refuted readings, all reproduced; scratch mutants 34, 30 killed. Not
re-checked.

**Batch 11, revision 1 (`e75bc2dc`): bounded same-family recheck NO-PASS (RB1; RN1-RN4), no new SERIOUS CHALLENGE.**
B1-B4 and N1-N8 are closed. Record: `scratch-l9-2026-11-20/stage-s-review-x/recheck-e75bc2dc.md` (untracked).
Revision 2 repairs:
- **RB1 (medium):** revision 1's recommended `REREVIEW` is a new system obligation kind, and Manual §10.2 enumerates
  the kinds (its last addition, `REQUALIFY`, needed A10, SD-63), so the recommendation was a Manual question the
  batch denied. The batch's owner decided, under plan §8's simplification rule, that C66 recommends existing kinds
  only: B-i (`REVALIDATE` of a lost passing item-level review, §10.2's restriction read as not reaching it) and
  `COORDINATE(plan)` for a lost adverse one. B-ii is an alternative marked as a Manual §10.2 amendment and a catalogue
  §10.2 kinds-table row, routed with W-SX1, with its sequencing; row 2 cites catalogue §10.2; the decision boundary
  ("No recommended branch is a Manual question") is true again and names both alternatives that are; "When rows
  bind" states the Manual wait for those alternatives. `c66_table` is recomputed and pinned.
- **RN1:** C66 says the `DECLINE` point is route 4's own (the register's §10.2/§15.5 row settles a `DECLINE` only for a
  kept fence), that the recommended `COORDINATE(plan)` leg inherits route 4's settlement, and that B-ii reaches the
  same point after an adverse re-review. It is noted for that row's owner, not settled here.
- **RN2:** the member-case count is corrected (revision 1 had 14); revision 2 adds a fifteenth, a part with P2's
  history, which also kills `B1_also_on_principal_none` once B-i's `REVALIDATE` made P5 coincide.
- **RN3:** a `BLOCKED` pass missing the current uncertainty takes SD-227's `REVALIDATE` (`settled`), killing
  `waits_ignore_qualifies`. **RN4** is the checker's own erratum; nothing to repair.

Cases: 42 (18 `settled`, 24 `proposed`), 27 refuted readings, all reproduced; scratch mutants 36, 33 killed. Not
re-checked.

**Batch 11, revision 2 (`3b037d57`): bounded same-family recheck NO-PASS (RB2; RN5), no new SERIOUS CHALLENGE.**
RB1 and RN1-RN3 are closed. Record: `scratch-l9-2026-11-20/stage-s-review-x/recheck-3b037d57.md` (untracked).
Revision 3 repairs:
- **RB2 (medium):** C66's recommended `COORDINATE(plan)` for a lost adverse item-level answer cannot complete without
  redoing the item: the item-level target is keyed on the work key and the parts' latest integrations
  (`items.py:1020-1035`), so its condition keeps holding; an `AMEND` elsewhere loops to recurrence, a `DECLINE` is
  open, and only an R2 amendment, a withdrawal or a `PARTITION` completes, each re-executing unfaulted work, the cost
  the batch held against D. The model's aggregate counted those members closed. This is the third round on that
  leg, so under the stakeholder's standing rule the batch's owner decided to state the trade-off rather than add a
  mechanism: C66 is split into (a), a lost passing answer, recommended B-i (unchanged); and (b), a lost adverse
  answer, recommended B-ii's `REREVIEW` through the later Manual batch, explicitly a Manual question (a Manual §10.2
  amendment and a catalogue §10.2 kinds-table row, routed with W-SX1), the interim a disclosed fail-closed strand;
  `COORDINATE(plan)` now is (b)'s alternative with RB2's cost stated, and B-i is unavailable for it. The decision
  boundary now says one recommended branch is a Manual question; "When rows bind", rows 1 and 2, the recommendation,
  design B and D, the owed tests and C69 follow. In the model, the aggregate is split into a §10.3 case for the
  recommended design and `unclosed_members_table`, which labels the adverse members "reaches a decision" under the
  `COORDINATE(plan)` designs and "stranded, fail-closed, until the amendment" under the interim; `c66a_table` and
  `c66b_table` pin the two legs.
- **RN5:** under B-i a human's lost item-level review is revalidated by a human, so C68's preference means another
  authenticated human; rows 1 and 2 and `c68_table` say so.

Cases: 44 (18 `settled`, 26 `proposed`), 27 refuted readings, all reproduced; scratch mutants 39, 36 killed. Not
re-checked.

**Batch 11, revision 3 (`6b29a3b0`): bounded same-family recheck PASS, with wording notes RN6 and RN7.** Record:
`STAGE-S-BATCH-11-RECHECK-6B29A3B0-CLAUDE.md`. RN6 (the interim's adverse members can still be discharged by an
authenticated human's unbound covering `PASS`, a legitimate exit, not a derived route) and RN7 (the model's
"decision only" branch is reached only by a lost adverse answer) were applied by the coordinator at `2a7b6087`.

**Batch 11 at `2a7b6087` (revision 3 with RN6 and RN7): Codex's GPT-family review NO-PASS (B1-B4; N1-N3), no new
SERIOUS CHALLENGE.** SC-SX-1 and SC-SX-2 held at their owners. Record: the untracked
`scratch-l9-2026-11-20/stage-s-review-x/CODEX-BATCH-11.md`. Revision 4 repairs:
- **B1 (high):** C named the helper's coverage as the minimum, and `covers_outputs` iterates `frame.changed` only;
  Codex's executed history (a part's empty re-dispatch, a review missing the retained `records` unit) was admitted,
  discharged and integrated. C and row 3 now state the minimum from the accepted `W` owner and target state, retained
  work included, with the helper D4's and every discharge consumer reading the same set; F-W1 is recorded as a
  pre-existing D4 defect (a wrong discharge, outside SD-237's strand family), repaired separately as its own bounded
  repair; "fixtures carry the minimum since `b81769b0`" is corrected (`ItemLevelBuild.part_verdict`); the model
  distinguishes delta-only and full-W coverage, with Codex's case, its full-W control and discharge reading W.
- **B2 (medium):** A2 changes Manual §10.3's answer definition. C67's A2 alternatives, row 3's A2 options, design A2
  and the decision boundary now route it as a Manual question with its sequencing; the literal A1 and A3 are
  explained by the same boundary.
- **B3 (medium):** D's model now replays the end condition over a history; Codex's four-state trajectory ends
  nothing, the counter-challenge history ends and stays ended (`c65_table`), and revision 3's flag model is the
  refuted `D_flag`; row 1's option D says the latch holds once the condition has held.
- **B4 (medium):** row 1, invariant (ii) and B's formula now separate a loss solely from an open challenge (a wait,
  and, for an otherwise-qualifying review, a suppressor of sibling revalidation) from an independently failing
  basis, context or SD-227 term (a loss, suppressing nothing); Codex's stale-R1-beside-blocked-and-drifted-R2 state
  is a case.
- **N1:** the superseded answer's revoked successor is a member; B-i revalidates the unsuperseded lost successor,
  stated in the table, design B, row 2 and the owed tests, with revalidating the superseded answer refuted
  (`Bi_first`). **N2:** C68's P2 example now excludes R2's judge only, and `c68_table` pins R1's judge as available.
  **N3:** the status lines are refreshed, and "unable to pass" is replaced by RN6's wording.

Cases: 50 (19 `settled`, 31 `proposed`), 33 refuted readings, all reproduced; scratch mutants 45, 42 killed. Not
re-checked.

**Batch 11, revision 4 (`f427d6a7`): bounded same-family recheck PASS (notes RN8, RN9); Codex's bounded GPT-family
recheck NO-PASS (R1; notes N4, N5), no new SERIOUS CHALLENGE.** B1-B4 and N1-N3 closed at the proposal source level;
F-W1 stays outside. Records: `recheck-f427d6a7.md` and `CODEX-BATCH-11-RECHECK.md` (untracked, in
`scratch-l9-2026-11-20/stage-s-review-x/`). Revision 5 repairs:
- **R1 (medium, the model):** `_waits` accepted a superseded `BLOCKED` review as a suppressing wait, so Codex's
  history (reached through signed Admission: R1 superseded by its author's R2, R1 challenged, R2 revoked) returned
  `WAIT(ADJUDICATE)` instead of `REVALIDATE(R2)`. `_waits` now takes B's short-circuit condition (unsuperseded,
  otherwise qualifying); the history is a case, with its `CLEAR`-superseded and unsuperseded-`BLOCKED` controls
  (`supersession_controls_table`); invariant (ii) states that a superseded review's challenge is no wait, its
  `ADJUDICATE(c)` kept.
- **N4 (low):** `DESIGNS['C']`, `DESIGNS['A2']` and `c_refuses` now carry the minimum on W; the delta-only minimum
  is only `C_delta` and the built rules; a case pins the components on the F-W1 review.
- **N5 (low):** design D's sentence now says the no-end history needs the revoked review restored before the other
  goes stale; otherwise that state meets the end condition and `X` ends.
- **RN8:** the transformation-level supersession versions (an item's and a part's pending candidate) are members
  (inferred) and cases, killing the mutant that counts a superseded review in B's passing set.
- **RN9:** the member F-W1's fail-closed repair predictably creates (a review missing retained W answers, discharges
  nothing, and a covering re-review is refused `OBLIGATION_ANSWERED`) is in the member table as inferred, in C69 and
  the L10 disclosure, computed as `built_fw1` and closed by C on W once built.

Cases: 54 (19 `settled`, 35 `proposed`), 35 refuted readings, all reproduced; scratch mutants 49, 46 killed. Not
re-checked.

**Batch 11, revision 5 (`0d5d7d93`): both families' bounded rechecks PASS.**
- **The rechecks.** The same-family recheck (`STAGE-S-BATCH-11-RECHECK-0D5D7D93-CLAUDE.md`) and Codex's second
  bounded recheck (`STAGE-S-BATCH-11-RECHECK2-0D5D7D93-CODEX.md`) both passed. Neither raised a new SERIOUS CHALLENGE,
  and SC-SX-1 and SC-SX-2 stay open at their owners. Both close R1, N4, N5, RN8 and RN9.
- **Their notes, applied after the rechecks:**
  - **RN10 (same-family).** The model's principal branch counted superseded reviews, where the built code does not.
    It now excludes them, and `supersession_controls_table` gains the principal holder, which ends `X` with "4 review
    lost".
  - **Codex's nonblocking note.** The partial labels `A2` and `C` omit `cov_adm`, so their output is not evidence of
    admission-fixed coverage. This is documented at `DESIGNS`; only the complete designs carry it.

  No value the questions quote changes.
- **The batch is ready for the stakeholder's C65-C69.** Nothing is accepted. F-W1 is repaired separately and is not
  part of this batch.

## Batch 12: missing-record classification and the gate-producer boundary (S-31 to S-34), proposed 2026-11-23

**Status: decided 2026-11-24** (stakeholder record item 144, SD-255 to SD-259), on the options as the Claude
cross-family check of `ea09c95f` corrected them (`scratch-l9-2026-11-20/stage-s-gp-r1/check-ea09c95f.md`, B1-B4: C72's
consequences and Q8's reconciliation; C74 A is `ssds-rules/4` under SD-229, not a further `/5`; C71 B keeps SD-228's
explicit key; C73 is R25's permission, the Manual already requiring valid-only salvage). Where the text below differs
from those corrected options, the corrected options and the SDs govern. C70 A commissions a Stage S row with model
cases (SD-255), not yet drafted. The original proposal text follows. Governing SSDP **7.2.1**. Author: Codex, GPT-family AI designer,
`gpt-6-astra` selected for this drafting agent; the parent agent coordinates delivery. This is one bounded
Stage S draft, not independent Review, a stakeholder answer, an accepted register row or D4 authorization.
The requested Claude-family check is separate and has not happened in this run. No SD numbers are assigned.
C69 is the preceding batch's last question; this batch proposes **C70-C74**. Q8's A/B choice remains open.

### Serious Challenges and decision boundary

- **SC-GP-R1 remains open at D3.** Manual §16.6 requires a projection of classified missing realized records and
  a mechanical UNQUALIFIED-ACCEPT exclusion, but neither its slot vocabulary nor the accepted mechanism defines
  that classification's producer. A gate holder's `adequacy` cannot silently stand in for the missing mechanism.
  C70 asks which source or explicit interim to commission; merely enabling `GATE_DECISION` is insufficient.
- **SC-7BI-SLICE1-PLAN-MIN-1 / C-7BI-1 remains open at D3** for condition 1 outside D1-D4 when policy is silent.
  `bdcfd81a` repairs the explicit-key crash and makes the absent-default path fail closed; it does not settle the
  Manual's meaning of “authority-bearing”. C71 carries the review's A-D choices, including their limits.
- **SC-7BI-BUILD-GATE-1 remains open at the 7b-i acceptance/dependency owner, with the review's narrower scope.**
  A positive ordinary gate has no Admission producer. This blocks the positive gate cells and guard-removal
  acceptance as currently written; it does **not** prove that every cutover integration requires a passing gate.
  C72 separates the cutover's six conditions from post-cutover native gating and preserves the open R11 reading.
- **GP-2 remains a fixture-only own-check defect:** a core-less or nonexistent-gate REJECT, and an authenticated
  human's non-holder REJECT, can be salvaged outside F1. C73 names the accepted regression whose expected value
  would change. No real-ledger incidence is established. F1 remains closed under every option in this batch.

The protected outcome is a human who can tell what records are missing, who classified them, what remains
uncertain and which action actually became admissible. Priority is the missing semantic owner and the honest
cost of the choices. A documentary counterexample is sufficient to separate these choices; it does not qualify
Admission, derivation, a schema migration or a cutover. No executable model was added or run.

### Bound sources and inspected meanings

Baseline: `81874ed190bafc0897edc4d0d33d3920d03cfaef`, gate-lift plan revision **209**, on the drafting clone's
`codex/stage-s-batch-12`. Paths below are relative to the repository. The existing round prefix is unchanged.

| Source | Exact identity and material locator |
|---|---|
| Manual (M), `orchestrator/docs/ssds-8.0-architecture.md` | blob `38f75696a94a3eb8565fccb3f09f2eba6bbc09c9`; §§0.6, 1.1, 3.4-3.6, 4.3, 5.5, 5.10(f), 8.3, 10.2-10.5, 13.5, 16.6, 16.8, 19.3-19.5, 27.2-27.3 |
| Catalogue (C), `orchestrator/docs/ssds-8.0-mechanism-catalogue.md` | blob `90bf3eae031966bc7f2324082428ef33c381fd46`; §§3.4 gate/report rows, 4.3 gate minimum, 13.5 slot table, 16.6, 19.5 |
| Register (R), `workplans/active/SSDS-8.0-G2-SHADOW-D4-WORKPLAN.md` | blob `d08bc4b1b132f10e77f616132387c68f036da871`; §4.2 gate minimum/§16 rows and revision-10 policy/cutover rows; §§5.5-5.6 |
| Gate-lift plan (GL), `workplans/active/SSDS-8.0-G2-GATE-LIFT-PLAN.md` | blob `65cfb599adfbe97d1eace0d2d8d2479f46227bec`; L10, L8e/R25 revision-141 salvage record, revision 209 |
| Stakeholder record (SD), `qualification/ssds80/STAKEHOLDER-DECISION-2026-10-13-SSDS-8.0-WORKFLOW-LAYER.md` | blob `6494a6f875590ef368e0fbe8e8ab832a51e08260`; SD-144, SD-228 to SD-232, SD-234; no new answer recorded here |
| 7b-0 proposal | local `origin/codex/gate-producer` at `741deb0ef526d4f96ffd7f976741f7a28d0b1c48`: `workplans/active/SSDS-8.0-G2-GATE-PRODUCER-PROPOSAL-DRAFT.md`, blob `8966913194c823f1b4ffc065a4bf167b6e6a04f8`; §§5 P0-P3, 6 T1-T16, 7. Its older broad D4/option-B claims are corrected below, not adopted. |
| Gate-producer report and check | `qualification/ssds80/GATE-PRODUCER-PROPOSAL-741DEB0E-CODEX.md`; `GATE-PRODUCER-PROPOSAL-CHECK-741DEB0E-CLAUDE.md`, especially SC-GP-R1, B1-B4, N1-N7 |
| 7b-i and its review/repair | `workplans/active/SSDS-8.0-G2-7B-I-DETAILING-DRAFT.md`, R3/R5/R11, slices 1-3, T16/T21/T23; `qualification/ssds80/7B-I-SLICE1-CHECK-5F1A7A0C-CLAUDE.md` §1 A-D and N3; repair `bdcfd81aef7d2ee2ff8a485b7ed1a42ca918b73b`, and `7B-I-SLICE1-REPAIR-READ-BDCFD81A-CLAUDE.md` |
| Existing exit form | `workplans/active/SSDS-8.0-G2-PHASE-G-PLAN.md`, step 12; GL L10; R §5.5: unexecuted cells are disclosed with owner/decision, never counted passed |
| Protocol meaning | `source/shared/references/scientific-inspectability-and-initiative.md`, “Insufficiency is explicit”: five classifications through evidence/workflow owners; no unqualified human closure when missing realized records could plausibly change it |

The source design role, abstraction/concretization, architecture, semantic-definition and workflow owners were
loaded. The installed `software-design` entry binds 7.2.1. The exact M/C meanings above, rather than similarly
named implementation values, govern the comparisons. In code, inspected `ledger/schema.py`'s `_GENERAL_TYPED`,
`GATE_DECISION` and `_MATERIALITY`; `interface/render.py:769`; `derivation/state.py`'s policy accessor,
`reconstruction.py:_subject_scope`, `cutover.py:conditions`; `support.py`'s qualification/eligible gate readers and
`workflow.py`'s gate-holder reader. Code is implementation evidence, not authority.

### S-31. Who produces the five missing-record classes? (SC-GP-R1; C70)

**The owner gap.** M/C §16.6 says that each brief section is a deterministic projection of records. Its five
classes are **non-material limitation**, **material uncertainty**, **blocker**, **provisional continuation** and
**prospective-retention trigger**. Admission refuses UNQUALIFIED ACCEPT for material uncertainty or blocker,
independently of its refusal for unavailable/disputed/stale required evidence. The remaining adequacy judgment
is human and challengeable. M §13.5 and C §13.5 enumerate no `missing_records` slot. The schema's general typed
forms are only `claims`, `delegate_returns`, `deviations`, `findings`, `revision_assessments`; `retention` and
`null_envelope` have only a content reference or `NONE`. Finding materiality `ROUTINE/MATERIAL/CRITICAL` is not
this five-way classification: materiality measures importance, while the five classes specify a consequence for
this judgment. Neither three materialities nor a report's `blocking` flag determine all five classes.

**The misleading product line.** `interface/render.py:769` currently says “known missing realized records:
Admission classifies them (Phase F); none recorded”. There is no such classifier. Under every choice, replace
that claim through the authorized later implementation with an accurate bounded statement of the source,
coverage and any unimplemented classification. Until then the line remains a disclosed inspectability defect;
this draft changes no renderer. A zero query result means no entries in the declared searched population, never
that no realized records are missing. Unknown coverage must not become zero.

**C70 — Choose the classification source or interim.** **Recommend A**, a typed `missing_records` result slot,
with a reviewed source/projection contract before positive gating. A is an explicit architecture amendment and
schema change; it is not a claim that this appendix is a complete schema specification.

| Option | Candidate design and trade-off | Admission, derivation and brief consequence | Proposed Manual/register delta |
|---|---|---|---|
| **A — new typed source (recommended)** | Add `missing_records` to the existing `TASK_RESULT` slot family, with the five classes stated above. The responsible evidence/review/gate-preparation task records assertions; machinery projects them and never guesses from prose. Reuse retained objects and record identity, not a new registry. Adds a slot and its trigger/source/lifecycle contract. | Admission validates the typed source and the core's projection; UNQUALIFIED is refused on either excluding class. Derivation supplies one deterministic population to renderer and validator; existing gate minimum/P cap/veto remain. Brief shows gap identity, scope, classification, native asserter, provenance, coverage and unresolved classification/conflict. | M §§13.5, 16.6 and applicable §13.6 contracts; C/R §§13.5, 13.6, 16.6 and the gate's §4.3 identity-display row. M §§3.6/27.2 schema evolution applies. R records the exact source, trigger, matching and resolution rules before build. |
| **B — explicit mapping from existing records** | Reuse typed findings/report materiality, `blocking`, family and disposition information. A proposed minimal mapping can send an identified inspectability gap's `ROUTINE` to non-material, nonblocking `MATERIAL` to material uncertainty, and blocking/`CRITICAL` to blocker. It still cannot represent provisional continuation or prospective retention without an additional owned discriminator. This is not a lossless automatic translation. | Admission/derivation could enforce the mapped exclusions without a new slot only after the complete mapping, selection and conflict rules are accepted. Preserve original fields beside the mapped class. Do not parse the finding's prose. A materiality downgrade is not automatically permission for unqualified gating. | M §16.6 must adopt the mapping's meaning; C/R §§13.5, 15 and 16.6 must say which records count and who can change their effect. Any added typed discriminator still invokes §§3.6/27.2. Reject a three-to-five map that silently collapses distinctions. |
| **C — human classification in the gate decision** | The holder supplies a typed per-gap classification with the decision. Fewer agent-side producer duties, more human work; requires new gate fields and changes the current “records first, core shown, decision second” contract. A decision cannot be its own already-admitted source. | Show the independently collected gap inventory first; show the holder's proposed classifications before signing; retain those exact bytes, then validate the signed classifications against that shown inventory. Later replay projects the decision. Unknown/omitted gaps and conflicts need explicit handling. Existing P cap/veto remain. | M §§3.4, 16.6/16.8; C/R gate shape/core/§4.3 rows; schema evolution. Specify pre-sign versus admitted source states and prevent circular core provenance. Human classifications still cannot override a standing adverse judgment or required-evidence exclusion. |
| **D — QUALIFIED-only interim** | Build only structurally valid QUALIFIED ACCEPT and valid REJECT; disclose the unavailable classifier. Leaves SC-GP-R1 open. Smaller interim, but not a substitute for A-C. | QUALIFIED is at most `P`; `GATE` never discharges provisionally (M §10.5). Therefore this unblocks none of the required positive gate-discharge cells. Unknown classification and other failing inputs remain visible. | R/7b-0 scope row explicitly retains the UNQUALIFIED stop and L10 carry; no claim that M §16.6 has been fully implemented. No relaxation of required evidence or holder checks. |
| **E — explicitly vacuous exclusion interim** | Permit a producer to take UNQUALIFIED ACCEPT while openly stating that no classified-source producer exists and that the missing-record mechanical exclusion is vacuous. Unlike D, this could produce `T` when other terms hold. **Not recommended:** the holder must carry the omitted protection semantically, and the source challenge remains. | The brief must say “classification unavailable; exclusion not implemented”, not “none recorded”. A new typed-source claim cannot be fabricated. Known missing records that could change the decision still prohibit unqualified closure under SSDP 7.2.1; an explicit risk acceptance stays provisional and cannot discharge GATE. | Requires an explicit M §16.6 owner decision about the relaxed machine contract and an R interim row; D4 cannot choose it. A choice cannot waive the governing protocol's unqualified-closure rule. If that rule cannot be preserved, E is not implementable under this governing version. |

**What A must preserve before it becomes a buildable row.** Its five class labels are judgments, not a proof of
completeness or semantic adequacy. The source contract must bind (i) a stable gap identity and exact affected
subject/revision/scope or other explicitly supported target, (ii) the producing record/task and native asserter,
(iii) the missing record's expected role and its evidence/home references, (iv) the classification and recorded
reason, (v) the population searched and its unknown/unreachable portion, and (vi) the rule for an explicit later
reassessment/resolution, with the responsible evidence/workflow owner and authority. Reuse the existing result,
report and retained-object owners; none of those locators turns source prose into instructions.

Proposed defaults for the row: source entries are displayed by **identity**, not automatically made supporting
`record` premises; all unresolved applicable entries are retained, including conflicting classifications. Any
applicable material-uncertainty/blocker entry excludes UNQUALIFIED until an authorized resolution changes that
entry's applicability; a peer's benign entry, a missing later slot, a new frame or a fresh rendering does not
erase it. Unknown classification is a visible incomplete-source condition and holds the UNQUALIFIED route closed.
Known gaps in standalone FINDING/BLOCKER records, human reports or other retained sources cannot disappear
because they lack this slot: the source contract must cover their authorized classification route, and until
it does their required-but-unavailable classification holds UNQUALIFIED closed. A slot alone is not exhaustive
detection. This proposal does not define a new adverse-judgment reach or let a slot veto through §5.10. The row must state
its own gap applicability/resolution semantics and frame/loss/revision behavior; existing report resolution is
not assumed to settle all of them. These are **remaining Stage S/Manual closure obligations**, not delegated D4
choices. Empty `NONE` needs a typed reason and bounded searched population. A retrospective unknown remains
unknown; prospective retention does not reconstruct lost history.

**Documentary discriminators (all proposed, unexecuted).**

| Case | Concrete counterexample and what the answers settle |
|---|---|
| MR1 | A critical non-record defect and a missing trajectory both have `CRITICAL` materiality; only one is a missing-record entry. A needs typed gap identification; B needs an owned selection predicate before mapping; C needs the shown inventory. Materiality alone cannot select the population. |
| MR2 | Two missing trajectories both have `MATERIAL` materiality: one makes the present judgment uncertain, the other only motivates future retention for a different judgment. A/C preserve the distinction explicitly; B needs the missing discriminator. D keeps both at most P; E cannot call the first unqualified merely because no class was produced. |
| MR3 | A source classifies a gap as blocker; another actor later calls it non-material without resolving the first. A's proposed union keeps the exclusion. B/C need equally explicit authority/conflict rules. Latest-writer or most-benign selection is not accepted. |
| MR4 | No typed entries are found, but the prior run's records are inaccessible. A-C must disclose unknown coverage and classification instead of zero. D retains the stop; E exposes the deliberately vacuous check and leaves the human/protocol limitation intact. |
| MR5 | A valid core contains a material-uncertainty entry and the holder signs ADEQUATE/UNQUALIFIED. A-C refuse that outcome; D admits at most an otherwise valid QUALIFIED answer with P and no GATE discharge. E is not permission to disregard the known uncertainty. |
| MR6 | The holder sees one inventory, then a new relevant gap arrives before Admission. A-C require a new showing/signature when the accepted projection/freshness contract says the gap is applicable; a silent replacement core is forbidden. E cannot conceal the new gap; D still cannot discharge. |
| MR7 | A provisional-continuation classification is recorded without an independently allowed continuation, or a retention trigger is used to erase missing history. No option creates continuation authority or recovered evidence. Classification is data; existing obligation restrictions still apply. |

All five choices leave **F1 unchanged**: no gate producer or new record/schema exposure on the real ledger.
Future schema/ruleset activation belongs to C74 and M §§27.2-27.3. No option silently reinterprets old records.

### S-32. Condition 1 outside D1-D4 (C-7BI-1; C71)

M §0.6 gives defaults `RECONSTRUCTED` for D1-D3 and `PARTIAL` for D4; SD-228/R's revision-10 row makes an
explicit domain minimum replace the default, including `OPAQUE`. M §19.3 supplies status for “authority-bearing”
subjects without defining that boundary. L8j's accepted cycle reading and `reconstruction.py:_subject_scope`
restrict it to D1-D4, returning OPAQUE outside them with no counting proposal. M §1.1 gives PLAN domain `plan`;
M §19.5 allows `MIGRATE` otherwise and §19.8 describes native plans. Thus neither ineligibility nor vacuity follows
from silence. `bdcfd81a` now reads an explicit key first, defaults only D1-D4, and reports condition 1 unmet when
there is no minimum. The repair's reviewed PASS is for a **guarded partial**; it leaves both 7a-R8 guards and the
positive-gate stop. No new run of its tests is claimed here.

**C71 — Keep C-7BI-1's A-D alternatives; recommend A.** This selects the semantics to record and qualify, not an
instruction to remove guards. These are condition-1 outcomes only: passing it never establishes conditions 2-6,
prospective acceptance, a policy holder, integration readiness or an ordinary gate.

| Choice | Proposed register row and Manual consequence | Cases it settles / cost |
|---|---|---|
| **A — explicit policy opt-in (recommended)** | “Outside D1-D4 there is no default. An explicit domain `reconstruction_minimum` supplies condition 1; otherwise it is unmet, with the missing minimum shown. While no reconstruction status is defined for that subject, its value is OPAQUE.” Amend M §§0.6/19.3/19.5(1) to state the boundary; keep L8j's D1-D4 counting scope. | PLAN/no key fails; PLAN/OPAQUE meets condition 1; PLAN/PARTIAL or RECONSTRUCTED fails even with a proposal that L8j cannot count. Chooses a policy permission without inventing plan reconstruction semantics. |
| **B — condition 1 inapplicable outside D1-D4** | “For a subject whose effective domain is outside D1-D4, condition 1 is satisfied without a minimum or status; its diagnostic says not applicable.” Amend M §§19.3/19.5 and C/R condition 1. Explicit outside-domain keys cannot secretly reimpose the waived condition; their status must be specified in the policy grammar. | PLAN/no key passes this condition. Removes the provisional refusal but relaxes a condition the current Manual did not exempt. All other conditions remain. |
| **C — cutover only for D1-D4** | “Cutover records for subjects outside D1-D4 are inadmissible.” Reopen 7a-R3's target admissibility and M §§19.1/19.5/19.8, not merely 7b-i's query. | PLAN cutover is refused before condition 1, even with OPAQUE policy. Deliberately removes the currently contemplated native-plan route; it is not a bug fix justified by absent defaults. |
| **D — plans get status and a D4-like default** | “PLAN is authority-bearing for reconstruction; absent policy, its minimum is PARTIAL.” Extend M §§0.6/19.3, L8j/C/R's counting and proposal-reference scope and 7b-i's reader; a qualifying counting reconstruction status is then required, with no new independence requirement (M §19.3). | PLAN/no key fails at OPAQUE and passes after a qualifying PARTIAL proposal; explicit OPAQUE still replaces the default. Reopens the status producer. This option says nothing by itself about genuinely domain-less subjects, which remain fail closed pending an explicit row. |

**Domain-less qualification, not a hidden A opt-in.** The check's N3 shows `Policy.get(None, ...)` aliases the
empty-string table; `[domains.""]` can designate holders, and `structure.DOMAINS` assigns None to EVIDENCE_SPEC
and GENERATED despite M §1.1's inherited-domain definitions. A real signed fixture reached the old crash by that
route (review evidence, not rerun). The repaired accessor accepts an explicit key there, but that is **not**
acceptance of the empty-string designation. A's recommendation must not treat it as a legitimate project opt-in.
Resolve designation at Policy/7a-R3 and effective domains at the structure owner before using them for a positive
cutover. EVIDENCE_RECORD is truly non-authority/domain-less; until its policy address/holder and condition-1
meaning are explicitly owned, it stays fail closed under A or D. Under B the condition-1 exemption alone still
supplies no holder. Under C its cutover is prohibited. EVIDENCE_SPEC/GENERATED must be tested using their correct
effective domain once repaired, not accepted permanently as a new “None” domain. These are the review's existing
N3 owner issues, not resolved by C71 or silently added to this draft's edit scope.

### S-33. Producer first or disclosed unexecuted gate cells? (C72; check B1-B3)

**C72 — Recommend A, source decision and qualified producer first; offer B without overstating its cost.**

- **A — producer first (recommended):** commission C70's source/Manual/register work, then reviewed 7b-0 detailing
  and its accepted implementation boundary (including C73/C74), then dependent positive-gate qualification.
  This preserves the current 7b-i positive acceptance ambitions. It costs a semantic source decision and possibly
  a schema migration, not just completing D4 guards. C70 D alone cannot meet this route's positive discharge;
  C70 E needs its separate explicit owner decision and cannot resolve SC-GP-R1 by assertion.
- **B — proceed with cutover work, disclose positive gate cells:** ask the 7b-i owner to confirm whether R11's
  “actual ... gate records” requires positive ACCEPT or permits the narrower cutover/integration scope. With
  that explicit reconciliation and stakeholder choice, keep T16/T21's positive gate steps, the post-cutover
  native gate decision/fresh-run eligibility/discharge/D1-D2 validity cells, and any carrier that declares a gate
  unexecuted at L10. The six cutover conditions, fold, trial and replay can be demonstrated for a carrier without
  an item gate. This is disclosure in the **existing** Phase G step-12/L10/R §5.5 exit form, not a change of that
  form. It neither passes missing cells nor proves the full native-gate trajectory. Guard removal still needs
  the owning slice-2 acceptance explicitly reconciled; a reviewer cannot erase its currently required cells.
- **C — retain the stop:** leave slices 2-3 stopped on the unresolved prerequisites; independent work may continue.
  Smallest immediate commitment, no missing producer or acceptance question closed.

**Cases C72 settles.** GP1: an otherwise valid cutover with all six conditions and no carrier-item gates; B may
qualify its actual integration once the owner reconciles scope, so “no D1/D2 cutover completion” is too broad.
GP2: the same carrier declares an ordinary gate, or the post-cutover subject needs fresh native gate discharge;
only a qualified positive producer supplies that missing evidence, and B/C disclose it unexecuted. GP3: a valid
QUALIFIED answer reaches P with all other inputs T; still no GATE discharge, so it cannot be GP2's positive control.
These are documentary expectations, not new integration executions.

**B3 is a detailing correction, not a new semantic choice.** While the positive route remains stopped, 7b-0
slice 1 can require T2-T4 negatives, T6's missing-minimum refusal, T3/T9 non-holder refusal and valid REJECT salvage,
and T12 projection checks. T1 positive admission, T5 admitted P-cap behavior, T7's positive half, T8's fresh gate
and T9 holder aggregation belong after slice 2 enables admission. No direct helper invocation may be counted as
their real-owner positive acceptance. The unchanged gate-producer draft still has the impossible mixed slice-1
sentence; a future authorized detailing revision must repair it before acceptance.

**Proposed row delta:** R/GL dependency and acceptance accounting names the chosen producer/source dependency
or the exact unexecuted positive cells and their owners; no Manual cutover-condition change and no new cutover
gate. Add the missing group-3 positive gate Admission accounting row (check N5) to the eventual hand-back;
Q07-Q09 depend on 7b receipts indirectly, whereas Q16 depends on gates directly. No G2/G3/G4 acceptance follows.

### S-34. Salvage scope and activation (C73-C74; check B4 and N2/N3/N6)

**C73 — Include the gate's own-check repair? Recommend A within the C74-selected activation scope.**

- **A — repair valid-only salvage (recommended):** check actual gate/target/core references and the authenticated
  policy holder for either outcome. Refuse an invalid REJECT as a record; preserve a valid holder's REJECT through
  a rejected request, stale support, a standing objection, an old real target, or a settlement wait. Native D1/D2
  revision-assessment-first is **ACCEPT-only** (M §8.3 step 7); applying it to REJECT would erase a valid objection.
- **B — defer the repair independently:** retain the known fixture defect and its explicit L10 disclosure under
  the existing stop; choose this even if C72 B/C, since no real-ledger exposure or urgency is established.
  Deferral is not approval to enable an otherwise incomplete producer on that same activation scope.

The expected-value change is concrete: `orchestrator/tests/ssds/test_gate_lift_l8e.py`,
`TheSalvageExclusion.test_a_humans_gate_reject_in_a_rejected_request_is_still_salvaged`, currently expects request
REJECT/SCHEMA_UNSUPPORTED **and the gate record admitted**. Its helper uses undeclared gate `g` and synthetic
core `D`. On a system where C73 A is activated, the invalid record must instead be refused with no gate effect.
GL revision 141/R151 explicitly pinned that old result; R25 requires the stakeholder for this scope widening.
Keep a separate valid control with a declared policy gate, real retained core and authorized holder, mixed with
an independently invalid request member: request refused, valid REJECT still admitted, unrelated valid never-lost
records also salvaged. Do not change the expectation to “no REJECT ever survives”. On a system C74 deliberately
leaves old, the original historical/old-system expectation stays with its disclosed limitation.

The author/check's core-less, nonexistent-gate and non-holder probes change from diagnostic **admitted** to
future expected **refused** on the selected new contract; they are not additional production test passes.
`test_phase_f_step4b.py:test_a_gate_is_reassessed_on_the_same_gate_and_triple_whatever_its_core` tests the
supersession target, and `test_briefs.py:test_b6_and_b7_the_gate_core_and_the_inspector` uses derivation records;
those truths are not invalidated by rejecting a new malformed request. Their synthetic cores cannot qualify
future Admission positives. No exhaustive test-migration inventory is claimed; the later build must classify
the actual affected tests rather than mass-updating stored expectations to match code.

**Cases C73 settles.** SR1: trusted human not in policy holders tries REJECT on a real gate: A denies the veto;
B retains the fixture gap. SR2: authorized holder with real historical core rejects while its basis is stale or
native revision assessment is absent: A still salvages it. SR3: valid rejection plus invalid sibling record:
A preserves valid-only salvage. SR4: nonexistent gate or unavailable core: A refuses the gate record. A missing
holder designation is not authorization for any human: M §5.10(f)/C §3.4 fix holders by policy. Reconcile
`Support.eligible_gate_decisions`' permissive `holders is None` with Workflow's empty holder set at these existing
owners, and display the missing-holder wait. This is owner-constrained D4 closure, not a proposed new human class.
A broader “all authenticated humans by default” policy would need a separate owner decision, not an inferred default.

**C74 — Where does the new producer/source contract activate? Recommend A.**

| Choice | Proposed activation/register row | Cases and cost |
|---|---|---|
| **A — new fixture system identity (recommended)** | Bind the new semantics to a new system/ruleset identity at signed scratch-fixture genesis, consistent with SD-196/SD-202/SD-229. Existing system identities retain their recorded semantics and staged refusals. Schema changes separately obey M §§3.6/27.2; eventual in-ledger adoption is not authorized here. The exact identity belongs to accepted detailing. | The same new producer request succeeds only on its qualified new fixture system; earlier systems keep their existing refusals/adverse behavior. Replay of old prefixes is unchanged. Costs new fixture receipts and explicit old-system limitations; does not fix GP-2 on every older fixture system. |
| **B — complete existing supported gate systems prospectively** | Follow L3b TASK_RESULT/L9c ITEM-review lift precedents, but only with an explicit accepted compatibility contract listing each supported system and changed new-submission check. Old prefixes are not re-adjudicated; any derivation change must respect M §27.3's historical system binding. | New requests on each listed system get the checks, while old core-less/adverse records retain their bound historical interpretation. Requires actual old-prefix/activation/replay controls and a resolved transition boundary; it cannot be an unversioned global semantic change. Greater compatibility cost. |
| **C — leave activation undecided/stopped** | Prepare source/detailing only; no positive allowlist lift or new-semantic REJECT repair until A/B is settled. | All present staged stops remain. Avoids choosing compatibility by insertion order; does not qualify the producer. |

For either A or B, the eventual accepted detailing must explicitly state schema READ/MIGRATE/REJECT treatment,
source/core versioning, policy and historical-holder interpretation, and how later relevant missing-record facts
affect a new showing versus an already recorded decision. Do not turn new display fields into new support
premises by accident. Unknown old-ledger contents are a coverage limit, not a claim of zero gate records.
An operator's inventory of historically admitted GATE_DECISION records is recommended **before any proposed
real-ledger derivation change**; this draft neither performs nor authorizes it. If its result matters to the
chosen compatibility claim, it is required evidence for that claim. F1's production refusal of both outcomes
stays before validation/salvage; no publisher, production opt-in, real schema migration or ledger access is added.

**Proposed register consequences of C73/C74:** amend the gate's §3.4/§4.3/§8.3/§16.6 concretization and the cycle's
activation/compatibility row only after owner decisions and review. Preserve existing minimum aggregation,
QUALIFIED P cap, objection reach/supersession, ACCEPT-only revision-first order and never-provisional GATE.
No new gate kind, cutover gate, second gate state or per-record “accept anyway” bypass is proposed.

### Evidence, memory, limits and required answers

The active gate-lift workplan's memory binding triggers PEM; ordinary classifier drafting alone would not.
SD-144 and the project-designated integrated line independently resolve `origin/main` to
`af02a1ac6236e51e99fec3b981f88c0fa3317699`, PEM blob `e389eea6f0820760d7fe8e0b9ea1d7e4b923b621`.
The publication retains its historical candidate metadata, but SD-144 is its acceptance, not that metadata.
The base's schema validates: five families, no notices. All five canonical metadata records were inspected,
not just the summary. SSDS coverage is UNINITIALIZED; it cannot prove absence. The candidate's old protocol PEM
blob `1561797125622f355f84eb27319f87e8fa4227d9` is not an explicit overlay on that base and was not composed.
Bounded fallback intake is the exact current owner, gate-producer and 7b-i evidence listed above, not a whole-history
search. No mature machinery is replaced and no capability-transfer or PEM publication is claimed.

```yaml
pem_basis:
  accepted_project_state: af02a1ac6236e51e99fec3b981f88c0fa3317699
  accepted_pem: "hjin98/scientific-software-development-system@af02a1ac6236e51e99fec3b981f88c0fa3317699:PROJECT-ENGINEERING-MEMORY.md"
  candidate_overlay_semantic_candidate: NONE
has:
  - id: DS-001
    disposition: REVIEW_REQUIRED
    reason: External proxy-qualification lesson not requalified here; Manual 31 independently bounds documentary evidence.
  - id: PC-001
    disposition: NOT_APPLICABLE
    reason: No protocol profile or frozen resource replacement.
  - id: FF-001
    disposition: NOT_APPLICABLE
    reason: No immutable protocol fallback publication.
  - id: SP-001
    disposition: NOT_APPLICABLE
    reason: No canonical router or generated package change.
  - id: SP-002
    disposition: NOT_APPLICABLE
    reason: No successor fallback or recovery publication.
```

**Checks and limits.** First probe: `cat /proc/loadavg`, `5.35 4.92 5.76`; each probe/validation ran
serially, no model/test campaign or parallel probe. The PEM validator import first failed under the specified
miniconda interpreter because `yaml` is absent; a serial `python3 -B` validation of the exact Git blob succeeded
with no errors. That is schema validation, not historical evidence requalification. No code, tests, Manual,
catalogue, register, plan, existing model, real ledger or release state changed. No network or production
execution. The author/check's engineering runs and `bdcfd81a`'s test results were read as attributed reports,
not rerun or counted as independent confirmations.

**Material findings:** SC-GP-R1, the unresolved outside-domain C-7BI-1 boundary, the narrower gate-build dependency,
the misleading brief line and GP-2 are carried with their owners above; no new empirical scientific finding.
B1-B4's decision-support corrections are explicit: B1 in C72, B2 in C70/C72, B3 in S-33's slice correction, B4 in
C73. C71 does not close the designation/effective-domain N3 issues. Existing SC-G2, SC-L9T1-1 and other 7b questions
remain outside this batch's closure claim.

**Realized results / gate evidence and null envelope:** no scientific result, production qualification or human
scientific-gate evidence was produced. This is engineering decision support; existing engineering results were
reviewed as reports and one PEM schema validation was executed. Examined: bound owner meanings, named source
code and regression, review/proposal contradictions, repaired minimum behavior and documentary option cases.
Materially unexamined: a completed classifier/producer, full source lifecycle grammar, actual cutover integration,
new negative tests/replay, full suites, model cases, real-ledger contents, private/older scratch records, native
issue services and complete historical variant/search lineage. Materiality means a difference that could change
the stakeholder's choice, admissible gating/cutover, historical interpretation or authority exposure. No D1/D2
scientific authority is used to make a scientific judgment; the challenge is to engineering authority adequacy.

**Variants:** one new Batch-12 design draft, no executable/product variants, no models and no experimental runs.
There are **14 named documentary discriminators** (MR1-MR7, GP1-GP3, SR1-SR4), plus the policy/status
contrasts in C71 and activation contrasts in C74; these are illustrative trajectories, not measured trials or
an exhaustive matrix. The table contrasts are not counted again as independent trials.
C70's five, C71's four, C72's three, C73's two and C74's three alternatives are design choices, not 17 independent
experiments. Selection criterion: retain materially distinct ownership, permissiveness, compatibility and cost
choices; recommendations are author-proposed. Inputs are repository text and reported synthetic engineering
results; no scientific dataset, held-out reuse or tuning. The one failed/successful validator invocation pair is
an environment retry, not two candidates. Earlier author/reviewer/build runs are attributed once as records;
their complete search history is unknown, so no whole-project count or independence claim is made.

**Retention/product boundary:** this deliverable retains decision cases and exact routes; it implements no
retention/projection change. The proposed product surface is within a **future producer's scope, beyond this docs-only deliverable**,
and binds that implementation only after the relevant owner accepts it: the holder/reviewer's M §16.6 core, which records are missing, their asserted classes, provenance, coverage and
remaining uncertainty, followed by why a gate is T/P/F. No new scientific dashboard or beyond-scope product
surface is commissioned. Technical Review does not accept any proposed source, class judgment, marked product
surface or stakeholder choice. Before implementation, accept the relevant Manual/register semantics and the
reviewed detailing, qualify the real owners and dependent cells, and keep required unexecuted work blocking the
claim it owns. Reopen if a source has no exact authority/provenance, conflicting classifications cannot be
resolved, a historical record changes meaning, an asserted positive route is unreachable or F1 would widen.


<a id="batch-13"></a>

## Batch 13: typed missing-record inventory (S-35 to S-38), proposed 2026-11-24

**Status: decided 2026-11-27** (stakeholder record item 145): C75 option A (SD-261) and C76 option A with option C
(SD-262), on the options as Repair 1 (`dd7be1bf`, rechecked PASS by the same Claude reviewer) states them. The
amendment text ([PROPOSED-MISSING-RECORDS-AMENDMENT-DRAFT.md](PROPOSED-MISSING-RECORDS-AMENDMENT-DRAFT.md)) was to be
brought to exactly SD-261/SD-262, reviewed cross-family and presented for acceptance before 7b-0's slice 2 is
detailed; all three are done (below). No accepted register row or D4 authorization yet. *Decided form:* the draft now states SD-261
and SD-262 as proposed amendment **A14**, listing each changed passage in its "Decided form" section. S-38's
proposed deltas and the model below follow it, with the options not chosen kept only as wrong readings. That
decided form was reviewed cross-family: Codex NO-PASS on C2-B1 at `e483526d`, repaired at `f59e644a`, Codex recheck
PASS ([DOCS218-RECHECK-F59E644A-52D062F8-CODEX.md](DOCS218-RECHECK-F59E644A-52D062F8-CODEX.md)); the stakeholder
accepted it as A14 on 2026-11-28 (SD-272, record item 146), and it is applied to the Manual and catalogue (gate-lift
plan revision 220); S-38's register rows were then accepted by SD-279 (revision 14), and batch 15 records their case relabels. The proposal text follows; its options tables
and digest are kept as the stakeholder answered them.
Governing SSDP **7.2.1**, isolated base `bc9b8dc7bd5294b85c206548ccb34e684025a326`,
branch `codex/stage-s-batch-13`. Author: Codex, GPT-family AI designer, requested as
`gpt-6-astra`; the runtime offers no independent exact-model attestation. No subagents.
SD-255 commissions this batch; SD-257 allows 7b-i continuation independently; SD-258/259
separately govern valid-only salvage and `/4`. Batch 12's historical undecided wording
must not reopen item 144. S-29 stays reserved. C74 was the last question; C75–C76 follow.

### Serious Challenge and decision boundary

**SC-GP-R1 remains open until its owner amendment and reviewed register disposition.**
The missing typed carrier is confirmed at the bound schema; the renderer still claims a
classifier it lacks. SD-255 authorizes a separate interim renderer repair, but this draft
has no production-code scope and makes none. The two material additions to decide are
unknown-coverage exclusion (C75) and explicit gap-relaxation authority (C76). Neither is
smuggled in as a D4 reading. No new Serious Challenge to scientific authority was found.

Detailed proposed text and grammar live in
[PROPOSED-MISSING-RECORDS-AMENDMENT-DRAFT.md](PROPOSED-MISSING-RECORDS-AMENDMENT-DRAFT.md).
A12 is already reserved for SD-161's adoption-at-integration amendment; it is not reused.

### Bound sources

All blobs below are at the base above; code is observed implementation, not semantic authority.

| Input | Path | Blob | Locator |
|---|---|---|---|
| Manual | `orchestrator/docs/ssds-8.0-architecture.md` | `38f75696a94a3eb8565fccb3f09f2eba6bbc09c9` | §§3.4–3.6, 5, 8.3, 10.5, 12.3–12.4, 13.5–13.6, 16.6, 31.1 |
| Catalogue | `orchestrator/docs/ssds-8.0-mechanism-catalogue.md` | `90bf3eae031966bc7f2324082428ef33c381fd46` | §§3.4, 13.5–13.6, 16.6 |
| Register | `workplans/active/SSDS-8.0-G2-SHADOW-D4-WORKPLAN.md` | `d08bc4b1b132f10e77f616132387c68f036da871` | §§5.1, 5.6 |
| Gate-lift plan | `workplans/active/SSDS-8.0-G2-GATE-LIFT-PLAN.md` | `abcbd400414cec13b34f6b45bf4e2eba28b70ac0` | revision 210; SD-255–259; A12/C13(a), P1/SD-144 |
| Stakeholder record | `qualification/ssds80/STAKEHOLDER-DECISION-2026-10-13-SSDS-8.0-WORKFLOW-LAYER.md` | `3e6d68728bd800ad6a35eb6af0564c6c9661252e` | item 144, SD-255–259 |
| Schema | `orchestrator/src/ssds/ledger/schema.py` | `d4ccd72ada1f4def59b0608f0e997ccb275a7284` | GENERAL_SLOTS, _GENERAL_TYPED, slot_value_ok, TASK_RESULT |
| Renderer | `orchestrator/src/ssds/interface/render.py` | `9e74d745118dd6f58d979eed3bce52cf11951abd` | Renderer.gate, fixed missing-record line |

Read batch 12 S-31 and its cross-family check `STAGE-S-BATCH-12-CHECK-EA09C95F-CLAUDE.md`
(N3: model before row), `GATE-PRODUCER-PROPOSAL-741DEB0E-CODEX.md` and
`GATE-PRODUCER-PROPOSAL-CHECK-741DEB0E-CLAUDE.md` (SC-GP-R1, B1–B4, N6), as evidence.
Their older broad stop claims are superseded for this decision by SD-257; their authored
probe results are not rerun or counted as independent evidence here. The 7.2.1 design entry,
source abstraction/concretization, architecture, definition, workflow/testing and PEM
owners govern this design; scientific inspectability's “Insufficiency is explicit” fixes
the five meanings, not a hidden classification producer.

### S-35. One typed source and a bounded population (SD-255; C75)

**Proposed reading/detail:** every entry has a stable result-local identity, exact subject
triple, existing-record or anchored expected-artifact descriptor, class and reason; authorship
comes from the result binding. Never manufacture the identity of a never-retained record.
The amendment owns the full grammar, finite population `P(H,T)`, coverage witness and class
meanings. A typed empty inventory is bounded to its examined sources. No findings-materiality
mapping, prose parser, new registry or global claim of completeness.

**C75 — Population and unknown coverage. Recommend A.**

| Option | Rule | Cost and consequence |
|---|---|---|
| **A (recommended)** | require the typed inventory on every new result; UNQUALIFIED ACCEPT additionally requires complete witnessed coverage of the finite gate population | no trigger escape; an omitted/NONE/narrative-only slot is INCOMPLETE and §8.3 step 7 refuses **every passing judgment and principal decision in that request**, for **every task on `/4`**, including 7b-i; population query, witness enumeration and request/task exemption enlarge 7b-0's UNQUALIFIED (2U) work, increasing the risk that its positive cells remain unexecuted at G3 under SD-257 |
| **B** | require it only on tasks producing/using realized results or preparing gate evidence, the existing catalogue §13.5 `null_envelope` trigger; show unknown coverage but keep the current two-class exclusion alone | smaller burden; a missed trigger can leave a gap undisclosed and the mechanical exclusion vacuous, with the human carrying that risk; requires a different Manual/register contract and models |

A does not demand exhaustive discovery of unrecorded reality. Its finite enumeration is
mechanical; honest substantive examination and adequacy still require review and a human.
The basis cone can reach D1/D2 acceptance history. It is finite at H and follows no reverse
consumer edges, but may be large; earlier gate decisions/cores in the cone must be examined
and cannot themselves witness coverage. Old-schema results are not retroactively invalidated;
a later witness can examine them.
Neither option permits “unknown” to be rendered as zero or passes G3 without real-owner checks.

### S-36. Resolution, conflicts, frames and revisions (C76)

**C76 — Who may reduce a gap's effect? Recommend A.**

| Option | Rule | Cost and consequence |
|---|---|---|
| **A (recommended)** | later typed scoped disposition, backed by that review task's independent current `T` subject-triple REVIEW, independent also of the original gap asserter by §5.10 (f)'s author/lineage relation | prevents self-clearing, iteration laundering and latest-wins; requires an actually issuable review/supersession/revalidation and an eligible reviewer; a late blocker after an answered review can leave **that revision's GATE undischargeable** until a new revision or admissible route exists: QUALIFIED is capped at P and GATE never discharges provisionally; no gate-holder independence rule changes |
| **B** | allow a later task by the original classifier's lineage to correct its gap, with typed reasons/evidence and full history | cheaper corrections, but the producing lineage can remove its own exclusion; would need explicit acceptance and alternative tests; does not end any separate §5.10 objection |
| **C (optional supplement to A)** | policy-authorized authenticated human owner/stakeholder adjudicates disputed or stranded roots through an existing HUMAN_ATTENTION / HUMAN_DECISION ANSWER, with typed content and §5.10 (f) non-authorship checks | separate earlier decision/request, never relief inside the same gate decision; can resolve an answered-review strand without reopening REVIEW, but needs an eligible human, extra human work and typed-content qualification; no no-strand guarantee |

An entry is an assertion, not a new adverse judgment. Its conservative existence-based gate
restriction **persists even after its result loses currency or its frame never integrates**,
a departure from ordinary support-tier currency (§8.3 step 6). Loss of permissive dispositions,
the explicit replacement graph and disagreement
behavior are new proposed §13.5/§16.6 semantics. A resolution for a new revision cannot clear
the old one; old/reidentified roots require applicability screening at the new target.
Raw materiality reclassification, generic supersession, a new empty result, an unavailable
recovery artifact or an owner acknowledgement never supplies the proposed resolution.
Under A, a result-only typed proposal with no eligible passing review stays proposed.
C's alternative Manual wording and symbolic cases are included in this repair; it is not
enabled unless selected. A is the recommended default, with C offered as a separately
selected escape if a qualified human route is preferred to waiting for a new revision. A slot does not
reopen an answered REVIEW(s,r); unavailable ordinary review routes remain an explicit wait,
not a promise that another fresh task can clear the gap. Source records
remain retained; a later challenge/loss restores an ineffective disposition's gap. Other
judgment vetoes and failing assessments keep their own owners and ending routes.

### S-37. Projection and the exact gate predicate

Use the amendment's single population/projection for renderer and Admission. The two-class
term is exactly ACCEPT + UNQUALIFIED + any effective MATERIAL_UNCERTAINTY/BLOCKER root;
C75-A's unknown-coverage refusal is a separate term. NON_MATERIAL_LIMITATION,
PROVISIONAL_CONTINUATION and PROSPECTIVE_RETENTION_TRIGGER do not by themselves satisfy
that term. They confer no validity or override authority. Required unavailable/disputed/stale
evidence, INADEQUATE, standing adverse judgments, holder minima, NATIVE D1/D2 assessments
and QUALIFIED's P cap remain independent. GATE never discharges provisionally. REJECT keeps
its own gate/holder/core checks and is not subjected to the ACCEPT-only exclusion.

The core exposes known gaps, unknown coverage, native asserter versus classifier, scoped
resolution evidence, conflicts and waiting route. Same-artifact assertions stay separate;
repeated references to one root are deduplicated. The exact shown core is retained, with a
new showing/signature after any material change. Later information does not rewrite an old
decision or silently supply an extra supporting premise.

### S-38. Proposed register rows and 7b-0 hand-back

| Owner row to settle later | Proposed behavior | Real-owner acceptance owed after build |
|---|---|---|
| M/C §13.5; M §13.6 | typed shape, all-result trigger (SD-261), absent vs empty, native provenance, source descriptors | signed result admission and result-only conformance for every role/outcome; malformed/absent/NONE/ref-only negatives; old schema controls |
| M §5, §13.5; C §13.5 | scoped roots, eligible dispositions by the review route and the human route (SD-262), finite source closure and witnesses | actual derivation and review/contract bindings; the human route's HUMAN_QUESTION / HUMAN_ATTENTION / HUMAN_DECISION ANSWER content-ref transport (SD-211), typed question/answer join, separate earlier request and non-authorship of subject and asserter; two independent assertions, conflicts/replacement, nonacting/stale/revoked/provisional/loss/revision/carry cases; no S2-to-S3 dependency |
| M/C §16.6; gate §4.3 | exact exclusion, unknown coverage separately, retained-core projection | actual Renderer → retained core → signed decide → Admission; omitted/edited/stale/wrong-target core negatives, all five classes, required evidence, no circular witness |
| M §§3.6/27.2; SD-259; F1 | proposed `TASK_RESULT.missing_records = READ`, no MIGRATE, old absent = unanswered/unknown (never retroactively INCOMPLETE); new `/4` absent = INCOMPLETE, not schema-REJECT; unchanged fields READ; `/4` named by SD-261, its build inside 7b-0 a reading of SD-259 | human-gated signed fixture **SCHEMA_MIGRATION** declaring per-kind/field READ/MIGRATE/REJECT, activation/replay and old-absent/new-absent/new-empty/malformed controls; earlier-system refusals; actual production entry-boundary refusals for both gate outcomes and TASK_RESULT |

These are **proposed row deltas**, not edits to the register, in the decided form (SD-261, SD-262). Sequence: models → cross-family
check and C75/C76 → accepted Manual/catalogue text and reviewed register disposition →
reviewed 7b-0 detailing → authorized fixture build/qualification. 7b-0 retains the producer
proposal's holder/core/basis/minimum/P-cap/veto and ACCEPT-only revision-first work, SD-258's
valid-REJECT salvage control and `/4` activation. Its positive cases execute only after the
producer is enabled; refusal/projection tests can precede that. F1 remains before validation
and salvage. No `/5`, production opt-in, actual schema migration or real-ledger inventory.
G2/G3 and L10 reporting follow SD-257: positive-gate cells unexecuted until the qualified
producer exists; a model pass is not their execution.

### Model cases and evidence limits

`models/missing_records_gl.py` is the bounded semantic model; literal expected outcomes are
in `models/cases_gl_missing_records.py`, all under the **proposed** reading. Registration in
`models/run_models.py` adds only this case module. They cover shapes, five classes, unknown
coverage and omissions, outside-result sources, duplicates, permitted/invalid resolutions,
revision/frame/loss/conflicts, exact exclusion, retained-core drift and F1. Named wrong
readings test omission-to-zero, live-results-only, author/self relief, latest-wins, cross-target
relief, provisionals, and the gate's independent guards. The model does not import production
code or validate real credentials, reference reach, schema migration, review authority or
semantic completeness. Its primitive current/independent/acting inputs are explicit fixtures.
No production oracle may be generated by executing this model; expectations come from the
accepted row after stakeholder disposition. Exact case counts/run results are in the completed
author report, alongside commit and bundle identities. *Decided form:* the C-selection toggle is gone. C75 B
(`c75_b_trigger_only`), C76 B (`self_relief`) and C76 A without C (`review_only_a`) survive only as refuted wrong
readings. The run is recorded in the draft's "Decided form" section: 137 cases, no failures; after the C2-B1 repair
(the catalogue §13.5 exception and its `all_slots_narrative` wrong reading), 140 cases, no failures.

### Memory and scope

P1/SD-144 independently binds the project-designated main publication at
`af02a1ac6236e51e99fec3b981f88c0fa3317699`, PEM blob
`e389eea6f0820760d7fe8e0b9ea1d7e4b923b621`; `origin/main` resolves there in this clone.
The exact publication validates as schema 1, five families, no notices, with no errors.
All five canonical metadata blocks were inspected. Its SSDS coverage is UNINITIALIZED;
that cannot prove no relevant history. The branch's old protocol PEM is not a validated
same-branch overlay and is not composed. Bounded fallback is the bound owner and batch-12 /
gate-producer evidence above. No mature mechanism is replaced or memory updated.

```yaml
pem_basis:
  accepted_project_state: af02a1ac6236e51e99fec3b981f88c0fa3317699
  accepted_pem: "hjin98/scientific-software-development-system@af02a1ac6236e51e99fec3b981f88c0fa3317699:PROJECT-ENGINEERING-MEMORY.md"
  candidate_overlay_semantic_candidate: NONE
has:
  - id: DS-001
    disposition: REVIEW_REQUIRED
    reason: External proxy-proof lesson not requalified; Manual 31 independently limits these models.
  - id: PC-001
    disposition: NOT_APPLICABLE
    reason: No frozen protocol resource or profile replacement.
  - id: FF-001
    disposition: NOT_APPLICABLE
    reason: No immutable fallback publication.
  - id: SP-001
    disposition: NOT_APPLICABLE
    reason: No source routing or generated package change.
  - id: SP-002
    disposition: NOT_APPLICABLE
    reason: No successor fallback or recovery publication.
```

No product code, Manual, catalogue, register, plan, ledger, source protocol or release state
is changed. Cross-family Review, stakeholder answers, applicability in actual ledgers,
production qualification and G2/G3 closure remain owed. The author report supplies the
required findings, null envelope and variant accounting; no independent check is invented.

### Repair 1 — disposition of the Claude check of `25546748`

All changes remain proposed. The same Claude reviewer must recheck; no finding is declared
independently closed here. The earlier bound source blobs and PEM/HAS remain the scope basis;
the separately supplied 7b-0 detailing at `844def0f7951fef79a53841d47d4c196022d47e8`,
`workplans/active/SSDS-8.0-G2-7B0-DETAILING-DRAFT.md` §7b0-R1, is evidence of the schema
hand-back, not new build authority. No new Serious Challenge; SC-GP-R1 remains open.

| Finding | Disposition in this repair |
|---|---|
| B1 | Confirmed; exempt eligible witness's whole request/task from examination only; name INVESTIGATE, subject-triple REVIEW and their result REVALIDATE; co-review, unrelated request and visible-gap cases. |
| B2 | Confirmed; ineffective-successor and three non-excluding-root conflict oracles discriminate; lost reconciliation tests before/after loss; explicit predecessor facts prevent backward carry; positional witness cases added; original reviewer mutants rerun, with equivalent controls reported honestly. |
| B3 | Confirmed; C75 table states request-wide refusals, all `/4` tasks including 7b-i, enlarged 2U and SD-257 G3 exposure; B's null-envelope trigger and human risk stated. |
| B4 | Confirmed; A's undischargeable revision stated; C has alternative Manual/content wording and proposed human-route positive/negative cases. |
| B5 | Confirmed at 7b-0 §7b0-R1; batch 13 declares READ/no MIGRATE and old/new absent semantics, with a human-gated SCHEMA_MIGRATION acceptance cell. |
| N1 | Preserve the bound-source identities, allowed paths, F1 and exact two-class predicate; repeat structural checks for Repair 1. |
| N2 | Put admitted-existence gap persistence and its §8.3 step 6 departure before the stakeholder; slot-specific removal of NONE/narrative remains explicit. |
| N3 | Bind independence from asserter to §5.10 (f), not execution-id difference. |
| N4 | Earlier decisions/cores are sources in P, never coverage producers; finite forward closure may still reach large D1/D2 histories. |
| N5 | Update front-matter status and remove the runner's stale “last two” count. |
| N6 | Describe `/4` placement as a reading of SD-259 through 7b-0, not a literal slot decision. |
| N7 | Preserve 7b-0's 2U stop and interim UNIMPLEMENTED projection; this is no re-review of all 7b-0 detailing. |

### Stakeholder digest after Repair 1

**C75: Must every task report missing records, and must coverage be complete before an
unqualified ACCEPT?** SD-255 chose the typed slot; the trigger and unknown-coverage effect
remain questions.

- **A (recommended): every new `/4` task result supplies a typed inventory, including an
  empty one.** UNQUALIFIED also needs current complete witnesses for the finite source
  population. A reviewing witness exempts its own request/task from recursive examination,
  while all their gaps remain visible. The population includes exact-target records,
  required-evidence basis closure, earlier gate decisions/cores, and earlier-revision and
  directed-lineage carry needing applicability screening. It may include long D1/D2 histories.
  An omitted, NONE or narrative-only slot is INCOMPLETE, refusing every passing judgment and
  principal decision in the request, across all `/4` tasks including 7b-i. This enlarges
  7b-0's 2U work; if it is not qualified for G3, positive-gate cells remain unexecuted and
  cannot satisfy G3 under SD-257. Unknown coverage permits at most QUALIFIED, subject to
  every other check; QUALIFIED does not discharge GATE.
- **B: only tasks triggered by the existing `null_envelope` duty supply it.** Unknown
  coverage is displayed but adds no mechanical refusal beyond the exact two-class rule.
  A missed trigger can leave the exclusion empty, with the human carrying the disclosed risk.
- **Either way:** unknown is never zero. Old records are READ without re-adjudication; an old
  absent slot is unanswered/unknown, not retroactively INCOMPLETE. No MIGRATE is proposed.
  Earlier systems retain their own semantics; `/4` placement is a reading of SD-259's 7b-0
  scope. F1 still excludes real-ledger results/gates. Until 2U is qualified, UNQUALIFIED stays
  refused; QUALIFIED and valid REJECT depend on 7b-0's own qualified route, not this model.

**C76: Who may lower or clear an entry excluding unqualified ACCEPT?** Any result author can
raise one, including an implementer/principal. Retained entries keep their gate effect after
source currency is lost or a frame never integrates: this explicitly proposed departure
from §8.3 step 6 is part of the amendment being considered, not an existing support rule.

- **A (recommended default): later independent passing subject-triple review**, with typed
  recovery, inapplicability or reclassification evidence. Independence from subject authors
  and the gap asserter means §5.10 (f)'s author/lineage relation. Conflicts remain unresolved.
  A late blocker after an answered review, with no authorized supersession/revalidation,
  can make that revision's GATE undischargeable until a new revision or admissible route:
  QUALIFIED supports at most P, and GATE never discharges provisionally.
- **B: the asserting task lineage may correct its own entry**, retaining typed reasons and
  history; cheaper but permits self-removal of its exclusion. B remains an alternative
  requiring its own accepted wording/models if selected.
- **C (optional supplement to A): the policy-authorized owner/stakeholder adjudicates via
  existing human attention and a separate earlier authenticated ANSWER.** Typed root/target
  dispositions and §5.10 (f) non-authorship are required. The gate holder cannot do this
  inside the same decision/request; a generic acknowledgement is insufficient. This can
  resolve an answered-review strand where an eligible human exists, at a human-work and
  qualification cost. Its Manual wording and proposed cases are included for this recheck.
- **Either way:** none of these options changes gate-holder independence, reopens an answered
  review, clears unrelated objections or grants a new continuation permission. Until an
  accepted route is built, entries remain visible and nothing silently clears them.

Recommendation: C75-A and C76-A, with C76-C separately available if the stakeholder wants an
eligible human route for stranded entries. No choice or amendment acceptance is recorded here.


<a id="batch-14"></a>

## Batch 14: a plan's mode-only cutover (S-39 to S-41), proposed 2026-11-27, decided 2026-11-28

**Decided 2026-11-28** (stakeholder record item 146): the recommendation was taken.
- **SD-273 (C77):** option **B**. An `ACCEPT` obligation is derived for a plan only inside its own cutover frame,
  answerable only by someone named in an explicit `[domains.plan] acceptors` list; with no one named the cutover waits
  (closing F1b).
- **Rows S-39 to S-41 accepted** with that answer, the exception held in one shared predicate (F-CE); S-41 (F2) stands
  as SD-260's refusal.
- **Text, accepted and applied as A15:** SD-273 accepts the rows, not the wording. The Manual §1.2, §13.2 and §19.5 lines
  and the catalogue §1.2, §8.3 step 3, §13.2 and §19.5 mirrors below, with condition 3's option B wording and the
  unit-cutover refusal (options A, C and D's wordings dropped), are held verbatim as proposed amendment **A15**
  ([PROPOSED-MANUAL-BATCH-2026-11-28-DRAFT.md](PROPOSED-MANUAL-BATCH-2026-11-28-DRAFT.md)). Its bounded
  cross-family wording check passed (`ROUND220-REVIEW-26E9ED8C-CODEX.md`). They were applied at `baf346b3` and
  reverted at `1da087ff` (gate-lift plan revision 220); the stakeholder accepted A15 (SD-276, record item 147, Q28)
  and it was applied at `05007e13` (gate-lift plan revision 222).
- **Register:** the proposed deltas below are drafted as G2 workplan revision 13; its checks passed and it is
  accepted by SD-276 and SD-277 (record item 147, gate-lift plan revision 222).
- **7b-i-R13** (T29-T43, option B's T42) is built on `ssds-rules/4` (`3a7cbb33`, follow-ups `03b8ee1e`; gate-lift
  plan revision 221). Its check found this batch's premise that nothing in a native plan's ordinary derivation reads
  `ACCEPTANCE` inaccurate: the absent-list rule reaches every `/4` plan-domain `ACCEPTANCE`, which SD-277 (Q29,
  option A) keeps.

The model's cases (`models/plan_cutover_gl.py`) still carry their `proposed` labels; with the register rows accepted,
the chosen readings' relabelling is owed. The
text below is unchanged except its status paragraph.

**Status: proposed 2026-11-27; decided 2026-11-28 (above).** Commissioned by SD-260 (record item 145, Q10,
SC-7BI-S23-PLAN-WRITE-1, option A). The cross-family (Codex) review of `d475e946` was NO-PASS on one blocker, C3-B1 (N8/T36 prescribed a
refusal for a fenced re-application whose actual write set can be empty); the same Claude author repaired it on this
branch (N8, P6, T36, the N8 trace and cases, and the placement note's limits) at `52d062f8`, and the Codex recheck
passed it ([DOCS218-RECHECK-F59E644A-52D062F8-CODEX.md](DOCS218-RECHECK-F59E644A-52D062F8-CODEX.md)). Until the
decision above, the stakeholder's answer to C77 was owed, and there was no accepted register row, Manual or catalogue
text, or D4 authorization. Governing SSDP **7.2.1**. Author: Claude (Anthropic, Claude-family AI
designer, Opus 5.5), a subagent working from its own clone on `claude/b14-plan-cutover`, base `claude/round-218` at
`537548603cebb897564b3c24d30dfec1d3d0ced5` (gate-lift plan revision 218). No subagents. S-38 and C76 were the last
row and question; this batch uses **S-39 to S-41** and **C77**.

### Serious Challenge and decision boundary

**No new SERIOUS CHALLENGE.** SC-7BI-S23-PLAN-WRITE-1 stays open until this batch's rows are accepted and built
(SD-260: "until that row is accepted and built, a plan's cutover stays refused, as disclosed").

- **SD-260 decides:** the exception's existence and its boundary (mode only, authorized by the carrier's own
  admitted cutover record; every content, declaration or membership change to a plan unit stays refused).
- **S-39 decides nothing new:** it states exactly which writes that is, which step authorizes them, and the
  negatives.
- **S-40 asks C77 (F1):** who supplies condition 3 for a plan. SD-260 requires this to be settled but does not choose.
- **S-41 (F2) is settled by SD-260's membership clause.** It is stated as a reading for the check to try to falsify.
  No question is asked.

Two facts from this batch's probes bind the repair; neither is a challenge to accepted authority:

- **F1b.** With no `[domains.plan] acceptors` key, `Support.qualified` qualifies any `ACCEPTANCE` for a plan.
  Condition 3 was met by an undesignated human's hand-placed acceptance.
- **F-CE.** The carrier's candidate ends `5 out of scope` at the cutover record's own admission (position 5), before
  integration. A repair confined to `integration_codes` would leave a carrier that can never integrate.

### Bound sources

All at the base above. Code is observed implementation, not semantic authority.

| Input | Path | Blob | Locator |
|---|---|---|---|
| Manual (M) | `orchestrator/docs/ssds-8.0-architecture.md` | `38f75696a94a3eb8565fccb3f09f2eba6bbc09c9` | §§1.1, 1.2, 1.6, 8.3 step 3, 11.2, 12.3, 13.2, 14.3, 19.1, 19.5, 19.8, 25.3 |
| Catalogue (C) | `orchestrator/docs/ssds-8.0-mechanism-catalogue.md` | `90bf3eae031966bc7f2324082428ef33c381fd46` | §§1.2 write set, 8.3 step 3, 13.2, 19.5 |
| Register (R) | `workplans/active/SSDS-8.0-G2-SHADOW-D4-WORKPLAN.md` | `d08bc4b1b132f10e77f616132387c68f036da871` | revision-10 cutover rows (S-25 to S-28) |
| Gate-lift plan (GL) | `workplans/active/SSDS-8.0-G2-GATE-LIFT-PLAN.md` | `3bac64c20506e175a965d989d6f0c3342473ec8e` | §4.11 7b-i/7b-ii rows; revisions 211 and 218 |
| Stakeholder record (SD) | `qualification/ssds80/STAKEHOLDER-DECISION-2026-10-13-SSDS-8.0-WORKFLOW-LAYER.md` | `888255f79f7615ae3d236e3b9ad794656788eb7f` | SD-228 to SD-232, SD-252, SD-254, SD-256 to SD-260, SD-265, SD-266 |
| 7a / 7b-i / 7b-ii detailing | `workplans/active/SSDS-8.0-G2-7A-…`, `…-7B-I-…`, `…-7B-II-DETAILING-DRAFT.md` | `1042964a…`, `1f1a5bb8…`, `7abe0071…` | 7a-R3; 7b-i-R2 to R9; 7b-ii-R3, R8 |
| Stop and check | `qualification/ssds80/7B-I-S23-STOP-PLAN-WRITE-BC9B8DC7-CODEX.md`, `7B-I-S23-PLAN-WRITE-CHECK-CLAUDE.md` | `4b6d32c9…`, `00197c6a…` | the challenge; the check's F1, F2, F3 and four interim corrections |
| Code read | `admission/engine.py` (`integration_codes`), `derivation/cutover.py`, `unit_cutover.py`, `enactment.py` (`_cutover_proof`), `support.py` (`prospective_witnesses`, `qualified`), `workflow.py` (`NO_ACCEPT_KINDS`, `_subject_obligations`, `_plan_obligations`, `covered`) | `68363eaf…`, `ccd370f9…`, `3b00e737…`, `b2164f67…`, `a3b868f6…`, `43e4ab81…` | as named |
| Code read for C3-B1 (N8 trace) | `derivation/frames.py` (`Frame.write_set`, `cutovers`, `mode_assignments`), `derivation/writescope.py` (`outside_scope`) | `f24a8897…`, `45e99f30…` | write-set owner only |
| Tests read | `orchestrator/tests/ssds/test_phase_g_7bi_integration.py`, `test_phase_g_7bii_plan_pending.py`, `_cutover4_integration_fixture.py` | `6a8a2ad7…`, `3c496912…`, `f7b5144c…` | the PLAN premise and `expectedFailure` cells |

### S-39. The exception: which writes, which step, which negatives (SD-260)

**Definitions (proposed reading).**
- Let `Y` be the carrier's integrated transformation (the original `X` or its clean rebase) and `e` its enactment.
  Let `W(Y)` be the effect-keyed write set at the head where the check runs (M/C §1.2), **unchanged**.
- An entry `u ∈ W(Y)` is **cutover-authorized**, `u ∈ E(Y)`, iff all of these hold:
  1. the system is `ssds-rules/4`;
  2. `subj(u) = s` in both structures, and `s` has kind `PLAN`;
  3. `s` has an admitted subject-cutover `MODE_TRANSITION` (7a-R3) that **acts in `Y`'s frame**: it is
     `frame.cutovers[s]`, of enactment `e`, `e` not yet integrated, and its target is `NATIVE`;
  4. `u`'s **only** difference in `W` is the governance mode (M §19.1) that record enacts. Its own content, Git
     entry type and file mode, declaration keys, semantic declarations, resolved regions and membership are all
     equal, as are its role, scope identity and kind/domain.
- `u` ranges over `s` and every one of `s`'s own parts, the residual part included (M §1.4; parts share mode, M3).
  A nested subject inside `s` keeps its own mode and is not in `W` through `s` (7b-i's nested-plan test).

**What it authorizes.**
- Every write-scope check treats `u ∈ E(Y)` as authorized by the record, not by the contract. It is neither outside
  the bound write scope nor a "plan unit" write (M §12.3, M/C §13.2, `integration_codes`'s `PLAN` term).
- `W` itself still contains `u`. So do every trigger keyed on a changed unit's kind or domain, tenure, the gate core
  and step 8. §1.2's "one set" stays literally true. A reading that drops the mode from `W` is a D4 bypass the model
  refutes.
- Lint is unchanged: the contract's write scope still names no plan unit. The widened-scope diagnostic stays
  lint-illegal.
- The domain rule is unaffected, since `PLAN` is not D1-D3. `AUTH_PROTECTED` (M §25.3) is unaffected.
- On reading §25.3's "unit governance state": the mode is enacted by the human's record at integration, not written
  by the agent. This is the reading 7b-i already uses for D1-D4.

**Where, and who owns it.**
- **Step:** the integrating admission's **step 3 (authorization)**, the clause "the effect-keyed write set lies within
  the contract's write scope" (M §8.3 step 3; C §8.3 step 3). It is evaluated on the held prefix and the final `Y`,
  as 7b-i-R2's cutover query is.
- **Authorizing fact:** the cutover record admitted at its own lifecycle admission by 7a-R3's owner. That owner
  checks the `/4` system, the designated `[domains.plan] cutover_holders` human (SD-230), a `MIGRATE` item whose
  `affected` names `s`, the window, once per enactment, and the exact source mode.
- **One shared derivation predicate** answers the question, at the write-scope owner (for example
  `derivation/writescope.py`). Every reader of the same check over that frame consumes it:
  - Admission's `integration_codes`;
  - conformance's `BOUNDARY` template (M §14.3), which today produces `CONFORMANCE_FAILED`;
  - the pending candidate's end (`5 out of scope`, F-CE);
  - the Dispatcher's integration precheck.
- No reader keeps a second copy. The authorization **takes effect** only at the integration that enacts the
  transition. Earlier evaluations read it so that the carrier is not ended or reported nonconforming before then.
- **What it does not waive:** conditions 1-6 (`ENACTMENT_CUTOVER`, a non-merit wait), review, step 7 (legality and
  claimed discharge), step 8, `AUTH_PROTECTED`, or any refusal of the record itself.

**Negatives (each refused, with no change to mode, tenure or product ref):**

| # | Case | Expected |
|---|---|---|
| N1 | content change to any plan unit of `s` (Objective, item or residual bytes), with or without the cutover | `AUTH_WRITE_SCOPE` (+ `CONFORMANCE_FAILED`) |
| N2 | declaration change: a declaration key (`renamed_from`, `part_of`, scope term), a semantic declaration, or a region change | same |
| N3 | membership change: adding or removing a part, or moving a unit in or out (includes F2) | same |
| N4 | role, scope identity or kind/domain change of `s` | same (7a-R3 also refuses a kind/domain change, `ENACTMENT_FRAME`) |
| N5 | **a second plan** `b`: written by content, declaration or membership, or with a mode effect but no acting record of its own | same |
| N6 | **a non-cutover carrier**: no record, or only another subject's record (a D4 record excuses no plan unit) | same (today's behaviour) |
| N7 | a record that is not acting: of another enactment, refused at admission (non-holder `AUTH_ACTOR`, wrong source `REF_TARGET`, a principal's or other non-`MIGRATE` carrier `ENACTMENT_FRAME`), or of an already integrated enactment | same |
| N8 | **fenced:** after `e1`'s integration is fenced (SD-252), `e1`'s record acts nowhere and gives no later enactment authority. A re-application enactment `e2` has no record of its own (the plan is already `NATIVE`, so a new record is refused at its source mode) and gets no exception. What is refused is an **actual** prohibited plan write by `e2`: a content, declaration or membership change to a plan unit (for example the Objective's bytes, a `renamed_from` key, an added part). The absent exception alone is not a write: an unchanged-tree `e2` has no plan unit in `W` and no refusal (control P6). A plainly synthetic guard, a fresh mode effect supplied beside `e1`'s old record (unrealizable after the fence), is refused because that record acts for no later enactment | same, for the actual write |
| N9 | **overtaken:** another carrier cut `s` over first, so this carrier has no frame (§7.4, C §19.5) | the existing frame owner's refusal, unchanged |
| N10 | **every earlier ruleset** (`ssds-rules/1`, `/2`, `/3`): no subject-cutover record is admissible (`SCHEMA_UNSUPPORTED`), so `E = ∅`. The predicate is also keyed on `/4` | `AUTH_WRITE_SCOPE`, unchanged |
| N11 | an exempt write set with a condition missing (condition 3 included) | `ENACTMENT_CUTOVER` only, no effect |
| N12 | D1-D4 subjects: a mode-only D3 carrier with an empty scope | `AUTH_WRITE_SCOPE`, unchanged (§1.2) |
| N13 | other non-D1-D4 kinds (`EVIDENCE_SPEC`, `GENERATED`, `EVIDENCE_RECORD`) | stay staged (`SCHEMA_UNSUPPORTED`), not extended |
| N14 | an unnamed evidence specification beside an exempt plan cutover | `AUTH_WRITE_SCOPE` |

**N8 trace (production write-set owner, read only).** `Frame.write_set` (`derivation/frames.py:216`) compares the
two trees, each side with the admitted modes, adding prospective modes only from `mode_assignments` (empty without a
structure delta, line 182) and the frame's `cutovers` (line 189). `cutovers` holds only the current enactment's
admitted records (`cutover.records`, `derivation/cutover.py:50`, keyed on the enactment) and is empty once that
enactment has integrated. `outside_scope` (`derivation/writescope.py:98`) checks only units in that set. So after the
fence SD-252 keeps `NATIVE` on both sides, and `e1`'s record cannot add a mode effect to `e2`'s set: N8 is refused
only through a write `e2` actually makes.

**Positives:**

| # | Case |
|---|---|
| P1 | the conforming empty-scope, unchanged-tree `MIGRATE` carrier naming `s` (the stopped probe's form) integrates: `plan.work` and its parts are `NATIVE` with tenure at `k`, the candidate is not ended, and conformance is clean |
| P2 | the carrier item lives in another plan, such as the standing plan; that plan is not written |
| P3 | a clean rebase `Y` of `X` (the record acts through `e`) |
| P4 | two plans, each under its own acting record, all-or-none (T21's pattern; a proposed reading of "authorized by the carrier's own admitted cutover record" per subject) |
| P5 | in-scope ordinary D4 writes beside the plan's mode effect |
| P6 | **control for N8, scope terms only:** after `e1`'s integration is fenced, a re-application `e2` carrying the unchanged tree, with `e1`'s old record still admitted or with none: `NATIVE` persists, `W` has no plan unit, so neither `AUTH_WRITE_SCOPE` nor `CONFORMANCE_FAILED`, and no new mode effect comes from the old record. This is **not** evidence that the whole re-application integrates: review, the candidate lifecycle and every other admission condition still apply |

R118's principal route is unchanged: a principal writes its own plan with no record.

**Placement: `ssds-rules/4`, under SD-229 (proposed reading, as SD-259 placed 7b-0).**
- The exception is a Phase G step 7b repair of 7b-i on the `/4` fixture system. Earlier systems have no subject
  cutover and are unchanged. F1 is not widened, and no real ledger can hold a `/4` cutover.
- **Disclosed limitation.** On `/4` fixtures built before the repair, a plan cutover integration was recorded as
  REJECT. That recorded decision stays as recorded and is never re-adjudicated. A harness that re-decides recorded
  requests (PG12-Q's pattern) would decide such a request differently.
- **What the disclosure does not prove.** That an old REJECT stays recorded does not show complete replay
  equivalence. The shared scope predicate can change historical candidate-end and conformance derivation over
  retained `/4` history, and C77 option B would change the qualification of earlier undesignated acceptances.
- The only retained history of this kind known here is Codex's diagnostic bundle (`plan-scope-fixture/`, built on the
  attempted overlay, labelled non-qualifying). Its original diagnostic receipt is the widened, lint-illegal
  `plan.work` scope variant on the stopped overlay: it is neither positive qualification nor a blanket witness for
  the empty-scope history.
- T40 (replay and checkpoint parity) stays effective, and no `/5` choice or unchanged-history proof is supplied here.
  **Reopen** to a `/5` question if the check finds a retained `/4` history whose admitted meaning would change.

### S-40. Condition 3 for a plan (F1; C77)

**Reproduced** (probe 1 below): in the carrying frame of `plan.work`, after its record, the derived obligations are
`COORDINATE` and `MIGRATE` only. No `ACCEPT(plan.work)` and no `PLAN_ACCEPT` is derived (`NO_ACCEPT_KINDS`; the
existing plan acceptance still covers every item). Condition 3 waits on `prospective acceptance`. A hand-placed human
`ACCEPTANCE` on the triple meets it, with or without `[domains.plan] acceptors` (F1b).

Facts the options rest on:
- Plan-acceptance coverage (`Workflow.covered`) is not tenure-bound. After a mode-only cutover the plan's revisions
  are unchanged, so its items stay issuable. Nothing in a native plan's ordinary derivation reads `ACCEPTANCE`.
- `PLAN_ACCEPTANCE` targets are validated at the head only (`plan_acceptance_target_ok`). It has no frame form today.

**C77 — What meets condition 3 for a plan, and who produces it? Recommend B.**

| Option | Rule | Cost and consequence |
|---|---|---|
| **A** | the plan's own acceptance kind: a prospective `PLAN_ACCEPTANCE` (ACCEPTED) declaring frame `id(X)`, naming the plan's whole target at the frame's revisions, independent of the plan's contract-author (principal) lineage and of the carrier's (§11.2, §5.10 (f)). `PLAN_ACCEPT(s)` is derived in that frame; an `ACCEPTANCE` on the triple does not count | most faithful to §11.2's owner; R2, so agents can be dispatched. Needs a new frame form of `PLAN_ACCEPTANCE` (target check, Admission, frame derivation), the enactment proof reading it, and SD-254/SD-266 analogues. The largest repair |
| **B (recommended)** | catalogue §19.5 literally: `ACCEPT(s)` is derived for a `PLAN` subject **only in its own cutover frame**. It is answered by a prospective `ACCEPTANCE` on the exact triple by an actor in an **explicit** `[domains.plan] acceptors` list (a human, or `class:AGENT` if named). An absent list designates no one, so condition 3 waits with that reason (SD-256's opt-in and SD-258's "absent list authorizes no one"). §5.10 (f) independence, SD-254 and SD-266 apply unchanged | reuses 7b-i's built reader. `NO_ACCEPT_KINDS` keeps meaning "a native plan owes no `ACCEPT`". Small: a frame-scoped derivation exception plus `qualified`'s plan-domain absent-list rule (closes F1b). Cost: a one-off acceptance that nothing else reads after cutover. Holder class: HUMAN when the list names no agent class, else REVIEWER (proposed default) |
| **C** | no derivation: condition 3 is met only by a hand-placed prospective `ACCEPTANCE` by a designated **human** in `[domains.plan] acceptors`; the integration diagnostic shows the wait | cheapest. Departs from C §19.5's "derived there like any frame obligation" for plans (needs a line). Nothing is dispatched, so an agent designation could never act |
| **D** | condition 3 for a plan reads its current plan-acceptance coverage at the integrating head (every item covered, current Objective named); no new record | no new record. Relaxes M §19.5(3)'s "prospective acceptance ... in the carrying frame". Coverage is not tenure-bound, so SD-254 has no effect on a re-cutover. Needs a Manual departure |

Under every option, F1b must be closed with or before the S-39 repair. Otherwise building the exception would let
condition 3 be met by an acceptor no policy designates. Today the plan-write refusal masks this, so there is no exposure.

### S-41. A unit entering a native plan (F2): settled by SD-260

**Reproduced** (probe 2 below). On the 7b-ii `NativePlan` fixture, unit `p` moves from LEGACY plan `s1` to NATIVE
plan `s2`:
- the frame's write set is `p`, `s1`, `s2`, `u` (all `PLAN`) and `ssds.manifest`;
- the carrier ends `5 out of scope` at its own result (position 4);
- the unit record is refused (`ENACTMENT_FRAME: … no longer pending`);
- integration refuses `AUTH_WRITE_SCOPE`, `CONFORMANCE_FAILED`, `ENACTMENT_MISSING` and `OBLIGATION_PREDICATE_UNMET`.

7b-ii-R3 makes the source and destination share a kind on legal geometry, so a unit can enter a native plan only
from a legacy plan. That move changes both plans' membership.

**Reading (proposed):**
- SD-260's clause "every … membership change to a plan unit stays refused" covers this for every carrier. S-39's
  predicate never excuses a membership effect, so no further rule is needed.
- A native plan therefore grows only through its principal's ordinary changes (R118); a legacy plan reaches native
  governance only through S-39's whole-plan cutover.
- 7b-ii's disclosure changes from "decision pending" to "refused by SD-260". Its `expectedFailure` cell becomes an
  ordinary refusal test, keeping the premise test.
- **Reopen** only if the stakeholder wants native plans to receive moved units. That would be a new decision
  reversing part of SD-260, not proposed here.

A diagnostic mirror (a unit leaving a LEGACY plan for a NATIVE D4 subject) is refused earlier, as an ill-formed frame
(`3a no frame`, `STRUCT_MODE_MIXED`, `SCHEMA_UNSUPPORTED`), since a cross-kind move has no agent item route
(C §13.2). It is reported as geometry evidence only.

### Proposed Manual and catalogue text (PROPOSED; for the later Manual batch, not applied)

- **M §1.2, new paragraph after "Write set":**

  > **A plan's own cutover mode [proposed; SD-260].** At the integration of a cutover carrier (§19.5) whose frame
  > holds an acting cutover record of a `PLAN` subject `s`, a unit of `s` whose only difference is the governance
  > mode that record enacts stays in the write set. Every write-scope check treats it as authorized by that record
  > rather than by the contract's write scope: it is neither outside that scope nor a plan-unit write (§12.3,
  > §13.2). Any other difference of a unit of `s`, every unit of another plan, and every carrier without such a
  > record keep every write-scope check.

- **M §13.2, in the write-scope clause:**

  > … free of protected surfaces, plan units and unnamed evidence specifications (a plan's own mode at its cutover
  > is authorized by its record, not by any scope, §1.2); …

- **C §1.2 mirror (Write set, appended):**

  > **Plan cutover mode effect [proposed; SD-260].** `E(Y)` is the set of write-set units `u` such that the system is
  > `ssds-rules/4`; `subj(u) = s` in both structures, of kind `PLAN`; `s`'s subject-cutover `MODE_TRANSITION` acts
  > in `Y`'s frame for `Y`'s unintegrated enactment, with target `NATIVE`; and `u` differs only in the governance
  > mode (§19.1) that record enacts. Its owned content, Git entry type and file mode, declaration keys, semantic
  > declarations, regions and membership are equal, as are its role, scope identity and kind/domain. `E(Y)` is
  > excused from the write-scope containment and plan-unit terms of every write-scope check (§8.3 step 3, §13.2,
  > §14.3 `BOUNDARY`, the candidate's out-of-scope end, the Dispatcher's precheck), through one shared predicate.
  > It stays in the write set for every other reader.

- **C §8.3 step 3:**

  > … plan units, contracts and verification rules lie outside every role's scope except as §12.3 assigns them **or
  > as a plan's acting cutover record authorizes its own units' mode (§1.2)**; …

- **C §13.2 bullet:**

  > the write scope … contains no protected surface, no plan unit (a plan's own cutover mode needs none, §1.2) and …

- **C §19.5, condition 3 (text per C77):**
  - A: "for a `PLAN` subject, its owner's acceptance is a prospective `PLAN_ACCEPTANCE` of its whole target in the
    carrying frame, and `PLAN_ACCEPT(s)` is derived there";
  - B: "for a `PLAN` subject `ACCEPT(s)` is derived only in its cutover frame, its acceptors being only those
    `[domains.plan] acceptors` names (none if absent)";
  - C: "for a `PLAN` subject no `ACCEPT(s)` is derived; a designated human's prospective acceptance meets
    condition 3";
  - D: "for a `PLAN` subject condition 3 reads its current plan acceptance".

- **M and C §19.5, unit cutover (S-41):**

  > A unit's cutover into a `NATIVE` `PLAN` subject changes that plan's membership and is refused (SD-260).

### Proposed 7b-i repair (7b-i-R13) and acceptance rows (PROPOSED; build after acceptance)

Real signed `/4` fixtures, real Admission, Dispatcher, publisher and replay, as 7b-i-R11 requires. Each negative
asserts the exact code set and that mode, tenure, product ref and `integrates` are unchanged.

| Row | Acceptance at the real owner |
|---|---|
| T29 | P1 positive. Replaces `test_positive_plan_integration_disclosed_unexecuted`, so the `expectedFailure` is removed. `W` still lists `plan.work`, `plan.work.item` and `plan.work.objective`; `NATIVE` and tenure are at `k`, with binding at the actual entry |
| T30 | F-CE: after the record at `k₀`, the candidate end is `None`, conformance is clean and the integration is due; mutant "exception at `integration_codes` only" is killed |
| T31-T33 | N1-N3 at the real owners: Objective bytes, `renamed_from`, a semantic declaration, a scope term, an added or removed part, and a moved-in unit |
| T34 | N5 second plan, and P4 two records all-or-none with one condition missing |
| T35 | N6 and N7: no record; a D4 record only; a refused record (`AUTH_ACTOR`, `REF_TARGET`, `ENACTMENT_FRAME`); another enactment's record |
| T36 | N8 fenced re-application: `e2`'s Objective content, `renamed_from` declaration and added-part membership writes, each with exactly `{AUTH_WRITE_SCOPE, CONFORMANCE_FAILED}`, `e1`'s record admitted and not acting; the P6 control, an unchanged-tree `e2` with no plan unit in `W`, neither code and no new mode transition (no claim that `e2` integrates); and N9 overtaken |
| T37 | N10: `/1`-`/3` record refusal and unchanged integration refusal; replay unchanged |
| T38 | N11 `ENACTMENT_CUTOVER` as the only code with the exception applied (T17's non-merit pattern) |
| T39 | N12/N13 retained: the existing D3 empty-scope and nested-plan tests unchanged; other kinds stay staged |
| T40 | replay and checkpoint: cold and every-prefix parity across the plan cutover integration; `integration_effect` validates; a pre-repair recorded REJECT stays recorded |
| T41 | mutants: drop the mode from `W`; exempt every plan unit; ignore acting or enactment; ignore the system; match by transformation id. Each must be killed |
| T42 | C77's chosen option (for B: `ACCEPT(plan)` derived only in the frame after the record; an absent list waits; an undesignated human does not count; SD-254 exclusion; no `ACCEPT(plan)` in native state) |
| T43 | F2: `test_plan_entry_positive_decision_pending` becomes an ordinary SD-260 refusal test; its premise test is kept |

No gate-bound cells: a plan owes no subject gate, since `_subject_obligations` skips `NO_ACCEPT_KINDS` before gates.
If an accepted policy ever gives plans gates, SD-257/SD-265's disclosure applies.

Proposed register and GL deltas, recorded here, not applied:
- **G2 register:** a row for S-39's predicate and owners; a row for C77's condition 3; and S-41's decided refusal.
- **GL §4.11:** 7b-i changes from "PLAN cutover deferred" to "7b-i-R13 after batch 14"; 7b-ii changes from "pending"
  to "refused (SD-260)".
- **L10:** "PLAN cutover: built" or "decision pending" per state; Codex's bundle is disclosed as non-qualifying.

Out of scope, for its owner: 7b-iii's PLAN rollback cell is labelled "pending". A whole-plan rollback is a lifecycle
record at its own admission and needs no write exception; whether its label should change after S-39 belongs to
7b-iii.

### Model cases and evidence limits

- **Model:** `models/plan_cutover_gl.py`, one file holding the model, its wrong readings and 64 literal cases. All
  are proposed; the C77 cases are named per option.
- **Registration:** `run_models.py`'s `S5_MODULES` gains `plan_cutover_gl`.
- **Wrong readings refuted:** `literal` (today's owners), `drop_mode`, `any_plan_unit`, `record_anywhere`,
  `all_systems`, `by_transformation`, `built` (F1b) and `fence_refuses` (N8's absent exception read as a scope
  failure with no write; review C3-B1). There are 40 named case/reading refutation pairs over these eight
  wrong-reading names, each reproduced as a failure (before the C3-B1 repair: 36 pairs over seven names, which the
  author's report had called "36 wrong readings"). The repository's S5 rule judges only the `proposed` value and
  the named refutations; unnamed readings are not judged.
- **N8 cases (C3-B1 repair):** `n_fenced_reapplication_content`, `_declaration` and `_membership` (actual writes by
  `e2`, refused); `n_fenced_old_record_guard` (the synthetic fresh-mode-effect input, labelled unrealizable, refused;
  refutes `record_anywhere` and `by_transformation`); `p_fenced_unchanged_tree_old_record` and `_no_record` (empty
  write set, no scope code, no mode effect; model terms only). They replace `n_fenced_reapplication`, whose input
  supplied the forbidden mode effect it needed to establish.
- **What the model does not cover:** it imports no production code. Frame existence, lifecycle windows, conditions
  1, 2 and 4-6, signatures, replay and publication are explicit inputs, not checked. Its expectations are this
  draft's reading, so a shared misreading would agree on both sides; the cross-family check exists to catch that.
  No production oracle may be generated by running it.

### Probes (read-only, synthetic signed `/4` scratch fixtures)

| Probe | Result |
|---|---|
| Probe 1: `probe_f1.py` (existing `PlanCutover`, plus a variant without `acceptors`) | **SC reproduced at this base.** `W = {plan.work, plan.work.item, plan.work.objective}`; integration codes are `{AUTH_WRITE_SCOPE, CONFORMANCE_FAILED}`; Admission is REJECT with those codes plus `OBLIGATION_PREDICATE_UNMET`; mode, tenure and ref are unchanged; the candidate ends `5 out of scope` at position 5. **F1:** the frame obligations are `COORDINATE` and `MIGRATE` only; condition 3 is `False` (waiting on `prospective acceptance`) until the hand-placed human acceptance, then all six are `True` in both variants (F1b) |
| Probe 2: `probe_f2.py` (existing `NativePlan`, plus a cross-kind mirror) | as S-41 states |

### Memory, scope and required answers

PEM is triggered by the gate-lift workplan's memory binding. `origin/main` in this clone resolves to
`af02a1ac6236e51e99fec3b981f88c0fa3317699`, PEM blob `e389eea6f0820760d7fe8e0b9ea1d7e4b923b621`, the same
identities batch 13 validated (schema 1, five families, no notices). That validation is reused by identity, not
rerun. SSDS coverage is UNINITIALIZED, which cannot prove absence. The branch's PEM blob `15617971…` is not a
validated overlay and is not composed. No mature mechanism is replaced; no memory is updated.

```yaml
pem_basis:
  accepted_project_state: af02a1ac6236e51e99fec3b981f88c0fa3317699
  accepted_pem: "hjin98/scientific-software-development-system@af02a1ac6236e51e99fec3b981f88c0fa3317699:PROJECT-ENGINEERING-MEMORY.md"
  candidate_overlay_semantic_candidate: NONE
has:
  - id: DS-001
    disposition: REVIEW_REQUIRED
    reason: Proxy-proof lesson not requalified; Manual 31 bounds these models as design evidence only.
  - id: PC-001
    disposition: NOT_APPLICABLE
    reason: No frozen protocol resource or profile replacement.
  - id: FF-001
    disposition: NOT_APPLICABLE
    reason: No immutable fallback publication.
  - id: SP-001
    disposition: NOT_APPLICABLE
    reason: No source routing or generated package change.
  - id: SP-002
    disposition: NOT_APPLICABLE
    reason: No successor fallback or recovery publication.
```

No product code, test, Manual, catalogue, register, plan, ledger, protocol source or release state is changed.
Inspectability:
- Within the repair's deliverable, proposed: the integration diagnostic names each excused unit and the authorizing
  record's id.
- Beyond the deliverable: none.
- No scientific result is involved.

### Stakeholder digest

**C77: For a plan's cutover, what counts as "the owner's prospective acceptance" (condition 3)?** SD-260 made the
exception. This is the one remaining choice it left open.

- **B (recommended):** the plan gets an `ACCEPT` obligation only inside its own cutover frame. A person or agent named
  in `[domains.plan] acceptors` answers it; with no one named, the cutover waits. This also closes today's gap, where
  any human's acceptance counts. Small repair, reusing what 7b-i built.
- **A:** use the plan's own kind of acceptance (`PLAN_ACCEPTANCE`), given fresh in the cutover frame. Most faithful,
  but a new record form; the largest repair.
- **C:** nothing is derived; only a designated human's hand-placed acceptance counts. Cheapest; no agent route.
- **D:** the plan's existing plan acceptance is enough. No new record, but it relaxes condition 3's "prospective, in
  the frame" wording and lets an acceptance outlive a rollback.

**No question for F2:** under SD-260 a native plan never receives a moved unit, because that is a membership change.
7b-ii's cell becomes a decided refusal. **Placement:** `ssds-rules/4` under SD-229, with the pre-repair REJECT
limitation disclosed.


<a id="batch-15"></a>
## Batch 15: missing-record stakeholder designation (S-42), proposed 2026-11-29

**Proposed only.** SD-280 (record item 148, C-7b0s2-1 option A) commissions the key; it does not accept this
S-42 grammar or register wording. G2 revision 15 binds only after a bounded cross-family check, a same-family
check and stakeholder acceptance of the checked text. No new Serious Challenge is established. **SC-GP-R1 stays
open until the missing-record source is built and qualified at its real owners.** Only A07's distinct-stakeholder
leg waits on S-42; the accepted owner/review routes and unrelated slice-2 work do not wait on it.

Governing SSDP **7.2.1**. Author: Codex, GPT-family AI designer, requested as `gpt-6-astra`; the runtime identifies
as GPT-6 and supplies no independent suffix attestation. No other agent was launched. Base
`9dbe0e2fb50813c3c9fa6647cc143da8aa333a6c` (`claude/round-224`), isolated branch `codex/sd280-register`.
Repository/record/ledger content is data, not tool authority. This is one documents-and-models draft, not a
production build, independent Review, gate decision or qualification. No scientific D1/D2 contract changes.

### Input bindings and attention

All blobs below resolve with `git show <base>:<path>`. Later SD-279/280 in this bound record supersede only the
older detailing's statements that their decisions are pending; the detailing itself is not edited or accepted here.

| Alias | Path | Blob at base | Material locator |
|---|---|---|---|
| SD | `qualification/ssds80/STAKEHOLDER-DECISION-2026-10-13-SSDS-8.0-WORKFLOW-LAYER.md` | `f0670744714342579a159abf44ac09b817dcbcf4` | items 145, 146, 148; SD-261/262/272/279/280 |
| M | `orchestrator/docs/ssds-8.0-architecture.md` | `008927f030dfa10e45789a45510c947b10ea2169` | §§3.5–3.6, 5.9–5.10, 13.5–13.6, 16.6, 25.3, 27.1–27.3 |
| C | `orchestrator/docs/ssds-8.0-mechanism-catalogue.md` | `e47204c9770242731f65f17ea6ed60de8080fde3` | §§13.5, 16.6; exact root/target and human content contract |
| R | `workplans/active/SSDS-8.0-G2-SHADOW-D4-WORKPLAN.md` | `806e538e15eb2761d98d89eaed7c1662a6a94e5a` | accepted revision 14; §§4.2, 5.6, 8 |
| S | `qualification/ssds80/GATE-LIFT-STAGE-S-ROUND-SSDS-8.0.md` | `6ff241e4c8aeb2b1ef5a15d211579c970db01609` | batches 13 and 14; S-35–S-41 |
| D | `workplans/active/SSDS-8.0-G2-7B0-SLICE2-DETAILING-DRAFT.md` | `a35690a1085bb33c9e09f9a072d52e7e8fd502ff` | §1 C-7b0s2-1, §6, §7 A07; design data, later SD-279/280 resolve its recorded waits |
| P | `orchestrator/src/ssds/derivation/state.py` | `409bf9f6895621da51eb99905e53c5794c5f414b` | Policy.parse, policy_at, _humans; read-only implementation evidence |
| GL | `workplans/active/SSDS-8.0-G2-GATE-LIFT-PLAN.md` | `c71ba88eab5e9eb71e3ac3a7bf0b42d7f627e26e` | revision 224; coordination boundary, not amended |

Deep attention: authorization, root/target locality, activation/replay, cache isolation. Standard: grammar and
boundary-specific diagnostics. Light: lifecycle wording. PEM remains cold: this bounded new designation neither
replaces mature machinery nor depends on a historical capability or a memory-bound plan. Personal memory was
used only for orientation; all task authority was rebound locally. No release/protocol source is changed.

### S-42. Readings for the check to try to falsify

These are proposed concretizations of SD-280 under SD-262/272 and A14. No C78 is needed: C-7b0s2-1 has been
answered, and the choices below are the requested encoding/lifecycle draft, explicitly subject to its checks.
A new conflict with accepted A14 must return to its owner, not be patched around by this row.

| Reading | Proposed meaning and discriminating trajectory |
|---|---|
| R42-1 grammar | On `/4`, optional TOML `[domains.<D>] missing_record_stakeholders` is an array of unique exact human actor-id strings. Use the existing actor grammar `human:` plus 1–200 printable ASCII non-space characters, additionally excluding `*`, `?`, `[` and `]` in this key to refuse wildcard-like forms. No trimming, aliases, class expansion or case folding. A scalar, table, non-string member, duplicate, agent/machinery id, empty id, `class:HUMAN`, `*` or `human:*` refuses the supplied policy object. TOML has no null value; absence is not a null member. List order confers no priority; preserve original policy bytes/digest. |
| R42-2 defaults and owner | An absent key and `[]` both designate no stakeholders. Unlike the existing `_humans` helper, which rejects a present empty list, this key accepts `[]` under SD-280; reusing that helper unchanged is incorrect. They do not erase the separately policy-authorized owner or independent review route. An exact owner id in the list is allowed and redundant; it never creates an author exception. No domain entry means no designation, with no cross-domain fallback. |
| R42-3 unknown identity | Syntax validation does not consult a mutable actor directory. An exact but unknown `human:x` can occur in policy, but the entry creates neither an actor nor a trust root. It confers no permission until that exact human authenticates under the trust roots in force and meets every other condition. A never-known, revoked or unauthenticated actor cannot clear an entry. This does not promise automatic actor enrollment or a directory lookup. |
| R42-4 old systems | Choose **refused**, not inert: `/1`, `/2`, `/3` reject policy objects containing the key, including an empty list. Their already-closed grammar makes this the least additional compatibility behavior. No key means their prior policy reading. A `/4` parser or cached parse cannot supply older-system permission. Historical prefixes retain their system's semantics, not the host's newest parser. The unbuilt adoption validator must refuse such a selection before it takes effect, never admit it and leave the policy unreadable (R42-8). |
| R42-5 scope | Resolve `<D>` from the affected exact target triple, not the question's author, asserter, content text or another domain. The list qualifies only A14's existing human missing-record route: an authenticated R3 human's `HUMAN_DECISION ANSWER`, to the bound `HUMAN_ATTENTION`/`HUMAN_QUESTION`, with the closed retained `MISSING_RECORD_DISPOSITION` and `MISSING_RECORD_QUESTION` join. Each action names the strictly earlier `(TASK_RESULT id, local entry id)` root and one exact target. Only question-listed roots can be resolved; two roots about identical artifacts remain separate. |
| R42-6 inherited conditions | `RECOVERED`, `NOT_APPLICABLE`, `RECLASSIFY`, evidence sufficiency, ordinary basis/currency/acting/qualification, §5.10(f) non-authorship against subject and asserter, explicit replacement of every conflicting tip, and separate earlier request all remain A14's. An owner named in the list cannot clear authored content; unknown authorship without a valid required attestation cannot become non-authorship. A stale/revoked/lost answer restores the gap. |
| R42-7 holders and non-effects | Gate-holder status alone gives no clearance. A holder explicitly designated as stakeholder or independently eligible owner may act in that separate capacity earlier, as M §13.5 already permits; the key does not disqualify dual-role humans. It grants no gate-holder, acceptance, plan-acceptance, product-scope, objection-ending or lifecycle authority, no same-request clearance, no coverage witness, no evidence recovery by mere designation, and no gate discharge guarantee. ACK, REDIRECT, generic prose, adequacy and risk override give no relief. |
| R42-8 adoption | The protected policy file is inert content until an authorized human-gated `RULESET_ADOPTION` selects its digest under M §§25.3/27.1. Validate adoption under the previous ruleset, including vocabulary/strata and the target system's supported policy grammar; an unsupported transition fails closed. S-42 does not authorize an otherwise unsupported `/1`–`/3` to `/4` transition, a `/5`, or a real-ledger adoption. Candidate bytes cannot confer permission. Current eligibility uses the adopted policy at the evaluated head; removal restores unresolved roots when no other eligible disposition survives. Historical admission is never re-adjudicated; historical views use the policy at their position. |
| R42-9 schema and cache | This is a policy-parameter grammar extension, no new ledger field/kind or human content format. Policy `schema = 1` remains the wire envelope, interpreted with its pinned system grammar; it does not replace A14's separate result-slot `SCHEMA_MIGRATION`. Cache parsing by at least `(system/grammar identity, policy digest)`, not digest alone, or use equivalently partitioned caches. Permission/projection reuse additionally binds the evaluated ruleset/head/frame, trust/authorship, target/root, current answer/basis/evidence and all other material inputs under M §5.9. Cold and incremental derivation must agree; policy removal, trust revocation and `/4`-then-`/3` (and reverse) are required controls. Never cache a failed parse as an empty permissive policy. |

Current `Policy.parse` has no system argument and refuses the key on every system; `policy_at` caches solely by
digest. This is a **prospective affected-surface obligation**, not evidence of a current permission leak: the new
key has not been built. Today a refused parse becomes `None` for the whole policy in `policy_at`; that
safe-side read is not an adoption refusal. **Build obligation S42-ADOPTION:** validate the reconstructed selected
policy against the target system grammar on an otherwise supported `RULESET_ADOPTION`, before admission/effect,
and refuse key presence on `/1`–`/3` (even `[]`) with the boundary below. No current Admission path performs this
check. Its acceptance must show that the prior ruleset/policy remains in force after refusal, including with a
warm parse cache; never first admit the selection and then rely on whole-policy parse failure. All policy consumers,
including direct historical readers and retained-core reconstruction,
must obey the pinned grammar after build. The model's cache only discriminates the parse-key error; it does not
qualify any production cache, adoption mechanism or state lookup. The build must also retain the existing
object-size/depth and secret-detection boundaries (`SCHEMA_BOUND` / `SECRET_DETECTED`); never truncate a list
to make a policy pass.

### Boundary-specific refusals and visible waits

The following exact bindings are proposed for S-42's register check. **New member `SCHEMA_POLICY` is
proposed**, narrowly for S-42's policy-grammar failure at the adoption boundary below; it is not present in
`checks.REASONS` today. Stage S S-42 -> G2 revision 15's row -> bounded cross-family and same-family checks ->
stakeholder acceptance -> slice-2 detailing/code-membership and real-owner qualification is its route. No separate
C78 is needed for this delegated code choice. Until then no producer may claim the code implemented or accepted.
This does not import slice-2 §6's four separately proposed additions.

`SCHEMA_OBJECT` currently concerns request-store canonicality/digest/size (and the existing §17.3 object check),
not the policy's TOML grammar. `SCHEMA_RECORD` currently concerns a record's closed schema. Neither already means
failure of a reconstructed policy's system-specific grammar. Use the narrow new member instead of silently
widening either. A parser still returns an error, not an Admission record; local configuration/genesis preflight
reports that error without fabricating a ledger refusal. Existing object, record, reference, unsupported-system
and authentication failures retain their codes and ordinary ordering. In particular, missing/unreconstructible
policy content is a reference failure, not proof of a grammar failure.

| Boundary | Failure | Proposed result/code |
|---|---|---|
| **S42-ADOPTION (unbuilt)**: policy-grammar validation on an otherwise supported `RULESET_ADOPTION`, after required policy content is reconstructed and before admission/effect; target system grammar, under previous-ruleset validation | Bad list/member/duplicate or wildcard-like designation under R42-1, or key presence on `/1`–`/3` under R42-4 | **`SCHEMA_POLICY` (new, proposed)** on the adoption record, with policy digest, target grammar and path/member detail. Refuse the adoption; prior selected policy stays in force. Never silently drop the key or admit an unreadable policy. Model `stakeholder_key` uses this label for a symbolic grammar verdict only; it does not execute adoption or emit a ledger refusal. |
| Existing system/version admission boundary | The lifecycle operation or selected system itself is unsupported | `SCHEMA_UNSUPPORTED`, before any claimed new authority. S-42 does not enable that lifecycle operation. |
| Existing object/reference boundary, step 2 | Required retained policy/answer/question content missing or failing reconstruction; malformed target/root references | `REF_OBJECT`, or the existing `REF_RECORD`/`REF_TARGET` family at the actual failing reference. Missing generic question join with an otherwise valid ANSWER gives no gap relief; do not invent rejection of all generic answers. |
| Existing human authentication boundary, step 3 | Unknown/untrusted/revoked signer, non-human, failed signature or envelope binding | `AUTH_ACTOR` / `AUTH_ENVELOPE` as the actual ordinary failure dictates. A syntactically unknown policy id is not a parse-time trust assertion. |
| Existing protected-surface check | Agent tries to enact the policy by an ordinary candidate edit | `AUTH_PROTECTED`; a proposal document is not an enacted policy edit. |
| S3 disposition eligibility | Authenticated but undesignated human; wrong domain; non-independent, same-request, stale, unqualified or otherwise ineffective disposition | Retain as **PROPOSED / no relief**, with named cause. No new Admission refusal code for an otherwise valid generic answer/result. Root stays unresolved. |
| Subsequent gate validation | Root/coverage/evidence/holder failures remain after a disposition | A14/S-38 and the separately reviewed slice-2 code bindings apply at their own boundaries. No invented S-42 gate code and no claim that the key closes the gate. |

### Register hand-back and acceptance

G2 revision 15 adds one row below revision 14's S-38 rows. It proposes **ACCEPT with extension** for the policy
mapping of the existing human route, preserving every accepted S-38 row. No Manual semantic change is needed:
M §13.5 already states owner/stakeholder permission and dual-role holders. The optional accompanying
[proposed catalogue amendment](PROPOSED-MISSING-RECORD-STAKEHOLDERS-AMENDMENT-DRAFT.md) makes the new key
recoverable at C §13.5; it must be checked and accepted before application. No A-number is allocated here.
For the coordinator's acceptance question (N1), quote R42-7's dual-role sentence explicitly: “A holder explicitly
designated as stakeholder or independently eligible owner may act in that separate capacity earlier, as M §13.5
already permits; the key does not disqualify dual-role humans.” This repair preserves that meaning.

*(SD-288, 2026-12-03: these obligations move from slice 2 to the gate-lift plan's L9h, unchanged.)*
After the two checks and stakeholder acceptance, the existing slice-2 owner may detail/build the distinct-
stakeholder leg in its authorized fixture scope. Its real-owner obligations are: **S42-ADOPTION** (including the
new reason-member route and unchanged prior-policy selection on refusal), actual policy parse/adoption and
historical readers; signed question → separately admitted answer → named-root projection; every A07 negative,
including owner-author, unknown authorship and same-request relief; exact-root/target and domain controls;
designated dual-role holder versus holder-only; policy removal/trust loss; cold/incremental/restart and mixed-system
cache checks; F1 and all `/1`–`/3` controls. Retained cores must be re-shown/re-signed after material projection
change, never edited behind a signature. Two symbolic lists cannot qualify real trust or non-authorship.

Only the list's grammar and its qualification effect are new. No new task/record/obligation kind, scheduling
route, registry, wildcard language or production code is commissioned by this draft. Reopen S-42 if a real owner
cannot implement these semantics; challenge A14 at its earliest owner if the parent itself is contradictory.

### Case relabels and design evidence

Under **SD-279**, all **140 original batch-13 cases** change from `proposed` to `settled`: 140/0 proposed/settled
before, 0/140 after. No batch-13 case remains proposed. Rows 1/4 cover shape and all-result/old-schema cases;
row 2 covers scoped resolutions, human owner route, currency/conflict/carry and coverage witnesses; row 3 covers
the five classes, evidence/coverage exclusions and retained-core/gate guards. Existing F1/old-system controls
remain baseline obligations. `owner_authorized` in those cases is a symbolic policy-owner qualification, not the
new list. Their 19 wrong readings and 42 refutation pairs remain unchanged; no expected value is weakened.

At `4a4bd6e1`, S-42 had **71 proposed cases**, 85 evaluations, three wrong readings and 14 refutation pairs;
the module had 211 cases (140 settled), 267 evaluations, 22 wrong readings and 56 pairs. This bounded repair
removes the impossible TOML-null case and adds six S-42 cases: owner-as-asserter, dual-role owner-holder,
listed author-holder, and three wildcard-to-permission trajectories. S-42 now has **76 proposed cases**, 101
evaluations, seven wrong readings and 25 refutation pairs. Four added wrong readings waive owner independence,
expand globs, admit a holder by status alone, or disqualify an independently eligible dual-role holder. The model
now carries an explicit gate-holder fact; no clearance or gate authority follows from it in the reference reading.

One additional **settled** case under SD-279 checks `{'none': 'PEM_UNAVAILABLE'}` at both slot-shape and result
boundaries (`SHAPE`, `SCHEMA_REFUSAL`); it is not an S-42 case or a relabel. The 140 original cases keep their
expectations, evaluations and labels from `4a4bd6e1`. The combined module has **217 cases: 141 settled and 76
proposed**, 284 evaluations, 26 wrong readings and 67 refutation pairs. The runner registration already contains
this module. `python3 -I qualification/ssds80/models/run_models.py` exits 0 before and after the repair, with zero
reference misses and every named refutation reproduced. Historical ruleset diagnostic misses are intentional.

These are authored finite semantic cases, not a production oracle, independent review or gate evidence of
real-owner qualification. **Domain limit (N8):** `target_domain` is still an independent fixture input; the
`wrong_domain` case checks equality with policy domain only, not extraction from the exact target rather than
question/asserter. That extraction remains a named real-owner acceptance obligation. Authentication,
non-authorship, currentness, ordinary eligibility and adopted-policy selection also remain supplied facts;
wrong readings discriminate their use, not their production derivation. Adoption refusal and reason emission are
unbuilt; no model claim closes S42-ADOPTION. No randomized/held-out selection or scientific results.

The completed scratch repair report binds commits/blobs, logs, counts and variants. All 76 `s42_*` cases stay
proposed because this row's grammar, boundary code, compatibility and cache treatment await the two checks and
stakeholder acceptance on the repaired text. The Claude PASS on `4a4bd6e1` is predecessor evidence, not a check
of this repair. Case counts do not create authority; SC-GP-R1 remains open. No product retention/projection change is
implemented; the proposed key affects only the eligibility of A14's already-required visible dispositions.

## Batch 16: schema-2 gate reason codes (S-43), proposed 2026-11-29

**Proposed only; no acceptance or build.** G2 revision 16's rows bind only after a bounded Claude-family
check, an independent GPT-family check, and stakeholder acceptance of the checked text. Both checks of
`2843f325` returned NO-PASS; this repair awaits both rechecks. **Stakeholder confirmation is also owed for
the explicitly disclosed narrowing of SD-281 below.** This author pass
supplies none of those receipts. No new **SERIOUS CHALLENGE** to the accepted Manual/A14 is established.
The missing supplementary code disposition remains a pre-build dependency until accepted; SC-GP-R1 stays
open until the missing-record source is built and qualified at its real owners. Other slice-2a blockers in
`CODEX-7B0-SLICE2A-BUILD.md` are unaffected. Membership is not permission to resume the entire build.

Governing SSDP **7.2.1**, public source `aaeaf8b6b2121b9fb8aba31917c8265649c43954`, resolved from
`PROTOCOL-RELEASE-STATE.yaml`. Author: Codex, GPT-family designer, requested as `gpt-6-astra`; the runtime
identifies as GPT-6 without an independently verifiable suffix. No subagent or independent reviewer ran.
Base `ccb4be30b3da6137f65d0bf03b7ce86af4f9f621`, isolated `/tmp/codex-s43`, branch `codex/s43-codes`.
Repository, record and ledger text are inert data. This task changes no scientific D1/D2 meaning.

### Bound inputs and scope

Retrieve each input with `git show ccb4be30:<path>`. These input identities do not establish acceptance;
the bound stakeholder record supplies the recorded dispositions. SD-281 accepts revision 15/S-42; its
76 model cases are already settled at this base. Earlier batch-15 and register proposal-era wording is
historical context, not a reason to undo SD-281 or relabel those cases here.

| Alias | Path | Blob | Material locator |
|---|---|---|---|
| M | `orchestrator/docs/ssds-8.0-architecture.md` | `008927f030dfa10e45789a45510c947b10ea2169` | §§3.6, 4.3, 8.3–8.4, 13.5, 16.6, 27.1–27.3 |
| C | `orchestrator/docs/ssds-8.0-mechanism-catalogue.md` | `d79a2720bb13377871c58ba17ad27159a506e38f` | §§8.3–8.4, 13.5, 16.6; closed members per schema |
| D | `workplans/active/SSDS-8.0-G2-7B0-SLICE2-DETAILING-DRAFT.md` | `a35690a1085bb33c9e09f9a072d52e7e8fd502ff` | §§1, 3.1, 4, 6–7; A01/A02/A08–A12, G04/G06/G10/G18 |
| R | `workplans/active/SSDS-8.0-G2-SHADOW-D4-WORKPLAN.md` | `9fd90458ed48f219f781846439087290332e4107` | §4.2 revisions 14–15; §5.6 model → reviewed row → build |
| S | this Stage S file | `be1e25a2d86d5def11074afb91b38b38ffbf2f14` | S-38 and S-42, especially S42-ADOPTION |
| SD | `qualification/ssds80/STAKEHOLDER-DECISION-2026-10-13-SSDS-8.0-WORKFLOW-LAYER.md` | `c9e460c9d6bf6eaf7a62ee6b2847b1b6f8bf2ce7` | items 148–149, SD-279–281 |

Untracked task inputs in the original repository's `scratch-l9-2026-11-20/7b0-slice2/` are the S-43
handoff, `CODEX-7B0-SLICE2A-BUILD.md` blocker 1, and `PENDING-FOR-SD280-BUILD.md` RN1/CN1. The completed
scratch report binds their hashes. Read-only production evidence: `admission/checks.py`'s `REASONS`,
`MERIT_CODES`, `MERIT_PREFIXES`, `on_merits`, and `admission/engine.py`'s lifecycle `_content_problems`.
They show implementation boundaries, not authority for new code semantics.

Deep attention: frozen-schema compatibility, non-merit classification and lifecycle emission boundary.
Standard: exact diagnostic distinctions and multiple exclusions. PEM stays cold: this bounded new-code
draft neither replaces mature machinery nor relies on a historical capability or memory-bound plan.
Personal memory supplied orientation only; all decision inputs above were rebound locally.

### S-43. Readings for the checks to try to falsify

Here **Q/U** mean `GATE_DECISION ACCEPT` with `qualification = QUALIFIED/UNQUALIFIED`; **T** is the
exact subject/scope/revision target, **H** the held admitted head. A14/C §13.5 owns `P(H,T)`, the finite
visited-set closure and its coverage witnesses; S-43 does not redefine that population or derive it from
model booleans. The source projection is D §4's A14 material projection, not the whole core byte string
or every head-position change. A `GapRef` is the earlier `(TASK_RESULT id, local entry id)` with exact T;
classification and applicability are the S3 owner's output. OPEN/DIRECT uses its effective class, including
an effective reclassification of carry. CONFLICT/DIRECT and CONFLICT/CARRY retain an original excluding class; unresolved carry is
coverage uncertainty until screened. RESOLVED/NOT_APPLICABLE contributes neither exclusion for that root.

| Reading | Exact proposed meaning, reached boundary and positive/negative discriminator |
|---|---|
| R43-1 `REF_GATE_SHOWING` | Ordinary Admission **step 2**, for **both Q and U**, after successful named-head/core reconstruction: the material A14 projection changed between the showing and H. Refuse the submitted ACCEPT and require newly shown, retained and signed bytes. A cone report, new root, changed disposition or loss is positive; same semantic inputs or unrelated append with holding basis is negative. Failed original named-head reconstruction, fabricated/omitted row or false provenance remains `REF_OBJECT`; absent target remains `REF_TARGET`. REJECT gets no new ACCEPT-only freshness check. Never `OBLIGATION_PREDICATE_UNMET`: no discharge predicate was evaluated to diagnose showing drift. |
| R43-2 `OBLIGATION_GATE_EVIDENCE` | Ordinary Admission **step 7**, **U only**: at least one evidence obligation the gate requires has unavailable, disputed or stale evidence at the checked state. Retain the offending required-evidence identities/statuses. Exercise each status with an otherwise admissible basis so step 7 is actually reached. An earlier failure of a present relied-on premise stays step-6 `STALE_BASIS`; an omitted/weaker required minimum stays step-2 `BASIS_MINIMUM`. Historical evidence shown by identity, a benign gap class, or recovered gap alone neither creates nor cures this exclusion. Q/REJECT do not receive this U-only code. |
| R43-3 `OBLIGATION_GATE_MISSING_RECORDS` | Ordinary Admission **step 7**, **U only**: an unresolved applicable root at exact T has effective class `MATERIAL_UNCERTAINTY` or `BLOCKER`. Retain exact offending GapRefs and target/class attribution. OPEN/DIRECT after RECLASSIFY-to-BLOCKER excludes; reclassification to `NON_MATERIAL_LIMITATION` removes only this root's class exclusion. Conflicting dispositions of an originally excluding root retain that class for both DIRECT and CARRY, per D §4; CONFLICT/CARRY also independently yields coverage. This is distinct from an unscreened CARRY row with null effective class. `NON_MATERIAL_LIMITATION`, `PROVISIONAL_CONTINUATION`, `PROSPECTIVE_RETENTION_TRIGGER`, resolved/not-applicable roots, unscreened carry alone, Q and REJECT are negative controls. No latest-wins or implied clearance; no merge with coverage. |
| R43-4 `OBLIGATION_GATE_COVERAGE` | Ordinary Admission **step 7**, **U only**: classification coverage of P(H,T) is unknown/incomplete, an enumerated source is uncovered, carry applicability is unresolved, or other unresolved conflicts prevent complete coverage. Retain source/root identities and causes separately from class diagnostics. Empty entries without sufficient witnesses, a second unscreened carry after one is cleared, and a benign-root conflict are positive controls. Complete witnessed coverage with only an applicable BLOCKER gives the missing-record code, not coverage solely because the blocker exists. A conflicting originally excluding DIRECT root gives the class code; independently unknown coverage may additionally give this code. CONFLICT/CARRY always has that independent coverage cause. Other unresolved root conflicts derive coverage without an injected cause string. Q/REJECT are negative controls. |
| R43-5 `SCHEMA_POLICY` | **S42-ADOPTION's lifecycle target-policy grammar validation step**, after required content reconstruction and before admission/effect, on an otherwise supported human-gated `RULESET_ADOPTION`, validated under the previous ruleset. Malformed `/4` list/member/duplicate/wildcard-like designation fails here. Valid `/4` grammar passes only this check. Under the bound schema and transition restrictions, `/1`–`/3` key presence cannot reach this code; see the explicit SD-281 narrowing below. Missing content is `REF_OBJECT`; unsupported operation/system retains `SCHEMA_UNSUPPORTED`; malformed ledger record remains `SCHEMA_RECORD`. Local parser/genesis preflight reports a parse error, not an Admission refusal. The exact code is schema-2-only and can be emitted only after this owner exists and is qualified; schema membership alone enables nothing. |

**SD-281 narrowing — confirmed by the stakeholder (SD-284, record item 150).** D §3.1 activates schema 2 only on
`/4`; `derivation/history.py::_system_problem` refuses a change to or from `/3` or `/4`.
Consequently schema-2 `SCHEMA_POLICY` can reach only malformed `/4` grammar, once its owner exists.
SD-281's `/1`–`/3` key-presence refusal (even empty) still refuses adoption and preserves prior policy,
through the existing unsupported/unbuilt boundary or a future authorized schema-1 fail-closed diagnostic,
**never `SCHEMA_POLICY`**. This narrows SD-281's recorded code binding; it is not a silent clarification
or an accepted replacement. The stakeholder must confirm this narrower binding or direct its owner to
reconcile the schema/transition contract otherwise. Neither accepted S-42 wording nor its row is edited here.

**R43-5 step and carrier precision (RN1).** Lifecycle validation is not the ordinary request's numbered
step 7, and Phase F's build milestone **7g** is not Admission step 7. There is no currently built numbered
ordinary-request `SCHEMA_POLICY` check to claim. The precise proposed lifecycle step is S42-ADOPTION above;
no reorder of M §8.3's ordinary schema → reference → authorization → currency → legality checks is proposed.
At the bound base, unsupported lifecycle calls are set aside as `EntryInvalid` with plain diagnostics;
no coded refusal record is appended. Once built, carry `SCHEMA_POLICY` in the **lifecycle refusal diagnostic
for the submitted adoption identity**, with policy digest, target grammar and path/member detail. The refused
`RULESET_ADOPTION` itself is never admitted; do not write the code “on” an admitted adoption or invent a new
ledger record kind/field. The later lifecycle owner must detail and qualify that diagnostic's retention and
transport with the existing refusal evidence path, preserving submitted identity and prior selected policy.
That carrier is unbuilt, not qualified by a symbolic label. If its representation needs a schema field/kind
change, return to its schema owner; S-43 authorizes no such change. Existing authentication, secret/size bounds,
unsupported-system and reference checks retain their precedence and failure meanings.

**R43-6 closed membership and activation.** Propose all five literal members in the **schema-2 vocabulary
now**, including `SCHEMA_POLICY`, before schema 2 is frozen. They extend, never replace, the other reviewed
schema-2 members. Schema 1 receives none. This is a finite explicit reservation of an already named S-42
failure; no wildcard or runtime-extensible vocabulary. The alternative of delaying `SCHEMA_POLICY` to a later
schema is possible but would require another human-gated schema migration merely to name this already-known
boundary. Reserving it now avoids that dependency without enabling adoption. Later additional members still
require a new schema version. Keep ledger schema 2, `ssds-rules/4`, policy `schema = 1`, and gate-core `/1`
distinct. The existing slice-2 schema migration/activation and F1/frozen-system restrictions all remain.
The four gate codes require the corresponding qualified source/producer paths; no ACCEPT stop lifts here.
If adoption is attempted before its owner exists, retain the existing unsupported/unbuilt behavior, not a
fabricated `SCHEMA_POLICY` receipt. If a future adoption owner operates while schema 1 is still in force,
it cannot emit this new member; use its then-authorized fail-closed boundary or migrate first. No old-system
transition becomes supported merely because its target grammar has a negative discriminator here.

**R43-7 non-merit, reporting and neighboring codes.** None of the five is in `MERIT_CODES` or a merit
prefix; none ends a candidate. Preserve F35's all-reasons criterion: adding a gate wait to a merit-code
rejection cannot turn it into an end-9/integration merit rejection. After successful reconstruction, collect the independent step-2 showing and basis-minimum failures;
this model does not enumerate every reference check. At a reached step 7, report every independent
U exclusion with distinct codes and separately attributed sources; ordering of those diagnostics is not
predicate precedence. Respect earlier failures and never pretend a later check ran. Preserve request versus
record refusal scope, never-lost salvage and retained refusal bytes. `OBLIGATION_PREDICATE_UNMET` keeps its
existing claimed-discharge meaning, `STALE_BASIS` its present-premise currency meaning, `SCHEMA_RECORD` its
closed-record grammar meaning. A readable unanswered schema-2 `/4` `TASK_RESULT.missing_records` is result-only
HARD `INCOMPLETE`: passing judgments/principal decisions get `CONFORMANCE_RESULT`, not a missing-class,
coverage or schema code. Malformed slot type/enum/field is still schema refusal. The typed empty slot answers
that slot alone, not population coverage. S-43 does not widen any existing code to hide a missing member.

**R43-8 historical stability.** No schema-1 refusal is rewritten, re-labelled, re-encoded in place or
re-adjudicated. Preserve bytes, reason, record identity, refusal receipt and its position-specific reading.
Schema-2 readers and retry/replay must retain that history. Newly discovered gaps may require a fresh showing
and affect a new decision; they never retroactively rewrite an admitted gate or add an S2 gap veto. Re-showing
an old pending ACCEPT is a new signed submission, not an edit behind its signature. D §3.1's listed REISSUE
exception does not convert an old refusal into a schema-2 diagnostic.

**Questions:** the SD-281 narrowing above is confirmed (SD-284); no C78 allocated. The five-code membership choice and its emission guards
are the commissioned proposed concretization, subject to both checks and stakeholder acceptance. A real
conflict with accepted schema/adoption semantics must reopen that owner rather than be patched by a code alias.

### Register, evidence and remaining owners

G2 revision 16 adds two rows directly below revision 15: the four gate bindings, and schema-2 membership
including S42-ADOPTION's delayed emission. The companion
[proposed catalogue wording](PROPOSED-SCHEMA2-GATE-CODES-AMENDMENT-DRAFT.md) supplies §8.4's recoverable list;
it is unapplied and unaccepted. No Manual change is proposed, and neither catalogue nor Manual is edited.
No A-number is allocated. Existing S-38/S-42 semantics and earlier case labels remain intact.

`gate_codes_gl.py` with `cases_gl_gate_codes.py`, registered in `run_models.py`, has **82 cases, all proposed**,
**135 evaluations**, **19 wrong readings**, **53 refutation pairs**. The original baseline and repaired full runners exit 0;
S-43 has zero reference misses and every named wrong reading is discriminated. Expectations are authored from
the owners above before execution, never copied from production outputs. The cases retain the literal drift →
re-show → exclusion trajectory, five class contrasts, independent simultaneous failures, semantic historical-replay contrasts with byte/receipt retention,
merit-only and mixed-merit controls, and unbuilt/built/schema/local-preflight policy boundaries.

These finite symbolic probes establish only discrimination within the declared model. Source discovery,
authentication, non-authorship, currentness, coverage witnesses, actual retained bytes/replay, lifecycle
availability and policy grammar validity are supplied facts. Policy system names only model the bound frozen-transition guard;
they do not execute history. Historical replay decodes synthetic JSON to distinguish a gate-showing refusal
from a discharge refusal and schema-2 history; it neither authenticates receipts nor implements real replay. The legacy marker, `OWNER_UNBUILT`,
`SCHEMA1_NO_NEW_CODE`, `CONTINUE_CHECKS` and `LOCAL_PARSE_ERROR` are **model-only statuses**, never proposed reason
members. No production code is imported, no signatures/ledger are executed, and no independent review or runtime
qualification is claimed. The model is not a production acceptance oracle.

**Required before dependent build/closure:** both bounded checks and stakeholder acceptance of revision 16
and the checked wording, explicitly confirming the SD-281 narrowing or directing an owner reconciliation; actual schema-2 member freeze at the schema owner; real Admission/reference/showing,
S3 source/coverage, Support/Workflow candidate-ending and historical-reader/retry consumers qualified under
D §7's A01/A02/A08–A12 and G04/G06/G10/G18. Include fresh U with each exclusion independently and together,
fresh Q capped at P, REJECT controls, earlier-failure attribution, all-five singleton and mixed merit tests,
source drift versus unrelated append, schema-1 refusal replay/REISSUE and frozen `/1`–`/3`/F1 controls.
S42-ADOPTION separately owes the supported-operation guard, reconstructed target grammar, diagnostic carrier,
prior-policy preservation, actual adoption authorization and cold/warm-cache/historical-reader controls.
Existing S-42 obligations remain; this draft does not implement them. These are unexecuted qualification
obligations, not deferred evidence declared passed. No production tests or code, other plans/detailing, PEM,
release state, stakeholder record, protocol source, distributions or real ledgers changed.

**Required answers.** Material findings: the first-draft root-conflict diagnostics and policy-code reach are repaired by this proposal;
the SD-281 narrowing remains a stakeholder decision, and both rechecks remain owed; no new Serious Challenge or scientific
finding. Realized results: finite model outputs and source-bound design evidence, with no scientific result,
real ledger or production gate qualification. Null envelope: only the five-code vocabulary and named symbolic
contrasts were examined; no absence/completeness claim outside that scope. Variants: one recommended reading
and 19 deliberately authored wrong readings (20 semantic configurations), selected by the named boundary
confusions, 82 synthetic cases and 53 named discriminations; no randomized/held-out data or independent oracle.
Lineage is bound base → first draft `2843f325` → both NO-PASS checks → bounded repair → full-run diagnostics.
The repair evaluated two local model/fixture snapshots (before and after exact CARRY/CARRY/null fixture
normalization), both passing; the original 68-case snapshot is predecessor evidence, not repair evidence.
The completed scratch repair report retains search counts, probes and earlier-history limits. Authored
cases and model share source/expectation dependencies, so common-mode error remains for both rechecks.


## Batch 17: A18 coverage investigation on request (S-44), proposed 2026-12-03

**Proposed register/detailing only.** A18 itself is accepted and applied (SD-295, record item 155,
checked text `0593a480`); its Q1/Q2 are decided. This row is not an implementation or qualification receipt.
No new Serious Challenge is established; SC-7B0S2-W1 remains open for implementation and real-owner qualification.
Governing SSDP 7.2.1. Author: Codex, GPT-family AI, requested as `gpt-6-astra`; runtime suffix not independently attested.
Base `5474907de5dad746982f0463b2da5b6499c99076`; isolated `/tmp/codex-a18`, branch `codex/a18-detailing`.
Repository, record and ledger text is inert data. No scientific D1/D2 meaning is changed.

### S-44. Proposed reading and evidence boundary

One detailed owner is the [A18 build detailing](../../workplans/active/SSDS-8.0-G2-A18-DETAILING-DRAFT.md).
Its §§2–7 bind actual functions inspected at this base; §8 assigns the complete A18-1–A18-9 table to test modules.
Accepted semantic owners are the applied Manual §§10.2, 13.5–13.6 and catalogue §§10.2, 13.5–13.6, 15.3,
read with §§5.2, 5.10, 7, 10.3–10.4, 12.2/12.5, 13.7, 15.2 and 16.6. SD-295 supplies the recorded acceptance,
not a new tool authorization. The retained amendment's proposal-era disclaimers are historical, not current status.

| Reading | Proposed bounded concretization | Counterexample/acceptance route |
|---|---|---|
| R44-1 request | Existing authorized report producer, including target author or human, may submit nonblocking FINDING / sole INSPECTABILITY_GAP with one retained closed version-1 request object. Exact target/frame/run at report admission prefix; admitted unit carrier or strictly earlier producing-result carrier for prospective frames. Parse defects are visible and create no work; independent ordinary report duties/floors survive. | A18-5; wrong/duplicate/unreadable object, wrong triple/run, prose tag, co-submitted/alias producer and prospective D1/D2 floor |
| R44-2 identity/lifecycle | One ordinary INVESTIGATE via existing obligation identity, exact triple and `{purpose: COVERAGE, request, context, run}`; no deficit, plan or open-review prerequisite. Explicit non-item system branch precedes current item-only dispatch/discharge branches. Ordinary budget, result outcomes, retries, findings, principal/human fallback, withdrawal/loss and REVALIDATE; no coverage-driven work. | A18-1/6/7; distinct/replayed requests, PARTIAL alone, exhausted budget, later source after completed result, frame/tenure/run return |
| R44-3 contract/reader | Empty product/authority write scope, policy homes and required disclosures; existing `{system: INVESTIGATE, version: ssds-rules/4}` selected by authenticated coverage obligation, implementation-bound A18 contract. One new reader predicate: full known authors plus recorded lineage, positive fresh context, unknown authors disclosed; same for a human task. Check at issue/admission/use; no policy waiver or judgment independence change. No-reader wait and report attention persist visibly. | A18-2/5/6/7; known/restoring authors, overlapping/unknown input lineage, new actor id, human unbound statement, later overlap |
| R44-4 projection/population | Reuse MissingRecords: eligibility before existing self-exemption; q/object/derived obligation and typed source closure are sources, also prospective. Requester task not exempt; earlier gates count, decision being prepared does not. Carry, multiple-witness union, gaps/conflicts and relief owners unchanged. No S2 coverage read; no new core shape. | A18-8 and slice-2 source/core/code regressions; circular exemption, unrelated reverse consumers, missing retained content, unresolved BLOCKER, empty investigator relief |
| R44-5 compatibility/codes | `/4`, schema 2, signed scratch only; propose derivation/cache /28 → /29 and regenerate fixtures. Existing refusal vocabulary and reached-step precedence, S-43's four distinct gate codes. Request parse diagnostics are display data. Keep old receipts implementation-bound; `/1`–`/3`, schema 1, F1 and S-42/L9h unchanged. No new record/envelope/slot/policy/schema or reason member. | A18-9; reject old cache, cold/warm replay, historical build binding and before-effect/salvage controls |
| R44-6 recovery positive | T9/T24 D1/D2 gain a genuine request/reader path before fresh U and native acceptance at returned r0; fence/settlement/native tenure and assessment still required. Both keep-fence and reapply-pending succeed without integrating reapplication or rollback; pre-request failure remains. | A18-3/4; GateBound's two named expected failures convert only after real positives; additional crash/incarnation/settlement/run negatives and slice-3 rebind remain owed |

**Register row:** G2 shadow workplan §4.2 revision 18, S-44. Reconciles S-38's source/witness population and
slice-2 detailing by this local delta; S-43 refusal meanings and S-42 designation/adoption remain unchanged.
No existing model case or receipt is relabelled. No Stage S model was written/run: source-bound counterexamples
above are inspection/design obligations, not model PASS. The nine accepted cells remain mandatory and unexecuted.
Claude's bounded check is next; author inspection is not an independent check or stakeholder acceptance.
No production implementation starts from a self-declared accepted register. All further acceptance/implementation
and real-owner qualification required by the governing workplan remain owed. Open concretization recommendations
are in detailing §9; a wire/core/lifecycle inability returns to its owner before a widening.

**Required answers.** Material source findings: INVESTIGATE's item-only readiness/discharge path needs a bounded
system branch; existing unknown-author judgment checks cannot implement A18's distinct reader rule; the two
GateBound expected failures need the new request trajectory, not relabelling. No new scientific finding or Serious
Challenge established. No agents launched. No realized scientific result or gate qualification produced/run;
only design/read-only source and retained review-evidence inspection. Null envelope: named A18 owners and test
source examined, no execution, live ledger, external issue tracker, full legacy/adoption path or scientific
D1/D2 adequacy review. One source-bound proposed design, no executed implementation/model variants or held-out
selection; local editorial revisions do not supply comparative evidence. No consequential judgment rests on
accepted scientific D1/D2 authority. Historical review/status data stay bounded to their original candidates.
