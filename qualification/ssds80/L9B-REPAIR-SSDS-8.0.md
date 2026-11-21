# L9b: four defects the L9 surveys found, probed and repaired, and SC-L9f-1's interim

**Status:** revision 4, closed: integrated at `65e8d629` with L9's first tranche (Codex's recheck of `58c27957`
passed). Revision 4 (Codex's review of `2cb1889b`, B3) gives the re-review's brief its required review item;
revisions 1-3 are on `claude/l9b`. The receipt note (§4) was added at gate-lift plan revision 188. Governing SSDP 7.2.1. Author: Claude.
Revision 1 (`c7dadf8c`) had a same-family check, NO-PASS on one small blocker (B1); revision 2 (`e6480f61`) repaired
it, applied the check's notes, and added item 5, SERIOUS CHALLENGE SC-L9f-1's fail-closed interim (SD-225). Its
recheck was NO-PASS on a new blocker, a strand for a principal's candidate; revision 3 repairs it. The bounded
check of the repair and the GPT-family reviews of the frozen tranche followed and closed it (above).

**Source.** The gate-lift plan's §4.11, part L9b (revision 179): three possible defects (C9-G6, A9-G18, A9-G7) and
R198's code repair. Each was probed first by a Claude subagent on scratch and fixture ledgers; the probes, their
outputs and the probe report are in the untracked `scratch-l9-2026-11-20/l9b/` (`probe-report.md`, `probes/`). The
author reran probes 1-3; their outputs matched the recorded ones exactly. No SERIOUS CHALLENGE: in each case the
owner text fixes the behaviour and the build departed from it.

## 1. C9-G6: a part result's contract after a re-partition

- **Defect.** `Conformance.contract` restricted a part result's contract by the part as derived in the evaluating
  state (`self.w.items.of`). After a re-partition replaced the part, `of` no longer found it (it searches only the
  required parts), so the contract widened to the whole item's: the probe's result, writing `records.md` outside part
  `b`'s share, had its `BOUNDARY.write_scope` `VIOLATION` read `CLEAN`, and its obligations widened from `o2`, `o3` to
  `o1`-`o3`. R41's owner (`derivation/context.py`) still derived `b`'s share at issue.
- **Consequence.** No admission decision changed on the probed paths: once `b` is replaced, a request bound to it is
  refused `OBLIGATION_NOT_DERIVED` (`legality.py:127`; catalogue §13.7). Every derivation reader of the admitted
  result's conformance saw the widened contract: a pending `X`'s `REVIEW(X)` reviewer, frame-evidence specifications,
  closeout and recurrence readers, the brief.
- **Owner text.** Manual §14.1: conformance is "a pure function of the contract at the task's basis"; §13.7: "each
  part's task is bound to its own part obligation"; catalogue §13.7: "each task's contract is the item contract
  restricted mechanically to its share".
- **Repair.** `Conformance._bound_at_basis` resolves the obligation the binding names at the stored envelope's issue
  position, by `Workflow.historical` (cached per history), the position R41's owner and `_reattestation_contract`
  read. With no stored envelope it reads `Items.holder`, which includes a part a re-partition replaced. A later item
  revision cannot widen it either, since the historical workflow is the one the task was issued from; a test now
  pins that (the check's N3, M1). Where the issue position derives no such obligation, which a legitimately signed
  envelope cannot reach, it falls back to `holder`, never wider than before (N5). With no envelope, a later item
  revision can still widen a result's contract: latent, carried with F-S24c's N5 to a later cleanup.
- **Not done here.** F-S24c's N5 (`context._issue_position` duplicating `envelope_position`) stays a later cleanup:
  this repair reads `issued_at`, which is `envelope_position`, so it adds no third reading.

## 2. A9-G18: a sibling rebase frame while a fence is unsettled

- **Defect.** `Workflow._unsettled_fences_uncached` named only `{x, original}`: the integrated rebase `X'_n` and
  `X`. A record framed in a sibling rebase `X'_m` of the same enactment, one that never integrated, was not named, so
  a human decision naming it escaped `NOT_SETTLED` while the fence was unsettled; a decision targeting `id(X'_m)` was
  refused `OBLIGATION_NOT_DERIVED` instead.
- **Owner text.** R84 refuses a human decision that "names a record of `n`'s integrated enactment (its task results
  and its frame `X` and `X'` records), or targets `id(X)` or `id(X')`"; catalogue §6.9 R12: "the unit of enactment is
  the transformation of one producing task together with its clean rebases"; the integration design I5 (N11) reads a
  record framed in `X'_m` "as any transformation of `X_0`'s enactment"; F41.
- **Repair.** The enactment's names are `X`, the integrated `X'`, and every rebase the history registers for `X`
  (`rebases_through`); a record is named when `in_enactment_frame`, the one frame test, places its frame, or a task
  result's transformation, in `X`'s enactment.

## 3. A9-G7: a stale HAS at the integrating admission

- **Defect.** `conformance_codes` read a stale `historical_applicability` as `CONFORMANCE_FAILED`, a merit (F35):
  the `OBLIGATION.has_fresh` hit is `INCOMPLETE` and not `waits`. A merit refusal records `refused_x`, which ends `X`
  and re-dispatches the item. Derivation routes the same staleness to `REVALIDATE(x)` with `X` pending
  (`items.py:460-463`, `workflow.py:1302`). So, by reading, one cause took two routes: a request revalidated after a
  memory publication landed was refused with a merit code. Whether that ended `X` depends on the request's other
  reasons, since `on_merits` needs every reason to be a merit (the check's N4 (c)); the merit end itself was not
  demonstrated on a fixture.
- **Owner text.** A10 §7 #16: "the HAS becomes stale at the next evaluation (rebase or integration revalidation,
  including after an absorption)"; Manual §16.11 (f): a stale HAS makes the result `INCOMPLETE`; the integration
  design I1, "Waits, not ends": conformance `INCOMPLETE` "because of the state, not because of the result, leaves `X`
  pending ... a stale HAS, which takes `REVALIDATE` (I3)"; plan reading at §4.9 (`:4100-4101`).
- **The route reading.** A10 decision 5 (SD-64) chose "the existing `INCOMPLETE` route (an iteration, within
  budget)". The integration design's I3, accepted with it (SD-163), realizes that route for a pending `X` as
  `REVALIDATE(x)`, which spends the `REVALIDATE` task's budget; derivation already builds it. This repair aligns the
  integration owner with it and changes no route.
- **Repair.** `engine._stale_memory`: an `OBLIGATION.has_fresh` hit is the state's wait when
  `Conformance.has_restorable` holds (the reader readable, the basis known, an entry new or changed since). It is not
  counted as the candidate's own defect, so the integration reads `CONFORMANCE_INCOMPLETE`, a non-merit refusal, and
  `X` stays pending for `REVALIDATE(x)`. Other `INCOMPLETE` hits stay the result's own. The hit is not tagged
  `waits`: derivation reads `waits` as waiting on an execution or a runner (`items.py:441`), a different route.
- **Not aligned yet (the check's N2, to L9d).** A `CONTRACT` or investigator candidate's stale HAS ends `X` in
  derivation (`items.py:1533`, `:369-370`); Admission's code is now `CONFORMANCE_INCOMPLETE`, and `pending_codes`
  already made that refusal non-merit, so no decision changes. A stale HAS beside another state-dependent
  `INCOMPLETE` still reads that other hit as the candidate's own at Admission, while derivation routes the whole
  result to `REVALIDATE(x)`: a split by reading, with no fixture yet.
- **Owed at L9d.** The real-owner case, an integrating request through the real Admission after a PEM publication
  lands, with #5's and #16's other halves (a change after integration reopens nothing; an unrelated change stales
  nothing).

## 4. R198: L8k's reason tokens

- **Defect.** L8k's accepted detailing (`SSDS-8.0-G2-L8K-DETAILING-DRAFT.md`, line 17) maps a wrong frame, a missing
  or stale release and a forbidden mode to `ENACTMENT_FRAME`, `ENACTMENT_RELEASE` and `REF_MODE`, and a wrong
  `from`/`to` on a legal edge to `REF_TARGET` "before appending"; A11 §4.11 names the first three; SD-187 confirmed
  the tokens. The build refused each case with an unlabelled lifecycle reason. Probe 4 confirmed every case refused,
  by test, with nothing appended.
- **The gate allocation (R198's reading, settled here).** No owner text fixes a gate per token; L8k allows "the
  responsible pre-append or integration gate". R160 lists the three as "New" reason codes; R198 delegates to L9b to
  state "for each token, whether it is an integration `REASONS` code or a lifecycle `EntryInvalid` reason". This
  departs from R160's "New" list: each token goes where its refusal happens, as a reason prefix.
  - at the lifecycle gate (`transition_problems`, and Admission's ended-carrier check at `engine.py:1050`), each
    refusal's reason leads with its token: `ENACTMENT_FRAME` (a frame not naming a fixed pending original carrier,
    an ended one included: the check's B1), `ENACTMENT_RELEASE` (no single release by identity, or one not
    authorizing the moved unit), and `REF_TARGET` (signed modes that are not the legal crossing's, an `UNCLASSIFIED`
    one included, as the A11 model's `record_must_name_the_two_modes` reads it). The refusal stays `EntryInvalid`;
    no `REASONS` member is added.
  - `REF_MODE` is GR29's refusal of a carrier that really crosses `UNCLASSIFIED` (the A11 model applies GR29 to the
    carrier's actual modes first). No production genesis holds an `UNCLASSIFIED` mode (`SHADOW_MODES`), so no carrier
    reaches it, and it is not raised: the model's `no_unit_transition_into_or_out_of_unclassified` stays unmatched,
    unreachable (the check's N1; revision 1 raised it for a signed endpoint, which the model reads as `REF_TARGET`).
  - at integration, a missing or stale approval stays `ENACTMENT_MISSING`, the §7.6 enactment condition's code, a
    non-merit wait the Dispatcher keys on (`dispatcher/requests.py:150`). So a release that goes stale after the
    approval was admitted carries no `ENACTMENT_RELEASE` anywhere: disclosed (N4 (b)).
  - unchanged: a `NATIVE` endpoint stays the schema's `SCHEMA_RECORD` refusal until 7b (R157); a frame with extra
    members is the schema's grammar refusal; "the carrier does not have a legal crossing" and "an ungoverned source
    transition has no release basis" keep their reasons.
- **Receipt note.** The L8k/L8l/L8n receipt gains a note pointing here when this repair closes.

## 5. SC-L9f-1's fail-closed interim (SD-225)

- **The challenge.** Raised by the same-family check of Stage S batch 10's draft and confirmed by its probe through
  the real Admission and publisher (`scratch-l9-2026-11-20/l9f/probes/probe_f_s28a.py`; the author reran it). A
  passing `REVIEW(X)` recorded `(o, NO_ACCEPTED_PUBLICATION)`; a publication then left the reader `UNREADABLE` with
  cause `UNPARSEABLE`; the integration was `ACCEPT` with no reason, carrying an uncertainty no judgment recorded.
  Manual §16.11 (g): "an acceptance binds one uncertainty for one obligation"; route 2's acceptance is "the same
  reader-state cause"; "No permissive effect of a result that states an uncertainty therefore exists before the
  uncertainty is accepted". The register's template 5 (S-10, R28) checks the review only at its admission, and the
  cause is read in the state the result is evaluated in (§16.11 (g)'s first sentence), so it can drift. The earliest
  owner is the S-10 row and the L2e reading: Stage S batch 10's S-28 proposes the register change (option A).
- **SD-225 (record item 139):** a fail-closed D4 interim now, disclosed at L10; the register change comes with
  batch 10's questions.
- **The interim.** `Workflow.review_records_uncertainty(review, X)`: a passing review of `X` holds only if it records
  the memory uncertainty `X`'s current result states on route 1, read in the evaluating state; true when the result
  states none. One predicate, two readers:
  - `_qualifies`: such a review does not discharge `REVIEW(X)`, so Admission's `review_codes` refuses the
    integration `OBLIGATION_PREDICATE_UNMET`, a non-merit code: `X` stays pending;
  - `_review_revalidations`: for an item's candidate, such a review counts as stale, so `REVALIDATE(review)` is
    derived (the integration design I4), and its answer, the reviewer's re-review, must record the current cause
    (template 5);
  - `ContractCandidate._extra_end`'s `lost()`: a principal has no `REVALIDATE(review)` (§10.3), so for a `CONTRACT`
    candidate such a review is lost, and when every passing review is, `X` ends "4 review lost" and `CONTRACT` is
    ready again (revision 3; the recheck's B1: revision 2 stranded it, `REVIEW(X)` answered and undischarged, the
    integration refused, a fresh review refused `OBLIGATION_ANSWERED`).
  So neither route strands (Manual §10.3, "no stranded obligation").
- **What it does not change.** Template 5 at a review's admission; route 2 (a standing human acceptance cites its
  cause); results stating no uncertainty. It only refuses more.
- **The tests** run the item's whole trajectory through the real Admission and publisher (refused,
  `REVALIDATE(review)` derived, the re-review recording `UNPARSEABLE` admitted, then integrated), and the `CONTRACT`
  candidate's end on l7f's `Ends` flow.
- **The re-review's brief (revision 4; Codex's review of `2cb1889b`, B3).** `Briefing.memory_uncertainties` gave a
  `REVALIDATE(review)` brief no required review item, so the restoring route lacked the item Manual §16.11 (g)(1)
  and §16.5 require. A review's revalidation is answered by a re-review of `X` (the integration design I4), so its
  brief now carries `X`'s current result's uncertainty as `REVIEW(X)`'s does; the drift test asserts the list, and
  the bounded check of `afda4da6` confirmed the rendered brief (the review form; the Dispatcher and `open_task` share
  the renderer). A re-review task issued before this change would fail `open_task`'s brief-digest check: shadow only.
- **Carried (the recheck of `e6480f61`'s notes, numbered separately from the first check's).** Its N2 is closed by
  revision 4 (above). N3: beside the drifted review, a
  current passing review that does not qualify for another reason leaves `_review_revalidations` deriving nothing (I4's
  existing rule shares it), latent and by reading; to L9d. N5: the predicate compares the whole member, looser than
  template 5 in no harmful direction; for a re-attestation the uncertainty's obligation is the result's binding, the
  `REVALIDATE(x)` identity, as in template 5, so a review recorded for `x1` stops counting once `x2` is current and, on
  an item, derives `REVALIDATE(review)` (by reading). N6: no cycle, no measurable cost.

## Tests

`orchestrator/tests/ssds/test_gate_lift_l9b.py`, 19 tests:
- `ShareAtTheTasksBasis` (5): the control before the re-partition; a part result's contract after it; one admitted
  after it; an item revision after issue (kills the check's M1); one with no stored envelope.
- `SiblingRebaseFrames` (4): the premise; every rebase and its records named; a decision naming a sibling-frame record
  is `NOT_SETTLED`; one targeting a sibling rebase is.
- `StaleMemoryAtIntegration` (3): a fresh HAS integrates clean; an unreadable reader is not the restorable wait
  (kills M7); a stale one reads `CONFORMANCE_INCOMPLETE`, not on merits, with `REVALIDATE(x)` derived.
- `L8kTokens` (5, on L8k's signed `/3` fixture): a wrong frame, an ended carrier, a missing or inapplicable release,
  and signed modes off the legal crossing each lead their refusal's reason with the token, nothing appended; at
  integration a missing approval stays `ENACTMENT_MISSING`.
- `UncertaintyDrift` (1, l7e's route-one flow): item 5's trajectory for an item.
- `ContractUncertaintyDrift` (1, l7f's `Ends` flow): item 5 for a principal's candidate; fails on revision 2.

**Discrimination.** On `1b4f00de`'s source, 15 of the 19 do not pass: 12 failures and 3 errors, as Codex counted.
The errors include names the repair adds (the unreadable-reader test's), so not every one discriminates behaviour.
The four that pass are the controls: before the re-partition, the sibling premise, the fresh HAS
and the integration case. On revision 1's source, the drift, ended-carrier and signed-modes tests fail. The check's
mutant copies M1 and M7 each fail their new test. M9 (a stale HAS beside another `INCOMPLETE`) is not caught: its
expected value is N2's open split, carried to L9d.

## Evidence

- `test_gate_lift_l9b`: 19 tests OK.
- The same-family check of revision 1 ([report](L9B-REPAIR-CHECK-C7DADF8C-CLAUDE.md)): NO-PASS on B1; N1-N6 applied
  or carried as above (N6: the cost of `rebases_through` per fence is trivial at fixture scale; the clause for a
  `TASK_RESULT` naming a rebase stays untested).
- The recheck of revision 2 ([report](L9B-REPAIR-RECHECK-E6480F61-CLAUDE.md)): NO-PASS on B1, repaired in revision 3
  as the recheck's own candidate fix showed; N1-N6 as above. The bounded check of revision 3
  ([report](L9B-REPAIR-RECHECK-B460E1B8-CLAUDE.md)): PASS, B1 closed, nothing else changed.
- Codex's review of `2cb1889b` ([report](L9-T1-REVIEW-2CB1889B-CODEX.md)): NO-PASS; its B3 is revision 4. The bounded
  check of revision 4 ([report](L9B-REPAIR-CHECK-AFDA4DA6-CLAUDE.md)): PASS.
- The full SSDS suite, 186 modules file by file: OK after repairs 1-3 (`scratch-l9-2026-11-20/l9b/full-r1.txt`);
  after all four (`full-r2.txt`); revision 2 (`full-r3.txt`); revision 3 (`full-r4.txt`). The Core suite was not run
  by the author.
- Mutants: the author ran none. The checks ran theirs on copies: M1, M3, M7, M9 (revision 1), and MA-MC and MF
  (revision 2); M1, M3 and M7 are now caught, M9 and MC survive as stated above, and MF became revision 3's repair.
- Not done: the real-owner reruns L9d owes.
