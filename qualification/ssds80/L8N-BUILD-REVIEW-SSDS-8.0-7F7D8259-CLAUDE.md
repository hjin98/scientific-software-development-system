# L8n cross-family build review: human-held coordination AMEND carrier at `7f7d8259`

SSDP 7.2.1. Gate-lift plan revision 162, §4.10 L8n and C38. The governing decisions are SD-189, SD-201 to SD-204 (register item 126), SD-133(b), SD-156 and SD-158. The authority is the L8n detailing draft at `7f7d8259` and the Manual (blob `38f75696`).

The GPT family (Codex) authored the work. The reviewer is Claude (Opus 5.5): a lead plus two Claude subagents, area A (pairing) and area B (consumers). The review ran on 2026-11-15 from fresh clones of local `codex/l8-next` at `7f7d82597079c2c9366d88fbf7e73ee847daa6ce`.

This record is AI-asserted review evidence. It is not stakeholder acceptance, it does not qualify G2, and it does not freeze the L8n detailing.

## Verdict: PASS (bounded, fixture-level)

- **SERIOUS CHALLENGE:** none.
- **D4 blockers:** none.
- **Before freeze:** the author should close or justify three material non-blocking findings (F1–F3).
- **For the stakeholder:** one reading (Q1).

## Scope

- **Detailing and build** since baseline `1878aa9b`:
  - commits `50927c8b`, `9735e4c4`, `cc5edb7a`, `49ef69ca`, `148e7d09`, `2dfde10d`, `00109f28`, `d4d05149`, `11a9f36f`, `6ec44a22`, `52b6f80c`, `86b5bad1`, `1c5d7a8e` and `28dc4cb4`;
  - the code in `derivation/human_carrier.py`, Admission's carrier lane (`engine.py` around lines 1300–1410), `authenticate.py`, `legality.py`, `conformance.py`, `reports.py` and `extension.py`;
  - the three L8n test modules and the shared activation tests.
- **Why this review:** the last independent look was the detailing recheck at `cc5edb7a` ("close, but don't freeze"). The L8k cross-family recheck at `2036dbf3` did not cover the L8n writer. My L8l review of `15ec4f3c` left out the human AMEND paths.

## Detailing recheck closure (lead)

The current draft closes every blocker the `cc5edb7a` recheck left open:
1. The namespace is the reserved `human-carrier:sha256:` prefix. It applies only under `ssds-rules/3`, chosen at signed fixture genesis. On /1 and /2 the historical grammar and the R23 refusal are kept.
2. Voluntary memory members are refused on this carrier, and the carrier supplies COORDINATE's claims slot.
3. `AUTH_PROTECTED` stays agent-only.
4. A non-COMPLETE result rejects the coupled request with `CONFORMANCE_RESULT`.
5. The pretrial pairing goes through the trial extension (`extension.py:69`).
6. The pre-build evidence gaps are superseded by the signed fixture controls.

The recheck's stakeholder question, who holds recovery, is settled by SD-204.

## Evidence

**Executed by the lead:**
- the three L8n modules: 15 OK;
- area A's probes: 73 OK (`area-a-lead-rerun.log`);
- area B's probes: 25 OK (`area-b-lead-rerun.log`).

All ran in a separate clone of `7f7d8259`.

**Area A (pairing, identity, authentication, replay): PASS.** Signed probes P01–P24 ran through the real Admission and Publisher plus cold replay. B16 ran on a `1878aa9b` worktree as the baseline control. Report: `AREA-A-PAIRING.md`.
- **Plan acceptance.** The plan-acceptance check requires a current ACCEPTED acceptance of this plan's current Objective revision. A superseded or revoked acceptance fails it.
- **Write scope.** R118 write scope is enforced by `integration_codes` and Conformance (P18 gives `AUTH_WRITE_SCOPE`) and by C8.
- **Decision.** A non-held or already-answered decision is refused (P03).
- **Signer.** Signer, actor, AMEND actor and result actor are equal (P11, P20).
- **Stale base.** A stale signed base is refused `REF_BASE`, and never-lost reports are salvaged (P12).
- **Task identity.** Each of these is refused with nothing enacted (P04–P10):
  - an existing agent task id;
  - a stale predecessor digest;
  - reuse of a carrier task;
  - a different decision;
  - a mismatched candidate;
  - two carriers, two AMENDs, two results or two candidates.
- **Outside /3.** On /1 and /2 the codes match baseline exactly (B16). On /3, a records-only unbound human result is still refused `SCHEMA_UNSUPPORTED` (P23).
- **Replay agreement.** Cold replay reproduces the Admission pair for the positive case, the Y≠X rebase and two sequential carriers (P01, P02, P24).
- **Mutated committed pairs.** A retargeted AMEND, a wrong admitted commit, an extra AMEND, a REJECT entry, a records-only entry and a half pair all replay as no carrier (P13). Two self-consistent mutations, an unregistered actor and a PARTIAL result inside an ACCEPT, do replay as carriers. That is the draft's declared authentication boundary, which rests on the host's committed admission.
- **Trial isolation.** `trial_human_carrier` exists only on trial histories (P14).
- **Recursion.** There is no recursion cycle; non-carrier positions exit early (P15).

**Area B (consumers, bullet 3 rules, SD-203, SD-204, S-1 wait): PASS.** Thirteen probes and eight mutants; every mutant was caught except one that is redundant with a second guard. Report: `AREA-B-CONSUMERS.md`.
- **Earlier findings.** The `50927c8b` check's eleven places are fixed or covered, except `items._settled` (F1).
- **Bullet 3 rules,** each exercised by a probe:
  - R118 scope (`AUTH_WRITE_SCOPE`);
  - C34's removed Objective (`SCHEMA_UNSUPPORTED`);
  - a missing claims slot (`CONFORMANCE_RESULT`, AMEND unanswered);
  - report salvage.
- **SD-203.** The test discriminates (mutant M2).
- **SD-204.** Each of these is reproduced:
  - an approval signed before the fence is refused `REF_BASE`;
  - a fence ACCEPT does not answer a later late event, and a fresh late ACCEPT counts;
  - a fence decision cannot be superseded;
  - a compromised approver key takes the approval out of force;
  - reapplication scope stays within the historical plan.
- **S-1 realignment wait.** It sees the restoring item on the paired final enactment, unfenced and on a rebased Y≠X (mutant M1 caught).

## For the stakeholder

**Q1. A second human carrier in one S-1 chain waits for the plan to be re-accepted.**
- **What the code does.** `carrier_pair` requires a current ACCEPTED plan acceptance naming the plan's current Objective revision (`human_carrier.py:83-84`). Any plan change lapses that acceptance. After one human AMEND, the next human-held decision in the same chain therefore cannot be carried until an independent PLAN_ACCEPT stands.
- **Reproduced.** In P24 the second carrier is REJECT, and counting the lapsed acceptance makes the same request ACCEPT.
- **Comparison.** The agent principal route (R118) and SD-189 state no such requirement. The draft's "verify that exact accepted plan's current Objective" supports both readings.
- **Safety.** It fails closed, and it strands nothing: the human can wait for re-acceptance, and no adverse-plan coordination is human-held with a plan, so R136 cannot deadlock.
- **Answered 2026-11-15:** "Keep it fail-closed". This is to be recorded as SD-209 (item 131) by the repair.
- **Recommendation (adopted).** Keep the fail-closed reading for the fixture, state it in the draft, and revisit it at L9 if real chains need consecutive human AMENDs. The alternative is to align with the agent route: check C34's surviving Objective and R118 scope at the held state without a standing acceptance.

## Material non-blocking findings (author-closable before freeze)

**F1. Item settling still joins on `binding.task`.**
- `items._settled` (`items.py:1251-1264`) joins an AMEND to its result by `binding.task`. For the carrier that is `None == None`.
- It is correct today only because a carrier entry has exactly one TASK_RESULT (`human_carrier.py:49-52`).
- The draft names item settling as a consumer that must use the pairing or be shown agent-only. No test covers a human-held item-chain carrier.
- **Fix:** route it through `admitted_carrier`, or record the justification and add coverage. Reasoned only.

**F2. Reports does not read the trial pairing.**
- The Reports joins (`reports.py:1153,1241,1316`) call `admitted_carrier`, not `carrier_for_record`.
- In R121's records-only pretrial, the realignment wait therefore reads the change as absent; the agent path reads "awaiting-amendment" (P19).
- The final trial agrees with replay, and no observed Admission decision depends on the pretrial reading.
- **Fix:** route Reports through `carrier_for_record`, so that the draft's "the trial receives the same verified pairing" holds literally, or state that the pretrial reading is not consumed.

**F3. Tests the draft owes are missing.**
- Absent from the suite:
  - wrong signer;
  - an answered or non-held decision;
  - a task alias;
  - duplicate or mismatched candidate and decision;
  - an unbound non-human route;
  - a fuller mutated committed pair;
  - sequential carriers;
  - the S-1 restoration wait;
  - R118 scope, C34, the claims slot and salvage;
  - fence versus late approval, a stale fence approval and a compromised approver.
- The reviewer probes pass for all of these and can be ported.
- Still not probed by anyone:
  - a retained prior request;
  - `LEDGER_LOSS` conditions;
  - a plan replaced between fence and reapplication;
  - a real human-held item-chain carrier.

## Minor findings

- **N1.** `items.py:131-134` still says "a human's answer carries no TASK_RESULT". That is stale under L8n.
- **N2.** R136's carrier branch (`legality.py:272-275`) is unreachable, because plan-acceptance rejection coordinations with a plan are principal-held. Disclose this rather than claim it is tested.
- **N3.** `admitted_carrier` is uncached. Each call repeats the pairing and `icommit_spec`'s merge.
- **N4.** A PROVISIONAL plan acceptance passes `carrier_pair` without the provisional-scope test that `covered()` applies.
- **N5.** `admitted_carrier` recomputes the final-Y formula rather than calling `frames.integration_target`. It is equivalent today.
- **N6.** A carrier refusal surfaces only `REF_TRANSFORMATION`, so the human is not told why.
- **N7.** While a fenced AMEND is undecided, the next held decision becomes READY alongside the open fence attention. Agent AMENDs behave identically, so this predates L8n.
- **N8.** One admission was observed fenced twice (`{11: (12, 13)}`). The first fence is taken as the event.
- **N9, for the L8l owner, reasoned only.** In the SD-203 control the same human submits the offer, absorbs it and signs the AMEND. That is consistent with "separately admitted clearance" for unknown authors, where a human satisfies §5.10. Whether the AMEND's own signer may clear is not stated.

## Not examined

- the full SSDS and Core suites at `7f7d8259` for L8n specifically, since the SD-208 run on the same tree passed 3,401 and 395;
- a retained prior request, loss boundaries and a plan replaced before recovery;
- a real human-held item-chain carrier;
- ruleset adoption into /3 (reasoned only);
- Conformance's memory-state choice;
- the offer/S-4 composition beyond the one control;
- performance at scale.

## Scientific-check answers

- **Material findings:** Q1, F1–F3 and N1–N9 above, including the subagents' findings. There is no blocker.
- **Realized results:** none. This was fixture-only software review, not gate evidence. The null envelope is the scope above, with the "Not examined" list unexamined.
- **Variants:** no scientific analysis, pipeline, model or parameter variants.
  - **Probes and mutants:** area A ran 24 probes plus a baseline control. Area B ran 13 probes and 8 mutants.
  - **Iterations after seeing results:** probe staging fixes. Area A gave AMENDs unique ids and corrected two expected codes after the baseline control. Area B restaged three probes and reframed two.
  - No held-out data. All of this was done in this session, by the lead and two subagents.
