# Independent Claude-family implementation review: L8h frozen candidate `212c9c24`

**Bounded verdict: PASS for the implementation check (code plus the evidence delivered so far). Final L8h acceptance is NOT PASSED.** Required regression evidence is still incomplete (finding F1). This review does not ratify anything for the stakeholder, does not claim acceptance or production/runtime capability, and does not close L8m, L8n, F1 or the gate lift.

- **SERIOUS CHALLENGE:** none.
- **Code blockers:** none.

## Subject and applicability

- **Candidate:** `212c9c24` (diff at `l8h-build-evidence/claude-review/candidate.diff`). **Parent:** `441df1be`.
- **Governing authority:** SSDP 7.2.1; plan revision 155, §4.10 R173–R180 and "Tests owed (L8h)"; S-7 model `qualification/ssds80/models/external_gl.py:55-92` and `cases_gl_external.py`.
- The mutation subject `mutants/frozen-subject.json` names commit `212c9c24…d323d`, so the mutant evidence applies to this candidate.
- **Diff scope:** 7 source files, 3 test files, and the plan header/test refinement. No protocol source, generated snapshot or distribution changes.
- **Who executed what:** I ran nothing (read-only tools only). Every count below is reported by the author or a tool, not rerun by me.
- **Earlier detail reviews:** not counted. I read the Codex build review and the scope-only disposition only after forming my own assessment. Neither contradicts it.

## Findings (most material first)

**F1 — Required regression incomplete (blocks final acceptance, not the bounded code check).**
- `full-suite/status.tsv` lists 98 of 160 modules, all exit 0. `full-suite.log` still reads "completed 80 / 160".
- The plan's mandatory affected suites `test_phase_g_step8a`, `8b`, `8c_ii` and `8d` (Tests owed item 7) are missing from the final run, along with about 60 other modules.
- **Why it matters:** R174 now derives RECONSULT for every git-pinned EXTERNAL fixture, so any inherited assertion on obligation sets could change.
- I checked `test_phase_g_step8c_ii.py:146,310`. Both filter by kind, so the expected risk is low. But an unexecuted check is not a pass.
- Also still owed: whitespace on the final evidence documents (receipt line 52).

**F2 — The mutant specification record is not self-describing (low; does not affect kill validity).**
- In `mutants/specifications.json`, M20_advisory_blocks and M28_absorption_proxy show identical `old`/`new` text, which reads as a no-op.
- I verified the real mutations in the per-mutant trees:
  - M20, `dispatcher/requests.py:111`: `if any(o.kind=="COORDINATE" and "external" in o.target …): unmet.add("status")`.
  - M28, `tests/ssds/test_gate_lift_l7e.py:156-162`: integration replaced by `absorb`.
- Both kills are genuine. The record should carry the exact patches.

**F3 — One owed test has no direct case (low).**
- Tests owed item 1 requires that "frame predictions … do not authorize an answer absent at the held head". No test builds a frame-only advisory and submits an answer to it.
- The behaviour comes from unchanged Legality, which uses head obligations only (`admission/legality.py:83,227-230`).
- It is indirectly exercised by the in-flight retirement refusal (`HumanAndHistorical.test_retired_condition_refuses_inflight_principal_answer`, asserting OBLIGATION_NOT_DERIVED).
- **Surviving variant:** none plausible within the L8h owners.

**F4 — Minor coverage gaps (non-material).**
- **Wrong local repository combined with `newer`:** never tested together. The repository check is independent of the newer field (`admission/authorize.py:305-313`), and existing L8e/L8g tests cover REF_TARGET.
- **No `newer` on FORK/ROLLBACK/RETIRED from the real producer:** not exercised. The code structurally excludes it (`dispatcher/consult.py:109-110`) and the schema refuses it (`ledger/schema.py:833-837`).
- **Principal records-only AMEND:** only the human records-only AMEND refusal is tested. The C8 owner is generic and unchanged.

**F5 — Parent discrimination is a 15-test batch with a tail-only log (informational).**
- `mutants/parent-final.log` shows 4 intended failures: no `newer`, guard still present, and no RECONSULT.
- Which 15 tests were selected cannot be recovered from the log itself; the selection is described only in the author's receipt.

**F6 — Instrument scope note (informational).**
- The dependency tripwire (`mock.patch.object(w,'conformance', wraps=…)`) cannot see Conformance calls made on the separate historical Workflow that `_issued_to_principal` builds.
- I inspected that path (`reports.py:777-788` → `conformance.py:156-168`). It reads obligations only, never a result's conformance.
- M24 (own-result recursion) is killed.

**F7 — Scheduling observation (not a defect).**
- `dispatcher/schedule.py:70-79` allows at most one open coordination task per plan. While a principal-held advisory task is open, it holds that plan's slot.
- This is the existing generic scheduling rule shared by every COORDINATE family. It is not a consumer or Admission block under R174/R177.

## Code conformance, checked against the unchanged owners

**R173 — one standing-consultation reader** (`derivation/queries.py:784-813`):
- Standing means `d.base(rid) > F`, the unchanged Support base at `support.py:45-60`. That covers acts, superseded, REVOKED/BLOCKED, continuity, target, vetoed, non-independent and compromised key.
- Provisional observations are included and shown as `"P"`.
- Only consultations of the current local triple are read (`state.py:588`).
- Latest is the last element under `(position, id)` ordering, matching `State.by_kind` (`state.py:445-449`).
- UNQUALIFIED and adverse outcomes are included. The pin must be exactly one git pin on an effective EXTERNAL subject (`queries.py:774-781`).
- The same reader is reused by Workflow, Reports, Briefing and render, so there is no second "latest" reader.

**R174 — RECONSULT** (`queries.py:805-811`, `workflow.py:740-752`):
- The three triggers are independent: no standing consultation; latest UNQUALIFIED; and `s.n - position >= after`, where `s.n` is the local position (`state.py:426`).
- The age trigger is inclusive and applies to every outcome. With no policy key there is no age trigger.
- The parser is unchanged (`state.py:244-255`).
- Holder is DISPATCHER and the target is the triple with no params. `schedule.ready` issues tasks only to AGENT_ROLES (`schedule.py:63`).
- Nothing performs I/O. No consumer treats owed obligations as blocks: I checked the `.obligations` consumers in admission, dispatcher and interface.

**R175 — the `newer` producer** (`consult.py:97-105`, `queries.py:759-771`):
- `newer` is emitted only on ACCEPTED, from the same `derive(..., held.head)` instance used for `of`.
- It requires the same subject id, still a subject, accepted by `imported_status`, with a full triple different from `of`.
- There is no historical scan and no re-mapping of a new subject at the path.

**R176 — the narrow guard lift:**
- Only the `newer` clause is removed from `guarded_member` (`admission/checks.py:267-` area; diff lines 22-23).
- The schema is unchanged, and F1 refusal is retained (`AtAdmission.test_f1_still_refuses_newer`).
- The two inherited test edits (`test_gate_lift_l8e.py:847-866`, `test_gate_lift_l8g.py:751-755`) move only the newer expectation, because R176 genuinely changed the authority. Other guard tests are untouched, and M26 is killed.

**R177 — the advisory** (`reports.py:319-345`):
- The comparison is `newer.rev` against `of.rev`, both producer revisions.
- The key is target `{external: e, newer: triple}` with no params. The id comes from `obligation_id(kind, target, params)` (`workflow.py:78-82`), so the plan is excluded.
- Holder and plan come from `principal(None)` (`reports.py:239-248`). Answers are counted per id, so there is no latch.

**R178 — answers and historical basis:**
- Answers come from `items.answers_to` (acting decisions, `items.py:1712-1727`) with outcomes in {AMEND, DECLINE, ESCALATE}. An answer counts if the actor is HUMAN, or a non-human bound by `binding.obligation` to an envelope issued while the holder was PRINCIPAL (`reports.py:777-788`).
- The family is outside `identities()` and `binding_index` (`workflow.py:963-1003`).
- Conformance falls back to `issued_obligation` at the issue position (`conformance.py:365-377`). Historical recursion strictly decreases in position, so it terminates.
- ESCALATE derives attention through the unchanged `_escalations` (`reports.py:363-379`), and that attention WAITS (`workflow.py:1445-1446`).

**R179 — briefs:**
- `briefing.py:391-403` and `render.py:941-968` format the shared query output without re-deriving anything.
- They show the local triple, pin, latest observation (id, position, outcome, base, `of`/`head`/`newer` as recorded), triggers, age limit and position, non-blocking status, holder/routing plan, outcomes, the human "AMEND unavailable" line, and the ESCALATE attention wait.
- No absent `of` is synthesized. Field keys cannot collide with the fact keys (`schema.py:490-493`).

## Revision-155 scope-only refinement: legitimate

I verified this myself before reading the disposition, without mocking any hashes:

- `_hash` length-delimits every field (`content/view.py:42-50`).
- `cid` includes the term kind and the JCS term arguments, pins included (`view.py:276-292`).
- `content` hashes the ordered CID vector (`view.py:303-305`).
- `scope_identity` hashes the ordered term JSON (`view.py:399-402`).
- `rev` hashes `content` and `sem` as separate fields (`view.py:332-333`).

So under collision resistance, an ordinary scope change changes `rev`. The reserved UNCLASSIFIED construction (`view.py:295-302`) is correctly excluded.

The original fixture failure in `extra-cases2.log` (equal-rev assertion, two different digests) confirms the requested fixture is unreachable. That is an independently demonstrated wrong oracle, not a tolerance relaxed because a test failed.

The replacement covers both halves without claiming more than it shows:
- **Real producer path:** `ProducerStructure.test_scope_change_current_triple_is_recorded_with_its_revision` records the real changed-scope, changed-revision triple.
- **Consumer contract:** the synthetic equal-revision observation crosses real signed Admission (`TypedObservation`) and does not derive the advisory (`Advisory.test_scope_only…`). It makes no claim that the producer emits it.

R175, R177, the schema and the Manual are unchanged.

## Do the tests discriminate the owning source?

Yes, at the protected owners:

- **Two-repository integration** (`MultiRepository`): two real ordinary DOCUMENT integrations through Admission and Publisher, with no ABSORPTION entry asserted. The consumer's AUTHORED `model.scope` delta has no `adopts`. M28 (absorption substitute) is killed.
- **Partial-order mutants:** guard kept (M25), consumer omitted (M27) and producer omitted (M14) are all killed through the real source → record → decision path.
- **Mutation result:** 33 product mutants and 1 qualification-instrument mutant are killed; only the no-op (M00) survives. M00 doubles as a full pass of the l8h module on the frozen tree (49.6 s).
- **Fixtures below the boundary are legitimate:** Scenario chains for derivation-only claims, absorption only for diagnostic producer revisions, and mocked `currentness` (UNQUALIFIED) below the consult/Admission boundary.

## Evidence state (all author- or tool-reported, none rerun by me)

| Check | State |
|---|---|
| l8h focused tests | 38/38 in `focused9` (before the final delegating tripwire spy); 38 in full-suite row 79 and in the M00 run on the frozen candidate |
| Core runner | 395/13 PASS, including 32 installed-product tests (`core-network.log`); the earlier `core.log` DNS build failure is retained |
| Design models (`--seeds`) | PASS, including S-7 `cases_gl_external` with 0 misses |
| Snapshot / frozen resources | PASS |
| Mutation matrix | Complete (35 variants) |
| Full shadow suite | **Incomplete** (F1) |

## Null envelope, materiality, variants and lineage

- **Examined:** the changed owners and their unchanged consumers (support, state, items, conformance, legality, authorize, schema, schedule, render, the view hashes).
- **Not examined:** real ledgers and credentials, network, production scale, and the roughly 60 regression modules still pending.
- **Materiality basis:** authentication and answer counting, revision identity, publication/answer consumption, and blocking semantics.
- **My own alternatives:** I probed frame-only answers, wrong repository with `newer`, adverse producer outcomes, reading a later producer head, scheduler starvation, and historical-resolver recursion. None survived as a defect; they appear above as F3, F4, F6 and F7.
- **Author's variant lineage:** one Codex implementation family, about nine focused iterations, and extra-case runs (`extra-cases1/2.log`). The earlier project-wide history is unknown to me. No scientific D1/D2 claim is made.
- **Untracked artifacts:** the qualification receipt and mutation documents under `qualification/ssds80/` are not part of the candidate diff.

## Deferred limits (remain open, not closed here)

- **F1-composed ledgers:** RECONSULT can stay owed forever on an F1-composed git EXTERNAL. This is an unqualified §10.3 boundary owed at L10 beside R148 (R174 N2).
- **Human AMEND:** stays refused (`NoPlanAmend`, OBLIGATION_PLAN_CHANGE_MISSING); completion is owed at L8n.
- **Escalation attention ANSWER:** stays refused; owed at L8m.
- **Phase G step-8 disclosures (N9):** both are supplied at the shadow boundary only, as the receipt states. The other Phase G §3.7 exclusions stay with their existing owners.

**Disposition:** no code repair is requested on `212c9c24`. Final acceptance still needs:
1. A completed full suite on this exact candidate, including `test_phase_g_step8a`, `8b`, `8c_ii` and `8d`.
2. The final evidence-document whitespace check.
3. Exact mutant patches recorded for M20 and M28.