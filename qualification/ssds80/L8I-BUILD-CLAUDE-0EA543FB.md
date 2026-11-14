# Claude L8i implementation review — 0ea543fb

I found no blockers. The result is a **bounded PASS**: static source review only, no tests run, and two Serious Challenges below still need a decision.

I read production.diff in full and followed each affected owner in the candidate tree. I did not read the gate-lift plan or the 8.0 docs beyond the L8i draft.

## Serious Challenges (not blocking)

**SC-1. Behaviour on `ssds-rules/1` ledgers changes for realizations that claim the new ruleset.**
- `context_available` (`orchestrator/src/ssds/derivation/realization.py:118`) now accepts an `ssds-rules/2` context on any ledger.
- Before this change, such a REALIZATION on a `/1` ledger made `on_minus` return None, so Admission refused it as `SCHEMA_UNSUPPORTED`.
- Now `on_minus` evaluates it, and the new mismatch check refuses it as `REF_EXECUTION` (`orchestrator/src/ssds/admission/evidence.py:65-74`).
- The record is refused either way, but the refusal code on the unchanged system is different. Its non-merit versus merit class may matter.
- The design asks for the version check at the standalone on-minus, required-evidence, runner-submission and review owners. Only Admission's `realization_references` got it; `on_minus` and `Assessments` accept either ruleset. I found no reachable admitted-state effect, because every REALIZATION passes through Admission.
- Fix: either restore the system-aware refusal on `/1`, or record the code change as accepted.

**SC-2. Readers do not fail closed on an unknown ruleset identity.**
- The schema accepts any token for the genesis and adoption `system` (`orchestrator/src/ssds/ledger/schema.py:513, 554`).
- Every reader branches on `== "ssds-rules/2"`, so any other value (say `ssds-rules/3`) is silently read with `/1` semantics: the fold, frame, support, authenticate and Admission.
- The writers do refuse unknown values (`genesis.py:244, 413`), and there is no `RULESET_ADOPTION` writer, so this product cannot produce such a ledger. It is still the silent degradation you asked me to look for, and the draft asks readers to dispatch by identity.
- Fix: add a closed reader check, or record the gap as a disclosed limit.

## Notes (fail-closed or low risk)

1. **Risk-overridden challenges.** The preflight refuses status `PROVISIONAL` (a blocking challenge under a risk override) through its `!= "CLEAR"` test (`enactment.py`). That is stricter than the draft's "preserve existing freeze behavior under a risk override". It over-refuses rather than fails open.
2. **Step-8 exemption.** `regression._exempt` (`regression.py:119`) still calls the `/1` `prospectively_accepted` on `/2` ledgers instead of the shared preflight. This is mitigated because a tenure start without proof already gets `ENACTMENT_MISSING` in the same request.
3. **Provisional currentness counts.** The parent acceptance (`!= F`) and the witness (`current != 0`) both accept provisional currentness. This matches the existing convention.
4. **Reissue bypass.** In `authenticate.py:321-332`, a reissue carrying only resubmissions skips the new `governs`/`contract_revision` checks. That keeps the existing reissue behaviour. I did not verify that the reissue path checks `governs` against the retained original.
5. **Small `/1` surface changes:**
   - `[legacy_owners]` now parses (and does nothing) on `/1` policies that were previously invalid.
   - `DUE_CONDITIONS` gains `"enactment"`, which is never unmet on `/1`.
   - The `DERIVATION_VERSION` bump to `ssds-derivation/4` forces `/1` checkpoints to be rebuilt.
   - `write_modes` now indexes `value["mode"]` directly, and `State.mode` defaults to `""` instead of `UNGOVERNED`. Both are harmless under the schema.
6. **Uncovered intake bytes.** Bytes owned by `ssds.unclassified` take the default mode unconditionally (`modes._coverage`). The only guard is the standing-quarantine check. The draft's "applicable intake conditions still hold" is not visibly implemented beyond that.

## Verified, within bounds

- **Signed-fixture activation:**
  - `prepare_genesis` validates the closed set of rulesets.
  - `admit_genesis` reads the system from the signed proposal and refuses `/2` unless `fixture_ruleset=True`.
  - Nothing in the archive passes that flag or `GenesisSpec.system`.
  - The release writer requires the lifecycle opt-in, runs the F1 entry policy before validation, and requires the activated ruleset.
- **Unchanged `/1`:** every behavioural change other than those above is gated on the ledger-stored ruleset. The refactors of `prospectively_accepted`, quarantine owners, `History.mode`, the objects move and the integration ordering are equivalent.
- **Replay, checkpoint and fence:**
  - The fold uses the ruleset in force before each entry and reads the retained `admitted_commit` tree, whatever happened to the observed product.
  - An unreadable tree or an unassignable mode raises `Undecidable`, so the fold stops rather than guessing.
  - Modes update in the same step as the structural deltas.
  - The frame and the fold call `initial_modes` with the same inputs, and checkpoints store the mode table under the new derivation version.
- **Final-Y preflight and first eligible witness:**
  - Admission, Dispatcher and the brief all build final Y from `integration_target` plus `integration_frame_at` at the held head, so they evaluate the same frame.
  - The witness chosen is the first gap-free one in ledger order. `binds_tenure` on `/2` requires that the preflight at k-1 selected exactly that record.
  - The release comes from the witness's own identity basis, and exactly one must apply.
- **Full modes across subjects:** the write set and structural checks compare complete modes. The empty-mode skip (`structural.py:192`) is reached only in cases refused elsewhere: mixed coverage, a missing source, or adoption.
- **Legacy binding:**
  - Scope, path, entry mode, routing and the source (subject, tenure, protocol) are all rechecked at every position from approval to the head, so a failed interval never revives.
  - The release must name exactly the unit being enacted, and the region union must match on the final tree.
  - `_carried` binds to the actual promotion integration, rebuilds the historical frame against the retained tree, and requires that its preflight selected this exact release. The promotion path cannot reuse a release, because the routing has moved.
- **Signer and key compromise:**
  - The owner is checked against the policy at approval minus one.
  - The signature is checked against trust roots before the release entry.
  - The compromise cutoff takes the earliest declaration on the held prefix, refuses at the boundary (`>=`), and is keyed by the human actor id, which equals the key id.
- **Restoration from absence:** a release naming the absent unit cannot be appended, because its scope does not resolve. An old release fails the per-position recheck. A release for an equal-region B, or an alias via `renamed_from`, fails the exact-identity check. All of these lead to `ENACTMENT_MISSING`.
- **Adoption and production boundaries:** adoptions that start a tenure are refused as `SCHEMA_UNSUPPORTED`. The production composition passes no lifecycle opt-in.
- **No later facts in earlier state:** every historical read I traced is bounded by its prefix (k-1, the approval position, or the held head).

## What I could not verify

- Any test result; test qualification is running separately.
- CLI and operator code outside the archive.
- Whether the composed tree reader keeps fenced admitted commits.
- Whether the structural owner refuses the equal-region rename case before the preflight runs, which would change the refusal code.
- The positive path's runtime `base(rid)` value for a lifecycle record.
- The internals of the one-request route (`_one_request`).
- The Manual and SD texts themselves.
