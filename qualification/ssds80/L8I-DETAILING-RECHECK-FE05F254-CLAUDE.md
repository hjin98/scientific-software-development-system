**NO-PASS.** M1 and M2 are repaired for the cases they named, and all eight bounded notes are dealt with. One material finding remains: restoring a former subject that is genuinely absent from a legacy source.

## M1 and M2

**M1, the scope comparator: closed.**
- **Scope identity (draft line 15).** It is now the sorted unit IDs, each unit's declared scope identity, and the resolved paths and entry modes for each term. Byte coordinates are local to each tree and are never compared across trees.
- **Matches the source.** `scope_id` hashes only the declaration (`content/view.py:335-336`), and terms resolve to per-tree `Span`s (`content/resolve.py:25-60`).
- **Edits and reuse.** An edit inside the released unit, or above it in the same file, no longer requires a fresh release. SD-195 reuse is therefore achievable.
- **Equality vs coverage (line 17).** The rule is equality on the same integrating tree. A composite includes its descendants. A broader release, an overlap or a same-file match is not proof.
- **Test cases (item 3).** The manifest-only and the two length-changing edit cases are present.

**M2, restoration cases: closed for restoring a current part.**
- **Legacy (item 3).** It now covers demotion followed by same-triple restoration. A reused pre-demotion release fails even when the scope matches again. The missing release and the missing judgment are each tested on their own. The positive case uses a fresh release from the parent's current tenure, and ACC stays empty.
- **Ungoverned (item 2).** Restoration is refused with only the old proof and passes with a fresh domain-acceptor approval.

## The eight bounded notes
1. `DUE_CONDITIONS` entry: named (line 17).
2. Final-Y: the item-4 rebase case and the changed-frame case now discriminate it.
3. Writer only on the activated ruleset: the consequence for L8k is stated (line 9).
4. Compromise asymmetry: disclosed as an interim limit (line 17).
5. Reuse of the `ssds-rules/1` rule ID: recorded at the owner (line 29).
6. Legacy ACC empty: asserted (item 3).
7. "Before freezing": restated as owed at the build boundary (lines 47, 55).
8. GR1 premise: kept separate from activation evidence (line 29).

## Remaining material finding

**N1. Restoring a genuinely absent former subject from a legacy source has no release scope that can work, and no case for it.**
- **The code counts it as a restoration.** It treats "a former subject absent at the head" as a restoration and a tenure start (`derivation/structural.py:184-203`; `derivation/frames.py:213-229`). The draft's mode rule (line 23) gives it a separate rule: "Restoration from absence needs the source covering the returned scope".
- **No release can name A.**
  - The release record holds only a unique, nonempty list of unit IDs (`ledger/schema.py:519`).
  - The draft resolves each named unit in the admitted prefix through `k-1` and requires an effective, ordinary, resolved scope (line 15).
  - A genuinely absent A is not a unit at `k-1`, so no release can name it.
  - Naming the covering parent instead is ruled out as "containment in a broader release" (line 17).
- **Result.** Under SD-191, legacy restoration from absence is unsatisfiable. The draft neither says so nor refuses or defers it, and no acceptance item covers it. Items 1–3 only restore after demotion, where A is still a part.
- **Native and ungoverned too.** Restoration from absence also has no case. The line 23 mode rule for it is never discriminated.
- **Repair, either of these:**
  - State that a legacy restoration from absence is refused in L8i. Add a discriminating refusal. If that narrows §19.4, route it to the stakeholder.
  - Or define the only route: first redeclare A as a part of its legacy source by an ordinary admitted change, then release and restore A as a current part.
- **Either way,** add from-absence cases for all three modes that cover the source-coverage mode rule.

## Assumptions
- `orchestrator/docs/ssds-8.0-architecture.md` §19 is the Manual text in force.
- The restoration predicate in `structural.py` and `frames.py` is the one the build will keep.

## Checked vs unexecuted
- **Checked (static reads only):**
  - the draft;
  - the prior recheck;
  - the readiness survey;
  - Manual §§19.1–19.6;
  - the L8i row of the gate-lift plan;
  - `schema.py:513-525`, `view.py:320-342`, `resolve.py:1-60`, `structural.py:180-219` and `frames.py:195-229`.
- **Not verified:**
  - **The candidate's SHA-256:** with no shell I couldn't compute it, so the file's identity is assumed.
  - **SD-194–196 text:** I relied on the prior recheck for it rather than rereading it.
  - **The diagnostic logs under `/tmp/ssds-l8i-20261113/`:** these are outside this checkout, so they count as reported evidence, not mine.
- **Not run:** nothing was executed. All the build-boundary checks remain owed:
  - the positive release-plus-promotion on `ssds-rules/2`;
  - Dispatcher not-due checks and forced Admission refusals;
  - replay and checkpoint parity;
  - the M1 and M2 cases and the N1 cases.
- **Out of scope:** this review does not imply qualification of the implementation or production, stakeholder acceptance, real ledgers, or upgrades of existing ledgers.
