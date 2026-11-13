# L8h detailing check: independent Claude-family review

**Verdict: PASS.** There is no Serious Challenge and no blocker. Ten notes follow; N1 and N2 should be dispositioned before the draft is inserted into the plan.

## Subject identity

| Item | Value |
|---|---|
| Subject | `workplans/active/SSDS-8.0-G2-L8H-DETAILING-DRAFT.md` (107 lines, R173–R180, tests 1–8) |
| SHA-256 stated by the brief | `06aadc1a7cca03a77c2b3b91f155bc53c1618c30762c0312e823bb190fd4da27`. **I could not check it**: Read, Glob and Grep cannot compute a hash. Probe P1 checks it. |
| Baseline | HEAD `2d79e8d8…` (the snapshot's latest commit matches this prefix; the full hash was not checked), plan revision 153, SSDP 7.2.1 |
| Review type | Read-only D3/D4 detailing check (software-design role). No implementation exists. |

The draft's superseded approval sentence is not treated as a defect, as the brief instructs. Every other unexecuted prerequisite in the draft still stands.

## Serious Challenge and blockers

**None.** I tried to falsify each item the brief names and found no case where the draft contradicts the accepted parents or a real production owner. The two strongest out-of-matrix findings, N1 and N2, follow the literal parent text but leave material consequences unstated. If the coordinator decides that the advisory must stay stable under network loss, N1 becomes a blocker; its repair is small.

## Notes

**N1 — An UNQUALIFIED consultation retires the newer-revision decision, and in-flight answers to it are then refused. (Recommended repair before insertion.)**
- **Where:** draft R173 ("UNQUALIFIED and adverse outcomes are observations too… reusable by R174 and R177") and R177 ("disappears… after… later standing consultation without relevant newer").
- **Counterexample:**
  1. Position 7: ACCEPTED consultation with `newer` r2. The decision `(NEWER_EXTERNAL, e, r2)` is derived, and the principal is issued a task for it.
  2. Position 9: the Dispatcher records UNQUALIFIED because of network loss. It is now the latest standing consultation and has no `newer`, so the decision is no longer derived.
  3. The principal's AMEND or DECLINE request is refused `OBLIGATION_NOT_DERIVED`, both at request level (`admission/legality.py:108-109`, envelope obligation not derived) and per record (`legality.py:228-230`).
  4. The next ACCEPTED consultation re-derives the same id.
- **Effect:** imports do not flap (R173 is correct there), but network loss flips whether the advisory is live and refuses principal work.
- **Parent basis for each reading:**
  - The literal parent supports the draft: the round says "a later consultation without newer", and `external_gl.newer_external` takes the latest standing consultation regardless of outcome.
  - The alternative reading is equally available. No model case pairs UNQUALIFIED with `newer_external`. It also follows the S-7 rationale ("the ledger's state changed, not the network") and Manual §20.2 (UNQUALIFIED "supersedes nothing").
- **Smallest repair (recommended):**
  - R177 reads the latest standing consultation that read the consulted head. That is any outcome except UNQUALIFIED; FORK, ROLLBACK and RETIRED retire the decision through mandatory supersession anyway.
  - R173 stays the one reader, with R177 applying the outcome filter.
  - Add the counterexample as a test and a mutant.
- **If the literal reading is kept instead:** disclose the consequence, and test the refusal and the stable re-derived id.

**N2 — RECONSULT on F1-composed (real) ledgers.**
- Derivation does not know which Admission composition is in use. F1 refuses every EXTERNAL_* record, because `shadow_boundary` admits only Phase F kinds (`engine.py:156`, `engine.py:1812`).
- So any git-pinned EXTERNAL subject on a real ledger would carry a RECONSULT that is permanently owed and can never be answered.
- Manual §10.3 says: "A ready obligation whose every answer Admission must refuse is a defect."
- No tracked `*.toml` file in the repository declares `kind = "EXTERNAL"`, so this is probably latent. Real ledgers were not inspected (no authority).
- **Repair:** state this interaction in R174/R176 and either show RECONSULT as waiting or list it among L10's disclosures. The REALIZE "no designated runner" wait (`workflow.py:1466`) is a precedent.

**N3 — The strict "current accepted triple" reading has a consequence that is not disclosed.**
- R175's reading is well founded. Under Manual §5.5, an ACCEPTANCE whose EXACT content basis names r2 stops being current once the subject moves to r3, so only the current triple can be the "current accepted" one. The rejected alternative, the "latest historical acceptance", would need an ordering that SSDS does not define.
- **Consequence:** the producer accepts r2, then integrates r3 without accepting it yet. A reconsultation now records ACCEPTED with no `newer`. That retires the r2 advisory (and refuses in-flight answers, as in N1), even though `imported_status(r2)` still holds and the consumer could legitimately pin r2.
- **Repair:** disclose this. No change to the design is needed.

**N4 — An AMEND whose plan change is refused later still answers the decision.**
- This family has no post-answer chain, unlike S-1 (`reports.py:784-813` shows that an admitted AMEND can have its change refused afterwards).
- The settled model agrees: an answered key stays answered.
- **Repair:** disclose this, and note that only a distinct `newer` triple derives a new decision.

**N5 — Behaviour in frames is not stated.** R174 derives in "admitted state or frame". R177 says nothing about frames. The S-1 and stale-binding families derive in the admitted state only (`reports.py:630`, `reports.py:662`). The difference looks harmless, because Legality reads the head, but R177 should say which applies.

**N6 — Make the partial-order mutants explicit, as R170 did.** There are three partial builds:
- the producer writes `newer` but the guard is kept: every consultation carrying `newer` is refused `SCHEMA_UNSUPPORTED`, so nothing is recorded and RECONSULT stays owed;
- the guard is lifted and the producer writes `newer`, but there is no consumer: `newer` is recorded and no advisory follows;
- the consumer is built without the producer.

Test 8's "missing narrow guard" covers at most one of these.

**N7 — Terminology.** R178 calls this an "event-keyed family", while R177 calls it condition-keyed. In the code, "event-keyed" means the fence and late-revert coordinations (`reports.py:1155-1158`). The phrase could lead a builder into the wrong fallback branch. Use "condition-keyed" throughout.

**N8 — The two governed integrations in R179 have not been shown to be buildable.**
- Existing fixtures change a pin only through foreign adoption (`test_phase_g_step8c_ii.py:239-257`).
- The 8d producer gets its newer revision through `absorb` (`test_phase_g_step8d.py:154-168`). That confirms the draft is right to call these proxies.
- An authored scope change to a structure key is supported in frames (`test_phase_f_step4c.py:351-382`). The full governed path, through item, contract write scope reaching the MANIFEST, review and integration, has not been demonstrated for either the producer or the consumer.
- **Repair:** run feasibility probe P4 before building. If it fails, the draft's stop conditions apply (a D4 blocker, or plan §8 if a new fitness edge is needed).

**N9 — Close the register's disclosures.** Register row 221 says S-7 "Closes: Phase G step 8's two disclosures." L8h's report should say whether they are closed.

**N10 — One translated case does not test what it appears to test.**
- In production, `pin_moved_to_the_newer_revision_discharges` passes because of R173's local-triple filter, not R177's revision comparison.
- So the revision test is covered only by test 8's "local external rev/Git commit substituted for producer rev" mutant.
- The builder should keep that mutant and not count this case as discriminating the comparison.

## Sound portions (checked against source)

**R173: one standing-consultation reader**
- `Support.base` (`support.py:45-60`) already covers acting, supersession, REVOKED/BLOCKED, continuity across loss boundaries, target conditions, veto, non-independence and a compromised issue key.
- `State.tgt` is True for every consultation (`state.py:727-745`). So the draft's explicit filter (target equals `s.subject_triple(e)`) is necessary and correct.
- Ties are broken by (position, id), as `by_kind` orders records (`state.py:445-449`).
- An old ACCEPTED plus a newer UNQUALIFIED keeps the import. Admission requires only an acting, non-F, ACCEPTED consultation of the triple (`authorize.py:321-325`), and UNQUALIFIED supersedes nothing (`authorize.py:314-319`).

**R174: RECONSULT triggers**
- The three triggers, the inclusive age limit and the age test applying to every outcome all match `external_gl.reconsult`.
- The parser rejects 0 and booleans (`state.py:245-255`).
- DISPATCHER is not in `AGENT_ROLES` (`workflow.py:42`), and `schedule.ready` turns only agent-held obligations into tasks (`schedule.py:62-63`). So RECONSULT creates no agent task, and L8h adds no network loop.

**R175: the `newer` producer**
- `of` is mapped from the view at the pin's commit, inside the single `derive(...)` at the qualified head (`consult.py:88-103`, `queries.py:726-745`). Reading the current triple of the same subject in that same derivation is coherent.
- `imported_status` (`queries.py:748-756`) keeps SD-128's limits.
- The schema already enforces ACCEPTED only, same subject, and not equal to `of` (`schema.py:833-837`).

**R176: the narrow guard lift**
- The `newer` clause in `checks.py:292-293` is separate from the offer clauses and the `{absorption}` clauses, so it can be removed alone.
- Admission's repository check and mandatory supersession (`authorize.py:305-319`) need no new reader of the producer ledger.
- F1's kind boundary is unchanged.

**R177: the advisory decision's identity**
- `make()` builds the id from kind, target and params only (`workflow.py:78-82`). So routing by plan stays metadata, and including `e` in the target separates two local external units observing the same producer triple.
- `principal(None)` routes to the standing plan's principal, otherwise the human (`reports.py:238-247`).
- The decision blocks nothing.

**R178: answers and the historical task basis**
- Legality already behaves as the draft needs:
  - an answer must name a derived obligation;
  - a DECLINE is refused only for item decisions;
  - C8 applies to AMEND (`legality.py:216-239`).

  So other outcomes are admitted and answer nothing, as in the R86/R91 precedent, with no change to generic Admission.
- `_issued_to_principal` (`reports.py:747-758`) is the right test for who may answer, read at the historical issue position.
- `Conformance.bound` falls back to `issued_obligation` (`conformance.py:156-168`, `364-377`), and publication recovery falls back the same way (`reports.py:1159-1164`). Neither path recurses into the result's own conformance.
- With no plan, the principal-candidate path refuses (`conformance.py:347-350`). With no task, a human AMEND fails `_carries_plan_change`. Both are concrete staged refusals that can be tested.
- Memory slots apply only to recurrence decisions (`items.py:130-141`), so the index-only lookup in `recorded` (`conformance.py:870-876`) leaves no gap.
- ESCALATE derives the existing attention (`reports.py:333-349`). A human's answer to it stays refused `OBLIGATION_NOT_DERIVED` (`legality.py:148-150`) until L8m.

**R179 and R180**
- Keeping the absorption proxy out of the qualification, and requiring a fresh consultation and import for the new local triple, both match §20.4 and the existing Admission rules.
- The owning surface is minimal, and no protocol source, snapshot or registry change is proposed.

**Tests 1–8** derive their expected outcomes from the parents and the eleven named cases, and the mutant list is broad. Apart from N6 and N10, I found no undeclared fitness edge and no weakened oracle.

## Challenge pass (bounded)

I tested whether the accepted parents themselves are inadequate on:
- §20.2/§20.4 against SD-128 (newer acceptance versus revocation);
- the register's key `(NEWER_EXTERNAL, e, newer)` against the model's key, which omits `e` (the register governs, and the draft follows it);
- the S-7 exception for adverse outcomes against the independent age trigger (the model code applies age to every outcome);
- the ESCALATE semantics of SD-188.

The draft resolves the one place where the parents are open (N1) in a way the literal text allows. No accepted authority is shown to be false or unrealizable.

## Evidence

**Inspected (read-only):**
- `AGENTS.md`; the software-design `SKILL.md`; `abstraction-and-concretization.md`. The architecture reference that `SKILL.md` routes to does not exist at the expected path (Glob found no `references/*.md`), so I applied the kernel and the SKILL contract directly.
- Manual §5.2–5.5, §10.1–10.4, §12.5, §15.1–15.6, §20.1–20.4.
- G2 register rows 205–229; Stage S S-7 (lines 359–402) and B7 (lines 685–701).
- `external_gl.py` and `cases_gl_external.py` in full.
- SD-128 and SD-187 to SD-189.
- Plan R159 (lines 6070–6086) and L8g's build record and R167–R172 (lines 6401–6536).
- Production code:
  - `support.py`, `queries.py`, `state.py`, `reports.py`, `conformance.py`, `workflow.py`, `items.py` (in `derivation/`);
  - `dispatcher/consult.py`, `dispatcher/schedule.py`;
  - `admission/checks.py`, `admission/legality.py`, `admission/authorize.py`, `admission/engine.py` (F1 boundary);
  - `ledger/schema.py`.
- Tests and fixtures: `test_phase_g_step8d.py:1-175`, `test_phase_g_step8c_ii.py:230-299`, `test_phase_f_step4c.py:351-390`.

I did not read the Codex check, the readiness survey, or the briefing and render code beyond the draft's claims.

**Executed:** nothing. No test, model or probe ran, and no pass is claimed.

**Proposed probes for the coordinator (not executed):**
- **P1:** `sha256sum` of the draft, to confirm the subject identity.
- **P2:** on the model, `newer_external([{position 7, newer r2}, {position 9, newer None, outcome UNQUALIFIED}], "r1")` is expected to return None. That confirms the model takes N1's literal reading.
- **P3:** after the build, the N1 counterexample through a real signed principal request, checked against whichever reading is chosen.
- **P4:** before the build, a fixture feasibility check of an ordinary governed producer integration plus ACCEPTANCE, and an ordinary governed consumer pin-changing integration.
- **P5 (needs ledger authority, which this review lacks):** check whether any real ledger declares a git-pinned EXTERNAL subject (for N2).

**PEM:** I used the coordinator's stated basis (`main@af02a1ac…`, blob `e389eea6…`, no overlay, coverage UNINITIALIZED) as data, without resolving it myself: these tools cannot read git objects. Nothing here depends on project history. No PEM was read or changed, and no absence claim is made.

**Tools:** there were no material tool findings beyond these limits: no hashing (P1) and no execution.

## Acceptance limits and remaining dependencies

- This review is the Claude-family detailing check owed by R180. It does not authorize the plan insertion, a build, real-ledger access, a campaign or a push.
- The bounded Codex falsification R180 requires is still owed.
- Still open, and still failing closed:
  - L8n/SD-189: no-plan human AMEND;
  - L8m/SD-188: human answers to attentions;
  - C39's ADMISSION-entry intake;
  - L8i–L8l, L9 and all of L10.
- Every test and mutant in tests 1–8 is unexecuted. N8's feasibility is unverified.

## Scientific scope

No scientific results were realized, and there was no human scientific gate and no scientific variant search. This was a deterministic, read-only review of a software contract, so no scientific null envelope or variant lineage was triggered.
