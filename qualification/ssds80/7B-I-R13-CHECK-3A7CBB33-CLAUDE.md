(Verbatim record, saved by the Claude subagent recording gate-lift plan revision 221: independent same-family implementation check of 7b-i-R13. Candidate: `3a7cbb33` PASS with notes N1-N9 (N1 and N4 answered at `03b8ee1e`). Author: Claude family (Anthropic; Opus 5.5 subagent). The body below, trailing blank lines aside, is unchanged from `scratch-l9-2026-11-20/round-220/check-7bi-r13-claude.md`, retained scratch that is not committed; its file names and relative links refer to that folder.)

## Independent implementation check of 7b-i-R13 (Claude subagent, software-design; governing SSDP 7.2.1)

Clone: `/tmp/claude-1000/chk-7bi-r13`, branch `claude/7b-i-r13`, head `3a7cbb33`, base `7209d753`. The clone is clean and unchanged. Nothing was committed or pushed. I made no edits to the main repo or the author's clone, did not touch `~/.ssds`, used no network and launched no agents. I worked from SD-260, SD-273 (item 146, read from `claude/round-220:qualification/ssds80/STAKEHOLDER-DECISION-…`), batch 14 at this head (`52d062f8` is an ancestor), Manual and catalogue §19.5, and the production owners' code. The author's report was read as data only.

### SERIOUS CHALLENGE
None.

### Blockers
None.

### Notes (non-blocking; owners named)

**N1. S-40 holder-class status is stated inconsistently.**
- `orchestrator/src/ssds/derivation/workflow.py` (`_plan_cutover_accept` docstring) calls the holder default "batch 14's proposed default, accepted with SD-273".
- The default is the row's own text: batch 14 S-40, option B cell, "HUMAN when the list names no agent class, else REVIEWER (proposed default)". So it is not a free agent choice.
- But SD-273 names no holder class. G2 revision 13 (proposed, on `claude/round-220`) explicitly carries it as "a proposed default, not as decided".
- The behaviour is the same under both readings. Only the source wording asserts the stronger reading.
- Owner: the build author, to fix the wording, or the G2 rev 13 check, to settle which reading holds.
- Edge cases, literal to the row:
  - A list naming an individual agent id (probe: `acceptors=["agent:sol"]`) gives holder `HUMAN`.
  - Any non-HUMAN `class:` entry (for example `class:MACHINERY`) gives `REVIEWER`.

**N2. Finding (b) is real and wider than disclosed.**
- On `/4`, `Support.qualified` (`derivation/support.py:516-518`) refuses every plan-domain `ACCEPTANCE` when `[domains.plan] acceptors` is absent, not only frame-prospective ones. Admission therefore returns `AUTH_ACTOR` (`admission/authorize.py:152`).
- The row itself names "qualified's plan-domain absent-list rule (closes F1b)" as the mechanism. With an explicit list, unlisted actors were already refused `AUTH_ACTOR`. So Admission-level refusal is within the row and consistent with existing list semantics.
- Batch 14 says "nothing in a native plan's ordinary derivation reads ACCEPTANCE". That premise is inaccurate:
  - for a NATIVE plan, `ACC(s)` counts `ACCEPTANCE` (`derivation/state.py:31`, `Support.acceptances`);
  - `Support._valid` (`support.py:606-610`) returns F without one;
  - so on `/4` with no list, a native plan can no longer become valid through any acceptance.
- Before the repair, any actor qualified with no list, even an AGENT, since the plan domain has no HUMAN floor. F1b was broader than "an undesignated human".
- `/1`-`/3` are unchanged (probe: `qualified` is True on `/1`, `/2`, `/3` with no list). A `/4` ledger cannot change system to or from another ruleset (`history.py` `_system_problem`), so no retroactive `/1`-`/3` effect is possible.
- The only other kind affected is plan-domain `ACCEPTANCE`. `LEGACY_ACCEPTANCE` returns early, and `PLAN_ACCEPTANCE` does not take this branch.
- Replay: admitted records stay admitted, and their derived qualification flips. Batch 14's placement note already discloses this.
- Owner: G2 rev 13 / A15 / L10 disclosure. This is `/4` fixtures only.

**N3. Finding (a): whole-plan rollback is now reachable.**
- `workplans/active/SSDS-8.0-G2-7B-III-DETAILING-DRAFT.md` states as premises: "no PLAN … subject can have an enacted cutover", "Positive rows here are D1-D4 only", and L10 "decision pending". These are now stale.
- After R13 a cut-over plan can be rolled back under the generic Manual §19.7 rule. `test_t42_sd254_earlier_native_tenure_acceptance_is_excluded` relies on that as a fixture step, asserting only that the mode returns to LEGACY.
- Batch 14 explicitly put this out of scope and routed it to 7b-iii ("whether its label should change after S-39 belongs to 7b-iii"). G2 rev 13 lists it as still open.
- So it is not an R13 blocker, but it is an owed impact item. 7b-iii's owner must decide the label, add a real row recording the actual reached outcome, and fix the L10 disclosure. Neither the test nor the code comments mention it; only the author's report does.

**N4. Test gap: F1b's `/4` key is not pinned.**
- My mutant k1 dropped the `/4` key from the `qualified` rule, making absent-list refusal apply on every system. It survived the whole R13 set (33 tests OK).
- Only my probe kills it. A regression on frozen `/1`-`/3` (SD-229) would go unseen by R13's tests. Whether the wider suite catches it is unknown, since I did not run it.
- A one-assertion `/1`-`/3` qualification test would close this.

**N5. Test coverage of N1's sub-cases.**
- T31 tests only the Objective's bytes. N1 also names "item or residual bytes".
- I probed both, and both are correctly refused at the real owners:
  - residual (`# Work` edited): `plan.work` is outside E and the codes are exactly `{AUTH_WRITE_SCOPE, CONFORMANCE_FAILED}`;
  - item-section bytes: `plan.work.item` is outside E, with the same codes.
- With a residual edit, the parts are in E while the composite is refused. The per-entry reading matches the row, and the integration is still refused.

**N6. m3 and m4 are equivalent on real inputs.**
- A plan unit's mode effect enters `Frame.write_set` only through `frame.cutovers` (already keyed on `/4`, own enactment, not integrated) or `mode_assignments`. `cutover_authorized` keeps `mode_assignments` in its withheld set.
- So the "acting" and system terms cannot change E for any real input. Synthetic guards are the only way to kill those mutants, and they are enough: the protection is structural, and T41 only requires that each mutant be killed.

**N7. "Only the mode differs" is the row's meaning.**
- The author implements it as "leaves the write set when the acting records' mode effects are withheld". This equals the row's list, because `content/writeset.py` `_differs` is the one write-set owner. It compares keys, members, owned content (residual and Git file modes included), semantic declarations, the signature (subject flag, scope id, kind, mode) and regions.
- My mutants confirm the tests discriminate:
  - k2 (no withholding) was killed by T31, T32 ×3 and T33 ×3;
  - k7 (owned-content equality only) was killed by T32 ×3 and T33 added/moved-in.

**N8. Every reader goes through the one predicate (F-CE).**
- The readers are `integration_codes`, conformance `BOUNDARY` and `FAITHFULNESS.deviations_declared` (both via `Conformance.outside_scope`), the candidate end (`items.py:318`) and the Dispatcher due precheck (`requests.py`, through conformance).
- Out-of-frame readers (R142's `reports.can_restore`, the domain rule, `uncovered_outside`) need no change.
- Not examined in depth: C8's `_carries_plan_change` (`admission/legality.py:334`) now sees a mode-only plan unit in W as a plan change, which the row permits ("W stays for every other reader"). Whether an `AMEND` can be carried by a cutover is left to its owner.

**N9. Cache version.**
- `/18` invalidates `/17` checkpoints, and that is sufficient: the fold itself is unchanged and T40 every-prefix parity passes cold and warm.
- Two loose ends:
  - GL still names `/17`, as the author disclosed;
  - a parallel branch might also claim `/18` (the `/16`→`/17` precedent).

**Rows checked:**
- S-41: T43 is an ordinary refusal with the premise test kept.
- T29 and T30 test what the rows say: W is kept, E equals the plan units, the candidate is not ended, conformance is clean, the integration is due, and NATIVE and tenure bind at k.
- The pre-repair REJECT stays recorded under cold and warm replay.
- No assertion is pinned to an incidental code set beyond the documented `OBLIGATION_PREDICATE_UNMET` trial addition, `STRUCT_MODE_MIXED` for the moved-in case, and N8's differential.

### Executed evidence
I checked load before each job and ran one job at a time on `/tmp/claude-1000/ssds-runtime-20261115/bin/python`, `PYTHONPATH=src`:
- `test_phase_g_7bi_plan_cutover` and `test_phase_g_7bii_plan_pending`: 33 tests, OK, 130.6 s.
- `test_phase_g_7bi_integration`, `test_phase_g_7bi_build_scope`, `test_phase_g_7biii_subject` and `test_phase_g_7bi_conditions`: 74 tests, OK, 954 s.
- My probes (an unittest module in the scratchpad, imported against this clone's fixtures): residual bytes, item bytes, `/1`-`/3` and `/4` qualification, and the named-agent holder. All as reported above.
- My mutants, each in its own copy and run serially on the 33-test set: k0 no-op OK; k1 survived; k2 7 failures; k7 5 failures. The copies have since been deleted.

### Not examined
- The full suite, and modules beyond those listed.
- Real ledgers and retained `/4` histories (none sought: out of bounds).
- Codex's diagnostic bundle and the model file `plan_cutover_gl.py`.
- §5.10(f) independence for the plan ACCEPT. Its code is unchanged and I did not test it.
- The C8 `AMEND` reachability (N8).
- Whether any decision consumer reads a native plan's validity (N2).

### Verdict
**PASS**, with N1-N4 owed as wording, disclosure, impact or test follow-ups. None of them reopens D3 or blocks R13.

### Required answers
1. **Material findings:** N1-N4 above. I launched no tools or agents beyond my own tests, probes and mutants.
2. **Realized results or gate evidence:** no scientific realized results and no gate evidence. I ran software qualification tests, probes and mutants on synthetic signed fixtures. Null envelope:
   - examined: the S-39 predicate and its readers, S-40 derivation and qualification, T43, the replay and cache tests, and the rollback reachability by reading code;
   - not examined: the list under "Not examined".
3. **More than one variant:** no analysis variants. I ran 4 mutants (k0-k2, k7) as falsification probes, chosen against the untested or weakest-guarded terms. The data were the R13 test set plus my probes, all in this session, and none were selected as survivors.
