---
kind: ssds-stage-s-round-item-draft
governing_protocol_version: 7.2.1
target_system_version: 8.0.0
plan: workplans/active/SSDS-8.0-G2-GATE-LIFT-PLAN.md (§3, item S-10)
round_record: qualification/ssds80/GATE-LIFT-STAGE-S-ROUND-SSDS-8.0.md (batch 5 when taken in)
status: revision 7 (proposed with G2 workplan revision 7: SD-150's `recurrence.discrepancy` in items 2 and 9; revision 6 accepted with G2 workplan revision 6, SD-140; items 1 and 3 restated on A11's declared repository identities, A11 accepted by SD-138; revision 5, item 7's order moved to A11 §4.13 under SD-135, after the P2 Review's attempt 2 GB2; revision 3 applied SD-133; revision 4 repairs the leads of the P2 Review's attempt 1, which ended without a record; revision 0 NO-PASS, revision 1 re-check NO-PASS, both repaired; revision 2 verified by the author against the re-check's own mutants (25 of 26 killed, the 26th rebuilt and killed); revision 5 Reviewed in the gate-lift plan's P2, PASS at 20b4830b; its register rows accepted with G2 workplan revision 5, SD-136)
---

Governing SSDP version: 7.2.1.

# S-10. A10's catalogue §16.11 mechanism (draft)

Manual §16.11 (A10) delegates its mechanism to "catalogue §16.11"; A10 §4.3 requires it in the catalogue as
proposed material with G2 register entries. This draft proposes it item by item, then the rows. PEM meaning stays
with the PEM owners (`source/shared/references/project-engineering-memory*.md`); every PEM fact used is named there or
in the project's validator (`source/project_engineering_memory.py`, not schema authority), and §O says which.

Model `models/pem_gl.py`; cases `models/cases_gl_pem.py` (103 cases at revision 7; settled misses 0; 41 refuted readings, all
reproduced; `run_models.py --seeds` OK). The checks' 24 and 26 mutants of the model are all killed (one re-check
mutant, N22, re-targeted at the revised template-5 check, is killed too). Expected values are
written from the Manual, A10 §5 and §7 (cited "#n"), SD-65, SD-130 and the real `ssdp-shadow-3` genesis, never from
running the rules. The cases are design evidence: no A10 §7 discriminator closes here (see the register rows).

## 1. The reader: its facts and failure causes (§16.11 (a))

**Settlement.**
- **The PEM subject.** `pem_root` (Manual §5.1) is `{subject, root, partitions}`. By default the root is the unit
  owning `PROJECT-ENGINEERING-MEMORY.md` at the repository root, its subject is the PEM subject, and the partitions
  are the units owning the root's `detail_files` paths. A root and partitions spanning more than one subject fail
  ruleset adoption. If no unit is named, no fact is derived. Occasions still inject the owner text (§16.3), but no
  slot is owed and no memory template runs: the duties stay E3.
- **The accepted publication.** It is the revision named by the latest standing acceptance of the PEM subject in its
  current tenure, by the actor policy qualifies for it (§3.5). That acceptance is an `ACCEPTANCE` for a `NATIVE`
  subject and a `LEGACY_ACCEPTANCE` otherwise. An acceptance of the wrong kind or by another actor names nothing.
  The ledger keeps its content reachable (§21.4).
- **Parsing.** Parsing is data-only: the front matter and each `yaml pem-family` / `yaml pem-notice` block go through
  a safe loader that rejects duplicate keys, so no tag constructs an object. The reader runs none of the validator's
  semantic or Git checks (maturity, counterevidence, route health). Those belong to PEM governance, and the
  acceptance judged them.
- **Root facts.** `memory_schema_version`, `project_id`, `repository`, `scope`, `coverage_state`, `coverage_basis`,
  `accepted_base`, `candidate_overlay`, `detail_files`.
- **Entry facts.** For each family and notice:
  - `id`; `kind` (the family kind, or `NOTICE`); `state`;
  - the authority binding (`authority_binding`; for a notice, `normative_status`);
  - owner routes (`authority_owner`; a non-`NON_AUTHORITATIVE` notice's `owner`);
  - tags (the string items of `applicability`); lineage (`relations` of a lineage type);
  - `binding_health` as declared;
  - **record identity**: the SHA-256 of the canonical record block's bytes.
- **Reader state.** The cause is the first failure in pipeline order, since each stage needs the one before:
  1. `NO_ACCEPTED_PUBLICATION`;
  2. `ABSENT` (no root file at the revision);
  3. `UNPARSEABLE` (front matter, blocks, a heading/id mismatch, a duplicate id, or a read fact missing or outside
     its enumeration);
  4. `UNSUPPORTED_SCHEMA` (`memory_schema_version` ≠ 1);
  5. `PARTIAL_COMPOSITION` (a declared partition missing, or its digest not matched: a mixed revision);
  6. `CONFLICTING_COMPOSITION` (an overlay that does not compose).

  The publication passes stages 2-5 before any overlay is read; an overlay then passes 2-5 itself before 6.
- **The overlay.** Observed or candidate PEM content that differs from the publication composes only if it parses,
  names the publication as its base, and retires explicitly, never by omission. Otherwise the reader is
  `UNREADABLE` (`CONFLICTING_COMPOSITION`) wherever that content is observed. The overlay identity is the PEM
  subject's revision in that state. Disclosed: this repository's `candidate_overlay` is a free string naming no base
  (§O-1), so any observed overlay of it is `CONFLICTING_COMPOSITION`.
- **Foreign (Manual §16.11 (a) as amended by A11, SD-138; restated at revision 6).** A root is foreign unless its
  `repository` is one of the repository identities the ledger declares in the evaluated state (Manual §19.9: genesis
  or the latest `REPOSITORY_IDENTITY` or `PROJECT_FORK` at or before that position), compared exactly, never
  normalized. The root's `project_id` and the genesis project identity are never compared. A foreign root is
  `READABLE`: bound and tag candidates, freshness, (g) and (h) work, and every owner route is external, so no
  owner-bound candidate or stale binding is derived. **On `ssdp-shadow-3`**, whose genesis declares no repository,
  every root stays foreign until P1's fresh memory states its `repository` and a human-gated `REPOSITORY_IDENTITY`
  declares it there (A11 §5; A11 decision 10, a separate real-ledger authorization). **L2 consequence:** A10 §7 #6-#8,
  #10, #19, #20, #22 and #23 can run at L2 on fixture ledgers that declare a repository, their discharge still owed
  under #24 and L2's detailing; on `ssdp-shadow-3` they wait for that declaration. The interim reading of revisions 1-5 (every root foreign until Q-L4) is retired.

**Realizes.** "the **reader state**, `READABLE`, or `UNREADABLE` with a cause (no accepted publication, absent,
unparseable, unsupported schema, partial or conflicting composition)"; "never inferred from the observed tree, a
path or a parse".

**Weighed against.**
- The observed tree as the publication (`no_acceptance_no_publication`, `reader_without_publication_unreadable`;
  #15).
- Any actor's acceptance (`only_the_designated_actor_publishes`).
- A set of causes: later stages cannot run on earlier failures, and (g)'s human acceptance keys on one cause.
- Reading the root alone when a partition is missing (`reader_causes_in_pipeline_order`).
- Ignoring an invalid overlay and reading the base. That silently hides the candidate's memory change; refuted by
  `invalid_overlay_unreadable_where_observed`.
- A parsed-JSON record identity (YAML typing is interpretation). Cost: a reformat stales dependants (§5).

**Evidence.** The five cases above, plus `latest_counting_acceptance_of_the_mode`,
`native_subject_needs_the_designated_actor`, `publication_cause_before_overlay_cause`, `schema_before_partitions`,
`undeclared_root_is_foreign` (refutes comparing the genesis project), `project_id_never_compared`.

## 2. Occasions and the revert predicate (§16.11 (b))

**Settlement.**
- **Occasion keys.** There is one occasion per row of the table, with keys `binding` (activates), `migration`,
  `mature_change`, `revert_restoration`, `recurrence` and `policy:<trigger>`. A row fired by several sources (an
  intent and a `mature` tag, or a declared and a detected revert) is one occasion, owing one answer.
- **The revert predicate.** On the candidate, unit `u` of the effect-keyed write set (catalogue §1.2) is reverted
  iff `rev_X(u)` ≠ `rev_head(u)` and `rev_X(u)` equals the revision `u` held at some admitted position, read through
  historical views from genesis. Revisions are content identities (§1.5).
  - A deletion is no revert: absence is no revision, so a revert made by deleting a later-added unit goes undetected
    (disclosed, §32.2).
  - A partial revert is not detected (Manual §32.2).
  - A restoration is a candidate carrying a §19.4 restoration of a subject.
- **Revert as recurrence (§15.7).** The same predicate on the candidate of an admitted result derives one
  `recurrence.revert` decision keyed on `id(X)`, whether or not `X` integrates (§9): Manual §15.7 names "a
  candidate". It blocks nothing.
- **Where the recurrence occasion fires, per §15.7 signal** (the G2 register's §10.2/§15.5 and §15 rows, as
  reconciled in this revision):
  1. *Any item-route condition persisting through `RECURRENCE` answers*: recurrence is the chain's later decisions,
     held for a human and answered with no `TASK_RESULT`. The occasion fires on each held decision: its brief carries
     the PEM owner text, reader state and candidates; no slot is owed, since none can be carried and an owed one would
     strand the decision (Manual §10.3). E3.
     *Repeated discrepancies by one route* (SD-150, revision 7): DISCREPANCY decisions are keyed on their result
     records (E31), so no chain holds them. The second and each later admitted result of one item or part obligation
     (the route) whose conformance holds `DISCREPANCY` derives one `COORDINATE` decision, `recurrence.discrepancy`,
     keyed on that result record, unless that record already derives `recurrence.template`; every such result
     counts, that one included. Holder, answer and slots as in 3.
  2. *A candidate reverting integrated work*: `recurrence.revert` (§9). The occasion fires on it; a principal's
     coordination task owes the slots (E2); where the holder is the human, as in 1 (E3).
  3. *The same `HARD` template failing on one obligation across iterations* (SD-133 (a)): the second and each later
     admitted result failing one template on one obligation derives one `COORDINATE` decision, `recurrence.template`,
     keyed on that result record. It is answered once, by the first decision naming it, and its holder is the
     principal (the human with no plan); a principal's coordination task owes the slots (E2). A record key cannot
     reopen; a condition key would answer once and hide later recurrence (d8ab75c B1).
  4. *The same finding family across items* (SD-133 (a)): a finding that adds a new item to a family already holding
     a finding on another item derives one decision, `recurrence.family`, keyed on that finding record, with the
     same holder, answer and slots. A further finding on an item already in the family adds nothing.

  Decisions a human answers (signal 1's held chain decisions, and signals 2-4 and 1's `recurrence.discrepancy` where
  the human holds them) owe no slot; that is E3, accepted by
  SD-133 (b), whose wording for §16.11 (c) goes to the clarification batch (SD-120).

**Realizes.** "a unit of its effect-keyed write set returns to a revision it held at an earlier admitted position
other than its current one".

**Weighed against.**
- One answer per clause or source (`one_answer_per_occasion_row`, #1): more burden, and a `mature` tag has no clause.
- Comparing only the previous revision (`revert_to_any_earlier_admitted_revision`).
- Similarity matching (`partial_revert_not_detected`, #4).

**Evidence.** Also `deletion_is_no_revert`, `declaration_only_change_is_no_revert`,
`mature_tag_outside_scope_no_occasion`, `detected_revert_owes_slots_and_closeout`,
`declared_revert_answer_covers_detection` (A10 §5 item 4), `no_occasion_no_owner_text`, `no_pem_root_duties_stay_e3`
(refutes slots owed with no `pem_root`, a ruleset fact fixed at adoption), `revert_recurrence_on_the_admitted_result`,
`held_chain_decision_owes_no_slot`.

## 3. Route resolution, before genesis included (§16.11 (e))

**Settlement.** An owner route has the PEM grammar `SOURCE@REVISION:path[#locator]`.
- **This project.** A route names this project iff the root is not foreign (item 1) and `SOURCE` is one of the
  declared repository identities, compared exactly (A11 §4.9: the list holds every spelling, so another declared
  spelling of the repository also names it).
- **Resolved.** It resolves iff, in addition, `REVISION` is a commit in this repository's object store and
  `path#locator` locates one governed unit by catalogue §1.11, read as follows:
  - with no locator: the innermost unit owning the whole file;
  - for a revision at or after genesis: located in `Σ` at the first admitted position whose head contains it;
  - for an earlier revision: located in `Σ_0`, with genesis's scope terms resolved against that revision's tree.
- **Bound content.** The located region's bytes at `REVISION`.
- **Unresolved and external.** A route naming this project that fails any step is unresolved. One naming another
  source, or any route of a foreign root, is external.
- **Pre-genesis changes.** An owner change before genesis shows only as different content at genesis (§4). A
  pre-genesis A→B→A is not seen (E3, Manual §32.2).

**Realizes.** "names this project and its path and section locate a governed unit (§1.11)".

**Weighed against.** A foreign root's routes counted as this project's because `SOURCE` matches its own
`repository` (`undeclared_root_is_foreign`); a route matched against the root's `repository` alone
(`route_from_another_declared_spelling_names_this_project`). Validator aliases: §O-4.

**Evidence.** `route_classes` (under a declared list), `route_from_another_declared_spelling_names_this_project`,
`route_of_a_foreign_root_is_external_even_from_a_declared_source`, `root_repository_compared_exactly`,
`foreign_entry_only_by_tag`,
`pre_genesis_interval_endpoint_only`.

## 4. The historical-view query behind binding staleness (§16.11 (e))

**Settlement.**
- **Reference position.** Take the publications in project-history order, re-imports included. The carrying
  publication is the first of the latest run of publications whose record identity for the entry equals its current
  one. Its effect position is:
  - for `ACCEPTANCE`, the record's position;
  - for `LEGACY_ACCEPTANCE`, the earliest admitted position whose integration head contains the revision, or genesis
    when the revision predates it.
- **Reach.** `reach(b)` is the bound content plus every content reached by current, unvetoed `EDITORIAL` or
  `REPRESENTATION` judgments in their recorded direction (catalogue §4.4).
- **The query.** It runs over the owner subject's historical views at positions ≥ ref (catalogue §5.8). The binding
  state is the first of these that holds:
  1. **stale** if, at some such position, the subject is valid (not provisional) at content ∉ `reach(b)`;
  2. **review required** if the interval crosses a recorded `LEDGER_LOSS` boundary, or, in a frame, the candidate
     changes the owner's content or the owner is valid only prospectively;
  3. **current** if the subject is valid now, not provisionally, at content ∈ `reach(b)`;
  4. **review required** otherwise.
- **Display.** Only current is shown healthy.

**Realizes.** "a change later restored still counts"; "the earliest admitted position whose observed integration
head contains the accepted revision, or genesis".

**Weighed against.**
- Endpoint comparison (`restored_owner_change_still_counts`; #7, #19).
- The acceptance record's position for an import (`late_import_keeps_reference_position`,
  `reimport_keeps_record_change_moves`; #22).
- The earliest publication ever carrying the record, which keeps a reconciled entry stale
  (`reference_is_the_current_records_run`).
- Ignoring the loss boundary (`loss_boundary_review_required`), and letting it override stale (`loss_first`). The
  ordering "stale before loss or frame before current" is A11 §4.13's proposed Manual edit (SD-135; §O-7), with a
  stale binding staying stale in a frame (`stale_outranks_a_frame`).

**Evidence.** Also `owner_change_stale_equivalence_current` (#6), `owner_not_valid_now_review_required`,
`candidate_content_never_current` (#15), `reference_walks_back_over_the_run`, `change_at_the_reference_position_counts`,
`provisional_validity_is_no_accepted_change`.

## 5. Dependency identity and freshness (§16.11 (f))

**Settlement.**
- **Dependency identity.** `dep(e) = SHA-256(JCS([record identity, {memory_schema_version, coverage_state,
  coverage_basis, accepted_base, candidate_overlay} of the root, sorted route states]))`.
- **Route states.** Each owner route's binding state from §4. Each evidence route's availability is included only
  where this repository's retained objects decide it: a local route's `REVISION:path` exists or does not. External
  routes are excluded (E3).
- **Freshness.** A HAS is fresh in the evaluated state iff:
  - the reader is `READABLE` there;
  - every dispositioned entry and every current candidate has the same `dep` there as in the state the HAS was made
    in. That state is the result's basis state, re-derived by historical view, so nothing is stored.
- **When it is checked.** In the candidate's frame after each clean rebase and at each revalidation, the one after
  an absorption included. For a result without a candidate, at the admitted head at admission. After integration,
  never again.
- **Limit.** #5's "an unrelated PEM change makes nothing stale" holds only while the root's qualifying fields stay
  unchanged (§O-6).

**Realizes.** "a change to an unrelated entry stales none"; "every entry that would now be a candidate".

**Weighed against.**
- A whole-file digest (`unrelated_entry_change_stales_none`).
- Listed fields only (`assessment_change_stales_dependants`, #16).
- Dispositioned entries only (`new_candidate_stales`, #5).
- Re-evaluating integrated work (`integrated_verdict_stands`).

**Evidence.** Also `root_qualifier_change_stales_every_dependant`, `coverage_state_change_stales`,
`unrelated_change_stales_only_with_root_unchanged`, `route_state_change_stales`, `unreadable_at_evaluation_not_fresh`.
Cost: see §O-6.

## 6. Term normalization, ranking and the cap (§16.11 (d), Manual §0.6)

**Settlement.**
- **Normalization.** `norm(s) = casefold(strip(sub([\W_]+, " ", s)))`, the validator's presentation-only
  normalization, so the project has one. A tag matches iff `norm(term) == norm(tag)` for a string tag. Non-string
  `applicability` items are not tags.
- **The candidate paths.**
  - Bound: contract entry ids; binding the whole memory (`bind: [PEM]`) makes every entry bound (Manual §13.1
    "entries or the project memory", §16.11 (d)(1)), foreign ones shown external; never truncated.
  - Owner-bound: not foreign; `AUTHORITY_BOUND`, `PROPOSED_FOR_PROMOTION` carrying `authority_owner`, or a normative
    notice; a resolved route to a `GOVERNING` unit.
  - Typed: none under schema 1.
  - Tag.
- **No filtering.** An entry is placed on its strongest path only. State does not filter, because a retired entry
  can be decisive history; the state is shown.
- **The cap.** Typed and tag matches are listed apart and capped together: ranked by `(typed before tag, −distinct
  matched terms, id)`, the first `pem.match_cap` (default 10) kept, the count of the rest shown.
- **In a frame.** The base and overlay entries are unioned, with `CHANGED_IN_OVERLAY`, `RETIRED_IN_OVERLAY` and
  `NEW_IN_OVERLAY` marks. An entry is a candidate if either version qualifies, on the stronger of its two paths, so a
  candidate's overlay that downgrades or retires an owner-bound entry never removes it from the brief; its matched
  terms for ranking come from the union of its base and overlay tags.
- **Rendering.** An empty set is rendered "no candidate".

**Realizes.** "exact equality, after the catalogue's normalization"; "Bound and owner-bound candidates are never
truncated".

**Weighed against.**
- Substring search over summaries (the validator's `select_applicable`; `tag_match_exact_after_normalization`).
- Temperature ranking: temperature is salience only (`cap_ranks_by_matched_terms_then_id`).
- Owner-bound counted in the cap (`owner_bound_survive_the_cap`, #10).
- Overlay-only facts (`overlay_retired_entry_still_a_candidate`, #11; `overlay_cannot_drop_an_owner_bound_base_entry`,
  where the overlay's version alone would drop an `AUTHORITY_BOUND` entry).

**Evidence.** Also `bound_entry_outside_the_cap`, `whole_memory_binding_binds_every_entry` (refutes the narrowing
reading), `foreign_entry_never_typed`, `evidence_only_with_owner_route_not_owner_bound`, `typed_ranks_before_tag`,
`overlay_marks`, `normative_notice_is_owner_bound`.

## 7. Slot schemas (§16.11 (c), (h); catalogue §13.5)

**Settlement.** Each slot may instead be `NONE` with the new typed reason `PEM_UNAVAILABLE` (§8).
- `pem_activation`: `[{occasion, activates: bool, reason: <content ref>}]`, exactly one entry per fired assessment
  occasion (keys of §2).
- `historical_applicability`:
  - `has: <content ref>` to the HAS in its canonical shape;
  - `pem_basis` with exactly `accepted_project_state`, `accepted_pem` and `candidate_overlay_semantic_candidate`;
  - `dispositions: [{id, disposition ∈ APPLICABLE | NOT_APPLICABLE | REVIEW_REQUIRED}]`, with reasons left in the
    home;
  - `widened_search: bool`, required iff the brief showed a truncation.
- `closeout_learning`: `{answer ∈ NOT_MATERIAL | NO_UPDATE | UPDATE_PROPOSED, reasoning: <ref>, proposal: <ref>}`.
  The `proposal` is present iff the answer is `UPDATE_PROPOSED`.
- **Contract (§13.1).**
  - `memory = {bind: [entry id] | [PEM], terms: [string]}` and `change_intent ⊆ {rework, replacement,
    consolidation, optimization, scaling, migration, revert, restoration}`.
  - Lint checks the grammar only, since existence is plan acceptance's judgment.
  - Each is a closed object at L1.
- **Amendments (§13.4).** Added `bind` entries or intents are R1. Any `terms` change is R2.
- **Brief items.** A `HISTORICAL` item carries `{id, kind, state, path, binding_state, record_identity, mark}` and
  nothing else. The §16.3 brief also carries the reader state and the accepted-publication and overlay identities
  that template 2 checks the HAS basis against.

**Realizes.** "whose typed part is the three `pem_basis` identities and each dispositioned entry's identity and
disposition; reasons stay in the home".

**Weighed against.** Carrying summaries in briefs (`no_lesson_text_in_records_or_briefs`, #13).
`accepted_base` aliases (`basis_identity_canonical_fields`).

**Evidence.** Also `terms_change_r2_bind_and_intent_r1` (#18), `binding_owes_has_assessment_false_does_not` (#2),
`basis_identity_checks_overlay_and_project_state`, `duplicate_answers_fail`.

## 8. The templates (catalogue §14.3, §8.3 step 7)

**Settlement.** There are five `OBLIGATION` templates, all `HARD`. Each is evaluated with the PEM facts of the state
the result is evaluated in (§14.1).
1. `pem_occasions_answered`: one answer per fired assessment occasion. An occasion fired only on the candidate
   (revert, restoration) is checked at conformance.
2. `has_coverage_basis`:
   - the HAS dispositions every candidate the recorded brief listed (never a recomputed set);
   - `accepted_pem` and the overlay identity are those of the state the HAS was made in;
   - `accepted_project_state` is present (§O-10).
3. `has_fresh` (§5).
4. `pem_unavailable_reason`: `NONE`/`PEM_UNAVAILABLE` only while the reader is `UNREADABLE` in the evaluated state.
5. `memory_uncertainty_disposition` (result-only, at admission): a passing review judgment of work whose result
   stated an uncertainty carries the closed member `memory_uncertainty: {obligation, cause}` naming that result's
   cause.

**The routes.** Route 1 iff the result carries a candidate, so `REVIEW(X)` is derived on its clean conformance and
later item-level or integrated-result reviews judge that work, and carries no passing judgment or principal decision
(Manual (g)(1): "the result itself carries no passing judgment or decision"); route 2 for every other result. A
coordination result whose `AMEND` decision brings its plan-unit candidate is therefore route 2 ((g)(2) names "a
coordination decision"): its decision is refused until a standing human acceptance, so the candidate's review cannot
carry the uncertainty past the decision.

**Admission (§8.3 step 7).** A route-2 result stating a corroborated uncertainty is admitted with its never-lost
records. Its passing judgments and principal decisions are refused unless it cites, by a `standing` basis entry, a
standing `HUMAN_DECISION ACCEPT` on that obligation and cause; a cited `REJECT` admits nothing.

**Which state fixes the cause.** On route 1, the cause in the frame of the transformation the review judges, at the
review's admission; a rebase that yields a new frame re-runs template 4 there, and if the cause changed (e.g. `ABSENT`
to `UNPARSEABLE`) the review's acceptance no longer matches and the passing review is refused (cost: a new review).
On route 2, the cause in the admitted head at the result's admission keys `HUMAN_ATTENTION`.

**Realizes.** "a review's disposition of a memory uncertainty"; "Admission refuses every passing judgment and
principal decision in the request".

**Weighed against.**
- Withholding only S3 effects (revision 1; `records_only_passing_refused_until_human`, #21).
- Sending every uncertainty to a review brief (revision 0, B3; `coordination_decline_answers_nothing`, #17).

**Evidence.** Also `missing_answer_fails`, `coverage_against_recorded_brief` (#3),
`pem_unavailable_only_while_unreadable` (#9), `human_acceptance_same_cause_same_obligation`,
`cited_rejection_admits_nothing`, `review_passes_only_with_its_acceptance`, `route_predicate`, `waiting_route`.

## 9. Decision keys and outcome lists (§16.11 (e), (g), (h); §15.5, §15.7)

**Settlement.** Identities follow catalogue §10.2: `sha256("ssds.obligation.v1" ‖ rule ‖ JCS(target) ‖
JCS(params))`.

| Rule | Target, params | Holder | Outcomes; answered by |
|---|---|---|---|
| `pem.stale_binding` | `{entry, owner unit}`, `{position}`: one per admitted position ≥ ref where the owner becomes valid at content ∉ `reach(b)` and different from its previous valid content | standing plan's principal; the human with none | `AMEND` (its plan change in the same request), `CHALLENGE`, `ESCALATE`; the first admitted decision naming it. `ESCALATE` answers it, since it is no item route. The binding stays stale |
| `pem.update_proposed` | `{result record}` | the item's plan's principal | `AMEND`, `DECLINE` with reason |
| `recurrence.revert` | `{transformation: id(X)}`, derived when the result carrying the reverting candidate is admitted | the item's plan's principal; else the standing plan's; else the human | as catalogue §15.5 for detected recurrence: `AMEND`, `DECLINE` with reason, `CHALLENGE`, `ESCALATE`; the first admitted decision naming it, once. Each iteration's reverting candidate is a new `X`, so it derives a fresh decision. A recurrence occasion: a principal's coordination task owes the slots; the human, holding it with no plan, answers with no task and owes none (item 2, E3) |
| `recurrence.discrepancy` | `{result record}`, derived when the second or a later result of one item or part obligation whose conformance holds `DISCREPANCY` is admitted, unless that record derives `recurrence.template` (SD-150) | the item's plan's principal; else the standing plan's; else the human | as `recurrence.revert`'s: `AMEND`, `DECLINE` with reason, `CHALLENGE`, `ESCALATE`; the first admitted decision naming it, once. A principal's coordination task owes the slots; the human's answer none (E3) |
| `HUMAN_ATTENTION` (`pem.unavailable`) | `{obligation}`, `{cause}` | human | `HUMAN_DECISION` `ACCEPT` or `REJECT` |

**Waiting (§10.3).** While a route-2 uncertainty is unaccepted, the obligation is waiting on the human and is not
dispatched. After `ACCEPT` it is ready, and its next result cites the decision. After `REJECT`, or with no decision,
it is ready again once the reader is `READABLE`; no route to that is derived.

**Realizes.** "one for each accepted owner change after the reference position, keyed on the entry, the owner unit
and the admitted position of that change".

**Weighed against.** One decision per binding (`one_decision_per_owner_change`, #23).

**Evidence.** Also `no_standing_plan_decision_to_human` (#20, the holder only),
`update_proposed_derives_a_decision_and_writes_nothing` (#12), `revert_recurrence_on_the_admitted_result`,
`revert_recurrence_holder`, `recurrence_decision_answered_once`, `repeated_content_is_one_change`.

## 10. Closeout learning (§16.11 (h))

**Settlement.**
- **Who owes it.** The results of tasks answering the item obligation owe it: each implementer iteration of a
  `REPAIR` item, or of an item whose `change_intent` meets `{rework, replacement, consolidation, optimization,
  scaling, revert, restoration}`, or whose candidate carries a detected revert or restoration. Review tasks of the
  item do not owe it.
- **What follows.** The answer's schema is §7's. `UPDATE_PROPOSED` derives `pem.update_proposed`. No answer
  writes, admits or promotes memory.

**Weighed against.** Adding `migration` (`closeout_owed_classes`, #12): the PEM owner's closeout clause omits it.

## O. Open points

Points 1-5 go to the PEM schema owner (none is guessed; each fails closed). Point 7 is settled in A11 §4.13
(SD-135) and point 13 in A11 (§4.9, SD-138). Points 6, 8-12 are for the stakeholder at P3, or are disclosures.

1. **The overlay's base identity.** The schema text says only that an overlay "preserves its exact base identity".
   The validator reads `candidate_overlay.{identity, based_on_accepted_pem}`, and this repository's PEM has a free
   string there. Until the owner fixes the field, an overlay that does not declare its base is
   `CONFLICTING_COMPOSITION`.
2. **Partition coherence.** `detail_files[].sha256` and the partitions' `pem_partition` front matter are the
   validator's. The schema text gives only `detail_files: []`. Without a digest, a partitioned memory cannot be
   shown coherent and is `PARTIAL_COMPOSITION`.
3. **Validator-only names.** The schema text names `binding_health`, `applicability`, `relations` and `state`, but
   not `authority_binding`, `authority_owner`, `normative_status` or a notice's `owner`: only the validator does.
   Item 1 reads them as the validator spells them, for the owner to confirm. "Owner-recorded"
   `PROPOSED_FOR_PROMOTION` is read as carrying `authority_owner`, which the validator requires only for
   `AUTHORITY_BOUND`.
4. **Route-source aliases.** The validator's `local`, `repo` and `repository` aliases are not schema text, and
   are not read as naming this project.
5. **Typed bindings.** Schema 1 has none, so match path (3) is empty until item C.
6. **Root qualifiers (cost).** Under (f)'s literal fields, every publication that rewrites the root's
   `accepted_base` stales every open HAS. This repository's PEM rewrites it on each reconciliation. A10 §7 #5's
   control ("an unrelated PEM change makes nothing stale") then holds only for publications leaving root fields
   unchanged. The validator's `validate_has` is stricter still (any basis advance). It is kept as the Manual's text
   and measured (§31.9, §32.3).
7. **Order in (e): settled by SD-135, in A11 (§4.13).** Two texts conflicted. §16.11 (e) defines "current iff it
   is not stale and the owner's subject is valid now at the bound content", which literally lets a loss-crossing
   binding be current, and puts the loss case under "review required otherwise". Manual §32.2 says a binding whose
   interval crosses a loss boundary "stays review required until its entry is reconciled", which literally
   overrides stale as well. Item 4 keeps stale, then loss, then current. P2 attempt 2 (GB2) held that a register row
   cannot choose between accepted meanings; the stakeholder chose to settle the order as D3 text in A11 (SD-135).
   A11 §4.13 adopts item 4's order: stale is the stronger response (it derives decisions) and loss never yields
   current. Until A11 is accepted, item 4 realizes a proposed Manual edit, not accepted text. Case
   `loss_boundary_review_required` refutes §32.2's literal reading (`loss_first`).
8. **Recurrence's firing points: answered (Q-L5, SD-133, record item 93).** The stakeholder took the recommendation
   below; item 2 and §9 now carry it, and its wording point goes to SD-120. What was put: a Manual-level conflict. Manual §15.7 says
   detection "creates a `COORDINATE` decision", §16.11 (b) fires the occasion "on the COORDINATE decision it creates"
   and reserves E3 for occasions machinery *cannot* detect, and A10 §7 #1 and #17 presuppose a principal answering
   that decision with slots. Under the pending register (item 2), recurrence is detected for all four signals, but
   only a revert held by a principal carries the slots. The effect, plainly: the `pem_activation` duty on recurrence
   drops from E2 (a typed, checked answer) to E3 (the injected owner text only) for held chain decisions, for
   template failures across iterations, and for finding families across items. **Recommended answer:** (a) for
   signals 3 and 4, derive one decision per detecting result (the second and each later result failing the same
   `HARD` template on one obligation; the finding record that adds an item to a family), keyed on that record and
   answered once by the principal, owing the slots: this restores E2 and §15.7's text, and a record key cannot
   reopen (d8ab75c B1); (b) for decisions a human answers (held chain decisions, a human-held `recurrence.revert`),
   accept E3 and clarify §16.11 (c) to say a human-answered decision owes no slot, in the clarification batch
   (SD-120). Until Q-L5 is answered, the draft keeps item 2's firing points and discloses the E3.
9. **No `pem_root`.** Under it, no slot is owed. This reads (a)'s "stays at the level the injected PEM owner text
   gives it (E3)" as excluding slots (E2).
10. **`accepted_project_state`.** The template checks only its presence, because (c) names only the publication and
    the overlay.
11. **Shadow (SD-65, SD-130).** The reader is `UNREADABLE` (`NO_ACCEPTED_PUBLICATION`) until the PEM's
    `LEGACY_ACCEPTANCE` is imported, which under SD-130 follows P1's fresh memory. Until then: work owing no memory
    slot proceeds; work under review proceeds through the review's acceptance (route 1); records-only work waits, per
    obligation, on a human `ACCEPT` (route 2); after a `REJECT` it waits for the import, with no derived route to it.
    After the import, every root stays foreign on `ssdp-shadow-3` until a `REPOSITORY_IDENTITY` declares the fresh
    root's `repository` there (item 1; A11 decision 10).
12. **The acceptance key (Manual-level, P3).** `HUMAN_ATTENTION` and the acceptance are keyed on `(obligation,
    cause)`, so a human's `ACCEPT` given in one episode of, say, `UNPARSEABLE` governs a later, unrelated episode with
    the same cause on the same obligation: latch-like. The Manual fixes the key ("the same uncertainty, the same
    reader-state cause, for the same obligation"); flagged for the stakeholder.
13. **Foreign mapping: settled by A11 (§4.9, SD-138).** Item 1 and item 3 read the declared repository identities
    (revision 6).

## Proposed register rows

Moved to the register's owner: G2 workplan §4.2, the Stage S block's "S-10" rows (revision 5, accepted by SD-136; revision 6 proposes their update). The
text there began as this draft's revision 2 table and its preface; later revisions changed it there.

## Revision 1 (repairs of the revision 0 check's NO-PASS)

- **B1, foreign predicate.** Item 1 no longer compares `project_id` with genesis `project` (owner/repo form on
  `ssdp-shadow-3`; the same project would be foreign by spelling). The mapping is routed to Q-L4 with S-6. Until then
  every root is foreign, with the consequence stated: no owner-bound candidate or stale binding on `ssdp-shadow-3`.
  The cases use the real genesis value and claim nothing "after P1" (`foreign_until_q_l4_fixes_the_mapping`,
  `project_id_equality_fails_on_format_alone`).
- **B2, recurrence.** (a) The occasion fires on the decision recurrence creates; on a chain decision held for a human
  no slot is owed (E3, disclosed). (b) The revert signal is detected on the candidate of an admitted result, keyed on
  `id(X)`, not on the enactment. (c) A register row amends the pending §10.2/§15.5 row's text. (d) Cases for key,
  holder (human with no plan), outcomes and the single answer.
- **B3.** `bind: [PEM]` makes every entry a bound candidate, never truncated; the narrowing reading is refuted.
- **B4.** A §3.4 `REVIEW` row for `memory_uncertainty`; `pem_root`, `PEM_UNAVAILABLE` and that member listed for L1.
- **B5.** 25 cases added; all 24 of the check's mutants are now killed (typed and tag listed apart for M7).
- **B6.** "Closes" reworded: no discriminator closes at design level, and the unexercised parts are listed as owed at
  L2. #5's limit is stated in item 5. Item 1's case count is fixed. §O-3 lists the validator-only names. §O-7 cites
  both conflicting texts and goes to SD-120.
- **Notes taken.** The route-1/route-2 predicate and the state fixing the cause (item 8). The `(obligation, cause)`
  latch (§O-12). Frame ranking from unioned tags (item 6). The §16.3 brief's identities (item 7). The deletion
  disclosure (item 2). SD-130's consequence (§O-11). The free-string overlay disclosure (item 1). The refuted "slots
  anyway" reading with no `pem_root`.

## Revision 2 (repairs of revision 1's re-check NO-PASS)

- **R-B1, recurrence.** The G2 workplan's §10.2/§15.5 row now reads "Recurrence of an item-route condition … is no
  separate decision" (rewritten, not appended), names the held decision as an E3 occasion and `recurrence.revert` as a
  separate decision. Its §15 row's §15.7 note now gives the four signals, consistent with it. Item 2 states each
  signal's firing point. §O-8 frames the two unfired signals and the human-answered decisions as a Manual-level
  conflict for the stakeholder (Q-L5), states the E2→E3 effect and recommends an answer. §9's `recurrence.revert`
  row says each iteration's candidate derives a fresh decision and a human holder owes no slot.
- **R-B2.** Item 1 and §O-13 say the mapping was added to Q-L4 at plan revision 4, label the foreign default an
  interim reading stricter than the Manual, and state the L2 consequence. #14 and #5's rebase part join the owed list.
- **R-B3.** Eight cases kill N3, N7, N9, N10, N11, N17, N18-N20, N21 and N26. `review_pass_admissible` now checks the
  member's obligation and cause, as template 5 names both. The re-check's N22 no longer matches the revised code;
  re-targeted (cause-only, and any member), it is killed. Both harnesses: every mutant killed.

## Revision 3 (SD-133)

The stakeholder answered Q-L5 with the recommendation (record item 93). Item 2's signals 3 and 4 now derive one
`COORDINATE` decision per detecting record (`recurrence.template`, `recurrence.family`), answered once by the
principal, the human with no plan, owing the slots; human-answered decisions owe none (E3, its wording to SD-120).
Cases `template_recurrence_one_decision_per_detecting_result` (refutes a condition key),
`template_recurrence_holder_and_outcomes`, `family_recurrence_on_a_new_item` (refutes a decision on every finding)
and `principal_answered_recurrence_owes_slots`: 91 cases. The §15 row and the §10.2/§15.5 row of the G2 register
follow. Verified by the author (each new rule's first-failure, non-new-item and key mutants are killed by these
cases); no further same-family round, the change being the stakeholder's chosen option made concrete.

## Revision 4 (leads of the P2 Review's attempt 1)

The different-family Review of `e0610200` stopped at its usage limit before writing a record (gate-lift plan §9). Its
scratch mutants and probes left three leads here, each confirmed against the Manual and repaired:
- **Owner-bound candidates in a frame.** Item 6 stated "a candidate if either version qualifies", but the model
  derived candidates from the overlay's version of a changed entry only, so a candidate retiring or downgrading an
  `AUTHORITY_BOUND` entry removed it from its own brief, against (d)'s "union of those derived from the accepted
  publication and from the overlay". The model now takes the stronger of the two paths; item 6 says so.
  `overlay_cannot_drop_an_owner_bound_base_entry` refutes the overlay-only reading.
- **The route predicate.** Route 1 is now conditioned on the result carrying no passing judgment or principal
  decision, as (g)(1) states, so a coordination decision with a plan-unit candidate takes route 2 (`route_predicate`,
  refuting `candidate_only`).
- **An untested path.** Normative notices as owner-bound candidates had no case (the Review's mutant M10 survived);
  `normative_notice_is_owner_bound` kills it.

The fresh-context same-family check of these repairs found S-10's repairs faithful and two gaps: the union was
tested only on the owner-bound path (`overlay_cannot_drop_a_typed_base_match` added), and in a frame the ranking
count of a base-typed entry came from the tag union; it now comes from the version whose path is used.

94 cases, settled misses 0, 37 refuted readings. Every mutant from the Review attempt, the author and the checker is
killed, except two the checker judged equivalent or ranking-only.

## Revision 5 (the P2 Review's attempt 2, GB2)

Attempt 2 Reviewed revision 4 at `cc7117f5` (`qualification/ssds80/GATE-LIFT-P2-REVIEW-SSDS-8.0-CC7117F5-DIFFERENT-FAMILY.md`).
It found the candidate-union and route-predicate repairs sound. Its GB2, a SERIOUS CHALLENGE, held that item 7's
order of (e)'s states for a loss-crossing binding is a choice between accepted meanings, which a register row cannot
make. The stakeholder chose to settle it as D3 text in A11 (SD-135, record item 95). A11 §4.13 adopts item 4's
order unchanged. Item 7 now cites that edit; the case `loss_boundary_review_required` gains the refuted reading
`loss_first`, §32.2's literal sentence. The mechanism does not change.

The same-family check of this repair found it faithful; its one missing case, stale in a frame, is added
(`stale_outranks_a_frame`). 95 cases, settled misses 0, 38 refuted readings.

## Revision 6 (A11 accepted: items 1 and 3 restated)

A11 §4.11 asked for S-10's item 1 foreign rule and item 3's "names this project" to be restated on the declared
list, and the interim "stricter than the Manual" label dropped. A11 was accepted and applied (SD-138), so:
- item 1: a root is foreign unless its `repository` is a declared identity in the state; `project_id` is never
  compared; on `ssdp-shadow-3` every root stays foreign until a declaration (A11 decision 10);
- item 3: a route names this project when the root is not foreign and its source is a declared identity, any
  declared spelling included;
- §O-11 and §O-13 follow.

Model: `pem_gl.foreign` and `route_class` read the declared list. Cases: `foreign_until_q_l4_fixes_the_mapping`
becomes `undeclared_root_is_foreign` (its two refuted readings kept: comparing the genesis project, and matching the
source alone); `project_id_equality_fails_on_format_alone` becomes `project_id_never_compared` (refuted:
`project_id_equality`); `route_classes` runs under a declared list instead of a hypothetical mapping; new
`route_from_another_declared_spelling_names_this_project` (refuted: `root_repository_only`, revisions 1-5's
source rule). 96 cases, settled misses 0, 40 refuted readings, all reproduced. A11's own cases
(`cases_a11_model`, point 4) test the declared list's history: the list in force at the state, a declaration's
position, exact comparison.

**Revision 6's same-family check (fresh context, commit `039f762f`): NO-PASS, two blockers, no SERIOUS CHALLENGE;
repaired.** B1 (G2 row, below) dropped "with no adverse disposition standing" and "that path" from the required-item
exemption; restored to A11 §4.11's words. B2: no case required a foreign root before a route names this project
(its mutant survived); added `route_of_a_foreign_root_is_external_even_from_a_declared_source` (refuted:
`source_declared_only`). Its other survivors (case-folding, `/` to `-`, a substring match, `project_id` as an
identity) are killed by the added `root_repository_compared_exactly`; the author reran all five against the repair,
each now a settled miss. A root naming no `repository` is foreign, not an error. 98 cases, settled misses 0, 41
refuted readings, all reproduced.

**Different-family Review of `da3ff199` (2026-11-05): PASS**, no blockers (`qualification/ssds80/G2-REVISION-6-REVIEW-SSDS-8.0-DA3FF199-DIFFERENT-FAMILY.md`). Its note 1's missing
discriminators (a root naming no repository, a root on the list's second spelling, hyphenated and truncated route
sources under a local root) are added as `declared_list_read_whole_and_exactly`: 99 cases, 41 refuted readings.

## Revision 7 (SD-150: signal 1's discrepancy part)

L2b's same-family check raised SERIOUS CHALLENGE SC1: item 2's signal 1 realized "repeated discrepancies by one
route" as a condition chain's held decisions, but Phase E's E31 keys each DISCREPANCY decision on its result record
(catalogue §15.5's record-keyed decisions), so none is ever on a chain or held, and the detection had no mechanism.
The stakeholder answered gate-lift plan Q-L6 (a) (record item 102, SD-150). So:
- **Item 2, signal 1, restated.** *Any item-route condition persisting through `RECURRENCE` answers*: recurrence is
  the chain's later decisions, held for a human, as before (E3). *Repeated discrepancies by one route*: the second
  and each later admitted result of one item or part obligation (the route) whose conformance holds `DISCREPANCY`,
  from any `HARD` template, derives one `COORDINATE` decision, `recurrence.discrepancy`, keyed on that result record.
  A record that already derives `recurrence.template` derives no second decision. It is answered once, by the first
  decision naming it; its holder is the principal (the human with no plan); a principal's coordination task owes the
  slots (E2), a human's answer none (E3, SD-133 (b)). A record key cannot reopen (d8ab75c B1).
- **Item 9 gains a row.** `recurrence.discrepancy`: target `{result record}`, derived when the second or later
  discrepant result of one obligation is admitted; holder the item's plan's principal, else the standing plan's,
  else the human; outcomes as catalogue §15.5 for detected recurrence (`AMEND`, `DECLINE` with reason, `CHALLENGE`,
  `ESCALATE`), answered once.

Item 2 and item 9 are restated in place above. Model: `pem_gl.discrepancy_recurrence`. Cases
`discrepancy_recurrence_one_decision_per_detecting_result` (refuted: `chain_held`, the rows before SD-150;
`condition_keyed`; `doubled`), `discrepancy_recurrence_holder_and_outcomes`,
`discrepancy_recurrence_counts_a_template_record` (refuted: `skip_template_records`) and
`discrepancy_recurrence_on_consecutive_results` (refuted: `reset_after_decision`): 103 cases, settled misses 0, all
refuted readings reproduced. The model's input names no template, so "from any `HARD` template" (not only the same
one) is discriminated at the real owner. The G2 workplan's §10.2/§15.5 and §15 rows and its S-10 block follow (its
revision 7).

Disclosed:
- **Partition.** A `PARTITION` hands the route to the parts (§10.2/§15.5 row), so a discrepancy on the item before
  the partition and one on a part after it are on different routes and are not counted together.
- **Overlap.** A record deriving `recurrence.template` for one template that is also the second discrepant result
  from another gets one decision (SD-150); its target names only the template signal, so its brief text names the
  discrepancy too. A record may derive both `recurrence.family` and `recurrence.discrepancy`, as SD-133 allowed
  template and family together.

**Revision 7's same-family check (fresh context, `f7b2559f`): NO-PASS, two blockers, no SERIOUS CHALLENGE;
repaired.** B1: items 2 and 9 were not restated in place (only this section appended); now restated, with the status
and case count. B2: the G2 workplan's S-10 block rows for the §10.2/§15.5 and §15 rows still told them to say the
old rule; restated. Notes taken: item 9's row carries the template exception; the partition and overlap
consequences are disclosed; the two surviving model mutants (a template record left out of the count; the count
reset after a decision) are killed by the two added cases.
