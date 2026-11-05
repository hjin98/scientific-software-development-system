---
kind: architecture-manual-amendment-proposal
amendment: A11
amends: orchestrator/docs/ssds-8.0-architecture.md (SSDS-ARCHITECTURE-MANUAL 1.0.0, accepted-current, A1-A10), blob 438cb113b155c2e79715430338a543615fa7f143 at c7bfe55807ef8cdd2057355e9a563f86fdaed89b
status: accepted (SD-138, stakeholder decision record item 96, 2026-11-05) at revision 4, blob 6c493596, and applied to the Manual (blob 38f75696); history: revision 4, repairing P2 attempt 2's GC1 and adding the §16.11 (e) precedence SD-135 settles; revision 3 at cc7117f5 Reviewed different-family NO-PASS, GC1 and the SERIOUS CHALLENGE GB2; revision 0 at d5542225 checked same-family NO-PASS, B1-B4; revision 1 at 85c8f8af re-checked NO-PASS, R-B1 to R-B4; revision 2 at e0610200 sent to the P2 Review, whose attempt 1 ended without a record, its leads repaired here; all in §10)
protocol_version: 7.2.1
target_system_version: 8.0.0
decision: SD-134 (stakeholder decision record item 94); SD-135 (item 95) adds the loss-boundary precedence of §16.11 (e)
design_input: qualification/ssds80/GATE-LIFT-STAGE-S-ROUND-SSDS-8.0.md (S-4, S-5, S-6 and "Checks"); qualification/ssds80/GATE-LIFT-STAGE-S-S10-DRAFT.md (item 1 "Foreign", §O-13)
model: qualification/ssds80/models/a11_model.py, qualification/ssds80/models/cases_a11_model.py (revision 4: 101 cases, 31 refuted readings; the precedence in models/pem_gl.py, cases loss_boundary_review_required and stale_outranks_a_frame; revision 3: 99 cases; settled misses 0; 30 refuted readings, all reproduced; the re-check's 18 mutants killed but one equivalent, the author's 52 killed, the P2 attempt's 16 and the author's seven new ones killed, and the revision 3 check's 17 killed but one equivalent)
review: revision 0 same-family check NO-PASS (B1-B4, notes 1-8); revision 1 narrow re-check NO-PASS (R-B1 to R-B4, notes 1-8); a different-family Review with the gate-lift plan and G2 workplan revision 5 (gate-lift plan P2), then the stakeholder's acceptance (P3), as SD-134 says
companion: SC-G2's amendment (SD-125) stays separate; it reads the reconstruction status A11 defines (§19.3)
d4: not authorized; no register row for S-4, S-5 or S-6 is drafted until A11 is accepted
active_serious_challenge: none; P2 attempt 2's GB2 against Manual §16.11 (e) and §32.2, answered by §4.13, closed by this amendment's acceptance and application (SD-138)
---

# SSDS 8 Manual amendment A11 (accepted): offered-candidate intake, reconstruction status and units crossing modes, and the repository identity a ledger declares

```text
STATUS:      ACCEPTED (SD-138, 2026-11-05), revision 4, after the bounded different-family re-Review of
             20b4830b passed it; applied to the Manual word for word. Below is the text as accepted.
             History:
             Revision 0 (d5542225) was checked same-family NO-PASS (B1-B4), revision 1 (85c8f8af)
             re-checked NO-PASS (R-B1 to R-B4); revision 3 repaired the leads of the P2 Review's
             attempt 1 on revision 2 (e0610200); attempt 2 on revision 3 (cc7117f5) was NO-PASS (GC1, and
             GB2 against the Manual); revision 4 repairs GC1 and adds GB2's D3 edit (§4.13, SD-135).
             §10 records each repair.
DECISION:    SD-134 (item 94): draft A11 now for the four points the gate-lift plan's Stage S round
             routed to the Manual (Q-L4): S-4, S-5, S-6 and S-10's genesis mapping. SD-135 (item 95):
             add the loss-boundary precedence of §16.11 (e) (P2 attempt 2, GB2).
GOVERNING:   SSDP 7.2.1 (identities owned by PROTOCOL-RELEASE-STATE.yaml). PEM meaning stays with
             source/shared/references/project-engineering-memory*.md (S8); A11 changes no PEM field.
LEVEL:       architecture. Mechanism goes to the catalogue as proposed material settled at G2 (§0.1);
             §4.11 lists it.
EFFECT:      two record kinds (INTAKE_OFFER, an observation; REPOSITORY_IDENTITY, a lifecycle record);
             edits to §3.3, §3.4, §3.5, §5.10 (b), (c) and (f), §7.5, §8.3 steps 4 and 7, §12.3,
             §12.4, §16.5, §16.11 (a) and (e), §18.1-§18.3, §19.1, §19.3, §19.5, §19.6, §19.9, §20.3, §30, §31.2,
             §32.2, §32.3. No new primitive, component, store, tier or obligation kind.
SERIOUS CHALLENGE: none open. GB2 (P2 attempt 2): §16.11 (e) and §32.2 conflicted on a loss-crossing
             binding's state; §4.13 answers it (SD-135), closed by acceptance and application (SD-138). Points 1-4 are incomplete accepted text, not contradictory text.
```

## 1. Why A11 exists

The gate-lift plan's Stage S round settled ten items as catalogue mechanism. Its checks found that four of them could not be settled there, because each needs Manual D3 text:

- **S-4, offers.** Manual §3.4 closes the record-kind list, and nothing records an offer. SD-70 fixed `INTAKE_CLASSIFICATION`'s target, so an offer cannot be classified and its `INTAKE` would strand. Whether §18.1's "after its intake obligations are discharged" conditions integration is §8.3 text (GR27).
- **S-5, reconstruction status and units crossing modes.** §19.3 says the status is "accepted through the subject's owner", but an owner may be an agent, and no judgment exists that such an owner can give. The round's catalogue design read the status at the wrong point. It also read cutover conditions on a part, which holds no status, and it let a move out of `LEGACY(p)` bypass the carve-out (SD-126).
- **S-6, the repository link.** §19.9 lists what genesis records. A ledger's repository identity is not among them, so GR37's link is the operator's unchecked statement (SD-128's fallback).
- **S-10, the project-memory foreign predicate.** §16.11 (a) compares the memory root's project with "the one genesis records". The real genesis writes the project in owner/repo form, while a root's `project_id` is a hyphenated token. Under SD-130, this repository also starts its own memory, while genesis names the protocol project and cannot change. Until this is settled, the S-10 draft treats every root as foreign, an interim reading stricter than the Manual.

Iterating catalogue designs against D3 text would not converge (round record, "Checks"). A11 supplies the D3 decisions and leaves the mechanism to the catalogue.

## 2. Governing parents

**Manual.** S5 (absence proves nothing); S8 and T3 (memory is data; copying memory manufactures no incidence); S10 (acceptance never transfers by content); C5 and C7 (closed schema, no free text); P2 (no re-adjudication under a newer schema); M3, M5 and M6 (parts share their subject's mode; reconstruction records `PROVISIONAL`/`UNKNOWN`; quiescence); §3.4-§3.6; §4.4 (equivalence paths); §5.5 (the gate term's minimum); §5.10 (judged content, authors, independence, reach); §7.5-§7.6 (frames, enactment); §8.3; §12.3-§12.5; §15.5 (decisions owed with no report); §18 (one intake route); §19 (modes, cutover, carve-out, rollback, genesis); §20 (pins, consultation, another ledger); §16.11 (A10).

**Stakeholder decisions.** SD-70 (classification target), SD-111 (a kind or domain change fails closed), SD-113 to SD-117 (dispositions, standing, the human disposition step, no owner for an ownerless target), SD-124 (offers to Stage S), SD-125 (SC-G2; needs a status predicate), SD-126 (status and units crossing modes), SD-127 (`EXTERNAL_*` schema correction), SD-128 (the link's fallback), SD-130 (this repository's own memory), SD-134 (this amendment), SD-135 (the loss-boundary precedence, §4.13).

**Phase G readings.** GR14, GR19, GR26-GR30, GR35-GR40.

## 3. Decisions in brief, and the check findings they answer

### 3.1 What A11 decides

| Point | Decision | Manual text |
|---|---|---|
| 1. Offers | An observation kind `INTAKE_OFFER`, recorded by an authenticated human (an external or foreign-agent branch, compared with its latest admitted ancestor) or by the Dispatcher (workspace content a result does not carry, snapshotted to an isolated ref and compared with the result's candidate). Agents never record one. An offer is an intake object; classification gains the target `{offer}`; five dispositions apply. A carrier names the offers it carries in its result's closed `offers` member, and integrates only while an independent `ABSORB` of each named offer stands and no adverse disposition of it stands. `RECONCILE` derives nothing and permits nothing: an ordinary item a human authors follows (SD-114). Where the candidate gives a path the same blob an offer it does not name gives it, and no independent `ABSORB` covers that content, those paths are a required review item: the passing review must record its typed acceptance of them, and for them only an authenticated human is independent. This conditions the review, not Admission's carry test, so nothing latches and not naming buys no cheaper route. A re-offer is a new offer; a Dispatcher snapshot does not bind the obligation it was collected from. The items are read again when the candidate integrates; an uncovered one makes the integration a new iteration. | §3.3-§3.5, §5.10, §8.3 step 7, §12.3, §16.5, §18.1-§18.3 |
| 2. Status | A `RECONSTRUCTION_PROPOSAL` on a subject triple carries a status. It counts only from an authenticated human qualified for the subject's domain or designated for its cutover decision. The status is the minimum over the counting, standing records, `OPAQUE` with none. It carries across a revision change only where every changed unit has a path of current `EDITORIAL`, `REPRESENTATION` or `MIGRATION` equivalences, read in either direction, and never across a scope change. Cutover condition 1 reads it on the pre-cutover triple in the integrating state. | §12.4, §19.3, §19.5 |
| 2. Units crossing modes | Judged on the two subjects, never the unit. Every unit transition travels in frame `id(X)` and acts at the integration. Leaving `LEGACY(p)` needs the legacy owner's `LEGACY_RELEASE`. Entering another domain needs the old domain owner's release. Entering `NATIVE` is a cutover of the unit, read on the source's status and release and on the receiving subject's new revision. Leaving `NATIVE` is a version rollback of the unit, and only to `LEGACY(p)`. No unit transition enters or leaves `UNCLASSIFIED`. | §7.5, §8.3 step 4, §19.1, §19.5, §19.6 |
| 3. Repository identity | A closed list of exact locator strings, which genesis may state. A `REPOSITORY_IDENTITY` record, gated by the human policy designates (with none, an authenticated human under the trust roots in force), replaces the list. After a `PROJECT_FORK`, neither the fork's list nor any later list on its ledger shares an identity with any list in force before the fork. A list never holds a spelling another project's ledger or memory uses. The list is read at the consulted ledger's qualified head, and is self-asserted. A link failure is recorded as `NOT_ACCEPTED` without `of`, with a reason. A consultation records the `repository` it checked. | §19.9, §20.3 |
| 4. Memory foreign predicate | The root's `repository` (the PEM schema's owner/name identity) is compared exactly with the repository identities the ledger declares in the evaluated state. The genesis `project` and the root's `project_id` are never compared. A route names this project when its source is a declared identity. | §16.11 (a) |
| 5. Loss-boundary precedence (SD-135) | A binding is stale whenever the stale clause holds, a loss crossing notwithstanding; otherwise a loss crossing or a frame makes it review required; otherwise current or review required as now. Settles P2 attempt 2's GB2. | §16.11 (e), §32.2 |

### 3.2 Each check finding and where A11 answers it

**The round's findings (batches 2-4 and S-10).**

| Finding (round record) | Answer |
|---|---|
| S-4 B1: an offer cannot be classified (SD-70's target); the investigator step strands | §18.2: `INTAKE_CLASSIFICATION` targets the offer; S-3's steps run on it (`offer_can_be_classified`, `unknown_offer_cannot_be_classified`) |
| S-4 note: a standing `ABSORB` is stronger than "discharged"; a standing `REJECT` also discharges | §8.3 step 7: yes, "discharged" is an integration condition, in the form "discharged by an independent `ABSORB` with no adverse disposition standing". Bare discharge would admit a rejected offer (`standing_reject_discharges_but_refuses`) |
| S-4 note: a `RECONCILE`d offer can never integrate when named | By design. `RECONCILE` derives nothing (SD-114): an ordinary item a human authors follows, and its result does not name the offer. Any content it keeps byte-identical goes to its review as a required item (§18.3, §16.5; `reconcile_routes_rework_and_permits_nothing`) |
| S-4 note: `ARCHIVE`, `MARK_GENERATED`, `DISPOSABLE` (and `QUARANTINE`) have no meaning for an offer | §18.3: refused for an offer (`offer_dispositions_that_apply`) |
| S-4 note: uncommitted workspace content needs a Dispatcher snapshot on an isolated ref | §18.1 (`dispatcher_offer_based_on_the_candidate`) |
| S-4 note: the model's codes are names | §4.11: reason codes are catalogue §8.4's to fix |
| S-4 disclosed limit: a candidate copying offered content without naming it is undetected | Narrowed. A same-path, byte-identical unnamed copy of content no independent `ABSORB` covers is a required review item: only an attested human may pass it, and only with a typed acceptance (§18.1, §16.5; `unnamed_copy_of_a_rejected_offer_needs_an_independent_human`). Edited or renamed copies stay undetected; §32.2 and open decision 1 state that residue |
| GR27: record kind; carrier; basis when `B` is not admitted; provenance; "agent work outside its result"; the integration condition | §3.4; §18.1 (carrier, `offers`, base rule, Dispatcher snapshot); provenance §4.11; §8.3 step 7 |
| S-5 B2: the owner rule fails where the owner is an agent; §12.3's Reviewer template does not permit the kind; producer class and target type change silently | §19.3: an authenticated human qualified for the domain or designated for its cutover; §12.3 and §12.4 name it as an R3 act; the kind's target type and producer class change explicitly (§4.12) |
| S-5 B3: the status read at the carrier's base ignores a later downgrade | §19.5 condition 1: in the integrating state, on the pre-cutover triple (`condition_1_reads_the_integrating_state`, `condition_1_holds_exactly_at_the_minimum`) |
| S-5 B4: parts hold no status, so "conditions read for `u`" never hold | §19.5: read on the source's status and release and the receiving subject's new revision (`move_into_native_reads_the_receiving_subject_and_the_source`, `unit_cutover_needs_each_condition`) |
| S-5 B4: a move out of `LEGACY(p)` changes its `scope_id` and bypasses the carve-out | §19.1 and §19.6: release required, into any mode; each subject's new triple needs its own acceptance (`move_out_of_legacy_needs_the_release`, `move_from_legacy_into_native_needs_the_release`) |
| S-5 B4: a move out of `NATIVE` needs §19.7 | §19.1: a version rollback of the unit, only to `LEGACY(p)` (`move_out_of_native_is_a_rollback_to_legacy_only`) |
| S-5 B4: a record "in the same request" with an integration has no route in §7.5 | §7.5 and §19.1: every unit transition declares frame `id(X)` and acts at the integration (`every_unit_transition_declares_the_carriers_frame`) |
| S-5 note, and batches 1-4 note N5: binding to the triple resets the status after a `MIGRATION`-class change | §19.3: carried along meaning-preserving equivalences (`representation_only_change_keeps_the_status`, `editorial_equivalence_carries_it`, `equivalence_read_in_either_direction`) |
| S-5 note: the model's `STRUCT_MODE` is the code's `STRUCT_MODE_MIXED` | the model uses `STRUCT_MODE_MIXED`; codes §4.11 |
| S-6 B5: a link failure must be recorded, or `RECONSULT`'s first trigger strands on every ledger declaring no repository, `ssdp-shadow-3` included | §20.3: `NOT_ACCEPTED` without a triple, with a reason (`link_failure_recorded_so_reconsult_never_strands`) |
| S-6 B6: identities change (a human-gated change; a `PROJECT_FORK` copy carries the producer's); read at the qualified head; disclose self-assertion | §19.9 and §20.3 (`identity_read_at_the_qualified_head`, `fork_must_not_inherit_an_identity`, `later_identity_record_on_a_fork_cannot_readd_the_producers`); §32.2 |
| S-6: cases to add, a shared-genesis fork and a repository move | `shared_genesis_fork_does_not_link_the_producers_pin`, `identity_read_at_the_qualified_head`, `move_keeping_the_old_locator_still_links`; §8 items 11-12 |
| Batches 1-4 check: the S-4, S-5 and S-6 surviving mutants "move with their items to the amendment" | The round record names them only collectively, so they cannot be traced one by one. Revision 1's model is mutated afresh: 42 mutants covering every rule each item states, all killed (§10). That includes the batch 2-3 rules the survivors could have touched: standing, the base rule, the move record, the link and `of` |
| S-10 B1 and §O-13: the foreign predicate fails against the real genesis; the mapping is D3 | §16.11 (a) with §19.9 (`declaration_makes_the_new_memory_local_and_keeps_the_protocols_foreign`, `foreign_read_at_the_evaluated_state`, `comparison_is_exact_without_normalization`) |
| S-10 R-B2: an interim reading stricter than the Manual; A10 §7 #6-#8, #10, #19, #20, #22, #23 stay owed | the foreign rule becomes the Manual's own. Those discriminators become runnable once this ledger declares an identity matching P1's root (§5); until then they stay owed |

**Revision 0's check (B1-B4, notes 1-8) and revision 1's re-check (R-B1 to R-B4, notes 1-8):** see §10.

## 4. Proposed Manual text

Each edit names the section and the accepted text it changes. On acceptance the text is applied verbatim, each changed place marked *[Amendment A11, SD-134.]*, with lifecycle header and status lines as for A10.

### 4.1 §3.3 and §3.4: two kinds

1. **§3.3 Tiers**, the observation row. Accepted: "`REALIZATION`, `CHECK_EXECUTION`, `EXTERNAL_CONSULTATION`, `ANALYZER_OUTPUT`, `AVAILABILITY`, `CUSTODY_ENUMERATION`". Proposed: append "`, INTAKE_OFFER`".
2. **§3.4 Record kinds.** In the observation list, after "`CUSTODY_ENUMERATION`", insert "`, INTAKE_OFFER`". In the lifecycle list, after "`PROJECT_FORK`,", insert " `REPOSITORY_IDENTITY`,".
3. **§3.5 Actor qualifications**, after "the two attestation kinds and every lifecycle record.", add:

   > An offer (`INTAKE_OFFER`) is recorded by an authenticated human or by the Dispatcher as machinery, never by an agent role (§18.1). A reconstruction status counts only from an authenticated human whom policy qualifies for acceptance in the subject's domain or designates for its cutover decision (§19.3).

### 4.2 §18.1: offers

Replace the second paragraph ("Two entry paths share one rule set. … after its intake obligations are discharged.") with:

> Two entry paths share one rule set. Content **already on the integration ref** is absorbed (§8.6): the observed tree advances, nothing governing changes, and consequences become obligations. Content **offered as a candidate** is recorded as an **offer** (`INTAKE_OFFER`) [D3 decision; amendment A11]. An offer is an observation naming the offered commit, held on an isolated ref, and the base commit it is compared with; its **offered change** is the difference between the two. An authenticated human records an external or foreign-agent branch, compared with the latest admitted position whose head it descends from; with none, the offer is refused, and unrelated history is offered again rebased. When the Dispatcher collects a task, it commits workspace content the task's result does not carry to an isolated ref and records it as an offer. That offer is compared with the result's candidate, or with the task's base where there is none. No agent role records an offer: an agent's own work enters through its result.
>
> An offer is an intake object (§18.2). It never reaches the integration ref itself. Its route there is an ordinary candidate of an accepted item whose result names it in its closed `offers` member, a member of the result, not a §13.5 slot. Admission integrates such a candidate only after each named offer's intake obligations are discharged by a disposition that lets it be carried (§18.3, §8.3 step 7). The records that judge a named offer's content take the conservative widening of §4.5 from the offer's base, because what its author read is unrecorded.
>
> A candidate **shares** an offer's content at a path where its change from its base gives that path the blob the offered change gives it. Shared content may arrive unnamed. It is then a **required review item** of every review of the candidate (§16.5) when three things hold: the offer is not named; a human recorded it, or the Dispatcher did from a task of another obligation; and no independent `ABSORB` stands on any offer that gives that path that blob. A passing judgment of such a review is admitted only with its typed acceptance of those paths (§8.3 step 7). For those paths, independence is measured as for content of unknown authors, so only an authenticated human is independent (§5.10 (b), (f)). This conditions the review, never Admission's test of what is carried. A reviewer who accepts admits the content, so nothing latches, and leaving an offer unnamed buys no cheaper route than naming it. Presence never gives content authority (§18.5).
>
> A re-offer, of a part or of a fixed version, is a new offer, which its own carrier names. A Dispatcher offer does not bind the obligation of the task it was collected from: a later task of that obligation (its next iteration or a re-dispatch, both new tasks, §5.2, §10.4) that carries those bytes submits them as its own work, whose authors include the collected task's actor (§5.10 (b)).

### 4.3 §18.2, §18.3, §8.3 step 7, §5.10, §16.5 and §12.3: classifying, disposing and carrying an offer

1. **§18.2**, the pipeline's last line. Accepted: "-> obligations (S3): INTAKE per delta and per uncovered or foreign change". Proposed: "-> obligations (S3): INTAKE per delta, per uncovered or foreign change, and per offer". After the code block, add:

   > For an offer the pipeline runs on its offered change, never on the observed tree: the offer is the intake object, its classification (`INTAKE_CLASSIFICATION`) targets the offer, and, because none of its paths is observed, it derives no quarantine. *[Amendment A11, SD-134.]*

2. **§18.3**, after the table, add:

   > **Dispositions of an offer [D3 decision; amendment A11].** An offer's content is nowhere in the tree, so `ARCHIVE`, `MARK_GENERATED`, `QUARANTINE` and `DISPOSABLE` do not apply to it and are refused. The other five enact nothing. Only `ABSORB` (carry it as it stands) lets a carrier that names the offer integrate (§8.3 step 7), and only when independent. For content of unknown authors, only an authenticated human can be independent (§5.10 (b), (f)). `RECONCILE` (needs rework) derives nothing: an ordinary item a human authors follows, whose result does not name the offer, and any content that item keeps byte-identical reaches its review as a required item (§18.1). `SPLIT` asks for parts to be offered again, each a new offer. `RETAIN_AS_EVIDENCE` keeps the offered commit only as evidence a record may cite (§21.4). `REJECT` declines it, with nothing to revert, since nothing reached the tree. These four are adverse (§5.10 (a)): while one stands, no carrier naming the offer integrates. An offer names no unit, so its disagreements have no owner and wait with human attention (§5.10 (f)). A later adverse disposition never undoes an integration that named the offer: the carried content is then the carrier's admitted work, reverted, if at all, by an ordinary change.

3. **§8.3 step 7 (legality)**, after "An integration whose judged content no longer matches what its judgments judged is refused as a new iteration (§5.10 (b)).", add:

   > An integration whose result names an offer (§18.1) is refused unless, for each named offer, an independent `ABSORB` of it stands and no adverse disposition of it stands (§18.3). A passing judgment of a review of a candidate is refused unless it records its typed acceptance of every path §18.1 makes a required review item, and its judge is independent of those paths as of content of unknown authors. The items are read again in the state against which an integration of the candidate is validated (an offer recorded after that judgment, an `ABSORB` no longer standing): an integration is refused while a passing judgment it relies on would be refused there by the preceding sentence, because it lacks the typed acceptance of a path that is an item there or because its judge is not independent of that path as of content of unknown authors. A typed acceptance recorded in advance therefore never stands in for the independence a later item needs. This reclassifies no judgment: its class stays as admitted (§5.10 (f)), and what is refused is the integration that relies on it. That refusal, like every refused integration of a pending candidate, is a new iteration (§10.4), whose review carries the item. *[Amendment A11, SD-134.]*

4. **§5.10 (b)**, the authors bullet. Accepted: "(absorbed pushes, legacy imports, restores, manual merges)". Proposed: "(absorbed pushes, offered content, legacy imports, restores, manual merges); for a review of a candidate, a path that is a required review item as unnamed offered content (§18.1) counts as of unknown authors, and content a Dispatcher offer gives that a later task of the same obligation carries unnamed counts the collected task's actor among its authors". In the subject bullet, accepted: "an intake disposition or product-scope acceptance, the delta or surface it names". Proposed: "an intake disposition or product-scope acceptance, the delta, offered change or surface it names".
5. **§5.10 (f)**, the enforcement sentence. Accepted: "Independence is enforced at two points only: Admission refuses an `ADJUDICATION` that is not independent of the authors of its challenge chain's root or whose class is below the chain's (§12.4); and derivation gives every non-independent record (`nonind`) base `F`". Proposed: "Independence is enforced at three points only: Admission refuses an `ADJUDICATION` that is not independent of the authors of its challenge chain's root or whose class is below the chain's (§12.4); Admission refuses a passing review judgment that does not meet §18.1's required review items, and an integration that relies on one that would not meet them in the integrating state (§8.3 step 7); and derivation gives every non-independent record (`nonind`) base `F`".
6. **§5.10 (c)**, the table row "`PRODUCT_SCOPE_ACCEPTANCE`, `INTAKE_DISPOSITION` | the same named surface or delta". Proposed: "the same named surface, delta or offer".
7. **§16.5 Review briefs**, in the list of contents, after the A10 memory clause, add: "the content the candidate shares with admitted offers (§18.1). Each offer is shown with its standing dispositions, adverse ones included, and whether the result names it. Shared content of an unnamed offer that no independent `ABSORB` covers is a required review item whose acceptance the passing judgment records; the rest are labelled pointers;".
8. **§12.3**, the Human row's "May write and submit". Accepted: "every R3 kind; any content as ordinary change that enacts nothing until admitted". Proposed: "every R3 kind; offers (§18.1); any content as ordinary change that enacts nothing until admitted".

### 4.4 §19.3: reconstruction status

Replace the first paragraph ("Authority-bearing subjects carry a reconstruction status, … (proposals alone enact nothing).") with:

> **Reconstruction status [D3 decision; amendment A11].** Authority-bearing subjects carry a reconstruction status, `OPAQUE` < `PARTIAL` < `RECONSTRUCTED`. A `RECONSTRUCTION_PROPOSAL` whose target is the subject's triple and which carries a status records it. Such a record counts only from an authenticated human whom policy qualifies for acceptance in the subject's domain or designates for its cutover decision (§19.5 condition 6). So the status never waits on an owner that cannot give it, and where policy gives the domain's acceptance only to agents, the human who would decide the cutover records it; conditions 1 and 6 then come from one judge (§32.2). An investigator's proposal, or any other actor's, is shown as a candidate and enacts nothing.
>
> The status of a subject in a state is the minimum over the counting records that stand there and apply to its current triple, and `OPAQUE` when none does. A record stands until its own author supersedes it or an upheld challenge disposes of it. A record applies to the triple it names. Across a change of revision, it applies only where, for every unit whose revision differs, a path of current, unvetoed `EDITORIAL`, `REPRESENTATION` or `MIGRATION` equivalences of that unit (§4.4) connects that unit's recorded revision with its current one, since those classes state that meaning did not change. Each equivalence is read in either direction, as §5.10 (c) reads them. This deliberately departs from §4.4's "each hop in its recorded direction", which governs `content` entries: a status describes the subject's meaning, which an equivalence relates both ways. Any other change of revision, and any change of scope (an equivalence never relates two scopes, §19.4), returns the status to `OPAQUE` until it is recorded again. A status record carries no independence requirement and makes nothing valid: it is a fact that other rules read (cutover condition 1, §19.5), and every acceptance and gate those rules also require keeps its own requirements.

**§12.4**, the R3 row's decisions. After "continuity attestations;", insert " reconstruction status (§19.3);".

### 4.5 §19.1, §19.6, §7.5 and §8.3 step 4: units crossing modes

1. **§19.1.** Accepted: "Mode is ledger state, set at genesis per subject and changed only by an admitted `MODE_TRANSITION` acting in the state (§5.2): a cutover's at the integration that carries it (§19.5; a cutover record declaring the admitted frame is refused), any other at its admission. It ends the subject's tenure. A membership change that would move a unit between subjects of different modes is a mode transition for that unit and needs its record (§8.3 step 4); neither an ordinary request nor an adopted foreign declaration can do it silently." Proposed:

   > Mode is ledger state, set at genesis per subject and changed only by an admitted `MODE_TRANSITION` acting in the state (§5.2): a cutover's, and every unit's transition, at the integration that carries it (§19.5; such a record declaring the admitted frame is refused), any other at its admission. It ends the subject's tenure. A membership change that would move a unit between subjects of different modes is a mode transition for that unit and needs its record, naming the unit and both modes, in the frame `id(X)` of the transformation whose structure change moves it (§7.5, §8.3 step 4). Neither an ordinary request nor an adopted foreign declaration can do it silently.
   >
   > **Units crossing modes [D3 decision; amendment A11].** A part holds no acceptance, status or tenure of its own (§19.3), so the transition is judged on the subjects the unit leaves and enters (for a demotion, the demoted subject is the one left). The move changes the scope, and so the triple, of each of them, and each then needs an acceptance of its new triple under its own mode (§19.4, "after promotion"). A unit leaving a `LEGACY(p)` subject needs the legacy process owner's `LEGACY_RELEASE` of its scope (§19.6), whatever mode it enters, so no membership change bypasses a carve-out's release. A unit entering a subject of another domain also needs its old domain owner's release (§8.3 step 4). A unit entering a `NATIVE` subject is a cutover of that unit (§19.5). A unit leaving a `NATIVE` subject is a version rollback of that unit (§19.7). It therefore goes only to a `LEGACY(p)` subject, by a human-gated record naming the baseline from which that process resumes; no process resumes in an `UNGOVERNED` subject, so that move is refused, and a unit that entered `NATIVE` from `UNGOVERNED` has no way back, as an `UNGOVERNED` subject cut over has none (§32.2). No unit transition enters or leaves an `UNCLASSIFIED` subject: unclassified content is classified through intake (§18). A move between subjects of one mode needs no transition.

2. **§19.6.** Accepted: "It is required before a carve-out cutover and enacts nothing else." Proposed: "It is required before a carve-out cutover and before any unit leaves a `LEGACY(p)` subject for a subject of another mode (§19.1), and enacts nothing else."
3. **§7.5**, the frame list. Accepted: "a co-submitted product-scope acceptance and a cutover `MODE_TRANSITION` the transformation carries declare frame `id(X)`". Proposed: "a co-submitted product-scope acceptance, a cutover `MODE_TRANSITION` the transformation carries, and a unit's `MODE_TRANSITION` for a move its structure change makes (§19.1) declare frame `id(X)`".
4. **§8.3 step 4**, accepted: "with no mode mixing without its transition". Proposed: "with no mode mixing without its transition and that transition's conditions (§19.1)".

### 4.6 §19.5: when condition 1 is read, and a unit's cutover

1. Condition (1). Accepted: "(1) reconstruction status at the policy minimum (§0.6);". Proposed: "(1) reconstruction status at least the policy minimum (§0.6), read on the subject's pre-cutover triple in the state against which the carrier's integration is validated, so a status recorded or lowered after the carrier's base counts;".
2. After "conditions 1-6 are enactment conditions checked at the carrier's integration, which enacts the transition.", add:

   > **A unit's cutover [amendment A11].** When the carrier moves a unit from a `LEGACY(p)` or `UNGOVERNED` subject `S` into a `NATIVE` subject `T` (§19.1), conditions 1-6 are read on the subjects, never on the unit:
   >
   > 1. `S`'s status, at least the minimum for `T`'s domain;
   > 2. the equivalence, or separately governed change, on the moved unit's content;
   > 3. the owner's prospective acceptance of `T`'s new revision, which includes the unit;
   > 4. from a `LEGACY(p)` source, the `LEGACY_RELEASE` of the unit's scope, with no promotion first, because `T`'s acceptance covers the unit as part of a subject;
   > 5. the in-flight legacy runs that touch the unit;
   > 6. the cutover decision.
   >
   > The unit's `MODE_TRANSITION` is recorded and admitted as a subject's cutover record is, and the carrier is an item naming `T`.

### 4.7 §19.9: the identities genesis records

1. First sentence. Accepted: "Genesis records project identity, ledger id and location, …". Proposed: "Genesis records project identity, optionally the repository identities of the product repository the ledger governs, ledger id and location, …" (the rest unchanged).
2. After the procedure paragraph ("… A genesis that fails validation publishes nothing."), add:

   > **Project and repository identity [D3 decision; amendment A11].** A ledger's **repository identities** are a closed list of exact locator strings for the product repository it governs. They are compared only by exact equality, never normalized: the list is the mapping, so it holds every spelling by which the repository is known. A list never holds a spelling under which another project's ledger or memory is kept, even a former spelling of the governed repository; that is the gate holder's duty, which Admission checks only through the fork rule below. The identities are the ledger's own assertion, establishing what it claims to govern, not that it does.
   >
   > Genesis may state them. A `REPOSITORY_IDENTITY` lifecycle record replaces the list from its position, as when the repository moves or is first declared after genesis. Like every lifecycle record it is human-gated (§3.5): by the human policy designates, or, with none, by an authenticated human under the trust roots in force (after a `PROJECT_FORK`, the fork's). A `PROJECT_FORK` states the fork's project identity and its own list. Neither that list nor any later list on the fork's ledger shares an identity with any list in force before the fork, so a fork that copied the producer's ledger never answers for the producer's repository, then or later. The list in force is read at a position: on this ledger in the state evaluated, on another ledger at its qualified head (§20.3). The genesis project identity is a name: every comparison between a ledger and a repository or a project memory reads the repository identities (§16.11 (a), §20.3).

### 4.8 §20.3: the repository link

Append:

> **The repository link [D3 decision; amendment A11].** A consultation of a git pin reads a subject only where the pin's repository identity is among those the consulted ledger declares at its qualified head (§19.9). Where it is not, the Dispatcher still records the consultation: `NOT_ACCEPTED`, naming no consulted triple, with the enumerated reason that the ledger does not declare the repository. It supersedes as every adverse consultation does (§20.2), so no import rests on a ledger that does not claim the pinned repository, and re-consultation always has a recorded answer. Every consultation that reads a subject records the repository identity it checked, and Admission refuses one whose identity is not exactly the local pin's. Outcomes that read no subject (`UNQUALIFIED`, `FORK`, `ROLLBACK`, retired) need no link and record none.

### 4.9 §16.11 (a): the foreign predicate

Accepted: "When the publication's root names another project than the one genesis records (§19.9), every entry is **foreign**: shown as external or historical evidence, never an owner-bound or typed candidate, its owner routes external, until project governance reconciles lineage and an accepted publication records it." Proposed:

> When the publication's root `repository` is not one of the repository identities this ledger declares in the state (§19.9), compared exactly, every entry is **foreign**: shown as external or historical evidence, never an owner-bound or typed candidate, its owner routes external, until project governance reconciles lineage and an accepted publication records a declared identity. A route **names this project** when its source is a declared identity. The root's `project_id` is the memory's own token and is never compared. Declaring a repository identity is a claim about the governed repository, never a reconciliation of memory lineage (S8). *[Amendment A11, SD-134.]*

### 4.10 Consequence edits

1. **§30**, "What the refinements changed", append: "Amendment A11 adds two record kinds, `INTAKE_OFFER` (an observation) and `REPOSITORY_IDENTITY` (a lifecycle record); no primitive, component, store or tier."
2. **§31.2**, append: "Amendment A11 adds the cases of §8 of its proposal (offers, reconstruction status, units crossing modes, the repository link and the memory foreign predicate)."
3. **§32.2 Residual risks**, new bullet:

   > - **Offers.**
   >   - A same-path, byte-identical copy of an unnamed offer's content that no independent `ABSORB` covers goes to a human review as a required item. An edited or renamed copy is not detected; it is the carrier's own authored work, judged by the item's independent review (§18.1, §16.5).
   >   - A reviewer's acceptance may admit content whose offer stands rejected. The rejection is shown in the item, and the two judgments have different targets, so neither ends the other.
   >   - Content common to many trees (an empty `__init__.py`, deterministic generated output), shared with an unabsorbed offer, sends that review to a human.
   >   - Every Dispatcher snapshot is an offer whose `INTAKE` needs a human disposition: a recurring cost while agents leave work outside their results.
   >   - A snapshot binds every other obligation, so after a `PARTITION` (each part its own obligation) or an amendment deriving a new obligation, a successor carrying its predecessor's snapshot unnamed meets the required item.
   >   - An offer recorded between a candidate's review and its integration, sharing its content unnamed and unabsorbed, refuses the integration: the candidate takes a new iteration, spending budget, whose review needs a human for those paths. Snapshots of parallel tasks with common blobs can cause this; the iteration budget bounds it.
   > - **Repository identities.** They are a ledger's own assertion: two ledgers may claim one repository, and the consumer's pin names the ledger it consults (§19.9, §20.3). A repository move that drops the old locator makes every consumer's import non-current at its next consultation, until the consumer changes its pin; keeping the old locator in the list avoids this.
   > - **Reconstruction status.** A status record needs no independence; the acceptances and gate it feeds keep theirs (§19.3). Where policy qualifies only agents for a domain, the human designated for the cutover both records the status and decides the cutover, so conditions 1 and 6 come from one judge.
   > - **Units.** A unit that entered `NATIVE` from `UNGOVERNED` has no way back, which inherits the subject-level gap: §19.7 rolls back only to `LEGACY(p)` (§19.1).
4. **§32.3 Reopen triggers**, new bullet: "*amendment A11:* edited or renamed copies of offered content are found integrated, required review items on common blobs or Dispatcher snapshots become a material cost, a repository identity is found asserted by a ledger that does not govern that repository, or statuses stall on a lower record whose author is unavailable."

### 4.11 Mechanism for the catalogue (not Manual text)

These enter the catalogue as proposed material with G2 register entries (§0.1):

- **`INTAKE_OFFER`'s row:**
  - the observation-tier heading in catalogue §3.4 ("produced by machinery through the Dispatcher; class R0") gains its one exception, a human producer (R3);
  - target `{offer commit, base commit}`;
  - closed provenance (the producing task for the Dispatcher, a locator grammar for a human; D-C7-OBJECTS);
  - objects stored as a candidate's;
  - the Dispatcher's signing binding, as GR39's is for consultations.
- **`TASK_RESULT`'s closed `offers` member:** a member of the result, not a §13.5 slot (it states what the submission carries, not a duty the contract triggers); admitted offer records only, else refused (`REF_TARGET`); a name never repeated.
- **Base rule:** the latest admitted position whose head is an ancestor of the offered commit, absorption heads included; refusal with no ancestor (the model's `REF_BASE`). A Dispatcher snapshot's parent is the candidate or the task's base.
- **Shared content and the required review item (§18.1, §16.5):**
  - a change "gives a path a blob" when the path's blob in its target tree differs from the blob in its base tree: from `B` to `C` for the candidate, and from the offer's base to the offered commit for an offer; a removal gives none;
  - a candidate shares an offer's content at a path when both give that path the same blob (same path, same blob);
  - a path is a required item when some unnamed offer sharing it was recorded by a human or from a task of another obligation (the Dispatcher's provenance names the task, which binds its obligation), and no offer giving that path that blob has an independent `ABSORB` with no adverse disposition standing;
  - the items are re-derived in the integrating state; an integration relying on a passing review lacking the acceptance of one is refused, a new iteration under §10.4 (the model's `NEW_ITERATION`); a reason code is for G2;
  - for own-obligation snapshot content the candidate carries unnamed, its authors (§5.10 (b)) include the collected task's actor;
  - the passing review's closed member `offer_acceptance` (paths accepted), checked by a result-only `HARD` template at admission, A10 (g) route 1's pattern;
  - independence for those paths as for unknown authors (a refusal, the model's `REF_REVIEW`);
  - whether trivial blobs are exempt is for G2 to measure.
- **Classification and disposition:**
  - the `{offer}` target of `INTAKE_CLASSIFICATION` and `INTAKE_DISPOSITION`, which must name an admitted offer;
  - "bearing on" (GR19) for an offer is a classification naming it;
  - §4.3's minimum is an `identity` entry on the offer;
  - S-2's standing (only a human is independent of unknown authors);
  - S-3's two `INTAKE` steps.
- **The widening of §4.5 for a named offer's content,** from the offer's base.
- **Reason codes** (catalogue §8.4), named here only:
  - an integration refused for a named offer (the model's `REF_INTAKE`);
  - an inapplicable outcome (`REF_OUTCOME`);
  - a missing release or rollback, or a refused rollback to `UNGOVERNED` (`ENACTMENT_RELEASE`, `ENACTMENT_ROLLBACK`);
  - a unit transition in the wrong frame (`ENACTMENT_FRAME`);
  - a missing domain release (`STRUCT_DOMAIN_RELEASE`, or the code's existing one);
  - a mode-crossing move without its record (the code's `STRUCT_MODE_MIXED`);
  - the consultation reason `REPOSITORY_NOT_DECLARED`, beside reasons for 8d's existing no-triple cases (commit not held; no single subject at the path).
- **Status:**
  - the status-bearing `RECONSTRUCTION_PROPOSAL` form (target the triple, member `status`);
  - the equivalence-path walk (catalogue §4.4), undirected, over the subject's units;
  - the policy qualification and cutover-designation keys;
  - the per-unit test: for every unit whose revision differs, an undirected path over that unit's equivalences.
- **Units crossing modes:**
  - the unit's `MODE_TRANSITION` form (`unit`, `from`, `to`; the quiescence list when it is a cutover; the resumed baseline when it is a rollback);
  - GR29's exclusions (no transition into or out of `UNCLASSIFIED`; the model's `REF_MODE`), unchanged;
  - the domain release, which stays fail-closed while SD-111 holds.
- **Identity:**
  - the genesis member `repositories`;
  - `REPOSITORY_IDENTITY {repositories}`;
  - `PROJECT_FORK {project, repositories}`;
  - the fork-disjointness check over every list in force before the latest fork;
  - the `REPOSITORY_IDENTITY` gate designation key; with none, any authenticated human under the trust roots in force, the fork's after a `PROJECT_FORK`;
  - the locator grammar (GR35's bounds for `git`);
  - the consultation member `repository`;
  - the reading of the list at a qualified head (derivation of the consulted chain, as 8d does).
- **S-10's revision:** item 1's foreign rule and item 3's "names this project" restated on the declared list. The interim "stricter than the Manual" label is dropped.

### 4.12 Schema changes the stakeholder confirms

| Change | Kind of change | Real ledgers holding the affected record |
|---|---|---|
| new kind `INTAKE_OFFER` (observation) | new kind | none can |
| new kind `REPOSITORY_IDENTITY` (lifecycle) | new kind | none |
| `TASK_RESULT` closed member `offers` | member added | none (no ledger holds a `TASK_RESULT`, SD-67) |
| `REVIEW` closed member `offer_acceptance` (paths accepted as unnamed offered content) | member added, optional | none on a real ledger (the 2a pre-check found only `GENESIS` on `ssdp-shadow-3`) |
| `INTAKE_CLASSIFICATION` target gains `{offer}` | correction of SD-70's in-place target | none (classification stays unadmitted on real ledgers) |
| `INTAKE_DISPOSITION` target gains `{offer}`; outcomes restricted for it | target type added | none |
| `RECONSTRUCTION_PROPOSAL` target gains the subject triple, member `status`, producer class adds an authenticated human (R3) | target type, member, producer class | none (F1 refuses the kind; fixtures only) |
| `MODE_TRANSITION` names a unit and both modes for a move | target and members | none (refused on real ledgers, GR29) |
| genesis member `repositories`, optional | member added | every real genesis lacks it and stays valid |
| `PROJECT_FORK` member `repositories`, required | member added | none |
| `EXTERNAL_CONSULTATION` member `repository`; reason `REPOSITORY_NOT_DECLARED` | member and reason | none (SD-127) |

Each fits the in-place correction SD-67, SD-69, SD-70 and SD-127 made, since no admitted record changes its validity or identity. Adding kinds goes beyond those precedents, which corrected existing kinds: open decision 9.

### 4.13 §16.11 (e) and §32.2: the loss-boundary precedence (SD-135)

P2 attempt 2's GB2 found that §16.11 (e) states three binding states whose precedence across a loss boundary it leaves open. The `current iff` bullet does not exclude a loss crossing, while the section's closing sentence and §32.2 make every loss-crossing interval review required, a stale one included. SD-135 settles the order here, as D3 text: **stale, then review required (a loss crossing, a frame), then current.** Stale comes first because its owner change is held in admitted history, and it is the state that derives reverse-impact decisions; demoting it to review required would suppress them. A loss crossing never yields current, because the abandoned positions may hold an owner change.

1. **§16.11 (e)**, the current bullet. Accepted: "- **current** iff it is not stale and the owner's subject is valid now at the bound content or content so reached;". Proposed: "- **current** iff it is not stale, its interval from the reference position crosses no recorded loss boundary (§23.6), and the owner's subject is valid now at the bound content or content so reached;". The review-required bullet ("otherwise") is unchanged and now covers exactly the bindings that are neither stale nor current.
2. **§16.11 (e)**, the frame sentence. Accepted: "In a frame, a binding to content the candidate changes, or to an owner valid there only by a prospective acceptance, is review required: candidate content never makes an authority binding current." Proposed: "In a frame, a binding that is not stale and is to content the candidate changes, or to an owner valid there only by a prospective acceptance, is review required: candidate content never makes an authority binding current, and never makes a stale one less than stale."
3. **§16.11 (e)**, the closing sentence. Accepted: "External and unresolved bindings, and the part of an interval before genesis, stay under the inherited reverse-reconciliation duty (E3); an interval across a loss boundary is review required, as above." Proposed: "External and unresolved bindings, and the part of an interval before genesis, stay under the inherited reverse-reconciliation duty (E3); an interval across a loss boundary makes a binding that is not stale review required, as above, and a stale binding stays stale, its decisions still derived."
4. **§32.2 Residual risks**, the A10 memory bullet. Accepted: "A binding whose interval crosses a loss boundary stays review required until its entry is reconciled (§16.11 (e))." Proposed: "A binding whose interval crosses a loss boundary, and that is not stale, stays review required until its entry is reconciled; one that is stale stays stale (§16.11 (e)). Owner changes in the abandoned positions are not detected, so a loss-crossing binding never shows as current, which is the mitigation."

Each changed place is marked *[Amendment A11, SD-135.]*. Model: `pem_gl.binding_state`; cases `loss_boundary_review_required`, with §32.2's literal reading `loss_first` refuted (stale overridden by a loss crossing) beside A10's `loss_ignored`, and `stale_outranks_a_frame`. S-10 item 4's order is this one; its item 7 now cites this edit in place of the clarification batch.

## 5. What acceptance further requires

- **Review and acceptance.** A different-family Review with the gate-lift plan and G2 workplan revision 5 (plan P2), then the stakeholder's acceptance (P3). The model cases are design evidence only.
- **The catalogue and the register.** §4.11's mechanism enters the catalogue as proposed material. S-4, S-5 and S-6 get register rows in G2 workplan revision 5 or later, drafted from A11's accepted text. S-10's item 1 and item 3 are restated. Stage D builds nothing for these before then.
- **Schema.** §4.12 is confirmed at L1, in place or by `SCHEMA_MIGRATION`.
- **This repository's real situation.** `ssdp-shadow-3`'s genesis records `project = "hjin98/scientific-software-development-protocol"` and no repository, and cannot change. Under A11 every memory root stays foreign there until two things happen, neither authorized by A11:
  1. P1's fresh memory (SD-130) states a `repository` value, presumably `hjin98/scientific-software-development-system`, the repository's owner/name (git remote `origin` is `https://github.com/hjin98/scientific-software-development-system`);
  2. a human-gated `REPOSITORY_IDENTITY` declaring exactly that value is appended to `ssdp-shadow-3`. This is a real-ledger lifecycle append, which F1 refuses today and the stakeholder authorizes separately.

  The list must not hold `hjin98/scientific-software-development-protocol`, though it is plausibly a former spelling of this repository, because the protocol project's memory is kept under it (§19.9; SD-130). Once both hold, the fresh memory is local and the protocol project's root stays foreign. A10 §7 #6-#8, #10, #19, #20, #22 and #23 then become runnable without a hypothetical mapping; until then they stay owed at L2.
- **SC-G2.** Its amendment (SD-125) reads §19.3's status for its §19.5 leg. Which threshold it reads (at least `PARTIAL`, or `RECONSTRUCTED`) is that amendment's decision; A11 defines the status and only condition 1's use of it.
- **Lifecycle lines.** An `amendment_a11` header line and an `AMENDMENT A11` status block.

## 6. What is not carried, and why

- **Revision 0's content detection of carried offers** (a blob of any admitted offer, at the same path, conditioned integration whether named or not). It latches and obstructs; the revision 0 check showed each case on the model:
  - a `SPLIT` defeats its own re-offered part;
  - a fixed resubmission after a `REJECT` is refused on its unchanged files;
  - common blobs (an empty `__init__.py`, deterministic generated output) in any rejected offer refuse every later candidate;
  - a Dispatcher snapshot followed by the next iteration of the same obligation waits on a human.

  These are now cases the settled rule passes and the content reading fails (`split_part_reoffered_integrates`, `fixed_resubmission_after_reject_integrates`, `common_blob_of_a_rejected_offer_goes_to_a_human_review`, `own_snapshot_does_not_bind_the_tasks_next_iteration`). Its blob comparison survives in §16.5, where it conditions the review, never Admission (open decision 1).
- **Revision 1's plain naming** (unnamed content as the carrier's plain authored work, the shared blobs only a pointer). Naming only added conditions, so leaving out one member defeated a standing human `REJECT`. It also turned unknown-author content into the carrier's work, which made agent judges eligible, against §5.10 (f) (`unnamed_copy_of_a_rejected_offer_needs_an_independent_human` refutes it).
- **A contract that requires its result to name a planned offer.** It is not carried: the required review item already removes the cheaper unnamed route, and the contract field would add a lint rule and a slot-like duty for no further protection.
- **`RECONCILE` as an integration permission** (revision 0). "Needs rework" is not "carry it"; it derives nothing, and an ordinary item a human authors follows (SD-114; open decision 2).
- **Bare discharge as the condition.** It would let a standing `REJECT` admit the content.
- **A derived principal decision to plan the carrier of an absorbed offer.** It is not carried, consistent with SD-114 (`RECONCILE` derives nothing; an ordinary item follows); open decision 4.
- **Counting named content as unknown authorship.** It is not carried: §5.10 (b) unchanged makes the carrier its author, and the human `ABSORB` is the independent judgment of the unknown content (open decision 3).
- **S-5's "latest standing proposal by the owner".** An owner may be an agent, and "latest" lets one peer override another (§5.10 (e)); the minimum, as in §5.5's gate term, replaces it.
- **Binding the status strictly to the triple, or reading equivalences in one direction only.** The first resets the status after a meaning-preserving change; the second loses it when a subject returns to an equivalent earlier revision.
- **S-6's "submit nothing" on a link failure.** It strands `RECONSULT` (B5).
- **Genesis-only identities, and checking fork disjointness only at the fork.** A move or a fork would leave them stale (B6), the real ledger could never declare one, and a fork could re-add the producer's locator later (revision 0's B2).
- **Any comparison of genesis `project`.** Comparing it with `project_id` fails on format; comparing it with `repository`, or normalizing `/` to `-`, would make the protocol project's memory local on this ledger, against SD-130. No spelling rule fixes a mismatch that is semantic.
- **Relabelling the genesis project.** `ssdp-shadow-3`'s label names the protocol project. That is misleading residue, disclosed: a name nothing compares, which only `PROJECT_FORK` changes.
- **A unit moving from `NATIVE` to `UNGOVERNED`.** §19.7 has no process to resume there; refused. A unit that entered `NATIVE` from `UNGOVERNED` therefore has no way back, as a subject has none (§32.2).
- **Offers from agents; offers of non-git content; transitions into or out of `UNCLASSIFIED`.** Unchanged (GR29).
- **SC-G2's reliance rule.** It stays in its own amendment.

## 7. Weighed against

- **Offer record.** A `TASK_RESULT` marker only lets agents offer, and an external branch has no task (S-4). A report kind would route as a report, not as an intake object.
- **Classification target.** Reading "bearing on" over the offered tree's paths: those paths are never observed, so a `{paths}` target names nothing in the tree.
- **Status recorder, units crossing modes, identity change.** The alternatives are open decisions 5, 7 and 8. A policy key for identities (8 (b)) mixes a fact with rule parameters (§5.1), and a fork's copied policy carries the producer's identity just as a copied genesis would.

## 8. Qualification discriminators to carry to G2

Each is a case that a shallow realization passes and a correct one fails, exercised at the real Admission, derivation, Dispatcher and reader owners, with the derived index discarded and replay identical.

1. An agent cannot record an offer. A human's offer of unrelated history is refused. A Dispatcher offer compares with the candidate, or with the task's base when there is none. A change gives only the paths it changes.
2. An offer is classified (`{offer}`; an unknown offer is refused), moves to the human disposition step, and is discharged by a standing disposition. `QUARANTINE`, `ARCHIVE`, `MARK_GENERATED` and `DISPOSABLE` are refused for it.
3. A result naming an offer integrates after an attested human's `ABSORB`. It is refused:
   - with no disposition, even when it shares no blob with the offer;
   - with `RECONCILE` alone;
   - with `REJECT`, `SPLIT`, `RETAIN_AS_EVIDENCE` or `RECONCILE` beside the `ABSORB`;
   - after an agent's or unattested human's `ABSORB`, or a superseded one;
   - when naming an unknown offer.

   An agent reviewer's `REJECT` vetoes, since an adverse disposition stands by existence. A superseded `REJECT` vetoes nothing.
4. Unnamed offered content:
   - a result that leaves out an offer whose content it shares (same path, same blob) with no independent `ABSORB` covering it gets a required review item;
   - an agent's passing review of that candidate is refused, as is a human's without the typed acceptance or an unattested human's;
   - an attested human who accepts admits it, even over a standing `REJECT`, which the item shows;
   - shared content of an absorbed offer needs no item;
   - the same blob at another path, or another blob at the path, shares nothing;
   - an edited or renamed copy is not detected.

   A re-offered `SPLIT` part and a fixed resubmission after `REJECT`, each absorbed and named, integrate with an agent review. An empty `__init__.py` shared with a rejected offer needs a human's acceptance and is never refused at Admission. The next iteration of an obligation after its task's snapshot integrates, judged by a reviewer other than the snapshot's actor; a task of another obligation carrying that snapshot unnamed meets the item. An offer recorded after the review and before the integration, or an `ABSORB` lapsing then, refuses the integration as a new iteration; a named offer's condition is read at the integration too; an absorbed offer of other content covers nothing.
5. A `REJECT` of an offer admitted after a carrier integrated undoes nothing; it vetoes the `ABSORB`, and its disagreement waits with human attention.
6. Reconstruction status:
   - with no status record, the status is `OPAQUE`;
   - an investigator's record, an agent's whose id policy qualifies, an unqualified human's and a record on another subject all count for nothing; the cutover gate's holder counts where policy qualifies only agents;
   - two qualified humans, or two standing records by one, give the minimum; the author's own supersession raises it; an upheld challenge removes a record.
7. A path of `MIGRATION`, `EDITORIAL` or `REPRESENTATION` equivalences, of one hop or several, keeps the status on the new revision, read in either direction, but only when every changed unit has its own path. A `CONSUMER:` equivalence, one on another unit, no equivalence, or a scope change returns it to `OPAQUE`.
8. Cutover condition 1:
   - a downgrade admitted after the carrier's base fails it at integration;
   - a status exactly at the minimum passes it.
9. Units leaving or entering a subject's mode or domain:
   - a unit moved out of `LEGACY(p)` without a release is refused, whatever mode it enters, `NATIVE` included; with the release, the source's triple changes and its import no longer counts;
   - a move from `UNGOVERNED` into `LEGACY(p)` needs no release;
   - a move into another domain without its old domain owner's release is refused, into `NATIVE` too;
   - no unit transition enters or leaves `UNCLASSIFIED`;
   - a record naming other modes is refused.
10. Unit transitions into or out of `NATIVE`:
    - every unit transition declaring the admitted frame is refused, whatever its modes, leaving `NATIVE` or `LEGACY(p)` included;
    - a unit moved into `NATIVE` integrates only when each of conditions 1, 2, 3, 5 and 6 holds; dropping any one refuses it;
    - a move out of `NATIVE` without a rollback record is refused, and one to `UNGOVERNED` is refused even with one.
11. *(S-6)* A repository move: after `REPOSITORY_IDENTITY` drops the old locator, a pin naming it is consulted to `NOT_ACCEPTED` with `REPOSITORY_NOT_DECLARED`, which supersedes the earlier `ACCEPTED`, so the import becomes non-current. Keeping both locators keeps it. `NOT_ACCEPTED` with a declared repository names no triple.
12. *(S-6)* A shared-genesis fork: the fork's copied chain plus `PROJECT_FORK` with its own list. The producer's pin is consulted on the fork to `NOT_ACCEPTED`, and on the producer to `ACCEPTED`. Refused:
    - a `PROJECT_FORK` with no list;
    - a `PROJECT_FORK` sharing an identity with any list before it, including a locator a move dropped;
    - a later `REPOSITORY_IDENTITY` on the fork re-adding a producer's locator;
    - after a fork of a fork, a list re-adding the first fork's locator.

    Without a fork, a dropped locator may return.
13. A move at the qualified head itself is read. On a ledger declaring no repository (`ssdp-shadow-3` as it is), a git-pin consultation is recorded and `RECONSULT`'s first trigger is answered. `FORK`, `ROLLBACK`, `RETIRED` and `UNQUALIFIED` carry no `repository`. A consultation whose `repository` is not the local pin's is refused.
14. *(S-10)* With the real genesis values:
    - both roots are foreign before a declaration, and before the declaration's position;
    - after `REPOSITORY_IDENTITY` declares the fresh root's `repository`, that root is local and the protocol project's root is foreign;
    - a spelling or case the list lacks is foreign;
    - a route whose source is another declared spelling names this project.
15. *(GC1)* A late human offer after an agent review that recorded an advance typed acceptance of the shared path: the integration is refused as a new iteration; the same judgment by an attested human integrates (`advance_acceptance_by_an_agent_is_not_independent_at_integration`).
16. *(§4.13)* A loss-crossing binding with no retained owner change is review required, never current; with a retained owner change it is stale and derives its decision (`loss_boundary_review_required`).

## 9. Open decisions for the stakeholder

1. **How offered content is governed.**
   - (a) Content detection at Admission: any candidate with a byte-identical offered blob is refused until a permitting disposition stands (revision 0);
   - (b) plain naming: only named offers are conditioned, and unnamed content is the carrier's plain authored work (revision 1);
   - (c) naming plus a required review item for shared, unnamed, unabsorbed content, which only an attested human may accept, with a typed acceptance (this revision).

   Recommended: (c).
   - (a) latches: a split's parts, fixed resubmissions, common blobs and an obligation's own snapshot are refused or held (§6).
   - (b) rewards not naming: omitting one member defeats a standing human `REJECT`, and turns unknown-author content into the carrier's work, so agent judges become eligible against §5.10 (f).
   - (c) conditions the review, not Admission, so nothing latches and not naming buys no cheaper route. Its costs: human reviews for common blobs and other obligations' snapshots, a new iteration when an offer arrives between review and integration, and a reviewer able to accept over a standing `REJECT`, shown in the item.
   - The residue of (c) is an edited or renamed copy, which is not detected (§32.2).
2. **What permits a named offer to integrate.** (a) Only an independent `ABSORB`, with no adverse disposition standing; `RECONCILE` derives nothing, and an ordinary item a human authors follows (SD-114; this revision); (b) `ABSORB` or `RECONCILE` (revision 0). Recommended: (a). "Needs rework" is not consent to carry content as it stands.
3. **Authorship of named content.** (a) The carrier is its author, with §5.10 (b) unchanged, and the human `ABSORB` is the independent judgment of the unknown content (this proposal); (b) named content keeps unknown authorship, so every carrier's `REVIEW(X)` needs a human. Recommended: (a). (b) doubles human review of the same content.
4. **A carrier for an absorbed offer.** (a) Nothing is derived, and an ordinary item follows, as SD-114 decided for `RECONCILE` (this proposal); (b) a principal `COORDINATE` decision keyed on the offer, answered by the first decision naming it (§15.5). Recommended: (a).
5. **Who records status.** (a) An authenticated human qualified for the domain or designated for its cutover (this proposal); (b) also an independent R2 agent, through a subject-triple `REVIEW` carrying the status, which widens §12.3's Reviewer row. Recommended: (a). The cutover is human-gated, so a recorder always exists.
6. **How status records combine.** (a) The minimum over the counting standing records (this proposal, as §5.5's gate term); (b) the latest record by one actor policy designates per domain. Recommended: (a), fail-closed. Its cost is a stall on an unavailable author's lower record (a §32.3 trigger; an upheld challenge removes the record).
7. **Units crossing modes.** (a) Direct moves under §19.1's conditions (this proposal); (b) refuse them, and route through promotion, transition and demotion. Recommended: (a). SD-126 asked for the record, and (b) is often impossible from a `LEGACY(p)` document.
8. **How identities change.** (a) The lifecycle kind `REPOSITORY_IDENTITY` (this proposal); (b) a policy key through `RULESET_ADOPTION`. Recommended: (a).
9. **Schema.** (a) Every §4.12 change in place under schema 1, including the two new kinds and `offers`, since no real ledger holds an affected record (this proposal); (b) the new kinds by `SCHEMA_MIGRATION`, the rest in place. Recommended: (a), confirmed at L1.
10. **This repository's declaration.** Whether and when to append `REPOSITORY_IDENTITY` to `ssdp-shadow-3`, as its own authorized real-ledger operation. Recommended: after P1, with exactly P1's root `repository` plus the remote URL form, and never the protocol spelling.
11. **Review.** Including A11 in the P2 different-family round with the gate-lift plan and G2 workplan revision 5 (SD-134). Recommended: yes.

## 10. Review record

**Revision 0** (`d5542225`), drafted under SD-134. Model: 49 cases.

**Revision 0, same-family check: NO-PASS (B1-B4, notes 1-8).** Revision 1 repairs each as follows.

- **B1 (S-4): detecting carried content by matching blobs latches and obstructs.** The checker confirmed four cases on the model: a `SPLIT` defeats its own re-offered part; a fixed resubmission after `REJECT` is refused on its unchanged files; common blobs in any rejected offer refuse every later candidate; and a Dispatcher snapshot holds its own task's next iteration on a human. Repair:
  - open decision 1 moves to (b), naming. §18.1 and §8.3 step 7 condition only offers the result names in the closed `offers` field;
  - unnamed content is the carrier's own authored work, judged by the item's independent review and never authority by presence;
  - §16.5's brief lists offers whose blobs the candidate shares, as labelled pointers;
  - §32.2 discloses the unnamed-copy gap;
  - a re-offer is a new offer, and a Dispatcher snapshot does not bind its own task's later iterations;
  - content detection is recorded as rejected with its four latch costs (§6), each now a case refuting the `content` reading;
  - note 1 is taken: `RECONCILE` routes rework and permits nothing, and only an independent `ABSORB` with no adverse disposition standing permits (open decision 2).
- **B2 (S-6): the fork guarantee was overclaimed.** A later `REPOSITORY_IDENTITY` on a fork could re-add the producer's locator (mutant M23). Repair: §19.9 now forbids the fork's list and every later list on its ledger from sharing an identity with any list in force before the fork. Cases: `later_identity_record_on_a_fork_cannot_readd_the_producers` and `fork_checked_against_every_list_before_it`; without a fork, a dropped locator may return.
- **B3 (S-5): the model contradicted the text on a unit transition's frame.** Repair: every unit transition declares frame `id(X)` and acts at the integration, in both the text (§19.1, §7.5) and the model (`unit_move`, which refuses `ADMITTED` for every unit transition). The cases use frame `X`, and `every_unit_transition_declares_the_carriers_frame` refutes revision 0's NATIVE-only check.
- **B4: 17 of 26 mutants survived.** One case per survivor was added:
  - M2 is moot, since `RECONCILE` no longer permits; the unattested and agent `ABSORB` cases stand;
  - M4 and M5: `absorb_with_split_refused`, `absorb_with_retain_refused`;
  - M8: `qualified_agent_counts_for_nothing`;
  - M9: `editorial_equivalence_carries_it`;
  - M10: `equivalence_on_another_subject_carries_nothing` (revision 2: `equivalence_on_another_unit_carries_nothing`, the model now being per-unit);
  - M13: `move_from_legacy_into_native_needs_the_release`;
  - M14: `record_must_name_the_two_modes`;
  - M15-M18: `unit_cutover_needs_each_condition`;
  - M19: `not_accepted_with_a_declared_repository_names_no_triple`;
  - M20: `foreign_read_at_the_evaluated_state`;
  - M21: `comparison_is_exact_without_normalization`, now with a case variant;
  - M22: `unknown_offer_cannot_be_classified`;
  - M23: `fork_checked_against_every_list_before_it`;
  - the minimum: `condition_1_holds_exactly_at_the_minimum`.

  The checker's harness at `/tmp/claude-1000/a11` patches revision 0's source by exact strings, which revision 1 rewrote, so it no longer applies. Its 26 mutants were re-expressed against revision 1, with 16 more for the new rules (named offers, the signal by blob, frames, rollback to `UNGOVERNED`, the domain release, forks, admission's repository check, the recorded failure): 42 of 42 killed.
- **Notes.**
  - Note 2: §19.1 refuses a unit's move from `NATIVE` to `UNGOVERNED` (§19.7 rolls back only to `LEGACY(p)`), and §19.6 points to the new use of `LEGACY_RELEASE`.
  - Note 3: §19.1 requires the old domain owner's release, which stays fail-closed under SD-111 (§4.11).
  - Note 4: the cutover gate's holder may record status (§19.3), so a recorder always exists where policy gives a domain's acceptance only to agents.
  - Note 5: equivalences are read in either direction.
  - Note 6: §19.9 names who gates `REPOSITORY_IDENTITY` and forbids spellings another project uses, keeping SD-130 for the protocol spelling (§5).
  - Note 7: §32.2 discloses that a move drops consumers' imports unless the old locator is kept, and §4.11 defines "gives a path a blob" from `B` to `C`.
  - Note 8: §3.2 traces the batches 1-4 survivors and N5.

**Revision 1, model:** `models/a11_model.py`, `models/cases_a11_model.py`, run with a throwaway runner under the SSDS runtime interpreter (`-I`, from `qualification/ssds80/models/`): 70 cases, settled misses 0, 23 refuted readings, all reproduced; 42 of 42 mutants killed.

The expectations are this proposal's text and the cited decisions, so a misreading shared by both would agree on both sides; Review checks that. The model reduces each rule to the facts its cases vary. It does not model frames' acting, supersession chains, loss boundaries, basis currency, the equivalence judgments themselves or any production owner.

**Revision 1** (`85c8f8af`). **Narrow re-check: B1-B4 closed; NO-PASS on R-B1 to R-B4, with notes 1-8.** Revision 2 repairs each as follows.

- **R-B1 (S-4): naming rewarded not naming, and the disclosure understated it.** Leaving out one member defeated a standing human `REJECT`, and turned unknown-author content into the carrier's work, so agent judges became eligible against §5.10 (f). Also, "nothing detects the copy" was false: the pointer detects same-path, byte-identical copies. Repair, the re-checker's non-latching option, recommended as open decision 1 (c):
  - shared content (same path, same blob, from `B` to `C`) of an offer the result does not name, recorded by a human or from another task, with no independent `ABSORB` covering that path and blob, is a required review item (§18.1, §16.5);
  - the passing review must record its typed acceptance (`offer_acceptance`), and for those paths only an attested human is independent (§5.10 (b), §8.3 step 7). Standing adverse dispositions are shown in the item;
  - it conditions the review, not Admission, so nothing latches;
  - plain naming is recorded as the rejected alternative, with its true costs (§6, open decision 1 (b));
  - §32.2 states the residue: edited or renamed copies are not detected;
  - a contract requiring naming is not carried, being unnecessary (§6);
  - `RECONCILE`'s wording is fixed: it derives nothing, and an ordinary item a human authors follows (SD-114).
- **R-B2: 12 of 16 new mutants survived.** One case each:
  - N1: `named_offer_checked_without_a_shared_blob`;
  - N2: `pointer_needs_same_path_and_same_blob` (and §8 item 4 now says same path and same blob);
  - N3: `a_change_gives_only_changed_paths`;
  - N4: `fork_of_a_fork_checked_against_the_latest_fork`;
  - N5, N6: `frame_checked_whatever_the_modes`;
  - N7: `domain_release_needed_into_native_too`;
  - N8: `multi_hop_equivalence_path_carries_it`;
  - N9: `agent_reject_vetoes_a_named_absorb`;
  - N10: `dispatcher_offer_without_a_candidate_based_on_the_task_base`;
  - N12: `record_on_another_subject_counts_for_nothing`;
  - the two probes: `consultation_reads_exactly_the_qualified_head` and `same_authors_two_standing_records_give_the_minimum`;
  - also `fork_after_a_move_may_not_retake_the_genesis_locator`.

  N11 (leaving `NATIVE` for any mode but `UNGOVERNED`) is now an equivalent mutant: `UNCLASSIFIED` is refused first (note 7), and a same-mode move admits before the check, so `LEGACY(p)` is the only remaining target.
- **R-B3 (§19.3): the quantifier.** The text now reads "for every unit whose revision differs, a path … connects that unit's recorded revision with its current one". It states that reading equivalences in either direction is a deliberate departure from §4.4's "each hop in its recorded direction", grounded in §5.10 (c). The model is per-unit (`every_changed_unit_needs_its_own_path`).
- **R-B4 (§19.9): the gate holder.** It is now the human policy designates; with none, an authenticated human under the trust roots in force (after a `PROJECT_FORK`, the fork's).
- **Notes.**
  - Note 1: §18.1 now states the offer's route, not where all its content arrives.
  - Note 3: `offers` is a member of the result, not a §13.5 slot (§18.1, §4.11).
  - Note 4: §19.3 and §32.2 disclose that conditions 1 and 6 then come from one judge; the model takes the gate holder apart from `qualified` (`cutover_gate_holder_records_status`).
  - Note 5: §19.1 and §32.2 disclose that a unit entering `NATIVE` from `UNGOVERNED` has no way back.
  - Note 6: §19.9 makes the spelling rule the gate holder's duty, which Admission checks only through the fork rule.
  - Note 7: `unit_move` refuses `UNCLASSIFIED`, and §19.1 says so (`no_unit_transition_into_or_out_of_unclassified`).
  - Note 8: §32.2 discloses each Dispatcher snapshot's recurring human `INTAKE` disposition.

**Revision 2, model:** 89 cases, settled misses 0, 25 refuted readings, all reproduced.
- The re-checker's harness (`/tmp/claude-1000/a11rc/mut.py`) gives 17 of 18 killed. N12 was rebuilt against the per-unit code and killed (it is the author's R9). N11 is equivalent, as stated above.
- The author's harness, adapted to revision 2's anchors and extended with ten mutants of the new rules (attestation, the typed acceptance, the `ABSORB` cover, the own-task exclusion either way, any-unit, the gate holder, `UNCLASSIFIED`, another subject, an unchecked named offer), gives 52 of 52 killed.

**Revision 2** (`e0610200`). **The P2 different-family Review, attempt 1: no record.** It stopped at its usage limit after its scratch mutants and probes (`/tmp/ssds80-gate-lift-p2-e0610200/`) and before writing a verdict. Those are leads, not findings; each was checked against the Manual and repaired in revision 3:
- **L-1 (§8.3 step 7): the required items were read only at the review's admission.** An offer recorded between a candidate's review and its integration, or an `ABSORB` that stopped standing then, never reached a review. Repair: the items are read in the integrating state, and a passing judgment lacking the acceptance of one is not current there; the integration is refused and the review's `REVALIDATE` follows. Cases: `offer_recorded_after_the_review_revalidates_it` (refuting `admission_only`), `absorb_superseded_before_integration_revalidates`, `unchanged_items_integrate`.
- **L-2 (§18.1): the snapshot exemption could never apply.** It exempted "a later result of that task", but a task ends in exactly one `TASK_RESULT` and a later iteration or re-dispatch is a new task (Manual §5.2, §8.3 step 7), so every next iteration carrying its predecessor's snapshot waited on a human, the latch revision 1 meant to remove. Repair: the exemption is keyed on the obligation, and the collected task's actor counts among that content's authors, so it cannot judge the review (§5.10 (b)). Cases: `own_snapshot_does_not_bind_the_tasks_next_iteration` (refuting `same_task`), `own_snapshot_author_is_not_independent` (refuting `carrier_only_authors`), `absorbed_snapshot_of_another_obligation_adds_no_author`.
- **L-3: an untested condition.** That only an `ABSORB` of an offer giving that path that blob covers it had no case (mutant M11 survived). Case: `unrelated_absorbed_offer_covers_nothing` (refuting `any_absorbed`).

**Revision 3 as first drafted (`57512b06`), fresh-context same-family check: NO-PASS (two blockers).** Both were in the repair text and are repaired in this revision:
- **B1: L-1's repair invented a route.** It said the uncovered review is "not current" and its `REVALIDATE` follows. Nothing derives that: §10.2 gives an item's review `REVALIDATE` only as §10.4 routes it, §10.4 gives it only after a clean rebase, and a review's currency is its basis entries, none of which reads the items. So the Dispatcher would resubmit a refused integration forever, or §10.4 would route a new iteration against the text. Repair: the refusal is what §10.4 already makes every refused integration of a pending candidate, a new iteration, whose review carries the item. Its cost is disclosed in §32.2. Case: `offer_recorded_after_the_review_is_a_new_iteration`, which also refutes `revalidate`.
- **B2: L-2's authorship clause sat outside §5.10 (b),** the one owner of authorship, which reads the same for every rule, so (b) as amended would override it. Repair: the clause is now in the §5.10 (b) edit (§4.3 item 4), for content carried unnamed; §18.1 points to it. Cases: `snapshot_author_only_for_carried_content`, `named_own_snapshot_adds_no_author`.
- **Notes taken.** Partitions and amendments that derive a new obligation re-bind a predecessor's snapshot, now disclosed in §32.2. The integration model re-reads the author rule and the named-offer condition (`named_offer_condition_read_at_integration`, `review_refused_at_its_admission_stays_refused`).

**Revision 3, model:** 99 cases, settled misses 0, 30 refuted readings, all reproduced. Every mutant from the attempt (16), the author (7) and the checker (17) is killed, except the checker's K8, a human judge sharing the snapshot actor's lineage, which is equivalent because the actor is an agent.

**Revision 3** (`cc7117f5`). **The P2 different-family Review, attempt 2: NO-PASS** (`qualification/ssds80/GATE-LIFT-P2-REVIEW-SSDS-8.0-CC7117F5-DIFFERENT-FAMILY.md`). Its 16 attempt-1 mutants are killed; its new mutant M17 survived. Revision 4 answers its two findings on A11:
- **GC1: the integration guard was weaker than the model.** Revision 3's §8.3 step 7 refused an integration only when the relied-on judgment lacked the typed acceptance of a path that is an item in the integrating state. An agent review that recorded an advance acceptance of a path therefore passed after a late human offer made that path an item. The model re-ran the whole review condition, so it disagreed with the text (M17). Repair: the integration is refused while the judgment would be refused there by the review condition, independence included; the judgment's class stays as admitted, and only the integration is refused (§4.3 item 3). Because this adds an enforcement point, §5.10 (f)'s "two points only" sentence is amended to name it (§4.3 item 5). Case: `advance_acceptance_by_an_agent_is_not_independent_at_integration`, with M17's reading `coverage_only` refuted.
- **GB2, a SERIOUS CHALLENGE to the Manual:** §16.11 (e) and §32.2 give a loss-crossing binding different states. The stakeholder chose to settle the order in A11 (SD-135). §4.13 adds the D3 edit: stale, then review required for a loss crossing or a frame, then current. The model's existing order is now that edit's; §32.2's literal reading, `loss_first`, is refuted.

**Revision 4 (`b91bfe7c`), fresh-context same-family check: PASS, no blockers.** All quotations exact; the text now requires at integration what the model checks; "reclassifies no judgment" agrees with §5.10 (f) and §32.2; §4.13 gives every binding one state and agrees with §23.6 and §16.11 (f). Its surviving mutants were missing cases, now added: a late item under an attested human with no typed acceptance (`late_item_needs_typed_acceptance_even_from_a_human`) and stale in a frame (`stale_outranks_a_frame`). Notes: §8.3 step 3 checks independence at authorization "exactly as §5.10 (f) defines", while the new point sits in step 7; the amended §5.10 (f) sentence lists the step 7 point, so step 3's reference reaches it. The model's `integrate_later` re-checks snapshot authorship at integration, which the text does not; that is equivalent on histories the Manual can produce, because a Dispatcher offer is recorded when its task is collected, before any later task of its obligation exists.

**Revision 4, model:** A11 101 cases and PEM 95 cases, settled misses 0, 31 and 38 refuted readings, all reproduced.

**Bounded P2 re-Review of `20b4830b` (2026-11-05): PASS** (`qualification/ssds80/GATE-LIFT-P2-REREVIEW-SSDS-8.0-20B4830B-DIFFERENT-FAMILY.md`). GC1 and GB2 closed, no new blockers. The disclosed snapshot over-reach survived as mutant A05, equivalent only on histories where a snapshot is collected before its carrier task.

**Accepted (SD-138, record item 96, 2026-11-05)** on this file's blob `6c493596`, and applied to the Manual word for word (blob `438cb113` to `38f75696`). Two placements the edit text leaves open were resolved without changing words: §4.6's unit-cutover block and §4.5's "Units crossing modes" paragraph follow the paragraph that holds their anchor sentence, and §4.1's ", `INTAKE_OFFER`" is written as a list item. §5's further requirements remain (catalogue §4.11, S-4 to S-6 register rows, §4.12 at L1); decision 10 stays a separate real-ledger authorization.
