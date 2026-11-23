# Gate producer survey and proposed detailing — completed

**SC-7BI-BUILD-GATE-1 remains unresolved; no producer or gate acceptance is claimed.**
The authorized documentation survey is complete. Recommend a separately accepted **7b-0 ordinary-gate
producer prerequisite**, preserving 7b-i's actual signed-Admission acceptance. The existing Manual and register
define the semantic operation, but the new part needs a stakeholder scope/dependency decision and reviewed
detailing before implementation. Core-source, policy-default and compatibility closure is still required.

Governing SSDP: **7.2.1**. Asserter: Codex, GPT-family AI designer, requested as `gpt-6-astra`; the runtime
does not expose independent attestation of that exact model. This is the author's proposal, not independent
Review. No subagents or model calls were launched. The expected Claude cross-family check has not run here.

## Delivery identities

| Item | Identity |
|---|---|
| Isolated clone / branch | `/tmp/codex-gate`, `codex/gate-producer` |
| Base | `514344de541f4ae499157b6aae2ed64b8bf92110` — prescribed `claude/7b-detailing`, plan revision 208 |
| Commit | `741deb0ef526d4f96ffd7f976741f7a28d0b1c48` |
| Only tracked change | `workplans/active/SSDS-8.0-G2-GATE-PRODUCER-PROPOSAL-DRAFT.md`, new file, 400 lines |
| Proposal Git blob | `8966913194c823f1b4ffc065a4bf167b6e6a04f8` |
| Proposal SHA-256 | `0a10b0b45712c5b806a2de3e6702c648b9817580c6b523a53ef390291fbbbb3f` |
| Bundle | [codex-gate-producer.bundle](codex-gate-producer.bundle) |
| Bundle SHA-256 | `19e2388871f572ab0ac6f1dafc9cceca0bfeca11f81b92d95437474ac5317b5a` |
| Bundle prerequisite | Exact base above; contains `refs/heads/codex/gate-producer` at the delivered commit |
| Handoff SHA-256 | `fc90b282350c42e28e68fb6606ab8a1e38da73cdb8ec2061dfc5e096bbedd642` |

The bundle was created immediately after the sole commit and `git bundle verify` passed. Clone status is clean;
the base-to-commit diff and staged diff pass `git diff --check`. The source checkout has no tracked diff and
`claude/7b-detailing` remains at the prescribed base. Source-repository writes were confined to this untracked
`gate-producer/` folder. Nothing was pushed, merged into another branch, or accepted.

The proposal is recoverable with the bundle and existing base object; its full bound owners, locators, proposed
requirements, acceptance matrix and coverage limits are the detailed owner for this report. See also
[survey-evidence.json](evidence/survey-evidence.json) for machine-readable source/probe identities.

## Findings, one line each

- **GP-1:** `_ACCEPTED` and `_shape` omit positive gate support; real D1/D2 trajectories reach READY and then refuse ACCEPT as `SCHEMA_UNSUPPORTED`, leaving the gate OPEN.
- **GP-2:** valid adverse salvage already exists outside F1, but its own gate/core validation is incomplete: REJECT with no retained core is salvaged, even for a nonexistent policy gate.
- **GP-3:** an allowlist-only lift misses holder authorization, exact retained core/qualifying references, the full gate basis, and faithful missing-record projection; the present renderer's “none recorded” is not evidence of absence.
- **GP-4:** M §§3.5/4.3/5/8.3/10/16.6/22 and the accepted register row already specify ordinary gates; implementing them is D4, while scope insertion and unresolved concretization/default choices still need their owners.
- **GP-5:** frozen F1 kinds exclude both gate outcomes before validation/salvage; insertion before that freeze would expose the real shadow composition and is excluded from the proposal.

The initial finding is the supplied build stop, independently corroborated here. GP-2 is a newly executed D4
counterexample, not a claim that valid REJECT salvage should be disabled. GL R25/L8e explicitly retained that
salvage, so the proposed scope decision must include checking invalid adverse inputs while preserving valid ones.
The phrase “no GATE_DECISION is admitted” in earlier review records must be restricted to positive admission.

The authority survey found deliberate staging at Phase F's `c9c937d6` re-check (gate/core references unbuilt,
closed allowlist), F121 preparation with F1 refusal, L9d T9's deferred gate half (GL revision 189 and stakeholder
item 142), and 7a slice-4 N4 carried at revision 208. It found no inspected waiver of 7b-i R11's real gates.
SD-35's original revision-assessment wording is resolved through item 31 and the accepted Manual/register:
those assessments are **standing**, not whole-record currency premises. Gate holders have **no author-independence
requirement**; reviews, acceptances and adjudications retain their own requirements.

## Proposed shape and alternatives

The draft proposes one bounded part, **7b-0**, with four slices:

1. Freeze/review the exact retained core and source contract, missing-record source item **P0-M**, policy holder
   default, qualification references, adverse compatibility/activation and reason-code mapping; obtain the scope
   decision. A new semantic requirement or schema meaning returns to Stage S/register/Manual as applicable.
2. Build the core/reference/holder/basis/qualification checks behind the positive stop, preserving valid adverse
   salvage. This is future work, not code delivered here.
3. Enable only the completed gate shape after F1's frozen set; qualify actual Admission, signed `decide`, Support,
   Workflow, inspector, settlement, retained objects and replay, with direct and frame cases.
4. Rebind and hand back L9d T9/7a N4 receipts, then feed 7b-i T16/T21, ii's T23, iii/iv's gate-dependent consumers,
   and PG12-Q's applicable receipt families. Their full integration/rollback/replay obligations remain separate.

The draft gives **16 owner-bound test rows** and material negative mutations, including wrong core/target/holder,
inadequate or improperly unqualified ACCEPT, omitted/wrong-mode premises, counting-assessment/run changes,
multi-holder minimum, adverse veto/supersession, further decisions, NOT_SETTLED, mixed salvage, exact-core
retention and cold replay, and unchanged F1. None is claimed executed as producer qualification.

**A — Producer first, recommended conditionally on slice-0 closure.** Add the prerequisite and retain the original
positive acceptance. It removes the identified missing-producer dependency once built and qualified, but does
not settle other 7b questions or complete the G2 gate-lift exit.

**B — Explicitly narrow dependent acceptance to readiness plus retained refusal.** Requires the owning plan's
decision; disclose exact positive cells unexecuted at L10 and retain their implementation guards. This permits
a partial hand-back, not the unchanged full exit or demonstrated positive D1/D2 cutover. Any exit deferral/change
and downstream carry must be authorized explicitly.

**C — Keep the stop.** Independent ungated work can proceed, while this blocker and its dependent positive cells
remain open. This is the current state; this survey selects no stakeholder option.

## Executed evidence and reproduction

The resource check immediately before the single test process was `cat /proc/loadavg`:
**`1.79 2.19 3.10`**. No concurrent test suite, mutant runner, campaign or real-ledger operation was launched.

| Probe | Observation |
|---|---|
| D2 ordinary gate | READY after real native-frame revising review and acceptance; ACCEPT refused `SCHEMA_UNSUPPORTED`; gate absent and OPEN |
| D1 ordinary gate | Same independently constructed signed trajectory and refusal |
| Override control | Unsupported request still salvages RISK_OVERRIDE and establishes PROVISIONAL, preventing a false second missing-producer claim |
| Nonexistent policy gate REJECT | Request REJECT/SCHEMA_UNSUPPORTED, but the adverse record is admitted despite no core object |
| Ordinary gate REJECT without core | Same salvage admission; own core checks are missing |

**5 tests, 12.319 seconds, OK** means all five baseline observations reproduced. These are engineering
diagnostics using unchanged production owners in synthetic signed fixtures, not satisfactory future acceptance
values, positive producer qualification, or scientific adequacy evidence. The inherited positive-refusal
probes' synthetic digests must be replaced by actual valid cores in a future positive test.

From the delivered clone's `orchestrator/`, the exact invocation was:

```bash
cat /proc/loadavg
PYTHONPATH=src:. /tmp/claude-1000/ssds-runtime-20261115/bin/python -B \
  /tmp/codex-gate-evidence/probe.py \
  /home/samjin/agent-skills/scientific-software-development-system/scratch-l9-2026-11-20/gate-producer/evidence/inherited_prerequisites.py
```

For later reproduction, use the retained [probe.py](evidence/probe.py) instead of the temporary script path,
with the retained inherited module as its argument. That harness imports the pinned clone's existing fixture
helpers; it changes no production predicate or persisted real ledger. Use a compatible local environment if
the named environment is gone and record the changed execution environment.

| Artifact | SHA-256 |
|---|---|
| [probe.py](evidence/probe.py) | `3a8ae5a0a088a2f8ebcc7596816a6d4c72456407ea8c9d3d64abf3d0c6e9a344` |
| [inherited_prerequisites.py](evidence/inherited_prerequisites.py) | `a6e221d265cbb407d27e8e4a40981f45d9a8c8b564defebcea220275b2d8f748` |
| [probes.log](evidence/probes.log) | `e72b9b020f672154369f434fee2a0982457d5867f0f0c5e5e2defb1595ecc9f2` |

Accepted PEM was independently resolved through SD-144/GL revision 13 and the designated integrated line at
`af02a1ac6236e51e99fec3b981f88c0fa3317699`; blob `e389eea6f0820760d7fe8e0b9ea1d7e4b923b621`.
Its validator passed: schema 1, five families, no notices. All canonical family metadata was inspected; the
proposal retains task-local HAS dispositions. The branch's older protocol PEM was not used as a replacement
or overlay. UNINITIALIZED project coverage was handled by bounded direct history/owner inspection, never an
absence claim. No PEM update occurred.

## Unexecuted work and three required answers

No production implementation, test edits, new models, full SSDS/protocol/package/Core suite, seeded mutations,
real ledger access, network, push, integration, live scientific result or acceptance occurred. The only new
tracked file is the proposed document. The Manual, catalogue, register, other plans/drafts, PEM, release state,
source and generated distributions are unchanged. Required producer tests remain future and blocking for
their respective claims; running broad unchanged-baseline suites could not close the absent implementation.

1. **Material findings:** GP-1–GP-5 above, with SC-7BI-BUILD-GATE-1 retained. No scientific finding; no delegate
   returns missing. P0-M, policy default and compatibility choices are explicit pre-build closure gaps.
2. **Realized results / gate evidence and null envelope:** produced and inspected synthetic engineering probe
   results and prepared a stakeholder decision-support proposal. No scientific result or human gate judgment.
   Examined the pinned owners, affected real code, supplied stop evidence and five scenarios. Materially
   unexamined: completed producer, exact missing-record source grammar, full qualification, real cutover
   integrations, historical migration behavior, real ledgers, external issue services/private conversations and
   every old temporary review. Materiality criterion: could this change the admissibility, dependent acceptance
   or F1 exposure of a gate lift? Unknown evidence remains a stated limit, not none.
3. **Variants:** one unchanged product baseline; one diagnostic harness version executed once with five scenarios
   (three inherited, two new). No product variants, parameter tuning, held-out data, scientific model selection
   or selected survivor. Inputs were synthetic signed fixtures selected from R11 and M §8.3 plus the discovered
   salvage path. Earlier agents' full search counts are unknown and not added to this local count; the inherited
   runs are historical evidence, not independent replication credit. Alternatives A/B/C are proposals, not
   measured experiments. Retained code/logs/source identities; ephemeral fixture homes and private keys omitted.

The next external action is the planned Claude cross-family check of the exact proposal commit, followed by
the stakeholder's scope choice. Neither is performed or presumed by this report.
