# Same-family check: L8l named-offer context rebuilt to SD-206/SD-207

Candidate: clone `.../scratchpad/cand`, branch `claude/l8l-sd206-rebuild` on `0eb94c41`, plus its uncommitted diff. Governing SSDP 7.2.1. Reviewer: Claude (same family as the author). Every probe ran on a copy at `$TMPDIR/sd207-review/cand` (`/tmp/claude-1000/sd207-review/cand`). The candidate clone was not edited.

## Verdict: NO-PASS

There is one reproduced code blocker (B1), one reproduced test-adequacy blocker (B2), and one SERIOUS CHALLENGE, also reproduced. The core wait/lost split for whole-tree contexts and for pending challenges works as SD-207 states.

## SERIOUS CHALLENGE (to SD-206 (b)/(c) and SD-207): the brief-to-admission window

The authority does not say which revisions a judgment "judged" when its reviewer read the brief before the judgment was admitted. SD-206 (b) says "at the revisions it judged, in its own frame". SD-206 (c) says a PASS "is then an informed revalidation". SD-207 says "movement before the judgment refuses nothing". The record carries no position, so the code anchors the context at admission − 1 (`offer_basis.py:243-250`, `:266-271`). The brief computes the context at render time (`offer_basis.py:317-320`).

Movement inside the widened context between rendering and admission is therefore recorded as judged, although the reviewer never saw it. With no certificates (the common, whole-tree case), that means any tree change.

**Reproduced** in the probe `test_probe_brief_time_versus_admission_frame`:
1. The brief shows `whole tree (unbounded)` with `moved_since_offer_base == []`.
2. `uncovered.md` then moves.
3. The review is admitted, and its recorded context shows `moved() == ['uncovered.md']`.
4. The integration returns `ACCEPT`.

So the "informed revalidation" guarantee fails for that window. Ordinary frame records accept head movement outside their explicit basis, so the stakeholder may decide this is acceptable. If so, it should be stated. Otherwise, one of these is needed:
- anchor the context at the bound reviewer task's issue position where one exists; or
- have the judgment carry its brief's context digest and treat a mismatch as stale or lost.

Routed to the stakeholder. This does not gate repair of B1 and B2.

## Blockers

**B1. A frame-X judgment admitted after X's integration is refused for movement before it. Reproduced.**
- **Where:** `offer_basis.py:250` returns `k - 1` for a judgment admitted after integration. `support.py:274-280` (`offer_currency`) then compares that frame view with the head view, since after integration currency is read in the admitted state (`currency.py:66-68`).
- **What fails:** any context movement between `k − 1` and admission refuses the judgment `STALE_BASIS`. The judged frame is fixed at `k − 1`, so the refusal is permanent once anything in a whole-tree context changes.
- **Violates:** SD-207, "movement before the judgment refuses nothing".
- **Probe:** `ProbeAcceptanceAfterIntegration`. The setup is: review, integrate, (move `uncovered.md`), then a human ACCEPTANCE of `plan.work` with `frame={"transformation": x}`.

| | Admission result | `offer_currency` | `stale_entries` |
|---|---|---|---|
| Nothing moved | admitted | 2 | `[]` |
| `uncovered.md` moved | `STALE_BASIS` | 0 | `[]` |

  The same result appears for a REVIEW (`ProbeAfterIntegration`). Its no-move case is refused for an unrelated reason, `CONFORMANCE_RESULT`.
- **Why the tests miss it:** mutant `m3`, which always uses `position - 1`, survives the module.
- **Fix direction:** for `k ≤ p − 1`, read the judged view, seeds and units on the admitted state at `p − 1`. That is where post-integration currency is read.
- **Reach:** limited. An `ADMITTED`-frame acceptance takes no context, which is a pre-existing scope choice. But the integrated-frame route is accepted (Currency docstring, F17), and the `k − 1` branch is new in this delta.

**B2. SD-207's central "moved context → lost" rule is untested for bounded contexts. Reproduced by a surviving mutant.**
- **Where:** `offer_basis.py:63-65`, the check that a widened unit moved.
- **Mutant:** `m10` deletes that check. It survives all 20 tests. Under it, a bounded context whose widened unit moves after review becomes a wait with no route. That is the §10.3 stranding SD-207 exists to prevent.
- **Why:** `test_moved_context_after_review_is_a_lost_review` uses a whole-tree context, and `test_pending_challenge…` moves only content outside the bound.
- **Draft residue:** the earlier owed control "a moved widened unit" was dropped from the draft, and the draft now claims the movement controls are covered.
- **Owed:** a signed control where a bounded context's widened unit moves after review, ending the principal's X. An item-obligation REVALIDATE control is owed too (see N4).

## Non-blocking findings

- **N1. An offer the carrier takes nothing of is "unresolved" for ever. Reproduced** (`test_probe_untaken_offer`).
  - **Where:** `offer_basis.py:201-202`. With `outputs` empty, `_compute` returns `None`, so every PASS is refused `STALE_BASIS` and integration is refused `OBLIGATION_PREDICATE_UNMET` indefinitely. `context_lost` returns False.
  - **Only exit:** a reviewer's `NO_PASS`, which the probe confirms is admitted and ends X. The old code ended X automatically through `STALE_RETAINED`.
  - **Brief text:** the brief says the context "cannot be read" (`:322`), which is misleading, because the content is readable but untaken.
  - **Authority:** under SD-206 (a), an empty seed should give an empty context, not an unresolved one. A realistic trigger is a carrier whose base already contains the offer's changes.
- **N2. A pending challenge masks other reasons for loss. Reasoned only.**
  - **Where:** `offer_basis.py:66`, `bound or pending` per certificate.
  - **Effect:** a certificate that fails for another reason, such as membership or content moved, and also has a pending challenge, waits. SD-207 says that case is lost. It resolves to lost only after adjudication: a delay, not a strand.
  - **Fix:** test the bound with the status check neutralized.
- **N3. Stale prose still describes the SD-206 (d) wait reading.**
  - `offer_basis.py:5-6`: "waits … never ends the iteration".
  - `engine.py:2437`: "REVIEW(X) waits for a fresh one (SD-206 (d))".
  - The test-module docstring, lines 1-4.
  - The `supersedes` parameter of `reviewed()` (test file, lines 38-46) is never used.
- **N4. Further untested branches.**
  - Mutant `m8` survives: it treats PROVISIONAL as not pending.
  - The item-obligation `REVALIDATE(review)` path (`workflow.py:1223`) is not exercised with an offer. I read it as deriving and answerable: a fresh review admitted at `n + 1` is unchanged, so it holds. This is reasoned only.
  - The deletion seeding (`_seeds` base branch) is covered only by an unsigned `subject_bases` unit test.
- **N5. Resource failures become "unresolved". Reasoned only.**
  - `offer_basis.py:238` catches `RuntimeError`, which includes `RecursionError`.
  - `_support_before` nests one full Support solve per judgment position whenever a candidate certificate has record-mode entries.
  - A deep nesting is therefore silently turned into an unresolved context, and the result depends on how warm the cache is (admission compared with cold replay).
  - Each trial History recomputes these solves cold. The pattern is inherited from the old code.
- **N6. Certificate currency is read on the head Support. Reasoned only.**
  - **Where:** `offer_basis.py:188` and `:219-220` read currency at `p − 1` on the head Support, not in X's frame. SD-206 (b) says "current in that frame".
  - **Effect:** the cases diverge only for record-mode entries. A certificate current at the head but not in the frame gives a context that is too narrow until any movement, after which the in-frame re-check marks it lost. The reverse case is over-wide. There is no unsafe acceptance, only spurious loss or widening.
- **N7. The "moved" list mixes in the carrier's own edits. Reasoned only.** `moved_since_offer_base` would include the carrier's own non-offer edits alongside head movement. This is not exercised, because the principal writes only plan units.

## Examined and found sound

- **Determinism.** Admission and replay use the same anchors: frame `p − 1` and `before = p − 1`. At admission the record is absent, so `position = n + 1` gives `n`. Trial Histories are fresh objects, with no shared `__dict__` memo.
- **Termination.** `_support_before` positions strictly decrease, so the recursion terminates.
- **Movement before review.** It is never refused before integration: `holds` short-circuits on an unchanged view.
- **`STALE_RETAINED` removal.** No path lets a stale context integrate. The trial's REVIEW currency gates `OBLIGATION_PREDICATE_UNMET`.
- **`status1` handling.** REVOKED, superseded and withdrawn certificates are lost. BLOCKED and PROVISIONAL wait, matching the K1 reading in `items.py`.
- **`subject_bases`.** Triple and string subjects are handled, and region containment covers parts. A manifest-only output is excluded, which is the literal reading of SD-206 (e).
- **Test baseline.** All 20 tests pass. The no-op mutant survives, as it should.

## Not examined

- The full suite.
- Cold-replay byte equality of derived outputs.
- Post-integration routes for an integrated review that later loses currency. This behaviour is inherited.
- Dispatcher-collected (non-human) offers.
- The renderer's other sections.
- The Manual sections beyond the delta's reads.

## Probes

All in `/tmp/claude-1000/sd207-review/`:
- `cand/orchestrator/tests/ssds/test_review_probe_sd207.py`. Run it from `cand/orchestrator` with `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src /tmp/claude-1000/ssds-runtime-20261115/bin/python -m unittest -k test_probe tests.ssds.test_review_probe_sd207`.
- `mutate.sh`, with logs `noop.log`, `m3_framepos.log`, `m8_provisional.log` and `m10_units.log`. All report `OK`, meaning the mutants survived.

## Scientific-check answers

- **Material findings.** SC, B1, B2 and N1–N7 above. I launched no agents.
- **Realized results or gate evidence.** I produced no gate evidence. I ran the changed test module, four mutant runs and five probe tests on a private copy, and these are review evidence only. Null envelope: the delta's derivation, admission, dispatcher and render changes, plus the changed tests. Not examined: the list above.
- **More than one variant.** Yes. There were four mutant variants (no-op, m3, m8, m10), each selected a priori to discriminate a branch. There were also five probe scenarios, extended once after seeing results: the REVIEW-after-integration probe was isolated with currency prints, then an ACCEPTANCE variant was added because the REVIEW case was refused for an unrelated reason. All of it used the same signed fixture data, with no held-out data. Lineage: a single session, nothing delegated or resumed.
