---
kind: ssds-stage-s-round-record
governing_protocol_version: 7.2.1
target_system_version: 8.0.0
plan: workplans/active/SSDS-8.0-G2-GATE-LIFT-PLAN.md (§3; SD-131 lets the round run before P1 and P2)
status: batch 7 (S-15 to S-17) proposed, not checked; batch 6 (L4's S-11 to S-14), decided by SD-161, SD-162; its revision 1: its check NO-PASS B1-B4 repaired (S-11 and S-13 decided by accepted texts, S-12 settled, S-14 a tension for the stakeholder), not re-checked; batches 1-5 complete for P2 (batches 1-5 checked and repaired; S-4, S-5, S-6 and S-10's genesis mapping routed to a Manual amendment (Q-L4); recurrence's firing points to the stakeholder (Q-L5); Reviewed in the gate-lift plan's P2, PASS at 20b4830b; its register rows accepted with G2 workplan revision 5, SD-136; S-4 to S-6 settled by A11, SD-138)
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
