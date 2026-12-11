> **Filed check record.** Verdict: **PASS**, no blockers, notes N1-N5 (no SERIOUS CHALLENGE). Candidate:
> `51e1373fe..a520cc051` (slice 2, A21). Same-family (Claude) check, filed unchanged below from
> `scratch-l9-2026-11-20/RR-BUILD-SLICE2-CHECK-CLAUDE.md` by the slice-3 builder. Its notes are disposed in slice 3; see
> the build record [RR-BUILD-1E371ECC-CLAUDE.md](RR-BUILD-1E371ECC-CLAUDE.md).

# RR-BUILD slice 2 (A21): same-family D4 check (Claude, 2026-12-11)

**Verdict: PASS.** No blockers. Five notes follow; none of them is a required check left unexecuted.

- Governing: SSDP 7.2.1.
- Candidate: `git diff 51e1373fe..a520cc051` on `claude/rr-build`. HEAD was confirmed as `a520cc0516eb`.
- Clone: `/tmp/claude-1000/rr-s2-check`. Read-only: nothing was committed or pushed, there was no network use, and `~/.ssds` was not touched.
- Authority read: the catalogue's A21 rule (§5.5); the accepted draft (`PROPOSED-LEGACY-RELIANCE-AMENDMENT-DRAFT.md`) §2 R-1 to R-6, §3, §5 and §6, and §7 items 2, 2b and 4; detailing revision 3d §4 (A-1 to A-10), §5, §7.1, §7.4 to §7.6, §10 and §11.

## SERIOUS CHALLENGE

None. The accepted equations were realizable as written. I found no contradiction between the catalogue rule, the A21 draft and the detailing.

## Blockers

None.

## Term-by-term reconstruction (code against the accepted text)

**`Support._valid` and `reliance`/`_prov` (`derivation/support.py`).**
- Acting test: `j0` joins only when no member of `acceptances(s)` (ACC) acts. When a member acts, `reliance` is `None`, and the old early `return F` and loop run unchanged. Non-acting members stay in the join at their own value (`F`), never `P`.
- `base`, `ok` and `qual` now also apply when ACC is empty. In `j0`'s term, the required kinds and the evidence bind. Its gates follow A19's mode rule (empty for `LEGACY`) and are `()` under term (3). This matches R-2 and R-5; R-5b is not built.
- `deps(("valid", s))` already holds the required-judgment, gate and `support_nodes` nodes whether or not ACC is empty, so `j0` reads no node outside the evaluation graph. `static_deps` is unedited, and C2-14 passes.
- The partition goes by kind first, then mode:
  - kind or mode `UNCLASSIFIED`: no fallback;
  - kind `EXTERNAL`: term (2);
  - mode `LEGACY`: term (1);
  - mode `NATIVE` or `UNGOVERNED`: term (3);
  - any other mode: no fallback.

  So term (1) excludes `EXTERNAL`, as X7 requires.
- Term (2): any `EXTERNAL_CONSULTATION` whose outcome is in `ADVERSE_CONSULTATION`, whose target equals the current triple (the same exact-dict comparison as `authorize._external_codes`), and that acts and is unsuperseded blocks. "Any one" is X8 / SD-313.
- `ADVERSE_CONSULTATION` moved to `outcomes.py` with the same four values, and `authorize.py` imports it; there is no other user.

**`reconstruction.ancestor_records` (term (3)).** Evaluation order: minimum, (d), (a), (b), (c), as A-5 requires.
- **Minimum:** `policy.reconstruction_minimum(domain)`, which is the policy key, else §0.6's default, else `None`, which means no ancestor.
- **(d):** an adverse `ACCEPTANCE` or a gate `REJECT` (`target.subject` triple) on the exact current triple with `stands_adverse`. There is no acting test, as the C2-10 note says.
- **(a):** some record from `_applicable(hop = base > F, cont = False)` that counts, names the current rev (the generator already fixes the current scope), is `cont`, and has a level of at least the floor. Only (a) carries `cont`.
- **(b) `base > F` hops without `cont`:** every counting record that `_applicable` yields is at least the floor. It reads withheld records (R17), and the exact triple is bridged by definition. `base` is exactly the catalogue's list: acting, unsuperseded, not `REVOKED` or `BLOCKED`, `cont`, `tgt`, unvetoed, independent.
- **(c), per SD-308:**
  - It covers every `ACCEPTANCE` whose `target.subject` is `s`, on any scope and any rev.
  - A passing one blocks only when `acts`; an adverse one blocks whether or not it acts. In both cases `counts_for_tenure(rid, s)` must hold, which is `ten(j)` verbatim: the prospective own-enactment filter in a `/4` frame that starts the tenure, otherwise admitted at or after `τ(s)` or bound to it.
  - This is the adverse literal test.
- **No S2 read:** nothing reads `current`, `valid`, `values` or `reconstruction_status`. The only S2 work is `binds_tenure`'s solve of a separate, earlier-integration frame `Support`, which the accepted text allows ("an earlier integration's derivation").

**`_applicable` and `_equivalence_paths(..., hop)`.**
- I compared the code with the base's `reconstruction_status`. The proposal list, the scope interval, `first_seen`, the `_superseded`/`REVOKED` filter, the source-occurrence test, `_vector`/`_same_meaning`, and the counting predicate are unchanged.
- `reconstruction_status` passes `hop = current == T` and `cont = True`, which reproduce the old `support.current(rid) != T` and `not state.cont(rid)` exits.
- Both the empty-result path (`OPAQUE`, `()`, `()`) and the status reduction are the same. `State.record(rid)` is `records[rid].record`, so reading `fields.status` through it is the same read.
- Conclusion: `reconstruction_status` is semantically unchanged.

**System and schema scoping.**
- `_prov` first tests `a19(s)` (system `/4` and schema 2 at `s.n`), with short-circuit evaluation. Off that route, `reliance` is always `None`, so `_valid` takes the old path, including the early `F`, and `_provisional_reliance` emits no line.
- Executed contrasts: `Leg1Frozen` on `/1`, `/2` and `/3`, `Leg1Schema1`, `Leg3Frozen` and `Leg3Schema1`, all `F` with no A21 line (in my run, below).

**`queries.blocked` (A-8).**
- The A21 lines are appended after the existing reasons, and the whole leg is guarded by `valid(subject) == P`.
- The subject line comes first. Its term (3) suffix lists `Reliance.records` in ledger order.
- Then the dependent walk:
  - It goes over the `validity` entries of ACC members' bases.
  - A visited set bounds it; the start subject is pre-marked.
  - It continues through subjects that are at `P` but have no `reliance`.
  - It records each A21 subject reached once, in a dict keyed by subject, and emits them sorted by unit id.
- That is the A-8 order: fixed, deduplicated, independent of ledger, basis and walk order.
- Gate cores carry the lines through the unedited `gate_core.py` l.99 and l.223. A21-I4 (cross-process render, then Admission) passes in my run.

**Moved pins.** I checked every pin edit in the diff against the A21 §5 rows. All of them are at the forecast sites (§7.6, A21 §6), and each new value is what the accepted rows imply, not merely what the code now gives:

| Pin | New value | A21 row |
|---|---|---|
| `test_a19_legacy_approvals` l.92 | `P`. The gated domain's gates are empty for `LEGACY` under A19's mode rule, as A21 says ("A19's mode rule") | L6 |
| l.121 | admitted at `P`, then `T` after the import | N4, then L1 |
| l.141 | `P` | L7 (stale import) |
| l.149 | `P` | L8 (wrong scope) |
| l.185 | `P` | L7 / L6 (integrated before the new revision's import) |
| l.224 | `P` | L8 (ended tenure after rollback) |
| l.249 | `P` | L8 (old-tenure import of the same triple) |
| l.286 | `P` | L6 (a work approval is no acceptance) |
| `test_phase_g_7bii_consumers` l.136 | `P` | L6 |
| `test_phase_g_7biii_unit` l.856 | `P` | L8 (the old import covers no enlarged scope) |

- Docstring-only changes: E-2, F-Q13-E2, E-3 and T18's docstring keep their values (`/1` and schema 1), under R-3.
- "No unforecast pin moved" rests on the builder's runs of the seven `/4` modules. I did not re-run them.

## Disclosures, judged

1. **M-currency and M-status killed only by `RecursionError`.**
   - *Is it a real kill?* In the mutation sense, yes: the cells fail. But an error kill does not show that the cells can tell `current == T` hops from `base > F` hops by value.
   - *What I ran.* So I built a value-level variant, MC1: the hop is `base > F` and currency `T`, with currency read from a side `Support` of the same state with A21 off, so nothing re-enters.
   - *Result.* MC1 is killed by value. C2-4 fails at l.557, the post-`g`-failure assertion: it gets `P` (`(1, (3, (exact,)))`) instead of `F`. C2-5 fails at l.574 the same way. The cells do discriminate the accepted semantics.
   - *No latent production hazard.* The recursion is same-instance re-entrance into `Support._solution` (a `cached_property`) while that solve is running. Legitimate currency readers (the inspector in `interface/operations.py`, the cutover conditions) call `reconstruction_status` after the solve. On the S2 path, `binds_tenure` → `enactment_preflight` calls it on a separately built `Support(State(k-1))`, a fresh instance over a strictly shorter prefix, so the recursion is bounded and never re-entrant.
   - This is a property of the base, not something A21 introduced. C2-14's guard confirms that nothing in the S2 solve reads the status on C2-1 and C2-4. Those guard fixtures have no integrations; I examined that path from source only.
2. **The `"; status records r1, r2"` suffix in ledger order** conforms to A-8: "The subject line comes first, with its term (3) status records in ledger order."
   - `Reliance.records` is `_applicable`'s order, which is `State.by_kind`, sorted by `(position, rid)`. That is a function of the persisted ledger alone, so it is deterministic across processes.
   - The suffix lists all counting bridged records (those (a) and (b) read), which is "the status records `reliance` read".
   - This is not a non-determinism.
3. **The C2-10 variants not built are not required.**
   - *The `NATIVE`-subject pending variant.* §7.5 lists M-member's killers as L13 and L14. It notes only that C2-10 could kill M-member with a `NATIVE` subject. R10's own example is an `UNGOVERNED` subject, and M-member is killed.
   - *Own-frame gated `P`/`F`.* A21 §6 places three controls under "own frame and enacted". Two arguments make the builder's placement adequate:
     - The builder ran `T` in the own frame and in the enacted state, and `P` and `F` with an acting `ADMITTED` acceptance at the admitted head. That is R15's own shape, which A21 itself cites for `F` ("as in R15"). It is the same `_valid` equation as the enacted state (an acting ACC member).
     - The property that tells the own frame apart, `j0` absent, is asserted directly there (`value(own) == (T, None)`, `reliance` is `None`).

     It is a deviation from the literal placement with no loss of discriminating power (note N1).
4. **"Abandoned" built as "replaced" is faithful.**
   - A21 says "abandoned or replaced".
   - No derivation fact distinguishes an abandoned enactment from a pending one: `State.acts` is false outside its own frame and before integration.
   - The replaced cell also checks the other enactment's frame. Together with the pending cell, it covers abandonment.
5. **R13 refused `REF_TARGET` is the owner's real behaviour.**
   - Probe P1 (below): the status record on `spec` (`EVIDENCE_SPEC`, domain `None`, `UNGOVERNED`) gets `REJECT` with `refused = ((rid, ('REF_TARGET',)),)`, and `reconstruction_reference_code` at the head gives `REF_TARGET`.
   - The reason: `_subject_scope` is `None` outside D1-D4, so no view in the scope interval carries the rev.
   - The cell itself asserts only `F`/`None` and passes `got` as a message, so it does not pin the code (note N3).

## Notes (non-blocking)

- **N1 (record; the detailing author decides).** C2-10's `P`/`F` controls run at the admitted head, not in the own frame. See disclosure 3. Record this in slice 3's records as a disclosed realization, beside B3.
- **N2 (coverage gap outside the required set; detailing owner).** My mutant MC3, which makes (c) count adverse acceptances without `ten(j)` (the over-blocking direction), **survives** on all of `Leg2`, `Gated` and `test_a21_frames`.
  - A-7 and R-6 say an old-tenure adverse acceptance on another triple does not block in a new-tenure frame, or after another enactment starts a new tenure. No cell pins that: `PreTenureAdverse` is on the exact triple, so (d) catches it either way.
  - A21 §6 neither lists such a mutant nor requires the cell. M-adverse-acting pins only the under-blocking direction.
  - The defect class fails closed (`F` instead of `P`). It is worth one cell in slice 3, or an explicit limitation: R10a's adverse frame acceptance on another triple, then a new-tenure frame of `s` gives `P`.
- **N3 (D4 build, cosmetic).** Two cells claim more than they assert:
  - `Gated.test_c2_11...`'s docstring says "so does an adverse ACCEPTANCE (in tenure here...)", but the body asserts no adverse acceptance. It checks that `doc` stays `P`. The adverse-`ACCEPTANCE` leg of (d) is pinned only by `test_a21_frames.PreTenureAdverse`, which kills a (d)-without-`ACCEPTANCE` variant, since its (c) filter is asserted false.
  - The R13 cell does not assert `REF_TARGET`.
- **N4 (A-8 wording, detailing owner, low).** The dependent walk reads the bases of every ACC member, as A-8 says (`w.d.acceptances`), including non-acting ones such as a pending frame import. So a subject at `P` through `j0` can also get a "provisional through t" line from a non-acting member's basis. This conforms to A-8's text but can over-name. It was not reached in any cell.
- **N5 (fixture convention).** The `NATIVE` subjects of leg 2 are declared at genesis through the widened `SHADOW_MODES` patch that `RequestFixture` and about a dozen existing modules use. That is a genesis-admission patch §7.1's exception list does not name. The derivation reads only the admitted mode, and the frame cells reach `NATIVE` through real cutovers, so I judge it immaterial. It is disclosed here because §7.1 says "no patched owners".

## What I ran (exact results)

Python: `/tmp/claude-1000/ssds-runtime-20261115/bin/python -B -m unittest`, run from `orchestrator/` with `PYTHONPATH=src`. At most 3 processes ran at once; the load average was about 3-4.

| Run | Result |
|---|---|
| `tests.ssds.test_a21_reliance` | Ran 57 tests in 159.840s, OK |
| `tests.ssds.test_a21_frames` | Ran 8 tests in 58.411s, OK |
| `tests.ssds.test_gate_core_c1` (gate-core module) | Ran 21 tests in 63.176s, OK |
| `git diff --check 51e1373fe..a520cc051` | clean |
| Probe P1 (R13; a `Leg2Minimums` subclass, not committed) | `REJECT () ((rid, ('REF_TARGET',)),)`; `reconstruction_reference_code` = `REF_TARGET`; `spec`: `UNGOVERNED`, `EVIDENCE_SPEC`, domain `None` |

Mutants were run by my own harness, `/tmp/claude-1000/s/893777197565/scratchpad/chk/mut_chk.py`. Each mutant gets its own copied `src`, with tests run from this clone. Logs are in `/tmp/claude-1000/rr-s2-check-mut/`.

| Mutant | Change | Cells | Result |
|---|---|---|---|
| noop (`noop2`) | comment only in `ancestor_records` | `Leg2` and all of `test_a21_frames` | survived: Ran 22, OK. A first `noop` run was cut off when its detached process ended; that is a harness artifact, re-run as `noop2` |
| MC1, value-level M-currency | (a)/(b) hops: `base > F` and currency `T`, from an A21-off side solve | C2-4, C2-5 | **killed**, failures=2: C2-4 l.557 and C2-5 l.574 give `P` instead of `F` |
| MC2, (c) on the exact current triple only (term (3)(c)) | `_triple(target) != triple` replaces "any triple of `s`" | C2-9, R10a | **killed**, failures=2: both give `P` instead of `F` |
| MC3, the adverse literal test without `ten(j)` (term (3)(c)) | an adverse acceptance blocks regardless of `counts_for_tenure` | `Leg2`, `Gated`, all of `test_a21_frames` | **survived**: Ran 28, OK (N2) |

## What I did not examine

- The seven `/4` status-proposal modules, `test_a19_legacy_approvals` in full, the other gate-core modules (`test_gate_core_slice2`, the six `test_gate_slice2b_*` modules, `test_gate_lift_l9h_stakeholders`), and slice 1's schema-2 `REREVIEW` modules. I did not re-run them; "no unforecast pin moved" rests on the builder's report.
- I did not re-run the builder's 30 named mutants; I re-ran only my own three plus the no-op.
- I did not run the full suite, replay or the cache. Those are slice 3's (C2-14's replay, RR-15, A20-8).
- I did not run C2-14's structural guard on a fixture with integrations, where `binds_tenure` → `enactment_preflight` runs. That path was examined from source only.
- A-7's intervening-signature edge, an L10 disclosure (§11 item 9).
- A21-I5 (ii), which is optional and was not built.
- Brief rendering beyond what A21-I3 asserts.
- Dispatcher scheduling.
- Revision 3d's slice-1 text (the c2p row, B3) beyond reading it. B3 stays a carried, unexecuted required variant for slice 3 and the Sol review, as §11 item 15 says.
