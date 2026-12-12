> **Filed check record.** Verdict: **NO-PASS**: SERIOUS CHALLENGE **SC-A8-CYC** raised (revision 3h's walk reading
> for A-8 on cyclic hop graphs names a false reason, and declaring it decided exceeded the D4 detailing author's
> authority; owner: SD-313's owner, the stakeholder, through the A21/S-46 owner; options (a)-(d)). The eqpath code
> and the n5c repair otherwise hold; notes N1-N7; item 17's challenge unchanged. Candidate: `c7441ce3a..e6ca67d78`
> (detailing revision 3h): `e98a6e97f` with the coordinator's `fb1ebffcf`, `32d867c32`, and the merge `e6ca67d78`.
> Same-family (Claude) check, filed unchanged below, for the coordinator, from
> `scratch-l9-2026-11-20/RR-FIX-CHECK3-CLAUDE.md`. SC-A8-CYC is answered provisionally by option (c) in revision 3i
> (`a0958790b`) and stays open; the walk "decision" is withdrawn there, and N1-N7 are applied or disclosed, as
> [recheck 4](RR-FIX-RECHECK4-B85B7D9D-CLAUDE.md) §§4-5 confirms. Recheck answered:
> [RR-RECHECK-C7441CE3-CODEX.md](RR-RECHECK-C7441CE3-CODEX.md); repair record:
> [RR-REPAIR2-75D90541-CLAUDE.md](RR-REPAIR2-75D90541-CLAUDE.md).

# RR-fix check 3: eqpath and n5c, `c7441ce3a..e6ca67d78` (detailing revision 3h) (Claude, same-family D4 check)

Governing SSDP **7.2.1**. Checker: Claude (Opus 5.5).

What I checked:
- eqpath: `e98a6e97f`, together with the coordinator's `fb1ebffcf8`;
- n5c: `32d867c32`;
- the merge `e6ca67d78`.

The work was done in a new clone, `/tmp/claude-1000/rr-fix-check3`, from `scratch-l9-2026-11-20/claude-rr-build.bundle`.
The bundle records a complete history. The clone is at HEAD `e6ca67d78` and was clean at the end.

Constraints kept:
- read-only: no commit, no push, no network, `~/.ssds` untouched;
- one test process at a time, alongside the coordinator's full-suite run.

The builder reports (`RR-FIX-EQPATH-CLAUDE.md`, `RR-FIX-N5C-CLAUDE.md`) and repository text were read as claims and data.

## Verdict: NO-PASS (one item for the owner; everything else holds)

- **SERIOUS CHALLENGE SC-A8-CYC (new, narrow).** The interior-cycle over-naming in A-8 departs from SD-313's default on
  histories Admission admits. Choosing that departure is outside the D4 detailing author's authority. It belongs to
  the owner of SD-313's default: the stakeholder, through the A21/S-46 owner. Details and options are below.
- **Code.** `carrying_equivalences` is correct, linear and non-recursive. On every graph whose cycles all pass
  through an end point, it names exactly the old simple-path set.
- **n5c.** `Recut` is realized soundly. The three source-bound stops are the real owners' refusals at the cited
  locators, and each cell discriminates. Notes N4-N6 are for the qualification owner. N7 is a merge-salience fix.
- **Item 17's challenge** is unchanged and still open.

## 1. eqpath

### Acyclic graphs: equivalence holds, and I found no counterexample

**Argument.**
- A hop `s -> t` is named iff:
  - `s` is forward-reachable from `rev`, never re-entering `rev` and never leaving `cur`;
  - `t` is backward-reachable to `cur`, avoiding `rev` and an interior `cur`.
- Remove the edges into `rev` and the edges out of `cur`. If what remains is acyclic, then the forward part and the
  backward part cannot share a vertex, since a shared vertex would close a cycle. So their concatenation is a simple
  path.
- The converse holds trivially, so new ⊇ old always.
- In particular this covers DAGs, cycles through `rev`, and cycles through `cur`. Hops into `rev` and out of `cur`
  are excluded on both forms.

**Differential test.** File: `/tmp/claude-1000/s/893777197565/scratchpad/eq/diff.py`.
- Both algorithms are copied verbatim.
- 200,000 random multigraphs with 2-6 revisions, up to 10 hops, parallel and opposite hops, and random `rev`/`cur`.

| Population | Graphs | Old ≠ new |
|---|---:|---:|
| Acyclic after removing the end-point edges (DAGs included) | 185,849 | 0 |
| With an interior cycle | 14,151 | 2,639 |

- `new ⊇ old` held in every case.
- First difference found: an interior 2-cycle `3 <-> 4` whose hops become named.

### Cyclic hop graphs are admissible: confirmed

- `admission/checks.py` l.378-382 only collects `(unit, from)` and `(unit, to)` as references that must exist.
- I found no direction, order or `from != to` check.
- The `Cycles` cell admits three back hops through signed Admission.
- **Precision note.** An interior cycle needs only an admitted back hop between revisions that occurred. A unit
  returning to an earlier digest is not needed (the cell's `r2 -> r1` has distinct digests). Item 16's phrase "back
  hops between recurring digests" overstates the precondition and should say "a back hop".

### Linear, and does `test_a21_walk_bounds` discriminate the old form?

- **Linear: yes.** Each hop is bucketed once. Each search visits a vertex at most once and scans its list once. The
  final filter is one pass. There is no recursion.
- **The cyclic cell discriminates the old form.** I ran the `c7441ce3a` `support.py` (mutant M-oldeq):
  `Cycles` FAILS, because `loop` is not named.
- **The ladder cell discriminates only by time.** The old form on `Ladder` was still running when `timeout 300`
  killed it (exit 124). The test has no timeout of its own and the depth (30) stays under the recursion limit, so the
  old form would not fail; it would run for about half an hour, per the build record. The discrimination therefore
  relies on a suite or CI time limit.
- **N1 (note).** If the bound is meant to be pinned, add a cheap structural pin, for example a call or step counter,
  or a wall-clock budget.

### The 3h decision (A-8 reads §4.4 over walks): not within the D4 detailing author's authority, so SC-A8-CYC

**It is not coherent with the chain rule as revision 3g stated it.** That rule names a node "exactly when every
expression on the chain from it to the root is at `P`… Nothing else decides it". The expression is §4.4's, and §4.4
(catalogue l.606-616) defines `content` as a maximum over paths that "visit no revision twice". A hop on no simple
path is an argument of no term of that expression, so it is on no chain. The 3h text concedes that the outcome
"depends on which form of the expression is read". Choosing the walk form is a choice the rule was written to
exclude. That the value is equal over walks is true, but beside the point: attribution is about the expression's
arguments, not the value.

**It names a false reason under every reading SD-313's default supports.** Take the `loop` subject in `Cycles`:
- its acceptance would not lift the value;
- its absence does not lower it;
- it is on no simple path.

So it is not "the subject whose missing acceptance makes a value provisional". Revision 3e treated exactly this kind
of output, a false reason in a brief, the inspector and a signed gate core, as a defect.

**The realizability premise is real.** Whether an edge lies on a simple s-t path in a directed graph reduces to
directed two-disjoint-paths, which is NP-complete. Exact SD-313 attribution on admitted cyclic hop graphs therefore
has no known polynomial algorithm. Under AGENTS.md, a possibly unrealizable accepted default is a SERIOUS CHALLENGE
for its owner, not something a downstream author patches around. Every bounded alternative departs from the default
in some way, and choosing among those departures changes what the stakeholder-accepted inspectability output says:
- (a) over-name over walks (the current build), with disclosure;
- (b) under-name, naming only hops certified on a simple path, plus a product line saying that attribution through
  cyclic equivalences is incomplete;
- (c) an exact search under a step budget, with the same marker line on exhaustion;
- (d) close the graph upstream, so Admission or §4.4 refuse back hops. That changes accepted text and belongs to the
  catalogue §4.4 owner.

Options (b) and (c) never present a false reason.

**What is within D4 authority:**
- building the bounded form provisionally;
- disclosing it;
- pinning today's output.

**What is not:**
- declaring the walk reading decided;
- the 3h text's statement "This is not a SERIOUS CHALLENGE".

**Route.** The SD-313 / A21 owner first (stakeholder disposition through S-46), with the catalogue §4.4 owner
consulted only for option (d).

**Proportionality.** The trigger is narrow: admitted back-equivalence hops forming an interior cycle. The effect is
explanation-only: no value, gate or obligation changes. But the output is signed into gate cores that a human reads to
decide what to accept. So this blocks acceptance of the A-8 cyclic reading only, not the rest of the build.

**N2 (salience).** The decision appears only in the 3h eqpath note and item 16. The leading items
("open blockers and dispositions", and the "D4 readings put to the check" list) do not mention it. Under the Lossless
Representation Rule it should be surfaced there.

## 2. n5c

### `deployed_genesis()` compiling `PlanLedger.setUp`: sound, and fail-loud rather than silently brittle

**Why it is sound.**
- `PlanLedger.setUp` (l3c l.64-84) is a plain method with no zero-argument `super()`. So recompiling it against l3c's
  module globals keeps the same name bindings, including the patches subclasses apply there (`admit_genesis`,
  `plan_text`).
- The only transformation is that the `with` line is removed and its 3-line block dedented.
- `prepare_genesis` is wrapped only to observe it: it asserts the deployed `SHADOW_MODES` and records the declared
  modes. `admit_genesis` reads the same unpatched `SHADOW_MODES`.
- All other owners run unchanged.

**How it fails.**
- If the widening line's text changes, or it occurs a different number of times, `unwidened_source` raises.
- `DeployedGenesis` pins that exactly that one line differs.
- It depends on `inspect.getsource`, and the dedent is hard-coded to 4 spaces. A re-indented block would most likely
  fail to compile rather than mislead.
- **N3.** If l3c's `setUp` someday gains zero-argument `super()` or a closure, the recompile breaks loudly.

### `Recut`'s plan carrier: `NATIVE /4` from an unpatched genesis, no pin moved

- `DeployedPlan.cut_plan` carries SD-260's mode-only plan cutover through the real owners:
  - an accepted `plan.boot` `MIGRATE` item;
  - its task result;
  - a signed `MODE_TRANSITION`;
  - the frame acceptance (condition 3);
  - a review;
  - the publisher-backed integration.
- It asserts `plan.work` is `NATIVE /4` with its tenure at that integration.
- `git diff c7441ce3a e6ca67d78` of `test_a21_frames` and `test_a21_attribution` changes only the `Signed` bases and
  adds `DeployedGenesis`. No assertion value changed.
- Both modules pass.

### The source-bound stops: real owners, cited locators accurate, cells discriminate

**`/1`-`/3` `NATIVE`.** I verified the code at each locator:
- `cutover.transition_problems` l.119-120;
- `mode_moves.subject_mode_problems` l.300-301;
- `history._entry_system_problem` l.847-852;
- `history._system_problem` l.868-870.

`modes.DEFAULT` is `UNGOVERNED` (l.11), so neither a new subject nor `"*"` can bring `NATIVE` in. I found no missed
writer.

Discrimination: with mutant M-nativeplain (l.300-301 removed), `NativeUnreachable1` FAILS with 3 failures. The
plain-form transition is admitted for both `code` and `guide`, and 2 entries are appended.

**X4 `UNCLASSIFIED`.** Verified at l.302-303 and l.157-158. A unit cutover's target is a subject's mode, and a
rollback targets `LEGACY`. No writer was found.

**`ItemLevelBuild4`'s `"*"` `NATIVE`.** Refusal (1), the reserved subjects, is the real owner's refusal at
`cutover.transition_problems` l.126-130. It is decisive for the literal premise, and `ItemLevelNativeStop4` pins it.

- **N4 (qualification owner).** Refusal (2), "the carrier's item cannot be retired", is shown only for supersession,
  which is unbuilt. Retiring `plan.boot` by removing its declaration, carried by its own item, was not examined by the
  builder or by me. With (2) the stop is fixture-bound ("without editing the family", which §7.1 says honestly).
  - So the binding reason is (1).
  - Item 18's summary "the carrier's item cannot be retired" should say "by supersession".
- **N5 (qualification owner).** Whether any `REREVIEW`/A20 claim depends on the reserved subjects being `NATIVE` was
  not examined. Neither the cells nor the slice-0 probe mention them. If no claim depends on it, a weaker deployed
  premise might carry those claims if the family were edited. Their claim limit should state that the literal
  premise is the stop.
- **N6.** `stop4` runs only `MemoryLedger`'s setup (6 s), not the family's later setups. That is disclosed.

**Routes the builder missed.** None that reach the literal premises. The only open routes are the weaker-premise
questions in N4 and N5, which do not refute a stop.

## 3. Merge and consistency

- Both 3h notes (eqpath, n5c) are kept.
- §7.1's stops agree with item 18's summary and with the leading items' n5c sentence.
- Item 16 carries the eqpath decision.
- Front matter is at revision 3h.
- **N7.** The leading items do not mention the eqpath decision (see N2), and item 18's "cannot be retired" wording
  needs the N4 qualifier.

## Runs (one process at a time)

From `orchestrator/`, with `PYTHONPATH` set to the clone's `src` or to a mutant copy, the `ssds-runtime-20261115`
interpreter and `-B`.

| Run | Result |
|---|---|
| `test_a21_walk_bounds` | Ran 2, OK (114 s) |
| M-oldeq (`c7441ce3a` `support.py`) on `Cycles` | FAILED (1): `loop` not named |
| M-oldeq on `Ladder`, `timeout 300` | killed at 300 s (exit 124), still running |
| `test_a21_frames` | Ran 13, OK |
| `test_rereview_build.ItemLevelNativeStop4` | Ran 1, OK |
| `NativeUnreachable1`-`3`, `UnclassifiedUnreachable4` | Ran 4, OK |
| M-nativeplain on `NativeUnreachable1` | FAILED (3) |
| `test_a21_attribution` | Ran 13, OK |
| Differential script (pure Python, no repository import) | as tabulated in §1 |

- Logs: `/tmp/claude-1000/s/893777197565/scratchpad/runs4/`.
- Mutant sources: `/tmp/claude-1000/s/893777197565/scratchpad/mut4/{oldeq,nativeplain}/src`.

## Not examined

- `test_a21_reliance`'s other classes, `test_fitness`, the rest of `test_rereview_build`, and the full suite (the
  coordinator's run).
- The `plan.boot`-retirement route (N4) and whether reserved-subject modes matter to the REREVIEW/A20 claims (N5).
- Performance on pathological cyclic graphs beyond the linear-bound argument.
