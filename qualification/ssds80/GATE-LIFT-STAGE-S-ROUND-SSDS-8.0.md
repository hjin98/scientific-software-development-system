---
kind: ssds-stage-s-round-record
governing_protocol_version: 7.2.1
target_system_version: 8.0.0
plan: workplans/active/SSDS-8.0-G2-GATE-LIFT-PLAN.md (§3; SD-131 lets the round run before P1 and P2)
status: >-
  batch 10 (S-25 to S-28, L9f) proposed 2026-11-20, not checked, its questions C53-C58 not asked; batch 9 (C39, S-24) raised SERIOUS CHALLENGE SC-S24 against SD-190's premise, decided by SD-221 (SD-190 replaced: an ADMISSION entry is not an intake object) and SD-222 (the review gap to a later Manual amendment batch), record item 136, its reading and cases accepted after the bounded GPT-family check passed at e68a4a88 (register blob 8c0ccd28); batch 8 (S-18 to S-23) decided by SD-210 to SD-216 (record item 132), Claude cross-family review PASS, the application's bounded GPT-family check NO-PASS B1 repaired and rechecked PASS at 33c646f1, rows accepted; batch 7 (S-15 to S-17) proposed, not checked; batch 6 (L4's S-11 to S-14), decided by SD-161, SD-162; its revision 1: its check NO-PASS B1-B4 repaired (S-11 and S-13 decided by accepted texts, S-12 settled, S-14 a tension for the stakeholder), not re-checked; batches 1-5 complete for P2 (batches 1-5 checked and repaired; S-4, S-5, S-6 and S-10's genesis mapping routed to a Manual amendment (Q-L4); recurrence's firing points to the stakeholder (Q-L5); Reviewed in the gate-lift plan's P2, PASS at 20b4830b; its register rows accepted with G2 workplan revision 5, SD-136; S-4 to S-6 settled by A11, SD-138)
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

## Batch 10: the cutover and rollback forms (S-25 to S-28), proposed 2026-11-20

<a id="batch-10-the-cutover-and-rollback-forms-s-25-to-s-28-proposed-2026-11-20"></a>

**Status: proposed, not checked.** Governing SSDP 7.2.1. Claude (Anthropic family) drafted this batch for the
gate-lift plan's L9f (§4.11). It is AI-asserted, not stakeholder acceptance, and no row here binds until its check
passes and the stakeholder answers C53-C58. S-29 is not drafted: it is conditional on L9e's reading.

**What needs the stakeholder, first.**
- **No item stopped as a Manual question.** Each model below uses only semantics the Manual or catalogue states.
  Three points are readings of ambiguous accepted text, and each is put to the stakeholder with its alternative:
  - S-25's baseline binding (C53 (c));
  - S-26's condition 6 (C55);
  - S-27's "separately governed change" (C57).
  Survey B's SC-cand-1 and SC-cand-2 are not raised as SERIOUS CHALLENGEs: the texts below decide each well enough
  to build, failing closed.
- **S-28 does not dissolve.** On the built rules, two memory uncertainties can be outstanding at one item-level
  review, so SC-C9-1's condition holds. C58 asks which change closes it. The same reading finds a related gap
  outside item-level reviews: an integration can carry an uncertainty that no judgment accepted (F-S28a below). That
  is a static reading, not probed.
- **Wording clarifications** for the later Manual amendment batch (the SD-120 and SD-222 pattern), none a
  precondition:
  - the singular, repository-wide "pre-cutover baseline" of §0.4 B3 and §29.7 beside a subject's own `LEGACY(p)`
    (S-25);
  - catalogue §19.5's "the cutover gate" (S-26);
  - §19.5 (2)'s "a separately governed change" (S-27).

Model `models/cutover_gl.py`; cases `models/cases_gl_cutover.py` (39 cases; settled misses 0; 14 refuted readings,
all reproduced). Three alternatives the stakeholder may choose are computed but not refuted: `separate_gate`,
`authoring_route`, and the held source mode (inside its case). A scratch mutation pass over the model ran nine
mutants, and all are killed. One mutant was first written so that it changed nothing; it was rewritten, and that
rewrite is killed.

### Bindings

Repository commit `1b4f00de1bf129e8d9b44ca50a81b403ce87f9d8`. Blobs:
- the Manual `38f75696`: §0.4 (B1-B3, M6), §0.6, §3.5, §16.11 (g), §19.1, §19.3, §19.5-§19.7, §19.9, §28, §29.7, §32.2;
- the catalogue `90bf3eae`: §3.4, §4.4, §7.4-§7.6, §10.2, §13.3, §19.5-§19.7;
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

Surveys B and C (`6fac10e9`, `9f4711c0`) and `PROTOCOL-RELEASE-STATE.yaml` are read as data, not authority. PEM
stays cold: no trigger fires. This designs new forms; it reworks no mature mechanism and recovers nothing. No D1 or D2
authority is read or changed. No realized result is produced or reviewed.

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

**(a) The source mode.** The two readings give the same frame on every admitted history
(`source_mode_readings_agree_on_every_admitted_history`):
- **a signed `from` member**, checked against `s`'s admitted mode at the record's own admission;
- **the held mode**, `s`'s mode read at the record's position, with no member.

They differ in one way. A record that misnames the mode it leaves is refused at once under the member, while under the
held reading no such record can be written (`a_wrong_source_mode_is_refused_at_the_records_own_admission`).
**Recommended: the member.** It lets the human's signature name the `LEGACY(p)` it leaves, which is the `p` the
quiescence list is about ("runs bound to `p`"). It makes the subject's record the unit form's twin (§19.5: "recorded
and admitted as a subject's cutover record is"). It also gives S-25 (c) a ledger fact to read. It is an in-place
schema-1 change, so C53 asks for it.

**The form (recommended).** Every record with `NATIVE` on one side uses one shared form; 6b's `{subject, mode}`
stays for non-`NATIVE` subject moves only (GR29), as does `{unit, from, to}`.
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
- **No run twice:** a duplicate is refused even with another disposition (S-8's B8, and R3's and R9's uniqueness).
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

**(c) Whose baseline.** Manual §19.7: "version rollback to the immutable pre-cutover baseline (B2) ... resume the
pinned baseline process there ... The `MODE_TRANSITION` back to `LEGACY(p)`". §19.1: a unit goes "only to a `LEGACY(p)`
subject, by a human-gated record naming the baseline from which that process resumes".
- **The reading (recommended, C53 (c)):**
  - **A subject** rolls back only to the `LEGACY(p)` that its current `NATIVE` tenure was cut over from (the enacting
    cutover record's `from`). The words that settle it are "back", "resume", "pre-cutover", and §19.5's reuse of
    the symbol `LEGACY(p)`; B1 adds that older version-bound work stays under its declared version.
  - **No baseline exists** for a subject cut over from `UNGOVERNED` ("an `UNGOVERNED` subject cut over has none",
    §19.1, §32.2), nor for one that no cutover made `NATIVE` (a `NATIVE` genesis). Both are refused
    `ENACTMENT_ROLLBACK`.
  - **A unit** may roll back into any `LEGACY(p)` subject, as §19.1 says. Its baseline is that subject's process.
- **Weighed against, each refuted by a case:**
  - `any_legacy`: any `LEGACY(q)` with a release entry, which would let an ex-`UNGOVERNED` subject "resume" a process
    it never had;
  - `repository_baseline`: the repository-wide value, "currently 7.2.1".
- **The tension, disclosed.** §0.4 B3 ("the pre-cutover baseline is resolved from `PROTOCOL-RELEASE-STATE.yaml`") and
  §29.7's table ("currently 7.2.1") speak of one repository-wide baseline. The two readings coincide whenever
  the subject's `p` is that value, which is every Case B subject on today's fixtures. They differ only for a subject
  under an older `p`, and there the reading follows §19.7's "back" and B1. A wording clarification may follow. If the
  stakeholder prefers the repository-wide reading, it needs a ledger fact that names that baseline, which no text
  gives, and it then becomes a Manual question.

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
- its protocol is the target's and, for a subject, the pre-cutover `p`;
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
- a subject's rollback only to its pre-cutover `LEGACY(p)`, refused from an `UNGOVERNED` origin or with no cutover
  (`ENACTMENT_ROLLBACK`);
- the record's form refusals at its own admission.

Evidence: S-25's 20 cases. Closes B9-G2 to B9-G4 once C53 is answered. Needs SD-187's later confirmation (C53).

**Still failing closed meanwhile:**
- every `NATIVE` record, refused `SCHEMA_RECORD` (`schema.py:818-819`), or at `admit_lifecycle` and replay
  (`mode_moves.py:279-280`; `history.py`'s fold raises `Undecidable` under `/3`);
- `cross_mode_moves` skipping `NATIVE` edges, so a crossing is `STRUCT_MODE_MIXED`.

### S-26. Condition 6 and the cutover gate (B9-G7; Manual §19.5 (5)-(6); catalogue §19.5, §7.5, §10.2)

**The question.** Is the signed cutover `MODE_TRANSITION`, with condition 5's attestation, the cutover decision? Or
is a separate decision owed on a derived "cutover gate", and if so with what identity, holder and currency?

**The reading (recommended, C55): the record is the decision.**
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

**Identity, holder and currency under the reading:**
- **Holder:** the subject's domain `cutover_holders` (for a unit's cutover, `T`'s domain). With none designated, the
  record is refused (B9-G6 below).
- **Currency:** the enactment. The record acts only in its enactment's frames, once per enactment, and never after
  the carrier integrates, so a new iteration needs its own record (`condition_6_is_current_only_in_its_own_enactment`).
- **Gates:** the carrier item's ordinary gates on `s`, in the run `rid` that is `X`'s enactment.

**The alternative (C55 (b)): a separate system gate.** `GATE(cutover)` on `(s, σ, r)` would be derived only in a frame
where the record acts. It would be held by `cutover_holders`, answered by a `GATE_DECISION` in frame `id(X)`, in the
run that is `X`'s enactment, with its term read by condition 6 alone.
- **What it buys:**
  - the decision comes last, on the gate brief's evidence core (§16.6);
  - the gate gives `REJECT`, supersession and qualification.
- **What it costs:** new register text for every part of that gate, and a rule for a `QUALIFIED` decision. Whether a
  qualified decision enacts would be a further choice.

**The costs of the reading, disclosed:**
- **The decision comes first.** The record must be admitted before `ACCEPT(s)` is derived in the frame, so the
  decision precedes the owner's acceptance. Conditions 1-5 stay mechanical enactment conditions at integration, and
  condition 3 is a separate judge's.
- **No decline route of its own.** Before integration the human can stop the cutover only by ordinary routes: a
  report, a challenge, or withholding a gate the item requires. Afterwards there is a rollback.

**Model.** The cases show:
- the integration enacts with the record and conditions 1-5, and no gate decision
  (`the_signed_record_is_the_cutover_decision`; `separate_gate` computes `PENDING`);
- the frame derives `ACCEPT(s)`, `REVIEW(s, r)` for D1/D2 and the item's gates, and nothing before the record acts;
- condition 6's currency is the enactment;
- only the designated human records it, and never twice in an enactment or after integration.

**Proposed register row.** §19 row, condition 6 (S-26): **ACCEPT as read**, adding the reading above. Evidence:
S-26's six cases (B9-G6's and B9-G11's included). Closes B9-G7 and survey B's SC-cand-2 once C55 is answered.

**Still failing closed meanwhile:** no subject cutover record is admissible (`engine.py:1054-1055` requires the
`ADMITTED` frame), so no cutover frame or condition exists.

### S-27. Condition 2 for a subject (B9-G10; catalogue §3.4, §4.4, §13.3, §19.5)

**A reading first.** The catalogue settles most of this.
- **Which units:** each unit of `s`'s scope that the carrier changes, the composite's parts included. For a unit's
  cutover, only the moved unit (§19.5 item 2, A11). An `EQUIVALENCE` targets `(u, r_from, r_to, class)`, one unit,
  and A11's §19.3 uses the same per-unit test.
- **Which revisions:** from the unit's revision in the pre-cutover triple to its native revision, `X`'s. By S-16, a
  head change to one of `X`'s own units sends it to a new iteration, so the pre-cutover revision is `rev(u, B)`.
- **Which equivalences:** a path of current, unvetoed hops of a class covering `MIGRATION`: `MIGRATION`, `EDITORIAL`
  or `REPRESENTATION`. Catalogue §4.4 says "`MIGRATION` covers only `MIGRATION` entries and the cutover condition"
  and that the two meaning-preserving classes cover every class. Each hop counts in its recorded direction (§4.4).
  A11's undirected walk is stated for the status alone. A `MIGRATE` carrier's required review is that equivalence
  (§13.3).
- **An unchanged tree** (`tree(C) = tree(B)`, which catalogue §19.5 provides for) holds condition 2 vacuously: no
  revision changed, so there is nothing to relate.

Weighed against, each refuted by a case:
- `whole_subject`: one equivalence for the subject;
- `strict_class`: only `MIGRATION` judgments count;
- `needs_equivalence_on_unchanged`: an unchanged tree still needs an equivalence.

**Not settled: "a separately governed change".** No text says what record establishes one. Two readings:
- **(i), recommended, C57:** "separately" means a change other than the carrier. A carrier that changes meaning fails
  condition 2. The meaning change is made before the carrier's base, under the legacy process, or after the cutover
  as a native change. This needs no new record and fails closed.
- **(ii) `authoring_route`:** an `AUTHOR` carrier's own authoring governance (its `REVIEW` and the domain-class
  `ACCEPT`, §13.3) is the separately governed change. Condition 2 would then hold for every D1-D3 carrier, beside
  condition 3.

The model computes both (`a_meaning_change_in_the_carrier_is_not_separately_governed`). Choosing (ii) means reading
D3 text, so it goes to the Manual owner as a clarification. It is not a precondition, because (i) can be built.

**Proposed register row.** §19 row, condition 2 (S-27): **ACCEPT as read** (i), with C57's alternative recorded.
Evidence: S-27's seven cases.

**Still failing closed meanwhile:** no cutover integrates (S-26's refusal), so condition 2 is never read.

### S-28. Template 5 with several uncertainties (SC-C9-1; plan §4.2's L2e reading; S-10 item 5; SD-146)

**The question.** Can two memory uncertainties be outstanding at one item-level review? The accepted L2e reading has
an item-level review carry "each enactment's uncertainty, unless a passing review of that transformation records the
same `memory_uncertainty`". S-10 item 5 and SD-146 make the member a single `{obligation, cause}`.

**The answer: yes, on the built rules.** Here is the path. The cause of a route-1 uncertainty is read in `X`'s frame
at the head:
- Template 5 checks a passing `REVIEW(X)` against `X`'s current result, read in the frame at the review's head
  (`legality.py:438-447`).
- Once `X` integrates, the result is evaluated at the head its integration merged onto (`conformance.py:839-849`).
- The integration requires `REVIEW(X)` discharged and re-reads no uncertainty (`engine.py:2382-2407`). Template 4
  still passes while the reader stays `UNREADABLE`.

So when the reader's failing cause changes between a part's review and its integration (the pipeline names several
causes: `NO_ACCEPTED_PUBLICATION`, `ABSENT`, `PARTIAL_COMPOSITION`, `UNPARSEABLE`, `CONFLICTING_COMPOSITION`), the
integrated result states `(o, B)` and the review recorded `(o, A)`.
- **Two parts, two uncertainties:** a partitioned item with two such parts owes two, under distinct obligations
  (`two_drifted_parts_leave_two_uncertainties_on_the_built_rules`).
- **The enumeration agrees:** over every history of up to two parts the built rules reach two
  (`at_most_one_fails_on_the_built_rules_and_holds_under_option_a`).
- **SC-C9-1's hypothesis is refuted:** `review_guarantees`, "template 5 on `REVIEW(X)` records it before
  integration", is refuted by the first case.

So the item does not dissolve into L9c's check.

**Two readings hold whichever option is chosen:**
- **Only judged work is carried.** The review carries the uncertainty "where an independent review judges the
  result's work" (Manual §16.11 (g)(1)). The item-level target names each part's latest integration (catalogue §3.4
  type 3; `items.py:1020-1035`). So an unintegrated iteration's uncertainty, such as a `NO_PASS`ed first iteration's,
  is not carried. The brief does carry it today, since it lists every enactment with a transformation
  (`briefing.py:461-464`). `as_built` is refuted by `an_unintegrated_iteration_is_not_judged_work`, and
  `only_each_parts_latest_integration_is_judged` covers an earlier integration of the same part.
- **The current result is read.** Each enactment is read on its current result (R46, and template 5's
  `current_result`), not its first (`briefing.py:464` reads `e.result`). `first_result` is refuted. Re-attestation
  itself is S-17's, proposed and not checked.

**The options (C58).**
- **Option A, recommended: close the drift where it arises.** An integration waits, as a non-merit refusal with the
  candidate kept pending, until a passing review of `X` it relies on records the uncertainty the result states in the
  integrating state. A re-review then lets it integrate. This realizes Manual §16.11 (g): "No permissive effect of a
  result that states an uncertainty therefore exists before the uncertainty is accepted", and "The work's permissive
  effects all pass through that judgment". It has the same shape as §8.3 step 7's re-read of offer items in the
  integrating state. With the judged-work reading, the item-level carried set is then empty on every enumerated
  history (`carried_is_empty_on_every_history`), and the single-object form stands with no schema change.
  - **Template 5 on an item-level review** then requires the member to be absent. A carried set of two or more
    cannot be reached; if one occurred it would be refused, fail closed, as a defect.
  - **The route for the re-review is the detailing's.** It is either `REVIEW(X)` derived open again while no acting
    passing review records the integrating-state uncertainty, or the author's own superseding review (R8's route).
  - **Disclosed:** this is a property of the rule's two clauses, not independent evidence. It also re-decides the
    accepted L2e design, which tolerated the residual by carrying it to the item-level review.
- **Option B: the member becomes a list** `memory_uncertainty: [{obligation, cause}, ...]`. Template 5 then compares
  sets, and the brief already lists several. This is an in-place schema-1 change, SD-146's precedent. It leaves
  F-S28a open for every item that owes no item-level review.
- **Not offered: survey C's interim,** refusing a passing item-level review when more than one is owed. It leaves a
  ready obligation that no answer can pass, a defect under Manual §10.3.

**F-S28a, a static reading, not probed.** Under the built rules, an integration whose route-1 cause drifted after its
review integrates with an uncertainty no judgment accepted. For an item that owes no item-level review (no
partition, no carried review), nothing ever accepts it. That is against §16.11 (g)'s "No permissive effect ...
before the uncertainty is accepted". It is to be probed on a fixture at L9c, beside C9-G5. Option A closes it and
option B does not. If it is confirmed and C58 takes option B, it is a separate defect for the S-10 row's owner.

**Proposed register row.** The S-10 row's template 5 and §4.2's L2e reading (S-28): **REPLACE** by option A (an
integration-time re-read, waiting, and the item-level carry over judged work on current results), or by option B's
list member, as C58 decides. Evidence: S-28's six cases.

**Still failing closed meanwhile:** an item-level review is refused by `gated` on every system (C9-G1), so template 5
on it is never reached. Template 5 on `REVIEW(X)` stays as built. F-S28a stays unprobed and is disclosed at L10 if it
is not closed.

### Readings without a Stage S item (§4.11), each checked with the part that consumes it

- **B9-G5, the reconstruction minimum (Manual §0.6, §19.5 (1); R156).**
  - A `[domains.<D>]` key, proposed as `reconstruction_minimum`; the name is C53's to confirm.
  - Its value is one status token: `OPAQUE`, `PARTIAL` or `RECONSTRUCTED`.
  - Absent, it means §0.6's default: `RECONSTRUCTED` for D1-D3, `PARTIAL` for D4.
  - A wrong type, an unknown token or a list raises `ValueError` in `Policy.parse`, as R156's keys do.
  - §0.6 makes policy the owner of a change, and the default is a default, not a floor. So any of the three tokens is
    allowed.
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
  - **61cd09b N6 (b)** asserts no retry "since no owner text states one", so it does not say otherwise.
  - **Disclosed:** a condition that cannot become true within the enactment, such as a standing `NOT_EQUIVALENT` on a
    changed unit, leaves the candidate waiting on that judgment's ordinary disposition routes (§5.10), not ended.
  - **`ENACTMENT_ROLLBACK`.** Under S-25's shared form, A11 #10's two rollback refusals (no baseline; to `UNGOVERNED`)
    arise at the record's own admission, as a lifecycle `EntryInvalid` reason with no merit class. At integration, a
    move out of `NATIVE` with no record at all stays `STRUCT_MODE_MIXED`. L9a's index maps
    `cases_a11_model.py`'s `move_out_of_native_is_a_rollback_to_legacy_only` accordingly (R198's pattern). If 7b-iii
    finds an integration-time case, it is non-merit.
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

- **F-S28a, D4 or register (S-10 row):** an integration can carry an uncertainty no judgment accepted (S-28). Static;
  to be probed at L9c. Option A closes it.
- **F-S28b, D4 (`derivation/briefing.py:461-464`):** the item-level brief lists unintegrated enactments and reads each
  enactment's first result. It has no live effect while item-level reviews are refused (C9-G1). It is aligned at L9c
  with whichever template 5 C58 chooses.
- **Plan notes:** R156's absent-`cutover_holders` sentence (B9-G6); L9e's "before 7a, since suspended tasks are open
  tasks for the quiescence list" (S-25 (b)); L9a's index mapping of A11 #10 (B9-G11).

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

**P2 attempt 2 (`cc7117f5`): NO-PASS** (`qualification/ssds80/GATE-LIFT-P2-REVIEW-SSDS-8.0-CC7117F5-DIFFERENT-FAMILY.md`).
The attempt-1 repairs held, and its 16 mutants are killed. Three blockers:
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
