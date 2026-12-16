# SC-COVER-1 coverage repair for I2 and SD-268(a)

**SERIOUS CHALLENGE open.** On `ssds-rules/4`, a minimum-basis review can support a part and its item after a judged member changes or returns. Three signed histories exhibit this. In the third, even a fully resolved whole-file covering entry retains its revision when anchor markers restore a deleted member.

**Status.** Accepted for build under SSDP 7.2.1 by stakeholder item 169, SD-329 and SD-330. This candidate specifies the rule and applies the recommendation to the *derived support* of already-admitted `/4` reviews. Independent falsification of this exact text, the production build and signed repair qualification are open. Catalogue §5.5 is co-affected. Signed Admission accepts dependent plan-acceptance records both before and after restoration on the strength of the same misqualified PASS. This proposal carries no disposition of SC-RR-CONTAIN, SC-F-REBASE-REVIEW-1, L10 or G2.

## Owner and scope

Baseline `b2ed7815ce87ef32043147c4cfc987da3915c112` on `codex/a22-build`. The owner is I2, blob `41457e2fae268820e52a76c82e650332a3e22dfe`, with the workflow decision record, blob `34adb6fbfc4b5c5f5c71b35e808f70f05d0babbc`, items 145 and 146, SD-268(a,c) and SD-274. SD-244 governs the coverage minimum for passing transformation and integrated `ITEM` reviews. SD-314 specifies the `EXACT` class of the output entries and separately routes the existing class-enforcement defect to Admission. This candidate changes the evidence needed for indirect coverage. It preserves `W` and its authors, the frozen `/1–/3` rules, adverse-review standing, subject judgments, and the A22 route and waiver policy. [I2](../../workplans/active/SSDS-8.0-G2-INTEGRATION-DESIGN.md), [workflow decision record](STAKEHOLDER-DECISION-2026-10-13-SSDS-8.0-WORKFLOW-LAYER.md).

The rule uses the catalogue, blob `f3be9c40b4dfd368388d7a363599f23084a81716`, for §1.3 selector resolution on admitted tree bytes and structure, §1.4 effective geometry, §1.5 normalized content identity and §5.5 support. It uses the Manual, blob `2a68b0b2a96ce116101913c7e6e974ed117dfbf4`, for §5.10(b)'s work scope. Implementation bindings at the baseline are `TreeView` (blob `efbcf03211e13f59644a0bdfcc8ba9253cdb361c`), `Judgments._target_work` and `_transformation_work`, and `Workflow` (blob `726e441dab5d6ce9dae9d89b24fe0333dabd9a67`). A fresh reader should examine `TreeView.inside` and `region_contains`, `TreeView.cid`, `content.lines.normalized`, `content.resolve.resolve`, `Judgments.same_work_content`, and the coverage and currency call sites below. [Catalogue](../../orchestrator/docs/ssds-8.0-mechanism-catalogue.md), [Manual](../../orchestrator/docs/ssds-8.0-architecture.md).

## Proposed owner wording

Replace I2's **Coverage reads containment** interpretation for `/4` with the following and carry the reading to SD-268(a). Keep SD-268(c)'s admission-position rule.

> A passing work review covers each piece of its judged work through an output entry at that piece's exact revision, or through a containing output entry of known extent. For indirect coverage, the revision and its resolved terms must account for the judged extent. A declared membership link locates a candidate container. A missing, malformed, ambiguous or otherwise unresolved selector supplies no extent.
>
> A piece the work deleted has no output extent. A containing entry may cover its deletion if the same work supplies a resolved before-image within the containing scope and its judged result establishes that the piece is absent across its selector's lookup domain. Keep enough information to test that absence in later states, including after removal of the dead declaration. A unit that returns, or whose absence can no longer be established, loses the deletion witness.
>
> Read the initial coverage in the state where the review was admitted. For a transformation, compare `W` under the governing frame's one structure and retain the kind and domain guard for the content it judged. For a review of an integrated item, its target still fixes `W`. Current support also requires that each relied-on witness holds in the evaluated state. A later state cannot supply missing evidence for the original admission. Previously admitted `/4` reviews may lose derived support under this rule. Their records, recorded admissions, targets and answer bindings remain readable.

### Detailing

1. **Choose the historical state and pieces before looking at entries.** For an integrated item use the signed target state and its scope-specific `W`. For a transformation retain the direct check of the fixed `W(id(X))` and the existing SD-268(a,c) same-work comparison before using indirectly covered `W` in `D_p[X]`, where `p` is the trial or recorded admission position. The change selector and before-images must come from the same work owner as `W`. Ordinally later unrelated integrations cannot establish a deletion for that work.
2. **Witness for a present piece.** At the historical state, bind the covering unit and revision, participating resolved terms, and the judged piece's historical terms and extent. The piece's effective region must be accounted for by measured spans of the covering terms. Covering terms may collectively account for the region. Use the resolver and effective geometry rather than transitive declarations or region boxes. All judged terms must be accounted for. A partly unresolved judged composite requires a direct entry unless each missing term has its own deletion proof. Unused terms of the cover confer no credit. `ssds.unclassified` only measures bytes it owns and supplies no indirect witness. Pins supply no tree extent. A resolved zero-length file has an identity at a path, so it requires explicit path coverage.
3. **Witness for a deletion.** Use the last qualifying transition of the target's own work from a resolved effective member to verified absence, followed by uninterrupted verified absence through the judged state. If the piece returns before that state, an earlier deletion is no longer the cause of the judged absence. In a transformation this includes the frame's own change and the selected retained work. Project the candidate and its before-image through the same structure for the frame contribution. The before-image extent must lie within the same covering selector's measured before-image. In the judged result, the covering revision must bind the *whole search domain* of the historical selector. For heading and anchor lookup that is the governed file. For physical file deletion it can be the governed prefix with a proved missing path. A whole-file term for a different file or a resolved heading beside an ambiguous heading provides no such evidence. A scope declaration removal alone, repartitioning, an ignored path, a mode the selector cannot read, an analyzer error, multiple matches and malformed anchor syntax cannot prove deletion. Use the actual selector owner to distinguish no match from these cases. Start with the cases the owner can prove and require a direct entry for other cases. In particular there is no symbol deletion credit from a bare `None` returned by the analyzer.
4. **Recheck existing indirect witnesses.** Use the evaluated frame for pending transformations and the evaluated integrated view for the part or item discharge. A passing cover must still hold in its normal basis role. For a present piece re-resolve the historical selectors over the evaluated tree, require measured containment, and compare their normalized extents relative to the participating cover terms together with the governing kind and domain. Use a path and term-relative coordinate, so directive-only changes outside the measured extent and ordinary byte-preserving rescopes do not fail merely by shifting raw byte offsets. The piece's current identifier or new selector spelling need not match the historical one. For a deletion re-read the historical selector against the current lookup domain, including when its declaration is gone. Also reject a live effective region for the same unit or a continuation in its admitted rename lineage even if that unit now uses another selector. An unrelated declaration by itself conveys no lineage. A malformed or ambiguous continuation leaves the witness unproved. Use the existing lineage and geometry readers. This is a head-relative support check and introduces no loss latch.
5. **Evaluate a review as a whole.** Each judged piece needs at least one historically valid witness that still holds, with ordinary record support, independence and any extra predicate attached to the same passing review. Alternative entries within one basis can each witness a piece. Two reviews that individually fail the minimum cannot supply one qualifying review. A later head can invalidate a witness but cannot turn an invalid historical witness into a valid one. Previously admitted defective `/4` reviews get the same derived predicate as newly admitted ones. Keep old signed receipts as evidence of the old decision. A deterministic replay of the corrected reader evaluates each prefix using only that prefix's data. Record IDs and signed historical decisions need no migration. Branch on the ruleset of the review's admission for historic coverage and review support. Branch on the ruleset of the evaluated position for A22's routing and brief policy. Use the next derivation cache identity for the repair, with the wire schema unchanged. Keep the exact-entry fast path. Share fixed-state work selections, before-images and selector results across the coverage checks on a prefix. Bound any reuse of current observations to the evaluated frame or integrated state.

A containment-only change using `region_contains` removes the initial bypass and loses the accepted dead-member removal case. Requiring all reviews to name every exact judged piece has the same failure and loses the positive rescope and rename cases. Keeping provisional exclusion leaves the signed false discharges reachable. Retaining the recommended proof preserves the positive cases while requiring exact output evidence where indirect coverage is unproved.

## Consumers and recovery

- **One coverage owner.** Build the content observations from the existing resolver and normalized geometry. Build the work history observations from the existing `Judgments` selection. Share the minimum and witness validity across signed Admission, discharge, item terms, reviewability and the brief.
- **Current record dependencies.** Catalogue §5.5 reads `sat(record x) = current(x)` in S2. A consumer that cites a PASS can retain current support even if the same PASS is barred from discharging its own work. The signed dependency history confirms this path. Resolve the S2 boundary with §5.5's owner. The recommended reading is that a failing `/4` work-review coverage guard contributes `F` to the review's S2 current support and consequently to current-record dependencies. Preserve the distinct `base`, standing and identity reads. The same guard should explain loss in `object(record)` and feed recovery even when every explicit basis entry still holds. Derive the guard from tree/structure and exact history or frame inputs before using any same-state support values. In particular, `Judgments._item_scope` currently reaches `Workflow.historical(...).item_of_target`, which resolves through item identity, prior integrations and producing context. Reuse the identity path already reached by `Support.base → Judgments.nonind → judged_authors` for work. That path finds items by acting unsuperseded accepted work keys and reconstructs the target owner from integration bindings. It reads structural partition sizes, without deciding their current discharge or readiness. Keep guard evaluation off the general S3 route path and prove strict prefix descent wherever a historical check needs support values. If that boundary cannot be realized with the same authority, reopen the design before the production build.
- **Minimum and reviewability.** `Admission.review_minimum_codes` uses the historical minimum and the witness at the trial state for PASS, including an integrated target whose fixed state predates the request. A failed minimum uses `REVIEW_BASIS_MINIMUM` when ordinary basis checks pass. `Workflow.item_review_coverage` lists only exact entries that jointly meet the same rules for the fixed target and current state. It feeds the brief, carried review guard and A22 route 4 for each uncovered piece. Explain the lost piece and witness in a re-review brief even when the existing stale-basis list is empty. Keep direct and indirect alternatives distinct per piece. The `EXACT` tests in this proposal don't qualify the separate SD-314 enforcement gap.
- **Integrated work.** `Workflow._qualifies` and both `Items` review terms apply effective support. If an integrated item has an old passing answer that loses its witness and a valid replacement basis exists, feed the loss to the existing row 2(a) `REVALIDATE` route. This is necessary even if `Support.judgment_lost` reports no stale basis entry. Keep the qualifying-sibling challenge wait and S-45 precedence. Where no valid replacement for the fixed item target exists, A22's route 4 already supplies the principal decision once the parts are done. An open integrated part takes its own ordinary recovery. Prove that the part route can reach a fresh iteration without treating its past integration as pending.
- **Pending work.** Feed review witness loss into `Workflow._review_revalidations` and `Items`' principal-only candidate end. A qualifying current sibling suppresses the loss route. A replacement passing review can use admissible exact entries of the current equivalent frame. When `W` really moves, I1's end 9 still applies with its existing precedence. If signed fixtures demonstrate a reachable still-equivalent pending frame in which no review basis can be admitted, stop and resolve that pending lifecycle at I1/I4 before approval. No item-level route 4 is assumed for a pending transformation.
- **Integration and offers.** Inspect `Admission.review_codes` and `Dispatcher.integration_due`. Both currently combine a work-sameness search across reviews with a discharge check. Admission's offer-merit search also uses raw frame currentness. An uncovered review must supply neither integration support nor offer merit for another review's discharge. Check the conjunction on the actual qualifying review used for each decision. Preserve the existing cause precedence (`STALE_RETAINED`, `OBLIGATION_PREDICATE_UNMET`, then any `REF_REVIEW` for offer merit) on its corresponding condition and preserve the `/1–/3` outputs.

## Signed falsifiers and acceptance matrix

The baseline receipts below are scratch evidence. Across the two original histories, the production reader admitted the minimum-basis part and item PASS, accepted the later absorption, and reported the affected part and whole item `DISCHARGED`. A wider-basis control has an independent stale `EXACT` entry on `ssds.unclassified`. It reopened the part, while the item's review remained supported. This control isolates the coverage defect from ordinary S2 currency.

| Case | Baseline observation or acceptance discriminator |
| --- | --- |
| Duplicate container heading | The outer selector has multiple matches and measures none of the changed member. Signed scratch Admission at schema 1 accepts the part and item PASS. After editing the member the outer revision holds while both remain discharged. A candidate must refuse a fresh minimum consisting of this indirect entry and cease using the historical PASS for support. |
| Partial composite `[A, B]`, ambiguous `B` | Resolved `A` fails to bind the deleted member's lookup domain. Signed scratch Admission at schema 1 accepts the earlier verdicts and the restoration. With minimum bases the two part states and item are discharged. Require both fresh rejection and historical loss on replay. Keep the independently stale basis control. |
| Whole-file cover with marker-only restoration | At schema 1, a worker deletes the member's selector in its result. Part and item PASS are admitted and the input foreign revision restoring just the anchor lines is absorbed. The covering revision is still `sha256:0fc7bfbd4b7c8bda0f63b0285419b9ce3c8474ee769ce13111abe1168c526205`. The historical member resolves again, raw review currency is `T`, and both parts and the item stay discharged. The corrected candidate must admit the valid absence witness first and subsequently stop it from supporting either PASS. The three item-level failures also reproduce with signed schema 2 activation after the transformation reviews. Whole-file revision equality alone fails this test. |
| Valid indirect cover | Exercise A22-1, A22-2, A22-7 and A22-11 through signed Admission. Rescope, rename, live-member declaration removal with bytes still covered, and genuine dead-member declaration removal with lookup absence maintained must continue to admit a current replacement from the brief. Restoring a dead member by a renamed or rescoped live continuation invalidates its absence witness. |
| Current-record dependency | A signed schema-1 plan acceptance citing the item review via an `EXACT` `record` entry remains current after marker-only restoration. Admission then accepts a fresh signed plan acceptance with the same dependency. Both work discharges still hold. This establishes the §5.5 support edge and step-6 reach. The fixture does not use the dependent record to make a new plan obligation discharge. |
| Additional resolver controls | Separate zero matches from multiple heading/symbol matches, missing anchors from malformed anchors, genuine missing files from unreadable or no-longer-governed files, and unresolved effective geometry from genuine deletion. Include an unrelated deletion and reappearance under a surviving alternative selector. Exercise a partial composite whose unrelated term is unresolved but whose resolved term fully measures the specific present member. |
| Recovery and replay | Use baseline-signed receipts as input to the corrected reader, with a digest check on the exact same chain and objects. Compare keys, bindings and receipts, replay at the relevant prefixes, and assert the change in support. Independently sign the new cases under the corrected reader. Exercise the three item outcomes, pending re-review with a newly admissible exact basis, an open challenge with a qualifying sibling, and two passing siblings where only one could otherwise satisfy an offer-specific predicate. Sign a dependent support record using `mode: record` on the PASS. A corrected reader must cut the failed support edge and a fresh request relying on that edge must fail ordinary step 6. On the same chain check that standing and identity retain their distinct meanings. |
| Compatibility and closeout | Execute the fresh-refusal, restoration and recovery cases at schema 1 and activated schema 2. Verify `/1–/3` answers, discharges, receipts and replay remain frozen. Discriminate dropping each of historical qualification, effective extent, work provenance, lookup domain, current absence, same-review conjunction and loss routing. Re-run A22, integration, brief and affected regression modules and fitness before the full suite on the frozen candidate. |

Logs under `scratch-l9-2026-11-20/manual-contain/done/`, with SHA-256 digests:

- `50-codex-sc-cover.log`, `e4d09aac6f74f3b5664dce100f960132946c8b2c8be4fa3ceb63e21713dd0e91`. Initial schema-1 run, duplicate-heading result and wider-basis partial observation.
- `51-codex-sc-cover-followup.log`, `d561819c51915d74ab9d11caf320bb3b52f97169558f59a59650b62955242577`. Both schema-1 partial controls from Stage 4.
- `52-codex-sc-cover-anchor.log`, `992ba011723270eecf501bdfd206e9473bde97baaf5ffb385b5db6ea92cab416`. Two passing baseline cells in 21.471 s. The first cell exercises real Content Model normalization. The second signs the partition, work, transformation reviews and item PASS and submits a marker-only foreign change. The fixture is `test_codex_a22_sc_cover_anchor.py`, digest `ce27713e137cb261b95b17de12c36b0e2ffa4e61052dc5b0f60d05ff3b76d9c0`.

- `53-codex-sc-cover-schema2.log`, `0a633feddbf80e555a9ddfa528a0fd7d2ea1b3aa2be036fb883290a915fa43c5`. Three baseline controls passed in 89.153 s. The signed activation precedes the item review and subsequent failing read. The part work and its review precede activation in these cells.

- `55-codex-sc-cover-dependency.log`, `45d733bbdc481102a0c6bb0e83cad9e5491e6d80546b5502d20a6fd2904d1021`. One signed baseline cell passed in 25.801 s. It holds the product and test tree at the baseline and adds the two dependent acceptances through the same scratch engine.

- `56-codex-sc-cover-replay-explicit-ref.log`, `481c239dd182022ab55d6a14dbe57f22a00f296903d007bc73499490410b9cc0`. Four signed baseline cells passed in 119.536 s. Each product and ledger bundle was read back independently. The authenticated entries, signatures, objects and observations at the captured prefixes matched the original scratch fixtures. The early-activation anchor fixture signs its partition, transformation reviews and item review under schema 2. The first archive run, `54-codex-sc-cover-replay.log`, `68c531f34801d5786b933a67998e00e4ff07e335ea0f52ef13a7e15057144953`, reached all four expected baseline trajectories and failed during mirror transport of the ledger ref. The retry explicitly exported and imported that ref on the identical production and test tree.

Each of the following directories under `manual-contain/done/` holds the local `product.bundle`, `ledger.bundle` and `evidence.json`. The manifest verifies the bundle hashes, authenticated chain and baseline observations at the two captured prefixes. During the repair, both were found to include the absorption. Requalification below uses the position of the signed item review for its earlier observation. These inputs can drive a corrected reader without asking that reader to admit the original reviews again.

| Fixture directory | SHA-256 of `evidence.json` |
| --- | --- |
| `sc-cover-replay-Duplicate-wcgmvawq` | `4058598dd310cea784f76d0d9027a182857eacac8674b0ef35fa18db05bf4ad6` |
| `sc-cover-replay-Partial-sp7lsxze` | `01a1d3cb40532e689ecd5722db9cfaaf3df4366f5fe8f5eff16cef3a1a396ffa` |
| `sc-cover-replay-Anchor-36uu8rbo` | `be704baf5efe519b4daf572a8a57ac5236b37756886f5e036437a69cbb8d0b63` |
| `sc-cover-replay-AnchorEarlySchema2-1n5uspek` | `654140d57a7181d02697155e2564d212c1518b4e377f7055c223922107661a71` |


## Build qualification

Stakeholder decision checkpoint `82deffd4a99b5702871c9ed92b14deeb63a02a32`. The product tree under review is
`c0a5695164caea19784cf3410c0a14cd6b161e9d` with cache identity `ssds-derivation/35`. Signed qualification
at `00d99cc3260fbca9f16ea93d5ffb738459d9c860` and the follow-up witness test at
`1ece1cf39e7b6fc9e40e49c1256db17046503c49` add only tests to that product tree.

| Evidence | Outcome |
| --- | --- |
| Fresh signed Admission and current record citations | Seven tests passed. Schema 1 and early-activated schema 2 each refuse the weak heading and partial-composite basis and admit a direct covering review. Both schemas admit the legitimate anchor deletion reviews, then cut their support and the dependent plan's record support on marker-only restoration. A fresh current-record citation is refused `STALE_BASIS`; standing and identity controls are admitted. The affected part has a ready budget-spent decision and its past integration stays recorded. |
| Authenticated cold and warm replay | All four captured chains verified against their originally signed objects. At the signed item review's own prefix, the two valid anchor-deletion fixtures still discharge; by the final prefix they reopen. In the original duplicate and partial histories the affected part and item are open at both tested prefixes under the corrected reader. |
| Positive controls and compatibility | A22's dead-declaration removal passed under schema 1 and activated schema 2. The concrete `/1`, `/2` and `/3` controls passed, as did the selected both-schema byte-preserving rename and live-member declaration removal recoveries. |
| Component and workflow regressions | 35 fitness, 31 Content Model, 12 review-routing, 3 offer-merit and 14 gate-core tests passed. Five repository consolidation tests passed at the owner-record checkpoint. The first legacy regression selector targeted a non-test mixin; the concrete legacy rerun corrected that selection. |
| Revalidation and A22 route 4 | Four tests passed. Moving anchor markers between identical spans holds both covering and member revisions. The two part reviews remain current on their direct entries, the item review loses its indirect witness, a human-held revalidation is ready, and a new signed direct review discharges the item. The retained-work controls also confirm route 4 when all parts are done and no admissible basis exists. Both trajectories passed at schema 1 and activated schema 2. |
| Focused mutations | Three product mutations in isolated code copies were rejected on the replay assertions. Removing the S2 guard left a review current after its discharge failed. Omitting historic-selector re-resolution kept the anchor-restoration item discharged. Restoring membership as proof kept the duplicate-heading history discharged. The first mutation transport attempted a read-only temporary root and ran no mutants; the retry used scratch storage. |

SHA-256 bindings for these logs in `scratch-l9-2026-11-20/manual-contain/done/`:

- `59-codex-a22-signed-repair.log`, `5d2292b4a429a7ffff1b7ba9f4be42915f3dcc49f1db216fb09631e6913e061a`.
  The initial marker cases proved support loss and stopped at an incorrect expectation of immediate re-dispatch
  after the part had spent its entire budget. The rerun checks the existing principal decision.
- `60-codex-a22-assert-replay.log`, `f2e9116ba9d43ee53e4f779c6df846f0bf10d5e7cbfe36222c7a0f9eadf0c0b8`.
- `61-codex-a22-repair-regression.log`, `b73069b9a27eee07ea6d78bdfafcb35e7b851e6f01d47d1f8ba9caf8f77ac742`.
- `62-codex-a22-repair-mutations.log`, `36f4eb86be81e6352439bbf188dd5064a4eac5fddcaa1184cf79ad65deb00caf`.
- `63-codex-a22-repair-mutation-retry.log`, `408f0229821fc495c44e12ff8bec30ca0c92004d96c238007a68d37e3edd8f9d`.
- `64-codex-a22-witness-recovery.log`, `dff973cf1ae936e912b82dfc0da2d98f133310f54ffbd4673a8f8379f8c43309`.

A missing lookup can serve as indirect deletion evidence only when its owner distinguishes absence. The built
anchor absence reader supports Markdown, HTML and parseable Python, with a separate physical path-absence case.
Other anchor syntaxes require direct evidence where the reader cannot prove absence. The Python symbol reader
distinguishes no match, ambiguity and parse failure using the same definition extractor. The work-review loss,
normalization and dependency claims above concern real derivation and Admission in synthetic signed scratch
fixtures. No deployed behavior or scientific result was evaluated. The full A22 suite and exact cross-family
review are still owed. This receipt is a bounded implementation checkpoint.

## Review handoff

Independent reviewer requested by the stakeholder is Claude Opus 5.5. Falsify the exact owner wording and detailing together. Try to find either a surviving false discharge or a newly stranded admissible review. Prioritize the last-work transition selection, the preserved positive absence and rescope cases, raw versus normalized coordinates, a marker-only change in a different location, recovery of an already-answered obligation, the offer-specific sibling distinction, and the S2 dependency edge without a same-state S2/S3 cycle. Check both scopes of coverage with the actual frame owners. Report serious challenges first and distinguish desk evidence from signed repair qualification.

The exact candidate received a scoped [NO-PASS from Claude Opus 5.5](SC-COVER-1-REVIEW-E6474A43-CLAUDE.md). The implementation and evidence defects are recorded there. A22 stays before freeze. Its three baseline trajectories and the stage-4 control concern synthetic signed scratch software inputs. The build qualification above binds the corrected reader separately from the baseline observations.

The [second Claude review](SC-COVER-1-REVIEW-D3E381C7-CLAUDE.md) passed the scoped source repair
for uninterrupted absence and the original admission view. Four baseline-signed replay chains and four
fresh signed cases passed under the identical source at `8a4760ba` with SHA-256
`ac6c987365c2e78a506e14366593e82eb3ed2f6afb2d0d57925f7d0aadbaa903` for
`done/65-codex-a22-opus-followup.log`. The separate signed `/34` receipt admitted during restoration
remains recorded at position 16. The reader at `e07d8381` leaves its current support false there and
at position 18, after the markers are removed. Cold and warm replay agree. Archive
`done/sc-cover-replay-AdmissionGap-q3orj6gn/evidence.json` has SHA-256
`84a971e65d7e5e8c23ca67682655e3cce7c91d2d444b21d3363cfd1b6665d7b6`. The SHA-256 of
`done/66-codex-a22-admission-gap-replay.log` is
`1c1b793fca1e072c2c68a057a594e32b3cbad194237bc3be63730e42cd23612a`.

**SERIOUS CHALLENGE SC-A remains open.** The [third Claude review](SC-COVER-1-REVIEW-827214F8-CLAUDE.md)
returned a scoped NO-PASS on the follow-up frame isolation at production checkpoint `e07d8381`.
The I2 boundary between admitted lineage and relations in the evaluated pending frame needs the
stakeholder's decision. Freeze remains held.


The stakeholder approved the I2 frame-lineage reading in the follow-up to item 169. Retain admitted rename
history through the position read. For `REPLACES` and `SUPERSEDES`, the fixed check reads the original
admitting view and each current check reads its own evaluated view. SC-A stays open for implementation
qualification. See [I2](../../workplans/active/SSDS-8.0-G2-INTEGRATION-DESIGN.md).

## Owning-view qualification

The implementation at `0a52acd9afba7ef69d8987473c04ca052de49a05` implements the approved I2
reading with derivation identity `ssds-derivation/38`. The [independent Claude Opus 5.5 review and
signed verification](SC-COVER-1-REVIEW-0A52ACD9-CLAUDE.md) found no serious challenge in the source
delta and exercised the SC-A counterexample at signed Admission. The byte-identical reviewed
production subtree is `acda943641b854afc9b83f3a7c1eff0e4b2e3785`.

The scratch controls exercised offer merit and current coverage on two different signed reviews,
a section that cannot prove file-wide absence, and a malformed anchor with an exact-basis control.
The zero-length case passed with the independent empty part integrated before the file-writing
part. This isolates the judged zero-byte extent from a separate retained-work question. An earlier
version that integrated the file-writing part first submitted an insufficient review of the second
part and was refused; that outcome stays in the scratch logs.

Seven single-discriminator mutations failed their expected checks on `a6f5bb54`: original
admission, measured extent, deletion provenance, lookup domain, rechecking absence, same-review
offer qualification, and pending loss routing. Evidence `done/83-codex-a22-mutations.log`,
SHA-256 `c6e8c71ce2edd2c74d1fda6e1d2652bbbc26c49b3c2c16bc972ec8afef7aa752`. The scratch
mutant outputs identify each deliberate source variant and the failed assertion.

The SD-323 RecordedAuthor dispatch test is an inherited qualification failure. It passes on
`1360dfc7`, fails on `1b25604c`, and fails on the A22 candidate. The first failing baseline's
`ACCEPT(s1)` is WAITING on no eligible judge. The named holder is among the authors, and an
unresolved input to the producing session adds UNKNOWN to the authentic attestation closure.
The fixture permits fresh-agent acceptance and names no independent human acceptor. Earlier
checkpoint logs are `done/73-codex-a22-sd323-baseline.log`, `done/74-codex-a22-l9g4-baseline.log`,
and `done/77-codex-a22-sd323-diagnostic.log`. This finding remains separate from SC-A and from
any branch integration authority.

The candidate for the full qualification run is `93dc9204b532e1142d0861593bb483f987e390ec`.
The candidate binds the exact implementation and test tree; subsequent handoff evidence carries
no runtime differences. The full suite follows the dedicated serial scratch worker. An inherited
failure still blocks integration qualification.

The pinned candidate passed 36 focused tests in job 84, including the complete SC-COVER-1 module
and the frozen /1, /2 and /3 controls. Log `done/84-codex-a22-final-focused.log`, SHA-256
`262e6cbfad2be81988f2251034d58ebe51ce2c35674957604ad6f98e5a3a5ec2`. The dedicated offline
worker began the full suite at 20:57 CST on December 14. It binds the same commit in
`scratch-l9-2026-11-20/l9g4/full-a22-93dc9204/summary.txt`. The result is pending.

## Full-suite result and repaired module rerun

The offline full suite on frozen candidate `93dc9204b532e1142d0861593bb483f987e390ec` finished
on December 15, 2026. It ran 5,503 tests in 297 modules, with 11 skips, three expected failures
and one error. The sole error was the inherited `RecordedAuthor` dispatch failure in
`tests.ssds.test_gate_slice2b_repair`, also reproduced on the exact SD-323 baseline
`1b25604c9d9b4a7d4b3303af9895ea2077cc279a`. The original runs and their failure logs are retained.

Each frozen candidate was exported to a separate temporary checkout. The only substituted file
was the final reviewed and verified SD-323 test fixture from `df2c8c723b4f275928e71f3c004d9189c5bd2530`.
The old and replacement file blobs are `4d73a3716cc3bdd79e6fef89947e02101609b53f` and
`a166fecad3fc593b72539b2ef750bc68a7e92a1c`. All 16 tests in the affected module passed on each
production tree. The A22 rerun took 502.290 seconds. The SD-323 rerun took 501.067 seconds.

| Retained evidence under the scratch directory | SHA-256 |
|---|---|
| `l9g4/full-a22-93dc9204/summary.txt` | `d1007bbd4f4cdef0889504c1c4b84319ca039d6e92dc494c9dc2a6642b358353` |
| `l9g4/full-a22-93dc9204/tests.ssds.test_gate_slice2b_repair.log` | `a73a03f2b9c44edf79e975dbf4c14168f593c855c1e2c8e3bed8a35a5b93d3b1` |
| `manual-contain/done/98-codex-a22-sd323-full-module-overlay.log` | `d73f1df38c85ca838b31a45e8029e65bda59a08a045c435b4a1e000e5c6b5c7e` |
| `manual-contain/done/100-codex-a22-suite-handoff.log` | `f0f2495504fdc7017a34f40c630723c26b0152ad10ed8947a1aaadc95f6e6c2a` |

The verification compared the module inventory and raw result logs on both frozen trees and
matched the complete 16-test inventory in the repaired reruns to the original failing runs.
Each rerun is paired with the corresponding original full-suite evidence. The test fixture
remains on a separate scratch branch. The handoff reserves integration of L9g.4, SD-323 and A22
as separate stakeholder decisions, in that order. L10 follows integration under the accepted plan.
