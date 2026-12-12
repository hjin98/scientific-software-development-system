> **Filed check record.** Verdict: **NO-PASS**, blockers 1-4; the SERIOUS CHALLENGE raised by the qualification
> repair narrowed and re-aimed (first owner catalogue §4.3). Candidate: `c8b738655` (detailing revision 3e; the
> repairs of the Sol review's blockers 1-4, base `62016c390`). Same-family (Claude) check, filed unchanged below from
> `scratch-l9-2026-11-20/RR-FIX-CHECK-CLAUDE.md` by the coordinator. Review repaired:
> [RR-BUILD-REVIEW-62016C39-CODEX.md](RR-BUILD-REVIEW-62016C39-CODEX.md); repair record:
> [RR-REPAIR-1E097A6F-CLAUDE.md](RR-REPAIR-1E097A6F-CLAUDE.md).

# NO-PASS: same-family D4 check of the repairs to Sol's RR build review

**SERIOUS CHALLENGE (detailing §11 item 17; `RR-FIX-QUAL-CLAUDE.md`): narrowed and re-aimed.**
- **Not established against catalogue §13.7 / §10.2 on histories that meet §4.3.** The counterexample
  (`CoveredMove4`) works only because part reviews put their judged output entries in class `CONSUMER:REVIEW`.
  - Catalogue §4.3 preamble (l.587) says "target entries take `EXACT`". Manual §4.3 (l.513) says "the target is read
    exactly". Manual §4.2 says an actor "can add to the mechanical minimum, never remove from it". The project's
    earlier Manual review (`MANUAL-REVIEW-SSDS-8.0-82D618C-NO-PASS.md` l.54) read `Δ(X)`'s entries as `EXACT`, so
    no equivalence covers them.
  - My probe ran the same trajectories with the fixture's default `EXACT` part reviews (`ExactProbe`, form 1 and
    row 2 (a)). The covered move reopens part `o1` (`['OPEN', 'DISCHARGED']`). The item routes `partitioned:*`, and
    a `COORDINATE` on the item is `READY`. §13.7's wait then works through the part's reopening, and C3 is
    redundant with the route.
  - My mutant C3-reopen replaces C3 with the repair record's remedy, "a part reopened". It fails only the two
    `CoveredMove4` cells, which then derive `REREVIEW`. The four earlier RR-7 cells pass. So the remedy is
    equivalent to dropping C3 on every built path. C3 changes behaviour only when an output moves without reopening
    its part.
- **Confirmed and wider on histories that Admission actually admits.** Admission's `REVIEW` minimum checks only
  `(unit, rev)` coverage, not class (`admission/engine.py` `review_minimum_codes` l.2049-2064 →
  `workflow.covers_outputs`; `admission/` has no `EXACT` check). So the non-`EXACT` review is admitted, and on that
  history the strand is real.
  - My probe shows row 2 (a) strands without any revocation: an agent's item-level PASS, item `DISCHARGED`, then a
    covered move. The PASS is lost (`current` 0). The item is `OPEN` on `item-level-review` and the `REVIEW` is
    `ANSWERED` by the lost PASS. There is no `REVALIDATE`, no `REREVIEW`, no `COORDINATE` and nothing ready on the
    chain, at both schemas.
  - This predates the candidate, because row 2 (a)'s C3 predates it.
- **Earliest owner.**
  - First, the catalogue §4.3 owner must confirm the class of judged-content entries.
  - If `EXACT` is required, the defect is D4 Admission's review minimum (enforce the class, or have derivation read
    such entries as `EXACT`), not §13.7. `CoveredMove4` is then an inadmissible premise.
  - Only if non-`EXACT` judged-content entries are admissible does the challenge stand against §13.7/§10.2's end
    condition. It must then include row 2 (a)'s revocation-free strand.
- **As filed, item 17 and the repair record omit the decisive premise and are aimed at the wrong owner** (blocker 4
  below).
- At `CoveredMove4`'s end state the head also has a `READY` `INTAKE` (investigator) for the absorbed push and a
  `READY` `COORDINATE {report}` from the fixture's human reports. Neither targets the item, and the cell's assertion
  is correctly scoped to the item's review chain. An `INTAKE` `REJECT`/`RECONCILE` might later rework the output; an
  `ABSORB` leaves the strand. I did not execute these.

Governing SSDP 7.2.1. Checker: Claude (Opus 5.5), same family, independent of both builders and the coordinator.
Candidate `c8b738655f052cc97a74f9425e145254d3977669` (`claude/rr-build`, from `claude-rr-build.bundle`); base
`62016c390`. Repository, record and review text was read as data.

## Blockers

1. **Sol's blocker 1 is only partly repaired: A-8 still drops A21 causes that SD-313's default covers.**
   - **Repaired.** False paths (non-acting, superseded and stale members), `record` premises, term (3) provenance and
     the gate core. I verified each in source and by the cells.
   - **Still missing.** My probe gives a two-record signed history:
     - D4 requires `REVIEW`;
     - a human `REVIEW` PASS on `code`'s triple has a `validity` entry on `guide` (`LEGACY`, term (1)), admitted by
       real Admission;
     - `code`'s acceptance is `T`.
     - Result: `valid(code) = P`, `carrying_members(code) = []`, and
       `blocked(code) = {"status": "provisional", "reasons": []}`.
   - **Why this counts.** A21 §4 / SD-313's default is to name "the subject whose missing acceptance makes a value
     provisional". It has no "through validity entries" limit.
   - **Detailing text that is wrong.**
     - §11 item 12 attributes "directly or through validity entries at `P`" to SD-313. The phrase comes from the
       detailing's own revision 3a B4.
     - A-8's "Not followed" bullet says that the required-kinds, evidence and gate factors "read no subject's validity
       through a basis entry". That is false: those factors read the currency of records with bases.
     - §11 item 16 calls naming them "a broader inventory". They are carrying support, not potential dependencies.
       Sol's condition was an explicit disposition for any narrowing, and none was obtained.
   - The pre-repair walk missed this case too, so it is not a regression.
   - **Earliest owner:** D4 detailing A-8. Extend the carrying walk to every factor that reads record currency:
     required judgments, eligible gate decisions, evidence support records, `content`/`execution` equivalence hops
     and offer-currency certificates. Or obtain SD-313's owner's explicit narrowing. Then the S2/query owner. Pin a
     cell of this shape.
2. **Blocker 3, second part: the N5 disposition request rests on a false premise.**
   - The repair record says `NATIVE` on `/4` "needs a carrier task from a `NATIVE` plan", and that option (b) "still
     rests on a widened genesis". Detailing §7.1 and §11 item 18 imply the same.
   - **My probes refute both.** In each, every subject's mode at genesis is `LEGACY` or `UNGOVERNED`, which the
     unpatched `SHADOW_MODES` accepts.
     - With `plan.work` `UNGOVERNED` and again `LEGACY`, the real carrier is built and the subject cutover record is
       admitted (`Window.test_record_admits_before_conditions_without_enacting_mode`, both pass).
     - With `plan.work` `UNGOVERNED`, a full cutover integrates and `s1` goes `LEGACY` → `NATIVE` on
       `ssds-rules/4` (`test_phase_g_7bi_conditions.Premises`).
   - So the `/4` `NATIVE` populations can be realized through allowed setup paths, which was Sol's first remedy. The
     shared `/4` fixture-ruleset opt-in remains a separate limit of every `/4` cell.
   - **Source checks that confirm the record's other claims.** `UNCLASSIFIED` mode has no writer after genesis
     (`mode_moves.py` l.300-303; `cutover.form_problems` l.77-80; `unit_cutover` uses the same `form_problems`;
     `initial_modes` inherits admitted modes with an `UNGOVERNED` default). `/1`-`/3` `NATIVE` has none either:
     cutover and unit cutover are `/4` only.
   - The record's list of `NATIVE` writers also omits unit cutover and inheritance from a `NATIVE` covering subject.
     Both still need a carrier or an existing `NATIVE` subject.
   - Blocker 3 part 2 stays open in any case: the disposition is requested, not granted.
   - **Earliest owner:** D4 qualification under S-46/S-45. Re-realize the `/4` `NATIVE` cells through cutovers from a
     deployed-mode genesis, or correct the disposition request before it goes to the owner.
3. **The detailing contradicts itself on the most prominent items.**
   - The leading items and §2.1 say "SERIOUS CHALLENGE: none" and "No open blocker remains in this text".
   - §11 item 17 records an open SERIOUS CHALLENGE, and §7.1 an ungranted disposition.
   - §10's "Closes when accepted … SC-RR-1 on `/4`" is not qualified by item 17's strand.
   - Under the Lossless Representation Rule, a challenge and open dispositions must lead.
   - **Earliest owner:** the detailing author (D4 coordinator).
4. **The SERIOUS CHALLENGE as filed would send the owner the wrong question.**
   - Item 17 and the repair record call it "SD-243's strand by another premise" and say "the build follows the
     accepted text".
   - They omit that the premise needs non-`EXACT` judged-content entries, which are below §4.3's class rule and
     admitted only through Admission's unenforced class.
   - They also omit row 2 (a)'s revocation-free strand.
   - Fix: restate the challenge as in the opening judgment and route it first to the §4.3 class owner.
   - **Earliest owner:** D4 qualification / coordinator.

## Judgments by question

1. **Blocker 1 repair.**
   - `carrying_members` / `carrying_premises` with the breadth-first walk correctly implement the narrower reading.
     They follow members at `P` in a satisfied term at `P` (none at `T`), then `validity` entries with `sat = P` on
     subjects at `P`, and `record` entries with `sat = P` through `current(record)`. The walk stops at subjects with
     `reliance` and carries `Reliance.records`.
   - Not following the other channels is an under-naming against the accepted default (blocker 1), not a faithful
     reading.
   - `Support._terms` is a pure refactor. It builds the same terms, `max(…, default=F)` equals the old fold from
     `F`, and the gates, domain and `j₀` member are unchanged.
   - The `a19` fast path is output-identical: without `a19`, `reliance` is `None` everywhere, so the old walk also
     returned `[]`.
   - The new cells' premises hold. The builder's mutant kills are real; my M-one-hop is killed only by A21-I2's
     two-hop cell, so no new attribution cell covers a multi-hop path.
   - Note: `carrying_premises` ignores `offer_currency` certificates, which is another unfollowed channel.
2. **Blocker 2 (B3): repaired.**
   - Absorbing the output away and back is a legitimate signed trajectory: two absorbed foreign pushes, with
     `UNKNOWN` from `History.produced`, the real owner.
   - The pins match the item-level `REVIEW` in both variants, both forms and both schemas:
     - authors and judges equal;
     - humans-only is `READY` with no fresh agent (`workflow.py` l.2438);
     - none is `WAITING ("no eligible judge",)` with the existing attention.
   - The builder's m8/m8u kill them. I ran the cells: OK.
3. **Blocker 3, first part (C2-10): repaired.**
   - `OwnFrameAndEnactedGates` matches A21 §6. It runs in the own frame (`NATIVE`, prospective) and in the enacted
     state, with `j₀` absent, the eligible set exactly the `QUALIFIED` decision, that decision's currency `T`, and
     every other factor `T`.
   - `mgp` discriminates at the own-frame value.
   - The narrowed fixture patch is correct: exact modes, an unpatched refusal pinned by parsing `genesis.py`
     l.241/414's message, and the patch scoped to prepare and admit. Its claim limit is accurate. The disposition
     reasoning is wrong (blocker 2 above).
4. **Blocker 4 / C3.**
   - `CoveredMove4` is signed and admitted, but its premise is below §4.3 (see the opening judgment).
   - m4 is discriminated on an admitted history. If `EXACT` is enforced, that history becomes unreachable, and m4
     returns to an equivalence question. My C3-reopen result is evidence for that argument.
   - Row 2 (a)'s `REVALIDATE` strands the same way, and earlier (executed above).
5. **Merge and detailing.**
   - The code merge is clean: `src` equals `38bf0cd1a`'s, the tests equal `fa728e375`'s plus the attribution module,
     and `git diff --check` is clean.
   - Revision 3e is set, both 3e notes are kept, and items 15-18 are added.
   - Defects: blockers 1 (items 12 and 16), 2 (item 18), 3 and 4 (item 17).
   - Item 15 (B3 closed) is accurate.

## What I ran

All at `c8b738655`, from `orchestrator/`, with `PYTHONPATH=src`, the `ssds-runtime-20261115` interpreter and `-B`, at
most two processes, load below 3.5.

| Run | Result |
|---|---|
| `test_a21_attribution` | Ran 8, OK |
| `test_a21_frames` | Ran 12, OK |
| `test_fitness` | Ran 35, OK |
| `test_rereview_build -k test_rr11 -k CoveredMove4` | Ran 18, OK |
| Probe: `CoveredMove4` end-state dump and row 2 (a) covered move, both schemas | Ran 7, OK; output quoted above |
| Probe: `EXACT` form 1 and row 2 (a), plus the A-8 required-`REVIEW` channel | Ran 3, OK |
| Probe: deployed-mode carrier and cutover record (`Window` subclasses) | Ran 17, OK; 13 of them are `Window`'s originals, collected by mistake |
| Probe: deployed-mode full cutover | Ran 1, OK; run three times while I adjusted its printing |
| Mutant M-one-hop (`queries.py` l.501, no walk through subjects at `P`), on `test_a21_attribution`, `Leg1Transitive`, `Leg1` I2 and `Order` | Ran 19, 1 failure: `Leg1Transitive.test_a21_i2_two_hops` (killed) |
| Mutant C3-reopen (`workflow.py` l.1560, `any(p.discharge() == "OPEN")`), on `-k rr7 -k CoveredMove4` | Ran 6, 2 failures (`CoveredMove4`, `CoveredMove4Schema2`, which now derive `REREVIEW`); the 4 earlier RR-7 cells pass |

- The mutants ran on copies of `src` under the scratchpad.
- The probes were temporary modules in the clone, since removed. Copies are in
  `/tmp/claude-1000/s/893777197565/scratchpad/probes/`, and logs in `/tmp/claude-1000/s/893777197565/scratchpad/runs/`.
- The clone is clean at the candidate. I committed nothing, pushed nothing, used no network and did not touch `~/.ssds`.

## Not examined

- The full suite, `test_a21_reliance` as a whole, and the gate-core modules.
- Re-running the builders' mutants (m4, mgp, m8, m8u, M-all-members, and so on).
- A governed-transformation variant of the covered move, with no `INTAKE`.
- Any `INTAKE` disposition at `CoveredMove4`'s end state.
- Whether contracts verified by checks rather than review could keep a part `DISCHARGED` across an `EXACT` move.
- Evidence and gate-decision variants of blocker 1's channel.
- Integrating a deployed-mode cutover for the A21 module's multi-subject shapes.
- Whether the real `/4` ruleset opt-in is deployable.
- Replay, a live ledger, and F1.

## Required answers

1. **Material findings.** The four blockers above, and the SERIOUS CHALLENGE narrowed and re-aimed. Sol's blockers 2
   and 3 (C2-10) are repaired, and the merge is clean. No agents were launched.
2. **Realized results.** Yes. I reviewed and ran tests, probes and mutants as gate evidence for this check.
   - **Examined:** the candidate diff; the support and query source; the Admission review minimum; the mode writers;
     the cutover and unit-cutover owners; C3 and the item route; catalogue §4.3, §4.4, §7.3, §10.2, §13.7 and §18.3;
     Manual §4.2-§4.4; A21 §4 and §6; SD-313; detailing revision 3e; and the runs listed.
   - **Not examined:** as listed above.
3. **Variants.** Yes.
   - **Mutants:** two of my own (M-one-hop, C3-reopen), chosen before I saw results, one on the A-8 walk and one on C3
     that tests the repair record's proposed remedy.
   - **Probe variants:**
     - `CoveredMove4`-class versus `EXACT`-class part reviews, chosen after reading §4.3 to test the challenge's
       premise;
     - `plan.work` `UNGOVERNED` versus `LEGACY`, plus one full-cutover probe;
     - one A-8 channel probe.
   - **Changes after results:** the full-cutover probe was edited twice to print genesis modes, which changed no
     assertion. The `Window` probe collected extra original tests by accident.
   - **Data:** the repository's development fixtures, with no held-out set.
   - **Lineage:** all variants are from `c8b738655`.
