# Same-family check of L9b's repair `c7dadf8c` (on `1b4f00de`)

Reviewer: Claude, independent same-family check under governing SSDP 7.2.1. Read-only on the clone
`scratchpad/l9b` (branch `claude/l9b`, `c7dadf8c`); `git status` is clean after the check. Subject: `git diff 1b4f00de
c7dadf8c`. Everything in the repository, the record's reasoning included, was read as data.

## SERIOUS CHALLENGE

None. The owner texts settle each of the four behaviours. Where they leave a choice (R198's gate per token; A10
decision 5's route, which I3/SD-163 realizes as `REVALIDATE(x)`), the record makes the choice openly and inside D4
authority.

## Verdict: NO-PASS

There is one blocker, B1, and it is small: R198's allocation is not applied to one refusal in its own class. C9-G6,
A9-G18 and A9-G7 are real defects, closed for the inputs the record targets, with no regression found. The full SSDS
suite passes: 186 modules, 0 failed.

## Blockers

**B1. R198: an ended carrier's refusal has no `ENACTMENT_FRAME` token.**
- **Where:** `orchestrator/src/ssds/admission/engine.py:1042-1050`. Earliest owner: D4, the L9b repair (R198).
- **What the record defines:** `ENACTMENT_FRAME` is "a frame not naming a fixed pending original carrier" (record §4).
  L8k's detailing (line 17) puts "stale frame" at the responsible pre-append gate and maps a wrong frame to
  `ENACTMENT_FRAME`.
- **What the build does:** `transition_problems` tokens only the carrier that has integrated
  (`mode_moves.py:143`). A carrier that ended without integrating, for example after a standing `NO_PASS`, passes
  `transition_problems`. The engine then refuses it at the same lifecycle gate as "the unit transition's carrier is no
  longer pending", with no token.
- **Evidence:** the existing `EndedCarrier.test_ended_enactment_cannot_receive_a_new_approval`
  (`tests/ssds/test_gate_lift_l8k_unit_transition.py:153-164`) asserts that untokened message. Neither the record's
  "unchanged" list nor the new tests mention this case.
- **Fix:** lead that reason with `ENACTMENT_FRAME:` and assert the token in a negative test.
- **Effect:** no admission decision changes. This is a labelling gap, but labelling is the whole of R198.

## Notes

**N1. R198: where `REF_MODE` fires, and the GR29 case the accepted model names.**
- **Where:** `derivation/mode_moves.py:144-152`. Earliest owner: the L9b record (its precedence statement), then
  L9a's index.
- **Where the build checks GR29:** `cross_mode_moves` admits only `LEGACY`/`UNGOVERNED` endpoints (`:47-48`). So the
  new check sees `UNCLASSIFIED` only in a *signed* endpoint on a legal operative crossing.
- **How L8k and the model read that case:** L8k line 17 says "Wrong from/to for a legal edge ... `REF_TARGET`". The
  A11 model applies GR29 to the carrier's *actual* modes first (`qualification/ssds80/models/a11_model.py:288-292`).
  For a record that names other modes, it gives `REF_TARGET` (`record_must_name_the_two_modes`). The record's
  `REF_MODE` for this case is a defensible reading of "forbidden mode", but it is a precedence choice. The record
  should state it as one.
- **The model's GR29 case:** `no_unit_transition_into_or_out_of_unclassified` (`cases_a11_model.py:450`) is a carrier
  that really crosses `UNCLASSIFIED`. The build refuses it at `:147` as "the carrier does not have a legal crossing",
  before the `REF_MODE` check.
- **Reachability:** none in production. Genesis `SHADOW_MODES` excludes `UNCLASSIFIED`; only a mocked genesis sets it
  (`tests/ssds/test_phase_g_step8c_ii.py:335`). So L9a's index should not count that S-5 case as matched by this
  repair. Moving the `UNCLASSIFIED` test before `:146` would cover both.
- **Order:** for a record with both faults (frame `ADMITTED` and an `UNCLASSIFIED` endpoint), the build says
  `ENACTMENT_FRAME` and the model says `REF_MODE`. No accepted single-fault case conflicts.

**N2. A9-G7: `_stale_memory` is broader than derivation's `REVALIDATE` route.**
- **Where:** `admission/engine.py:2367-2373`, `:2385`. Earliest owner: the L9b repair, then L9d.
- **Which candidates derivation ends instead:** `has_restorable` does not look at the candidate's kind. Derivation
  derives `REVALIDATE(x)` only for an item's non-investigator result (`derivation/workflow.py:1247-1258`). It *ends*
  `X` in two cases:
  - a `CONTRACT` candidate with a stale HAS, "4 result stale (no REVALIDATE for a principal, §10.3)"
    (`derivation/items.py:1533`; plan §4.9 `:4100-4103`, "for a `CONTRACT` `X` these are ends");
  - an investigator's stale result (`items.py:369-370`).
- **Effect on those:** Admission now says `CONFORMANCE_INCOMPLETE` ("waits") where derivation reads "the merit refusal
  the integration would meet". No decision changes: once derivation has ended `X`, `pending_codes` adds the non-merit
  `OBLIGATION_PREDICATE_UNMET` (`engine.py:2343-2356`), so `on_merits` was false before and after. The docstring's "as
  derivation routes it" is still inexact for these candidates.
- **A mixed case, by reading only:** a publication that stales the HAS and also leaves another non-waiting,
  state-dependent memory `INCOMPLETE` in `hits`. Derivation routes it `REVALIDATE(x)` (`items.py:459-463`); Admission
  gives `CONFORMANCE_FAILED`. I did not build a fixture for it.

**N3. The tests miss three plausible wrong repairs.** Earliest owner: the L9b tests. Each mutant was applied to a copy
of the tree, never to the clone. A no-op copy passes all 14 tests, and `1b4f00de`'s source fails 10 of 14, as the
record says.
- **M1** ignores the envelope and reads `Items.holder` in the evaluating state. It passes all 14 l9b tests and
  `test_partition`, `test_conformance`, `test_gate_lift_l2e` and `test_gate_lift_l4e`.
- **What M1 gets wrong:** the record's claim that "a later item revision cannot widen it either" is true at
  `c7dadf8c`, but nothing tests it. My probe (`check/probe_c9g6_revision.py`) amends the item's prose after issue. At
  `c7dadf8c`, b's share and the `VIOLATION` stay. On `1b4f00de` and under M1, the contract widens to the whole item and
  reads `CLEAN`.
- **M7** drops the `has_restorable` guard, so an unreadable reader would become a wait. **M9** returns
  `CONFORMANCE_INCOMPLETE` whenever `has_restorable` holds, ignoring other `INCOMPLETE` hits. Both pass the same five
  modules, because there is no unreadable-reader test and no mixed-hit test.
- **M3** (`of` instead of `holder` with no envelope) is caught, by `test_with_no_stored_envelope...`.
- **Suggested tests:** an item-revision case, an unreadable-reader case, and a stale HAS together with another
  `INCOMPLETE`.

**N4. The record's citations and consequence claim.** Earliest owner: the record.
- **(a) R160.** The quoted "It is not a `REASONS` code" belongs to R160's fork-list bullet. The same R160 lists
  `ENACTMENT_RELEASE`, `ENACTMENT_FRAME` and `REF_MODE` under "New" reason codes. The authority for making them
  `EntryInvalid` reason prefixes is R198's explicit delegation ("states, for each token, whether it is an integration
  `REASONS` code or a lifecycle `EntryInvalid` reason"). The record should cite that, and note the departure from
  R160's "New" list.
- **(b) Integration.** L8k says "missing, stale or inapplicable proof ... as a non-merit enactment wait". That supports
  keeping `ENACTMENT_MISSING` there, but then a release that goes stale after approval carries no `ENACTMENT_RELEASE`
  anywhere. The record should say so.
- **(c) A9-G7's consequence.** The record says such a request was "refused on its merits" and ended `X`. That is
  inferred. `on_merits` requires every reason to be a merit, so a co-occurring `OBLIGATION_PREDICATE_UNMET` from
  `review_codes` already kept `X` pending before the repair. My probe (`check/probe_a9g7_review.py`) could not reach a
  discharged `REVIEW(X)` on this fixture, so the merit end itself is not demonstrated. The record does owe the
  real-owner case at L9d. The Defect bullet should be worded as by reading.
- **Counts and evidence check out:**
  - 14 tests;
  - 10 of 14 fail on `1b4f00de`, the four survivors as named;
  - `full-r2.txt` has 186 files, 0 failed, and is byte-identical to `full-r1.txt`;
  - probe outputs as quoted;
  - owner quotations verified (Manual §14.1, §13.7, §16.11 (f), §8.3 step 7; catalogue §6.9 R12, §13.7; design I1
    `:177`, I5 `:437`; A10 #16 `:273`, decision 5 `:297`; L8k line 17).

**N5. `_bound_at_basis`'s fallbacks.**
- **Where:** `derivation/conformance.py:366-378`. Earliest owner: a later D4 cleanup, with F-S24c's N5.
- **Envelope present, obligation not derived:** if the stored envelope's position does not derive the bound
  obligation, `items.of` returns `None` and the contract widens to the whole item. That fails open; R41's owner keeps
  the authored context instead. A legitimately signed envelope cannot reach it, since the Dispatcher issues at a head
  that derives the obligation.
- **No envelope:** `holder` searches the current item revision only, so an item revision still widens such a result.
  Both cases are latent.

**N6. Unchecked surface in A9-G18.**
- **Where:** `derivation/workflow.py:330`. Earliest owner: none blocking.
- **Cost:** `rebases_through(self.s.n)` is rebuilt for each unsettled fence. That is trivial at fixture scale.
- **Untested clause:** the clause for a `TASK_RESULT` whose transformation is a rebase is correct by reading, but no
  test reaches it.
- **Behaviour checked:** the set named equals the old `{x, original}` plus sibling rebases. A rebase registered only by
  readback is still named, through `rebases_through` and `rebased`. Records of another enactment or an unrelated
  transformation are not named, because the frame test needs `rebased(named) == original`.

## Counterexample hunt, by defect

**C9-G6** (closed for its targets):
- **re-attestation:** unchanged. With an item binding, the obligation is `REVALIDATE`, which is not an item obligation
  at `k`, as before. Without one, `_reattestation_contract` applies, also unchanged.
- **no binding obligation:** whole contract, as before.
- **item revision changed:** correct at the head (probe).
- **system contract:** the branch is not reached.
- **human carrier with no envelope:** `holder`, so a replaced part restricts. But see N5.
- **envelope deriving no item:** N5.
- **readers:** frame evidence (`workflow.py:598`), Dispatcher checks (`dispatcher/checks.py:87`), the brief and
  integration `AUTH_WRITE_SCOPE` (`engine.py:2468`) all now see the issue-time share. That is intended, and no suite
  regresses.

**A9-G18** (closed): see N6. `NOT_SETTLED`'s only caller is `legality.py:195-207`.

**A9-G7** (closed for an item's non-investigator result):
- with another `INCOMPLETE`: N2, N3;
- unreadable reader: still `CONFORMANCE_FAILED`, unchanged and untested (N3);
- records-only result: `conformance_codes` is called only at integration (`engine.py:2455`);
- a stale re-attestation: `has_restorable` reads its own basis, the `REVALIDATE` envelope's issue, and derivation
  chains `REVALIDATE(x2)`;
- other callers: the F35 merit set (`checks.py:68-69`) is unchanged, and `dispatcher/requests.py:150` keys on
  `ENACTMENT_MISSING`, which is unchanged.

**R198:**
- **The tokens:** each is correct for its tested case, except B1 and N1.
- **Nothing refused before is admitted now:** the one new branch only refuses earlier. Every case it catches already
  failed the edge match, because `move.before`/`move.after` are never `UNCLASSIFIED`.
- **The History fold** (`history.py:153`) therefore raises on no previously appended entry.
- **The old message is still matched:** `test_gate_lift_l8k_unit_transition.py:68`'s regex still matches "do not match
  the exact carrier".

## What I ran

All runs used `/tmp/claude-1000/ssds-runtime-20261115/bin/python -B` with `PYTHONPATH=src` in the inherited
environment, on scratch and fixture ledgers only.
- `tests.ssds.test_gate_lift_l9b` on the clone: 14 OK.
- The full SSDS suite on the clone, 186 modules file by file: 0 failed (`check/full-clone.txt`). That covers every
  module the brief names.
- Copies of `1b4f00de` and `c7dadf8c`'s `orchestrator/` in `check/`. The l9b tests on the base copy: 10 of 14 fail,
  the record's 10. On the head copy: 14 OK, the no-op control.
- Mutants M1, M3, M7 and M9 in `check/m*/`, run against the l9b tests. M1, M7 and M9 were also run against
  `test_gate_lift_l4e`, `test_conformance`, `test_gate_lift_l2e` and `test_partition`.
- Probes `check/probe_c9g6_revision.py` (on the head copy, M1 and the base copy) and `check/probe_a9g7_review.py` (on
  the base and head copies).

## What I did not examine

- The Core suite, and no real-owner run through `admit` for C9-G6 or A9-G7. L9d owes the latter.
- A mixed stale-HAS fixture, an investigator fixture and a `CONTRACT`-with-HAS fixture. N2 is by reading.
- A real carrier crossing `UNCLASSIFIED` under a mocked genesis (N1).
- Wrong or replayed signatures, cross-carrier approvals, and the `/1` and `/2` systems.
- I opened `a11_model.py` and `cases_a11_model.py` for reading only and ran nothing under
  `qualification/ssds80/models/`.
- No PEM activation: nothing here turns on project history.

## Required answers

**Report your material findings, including from any tools or agents you launched, or state that you have none.**
I launched no agents. The material findings are B1 and N1-N6 above:
- **B1:** the ended-carrier refusal lacks `ENACTMENT_FRAME`.
- **N1:** `REF_MODE` fires on signed endpoints only. The model's GR29 case is refused before it, untokened, and is
  unreachable in production.
- **N2:** `_stale_memory` also covers `CONTRACT` and investigator candidates, which derivation ends. Decisions are
  unchanged.
- **N3:** mutants M1, M7 and M9 survive the tests. The item-revision claim holds but is untested.
- **N4:** R160 is cited out of context, and A9-G7's merit-end consequence is inferred.
- **N5:** `_bound_at_basis` has fail-open fallbacks, both latent.
- **N6:** minor cost, and one untested clause.

No SERIOUS CHALLENGE.

**Did your work, including any tools or agents you launched, produce, run or review realized results or prepare gate
evidence? If so, give your null envelope: what you examined and what material areas you did not.**
Yes. I ran test suites, mutants and probes, and reviewed the record's evidence, as review evidence for this check. It
is not acceptance evidence. I examined the four changed mechanisms at their owners on scratch and fixture ledgers, and
the full SSDS suite. I did not examine the areas under "What I did not examine": the Core suite, real-owner admission
runs, the mixed, investigator and `CONTRACT` stale-HAS fixtures, a real `UNCLASSIFIED` carrier, signatures and
`/1`-`/2`, real ledgers, and model execution.

**Did your work, including any tools or agents you launched, evaluate more than one analysis, pipeline,
preprocessing, model or parameter variant, including changes made after seeing results, even bug fixes? If so, give
count and kind, selection criterion and data including held-out reuse, and lineage including delegated or resumed
work, without double-counting overlapping trials; where earlier history is unavailable, a known lower bound, unknown
interval and claim limit.**
Yes, code variants for discrimination only. No product analysis or model was varied. There were six source variants:
- the base `1b4f00de`;
- the head `c7dadf8c`, the no-op control;
- mutants M1, M3, M7 and M9.

I chose each mutant before running it, as a plausible wrong repair; none was selected for agreement with a verdict.
Each variant ran the l9b module once. Three variants (M1, M7, M9) also ran four neighbouring modules once.

There were two probe scripts:
- `probe_a9g7_review.py`: one run each on the base and head copies;
- `probe_c9g6_revision.py`: one run each on the head copy, M1 and the base copy.

Neither probe was edited after its results. The data was fixture ledgers only, with no held-out data. I resumed and
delegated nothing, and the history above is complete.
