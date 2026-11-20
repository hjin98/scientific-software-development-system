# L9b: four defects the L9 surveys found, probed and repaired

**Status:** revision 1 on `claude/l9b` (on `1b4f00de`), not integrated. Governing SSDP 7.2.1. Author: Claude. A
same-family check and one GPT-family review of the frozen candidate are owed.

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
  revision cannot widen it either, since the historical workflow is the one the task was issued from.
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
  (`items.py:460-463`, `workflow.py:1302`). So one cause took two routes, by timing: a request revalidated after a
  memory publication landed was refused on its merits.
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
  responsible pre-append or integration gate", and R160 says a lifecycle refusal "raises `EntryInvalid` with its
  reason ... It is not a `REASONS` code". So each token goes where its refusal happens:
  - at the lifecycle gate (`transition_problems`), each refusal's reason leads with its token: `ENACTMENT_FRAME` (a
    frame not naming a fixed pending original carrier), `ENACTMENT_RELEASE` (no single release by identity, or one
    not authorizing the moved unit), `REF_MODE` (an endpoint `UNCLASSIFIED`, GR29, checked before the edge match), and
    `REF_TARGET` (a wrong `from`/`to` on a legal crossing). The refusal stays `EntryInvalid`; no `REASONS` member is
    added.
  - at integration, a missing or stale approval stays `ENACTMENT_MISSING`, the §7.6 enactment condition's code, a
    non-merit wait the Dispatcher keys on (`dispatcher/requests.py:150`).
  - unchanged: a `NATIVE` endpoint stays the schema's `SCHEMA_RECORD` refusal until 7b (R157); a frame with extra
    members is the schema's grammar refusal; "the carrier does not have a legal crossing" and "an ungoverned source
    transition has no release basis" keep their reasons.
- **Receipt note.** The L8k/L8l/L8n receipt gains a note pointing here when this repair closes.

## Tests

`orchestrator/tests/ssds/test_gate_lift_l9b.py`, 14 tests:
- `ShareAtTheTasksBasis` (4): the control before the re-partition; a part result's contract after it; one admitted
  after it; one with no stored envelope.
- `SiblingRebaseFrames` (4): the premise; every rebase and its records named; a decision naming a sibling-frame record
  is `NOT_SETTLED`; one targeting a sibling rebase is.
- `StaleMemoryAtIntegration` (2): a fresh HAS integrates clean; a stale one reads `CONFORMANCE_INCOMPLETE`, not on
  merits, with `REVALIDATE(x)` derived.
- `L8kTokens` (4, on L8k's signed `/3` fixture): each token leads its refusal's reason, nothing appended; at
  integration a missing approval stays `ENACTMENT_MISSING`.

**Discrimination.** On `1b4f00de`'s source, 10 of the 14 fail: all but the control before the re-partition, the
sibling premise, the fresh HAS and the integration case.

## Evidence

- `test_gate_lift_l9b`: 14 tests OK.
- The full SSDS suite, 186 modules file by file: OK after repairs 1-3 (`scratch-l9-2026-11-20/l9b/full-r1.txt`);
  after all four, see `full-r2.txt`. The Core suite was not run by the author.
- Not done: a mutant run, and the real-owner reruns L9d owes.
