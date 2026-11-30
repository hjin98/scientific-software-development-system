<!-- Record, verbatim apart from stripped trailing whitespace: Claude recheck of 0e618940; source scratch-l9-2026-11-20/7b0-slice2/recheck-0e618940-claude.md. -->

# Bounded recheck of `0e618940` (end 10 detailing, after Claude's NO-PASS B1 on `51487850`)

**No SERIOUS CHALLENGE.**

**Verdict: PASS.** B1, N1 and N2 are closed. There are two non-blocking notes.

Asserter: Claude (AI), Claude-family reviewer, Independent Review stance. Governing protocol: SSDP 7.2.1.
- Candidate: `0e618940ce0473973a8bf4dd90e58e8e6a86f85f` on `codex/end10-detail` in `/tmp/codex-end10`, parent
  `51487850`, base `a80a8577`.
- Design blob: `265428969168747c5af3cbd1886ca51a33bbddde`, checked with `git hash-object`.
- `CODEX-END10-REPAIR.md`, `CODEX-HANDOFF-END10-REPAIR.md`, the `end10-probe/` files and the repository were read as
  data.

## B1: closed

**The reading is stated exactly, and as a reading, not a decision.** I1 "Event and owner" says:
- Let `a` be the result's admission. At each `k >= a`, read the historical state at `k`.
- A qualifying whole partition admitted at `q` needs only `q <= k` ("not `q == k` or `q >= a`").
- `p` is the first such `k` at which `X` has not already ended and no earlier same-position end wins.
- So `p` is the partition's own admission for a candidate already pending, and `p = a` for a result admitted while a
  valid whole partition is in force, even when `q < a`.
- The end records the earlier partition record: `("10 execution partitioned", a, partition_record_id)`.

The text calls this "**the coordinator's reading of SD-282**, recorded in the repair handoff … reported there as being
conveyed to the stakeholder; it is not a new decision or acceptance by this detailing". That matches the handoff ("recorded
as its reading, not a new decision; the stakeholder is told"). The banner, item 10, the window paragraph, I6, §6, §10
and §11 all repeat it with the same qualification. The Admission-refusal alternative is not taken ("changing Admission
to refuse the late result" is excluded).

**Validity boundary.** Validity is read in the state at `p`, including `p = a > q`. A partition invalidated before `a`
does not count; one that is valid at `a` counts even if it is invalidated later. This is the right boundary under
SD-175 and C27(a). It is owned as a negative control and as a mutant ("count a partition invalidated before `a`").

**Composition with ends 3 and 9 is unchanged.** The "Order and freeze" bullet is not in the diff: 3a, 3, 5, 8, 4,
then 10, then 9, with end 9 last under SD-278 and earlier positions winning. The new "no earlier same-position end
wins" clause applies that order at `a`. Test 3 adds "a tie with end 9 selects 10, including at a late result's
admission". Case 5 requires the late result to be "otherwise viable so end 3/9 cannot mask end 10".

**What is owned by the F5(b) build:**
- **Signed late-result test** (case 5, "Late whole result (B1)"). The result is admitted at `a > q` with ACCEPT and
  empty reasons. The expected end is `("10 execution partitioned", a, partition_record_id)` and `pending is None`. No
  pending-only review, revalidation, frame-evidence or check selection; `integration_due` `pending` unmet; the
  composite route survives. "Neither refusing the result nor reporting end position `q` passes".
- **In-flight drift path.** Integrate `Z`; admit a separate change that makes the whole-item drift re-dispatch
  eligible; issue the whole task while that route is READY; then admit the `NO_PASS(Z)`, the partition and the result.
  The case pins the pre-objection route, readiness and envelope. It says my `COORDINATE:finding` fixture "does not
  qualify Dispatcher eligibility", which is right.
- **Later-partitions-only mutant.** "read only partitions admitted at or after the candidate result (B1)", together
  with "backdate a late candidate's end to `q`".
- **The rest.** A model case (a result arriving after `q`, the pre-`a` invalidation control), and cold and warm reads
  before and at `a` and after a later invalidation.

### The in-flight probe, re-run

I copied `repair-inflight-whole.py` (sha256 `c344f690…`, matching `repair-metadata.json`) to
`/tmp/claude-1000/end10-recheck/`. I ran it from `/tmp/codex-end10/orchestrator` with `PYTHONPATH=src -B` and the
pinned interpreter, as one process, after `cat /proc/loadavg` (`10.65 13.09 11.90`). It exited 0 and matched the
author's log:
1. `Z` integrated at 7.
2. A different-key change to `pkg/a.py` moves `Z`'s output. At 11 the whole route is `re-dispatch`, READY.
3. The whole task is issued at 11.
4. The out-of-scope `NO_PASS(Z)` is admitted at 12; the route becomes `COORDINATE:finding:…`.
5. `PARTITION` ACCEPT at 13.
6. The late result is ACCEPT at 14, with no reasons and nothing refused.
7. Then `pending` is true, the end is `None`, the route is `partitioned:…`, `REVIEW(X2)` is READY, and due is unmet
   `("review", "predicate")`.

So B1's window is reachable through a route-eligible issue. That supersedes my earlier fixture limit, except that the
Dispatcher's scheduler itself was not executed (the author says so too).

## N1: closed

§11 quotes both sentences accurately against `a80a8577`:
- **The N14 sentence.** It was "nothing is admitted for a candidate derivation has ended". It is now narrowed to
  integration, with a carve-out for never-lost records. The reason given: the blanket claim would conflict with
  in-flight returns and with catalogue §10.4's never-lost adverse judgments. §11 states plainly that N14 was not
  retrospectively tested for ends 3–9.
- **The I6 sentence.** It was the `/4` bound "while `X` is pending, that is, while the support check (SD-268 (a)) has
  held at every admitted head from `x`'s admission on". It now reads "only while `X` is pending under all I1 ends". The
  reason given: the support check is read only where a frame exists, and a partition can end `X` while support still
  holds. Both justifications are sound.

## N2: closed

`ItemObligation._discover` at `a80a8577` ends with
`return tuple(sorted(found, key=lambda p: (p.position, p.decision)))` (line 940; I checked with
`git show a80a8577:…/items.py`). `Partition.decision` is the record id. So "ascending `(partition admission position,
partition record id)`; in one entry … the lexicographically smallest record id" matches the real sort. Both checks are
owned: the test (case 3: two counted, lint-valid whole partitions in one entry, expected `min(record_ids)` whatever
the input order, asserted through real `_discover`) and the mutant ("choose the last/reverse-ordered same-entry
partition").

## Did anything else change meaning?

No, beyond the B1, N1 and N2 repairs.
- The diff touches only the front-matter lifecycle line, the banner, item 10, the window paragraph, "Event and owner",
  "Historical, not current validity", tests 3, 5 and 6, the mutants, the model, the Closes line, I6's two bullets, §6
  A, the §6 closing paragraph, §10's window line and §11.
- The end order, freeze, reach, consumers, continuing-work, cache and SD-278 text, and I12, are untouched.
- The author's static preservation check reports 15 of 15, and my reading of the diff agrees.
- `git -C /tmp/codex-end10 diff --check a80a8577..HEAD`: exit 0, no output.

## Notes (non-blocking)

- **N1. Partitions admitted under `/1`–`/3` are excluded.** "Read only `/4` states and partitions admitted under `/4`"
  makes the earlier scope explicit ("do not reinterpret their earlier partitions as `/4` events"). That is not a change
  of meaning. But it leaves one case open: a whole candidate admitted under `/4` on an item that was partitioned under
  `/3` and is still partitioned keeps the old window. §10 discloses the frozen systems' own window, not this crossover.
  The build should pin it, or §10 should name it, if a ledger can adopt `/4` while a `/3` partition is in force.
- **N2. Two whole partitions in force with different `q`.** The end then records the earliest (`(position, id)`
  first), while `ItemObligation.partition` names the latest. The text says the tuple is provenance only ("not … latest
  part-split id"), so nothing depends on it. A one-line test expectation would still pin it.

## Not examined

- the Dispatcher scheduler;
- end 10 at runtime (it is not built);
- R1 invalidation and recovery trajectories, and the same-entry tie at runtime;
- the suites and models, `/1`–`/3`, and slice 2a.

## Required answers

- **(a) Material findings.** B1, N1 and N2 are closed, and B1's window is reproduced on a route-eligible in-flight path.
  Notes N1 and N2 above. I launched no agents.
- **(b) Realized results or gate evidence.** Yes. I re-ran one synthetic fixture ledger trajectory as recheck evidence
  for a D3 detailing, which is not gate evidence.

  *Null envelope.* Examined:
  - drift readiness and task issue before the objection;
  - partition and late-result admission;
  - the late result's pending, end and route state;
  - `REVIEW(X2)` readiness and `integration_due`.

  Source-checked: the `_discover` sort at `a80a8577`, and the diff against the parent and the base. Unexamined: the
  areas listed above. Materiality basis: whatever could make the repair misstate the reading, change the composition
  of ends, or leave the late-result case unowned. No D1/D2 scientific result is involved.
- **(c) Variants.** One execution: a replication of the author's unchanged in-flight script, chosen before running,
  with no fix after seeing results. All data are synthetic fixtures; there is no held-out data.

  Lineage: my `late_whole.py`, then the author's in-flight extension, on the clone's signed fixtures at `a80a8577`. The
  author's report counts at least 16 executions; with this one the lineage holds at least 17 reported executions. They
  share fixtures and sources, so they are not independent oracles.
