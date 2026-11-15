# Same-family re-check: L8l named-offer rebuild at dab2246c

- **Candidate:** `dab2246c1fb57a30d8a933b4c8e84abcbb3bb860`, branch `claude/l8l-sd206-rebuild`, parent `0eb94c41`.
- **Governing:** SSDP 7.2.1.
- **Reviewer:** Claude, the same family as the author.
- **Prior report:** `SAME-FAMILY-CHECK-SD206-207.md`.
- **Where the probes ran:** a clone at `/tmp/claude-1000/recheck`, with mutants and probes under `/tmp/claude-1000/rc/`. The repository was not edited.
- **How the repair delta was isolated:** by diffing against the previously reviewed working copy (`/tmp/claude-1000/sd207-review/cand`). Only `offer_basis.py`, an `engine.py` comment, the test module and the draft changed.

## Verdict: NO-PASS

Every earlier finding I re-checked is repaired: B1, B2, N1 as specified, N3 and N5. However, the N1 repair opens a new reproduced fail-open path, B-R1 below.

## SERIOUS CHALLENGE (carried forward, still open): the brief-to-admission window

- **Code now:** it anchors every judgment at `position - 1` (`offer_basis.py:263-267`). Admission and replay both read that same anchor.
- **Replay divergence:** none. The new control `test_movement_between_issue_and_admission_is_judged_and_replays_alike` admits the late review, records `moved() == ['uncovered.md']` as judged, stays current on a cold re-derive (`wf()` re-reads the chain), and integrates.
- **Still unsettled:** the semantic question. Is movement between a reviewer's brief and its admission "judged" under SD-206 (b) and (c)?
- **Where it is recorded:** the draft records the question as open (draft line 54). The stakeholder decision record does not.
- **What it gates:** this does not gate the repair, but L8l acceptance stays conditional on the stakeholder's disposition.

## Blocker

**B-R1. A carrier that takes an offered change and edits it gets an empty context, so it integrates without widening. Reproduced.**
- **Where:** `offer_basis.py:202-209`.
  - "Taken" means the carrier's final content equals the offered content exactly (`carrier_after.get(path) == offered.get(path)`).
  - When no path qualifies, the N1 repair now builds an empty, always-holding basis (`units = ∅`, `whole_tree = False`).
  - At the parent, that case returned `None`, which failed closed: unresolved, so every PASS was refused `STALE_BASIS`.
- **Probe:** `/tmp/claude-1000/rc/probes/test_recheck_probe2.py`. The same offered `plans/work.md` is carried exactly in one run, and with one appended line in the other:

| | exact take | carried with one added line |
|---|---|---|
| brief `context` | `whole tree (unbounded)` | `[]` |
| brief `offered_changes_not_taken` | `[]` | `['plans/work.md']` |
| `uncovered.md` moves after the PASS | review lost; X ends (`contract_pending` None) | review stays current |
| integration | `REJECT OBLIGATION_PREDICATE_UNMET` | `ACCEPT ()` |

- **Why it matters:**
  - Carrying the offer's content with a trivial edit is enough to drop SD-206 (a)'s widening. That widening exists because the unrecorded author's reads are unrestricted.
  - The brief then tells the reviewer the content was "not taken".
  - This path was fail-closed at the parent, so it is a regression of this delta.
- **Pre-existing part:** the same exact-equality predicate already left edited paths unseeded in partial takes, both at the parent and in the 338a1e58 code.
- **Fix direction (proposed):**
  - Seed from every offer-changed path that the carrier also changed (`carrier_before != carrier_after`), whatever its final content. Disclose edited paths separately from paths left untaken.
  - Alternatively, keep a fail-closed result when an offer-changed path was changed by the carrier but not taken exactly.
- **If exact-content "takes" is intended:** then this is an authority question for the stakeholder, not a code fix.

## Prior findings, re-verified at dab2246c

**B1: repaired.**
- **Code:** a judgment whose X integrated at `k <= anchor` now judges `State(history, anchor).view`, the admitted head (`offer_basis.py:182-190`). Post-integration currency (`support.offer_currency` on the admitted support) compares against that same head.
- **Control:** `test_a_frame_judgment_after_integration_judges_the_admitted_state` moves `uncovered.md` after integration. The frame-X acceptance is admitted and stays current on a cold re-derive.
- **Mutant `b1old`:** it restores the old `k - 1` frame and is killed.
- **Mutant `b1`:** it is `if False`, so it always reads `frame_at(anchor)`, even when integrated. It survives.
  - My probe moved `uncovered.md`, and in a second case X's own output `plans/work.md`, after integration.
  - In both cases `frame_at(anchor)` gave a view equal to the head view (`unchanged == True`, `offer_currency == 2`) in both the real code and the mutant.
  - The `plans/work.md` refusal is an ordinary `stale_entries == [0]`. The record names a revision X never produced, so the refusal is legitimate.
  - So `b1` is observationally equivalent in every case reached. The explicit branch is a sound, clearer reading. I did not prove equivalence where an integrated X's frame no longer exists. Non-blocking.

**B2: repaired.**
- **Control:** `test_moved_widened_unit_in_a_bounded_context_is_a_lost_review` builds a bounded context, using a certificate whose basis pins only the plan.
  - Moving content outside the bound keeps the review current.
  - Moving `design.md`, a widened unit, ends the principal's X, and integration is `REJECT` with no `STALE_RETAINED`.
- **Mutant `b2`:** it deletes the widened-unit revision check from `OfferBasis.lost`. It is killed by exactly that test.

**N1: repaired as asked, but see B-R1.** A carrier that genuinely takes nothing gets an empty context, and the brief names the untaken change. `test_an_offer_the_carrier_takes_nothing_from_widens_nothing` passes. Mutant `n1` (back to `return None`) and mutant `n1b` (back to a whole tree) are both killed.

**Q3, masking by the empty-take basis:**
- **Untaken changes that are dependencies:**
  - The empty basis holds unconditionally, so it never masks another offer's context. The union is still per offer.
  - In a partial take, untaken paths that the taken change depends on still lie in the closure seeded from the taken paths.
  - Untaken content is not in the carrier's tree.
- **The masking case is an edited take,** which is B-R1.
- **A carrier whose base already holds the offer's changes** also gets an empty basis. That content reached the head through its own admitted route. I left this reasoned only.

**N3: repaired.**
- The module docstring, the `engine.py:2437` comment and the test docstring now state SD-207. The unused `supersedes` parameter is removed.
- The brief text now reads "cannot be resolved here".
- No stale "fresh judgment" or "SD-206 (d)" wording remains in `src/` or in the L8l tests. `git diff --check` is clean.
- **Minor:** the module docstring at lines 4-7 has an uneven line break.

**N5: repaired.**
- `RecursionError` is re-raised (`offer_basis.py:244-245`) before the `RuntimeError` catch.
- I checked the broad `except Exception` sites (`items.py:285`, `:407`, and `frames.py:353`). They wrap Frame and icommit construction, which does not call `offer_basis`. So the error propagates, and at the CLI it is reported (`cli.py:96`).
- **Residual, inherited, reasoned only:** a cold replay deep enough to overflow now fails loudly instead of diverging.

**Q4, determinism:**
- The judgment's own binding envelope is not read anywhere in this path.
- The only envelope read is `offers.collected_task` (`offers.py:208-241`), through `_source` for dispatcher-collected offers. It reads the earlier, already-admitted result's chain-entry objects, which both Admission and replay see.
- The memo key is `(n, original, judged_id, anchor)`. `integrating_position` filters `k <= state.n`, and `anchor < n`, so the `k <= anchor` test gives the same answer at admission and at replay.

**Q5, new stranding or unsafe-integration paths:**
- **Unsafe integration:** B-R1 is the only one I found.
- **Stranding:** none found.
  - The empty basis never waits or loses.
  - An unresolved offer still returns `None` and routes as before.
  - `lost` keeps the SD-207 split: a pending challenge on a bound waits; otherwise the context is lost.

**Not re-examined:** N2, N4 (PROVISIONAL, item `REVALIDATE`), N6 and N7 from the prior report, beyond the draft now naming PROVISIONAL and `REVALIDATE` as unexercised. They stand as recorded.

## What I ran

- **Changed module:** `tests.ssds.test_gate_lift_l8l_intake_merit` at dab2246c, 24 tests, OK.
- **Mutants,** each on a full copy with `os.environ` inherited:

| Mutant | Change | Result |
|---|---|---|
| `noop` | comment whitespace | survived, as expected |
| `b2` | delete the `lost` unit check | killed |
| `b1` | integrated branch off | survived; equivalent in every case reached |
| `b1old` | `k - 1` frame | killed |
| `n1` | empty take gives `None` | killed |
| `n1b` | empty take gives the whole tree | killed |

  Logs are in `/tmp/claude-1000/rc/*.log`.
- **Probes:**
  - Post-integration frame-X acceptance, run on the candidate and on mutant `b1`, after moving `uncovered.md` and after moving `plans/work.md`.
  - B-R1, exact take compared with an edited take.
- **Neighbouring modules, all OK:** `test_gate_lift_l8l_admission`, `l8l_copy`, `l8n_carrier_refusal`, `l8n_human_carrier`, `l8n_publication` and `test_briefs`.

## What I did not run

- The full suite.
- `test_gate_lift_l8k_l8n_activation`.
- The repository acceptance workflow, including distribution parity and the Orchestrator Core snapshot.
- Cold-replay byte equality of derived outputs.
- Dispatcher-collected offers under the new anchor.
- A proof that mutant `b1` is equivalent where an integrated X's frame does not exist.

## Scientific-check answers

- **Material findings:** B-R1 (new blocker, reproduced), the carried-forward SERIOUS CHALLENGE, and the re-verifications above. I launched no agents.
- **Realized results or gate evidence:** I produced no gate evidence. I ran tests, mutants and probes on private copies, and these are review evidence only.
  - **Examined:** the repair delta in `offer_basis.py`, its consumers in `support.py` and `admission/currency.py`, the `offers.collected_task` envelope read, the broad exception handlers, and the new tests and draft text.
  - **Not examined:** the items in "What I did not run", and N2/N4/N6/N7.
- **More than one variant:** yes.
  - Six mutants, chosen in advance to discriminate the repaired branches.
  - Two probe families. The post-integration probe was extended once after seeing results: I added a pre-admission `stale_entries`/`offer_currency` split to attribute the `plans/work.md` refusal. The B-R1 probe compares two variants, exact and edited take.
  - All of it used the same signed fixture data, with no held-out data.
  - Lineage: one session, nothing delegated or resumed.
