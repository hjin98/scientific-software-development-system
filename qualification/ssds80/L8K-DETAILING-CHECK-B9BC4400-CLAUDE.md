**Verdict: not ready to freeze.** I found one serious challenge, a conflict for each of the three proposed decisions, and seven actionable findings in the detailing. The scope is the archive only: the draft, `baseline.log`, the accepted Manual, the A11 model and cases, and the baseline source. SD-191, SD-192, SD-195, C36, the GR29 text and the baseline runner are not in the archive, so I couldn't check any claim that rests on them.

## 1. What the frozen trace establishes, and what it doesn't

`baseline.log` has six lines. It directly shows:
- A signed submission was accepted (`:1`).
- The pending carrier has no frame. It has exactly two `STRUCT_MODE_MIXED` findings, for `p` and for its descendant `u`, each moving "from s1 to s2" (`:2`).
- The release lookup for the move returned nothing (`:3`).
- The unit-form `MODE_TRANSITION` was refused with the L8k text (`:4`).
- "two signed whole-subject departures 7 without whole-scope release" (`:5`).
- A whole-parent release was refused after a nested subject was promoted (`:6`).

The draft at `:22` claims these things that **are not in the trace**:
- The protocols `7.2.1` and `7.1.0`.
- That the subjects had disjoint scope terms and one term was transferred.
- That "a release of the exact composite part could be admitted".
- That the two departures were one protocol switch and one exit. Line `:5` doesn't name the modes, and the meaning of the "7" is unclear.

The runner the draft cites is not in the archive. The source code is consistent with these claims (`lifecycle.py:193-224` admits both departures), but the log doesn't prove them.

By inference, the run used `ssds-rules/2`, not the default system. Under rules/1, `structural.py:211-213` compares only the mode label, so two LEGACY protocols would not produce `STRUCT_MODE_MIXED`. Also, the refusal reason at `:6` is only reachable after the ruleset check at `legacy_release.py:89`. The draft's phrase "on the unchanged system" should name the ruleset.

## 2. Serious challenge: the premise of Decision 2 (`draft:8`)

Decision 2 treats A11's "each then needs an acceptance of its new triple under its own mode" (`architecture.md:1228`) as a condition that must hold when the move integrates. The accepted sources support another reading:
- **The enactment condition doesn't include these moves.** §7.6 lists only promotion, restoration and cutover (`:637`). The phrase cites "§19.4, 'after promotion'", which is a rule about relying on a subject afterwards (`:1250`), not an enactment rule.
- **The accepted A11 model requires an acceptance only for NATIVE destinations.** `acceptance_of_T_new` appears only for that case (`a11_model.py:309-316`). It admits LEGACY→UNGOVERNED once released, and UNGOVERNED→LEGACY with no acceptance at all (`cases_a11_model.py:453-464`). The draft discounts these rows as "local controls" (`draft:3`).
- **Same-mode moves change both triples too, and owe nothing.** A move within one mode ends both tenures through the scope change (`:286`, `:296`; `state.py:726-738`), yet needs no transition (`:1228`).
- **For LEGACY endpoints, an enactment reading may be impossible to satisfy.** An import records that the legacy process actually accepted an exact scope (`:1232`). Requiring it before integration needs the "prospective import extension" (`draft:18`), which §19.2 doesn't provide.

On the reliance reading, the conflict between UNGOVERNED and ACC disappears for ordinary moves, and SD-191 stays specific to promotion. The other alternative in the draft, refusing moves with an UNGOVERNED endpoint, contradicts the model's ADMIT rows.

The draft is also internally unclear here: `:8` says "requiring the destination's exact new judgment", while `:18` reads as acceptance after the move. It should say explicitly which reading it takes. **The choice between the two readings belongs to the stakeholder.** I'm noting the conflict, not settling it.

## 3. Decisions 1 and 3: conflicts to note

- **D1 (`draft:7`).** The bypass is real in code. `mode_transition_problems` (`lifecycle.py:193-224`) has no release check and no designated-owner check, so any registered human can sign the switch (`engine.py:1011-1016`). A switch also ends the tenure, so p's releases stop applying (`legacy_release.py:166`).
  - The Manual requires a release only for carve-out cutovers and for units leaving a subject (`:1271`). A whole-subject cutover needs no release (`:1256`, condition 4 is "for a carve-out").
  - So the recommendation widens the Manual beyond SD-192. A narrower option would be to require p's designated owner to sign the subject-level transition. This is the stakeholder's call.
- **D1 combined with D3.** The whole-subject release fails if any nested independent subject is present (`legacy_release.py:69-71`; `log:6`). Adopting both decisions means such a LEGACY(p) subject can never leave by a subject-level transition. That loss of liveness should be disclosed with the disposition.
- **D3 (`draft:9`).** Both boundaries are confirmed: the routing refusal (`legacy_release.py:69-71`) and the refusal of a brand-new identifier over legacy bytes (`structural.py:178-179`). By inference, the same routing check also blocks a *unit* release for a composite part that contains a nested subject. I couldn't verify this because `ssds.content.region_owners` is not in the archive. The draft states only the whole-parent case.

## 4. Actionable findings

1. **The history fold crashes on unit-form records.** `history.py:175-177` indexes `fields["subject"]`, which a unit-form record doesn't have, so it raises a KeyError instead of failing closed.
   - If L8k reuses `ssds-rules/2`, current L8i readers break on such a ledger.
   - A distinct system identifier fails closed (`history.py:143`, `:267`).
   - This supports the draft's preference at `:16`; it should be made a requirement.
2. **A new system identifier has to be recognised everywhere.** Checks of the form `== L8I_RULESET` appear in about ten modules (support, assessment, judgment, briefing, history, realization, frames, reports, enactment, legacy_release, engine). Any site that is missed silently falls back to rules/1, including the label-only comparison at `structural.py:213`. The draft needs a test that every one of these sites recognises the new identifier.
3. **Undisclosed residual on rules/1 ledgers.** Moves between LEGACY(p) and LEGACY(q) are admitted silently, with no transition record and no release (`structural.py:213`). This contradicts "never silently" (`:1226`). The draft's line "Existing ledgers keep their signed rulesets" (`:16`) should disclose it.
4. **The frame can't exist for the record to name it.** §7.4 excludes only the enactment condition from frame existence (`:629`). Mode mixing is a step-4 structural check (`:658`), but the transition record must be in the frame (`:633`, `:1226`). The integration path also drops frames that don't exist (`engine.py:1312`).
   - The separation at `draft:15` is necessary, but it is an interpretation of §7.4 against §8.3 step 4.
   - It should be recorded as a decision, not as detailing.
5. **The release reader assumes promotion.** It requires the target to be among the released units, and the released regions to equal the target's region (`legacy_release.py:146-152`, `:164`). A destination's region strictly contains the moved region, so this must become a defined containment-plus-identity predicate. `draft:17` doesn't define it, and "do not consume a containing scope" is in tension with that change.
6. **The structural root needs a definition.** Findings are emitted per unit, including descendants (`structural.py:185-193`; `log:2`). The draft should define which units count as covered descendants. It should also cover these cases:
   - The destination's mode changes after the record is admitted.
   - The move is into a subject promoted in the same candidate.
   - Demotion, where the demoted subject is the root.
7. **The reason-code mapping is incomplete.** For a record whose from/to modes don't match the move, the model returns `REF_TARGET` (`cases_a11_model.py:427-428`), and for a domain change it returns `STRUCT_DOMAIN_RELEASE`. `draft:15` names only `ENACTMENT_FRAME`, `ENACTMENT_RELEASE` and `REF_MODE`, and C36 isn't available to check against.

## 5. What holds up

- The prohibition on silent moves is in force on rules/2: two-level findings and the unit-form refusal (`log:2`, `log:4`; `lifecycle.py:202-203`).
- The release lookup is promotion-only (`log:3`; `legacy_release.py:164`, `:174`).
- Both D3 boundaries.
- Keeping the record shape from R157 (`schema.py:518-520`, `:804-813`).
- Release continuity is checked at every position up to the held head, with tenure and protocol bound (`legacy_release.py:162-168`).

Everything the draft says about post-build behaviour (carrier rebase, the timeline from pending to effective, the whole-subject release) is design and has not been executed. I couldn't verify the project-memory paragraph (`draft:26`) from inside the archive.
