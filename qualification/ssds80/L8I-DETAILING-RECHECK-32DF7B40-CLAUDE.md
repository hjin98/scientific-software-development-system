**Bounded NO-PASS.** N2 is closed for a returned A that declares no rename, and both earlier notes are closed in substance. One material finding remains: the draft never defines "validated lineage", so a bare `renamed_from` declaration can bring back the equal-region substitute that N2 was meant to remove.

## The five points you asked about

- **Identity before region: met for A itself.** Line 17 requires the release to name "A itself as a currently effective part", checks identity first and region second, and says "An unrelated unit with exactly the same region cannot substitute." Line 23 keys the refusal on A's identity, failing with `ENACTMENT_MISSING` "even if another effective unit has an identical scope or region". This is the first repair from the earlier recheck.
- **Exact replacement discriminator: met.** Item 5 (line 55) builds a single legacy source with a different unit B whose region is exactly A's. B gets a real release through the lifecycle path, and the forced integration naming B must be refused at the enactment owner. That tests the configuration rather than removing it.
- **Unique covering source: met (closes note 2).** Line 23 refuses with `ENACTMENT_MISSING` when the returned region "has no unique effective covering source". Neither the genesis default nor past ownership can stand in. Item 5 adds a refusal case. One small wording point: "an uncovered or mixed-source returned scope refusal" lets a build test only one of the two. They are different conditions (no source versus several), so both should be required.
- **Stage S deferral: met (closes note 1).** The receiving owner is now the Stage S scope owner, with disclosure at L10. That follows gate-lift plan §3 (line 128), which also covers stakeholder escalation if a Manual change turns out to be needed. The claim that this doesn't narrow §19.4 holds: §19.4 defines restoration as a promotion of a part (lines 1244–1246), and the release that can't be produced comes from R157/SD-195, not §19.4. The circular "release scope owner" wording is gone.
- **Validated lineage: not met.** See M1.

## Material finding

**M1. "Validated lineage" has no definition and no owner in the code, so the B substitute comes back through `renamed_from`.**

- **What the draft relies on.** Line 17 accepts a release naming "the unique effective part in A's validated lineage", and line 23's refusal applies only when "neither A nor a unique validated source in its renamed_from lineage is an effective part at the held head". The draft says a bare rename declaration "supplies no lineage proof" but never says what does.
- **What the code checks.** The only checks on `renamed_from` are that it has no cycles (`structure.py:217-218`) and that kind and domain match (`structural.py:172-175`). Nothing requires the predecessor to stop being declared. `tenure_starts` (`structural.py:197-202`) and `restored` (`frames.py:226-227`) accept any listed source that is a part at the head. There are also two different "lineage" readers: the structural `renamed_from` set, and `queries.lineage` (`queries.py:470-491`), which follows history over every admitted structure plus SUPERSEDES/REPLACES relations. The draft doesn't say which one it means.
- **The case that gets through.** Former subject A returns as a composite whose only part is B, under legacy P, with `renamed_from = ["B"]`. B is still declared, has the same kind and domain, and covers the same region. B is then an effective part at the head and in A's lineage, so line 23's refusal doesn't apply. A release naming B meets line 17's lineage clause and region equality, and A is restored directly from absence.
- **Why the test doesn't catch it.** Item 5's B case tests only the release naming B. It doesn't add the rename declaration, so a build could pass every listed case and still admit this route.
- **Repair:**
  1. Define validated lineage. Use only the structural `renamed_from` set. A source counts only if it is a unit at the head, the candidate no longer declares it (the rename consumes the old ID), it has the same kind and domain, and it is unique.
  2. Refuse any listed source that persists, with `ENACTMENT_MISSING`.
  3. Classify the consuming case explicitly: B renamed into the identity of a former subject A. Either treat it as B's renamed promotion, citing A's history by identity only, or refuse it.
  4. Add both cases to item 5: one where B persists with `renamed_from = ["B"]` (must be refused), and one where B is consumed (follows whichever classification step 3 picks).

All other previously closed findings, N1 included, are unaffected and I reused them.

## What I actually checked (static reads only, Read/Glob/Grep in this archive)

- The full draft.
- The B23525E5 recheck.
- Manual §19.4–19.6 (`ssds-8.0-architecture.md:1242-1271`).
- `structural.py:120-260`, `structure.py:200-253` and `frames.py:205-229`.
- `queries.py:465-491`.
- The `renamed_from` grep across `orchestrator/src`.
- Gate-lift plan §3 (line 128) and its grep hits for "Stage S".

## What I did not verify

- **File identity:** I couldn't compute the draft's SHA-256 (`32df7b40…`) or confirm the checkout revision (`8b053fbb…`) without a shell, so I assumed both.
- **Other authority I didn't reread:** R157, SD-191 and SD-194–196, §7.6, `schema.py`, `resolve.py` and `view.py`.
- **Whether M1's configuration is buildable:** I worked this out from the static checks and the draft's predicates. I didn't confirm region resolution for a composite whose only part has the same region.
- **The `/tmp/ssds-l8i-20261113/` logs:** they're outside this checkout, so I treated them as reported evidence, not mine.

## Build evidence still owed (nothing was run)

- Item 1–5 cases, including the B substitute, the M1 rename-substitute cases, and both the uncovered and the mixed-source refusals.
- Dispatcher not-due checks and forced Admission refusals.
- The positive release-plus-promotion on `ssds-rules/2`.
- Replay and checkpoint parity.

This review doesn't qualify the implementation or production, and it doesn't imply stakeholder acceptance, use of real ledgers or upgrades of existing ledgers.
