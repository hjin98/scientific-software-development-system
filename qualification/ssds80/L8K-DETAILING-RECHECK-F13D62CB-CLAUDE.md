I've rechecked f13d62cb against the b9bc4400 review. **The team's serious challenge is substantially closed.** No new blocking defect turned up, but there are four detailing gaps to fix before freeze. The §7.4 question is not settled by detailing; it needs the owner to confirm an interpretation. All reads stayed inside the archive (diff, prior check, baseline runner and log, Manual, A11 model and cases, source). SD-111, SD-191/192/195/196, C36, GR29 and the G2 register aren't in the archive, so claims resting on them are unverified.

## 1. The serious challenge (Decision 2, `draft:16`)

**Closed for the modelled edges.** The intact sources do tell apart a post-move reliance reading from a pre-enactment condition, and they favour reliance:
- **§7.6** (`architecture.md:637`) limits the enactment condition to promotion, restoration and cutover. Ordinary non-NATIVE reparenting isn't on that list.
- **§19.1** (`:1228`) sends the "new acceptance" sentence to "§19.4, 'after promotion'". That passage (`:1250`) is about later reliance: equivalence, a residual acceptance, or a new legacy acceptance.
- **The accepted A11 model** (`a11_model.py:280-317`) has no acceptance input for any non-NATIVE destination. Only the NATIVE branch reads `acceptance_of_T_new` (`:309-316`). Its cases admit released LEGACY→UNGOVERNED and unreleased UNGOVERNED→LEGACY with no acceptance at all (`cases_a11_model.py:453-464`).
- **§19.2** (`:1232`) already makes native reliance on legacy content provisional until an import exists. So the reliance reading adds no new authority.

The draft also keeps promotion and restoration separate: "Keep §7.6 independently in force if this carrier also promotes or restores a subject." The SD-191 extension is withdrawn, and the internal contradiction I flagged before (`:8` against `:18`) is gone.

Remaining limits on the closure:
- **(a) LEGACY(p)→LEGACY(q) isn't modelled.** The model has one legacy constant, `L = "LEGACY(7.2.1)"` (`cases_a11_model.py:55`). The reading reaches the draft's own baseline edge only by analogy: the string comparison would treat it as a cross-mode, release-required edge, but no case runs it.
- **(b) The trigger for a "fresh import" isn't guaranteed by code.** Tenure is keyed on `(scope_identity(own terms), kind, mode)` (`state.py:736-737`), and `scope_id` hashes only a subject's own declared terms (`view.py:357-358`, `:421-424`). Reparenting a part therefore ends an endpoint's tenure only if that endpoint's own terms change. The draft's new line at `:31` correctly stops short of positive evidence for the unchanged-endpoint geometry. But "do not broaden positive evidence" doesn't say whether such a move is refused or admitted. Under the reliance reading, admitting it would leave a protocol-p import vouching for bytes now governed by q. This needs to be explicitly fail-closed, or decided.
- **(c) "A11 cases 9–14" can't be checked here.** It doesn't match the in-file order. Cite the cases by name.

## 2. The new detailing: defects found

1. **Root and mover (`draft:27`).** This answers the prior finding 6: roots come from changed membership, descendants on unchanged parent links are covered, and demotion and destination promotion are handled. One gap: if a source or destination changes mode at subject level between the record's admission and integration, the draft doesn't say whether that is REF_TARGET at integration or a staleness/new iteration.
2. **Release versus destination containment (`draft:30`).** This resolves the prior finding 5 tension: approval equals the moved unit's exact region, and containment is used only for routing. That fits `_routes` and `_exact_subject_scope` (`legacy_release.py:69-71`, `:146-152`). The draft still needs to state:
   - **Which side the exact region is read on.** It should be equal before and after, as in `:150`. A move that also re-terms the moved unit then fails, and the draft should say that is intended.
   - **How releases map to roots.** It isn't defined whether there is one release per root, or one release whose `units` equals the root set of one source→destination edge. A release naming `{p, u}` for a root `p` is also unaddressed. "Declared unit IDs" combined with "do not equate byte-identical scopes" suggests a refusal, but the draft should say so.
   - `_descendant_routes` correctly excludes the root's own changed `part_of` (`structure.py:142-143`), so the descendant binding can survive a move. No defect there.
3. **Reason mapping (`draft:28`).** This now matches the model for STRUCT_MODE_MIXED, REF_TARGET, ENACTMENT_FRAME and ENACTMENT_RELEASE. Two gaps remain:
   - **Domain change.** The draft maps it to SCHEMA_UNSUPPORTED, which matches current code (`structural.py:187`). The accepted model returns STRUCT_DOMAIN_RELEASE (`cases_a11_model.py:465-470`, marked "fail-closed under SD-111"). The divergence should be disclosed against C36.
   - **Gate and precedence.** Which gate checks wrong from/to and wrong frame matters. If the record is refused before append, integration sees no record and reports STRUCT_MODE_MIXED, not REF_TARGET. The draft should state the gate and the precedence order (the model's order is at `a11_model.py:288-303`).
4. **Signed ruleset inheritance (`draft:29`).** This closes the prior findings 1 and 2: a distinct system ID, fail-closed unknown systems, and historical predicates. The site list should name the admission engine and ledger schema explicitly. Fixed-ID checks occur in 13 files, 29 occurrences, including `engine.py:1313`/`:2279`, `schema.py` and `modes.py`. Two further sites embed the system string into context values (`workflow.py:1665`, `execution.py:74`), so a new ID will change evidence and execution context. Prefer one capability predicate plus a test that no `== L8I_RULESET` comparisons remain. The draft asks for "confirmation for reusing this activation pattern", but that request isn't in the decision list.

## 3. §7.4 frame existence

**This is a further owner decision, not settled detailing.** By §7.4's text (`:629`), only the enactment condition is excluded from frame existence, and §7.6 defines that condition as promotion, restoration and cutover. §8.3 step 4 (`:658`) lists "no mode mixing without its transition and that transition's conditions" as a structural check, separate from the enactment condition. For moves into NATIVE (unit cutovers, `:1258-1267`), the transition conditions are already enactment conditions. For ordinary non-NATIVE moves the text doesn't say so.

There is strong support for harmonizing:
- A11's later, specific text requires the record in frame `id(X)`, acting "at the integration that carries it" (`:633`, `:1226`). Reading §7.4 literally would make that impossible to satisfy.
- The model labels the non-NATIVE frame and release failures `ENACTMENT_*`.

So treating the cross-mode geometry as a prospective operation, with the signed transition and release checked at final enactment, is the coherent reading. But it widens what §7.4 excludes. It should be listed as a confirmation item, limited to legal edges with every non-carrier refusal kept. The draft currently presents it as detailing (`:28`).

## 4. Questions for the owner or stakeholder (D1 and fixture activation stay pending, as you set)

1. Do you confirm that §19.1's "needs an acceptance of its new triple" is a post-move reliance rule for every non-NATIVE edge, including LEGACY(p)→LEGACY(q), which the model doesn't exercise?
2. When a cross-mode move leaves an endpoint's own-terms tenure signature unchanged, is the move refused, or is the endpoint's reliance re-judged? If re-judged, by what rule?
3. Do you confirm that, for legal non-NATIVE unit edges, §7.4 frame existence excludes the step-4 transition and release conditions, which are then checked only at the carrier's integration?
4. For the move route, does a release name exactly the root set of one source→destination edge, or one root each? Is a release whose units include a covered descendant refused?
5. Is the domain-change code SCHEMA_UNSUPPORTED (current code and SD-111) or STRUCT_DOMAIN_RELEASE (the A11 model)? This needs checking against C36.
6. Is reusing the SD-196 signed-genesis activation pattern for a new system ID approved, with upgrades left to `RULESET_ADOPTION`?
7. Pending, unchanged: the D1 subject-level legacy bypass and fixture activation. Note that a demotion out of LEGACY(p) needs a whole-subject release under §19.1, while a subject-level protocol switch doesn't. That asymmetry adds weight to D1.
