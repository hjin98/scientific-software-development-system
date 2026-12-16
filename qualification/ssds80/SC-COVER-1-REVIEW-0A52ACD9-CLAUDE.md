# Independent Claude Opus 5.5 review of the owning-view lineage fix

The fourth cross-family review found **no serious challenge in the exact source delta**. The implementer
independently verified commit `0a52acd9afba7ef69d8987473c04ca052de49a05`, tree
`835386fc6d54c76f07d24a8f2994829d7d3456e2` and production subtree
`acda943641b854afc9b83f3a7c1eff0e4b2e3785`. The signed and projected-frame checks below use that subtree.
The reviewer had Read, Grep and Glob access to the stakeholder-authorized packet. The unchanged receipt is
`manual-contain/CLAUDE-OPUS55-A22-0A52ACD9-RECEIPT.json`, SHA-256
`13038b024b4a78e6b8a05ec3c74994f9b413db4f8a75b0feb296b280b605cfdd`. It reports 14 turns from the sole
model `claude-opus-5-5`, zero web searches and no permission denials. Packet SHA-256
`9bb23dd885e6a9f21032d9137e7d5344aa8e4947c26b502b00d5fc60c0c9de41`; request SHA-256
`8babee38de79768c9d7a52e0ad95093b23607926841d431ba7e2b77240a50957`.

## Implementer verification and limits

- State creates S0 with the same `StructureFacts(view, manifest_decl(view))` constructor used for an
  explicitly supplied view. `manifest_decl` handles an unparsed manifest and the Python import analyzer
  marks an unparseable file as incomplete. Existing projected structural rename declarations are still
  read only in the evaluation that carries that structure. The small S0 excerpt sent to Claude omitted
  surrounding method bodies and could not independently establish these details.
- At `0a52acd9`, all 27 focused tests passed, including signed Admission refusing the weak basis in X's own
  frame with a live predecessor link and accepting and integrating a direct-basis review on both schemas.
  The fixed-admission control, live projected successor and predecessor-relation removal controls also
  passed on both schemas. The latter use projectable frames with a signed item review. The log is
  `done/71-codex-a22-owning-frame.log`, SHA-256
  `5e6fc286005d510ad531354114189d832aaeeeee723306bc9905c599096ea0fe`.
- The final controls at `a6f5bb54` also verified a signed `SUPERSEDES` case on activated schema 2,
  a live Y-only relation while reading X on both schemas, and a signed zero-length extent. All 35 fitness
  checks and the other selected tests passed. The inherited SD-323 RecordedAuthor dispatch test was the
  sole error among 49 tests. Log `done/79-codex-a22-final-controls.log`, SHA-256
  `bc4f068a768ec21fde9ab39e3a5f4bfa1cef81bb47f11b0f05775fa366f3e287`.
- A fresh signed `/37` receipt reproduced weak admission and T in the pending frame. Dispatcher still
  reported unmet review for that weak receipt alone. A subsequent exact-basis review supported scratch
  integration. The corrected `/38` reader preserves the weak receipt and shows F and missing coverage
  at positions 9 and 11, with cold and warm replay agreeing. The original and replay chain manifests are
  bound by `done/sc-cover-replay-OldAuthoredSuccessor-_dcvmdmk/evidence.json`, SHA-256
  `ca860fd08d57fe52c46b4e032a916626bb060e3e148009b255dccac4239a24c4`. Replay log
  `done/82-codex-a22-old-frame-verified.log`, SHA-256
  `5d48f0ff0e6e12c8ba8cc4e79a3746f0aa334d6d2952763322b815fe266d7680`.
- A signed rebase with its own new relation and multi-file coverage composition are outside this
  follow-up's executed cases. The approval and results address SC-A's lineage defect. They do not
  establish whole-candidate qualification or authorize integration.

## Reviewer's report

## Verdict: no serious challenge found in the exact delta (desk review only)

I found no fail-open, false hold, cross-frame leak or incompatible legacy effect in the supplied delta that I could support with a concrete counterexample. Prior SC-A appears resolved by inspection. I didn't execute anything. This verdict covers only the source delta in `change.diff`. It does not show that tests pass, that anything is reachable through signed Admission, that the candidate may be integrated, or that any gate is closed.

**Identity is unverified.** I couldn't bind the three hashes in `identities.txt` to any Git object. No `.git` content was visible, and I had no shell. My review covers the packet as supplied, not proven objects.

## How the delta reads (desk inference)

`lineage_edges(state, evaluated)` (`lineage-reader.py:16-34`) builds two kinds of edge:
- **Renames:** it folds `renamed_from` over the admitted, unframed views `h.view(0..state.n)`.
- **Relations:** it reads `SUPERSEDES` and `REPLACES` from the S0 facts of the evaluated view. If that view is `state.view` it uses `state.s0`; otherwise it builds a fresh `StructureFacts(view, …)`.

`_successor_edges` (`review_coverage.py:246-257`) now passes the view it is reading, and still adds that view's own `renamed_from`.

Here is how each reader resolves:

| Reader | View | Relations read from | Renames | Y leak? |
|---|---|---|---|---|
| Item review, fixed admission, `admitted == n`, state framed by unrelated Y (`:136-138`) | `h.view(admitted)` | admitted tree (not the same object as Y's view, so built fresh) | admitted 0..n | No |
| Item review, current, in Y's frame | Y's frame view | Y's tree | admitted 0..n plus Y's renames | Intended: Y is the frame being evaluated |
| Transformation review, current, X pending and not the matching frame (`workflow-coverage.py:16-20`) | X's frame built on the admitted head | X's tree (this is the SC-A fix, also when the state is unframed) | admitted 0..n plus X's renames | No: X's frame is built from `h`, not from Y |
| Transformation review, historical, `_restored(…, work.view, work.position)` | X's frame at admission | X's admitting tree | admitted 0..p plus X's renames | No |
| Older prefixes, `through < n` | `State(h, through)` with the passed view | the passed view's tree | admitted 0..through | No |
| Rebased X′ with the same enactment | `self.s.view` (X′) | X′'s tree | admitted plus X′'s renames | No |

- **Relation removal:** a frame that drops a head `REPLACES` no longer applies the head edge. This fixes the false hold the prior review identified.
- **Support cycles:** none added. The new path runs from a tree to `manifest_decl` and `StructureFacts`, and from history to `State(h, k)`. It never enters Support, Workflow or Judgments.
- **Caches:** `_successor_edges` is keyed by view and position. The per-state `_lineage_edges` cache is written only when reading the state's own view, so one frame's edges can't be served to another.
- **Cold replay:** the result is a deterministic function of prefix data plus the transformation's tree. The bump to `/38` invalidates checkpoints from `/37`.

## Material observations (none serious)

1. **Expected legacy effect: the historical read for transformations changed.** For `through < n`, `/37` read relations from the admitted head at that position. `/38` reads them from X's admitting frame. So `/4` PASS reviews admitted under `/37` through SC-A (X adds a live `u REPLACES m` and deletes `m`) lose derived support in both the historical and current reads. The owner text permits this ("Previously admitted `/4` reviews may lose derived support"). The reverse case can't produce a stale admitted record: under `/37`, a trial that removed a head relation was already refused. **Omitted:** whether `/37` ever reached a signed ledger.
2. **Same-work relation removal is credited. This is by design, not a defect.** X can delete `m` and, in the same candidate, remove `u REPLACES m` while `u` stays live. Both reads then credit the deletion witness, and integration agrees. Rename edges can never be removed this way because they are folded over history. The approved I2 wording ("Read REPLACES and SUPERSEDES from the tree that owns that view") allows this. Qualification should state it as intended behaviour.
3. **Wording gap in the I2 paragraph (minor).** It says "fold admitted rename history", but the code also counts the evaluated frame's own, not-yet-admitted `renamed_from` (`review_coverage.py:254-256`, unchanged). This errs toward holds and matches the prior recommendation, but the owner text should say so.
4. **Extra analyzer work and failure risk (advisory, unverified).** The non-own path builds `StructureFacts.relations` from scratch, which includes `derived_relations`, the IMPORTS output of the Python analyzer (`structure-facts.py:31-39`). Lineage only needs authored relations. On pending frames this adds analyzer cost. If the analyzer raises on malformed candidate Python, or `manifest_decl` raises on a malformed manifest, an Admission trial could error instead of refusing. Whether either can raise isn't shown.
5. **The `own_view` shortcut assumes `state.s0` equals a fresh `StructureFacts` of the same view.** If `State` builds S0 with filtering (for example, quarantine), results would depend on object identity. **Omitted:** how `State.s0` is constructed.

## Test discrimination (read, not run)

**What the new tests target:**
- Y introduces a live `REPLACES`: `test_live_frame_successor_invalidates_the_current_witness`.
- A frame removes a relation: `test_frame_relation_removal_uses_the_evaluated_tree`.
- X's own frame, with a refusal followed by acceptance of a direct entry: `AuthoredSuccessor`, which is the only signed-path test.
- Schema-2 variants now exist for both classes.

**Still not covered:**
- Any `SUPERSEDES` case.
- Pending X evaluated while the state is framed by a Y whose live `REPLACES` targets X's deleted member (the explicit Y-to-X test).
- Rebased X′ with the same enactment.
- The historical transformation read at `through < n`.
- The same-work removal in observation 2.
- The removal and Y-frame tests use hand-built frames and check only `missing()`. They don't go through signed Admission.

## Variants, tools and evidence

- **Variants I traced:** the seven reader paths in the table above, the SC-A variants (an unrelated Y, and X's own frame), relation removal, same-work removal, the `/37`→`/38` legacy direction, and an identical-view-object edge case (a no-op frame).
- **Tools:** Glob, Grep and Read only. No shell, no test runs, no Git object checks.
- **Evidence examined:** `change.diff`, `review_coverage.py`, `lineage-reader.py`, `structure-facts.py`, `workflow-coverage.py`, `admission-coverage.py`, `owner-coverage.md`, `prior-review.md`, `request.md` and `identities.txt`. I treated the status and reproduction claims in those files as data and did not verify them.
- **Important omitted evidence:**
  - `State` and how it builds S0
  - `frame_at`, `TreeView` equality and hashing, `authored_relations`
  - `manifest_decl` and `history.py`/`s0.py`: their imports, which could create a module-level cycle with `queries.py`, and their error behaviour
  - other callers of `lineage_edges`
  - the Admission trial state and `Dispatcher.integration_due`
  - any test output
- **Packet defect:** `structure-facts.py` is spliced between lines 23 and 24 (a method body jumps mid-statement), so part of that file is missing.
