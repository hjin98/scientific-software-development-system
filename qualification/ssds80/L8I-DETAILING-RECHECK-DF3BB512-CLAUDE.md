# L8i Claude detailing recheck of 108b2ba8

Reviewed artifact at gate-lift plan revision 162 under SSDP 7.2.1. The operator verified commit `108b2ba8ce324c944d3f18337f0b75d0c7dc12c7` and draft SHA-256 `df3bb512fe2eb7e83a5d6e499040f32db65b18a4c4b2957380182b4b3052b97f`. The reviewer worked against a read-only source archive through the configured Claude CLI. The following is the review body.

**Bounded PASS.** Revision 162 closes M1 from the 32DF7B40 recheck by removing the rename exception entirely, and it now requires both the uncovered and the mixed-source refusals as separate cases. I found no new material finding. Closed findings, N1 included, are unaffected and I reused them.

## Points checked

- **Rename exception removed for authorization only: met.** Line 17 now requires the release to "name A itself as a currently effective part" and says "no lineage relation transfers release authority to another unit ID." Neither the structural `renamed_from` classification nor the history locator's `renamed_from`, SUPERSEDES or REPLACES edges can substitute. No "validated lineage" wording is left: the grep shows "lineage" only at lines 17 and 55, both in this refusal sense.
- **Tenure classification unchanged: confirmed.** `tenure_starts` (`structural.py:184-203`) and `restored` (`frames.py:212-229`) are untouched, and the draft says "No change to those readers is required." Under that code, a returned A that is a former subject absent at the head is a tenure start through its own ID (`src not in head.units and src in earlier`), whatever `renamed_from` says. A `renamed_from = ["B"]` pointing at a head part also marks it as a promotion. So all three alias cases still reach the enactment owner, and line 17's "including attempted renames … requires prospective proof" matches the code.
- **Exact release unit: met.** The release must name A, with A's exact scope at approval and at use. Identity is compared first, then region equality. An equal-region unrelated unit is refused (lines 17 and 23). When A is not an effective part at the held head, the result is `ENACTMENT_MISSING` "even if another effective unit has an identical scope or region."
- **Three B-alias discriminators: met** (item 5, line 55):
  1. B retained with no `renamed_from`.
  2. B retained with a new `A.renamed_from` naming B. The only static check is acyclicity (`structure.py:217-218, 242-253`), which this case passes, so the frame isn't refused early.
  3. An authored rename that removes B in final Y. Here the kind/domain check at `structural.py:171-175` applies, and the draft keeps both at their own owners.

  In all three, B is the only released unit, B gets a real lifecycle release first, and the result must be `ENACTMENT_MISSING`. The draft adds that neither prior admitted lineage nor B being consumed in the same integration changes this. That settles the consuming case by refusing it.
- **Uncovered versus mixed source: met.** Item 5 says "Test an uncovered returned scope refusal and a separate mixed-source returned scope refusal," which closes the wording point from the earlier recheck.
- **Existing part-based positive: met.** Line 23 allows first establishing A as an effective part through an ordinary authorized change, then a fresh release and restoration, but says it "does not qualify direct restoration from absence." Item 5 says the positive "names A itself" and must not be used as a direct-from-absence positive. Item 3's sequence of legacy demotion, fresh release and same-triple restoration is that part-based route.
- **Stage S/L10 deferral: met, unchanged.** Line 23 keeps the direct path fail-closed as a missing realizable release under R157/SD-195, "not a permanent restriction on §19.4." It is disclosed at L10, and any widened release form goes to the Stage S scope owner. Item 5 requires the absent-unit lifecycle attempt to show no release append, the integration to refuse with `ENACTMENT_MISSING`, and the path to be recorded as unqualified.

## Non-material build note

In the two retained-B cases, A and B have the same region. If they are declared as siblings, `SIBLING_OVERLAP` (`structure.py:220-231`) refuses the frame before enactment is checked. So the build must use a structurally admissible form, for example A as a composite containing B, the configuration from earlier M1. It must also confirm that B's subject change doesn't trip `STRUCT_MODE_MIXED` (`structural.py:179-181`) before the activated mode inheritance applies. The draft already requires the rejection to be shown "at the exact enactment owner," so a structural refusal wouldn't satisfy it. No text change is needed.

## Static scope (Read/Glob/Grep only, within this checkout)

- The full draft.
- The 32DF7B40 Claude recheck.
- `structural.py:160-209` and `frames.py:205-232`.
- `structure.py:200-254`.
- The `renamed_from` grep across `orchestrator/src`, and the lineage/alias/uncovered/mixed-source grep of the draft.

## Not verified

- **File identity:** without a shell I couldn't compute the draft's SHA-256 (`df3bb512…`) or confirm the checkout revision (`108b2ba8…`), so I assumed both.
- **Authority I didn't reread this pass:** R157, SD-191 and SD-194–196, Manual §7.6 and §19.4, gate-lift plan §3, and `queries.py`, all reused from earlier rechecks.
- **Buildability:** I didn't check whether the retained-B composite configurations can actually be built.
- **The `/tmp/ssds-l8i-20261113/` logs:** they're outside this checkout, so I treated them as reported evidence, not mine.

## Build evidence still owed (nothing was run)

- Item 1–5 cases, including the three B-alias `ENACTMENT_MISSING` cases, the uncovered and mixed-source refusals, and the absent-unit lifecycle no-append and integration refusal.
- Dispatcher not-due checks and forced Admission refusals.
- The positive release-plus-promotion and the part-based restoration on `ssds-rules/2`.
- Replay and checkpoint parity, and the item 6 regression and assembled suites.

This review doesn't qualify the implementation or production. It doesn't imply stakeholder acceptance, use of real ledgers or upgrades of existing ledgers.
