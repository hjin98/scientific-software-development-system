# L9d: the reruns at the real Admission and publisher on scratch ledgers

Proposed detailing under SSDP 7.2.1, revision 2. Claude (Anthropic family) drafted it. Revision 0 (`7e2c3403`) had a
same-family check, NO-PASS on B1 and B2 with notes N1-N9, repaired in revision 1 (`10f581b4`); its recheck was NO-PASS
on NB1 and NB2, repaired in revision 2 (the last two sections). Baseline `e54d7aa4`
(G2 workplan revision 10 accepted, plan revision 187); gate-lift plan §4.11, row L9d (gaps A9-G2 to A9-G4, A9-G6, A9-G8 to A9-G13,
A9-G15 to A9-G17, A9-G19 to A9-G22), with the items revisions 181-183 carry to L9d.

**Decided after revision 2 (gate-lift plan revision 190; stakeholder decision record item 142).** Read the text
below with these answers; it is otherwise unchanged:
- **Q1:** option (a) (SD-238).
- **Q2:** SSDS's reader is repaired to S-10 item 3's grammar (SD-239). `SOURCE` runs to the first `@` and may hold
  a `:`. This draft's "Who fixes the colon" passage and its recommended answer to Q2 gave the protocol validator's
  character class an authority the PEM schema denies it (Codex's B2). They are superseded, and T6 asserts S-10's
  values.
- **L9d-R16 (#9):** SC-L9d-1 was decided a D4 departure and is repaired (SD-236). A candidate-less result stating
  `PEM_UNAVAILABLE` in any memory slot while `READABLE` refuses its request's passing judgments and principal
  decisions, their bytes retained. "An admitted `INCOMPLETE`" holds for the result alone.

**No SERIOUS CHALLENGE.** Two findings carry a stakeholder question (Q1, and Q2 as reframed in revision 2):
- **R196's positive case has no instance (L9d-R12).** A `NEWER_EXTERNAL` decision is held by the standing plan's
  principal when one stands and by the human with no plan otherwise (`derivation/reports.py:241-250`, `:355`); L8n's
  carrier admits a human's `AMEND` only on a human-held decision bound to a plan (`derivation/human_carrier.py:76-77`;
  SD-189: "on a human-held coordination"). So no human `AMEND` of that family can ever be carried, with a plan or
  without. Probed on L8h's fixtures: `(HUMAN, None)` without a standing plan; `test_gate_lift_l8h.py:250` asserts
  `(PRINCIPAL, plan.work)` with one.
- **S-10's `https://` route source is outside the PEM owner's route grammar (L9d-R13).** The settled case
  `route_from_another_declared_spelling_names_this_project` expects `RESOLVED` for the declared `https://` spelling;
  S-10 item 3 also makes another project's route `EXTERNAL`. The repository's own PEM validator
  (`source/project_engineering_memory.py:52`, `:200-207`, `:321-324`) and SSDS's reader, which copies it on purpose
  (`analyzers/pem.py:6-11`, `:337-338`; S-10 §O-3), exclude `:` from `SOURCE`, so both routes read `UNRESOLVED`. That
  fails closed both ways, and no validator-accepted publication can carry such a route. The baseline is kept, the
  case element is reported unmatched, and widening the grammar is the PEM schema owner's change, asked as Q2.

Other material findings, each handled inside a reading: the existing #13 test cannot discriminate (L9d-R7); #21's
subject variant as tested cannot show dependents' readiness (L9d-R8); the `workflow.py` R86 comment is too broad, now
shown by a run (L9d-R10); L9b's N2 and N3 are concrete hypotheses with fixtures (L9d-R11).

**Authority.**
- The Manual `orchestrator/docs/ssds-8.0-architecture.md` and the catalogue `orchestrator/docs/ssds-8.0-mechanism-catalogue.md`,
  read through the G2 register (`workplans/active/SSDS-8.0-G2-SHADOW-D4-WORKPLAN.md` §4.2).
- A10 §7 (`qualification/ssds80/MANUAL-AMENDMENT-A10-PROPOSAL-SSDS-8.0-PROJECT-ENGINEERING-MEMORY.md:251-281`) and
  its register entries A10-R1 to A10-R4 (`:314-321`), accepted by SD-66.
- The stakeholder record (`qualification/ssds80/STAKEHOLDER-DECISION-2026-10-13-SSDS-8.0-WORKFLOW-LAYER.md`): SD-70,
  SD-73, SD-103, SD-185, SD-189, SD-202, SD-225.
- The plan's accepted readings: R84, R86, R89, R98, R99, R108, R109, R119, R193-R198.
- The settled Stage S and design cases, as written:
  - `qualification/ssds80/models/cases.py` (S1);
  - `cases_s5_8_13.py` (S5 §8);
  - `cases_s3.py`;
  - `cases_gl_l6.py`;
  - `cases_gl_pem.py`;
  - `cases_a11_model.py`.
- L9a's index (`qualification/ssds80/L9A-CASE-INDEX-1B4F00DE-CLAUDE.md`) maps each case to its owner and expected
  value. L9b's record (`qualification/ssds80/L9B-REPAIR-SSDS-8.0.md`) gives G7's and G18's results.
- **G2 workplan revision 10** (batch 10, SD-227 to SD-232) binds since plan revision 187 (blob `4ca9ffba`). L9d
  depends on it in one place: #17's integration half and the drift cases read template 5 at integration as SD-227
  settles it, which equals SD-225's built interim in both branches. The case cites SD-227.

**What does not change.**
- No production source changes. L9d adds test modules and one frozen test-data file (L9d-R15).
- If a rerun shows a production owner departing from accepted text, the rerun stops at that case, and the defect goes
  through L9b's repair pattern: probe, record, repair with a discriminating test, same-family check. It is not
  patched inside L9d.
- F1 (GR13), GR9's lifecycle opt-in and R109's publisher-free composition root are unchanged. No real ledger is
  read, written or activated.
- Existing tests are not edited. A stale docstring or comment is L9a's text correction (A9-G5, A9-G10, A9-G15,
  A9-G22's note); L9d reports what its runs show.
- No Manual, catalogue, register, release-state or PEM text changes.

## Readings

#### L9d-R1 — what a real-owner rerun is here (A9-G1)

**Owner text.** §4.11: "A real-owner rerun here is the production function, through its production entrypoint, on a
scratch or fixture ledger (A9-G1)"; G2 workplan §5.1 items 2 and 4 ("at the production owner the catalogue names").

**The reading.** A test counts as an L9d rerun only if every step of the case passes through one of these production
entrypoints:
- `Admission.admit` or `admit_lifecycle` (`admission/engine.py:736`, `:928`);
- the real `Publisher` composed by `Integrating.composed` (`test_gate_lift_l7d.py`), with `l7e.Hooked` only pausing or
  crashing it at the points its hooks name;
- the Dispatcher's `schedule.ready`, `issuable`, `issue` and `brief_for` (`dispatcher/schedule.py:53`, `:70`, `:103`,
  `:123`), and `requests.integration_due` and `integration_request` (R99);
- the interface's `Session` (`interface/operations.py:130`): `status`, `inspect`, `open_task`, `ask`;
- derivation read from the ledger the run wrote (`derive(read_chain(...))`, `Workflow`).

**What does not count.** These may set up a scratch ledger but never carry the case's own step:
- a `_scenario.Scenario` chain;
- a hand-appended entry (`FrameFixture.install`, R89's fixtures);
- an owner function called directly (`_adjudication_eligible`, `RouteEligibility.routes`).

**Expected values.** Each comes from the source cited in the test, never from the code under test.

**Code sets.** Admission returns a set of codes where a model gives one token. In that case the test asserts the exact
set, and cites the owner text for each code beyond the case's own. Example: L9d-R9's re-application refusal adds
`OBLIGATION_PREDICATE_UNMET` under R98 and design N14, because `X` has already ended.

**Real ledgers.** Every case is also reported unexecuted on a real ledger, with F1, C3 and R109 as its owners. The
index says this once (L9a's index, header); L10 discloses it. No per-case repetition is needed.

#### L9d-R2 — groups 2 and 3: chain class (A9-G2)

**Owner text.**
- `29da56e` B1 (e) (`qualification/ssds80/MANUAL-REVIEW-SSDS-8.0-29DA56E-NO-PASS.md:123,155`): "class not lower than
  the highest class in the chain"; "an R2 counter-upholding against an R3 human upholding is refused or routed to R3".
- SD-103.
- §4.11: "chain class ... uphold[s] a challenge on a judgment whose target is not an integrated one (chain class on
  a triple `REVIEW`, `test_phase_f_step4b.py:622-627`)".

**Owner.** `admission/authorize.py:94` → `_adjudication_eligible` (`:126-133`), reading `Judgments.nonind`
(`derivation/judgment.py:1009`) and `chain_needs_human` (`:874-897`).

**The harness.** `test_gate_lift_l7e.Lifted`. The item's implementer, an `ATTESTED_FRESH` agent bound by a `HARNESS`
envelope, integrates `records` through the real publisher (`integrated()`, l7e:156). `records`' revision then has a
known author, not `UNKNOWN`.

**The case.**
1. The root is an agent `REVIEW PASS` of the triple `(records, scope_id, rev)` at the integrated revision. It is bound
   to a reviewer task issued for that subject's `ACCEPT` obligation (`PlanLedger.issue_for`, l3c:123).
2. A `CHALLENGE` `c1` of the root.
3. The control: an `ADJUDICATION UPHELD` of `c1` by a fresh agent bound to the `ADJUDICATE(c1)` task. It is admitted,
   because no human record is on the chain and `records` is D4.
4. On a second branch of the same setup, a human's `ADJUDICATION UPHELD` of `c1`. It is admitted: the human is
   independent because the author is known, so no attestation is needed.
5. A `CHALLENGE` `c2` of that upholding.
6. A fresh agent's `ADJUDICATION UPHELD` of `c2`, bound to the `ADJUDICATE(c2)` task. It is refused alone with exactly
   `("AUTH_ACTOR",)`.

**What it asserts.**
- In both branches `nonind` is `False` for the agent's adjudication, so independence is not what refuses it.
- `chain_needs_human(c2)` is `True` and `chain_needs_human(c1)` is `False`.
- `ADJUDICATE(c2)`'s eligible judges hold only humans (`workflow.py:1905-1911`).

**The policy table (N7).** `ADJUDICATE`'s judges come only from the domain's `adjudicators`, defaulting to the owner
(`workflow.py:1905-1911`), so the fixture's `extra_policy` states them before the tasks are issued:

```toml
[domains.D4]
owner = "<genesis human>"
adjudicators = ["<genesis human>", "agent:<ADJUDICATE(c1) task id>/1", "agent:<ADJUDICATE(c2) task id>/1"]
```

The agents' ids are their tasks' actor ids (`RequestFixture.bind`: `agent:<task id>/1`), predictable from
`issue_for`'s `t-<n>-ADJUDICATE` names. The human's upholding (step 4) is the owner's.

**Binding check (build-entry check 7).** For step 6's exact `("AUTH_ACTOR",)` the agent's request must reach
authorize's refused-alone path (`authorize.py:94`) with no other code: its envelope is bound to `ADJUDICATE(c2)`
(holder `REVIEWER`, `workflow.py:885`), its role permits `ADJUDICATION`, and the request carries only that record and
the task's `TASK_RESULT`. If Admission also refuses a judge the policy does not name, or any other code appears, the
test asserts the exact set with each code's owner cited, or stops if an owner cannot be cited.

**Discriminator.** A mutant that drops the class term admits step 6.

#### L9d-R3 — group 2: `unknown_lineage_owner_agent` with a known-author control (A9-G3)

**Owner text.** S1 `cases.py:136-140`: routes `set()`, waiting `True`, "an unknown-lineage agent never counts as
independent".

**Owner.**
- `RouteEligibility.independent` and `routes` (`judgment.py:1119-1128`, `:1148-1180`), whose policy table is
  `owner`, `adjudicators`, `humans` and `unattested_agents` (`derivation/state.py:186-187`).
- The owner's `ADJUDICATE_DISAGREEMENT` judges (`workflow.py:1895-1904`) and its readiness.
- At Admission, `_independent` for a non-fresh binding (`judgment.py:1024-1030`).

**The case.** On `Lifted`, after the integration:
- an adverse `REVIEW NO_PASS` of `{transformation: x}` by one reviewer task vetoes another reviewer's `PASS`. Both are
  admitted through the real Admission, bound and framed in `X`, and both precede the integration;
- the policy names an agent `U`, by its task actor id, as the domain's `owner` and `adjudicators`, with `humans = []`
  and `unattested_agents = [U]`. This is the policy table `test_judgment.py:207-213` uses at derivation.

**Expected.**
- The derived `ADJUDICATE_DISAGREEMENT` waits, naming no judge, and the human attention is shown. Waiting `True`;
  read through `Session.status` and `inspect`.
- At Admission, `U`'s own superseding `REVIEW` or `ADJUDICATION`, bound under a non-`HARNESS` route
  (`lineage_class: UNKNOWN`, `RequestFixture.bind`), is refused, with `nonind` `True`.

**The control.** The same ledger and policy with `unattested_agents = []` and `U` bound under `HARNESS`
(`ATTESTED_FRESH`):
- the routes are `{2:owner-supersession, 3:relief-by-owner, 4:upheld-challenge}`, as `non_author_owner` reads them
  (`cases.py:124-127`);
- `U`'s supersession is admitted.

This shows the refusal comes from unknown lineage. The baseline's RA test (`test_phase_f_step12.py:495-501`) could not
show that, since every root there was of unknown authorship.

#### L9d-R4 — group 3: `policy_names_resolver`, route 3 and the transformation-review form (A9-G4; R194, R197)

**Owner text.**
- S1 `cases.py:131-135`: routes `{2:owner-supersession, 3:relief-by-owner}`, not waiting; "the author adjudicator still
  cannot uphold a challenge".
- SD-185: route 3 is unchanged for transformation `REVIEW` and `CONFORMANCE`, so their relief is order-free; whether
  they need SD-185's later-position rule is a question in the SD-120 batch.
- `test_gate_lift_l7g.py:680-702` asserts the order-free reading at derivation.

**Owner.**
- `Judgments.relieved` and `relieved_on` (`judgment.py:355-391`);
- `vetoed` (`:345-353`);
- route 2's supersession at Admission (`_supersession_authorized`, `authorize.py:192-194`);
- `review_codes` at the integrating admission (`engine.py:2395-2420`).

**Why the author is a human (N3).** In S1's state (`cases.py:96-111`, `_state`) `H` is a human: the content's only
author and the adjudicator. The discriminating property is that the adjudicator is an author of the judged content.
An agent implementer cannot keep it: its envelope carries no `ADJUDICATION` (`ROLE_TEMPLATES["IMPLEMENTER"]`,
`AUTH_ROLE_KIND`), and no other bound agent shares its lineage. So the case runs on a human-authored integrated `X`.

**The harness: L8n's human carrier on `/3`.** `test_gate_lift_l8n_human_carrier.HumanCarrierFixture` integrates a
human-produced candidate (SD-189: "an authenticated human executed it") through the real Admission and publisher
(`HeldHumanCarrier`, l8n:87-106). `X`'s author is that human, `H`. Its policy (`extra_policy`) names a second
registered human `O` (`Objections.second_human`'s path) as the D4 `owner`, and `adjudicators = ["<H>"]`. After the
integration, through the real Admission:
- `N`'s `REVIEW NO_PASS` and `P`'s `REVIEW PASS` of `{transformation: x}`, framed in `X`, are admitted. They act,
  since `X`'s enactment is integrated (`RouteEligibility.acts`, `judgment.py:1133-1141`). `N` and `P` are bound
  reviewer agents if the fixture derives a reviewer obligation that can carry them, else two further registered
  humans, each independent of `H` (build-entry check 1).
- `vetoed(P)` holds and `N` stands adverse.

**Route 3, later position (unconditional).** `O`'s `REVIEW PASS` of `{transformation: x}` in frame `X`, admitted after
`N`'s `NO_PASS`: `relieved(N, P)` holds and `vetoed(P)` does not.

**What is observable on this harness (revision 2).** The carrier's `X` integrates in its own one request, with no
`REVIEW(X)` (as for a principal's candidate), so `N`'s, `P`'s and `O`'s reviews judge work already integrated.
Revision 0's "the integration lands" observable is gone: the test observes each record's admission and the
derivation's veto, relief and standing read from the ledger Admission wrote. That matches S1's expected value, which is
the route set, not an integration. Build-entry check 1 must first show that a `REVIEW` of an integrated
`{transformation: x}` is admitted there at all.

**Route 2.** On a second branch, `O`'s `PASS` with `supersedes: [N]` is admitted, and `N` no longer stands adverse.

**Route 4 closed.** On a `CHALLENGE` of `N`, `H`'s `ADJUDICATION UPHELD` is refused alone with `("AUTH_ACTOR",)`:
`H` is an author at the chain's root (`nonind`), and a human, so no role or class code arises. `O`'s upholding is
admitted as the control.

**Fallback.** If the carrier fixture cannot host the reviews (check 1), the case runs on `Lifted` with the agent
author, routes 2 and 3 as above, and route 4's closure only in step 12's subject-review analogue
(`test_phase_f_step12.py:550`). The test then records that A9-G4's route-4 closure stays unexecuted in the
transformation form. It is not claimed.

**Route 3, earlier position (conditional, R194).** `O`'s `PASS` is admitted before `N`'s `NO_PASS`, and still relieves
it under today's text (SD-185 "Unchanged").
- The test asserts this. It is named `..._conditional_on_sd120_r194` and excluded from §5's acceptance count.
- If the SD-120 batch extends SD-185 to transformation reviews, the expected value inverts and `relieved_on` changes
  with it.

**R197.** Moot, as the plan says; this case is its run.

#### L9d-R5 — group 5: S5 §8's whole request with `fail` and `tr` (A9-G20)

**Owner text.** `cases_s5_8_13.py:14-25`, the three cases over
`REQ = tr, pass, rep, fail, adv (, bad)`:
- `rejected_request_salvages_never_lost`: `{rep, fail, adv}`;
- `unclean_result_refuses_passing_judgments`: `{tr, rep, fail, adv}`;
- `clean_request_admits_all`: `{tr, pass, rep, fail, adv}`.

R9 and R34 apply.

**Owner.**
- `Admission.admit` with `Legality` (`admission/legality.py:157-161`, never-lost salvage);
- `request.never_lost` (`admission/request.py:214`);
- the unclean result's refusal of passing judgments (`CONFORMANCE_RESULT`).

**The harness.** The probe settled it (`l9d-probes/g5/probe_group5.py`).
- The fixture is `test_phase_f_step9d_iii.EvidenceClaims`: a `NATIVE` subject `code` with D4 evidence, a designated
  runner, and realizations admitted through the real Admission.
- Add an issue key (`RequestFixture.register_issue_key`) and a reviewer task issued for `ACCEPT(code)`.
- The request's records, each bound to that task:
  - `tr`: the task's `TASK_RESULT`, `CLEAN_SLOTS` or claims emptied;
  - `pass`: an `EVIDENCE_ASSESSMENT PASS` of a `GOOD` realization;
  - `fail`: an `EVIDENCE_ASSESSMENT FAIL` of a `BAD` realization, which `ROLE_TEMPLATES["REVIEWER"]` permits;
  - `rep`: a `FINDING` on `code`;
  - `adv`: a `REVIEW NO_PASS` of `code`'s triple;
  - `bad`: a `FINDING` carrying a secret.

**Probe output at `5bd71a21`.** It equals the model's three sets exactly:

| Case | Decision | Admitted | Refused |
|---|---|---|---|
| clean | `ACCEPT` | `{tr, pass, rep, fail, adv}` | — |
| unclean | `ACCEPT` | `{tr, rep, fail, adv}` | `pass` `CONFORMANCE_RESULT` |
| rejected | `REJECT` | `{rep, fail, adv}` | `bad` `SECRET_DETECTED` |

**The test asserts.** The three sets, `pass`'s exact code, and `bad`'s exact code.

**What it supersedes.** l3b's `GroupFive` left `fail` out, and step 12's `RejectedRequestSalvage` left `tr` out. Both
stay as they are.

#### L9d-R6 — PEM on the two kinds of scratch genesis (A9-G6, A9-G8, A9-G9)

**Owner text.** A10 §7 #1-#4, #6-#8, #10-#12, #15, #17-#23 (lines 255-280); C3 (the reader pinned).

**Which genesis pins the reader.**
- Every genesis `prepare_genesis` makes at the baseline pins it: `SYSTEM_ANALYZERS` (`admission/genesis.py:65`) is
  hashed into `ruleset.analyzers` (`:314-315`), and `pem.pinned` reads that (`derivation/pem.py:42-45`).
- So "a scratch genesis that pins the reader" means any of the plan-ledger harnesses. It does not mean a new genesis
  form.
- The difference that matters is whether the memory root is local.

**The two harnesses.**

| Harness | Declared repositories | Root's `repository` | Root | Owner routes | Cases it carries |
|---|---|---|---|---|---|
| **F** (foreign): `test_gate_lift_l3d.MemoryLedger`; `test_gate_lift_l7f.Principal` for principal and candidate flows; `test_gate_lift_l7e.Seventeen` for the publisher | none (`()`; the spec's genesis has no `repositories`) | l2a's `REPO` | foreign (`pem.py:150-155`) | all `EXTERNAL` | occasions, slots and HAS coverage, reader transitions, the uncertainty routes, #13, #18 and #21 |
| **L** (local): `test_gate_lift_l8i_integration.SignedCarrier` with `MEMORY = True` | `(REPO,)` (l8i:74-77) | l2a's `REPO` | local | can resolve against the ledger's admitted heads, given its ancestry | owner-bound candidates and stale bindings: #6, #7, #8's local control, #10, #11, #15's owner half, #19, #20, #22, #23, A10-R2 |

**#8 names the root it qualifies (A9-G9).** The test names both roots by git blob id.
- **`main`'s root `e389eea6`** is the frozen copy l2a already holds (`tests/ssds/data/pem-main-PROJECT-ENGINEERING-MEMORY.md`,
  asserted at `test_gate_lift_l2a.py:144-152`).
  - It is the accepted and base memory under this repository's PEM policy: `main` is the integrated publication line
    (AGENTS.md).
  - Its `repository` is this repository. It is local on L and foreign on F.
- **This branch's root `1561797`** (`PROJECT-ENGINEERING-MEMORY.md` at `5bd71a21`) names
  `hjin98/scientific-software-development-protocol`.
  - It is foreign under either declared list: "this repository's PEM today" in A10's wording, from before P1.
  - L9d adds its frozen copy, asserted by blob id as l2a does, and asserts every entry foreign and every owner route
    `EXTERNAL` on both harnesses.
- A9-G9's question is answered so: `e389eea6` is the root L9d qualifies, and `1561797` is qualified only as a foreign
  root.

**The Dispatcher and the interface.** Each case whose expected value names the brief or the display reads it from the
production path:
- `#1`, `#10`, `#11`: `schedule.brief_for` and `issue`, then `Session.open_task` reproducing the brief.
  `Renderer.brief` (`interface/render.py:1010`) is where `_memory_sections` (`:891-928`) is used.
- `#17`, `#21`: `Session.status` and `inspect` for the attention.

`held = admission.qualification(chain)` is the pattern the earlier tests use (`test_gate_lift_l8d.py:489-511`). The
probe `l9d-probes/pem/p4_redispatch.py` ran this path on l3d's `Seventeen`.

#### L9d-R7 — #13 needs a ledger whose memory checks are live (A9-G10)

**Owner text.** A10 #13: "removing every memory template leaves every non-memory admission decision unchanged".

**Finding.** The test that stands for #13, `test_gate_lift_l3d.py:332` `Unchanged`, cannot discriminate:
- it patches `legality.memory_refusals` and `conformance.MEMORY_LEVEL` away over l3b's `GroupFive` requests;
- but `GroupFive`'s ledger names no PEM root (`s.pem.facts` is `None`; probe `p5_groupfive.py`, rerun by the author);
- so the memory templates are inert on both sides of the comparison.

This adds to A9-G10's text point, which is L9a's.

**The rerun.** The same two patches, on the F and L harnesses with the reader both `READABLE` and `UNREADABLE`. For
every request, the test compares decision, reasons and refused codes, excluding records whose refusal is a memory
template's.

The request set is every request L9d's PEM slices submit:
- the item result;
- the reviewer's `REVIEW` `PASS` and `NO_PASS`;
- the human `PLAN_ACCEPTANCE`;
- the `LEGACY_ACCEPTANCE` publication;
- the principal's `AMEND` with `CLAIMS`;
- the integrating requests.

A request whose decision changes, where the change is not a memory template's refusal, fails #13.

#### L9d-R8 — #21 both variants with dependents' readiness (A9-G11)

**Owner text.** A10 #21, with each element asserted:
- the result is admitted;
- the passing judgment is refused;
- the attention is shown;
- a dependent item is not issuable and a dependent task is not ready;
- the next result citing an accepting decision is admitted and acts;
- after a rejection, the next citing result stays withheld until the reader reads.

**Owner.** `legality.py:409` (template 5 and route 2); `workflow.py:245`, `:252` and `:352`; `schedule.ready` and
`issuable`.

**The `PLAN_ACCEPTANCE` variant.** It is reachable on F through L7f's principal candidate.
- The principal's `AMEND` rewrites the Objective's and the item's prose, so the plan's authors are only the principal's
  session, and `agent:fresh-reviewer` is eligible.
- The probe `p3_planaccept_full.py`, rerun by the author, showed the reviewer's result admitted and its
  `PLAN_ACCEPTANCE` refused `CONFORMANCE_RESULT`.
- `PLAN_ACCEPT` waits on the human, `issuable("plan.work.item")` is `False`, and `items.all` is empty.
- After the human's `ACCEPT`, the cited acceptance is admitted and the item is `READY` and issuable.
- After `REJECT`, the cited acceptance is refused and waits for a `READABLE` reader.
- **The build must use the both-texts amendment.** An `AMEND` that only adds an item leaves `UNKNOWN` among the
  authors, so "no eligible judge" holds on both sides and the case cannot discriminate.

**The subject variant (finding).** `test_gate_lift_l3d.py:485` `SubjectAcceptance` cannot show "dependents not ready".
- Its `ACCEPT(records)` already waits "no eligible judge" at setUp, and no dependent reads it (probe `p7_subject.py`,
  rerun).
- The rerun needs a subject of known authorship, integrated by the implementer, with `acceptors` admitting agents
  (`workflow.py:1925-1926`). The `[domains.D4] acceptors` table must include `class:AGENT`.
- It also needs a dependent item whose plan `dependencies` names that subject's acceptance, so its readiness changes
  with `ACCEPT`.
- The control is the same ledger with the reader published first: the acceptance is admitted and the dependent becomes
  ready.

#### L9d-R9 — group 4 on the real publisher (A9-G15 to A9-G17, A9-G19; `NOT_SETTLED`; 8a75346 N2)

**Owner text.** SD-73 and R84. The model cases quoted below (`cases_gl_l6.py`, `cases_s3.py`) are run on `Lifted`, with:
- `fenced()` for the takeover, after `PAUSED`'s crash before the swap;
- `fenced(paused_fence=True)` for a paused fence publisher;
- `set_ref` or `Hooked.after_swap` for a foreign reset;
- `Hooked.before_swap` for an `OVERTAKEN` push.

Each case was probed by a delegated read-only agent, and the author reran three of them. Scripts are under
`l9d-probes/g4/`.

**`362af9f` N6, re-application.** `reapplication_is_a_new_enactment` (`cases_gl_l6.py:659-664`):
`("OBLIGATION_REENACTED", True, "INTEGRATES")`.

Steps:
1. The fence is `ACCEPT`ed and the route is `re-dispatch`.
2. A new task is issued and submits a result whose base is `F_k`.
3. `X'`'s review is admitted and the integration `ACCEPT`s, landing onto `F_k`.
4. The old enactment's request is refused with exactly `{OBLIGATION_REENACTED, OBLIGATION_PREDICATE_UNMET}`.
   `integration_frame` gives `engine.py:2316-2319`; `pending_codes` gives the second code under R98 and design N14,
   since `X` has ended.

**The `OVERTAKEN` form.** The same steps after a foreign push before the swap (`pub.before_swap`, as l7e:526 does).
- Its new candidate must branch from the held head (`candidate_on(self.head())`).
- The default `PlanLedger.candidate` branches from the product's checkout and deletes the foreign file, which gives
  `COORDINATE:conformance`. That is a fixture error, not the case.
- Probe, rerun: class `OVERTAKEN`, no fence, `re-dispatch`, and the new integration lands at the head.

**`61cd09b` N6, D1/D2 re-gating.** `cases_gl_l6.py:653-658`: `("r1", "k", {REVIEW(s, r1), ACCEPT, GATE})`.

The fixture is `Lifted` plus:
- an `AUTHOR` item of authority `D2` on `numerics`, as `test_runs.py:49-52` declares one;
- `[domains.D2] gates = ["d2-gate"]`;
- `FILES_X = {"numerics.md": ...}`, with the result's `o1_content` and `revision_assessments` slots.

Probe (`probe_b_d2.py`, rerun):
- the item integrates and is fenced (`n=6`, `k=7`);
- its `REJECT` keeps the fence and gives `COORDINATE:kept-fence`;
- `cur(numerics)` is the base revision;
- `REVIEW_REVISION`, `ACCEPT` and `GATE d2-gate` are derived, each with `params.run = [numerics, entry:<digest of k>]`.

Owed beyond the probe: admitting the earlier run's `ACCEPTANCE` and `GATE_DECISION` before `n`, and showing that
neither answers the new run's obligations. If either human record is refused at an unrelated step, that is a
build-entry stop.

**`730490d` N2, fence form.** `a_foreign_return_to_the_base_after_a_fence` (`cases_gl_l6.py:639-645`):
`(True, True, [("late","READY")], "OBLIGATION_NOT_DERIVED")`, kept and not kept.

Steps:
1. `fenced()`.
2. Optionally `decision_request(att, "REJECT")`.
3. `set_ref(B_n)`.
4. The first incarnation's `compare_and_swap(n, B_n, C_n)`.
5. A new incarnation admits a human request.

The test restricts to `n`'s late and fence attentions (`Reports(w).late_attention(n)`, `fence_attention(n)`), since the
workflow also derives unrelated `HUMAN_ATTENTION {waiting: ...}` obligations. The probe gave the expected tuple both
ways.

**`8a75346` N2, a crash after the compare-and-swap.** `cases_gl_l6.py:601-605`.
- **Before the restart:** `Lifted.classes()[n] == PENDING` (`derivation/publication.py:135-150`). Equivalently,
  `pending_effect(h)` names `n`, `B_n` and `C_n` (`engine.py:92`). Both read only the ledger.
- **After the restart:** `RECORD` or `ABSORB`, then `PUBLISHED` or `OVERTAKEN`, as l7e:558-582 asserts.

The test is a new method in L9d's module repeating l7e's flow with the three `PENDING` assertions. l7e is not edited.

**`NOT_SETTLED`'s full set.** R84 and `decision_codes`, `a_successor_admitted_and_its_response_lost`,
`fence_publisher_paused` (`cases_gl_l6.py:570-575`, `:611-616`, `:627-638`).

R78 limits the real path to one fence per refusal: each refused request's entry observes `F_k` and settles `n`. So the
namings go in one request at the takeover. Refusals are per record, so each is asserted on its own record:

| Record | Expected |
|---|---|
| `HUMAN_DECISION` on the fence attention | `NOT_SETTLED` |
| `HUMAN_DECISION` naming `id(X)` | `NOT_SETTLED` |
| `ACCEPTANCE` whose basis names `X`'s result record | a set containing `NOT_SETTLED` |
| `ACCEPTANCE` whose basis names `X`'s review record | a set containing `NOT_SETTLED` |
| a human `NO_PASS` `REVIEW`, which is never-lost | admitted (the exemption) |
| `GATE_DECISION` naming the enactment's record | `NOT_SETTLED` |
| `COORDINATION_DECISION` naming the enactment's record | `NOT_SETTLED` |

Notes on the table:
- **The two `ACCEPTANCE` rows.** The probe also met `AUTH_TARGET_NOT_CURRENT` and `STALE_BASIS`. The build gives each
  row a target that is current, so the set is `NOT_SETTLED` alone. Where it cannot, the test asserts the exact set
  with each extra code's owner cited.
- **The two decision rows.** Not probed. Their absence of a schema-valid naming form is a build-entry check.
- **After settlement.** See `decision_codes` below; the table's other rows are not re-asserted after settlement.
- **`fence_publisher_paused`.** `fenced(paused_fence=True)` runs, then a third incarnation's admission after the wait
  fences again (`k2`) and refuses the decision `NOT_SETTLED`. Both stale swaps return `False`, and `late(n)` is
  `False`.

**`decision_codes` (N4).** `cases_gl_l6.py:570-575`, model `decision_codes`, at an idle landed fence (`fenced()`, `F_k`
landed, no entry yet observing it), in this order:

| # | Record, through the real Admission | Expected | Owner text |
|---|---|---|---|
| 1 | a human's never-lost record naming the enactment (a `FINDING` on `X`'s records, or a `NO_PASS` `REVIEW`), on its own setUp while unsettled | `ADMIT` | F41; `legality.py:161` |
| 2 | `HUMAN_DECISION` `ACCEPT` on the fence attention, while unsettled | refused `NOT_SETTLED`; its entry observes `F_k` and settles `n` (R78) | R84 |
| 3 | after (2): `HUMAN_DECISION` `ACKNOWLEDGE` on the fence attention | `SCHEMA_UNSUPPORTED` | R82: outcomes other than `ACCEPT`/`REJECT` |
| 4 | after (2): `HUMAN_DECISION` on `n`'s late attention | `OBLIGATION_NOT_DERIVED` | no `late(n)` |
| 5 | after (2): `HUMAN_DECISION` `REJECT` on the fence attention | `ADMIT` | R81: the first that counts |
| 6 | after (5): `HUMAN_DECISION` `ACCEPT` on the fence attention | `OBLIGATION_NOT_DERIVED` | R81: answered, no longer derived |

Each is asserted as the exact code set of its record. On `/1` (the `Lifted` default); L8m's T11 already keeps these
codes on `/3`.

**`a_successor_admitted_and_its_response_lost` (N4).** `cases_gl_l6.py:611-616`: `("NOT_SETTLED", "NOT_SETTLED", 0,
"ADMIT")`, model `response_lost`. At the idle landed fence:
1. request `r1`, a `HUMAN_DECISION` on the fence attention: refused `NOT_SETTLED`, one entry appended;
2. `r1` resubmitted byte-identical: `admit` returns the recorded decision by request identity, `NOT_SETTLED`, with
   `appended` `False` and the ledger length unchanged (the 0);
3. a fresh request `r2` (a distinct `provenance.attempt`) with the same decision: `ADMIT`, since `r1`'s entry observed
   `F_k` (R78).

**The reading the test states.** On the real path the decision is validated at head `k2`, after `k2`'s own swap, in the
same `admit`. "The ref still shows `B_n`" holds as a ledger fact: no entry after `n` observes anything else at that
head. It is not a ref fact.

**`X'` (A9-G19).** The flow starts from `Branches.test_merge_with_no_declaring_record` (l7e:458).
1. The review is admitted.
2. `move_head()` runs, and `y` comes from `icommit_spec`'s merge branch.
3. `submit` runs under `PAUSED`.
4. A takeover's request carries `decision_request(y, "ACCEPT")`. It is refused `NOT_SETTLED`.
5. After settlement, the same decision is `OBLIGATION_NOT_DERIVED`.

This was probed. A record framed in `X'` (not `id(X')`) through the real path is the same mechanism L9b's
`SiblingRebaseFrames` covers at derivation. It is asserted here once, in the same request.

#### L9d-R10 — the kept-fence routes and the no-second-task trajectory (A9-G21, A9-G22)

**The kept-fence routes.** The harness is l8b's `FenceAndOrphanAtAdmission` (`test_gate_lift_l8b.py:343`).

| Case | Fixture change | Expected |
|---|---|---|
| `kept_fence_decline_then_budget` | `BLOCK = l8b.SPENDABLE` (budget 1), then `principal_decline` | `COORDINATE:budget-spent` with `("budget-spent", "r1", None)` (`cases_s3.py:121-126`) |
| `kept_fence_amend_elsewhere_integrated` | the principal's `AMEND` integrating elsewhere | `COORDINATE:kept-fence` with `after == d1`, the `AMEND`'s id (`:127-130`) |

**E15's P7 per fence.** A kept fence is declined and re-dispatched; a new task integrates and is fenced again; a second
`REJECT` keeps it. The test asserts:
- two fences, `[7, 14]` in the probe;
- `COORDINATE:kept-fence` again;
- a different decision id;
- a different `fence` key.

**The no-second-task trajectory.** Owner text: R86 (plan §4.8; "no second task while the AMEND's plan change is
pending"), and the L6 closeout ("Untested at their real owners ... the Dispatcher's no-second-task trajectory").

The flow is l7f's `Reapply` up to a `READY` reapply coordination. Then the principal's one-request `AMEND` integrates
under `PAUSED`, and a takeover fences it as `m`. `fence_coordination_state` (`reports.py:1417`) and `schedule.ready` and
`issuable` are read at four points:

| Point | State | Readiness | `ready` / `issuable` |
|---|---|---|---|
| before the `AMEND` | `(None, None)` | `READY` | yes / yes |
| `AMEND` integrated, publisher paused | `("answered", …)` | not derived | no |
| `m` fenced, undecided | `("pending", amend)` | `WAITING` "awaiting the plan change of AMEND …" | no |
| `m`'s fence kept | `(None, amend)` | `READY` | yes / yes |

"no" in the last column means the coordination's task is absent from `schedule.ready()`, so `issuable` has nothing to
pass (the probe printed `None` for it); the test asserts absence from `ready()` there, and membership of both at rows 1
and 4. The author reran the probe (`probe_g_nosecond.py`), which reproduced the table.

**Finding.** The `workflow.py:1558-1559` comment calls the pending branch "unreachable on ledgers Admission writes",
and this run reaches it on an Admission-written ledger. The comment is too broad. Its correction is L9a's (A9-G22's
note).

"Neither integrated nor refused" stays unreachable, one request by C8 and R119 (`reports.py:1330`). That is disclosed,
not tested.

The fence-`ACCEPT` variant on `m` should stay `pending` through `_fenced_change`'s re-application branch. It is
unprobed and owed as a fifth row.

#### L9d-R11 — memory at integration: #5's and #16's other halves, and L9b's carried N2 and N3 (A9-G7's remainder)

**#5 and #16 at the integrating admission (L9b §3, "Owed at L9d").** The harness is
`test_gate_lift_l9b.StaleMemoryAtIntegration`'s, or l7e's `Seventeen` for the memory ledger with the publisher.

| Case | Expected |
|---|---|
| a PEM publication changes a dispositioned entry after integration | nothing reopens (A10 #5) |
| an unrelated entry changes before integration | the integration is `ACCEPT` (#5, #16) |
| assessment-only change, records-only result | the HAS stales at the next evaluation; derivation shows it, with no integration |
| assessment-only change, candidate result | the HAS stales at the next evaluation; the integration reads `CONFORMANCE_INCOMPLETE` and `REVALIDATE(x)` follows, L9b's built route |

The assessment-only change touches the entry's evidence assessment, binding health, coverage or guidance, and no other
field.

**A10-R1's "every rebase, integration and absorption check".** Each is run through the real Admission:
- a rebase's revalidation;
- an integration;
- an integration after an absorption, using `move_head()`, then `submit`.

**L9b's N2: the mixed `INCOMPLETE` (hypothesis; revisions 1 and 2, N2 and NB2).**

*What the owners do, by reading.* Admission spares only the `OBLIGATION.has_fresh` hit (`engine._stale_memory`,
`:2367-2375`; `conformance_codes`, `:2378-2392`), so any other non-waiting `INCOMPLETE` hit is the candidate's own,
`CONFORMANCE_FAILED`, a merit. Derivation routes the whole result to `REVALIDATE(x)` whenever `has_restorable` holds
and any non-waiting `INCOMPLETE` exists (`derivation/items.py:460-464`).

*The second hit.* Template 4 (`_t_obligation_pem_unavailable_reason`, `conformance.py:1023-1033`), arising only after
admission: a result admitted while the reader was `UNREADABLE`, its slot a corroborated `PEM_UNAVAILABLE` (clean, route
1's uncertainty), and a HAS on another bound obligation; then a publication that both makes the reader `READABLE` and
changes a dispositioned entry. At the integrating evaluation both hits hold. Whether one result can carry both is
build-entry check 5.

*What the owners say, and what they leave open (revision 2, NB2).* N2 and its sibling stay **hypotheses with no exact
expected set** until build-entry check 5's probe runs. A build must not "repair" code against a value this draft has
not established. Three accepted readings meet here:
- **I1 and I3.** Template 4 is not among I1's result-intrinsic templates (`slots_filled`, `outcome_consistent`,
  `citations_support`; `SSDS-8.0-G2-INTEGRATION-DESIGN.md:177-187`), so it is state-dependent and "Waits, not ends"
  would leave `X` pending. But I1 lists no restoring route for it, and I3's re-attestation (`:309-319`) is defined for
  a stale result, not for this cause. A10-R1 (g) makes the evaluated state's reader state count. SD-152: a memory
  `INCOMPLETE` arising only after admission is no `DISCREPANCY`.
- **SD-227 (G2 register, the S-28 row, `SSDS-8.0-G2-SHADOW-D4-WORKPLAN.md:381`; binding since revision 187).** Template
  5 is re-read at integration. `REVIEW(X)` passed before the recovery, so it recorded the old uncertainty. After the
  recovery the current result states none (l3d `ReaderTransitions`, `test_gate_lift_l3d.py:620-632`: `uncertainty` is
  `None` once the reader reads), and template 5 refuses "a missing, extra or other member" (`legality.py:415-417`). So
  the review neither discharges `REVIEW(X)` nor stays current: the integration also carries
  `OBLIGATION_PREDICATE_UNMET`, and for an item's candidate `REVALIDATE(review)` is derived.
- **Route 2's accepted reading.** `memory_refusals` (`legality.py:420-423`) and the plan's L3 note (gate-lift plan
  :1508): on route 2 a recovery before any decision leaves `X` unpassable, "and its next iteration is a new `X`",
  from (g)'s "no permissive effect ... before the uncertainty is accepted".

*Why route 1 may differ, and why that is not settled here.* On route 2 the uncertainty is fixed at the result's
admission and only a human acceptance makes anything permissive, so a recovery cannot cure it. On route 1 the
uncertainty travels with the review (template 5), and SD-227 re-reads it in the evaluated state, so a re-review after
the recovery records the current state; a re-attestation of `x` can restate the memory slots, which are the result's,
not content. That supports `REVALIDATE(x)` then `REVALIDATE(review)` with `X` kept. But no owner text says route 1's
recovery restores the same `X` rather than ending it as route 2's does, so the choice between
- (i) `X` pending: the integration refused non-merit (`CONFORMANCE_INCOMPLETE` with SD-227's
  `OBLIGATION_PREDICATE_UNMET`), `REVALIDATE(x)` and then `REVALIDATE(review)` derived, the re-attested and re-reviewed
  `X` integrating; and
- (ii) route 2's analogue: `X` unpassable, the next iteration a new `X`, in which case a merit end at Admission
  (`CONFORMANCE_FAILED`) may be the correct code,

is a mechanism without a register row. If check 5 shows the case reachable, it goes to Stage S with both alternatives,
and the test records the observed codes on both owners as a diagnostic, asserting nothing about which is right. Only
once Stage S settles it does the test assert the exact set, and only then can a departure go to the repair pattern
(L9b's mutant M9 then becomes its discriminator).

*Template 4 alone after recovery* (no stale HAS) is the sibling, under the same three readings and the same rule: a
hypothesis, probed beside the mixed case. By reading the baseline gives `CONFORMANCE_FAILED` at Admission and "its own
route" with no `REVALIDATE(x)` in derivation (`items.py:461-465`, `has_restorable` false); with SD-227 the passing
review also stops matching. Which of (i) and (ii) holds is Stage S's, with the mixed case. The sibling goes to Stage
S whether or not the mixed case proves reachable, since it needs only the recovery, not both hits; a mixed case that
proves unreachable is disclosed at L10 (the recheck of `5a648af4`, R2-N2).

**L9b recheck's N3: a non-qualifying current review beside a drifted one (hypothesis).** `_review_revalidations`
(`workflow.py:1279-1304`) derives nothing when any passing, unsuperseded, unvetoed review of `X` is current (`:1299`),
even one that does not qualify.

The case:
1. A review `R1` is drifted: it does not record the current uncertainty (SD-225).
2. A review `R2` is current but not independent: a `REVIEW(X)` `PASS` bound under a non-`HARNESS` route, so
   `lineage_class` is `UNKNOWN` and `nonind` holds.
3. `REVIEW(X)` is answered and undischarged, and no `REVALIDATE(review)` is derived.
4. A fresh review would be refused `OBLIGATION_ANSWERED`: a strand.

The expected value is Manual §10.3's "no stranded obligation", with I4. The test asserts no strand: either
`REVALIDATE(R1)` is derived, or `REVIEW(X)` stays answerable.

If the strand shows, it is a D4 defect. The same rule held before SD-225 (I4's "context-stale" form), so the repair is
shared. It goes to the repair pattern, and the test is its discriminator.

#### L9d-R12 — R196's case (finding; Q1)

**Owner text.**
- R196: "where a plan exists, L8h's `NEWER_EXTERNAL` held-decision `AMEND` runs through L8n's carrier as an acceptance
  case. A no-plan human `AMEND` stays refused ... and is disclosed at L10".
- R178: only `AMEND`, `DECLINE` and `ESCALATE` answer the family. `AMEND` needs the same-request plan change. An
  authenticated human may answer.
- SD-189: the carrier serves "that human's own `AMEND` on a human-held coordination".

**What the code does.**
- `_newer_externals` takes `(holder, plan)` from `Reports.principal(None)` (`reports.py:355`). That is
  `(PRINCIPAL, standing)` with a standing plan and `(HUMAN, None)` without one (`:247-250`).
- `carrier_pair` accepts only an obligation with `holder == "HUMAN"` and `plan is not None` (`human_carrier.py:76-77`).

**Probed.**
- L8h's `_ExternalFixture` on `/3` gives `(HUMAN, None)`, with no standing plan (`l9d-probes/r196/probe_r196.py`).
- `_PrincipalFixture` gives `(PRINCIPAL, plan.work)` (`test_gate_lift_l8h.py:250`).

So "a held `NEWER_EXTERNAL` decision with a plan" does not exist:
- with a plan, a human's `AMEND` meets a principal-held decision, which the carrier does not serve;
- without a plan, the decision is the human's, and the carrier refuses it for having no plan.

**The no-plan half on `/3` (revision 1, B2).** `test_gate_lift_l8h.py:651` (`NoPlanAmend`) is not this evidence: it
runs on L8h's `/1` `_ExternalFixture`, where the carrier does not exist, and submits a bare `AMEND` with no carrier
result. The `/3` no-plan refusal l8n tests (`NoPlanHumanCarrier`, l8n:199-214) is on an S-1 realignment, not this
family. So L9d adds it on `NewerExternal3` (`test_gate_lift_l8m_admission.py:986`, signed `/3` fixture genesis).
Probed (`l9d-probes/r196/probe_r196_noplan.py`): a human's signed request carrying the `AMEND` of the decision and a
human-carrier `TASK_RESULT` submitting a candidate. The test computes the result's task with production's
`carrier_task` (`derivation/human_carrier.py:26`), so the pair is well formed (the recheck's trace confirmed the
probe's id equals it), and asserts that `carrier_pair` returns at the obligation guard (`holder == "HUMAN" and plan is
not None`, `:76-79`), not earlier:
- `carrier_pair(...)` is `None`;
- the decision is `REJECT` with request reasons exactly `("REF_TRANSFORMATION",)`, and the `AMEND` refused with
  exactly `("OBLIGATION_PLAN_CHANGE_MISSING",)`; nothing admitted; one refusal entry appended;
- the decision stays open (`updates(...)` unchanged).

Each code's owner: `REF_TRANSFORMATION` is the frame reference check for a result whose transformation no admitted
submission fixes, which a refused carrier pair leaves unfixed (the L8n detailing's baseline probe records the same
refusal for a pair the carrier does not take); `OBLIGATION_PLAN_CHANGE_MISSING` is C8 and R119's coupling, an `AMEND`
without its carried plan change (R178). The unbound human `TASK_RESULT` itself is the request's, not a separately
refused record, under R23 and SD-158 as SD-189 narrows them.

**What L9d tests now.**
- (a) With a plan: the same carrier request against the principal-held decision, on a `/3` composition joining l8h's
  `_PrincipalFixture` and l8n's `HumanCarrierFixture` (build-entry check 6).
  - Expected by the same reading: `carrier_pair` `None`, the request refused with nothing integrated and the decision
    open. The exact code set is fixed at check 6, each code with its owner cited as above; a code without a citable
    owner stops the case.
  - The human's `DECLINE` and `ESCALATE` are admitted, as R178 allows.
- (b) Without a plan, on `/3`: the probe's case above, as a test.

The positive case waits on Q1.

**Not a SERIOUS CHALLENGE.** SD-189 and R178 are consistent. What fails is the premise of the plan's reading R196.
R178's "complete human-AMEND evidence ... owed at L8n" has no positive instance in this family under SD-189's scope.

#### L9d-R13 — S-10's declared spelling with a scheme: the PEM owner's grammar (revisions 1 and 2; Q2)

**Owner text.**
- Manual §16.11 (a) (`orchestrator/docs/ssds-8.0-architecture.md:1080`) as amended by A11 §4.9: "A route **names this
  project** when its source is a declared identity"; the identities are exact locator strings and the list "holds
  every spelling". The same paragraph: "The reader is not schema authority: what it cannot read with certainty makes
  it `UNREADABLE`, never a guess".
- S-10 item 3 (`qualification/ssds80/GATE-LIFT-STAGE-S-S10-DRAFT.md:152-155`): the grammar
  `SOURCE@REVISION:path[#locator]`; a route names this project iff `SOURCE` is a declared identity, compared exactly;
  "One naming another source ... is external".
- The cases: `route_from_another_declared_spelling_names_this_project` (`cases_gl_pem.py:137-147`), `("RESOLVED",
  "EXTERNAL")`; `route_classes` (`:132-136`), another project's route `EXTERNAL`.

**Who fixes the colon (revision 2, NB1).** The PEM schema owner's mechanical grammar does.
- The generic schema text gives no `SOURCE` character class (`project-engineering-memory-schema.md:126`, `:196`), and
  says its validator "enforces the mechanically decidable parts of this owner" and "is not schema authority" (`:3`,
  `:202`).
- The repository's PEM validator, protocol source, holds the grammar: `ROUTE_RE` at
  `source/project_engineering_memory.py:52`, the same regex as SSDS's. `parse_evidence_route` (`:200-207`) rejects an
  `https://` source ("evidence route must be SOURCE@IMMUTABLE_ID:path[#stable-locator]"), and owner bindings go
  through it (`_validate_owner_binding`, `:321-324`).
- SSDS's reader copies that grammar deliberately: it reads the format "as the validator spells it", for the PEM
  schema owner to confirm (S-10 §O-3; `analyzers/pem.py:6-11`, `:337-338`). l2a pins it (`test_gate_lift_l2a.py:251`).
- So S-10's case abstracts over the owner's grammar (its model passes `SOURCE` as a bare string). Widening SSDS's
  reader alone would make it resolve routes the project's own validator rejects: the reader guessing where its schema
  owner has not decided, against §16.11 (a). That is not D4's to change, and revision 1's D4 repair is withdrawn.

**Probe, both directions** (`l9d-probes/probe_route_https_r1.py`, read-only; one alternative class tried in the probe
only, to show what a widening would change):

| Route | Baseline (validator's and reader's `ROUTE_RE`) | `SOURCE` as `[^@\s]+` |
|---|---|---|
| this repository's `https://` spelling, declared | `UNRESOLVED` (no parse) | parses; resolves against the heads |
| another project's `https://` route | `UNRESOLVED` (no parse) | `EXTERNAL` |
| `other/repo@abc:a.md` | `EXTERNAL` | `EXTERNAL` |
| this repository's scheme-less spelling | parses | parses |
| scp form `git@github.com:hjin98/x@abc:a.md` | misparses as source `git`, `EXTERNAL` | the same |
| `URL@abc` (no path), free text | `UNRESOLVED` | `UNRESOLVED` |

**Disposition: keep the baseline.**
- Both departures from S-10's literal values fail closed: an `UNRESOLVED` route is never owner-bound, and no
  publication PEM governance accepts (the validator runs there) can carry an `https://` route at all. Neither frozen
  root carries one.
- `route_from_another_declared_spelling_names_this_project`'s first element is reported unmatched, with the reason:
  the case abstracts over the PEM owner's mechanical route grammar (`source/project_engineering_memory.py:52`).
- `route_classes`' external element holds for every route in the grammar; another project's `https://` route reads
  `UNRESOLVED` for the same reason, reported beside it.
- L10 discloses both, and the scp-form residual: a declared locator containing `@` can never be a route's source
  under S-10's own `@` delimiter, and misparses as an undeclared source, `EXTERNAL`, never owner-bound.
- A widening is the PEM schema owner's change (the schema text, the validator and SSDS's `ROUTE_RE` together, through
  a protocol release), the stakeholder's to decide: Q2. It would also settle the scp-form case.

**What L9d tests (slice 5, through a real owner, N1).** On harness L (`SignedCarrier` with `MEMORY`), declare
`[REPO, URL]` by genesis `repositories` or an admitted `REPOSITORY_IDENTITY` (l8g `Identities`, :123-147; `declare`,
:374), and publish a root with an `AUTHORITY_BOUND` entry whose owner route names a committed owner file. The class is
read from the Admission-written ledger through the production consumers (the entry's binding state and candidate
standing in `brief_for`/`open_task`, and `Session.ask("memory", ...)`):
- the scheme-less second spelling resolves, the entry owner-bound (l2d covers it at derivation,
  `test_gate_lift_l2d.py:140-148`; this is the owner-level rerun);
- a case variant reads external;
- the owner route spelled with `URL` reads unresolved and the entry is not owner-bound: the baseline's value, asserted
  as such, the case's `RESOLVED` reported unmatched. If Q2 is answered for a widening, this element and its mutant
  invert with the PEM owner's release;
- another project's `https://` owner route reads unresolved, its entry never owner-bound (the fail-closed converse),
  likewise conditional on Q2.

#### L9d-R14 — S-4's owed tokens (L9a's index, possible finding 6)

**Owner text.**
- L8e's test table (gate-lift plan §4.10, L8e) sends to L8l: `offers`' existence `REF_TARGET`, and `{offer}`'s
  `REF_OUTCOME`.
- The L8l detailing: "Exact admitted identity is the minimum basis. Forbid ARCHIVE, MARK_GENERATED, QUARANTINE and
  DISPOSABLE on offers".
- `cases_a11_model.py`:
  - `naming_an_unknown_offer_refused` (`:113`): `REF_TARGET`;
  - `unknown_offer_cannot_be_classified` (`:99-100`): `REF_TARGET`;
  - `offer_dispositions_that_apply` (`:104-110`): the four forbidden outcomes give `REF_OUTCOME`, the five others
    `ADMIT`.
- `cases_gl_intake.py:194,205` give `BASIS_MINIMUM`'s two forms, read through the L8l detailing's identity minimum.

**Owner.** `engine.py:1217-1221` (`TASK_RESULT.offers`) and `offer_intake_code` (`:1925-1933`).

**The harness.** `test_gate_lift_l8l_admission.SignedOffer` (`/3`, `fixture_offers`).

**What L9d tests.**
- A result naming an unadmitted offer digest: `REF_TARGET`.
- A classification and a disposition of an unknown offer: `REF_TARGET`.
- A disposition whose frame is not `ADMITTED`: `REF_TARGET`.
- Each forbidden outcome: `REF_OUTCOME`. `QUARANTINE` is given paths, since without them it is `SCHEMA_RECORD` first
  (mapping M6).
- A disposition whose basis lacks `{mode: identity, target: {record: offer}}`, and one whose identity entry names
  another offer: `BASIS_MINIMUM`.
- One admitted control per outcome that applies.

**Not owned here.** L9a's index also lists S-4's veto combinations as untested (cases #14, #16-#19, #21-#23, #25:
`SPLIT`, `RETAIN`, `RECONCILE`, an agent's or a superseded `ABSORB` or `REJECT`). §4.11 does not give them to L9d.
They fit slice 2's fixture; the coordinating session may assign them there.

#### L9d-R15 — owned surface, slices and their order

**Owned surface.**
- The new test modules below, under `orchestrator/tests/ssds/`.
- One test-data file, `tests/ssds/data/pem-branch-1561797-PROJECT-ENGINEERING-MEMORY.md`, the frozen copy of
  `5bd71a21`'s root, asserted by blob id.
- Nothing else: no source, no existing test, no model, no register. The one exception is a repair L9d routes to
  L9b's pattern (L9d-R11's N3, or N2 once its expected value is settled), each its own step with its own record and
  check, outside every slice.

**The slices.** Each has its own module and only imports existing fixtures.

| Slice | Module | Cases | Harness |
|---|---|---|---|
| 1 Judgments | `test_gate_lift_l9d_judgments.py` | L9d-R2, R3, R4 | `Lifted` + policy tables; l8n `HumanCarrierFixture` on `/3` for R4 |
| 2 Requests | `test_gate_lift_l9d_requests.py` | L9d-R5, R12 (a) and (b), R14 | `EvidenceClaims` + issuer; l8m `NewerExternal3`, l8h and l8n on `/3`; `SignedOffer` |
| 3 Publisher | `test_gate_lift_l9d_publisher.py` | L9d-R9, R10 | `Lifted`, l8b `FenceAndOrphanAtAdmission`, l7f `Reapply` |
| 4 PEM, foreign root | `test_gate_lift_l9d_pem_foreign.py` | #1-#4, #9 (L9d-R16), #12, #13 (R7), #17 with interface and redispatch, #18, #21 (R8), A10-R1's reader transitions and redispatch, A10-R3 and C7 | F: l3d `MemoryLedger`, l7f `Principal`, l7e `Seventeen` |
| 5 PEM, local root | `test_gate_lift_l9d_pem_local.py` | #6, #7, #8 (both roots), #10, #11, #15, #19, #20, #22, #23, A10-R2; L9d-R13's route classes | L: l8i `SignedCarrier` with `MEMORY` |
| 6 Memory at integration | `test_gate_lift_l9d_memory_integration.py` | L9d-R11 | l9b `StaleMemoryAtIntegration`, l7e `Seventeen` |
| 7 Replay (#24) | `test_gate_lift_l9d_replay.py` | L9d-R17 | imports slices 4-6's ledger builders (not their test classes) |

**Parallel and sequential.**
- Slices 1-6 touch disjoint files: each writes only its own new module, slice 5 also the data file. So they can be
  built in parallel.
- **Slice 7's structure (N8).** Slices 4-6 put each scenario that builds a ledger in a builder: a mixin with no `test_`
  methods, or a module-level function taking a fresh fixture and returning it with its ledger written. Their own test
  classes use the builders; slice 7 imports only the builders, so no inherited `test_*` method reruns. Slice 7 runs
  after slices 4-6, and also after any repair that stops slice 6 (L9d-R11's N2 or N3): until such a repair lands,
  slice 7 replays the other ledgers and records the stopped scenario as not replayed.
- A slice that finds a defect stops at that case. The repair (L9b's pattern) is serialized on its source owner, and
  it is not merged into any slice:
  - L9d-R11 N2: only after its expected value is settled (by its owners or Stage S), on the side then shown to depart;
  - L9d-R11 N3: `derivation/workflow.py`.
- Item-level cases are excluded, below.

#### L9d-R16 — #9 read as an admitted `INCOMPLETE`

**Owner text.** A10 #9: "`PEM_UNAVAILABLE` is rejected while the reader is `READABLE`, accepted while `UNREADABLE`,
and appears as a required review item; an item owing no PEM slot proceeds while memory is unreadable".

**The reading.** §4.11 states it: "rejected while `READABLE`" is realized as an admitted `INCOMPLETE`. The result is
admitted with template 4's `pem_unavailable_reason` hit (`conformance.py:1023-1033`), as l3d's `ReaderTransitions`
(`test_gate_lift_l3d.py:620-632`) asserts. It is not a refusal of the result.

**What L9d adds.**
- **The passing judgment after that result.** `cases_gl_pem.py:407`'s `READABLE "passing": "REFUSE"` has never been
  asserted. A reviewer's passing judgment on such a result is refused by template 5 or the unclean result's refusal of
  passing judgments, with the code read.
- **The last clause.** An item owing no PEM slot proceeds while the reader is `UNREADABLE`: its result is admitted and
  integrates.

#### L9d-R17 — #24, whole-ledger replay with caches discarded (A9-G12)

**Owner text.** A10 #24: every mechanical case "at the real reader, derivation, conformance, Admission and interface
owners, with the derived index discarded and replay identical".

**What a cache is here.**
- There is no module-level derived-state cache.
- Instance caches: `cached_property`; `History.__dict__`'s `_pem_routes` (`pem.py:604`) and `_workflows_at`
  (`workflow.py:1835`); `_pem_bindings`; a method `lru_cache` (`assessment.py:109`).
- Content-keyed module caches: `content/lines.py:58`, `content/structure.py:51`.
- The derived index a caller can hold is `derive(..., checkpoint=)`. No production caller passes one.

So "discarded" means new `Admission`, `derive(read_chain(...))` and `Session` objects over the same ledger bytes. The
test also clears the two content-keyed caches with `cache_clear()`.

**What it asserts.** For each ledger slices 4-6 build:
- (a) at each recorded `ADMISSION` entry, a fresh `Admission.validate` of the stored request, at its prefix, equals the
  entry's recorded decision, reasons and refused codes. Its inputs are pinned (N6):
  - the prefix chain and entries read from the ledger repository, up to the entry's predecessor;
  - `observed` set to the entry's recorded observation (`Admission.validate`'s `observed`, `engine.py:1107`), never
    a live ref;
  - trees from the product repository and, for fence and integration commits, the ledger repository, which retains
    them (R95; `SignedOffer.trees`' fallback);
  - no publisher and no clock: `validate` is steps 1-3 of the decision, before any publication or wait.
  Whether `validate` reads anything else (a clock, a ref) is build-entry check 8. Entries whose recorded outcome
  depends on the publication step (`ABSORPTION` entries, fences, `PublicationWaiting`) are not revalidated by (a);
  they are replayed by derivation in (b), which reads only the ledger;
- (b) l2f's `everything(w)` is equal across a fresh derivation and a checkpoint-resumed one, together with
  `Session.status`, `inspect`, `open_task` and `ask("memory", ...)`.

The patterns exist: l2f `Replay` (`:300-346`) and l3d `Revalidation.test_identical_with_caches_discarded` (`:317-330`).
Slice 7 widens them from one request to whole ledgers.

## Build-entry checks

Each one is run before its slice's tests are fixed. A failed check stops the case and is reported. It is never
patched around.
1. L9d-R4: the `/3` human-carrier fixture admitting a `REVIEW` of the already-integrated `{transformation: x}` at
   all, then hosting `N`'s and `P`'s reviews of the human-authored `X`, and `O`'s and `H`'s records.
2. L9d-R8: the subject variant's fixture, with agent acceptors and a dependent item.
3. L9d-R9: the earlier run's `ACCEPTANCE` and `GATE_DECISION` admitted before `n`; and the `GATE_DECISION` and
   `COORDINATION_DECISION` naming forms for `NOT_SETTLED`.
4. L9d-R10: the fence-`ACCEPT` variant on `m`.
5. L9d-R11: one result carrying both a stale HAS and template 4's hit; the observed codes on both owners, recorded
   as a diagnostic for Stage S (no exact set asserted until it settles (i) or (ii)).
6. L9d-R12 (a): the `/3` composition with a standing plan and the external unit, and its exact code set.
7. L9d-R2: the agent adjudication's binding reaches the refused-alone path with exactly `("AUTH_ACTOR",)` (N7).
8. L9d-R17 (a): `Admission.validate` reads no input beyond the pinned ones.

## Tests owed

Each test cites its expected value's source in its docstring.

| # | Slice | What | Includes |
|---|---|---|---|
| T1 | 1 | chain class | an agent upholding on an agent chain admitted; a human upholding, then an agent counter-upholding refused `AUTH_ACTOR` alone with `nonind` `False`; `chain_needs_human` on both; `ADJUDICATE(c2)`'s judges human only |
| T2 | 1 | unknown lineage | the unattested owner agent: waiting, attention shown, its bound supersession refused; the control admitted with routes 2-4 |
| T3 | 1 | resolver, transformation form | on the human-authored `X`: route 3 at a later position relieves; route 2 supersession; route 4 closed to `H`, refused `AUTH_ACTOR` alone, `O`'s upholding admitted (or the recorded fallback); the earlier-position relief, labelled conditional on R194 |
| T4 | 2 | group 5 | the three S5 §8 sets with `tr` and `fail` in one request; `pass`'s and `bad`'s codes |
| T5 | 2 | R196 | the carrier task computed with production's `carrier_task`, and `carrier_pair` shown returning at the obligation guard; with a plan: the human carrier request refused with its exact set, nothing integrated, the decision open; `DECLINE` and `ESCALATE` admitted. Without a plan, on `NewerExternal3` (`/3`): `carrier_pair` `None`, `REJECT` with `("REF_TRANSFORMATION",)`, the `AMEND` `("OBLIGATION_PLAN_CHANGE_MISSING",)`, nothing admitted, the decision open |
| T6 | 5 | S-10 route classes, through harness L's brief and `Session.ask` | scheme-less second spelling resolves; case variant external; the declared `https://` owner route unresolved and not owner-bound, and another project's `https://` route unresolved, never owner-bound (the baseline's fail-closed values, conditional on Q2; the case's `RESOLVED` and `EXTERNAL` reported unmatched) |
| T7 | 2 | S-4 tokens | `REF_TARGET` ×3, `REF_OUTCOME` ×4, `BASIS_MINIMUM` ×2, admitted controls |
| T8 | 3 | re-application | fence and `OVERTAKEN` forms; the new integration onto `F_k` or the head; the old request's exact set |
| T9 | 3 | D1/D2 re-gating | the new run's `REVIEW(s, r1)`, `ACCEPT`, `GATE`; the earlier run's records answer nothing |
| T10 | 3 | late after fence | kept and not kept |
| T11 | 3 | crash after the swap | `PENDING` before each restart; the three outcomes after |
| T12 | 3 | `NOT_SETTLED` | each naming in one request; never-lost exemption; `decision_codes`' six elements; `a_successor_admitted_and_its_response_lost`'s four; `fence_publisher_paused`; `id(X')` and an `X'`-framed record |
| T13 | 3 | kept-fence routes | budget-spent; amend elsewhere `after == d1`; P7 per fence |
| T14 | 3 | no second task | the four-point table through `schedule.ready` and `issuable`; the fence-`ACCEPT` row |
| T15 | 4 | occasions and slots | #1 four occasions and none, brief through `brief_for` and `open_task`; #2; #3 against the recorded brief; #4 revert and partial revert through two integrations; a HAS whose `pem_basis.accepted_project_state` is `""` refused `SCHEMA_RECORD` at step 1: `cases_gl_pem.py:598-605`'s second element, `basis_identity_checks_overlay_and_project_state` (the model's `False`), read through R4 ("`pem_basis` identities are non-empty strings") and L1a's case (`test_gate_lift_l1a.py:184`, the empty `accepted_pem` form) |
| T16 | 4 | uncertainty routes | #9 (L9d-R16); #17 with `Session` display and redispatch through `schedule.issue`; #21 both variants (L9d-R8); A10-R1's both reader transitions, recovery, accept, reject and cause change; A10-R3: C7's citation with an uncited negative control |
| T17 | 4 | #12, #18, #13 | #12: `NOT_MATERIAL` derives nothing and `UPDATE_PROPOSED` derives a principal decision and writes nothing, through the principal; a `change_intent` of `migration` alone owes no `closeout_learning` (`plans.py:413`). #18: a `memory.terms` `AMEND` R2 and `bind`/`change_intent` R1 through L7f's path. #13's first clause: no admitted record's bytes, no brief from `brief_for`/`open_task` and no `Session.ask("memory", ...)` answer contains any entry's lesson text, only identities, kinds, states, paths and marks; its second clause over the live request set (L9d-R7) |
| T18 | 5 | bindings | #6 (an owner change, `EDITORIAL` equivalence, second change), #7 and #19 (unparseable interval, A→B→A), #20 (reverse impact over a binding no open task's brief carries; no standing plan, the decision the human's; a rejected `CHALLENGE` and a second owner change), #22 (late import and controls, `LEDGER_LOSS`), #23 and A10-R2 (two decisions with distinct keys, the second while stale; rejected `CHALLENGE` and delayed reconciliation leave it stale) |
| T19 | 5 | candidates and roots | #8 both roots by blob id; #10 cap and truncation count; #11 retired base entry in the frame; #15 later acceptance transition and candidate-only owner bytes review-required |
| T20 | 6 | memory at integration | #5's and #16's other halves; A10-R1's rebase, integration and absorption checks; N3; N2 and its sibling as diagnostics only, until Stage S settles their route |
| T21 | 7 | replay | L9d-R17 (a) and (b) over every slice 4-6 ledger |

**Mutants.** Each must be killed by the named test:

| Mutant | Killed by |
|---|---|
| `_adjudication_eligible` without the class term | T1 |
| `RouteEligibility.independent` ignoring `unattested_agents` | T2 |
| `relieved_on` with SD-185's order applied to transformation reviews | T3's conditional test only, and labelled so |
| `never_lost` excluding `EVIDENCE_ASSESSMENT` | T4 |
| `integration_frame` without `OBLIGATION_REENACTED` | T8 |
| `admitted_run` keyed on bytes | T9 |
| `unsettled_fences` without `X'` | T12 |
| `_fenced_change` returning `None` while a fence is undecided | T14 |
| `_memory_sections` dropping the owner text | T15 |
| a non-memory template made to read the memory facts | T17's #13 |
| `_stale_memory` restricted further | T20's #16 element |
| `ROUTE_RE` widened in the reader alone (a guess past the PEM owner) | T6's `https://` elements, while Q2 keeps the baseline |
| a cached `History` reused across replay | T21 |

**Regression.**
- The SSDS suite, file by file.
- The protocol suite from the clone root (435 OK, 3 skipped at the baseline).
- `run_models.py --seeds`.

## Waiting on L9c (item-level cases, excluded)

- Template 5 on type-3 targets (`ITEM`, `JOINT_INVARIANT`, `HIGH_CONSEQUENCE`): #9's and #17's item-level forms. Each
  is refused by `gated` until L9c (`engine.py:2003`), and template 5 there until S-28.
- Any objection, route or chain-class case whose adverse or root judgment is a type-3 `REVIEW`. That includes S1's
  `author_owner_{item_level,joint_invariant,high_consequence}_review` analogues, not in L9d's row.
- A10-R1's re-dispatch where the revalidated review is an item-level one.

## Waiting on other owners

- **"Full Admission continuations" (A9-G23)** has no definition. Its definition is L9a's, which revision 181 lists as
  still owed. The likely reading covers three continuations, which T8, T13 and T14 run:
  - a fence decision, then a re-dispatch, then a new integration;
  - a `DECLINE` or `AMEND` of a kept fence, then its route;
  - an `AMEND`, then a fence, then readiness.
  If L9a's definition names more, L9d adds them.
- **The rerun through `serve`'s submitter** is L9e's (A9-G24, I6). Until then, L9d's explicit compositions are the real
  owner (§4.11).
- **R193's suspension trigger** is L9e's.

## Questions for the stakeholder

| Question | Recommended answer | Alternative and its consequence |
|---|---|---|
| **Q1 (L9d-R12): R196's positive human `AMEND` of a `NEWER_EXTERNAL` decision has no instance.** SD-189's carrier serves only a human-held coordination bound to a plan. This family is principal-held when a plan stands and plan-less when it does not. | **(a)** Record R196's positive case as empty under SD-189's scope. L9d tests the refusal with a plan, and the no-plan refusal on `/3` (`NewerExternal3`). L10 discloses that a human answers this family only with `DECLINE` or `ESCALATE`, and that `AMEND` comes from the principal. R196's text is corrected in the plan by its author. Cost: none in code; R178's "complete human-AMEND evidence" is closed as vacuous for this family. | **(b)** Widen the carrier to a human's `AMEND` of a principal-held decision. This changes SD-189's scope (a new decision). It needs a Stage S item or register row, its own detailing and both families' checks, and it reopens L8n's pairing and replay. |
| **Q2 (L9d-R13): may a route's `SOURCE` contain `:`, so that a declared `https://` spelling can be a route's source?** The PEM owner's mechanical grammar (`source/project_engineering_memory.py:52`, copied by SSDS's reader) says no; Manual §16.11 (a), A11 §4.9 and S-10's case read "every spelling" as yes. Both readings fail closed today, and no accepted publication can carry such a route. | **(a) Keep the baseline.** S-10's `RESOLVED` element and the converse `EXTERNAL` are reported unmatched, with the PEM owner's grammar as the reason; T6 asserts the fail-closed `UNRESOLVED`; L10 discloses both and the scp-form residual. Cost: a declared `https://` spelling can be a root's `repository` but never an owner route's source; nothing changes in code. | **(b) Widen through the PEM schema owner:** the schema text, its validator and SSDS's `ROUTE_RE` together, through a protocol release (for example `SOURCE` as `[^@\s]+`, which the probe shows parses both cases and leaves every baseline parse unchanged), and decide the scp form's `@` there too. Cost: a protocol release and its own review; T6's two `https://` elements invert. |

R194 needs no new question: it is the SD-120 batch's already, and L9d-R4 labels the dependent test.

## Revision 1: repairs after the same-family check of `7e2c3403`

The check (`scratch-l9-2026-11-20/l9d/check-7e2c3403.md`, Claude, independent of the drafter) was NO-PASS on B1 and
B2, with notes N1-N9 and no SERIOUS CHALLENGE. The draft was first rebased onto `e54d7aa4` (G2 workplan revision 10
accepted, plan revision 187), which changed only the header's revision-10 paragraph: SD-227 now binds.

| Finding | Disposition |
|---|---|
| **B1** Q2 put the `:` exclusion on the generic PEM schema, called the case unrealizable, and missed the converse | Repaired. L9d-R13 rewritten: the exclusion is D4's `ROUTE_RE`; Manual §16.11 (a), A11 §4.9 and S-10 item 3 fix the behaviour; the probe now runs both directions and shows a narrower class realizes the case and makes another project's `https://` route `EXTERNAL`. Routed to L9b's repair pattern on `analyzers/pem.py`, with negative tests and l2a:251 restated; Q2 withdrawn. The scp-form residual is a disclosure. |
| **B2** R196's no-plan half cited a `/1` test | Repaired. L9d-R12 and T5: the `/3` no-plan carrier refusal for this family on `NewerExternal3`, probed: `carrier_pair` `None`, `REJECT` with `("REF_TRANSFORMATION",)`, the `AMEND` `("OBLIGATION_PLAN_CHANGE_MISSING",)`, the decision open. Q1's conclusion stands. |
| **N1** T6 called `resolve_route` directly | Repaired. T6 moves to slice 5 and reads the class through harness L's brief and `Session.ask`. |
| **N2** L9b's N2 had no concrete expected value, and its owner was pre-assigned | Repaired. L9d-R11 fixes the route for a template-4 hit after recovery first (A10-R1 (g); I1's state-dependent templates; I3's re-attestation; SD-152), then states the expected value: exactly `{CONFORMANCE_INCOMPLETE}`, `X` pending, `REVALIDATE(x)`, and the re-attestation integrating. The departing side is left to the probe; a gap in accepted text goes to Stage S. The template-4-alone sibling is added. |
| **N3** R4 mapped the model's human author to an agent | Repaired. L9d-R4 runs on L8n's `/3` human carrier, so `X`'s author is the human `H` and the transformation-review form is kept; the fallback no longer claims route 4's closure in that form. |
| **N4** `NOT_SETTLED`'s cases not itemized | Repaired. L9d-R9 tables `decision_codes`' six elements and `a_successor_admitted_and_its_response_lost`'s four. |
| **N5** four coverage omissions | Repaired. T17 gains #12's `migration` clause and #13's no-lesson-text clause through Admission and the interface; T18 names #20; T15 takes `basis_identity_checks_overlay_and_project_state`'s empty `accepted_project_state`. |
| **N6** replay inputs | Repaired. L9d-R17 (a) pins the prefix, `observed`, trees and the absence of a publisher and clock; publication-dependent entries go to (b); build-entry check 8. |
| **N7** R2's policy table and binding | Repaired. L9d-R2 states the `[domains.D4]` table and adds build-entry check 7. |
| **N8** slice 7's structure | Repaired. L9d-R15: builders or mixins without `test_` methods; slice 7 also waits on slice 6's repairs. |
| **N9** citations | Repaired: `human_carrier.py:76-77`; `admit_lifecycle` at `engine.py:928`; R12 (a)'s exact code set is fixed at check 6 with owners cited; T14's "no" means absent from `ready()`. |

## Revision 2: repairs after the bounded recheck of `10f581b4`

The recheck (`scratch-l9-2026-11-20/l9d/recheck-10f581b4.md`, the same checker) was NO-PASS on NB1 and NB2, with no
SERIOUS CHALLENGE; B2 and N1-N9 closed except the notes below.

| Finding | Disposition |
|---|---|
| **NB1** revision 1 routed the `:` exclusion to a D4 repair, but the repository's PEM validator holds the same `ROUTE_RE` (`source/project_engineering_memory.py:52`, rejecting `https://` sources at `:200-207`, `:321-324`), SSDS's reader copies it deliberately (S-10 §O-3; `analyzers/pem.py:6-11`), and Manual §16.11 (a) makes the reader "not schema authority" | Repaired. L9d-R13 keeps the baseline; S-10's `RESOLVED` element and the converse `EXTERNAL` are reported unmatched with the PEM owner's grammar as the reason; T6 asserts the fail-closed `UNRESOLVED` both ways, conditional on Q2; L10 discloses both and the scp-form residual. Q2 is reframed for the stakeholder: a widening is the PEM schema owner's change (schema text, validator and `ROUTE_RE` together, through a protocol release). The D4 repair step and slice 5's dependency on it are withdrawn. |
| **NB2** N2's exact set left out SD-227's integration re-read and the accepted route-2 reading | Repaired. L9d-R11 keeps N2 and its sibling as hypotheses with no exact set. It states the three readings that meet (I1/I3; SD-227, which adds `OBLIGATION_PREDICATE_UNMET` and `REVALIDATE(review)`; route 2's "next iteration is a new `X`"), why route 1 may differ, and the two alternatives (i) and (ii). If check 5 shows the case reachable, it goes to Stage S with both; the test records codes as a diagnostic and asserts nothing until then, so no build can repair code against it. |
| Note: T5's task | T5 computes the carrier task with production's `carrier_task` and asserts that `carrier_pair` returns at the obligation guard. |
| Note: T6 and its mutant | Follow NB1: conditional on Q2; the mutant is a reader-only widening. |
| Note: N3's observable | L9d-R4 says the carrier's reviews judge already-integrated work, so no integration is observable; build-entry check 1 first confirms such a `REVIEW` is admitted. |
| Note: T15's citation | Cites R4's "`pem_basis` identities are non-empty strings" and L1a's case (`test_gate_lift_l1a.py:184`) instead of code. |
| Note: Q1's recommended answer | Now says the no-plan refusal is tested on `/3`. |

## Evidence state, memory and scientific checks

**Basis.**
- The readings rest on reading the baseline's production owners and the cited owner texts.
- They also rest on read-only probes on scratch fixtures, under
  `/tmp/claude-1000/-home-samjin-agent-skills-scientific-software-development-system/b40e5782-cd76-4a02-a1d4-96922b498644/scratchpad/l9d-probes/`.
  That scratchpad may be cleared; the outputs are summarized in the readings above.
- **Probes the author wrote and ran:** `probe_route_https.py`, `g5/probe_group5.py`, `r196/probe_r196.py`; in
  revision 1, `probe_route_https_r1.py` and `r196/probe_r196_noplan.py`. Revision 2 ran no new probe.
- **Probes the delegated agents wrote and the author reran:** `g4/probe_a_reapply.py`, `probe_b_d2.py`,
  `probe_g_nosecond.py`; `pem/p1_foreign.py`, `p3_planaccept_full.py`, `p4_redispatch.py`, `p5_groupfive.py`,
  `p7_subject.py`.
- **The delegated agents' remaining probes**, reported by them and not rerun: `g4/probe_cde.py`, `probe_e_merge.py`,
  `probe_f_kept.py`, `probe_f_p7.py`; `pem/p2_planaccept.py`, `p6_owed.py`.
- These observe the baseline only. No source or test was changed, and no live ledger was touched.

**Project memory.** Kept cold. This is a detailing of already-accepted reruns, not a rework, recurrence, migration or
memory-bound workplan.
- The repository's PEM is the subject of #8's cases, as data: its roots are named by blob id.
- It is not a source of lessons for this decision.

**Scientific checks.**
- Findings: Q1; Q2 (L9d-R13, the PEM owner's route grammar); the non-discriminating #13 and #21 subject tests; the `workflow.py` comment; N2 and N3 as
  hypotheses. None is scientific.
- Realized results: none produced, reviewed or prepared as gate evidence. The probes' outputs are feasibility
  observations, not acceptance evidence.
- Variants: none selected.

**Stop conditions.**
- A build-entry check that fails.
- A rerun showing a production owner departing from accepted text: route it to the repair pattern.
- Any case needing a real ledger, a publisher in the composition root, or a new system ID: stop and route.
