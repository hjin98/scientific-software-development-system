# L8i detailing recheck of `eb3cd0a3`, candidate `61d531e5…`: NO-PASS

**NO-PASS.** There's no Serious Challenge: SD-191 and SD-194–196 cover everything the draft proposes, and nothing contradicts the Manual. Two material detailing defects need repair before the build contract can freeze.

I formed this judgment before reading `L8I-PREBUILD-RECHECK-61D531E5.md`. On those two defects I disagree with its Codex PASS. On everything else we agree.

## Material findings

**M1. The release's "resolved scope" is bound to byte offsets, which conflicts with SD-195's reuse rule.**
- **What the draft says.** The release is computed from unit/scope identities "together with the canonical resolved region union". At use it is compared exactly, as "normalized union of path-indexed half-open spans", in the integrating frame's effect tree (draft line 13).
- **What the code does.** Scope terms (heading, symbol, anchor) resolve to byte `Span`s (`content/resolve.py:25-37`). `scope_id` hashes only the declaration (`content/view.py:335`). So spans shift whenever content inside or above the released unit changes. That is a content revision, not a scope change.
- **Why that conflicts.**
  - The draft itself says to "preserve the distinction between region resolution and content revisions", and its mode section refuses to treat shifted offsets as a change.
  - SD-195 allows one release to support a promotion *and* a later carve-out of the same scope. Under exact span equality, any edit to the promoted unit after promotion would expire the release. Editing after promotion is expected (§19.4, "once A evolves"), so the authorized reuse would usually be impossible.
  - The same would happen to a promotion candidate that edits text in a covered file.
- **Ambiguity.** The draft also leaves open whether the "needed region" check means equality or coverage.
- **Repair.**
  - Either define a region identity that is unchanged by content edits (e.g. sorted unit/scope pairs, the path set, and resolution success with no ABSENT/malformed result), plus a coverage rule for composites.
  - Or state explicitly that span-shifting edits need a fresh release. Then record what that means for SD-195 reuse, and route it to the stakeholder if it narrows SD-195.
  - Either way, add discriminating cases: an edit inside the released unit, an edit above it in the same file, and a manifest-only promotion.

**M2. Restoration from a legacy or ungoverned source has no acceptance case.**
- §19.4 says "Restoration of A is a promotion". So restoring from a `LEGACY(p)` source owes SD-191's release plus an independent prospective judgment. From an `UNGOVERNED` source it owes the domain-acceptor proof.
- The scope trace for B-G20 requires legacy cases to show that release and review are each independently necessary.
- The draft states the predicates only as refusals (line 13: "…ended tenure, or restoration cannot relabel the old proof"). Acceptance item 1 drives only *native* restoration, and item 3's "previously ended tenure" isn't framed as a restoration positive.
- **Missing cases.**
  - A legacy demote→restore positive with a fresh release bound to the parent's current tenure.
  - A negative that reuses the pre-demotion release. This matters because the parent's tenure and scope may match again after demotion, and only the draft's "intervening state" rule catches that.
  - An ungoverned restoration with and without a prospective approval.

## Bounded notes (no repair blocker on their own)

1. **Dispatcher due route.** `integration_due` doesn't check the enactment condition today (`dispatcher/requests.py:58-148`; the `CONTRACT` path skips predicate terms). The draft fixes this correctly for both carriers. It should name the new due-condition entry: `DUE_CONDITIONS` is a closed interface tuple, even though no ledger reason is added.
2. **Final-Y preflight.** Admission currently evaluates `prospectively_accepted` on X's frame (`support.py:403`, called from `engine.py:2254` with `x = y.rebases or y.id`), not the final Y. Moving it to final Y changes behaviour on rebased frames. Item 4's clean-rebase case should discriminate this explicitly.
3. **Release writer gated on the activated ruleset.** SD-196 scopes only the inheritance rule. This gate is narrower than required, and it means L8k can consume releases only on `ssds-rules/2` fixtures. The draft should state that consequence.
4. **Human compromise cutoff.** It is confirmed missing in `derivation/trust.py:105-111`. Applying it "for release applicability only" means the same compromised human's prospective `ACCEPTANCE` is still judged by today's semantics. That asymmetry should be disclosed as interim.
5. **Rule IDs.** `obligations.rule_id` embeds `ssds-rules/1` (`obligations.py:16-24`). The draft deliberately keeps those IDs under `ssds-rules/2`. Record that reuse at the owner so a builder doesn't "fix" it.
6. **Legacy ACC assertion.** Item 3 should assert that ACC(A) stays empty after a legacy promotion, as item 2 does for ungoverned.
7. **"Before freezing" (line 23).** These conditions can only be met by built code, so read them as owed before the build-contract freeze, not before this detailing freeze.
8. **GR1 native premise.** I confirmed it is the existing `mock.patch` of `SHADOW_MODES` around the real prepare/sign/admit path (e.g. `test_gate_lift_l7c.py:77`). It is realizable as the draft states and must stay separate from activation evidence, as the recheck says.

## Confirmed against source (reading only)

- **Genesis.** The signed genesis `ruleset.system` is hard-wired to `SYSTEM_RULESET` (`admission/genesis.py:311`, `ledger/schema.py:22`). History folds rulesets per position and already reads `RULESET_ADOPTION` (`derivation/history.py:136-177, 661-678`). Modes for new subjects fall back to `"*"` (`history.py:522-526`). This matches the old-replay counterexample.
- **Execution context.** Contexts are stamped and checked against `ssds-rules/1` (`execution.py:75`, `realization.py:118`). Envelope/system-contract comparison is at `authorize.py:96-106` and `workflow.py:1665`.
- **Lifecycle writer.** `LEGACY_RELEASE` is schema-only (`schema.py:519`). The lifecycle path refuses kinds outside the head/opt-in sets and runs F1 first (`engine.py:944-948`).
- **Policy.** The closed policy-schema-1 precedent for additive tables (`[identity]`, `[external]`) is at `state.py:179`.
- **Authority read.** Manual §§3.5–3.6, 4.1, 7.5–7.6, 8.3, 16.9, 19.1–19.6, 25.2, 27.1/27.3; the G2 §19 register rows for S-5; SD-191 and SD-194–196 (stakeholder record items 118, 120, 121); plan revisions 157–158 and the §4.10 row; the readiness survey; the initial NO-PASS.

## Checked vs unexecuted evidence

- **Checked by me:** static reads of the repository paths above only. I ran nothing.
- **Not independently verified:**
  - **Candidate hash.** With no shell I couldn't compute SHA-256. I only confirmed the archived candidate and the active draft match on sampled content.
  - **Coordinator runs.** The restoration, legacy-carrier, genesis-control and owner-control logs in `/tmp/ssds-l8i-20261113/` are outside the repository, so I didn't read them. They count as reported evidence, not mine.
- **Owed with the build, unexecuted:**
  - The positive release-plus-promotion on `ssds-rules/2`.
  - Explicit new-system prepare/admit, plus unknown and disabled selector refusals.
  - Dispatcher not-due checks for missing release and missing prospective proof, on both the item and `CONTRACT` routes.
  - Forced-request `ENACTMENT_MISSING` refusals.
  - Activated replay/checkpoint parity.
  - The M1 and M2 cases above.

## Scope

This is a read-only detailing check of the exact frozen candidate. It doesn't authorize implementation, says nothing about real ledgers or existing-ledger upgrades, and produces no scientific results. After M1 and M2 are repaired, a narrow same-family recheck of the changed text is enough; the Codex PASS stands for the unchanged parts.
