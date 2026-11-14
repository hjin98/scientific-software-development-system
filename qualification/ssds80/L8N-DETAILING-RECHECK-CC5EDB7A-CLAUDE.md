**Verdict: close, but don't freeze yet.** The revision fixes most of what the 50927c8b check found. About six items are still open. Five of them are specification gaps the author can close; one is a real stakeholder decision. I read only the archive: no shell, no writes. The probes can't be re-run from it, because they import `tests.ssds`, which isn't included.

## What now holds

- **Exact signed held prefix.** Requiring `base_position` to equal the held pre-entry position closes the old stale-base problem. With it, the base, the held state at `pos−1` and the scope that Conformance resolves are all the same state. It also usually forces Y = X. The draft still allows R100's "equivalent publication" case, by allowing the existing owner's exact final Y. One thing is missing: the draft doesn't name the refusal code for an intervening entry (presumably `REF_BASE`).
- **Reserved identity and duplicate transformations.** This repairs the prior B1/B2. The identity is deterministic over ledger, actor, decision, AMEND, X and the held predecessor. It is checked exactly before any trial creates an enactment, a carrier can't reuse an existing task, and an X that is already submitted or rebased is refused. There is no circularity: the AMEND doesn't name the result, so the result's id can safely include the identity.
- **Pretrial vs admitted X/Y.** In principle this is right. On replay, the entry must be an accepted ADMISSION whose `integrates` is X or the owner's exact Y. The decision is never resolved from the after-state being derived.
- **Reader list.** Every row of the prior table now maps to a named category (principal-result/coupling, bound/contract/plan, route/slots, enactment ownership, `_settled`, `awaiting`, `_amends`, `_admission_plan`, fence context). I also checked the readers the draft doesn't name: `runs._authored`, `reports.plan_of`, the item-key read at `items.py:706`, and `findings_of`. All four require `binding.item`, `binding.obligation` or a non-None `binding.task`, so the draft's "demonstrate a route is agent-only" clause covers them.
- **Records-only carrier rejected.** Most of this is closed: "qualifies only when the coupled integration qualifies" (but see blocker 4).
- **Recovery reads the historical plan from the carrier, never the standing plan.** Correct, since `_admission_plan_uncached` returns None today for an unbound result (`reports.py:1183-1185`).

## Blockers still open

1. **The carrier namespace on old prefixes is undefined.**
   - The draft rejects a "global retroactive grammar change" but forbids "newly issued" envelopes from using the namespace, without saying what "newly" is anchored to.
   - `TOKEN_RE` allows `:` (`schema.py:30`). Envelopes that were issued but never used are off-ledger, so the proposed audit can't see them.
   - Accidental collision with a hash over ledger, AMEND and X is negligible. The rule itself still has to be defined.
   - The draft also never says which rulesets L8n applies on, even though `integration_codes` already branches on `L8I_RULESET` (`engine.py:2279-2282`). Reusing `ssds-rules/2` would be retroactive on existing L8i fixtures.
   - **Fix:** follow SD-196's pattern. Carriers are admissible only under a distinct ruleset chosen at new shadow-fixture genesis, with the prefix reserved from genesis. Old prefixes keep the SD-158/R23 refusal. State the literal prefix string, and state that old prefixes replay identically because no unbound result was ever admitted on them.
2. **Memory slots are still deferred** ("explicitly settle which… slots"). The code already answers this, so the draft can settle it now:
   - The carrier owes COORDINATE's `("claims",)` (`conformance.py:71`).
   - `decision_memory_slots` returns nothing for a HUMAN holder (`items.py:139`), which matches SD-133(b).
   - The gap: `memory_checked` also fires if the result merely *carries* a memory slot (`conformance.py:794`). The draft must either refuse a carrier that carries any memory slot, or state that the memory templates run on it.
   - Correct the E3 premise text at `items.py:133`.
   - "Empty claims" is ambiguous: it could mean `request.claims` or the owed `claims` slot. The probe fills the slot.
3. **Protected scope contradicts the code.** The draft says to "rerun… protected scope", but `AUTH_PROTECTED` is agent-only (`engine.py:2275-2278`, §25.3). Say it stays agent-only.
4. **The R121 step-2 outcome isn't stated.** At baseline, a non-COMPLETE or route-1 result produces a records-only ACCEPT that leaves the `TASK_RESULT` passing (`engine.py:1401-1410`), because a TASK_RESULT is neither passing nor a principal decision. "No standalone authority" should become "the whole request is REJECTed", with the code named.
5. **The pretrial pairing has no named transport.** In R121's records-only pretrial `last`, the settled-entry proof fails by construction because `integrates` is null there. Yet step 3 reads `plan_change_codes`, `integration_codes` and the carrier's `Conformance.bound` on `last` (`engine.py:1414-1417`). Name how the in-memory pair reaches `Workflow(last)`, and which readers consume it.
6. **Owner evidence gaps.**
   - Neither probe can reach `gated()` at all. With `candidates` set and no `principal_result`, the request takes the integrating path, and `submitted_with` reads only previously admitted results. That yields a request-level `REF_TRANSFORMATION` (`engine.py:1302-1306`, `2137-2139`). This is exactly what `framed-baseline.log:2` shows: no refusal of the result's own, the AMEND refused by C8.
   - So "isolate the R23 gate" can't be done as phrased. The owners the build actually changes are `principal_result` (R120) and `gated`.
   - The probe still asserts only that the AMEND is absent (`framed-baseline.py:25`), and the logs still don't record the commit or the ruleset.
   - The draft cites a single `baseline.log`, but the second probe is in `framed-baseline.log`.
   - The draft's own pre-build replay-metadata reconstruction demo isn't in the archive.

## Does a stakeholder decision remain?

**Yes, one: who holds re-application or revert of a fenced or late human plan change.** `principal(plan)` returns PRINCIPAL whenever there is a plan (`reports.py:245-246`, `1295`). An agent could then revert, or decline to re-apply, a human's answer to a human-held decision. SD-189 doesn't settle this, and it isn't derivable. It touches the R1/R3 authority boundary. The draft makes it conditional ("if the stakeholder wants…") rather than asking.

I'd ask, recommending HUMAN-held recovery for carrier integrations. If the author keeps the principal default under SD-199 instead, the draft must at least disclose that consequence.

The ruleset/namespace anchor in blocker 1 needs only confirmation in the SD-196/SD-187 mould, not an open design choice. Everything else is author-closable.
