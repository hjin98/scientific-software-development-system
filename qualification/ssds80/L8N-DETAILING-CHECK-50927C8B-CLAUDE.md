**Verdict: the draft does not pass as written. Don't build it yet.** SD-189's direction holds up. What fails is the "single owner of pairing": it lists four consumers, but at baseline at least eleven places independently derive the AMEND↔result↔plan relation or the enactment identity. Several of them behave wrongly, without any error, once an unbound human result is admitted. The pre-build evidence also doesn't show what the draft says it shows.

I read only the archive, with no shell, writes or network. The probe can't be re-run from it, because `baseline.py` imports `tests.ssds…`, which isn't in the archive.

## A. The pre-build evidence

1. **The rejection happened at a different step.** `baseline.log:2` shows the result refused `REF_TRANSFORMATION`. That is the step-2 reference branch (`engine.py:1163-1170`), not the SD-158/R23 gate. That gate is `gated()` (`engine.py:2089-2092`, `SCHEMA_UNSUPPORTED`), and it only runs once nothing else has refused (`engine.py:1371`). The log doesn't say which step-2 condition fired; a fixture `frame` of `"ADMITTED"` is the likely cause. So "Admission rejected the unbound carrier" is unproven: the probe never reached the owner L8n would lift.
2. **The AMEND refusal was a short-circuit.** `OBLIGATION_PLAN_CHANGE_MISSING` came from `_carries_plan_change` returning False because `binding.task is None` (`legality.py:276-278`). Nothing about the candidate was evaluated.
3. **The probe checks less than it claims.** It asserts that the AMEND is absent but only prints that the result is absent. The log carries no baseline commit or ruleset. The draft cites `/tmp/ssds-l8n-20261114/baseline.log`, but the file is in `review-50927c8b/`.
- **Fix:** before building, re-probe with a well-formed result (frame `{"transformation": X}`) that passes step 2 and is refused only `SCHEMA_UNSUPPORTED` by `gated()`. Assert the result is absent, and record the commit and ruleset.

## B. Ways a signer can borrow another actor's task or enactment

1. **The task string is the enactment key, and the caller picks it.** `State.submissions` and `enactment` key on `target["task"]` (`state.py:497-514`), and `integrated` maps that task to a position. Agent results are pinned to their envelope (`authenticate.py:411-413`). A human result's `target.task` is pinned by nothing, and `_task` / `_task_of` fall back to it (`legality.py:337-341`, `engine.py:1926-1931`). A human carrier that takes an agent's task id which the Dispatcher has issued but not yet used:
   - makes the agent's later records `OBLIGATION_TASK_ENDED` and its result `OBLIGATION_RESULT_DUPLICATE`;
   - after integration, makes `s.integrated[T]` true for that task, so the agent's enactment reads as integrated (`items.py:192`) and its fence names include it (`workflow.py:329`).

   A "collision check over the ledger" can't see envelopes that were issued but never admitted, and envelope task ids share the `TOKEN_RE` space (`schema.py:30`).
   - **Fix:**
     - Admission derives the carrier identity and refuses `target.task` unless it equals that value exactly.
     - The identity goes in a reserved prefix, e.g. `human-carrier:sha256:…`, over the ledger, actor, AMEND id, decision id, X and request base.
     - `authenticate` refuses any envelope `task_id` carrying that prefix.
2. **An existing X can be re-submitted and inherit the original enactment.** The first submitter owns X's enactment and authorship (`state.py:503-504`, `history.py:366-375`). A human carrier's producing context is `(X, (), None)` (`checks.py:507`), which equals an unbound-scope principal context. So re-submitting an agent principal's X byte-for-byte can avoid `REF_PRODUCING_CONTEXT`. The integration then runs under the agent's enactment and lineage, and the AMEND "pairs" with the agent's work. The draft only requires the *record* to be previously unadmitted.
   - **Fix:** refuse the carrier when X, or the X it rebases, is already in `s.submissions`.
3. **The R119 reverse coupling doesn't see human results.** `coupling_codes` only checks results whose `principal_system` is set (`engine.py:1998-2015`), so a human result with a plan-unit candidate and no AMEND, or with a different decision, passes it.
   - **Fix:** the pairing owner requires exactly one `COORDINATION_DECISION` in the request. It must be an `AMEND` whose `target.records` holds exactly one HUMAN-held decision, plus exactly one carrier. Anything else is refused, and every other unbound result stays `SCHEMA_UNSUPPORTED`.

## C. The single owner, falsified: consumers the draft doesn't name

Each of these reads `binding.task` / `binding.obligation` or caller-set `target.task` today:

| Owner | Behaviour with a human carrier |
|---|---|
| `engine.principal_result` / `_one_request` (R120/R121) | The carrier isn't recognised, so the request falls to the integrating-request path. R121 step 2 would also do a records-only ACCEPT of a non-COMPLETE or non-conforming carrier, against SD-189. **Fix:** for the carrier, step 2 rejects the whole request. |
| `Conformance.bound` / `contract` / `principal_plan` (`conformance.py:344-387`) | There is no binding, so no plan and `AUTH_WRITE_SCOPE`. **Fix:** resolve at `Workflow.historical(h, pos−1)`, the held head, not `base_position` (a stale base is allowed) and not the current head. |
| `Conformance.route` (`conformance.py:1098-1105`) | `task None` gives route 1, but §16.11(g)(2) treats a decision with a plan-unit candidate as route 2. |
| `items._settled` (`items.py:1254-1263`, S-1 item chain) | `None == None` matches any unbound result at that position by accident. |
| `reports.awaiting` (R142, `reports.py:833-843`) | The `task is not None` guard means no wait at all, so the restoration wait is skipped. This is the S-1 owner the draft does name, and it already disagrees with `_settled`. |
| `reports._amends` (R86, `reports.py:1229-1236`) | `None == None` with **no position test** binds to any unbound result anywhere in the ledger. |
| `reports._admission_plan_uncached` (R91, `reports.py:1176-1197`) | Fence attention and late/re-apply coordination get plan None, which falls back to the standing plan's principal (a different plan) or a HUMAN hold with no plan. |
| `decision_memory_slots` E3 / SD-133(b) (`items.py:130-134`) | Its premise is "a human's answer carries no TASK_RESULT", which SD-189 makes false. **Fix:** state that the carrier owes only COORDINATE's `claims`, and that `MEMORY_LEVEL` doesn't run on it. |
| `integration_codes` `AUTH_PROTECTED` (`engine.py:2275-2278`) | This check is agent-only under §25.3. "Rerun protected scope" should say it stays agent-only; otherwise it's a new rule. |

**Fix:** a single function that returns `(carrier, AMEND, decision, plan, holder, X, identity)` from the entry and the held head at `pos−1`. Every row above, plus `_carries_plan_change`, `gated`, `state.enactment` and `_task`, must read it. Name all of them in the draft.

## D. Decision for you

**Who re-applies a fenced or late human plan change?** The re-apply/late COORDINATE is held by the PRINCIPAL whenever it has a plan (`reports.py:239-248, 1295`). That means an agent would re-apply a human's amendment of a human-held decision. The options are: keep it with the principal, or hold it for the HUMAN, who then answers with a fresh AMEND and carrier (a new identity, since the rebased X differs). SD-189 doesn't settle this. I'd hold it for the HUMAN.

## E. Settled, no decision needed

- **Which human may sign:** any authenticated human (`items.py:1245`, SD-55). Within one request every record has to belong to the signer (`AUTH_ACTOR`). So "wrong signer" really means an unregistered key, or a non-human answering a held decision.
- **No-plan case:** HUMAN-held with plan None only occurs when there is no standing plan, and it is already refused (`conformance.py:347-350`).
- **Already-answered decision:** refused `OBLIGATION_NOT_DERIVED` (`legality.py:228-230`).
- **Self-acceptance:** a same-request human `PLAN_ACCEPTANCE` of the amended plan is refused by `nonind` (`authorize.py:171`).

## Tests the draft's list is missing

Add these to the post-build list:
- an envelope task id colliding with a carrier identity;
- re-submitting an X that already exists;
- a carrier alongside a second decision, or an AMEND naming two decisions;
- a non-COMPLETE carrier (expect no records-only ACCEPT);
- the plan and holder of a fence or late re-apply on a human integration;
- the `_amends` unbound match;
- the route for memory.
