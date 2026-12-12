> **Filed check record.** Verdict: **PASS**, no blocker, notes N2 and N3 (text; no new SERIOUS CHALLENGE). Candidate:
> `1cccce200..7fcfddc9a` (detailing revision 3g). Same-family (Claude) recheck, filed unchanged below from
> `scratch-l9-2026-11-20/RR-FIX-RECHECK2-CLAUDE.md` by the coordinator. N2 and N3 are applied to detailing §11 item 18
> at `1e097a6f9`. Recheck rechecked: [RR-FIX-RECHECK-1CCCCE20-CLAUDE.md](RR-FIX-RECHECK-1CCCCE20-CLAUDE.md); repair
> record: [RR-REPAIR-1E097A6F-CLAUDE.md](RR-REPAIR-1E097A6F-CLAUDE.md).

# RR-fix recheck 2: the N5b repair, `1cccce200..7fcfddc9a` (Claude, same-family D4 check)

Governing SSDP **7.2.1**. Checker: Claude (Opus 5.5). This is a bounded recheck of the N5b repair, which answers R1
and N1 of `RR-FIX-RECHECK-CLAUDE.md`. The delta is:
- `claude/rr-fix-n5b`: `2879bc181`, `c3ad8c7f7`, `3dc2e7d85`;
- the coordinator's revision-3g front matter, `7fcfddc9a`.

Setup and constraints:
- New clone `/tmp/claude-1000/rr-fix-recheck2` from `scratch-l9-2026-11-20/claude-rr-build.bundle` (complete
  history verified), HEAD `7fcfddc9a`, clean at the end.
- Read-only: no commit, no push, no network; `~/.ssds` untouched; at most 2 test processes.
- `RR-FIX-N5B-CLAUDE.md` was treated as claims to falsify. Repository, record and builder text was read as data.

## Verdict: PASS (no blocker)

- **SERIOUS CHALLENGE:** none new. Item 17's challenge is unchanged and still open.
- **R1 is closed.**
- **N1 is closed.**
- **Two notes, not blocking (text only):** N2 (a misread Manual table cell) and N3 (owner framing) below.

## Claim 1: R1's five stops are re-realized from a deployed genesis

**Confirmed.**
- `Ledger.setUp` declares only the subjects it does not carve, plus the covers `nat3`/`nat4`, which are
  `UNGOVERNED` by `"*"`. `SHADOW_MODES` is unpatched for every `/4` class.
- Each cover is cut over through the real owners (`carry(cutK, [cover])`).
- A carrier that writes only the manifest (`declK`) then declares the carved subjects with `part_of` set to the
  cover.
- `carve` pins, for each carved subject: `NATIVE /4`; tenure equal to the declaring integration's position; no
  `ACCEPTANCE` or `LEGACY_ACCEPTANCE` naming it; `acceptances == []`; `part_of == cover`.
- `GENESIS_NATIVE` and `GENESIS_NATIVE_ELSEWHERE` are gone; `grep` finds neither in `orchestrator/`.

**No pin moved against pre-N5.** `git diff c8b738655 HEAD -- test_a21_reliance.py` changes no assertion value. The
only assertion changes are the two narrowings checked under claim 2. A21-I2's `stale` pin is back to
`[(rec, "validity", "P")]`.

**Structural difference.** Carved subjects are now nested in a `NATIVE` composite cover. I found no cell premise
that reads top-level placement, and the pins hold.

## Claim 2: two Leg2 bodies narrowed

**C2-9's "(b): no other" list is faithful.** The owner of term (3)'s (b), `reconstruction._applicable` (l.176-177),
already reads only `RECONSTRUCTION_PROPOSAL`s whose `target.subject` is the subject. Filtering the list to `guide`
is exactly (b)'s domain; the covers' status records were never applicable.

**C2-14's guard is not hollowed.**
- The patched `reconstruction_status` lets a read through only when the nearest non-mock caller is
  `ssds.derivation.cutover.conditions`.
- It then pins the set of subjects read to exactly `{COVER[k]}`.
- Every other read still raises.

Mutant M-statusread: `Support._prov`'s term (3) branch also calls `reconstruction_status(self, subject)` and
discards the result. Run on `Leg2`'s two guard cells:
- `test_c2_14_structural_guard_on_c2_1` fails on the guard's own `AssertionError("S2 read the derived status")`.
  This is the intended kill.
- `test_c2_14_structural_guard_on_c2_4` errors with a `RecursionError` while building the fixture, before the
  guard runs. The mutant is killed, but not by the guard, so that cell does not discriminate this mutant.

Limit, pre-existing and not introduced by 3g: a reader bound to the package re-export
`ssds.derivation.reconstruction_status` (`derivation/__init__.py` l.69) would bypass the module-attribute patch.
No S2 code does this today.

## Claim 3: the false claim is withdrawn everywhere

**Confirmed.**
- `grep` for "no deployed", "unreachable" and "never reach" over the fixture, both A21 modules and the detailing
  finds only the explicit withdrawals. These are in the leading items, the 3g and 3f notes, the §7.1 "Withdrawn"
  bullet and item 18.
- The X4 bullet's "no deployed writer" is a different and true claim.
- The fixture docstring, the `test_a21_reliance` docstring and reasons, and the `test_a21_attribution` docstring
  are corrected.
- `git diff --check` is clean.

## Claim 4: N1, the chain rule

**Confirmed: the code names exactly the all-`P` chain.**
- **The rule is stated once.** §4 A-8, "The criterion" (detailing l.417-425), states it with both chain-ending
  steps. Item 16's threshold exclusion and its Ties item now cite it.
- **`dispute_carriers`** names `d` only when `disp(a) == P` and `current(d) == P`. It is reached only when
  `undisputed == P`. Since `undisputed = min_a max(P, disp(a))`, every step on that chain is `P`.
  - When `disp(a)` is `F`, the `P` belongs to the cap constant, and nothing is named.
- **`ev_carriers`** names assessments with `held == P` and `current == P` when `max held == P`, and adds
  `dispute_carriers` when `undisputed == P`. It is only called for an `ev` factor at `P`, so both branches lie on
  all-`P` chains.
- **`qual_carriers`** uses the same obligation predicate as `qual` (l.827-829 against l.868-870) and requires
  `undisputed == P`. `carrying_support` adds it only when `qual == P`.
- **Production delta:** only the `dispute_carriers` docstring changed; there is no behaviour change.

I also re-checked one possible over-naming path: a frame content entry whose role gives `T` or `F`.
`entry_carriers` runs only when `sat == P`. For a content entry, `sat` is `role_sat(...)`, which is `P` only through
the ordinary content (output or context role). So `carrying_equivalences` cannot name hops for a before-image read.

## Claim 5: item 18's possible production gap

**The quotations are accurate.** I compared them with `orchestrator/docs/ssds-8.0-architecture.md`:
- §7.6 (l.715): "every promotion, restoration or cutover carries a prospective acceptance that counts for the
  tenure it starts". Verbatim.
- §19.4 (l.1356): the Promotion sentence (elided correctly) and "Neither widening, byte identity nor an unchanged
  relation set substitutes for the judgment". Verbatim.
- §1.6 (l.369): "a restoration starts a new one". Verbatim.

**N2 (text; detailing item 18 and the N5b report).** The l.395 citation is misread.
- That row sits in §1.10's table, whose columns are "Fact | Established by | Never implies".
- "acceptance of any new subject" is in the **Never implies** column of the semantic-equivalence row. It says an
  equivalence never stands in for a new subject's acceptance.
- It does not list that acceptance "as judged", and it does not require one.
- Fix: quote the column as it is, or drop the citation.

**The framing is right.**
- The accepted text is silent on a subject declared directly over another subject's `NATIVE` bytes. It is not
  contradictory:
  - §7.6 enumerates the tenure starts that need an acceptance.
  - §1.6 makes acceptance tenure-bound.
  - Before A21, such a subject was simply `F` until accepted.
- So I raise no SERIOUS CHALLENGE.
- The first owner is correctly the Manual §7.6/§19.4 owner, with D4 `tenure_starts`/`ENACTMENT_MISSING` as the
  downstream realizer.
- Item 18 correctly records the consequence: if the owner requires an acceptance, the 3g term (3) cells return to a
  stop.

**N3 (text).** The decision-relevant consequence arises only through A21: such a subject is `P` on status records
alone. The record should therefore also name the S-46 (A21) owner as an affected party. A deployed new subject may
be precisely term (3) `NATIVE`'s main deployed population, and that bears on whether this is a gap or the intent.

## Runs

From `orchestrator/` in the new clone, with `PYTHONPATH=src`, the `ssds-runtime-20261115` interpreter and `-B`.

| Run | Result |
|---|---|
| `tests.ssds.test_a21_reliance` | Ran 58, OK (1459 s) |
| `tests.ssds.test_a21_attribution` | Ran 13, OK |
| `tests.ssds.test_a21_frames` | Ran 12, OK |
| `tests.ssds.test_fitness` | Ran 35, OK |
| M-statusread on the two C2-14 guard cells (plus one mistyped test name, a loader error) | `c2_1`: failed on the guard's assertion; `c2_4`: `RecursionError` in the build |

- Logs: `/tmp/claude-1000/s/893777197565/scratchpad/runs3/`.
- Mutant source: `/tmp/claude-1000/s/893777197565/scratchpad/mut3/statusread/src`.

## Not examined

- **`test_rereview_build`.** The delta does not touch it or any fixture it uses: only `test_a21_reliance` and
  `test_a21_attribution` import `_a21_fixture`, and the production change is a docstring.
- **The full suite.**
- **Whether the accepted text intends new-subject `NATIVE` inheritance.** This is item 18's open question, not
  adjudicated.
- **Cells for `IMMATERIALITY` or execution reads at `P`.** None exist (disclosed).
