> **Filed check record.** Verdict: **NO-PASS** (B1, B2, B3; no SERIOUS CHALLENGE). Candidate: `claude/rr-build` at
> `f749838df` (REREVIEW/A20/A21 build, slice 1). Same-family (Claude) check, filed unchanged below from
> `scratch-l9-2026-11-20/RR-BUILD-SLICE1-CHECK-CLAUDE.md` by the slice-3 builder. Answered by repair 1 (`51e1373fe`),
> rechecked in [RR-SLICE1-RECHECK-51E1373F-CLAUDE.md](RR-SLICE1-RECHECK-51E1373F-CLAUDE.md); build record
> [RR-BUILD-1E371ECC-CLAUDE.md](RR-BUILD-1E371ECC-CLAUDE.md).

# REREVIEW/A20/A21 build, slice 1: same-family D4 check (Claude)

- Governing SSDP 7.2.1. Candidate `claude/rr-build` at `f749838df` (`git diff cf712cbd..f749838df`, three commits),
  from bundle `scratch-l9-2026-11-20/claude-rr-build.bundle`, cloned read-only to `/tmp/claude-1000/rr-s1-check`.
- Governing plan: `workplans/active/SSDS-8.0-G2-REREVIEW-DETAILING-DRAFT.md` revision 3c, slice 1. Authority read:
  catalogue §10.2's `REREVIEW` row, Manual §10.2/§10.3 (A13, A20), register S-30 row and S-45 row.
- Nothing committed or pushed, no network, `~/.ssds` untouched. No agents launched.

## Verdict: NO-PASS

**SERIOUS CHALLENGE: none.** The accepted text (catalogue row, S-45) is realizable as written, and the build's
derivation conforms to it (§3 below). The NO-PASS is about mandatory cells. Three required cells are not executed
and no stop rule settles them. For one of them the builder's stop reasoning is wrong in part.

## 1. Blockers

**B1. RR-8's C4 variant is unexecuted, and it can be built through the real owners.** Earliest owner: D4 build.
- Locator: plan §7.2 RR-8 ("a standing adverse objection on an earlier result ends it (C4)"). The builder's report
  §1.2 says "a history whose earlier objection re-stands after the answer's revocation was not constructed". That is
  not a stop-rule premise failure (§7.1: a required check not executed blocks acceptance).
- My probe built it on `Build4`'s fixture through signed Admission in about 33 s
  (`/tmp/claude-1000/s/893777197565/scratchpad/rrprobe.py`, `Restand`):
  1. An adverse answer `e` naming part 1 on T0. It is revoked, and form 1 gives `REREVIEW(T0, e)`.
  2. Part 0's output moves and part 0 re-integrates, which gives T1.
  3. An adverse `A` on T1 is revoked, and `REREVIEW(T1, A)` is derived.
  4. A blocking counter-challenge on `e`'s `UPHELD` adjudication makes `e` stand again. Then:
     - `_objections == [e]`;
     - parts are `['DISCHARGED', 'OPEN']` and the route is `partitioned:...`;
     - the item-level `REVIEW` of T1 is no longer derived, and there is no `REREVIEW`.
- So the end holds, but through the route, not through C4. The cell should pin this end, and its docstring should say
  that C4 never decides (B1's history also leaves mutant m5 alive; §2.2).

**B2. RR-5's "inside an override" leg: the builder's unreachability claim is too broad.** Earliest owner: the
detailing author's disposition. The cell itself is D4.
- What is right: `provisional_allowed` (`workflow.py` l.1847-1872) takes its scope from the target's subjects and
  `items`/`item`. The item-level target names neither, so no `RISK_OVERRIDE` reaches the item-level `REVIEW`. The
  replacement pin `test_rr5_provisional_inside_an_override_listing_review` records the owner's real behaviour.
- What is wrong: the report and the cell say the forecast `DISCHARGED_PROVISIONAL` state "is not reachable through
  the real owners". It is reachable through policy. `provisional_scope` returns true first when the kind is in
  `policy.flow("provisional_kinds")`, and `REVIEW` is a legal value there (`state.py` l.409-413;
  `test_plans.py` l.271).
- My probe built that state (`rrprobe.Prov`: `Build4` plus `[workflow]\nprovisional_kinds = ["REVIEW"]`, then a
  revoked adverse answer, a human sibling PASS, a blocking challenge, and a `RISK_OVERRIDE` with an empty
  continuation). It gave:
  - `status1(p) = PROVISIONAL`, `current(p) = P`;
  - `provisional_allowed(o) = True`;
  - `discharge(o) = DISCHARGED_PROVISIONAL`;
  - `rereviews = []`.
- The cell's required end ("the `REVIEW` reads `DISCHARGED_PROVISIONAL` and `REREVIEW` ends") can therefore be
  executed. Whether that substitutes for the override wording is the detailing owner's call.
- Separately, the override's non-reach for item-level targets is behaviour that predates this build (row 2 (a) shares
  it). Read against S-30 (ii)'s "PROVISIONAL outside the override", it may be a gap in `provisional_allowed`. Route
  it to the owner of §10.5's provisional scope. It is not a slice-1 defect.

**B3. RR-11's two edge variants are unexecuted, and the stated reason for one of them is wrong.** Earliest owner: the
detailing or S-45 owner's disposition under the stop rule.
- "None: `WAITING` no eligible judge" does not need "a policy with no eligible reviewer", as the report says. No
  policy can remove `agent:fresh-reviewer` for `REREVIEW` while authorship is known:
  - `agents_allowed` depends only on `human_only` (false for `REREVIEW`) and on `ACCEPT`'s acceptors (`workflow.py`
    l.2432-2439);
  - the fresh reviewer is added unless `UNKNOWN` is among the authors.
- So both variants reduce to one premise: `UNKNOWN` authorship of an item-level target. The only existing cell that
  reaches it, `test_gate_lift_f_w2.py` l.311-347, does so with a hand-built integration and says "It is not a claim
  that today's Admission allows this".
- The premise is therefore plausibly unbuildable through signed Admission, but nobody has shown it either way. Under
  §7.1 and §10 it needs the owner's disposition (stop, or disclosure as unreachable) before acceptance.
- Residual risk is low. `REREVIEW` takes exactly the item-level `REVIEW`'s `judged_authors` branch (l.2175), the
  built RR-11 asserts equal authors and judges, and m8 is killed.

## 2. Judgements on the builder's stops and equivalence claims

1. **RR-11 edge variants unreachable:** not demonstrated. One argument is wrong (B3).
2. **RR-8's C4 and m5 equivalent: confirmed.**
   - Source: `_objections` non-empty means one of two things:
     - some objection names no part, so `no_part_condition` holds and route 4 applies;
     - or a named, not yet re-integrated required part has `objections = F` (`items.py` l.898-901, the same
       re-integration test as `_objections`' `redone`), so that part is `OPEN` and the route is `partitioned:*`.
   - Either way `item.route.route != "item-level-review"`.
   - `carried_review_owed` requires `not item_level_reviews()`, so `answer(o)` is None.
   - C4 is therefore never decisive.
   - My copied-tree C4-dropped mutant survived RR-4 (both), RR-8 (covering PASS, PARTITION) and my re-standing probe.
   - The cell itself is still owed (B1).
3. **m4 (C3) equivalent:** accepted with a caveat.
   - A moved output makes the part's covering `PASS` stale. The part's `review` term is then `F`, the part is `OPEN`,
     and `o` is not derived (the builder observed `['OPEN', 'DISCHARGED']`).
   - C3 is inherited unchanged from row 2 (a).
   - I did not search for a history where outputs move while the part stays discharged.
4. **RR-5 inside an override:** the override half is right; the `DISCHARGED_PROVISIONAL` half is wrong (B2).
5. **§6 refusals at request level: the owner's real behaviour, not a new behaviour.**
   - `authorize()` returns `Authorization(False, {"AUTH_ENVELOPE"})`, whose `reasons` field is documented as
     "request-level", when the envelope's obligation is not derived at the base (`authorize.py` l.75-83).
   - `OBLIGATION_NOT_DERIVED` is added in `Legality.request_codes` (`legality.py` l.131-132).
   - Admission is unchanged by the build. Both codes are in the catalogue's code list. Plan §6 names codes, not
     whether a record or the request is refused.
   - Recommendation only: §6 could say "the request is rejected with".
6. **Post-observation expectation changes: none adopts behaviour that contradicts accepted text.**
   - **RR-8 Objective-only `AMEND`:** after the revocation every condition of the catalogue row holds (partitioned
     item, adverse revoked answer, not discharged or refused, no moved part, no standing objection, no `REVALIDATE`),
     so `REREVIEW(target, A)` is what the accepted text requires. The plan's forecast premise was wrong; the detailing
     owner should correct RR-8's wording ("an AMEND of the item").
   - **A20-9's `ACCEPT`:** allowed by the cell's two-outcome rule. It is properly domained (`_policy_units == ["src"]`,
     domain `D4`, the owner is the policy human, P1 is an agent's).
   - **RR-12's `WRONG_TARGET`:** as R9 forecast.
   - **The C3 exploration:** classification only.
7. **`Briefing.carried`'s standing-adverse loop (note, not a blocker).** `kind = ANSWER_KIND.get("REREVIEW")` is
   None, so the loop adds nothing for `REREVIEW`.
   - The builder argues that such records make `o` `REFUSED`. That argument is incomplete:
     - `discharge` reads only exact-target answers (`_answers`);
     - `reaches_target` for an item-level target reads content inclusion `judged ⊆ W(target)` across targets
       (`judgment.py` l.338-342).
   - A standing adverse review on another target can reach T without making `o` `REFUSED`.
   - In practice almost all such records are also carried, with another why-text, by the re-review findings block,
     which `REREVIEW` now takes (`_unresolved_reviews`: every unresolved `NO_PASS` on the plan's work). The residual
     is a reaching, still-standing adverse review whose findings are recorded `RESOLVED`. I did not show that it is
     reachable.
   - The B1 principle (R9: "a re-reviewer sees what the original reviewer saw") covers this loop. Route it to the
     detailing owner: either take `kind = "REVIEW"` for `REREVIEW` in that loop, or record the omission.

## 3. Conformance read (independent reconstruction)

- **`_item_level_route` and the catalogue row with S-45** (`workflow.py` l.1532-1605):
  - Common conditions:
    - C2: `discharge` is not `DISCHARGED`, `DISCHARGED_PROVISIONAL` or `REFUSED`;
    - C3: the item resolves and no part output has moved;
    - C5: S-30 (ii), the exact short-circuit `_item_level_revalidations` had.
  - Then one walk over `State.supersessions`, filtered to the same target, which yields the live records.
  - Row 2 (a) is unchanged, and `REREVIEW` is derived only when `out` is empty (C6), the system is
    `CUTOVER_RULESET` (C1), and `item._objections` is empty (C4).
  - Form 1: the answer is a `NO_PASS` `REVOKED` `REVIEW`, and `lost` is the answer, superseded or not.
  - Form 2: the answer is a superseded `PASS`, and `lost` is each live successor (`r != answer`) that is a `REVOKED`
    `NO_PASS` `REVIEW`.
  - "Live successor" matches the row: records reached through acting superseders on the same target that are not
    superseded there.
  - Precedence: no `REREVIEW` while this owner derives a `REVALIDATE` for `o`. Row 2 (a) has no other owner.
  - `REVOKED` with a contested upholding leaves `lost` standing, so `o` is `REFUSED` and C2 holds
    (`stands_adverse`/`upheld`, `judgment.py` l.249-277).
- **Row 2 (a) and base obligations are otherwise unchanged.**
  - The refactor moves the per-`o` body verbatim (`continue` becomes `return []`, the same order).
  - `base_obligations` changes only in the call's name.
  - On `/1` to `/3` the function returns `out` exactly as before.
- **Other consumers:**
  - `JUDGED` takes `REREVIEW`; it is not in `ANSWER_KIND` or `INDEPENDENT`.
  - `judged_authors` and `revoked_reviews` take the item-level branch.
  - `Briefing.work`, the findings block and `memory_uncertainties` key on `("REVIEW", "REREVIEW")`.
  - The form-2 entry reconstructs the item-level `REVIEW` with `make(...)`, whose identity does not depend on `plan`
    (`obligation_id(kind, target, params)`).
  - `missing_records` l.759/l.766, and the renderer's `REVIEW_KINDS`, `JUDGMENT_OUTCOMES` and `judged`.
  - All as R7 to R9 and B1 require.
- **Cache bump.**
  - `DERIVATION_VERSION = "ssds-derivation/32"`.
  - `git grep "derivation/31"` finds no code or test, only historical documents (qualification records, plan drafts).
  - The seven pins are at `/32`, each with "/32 REREVIEW, A20, A21".
- **The `expectedFailure` cells (SD-300).** `g2r11.AdverseStopped`'s three `/1` completing cells keep
  `@expectedFailure`, with SD-300 docstrings. They fail at `len(routes) == 1` after `lost_adverse`'s system-dependent
  premise. The premise is asserted separately by ordinary cells, so the expected failure does not stand in for the
  `/1` strand pin (RR-14 asserts the strand as ordinary tests).
- **RR-14's "derived obligations equal the base's"** is checked by route summary, not by a differential (disclosed by
  the builder). My source read gives identity on `/1` to `/3`: the only behavioural change there is gated by the
  system. I count this as not decision-changing.

## 4. What I ran (from `orchestrator/`, `PYTHONPATH=src`, the given interpreter, at most 3 processes at once)

| Run | Result |
|---|---|
| `test_rereview_build.Build4` | Ran 37, OK (skipped=1: the schema-1 skip of the `missing_records` cell), 686 s |
| `test_gate_lift_g2r11_item_level`, `test_a18_binding`, `test_gate_slice2b_g14_g15` | Ran 21, OK (expected failures=3), 237 s |
| `test_rereview_slice0_probe.AdverseStopped4Schema2`, `.Histories4`; `test_rereview_build.Frozen2`, `.OwnerDomained4`; `test_phase_g_7biii_replay` | Ran 30, OK, 424 s |
| Probe `rrprobe.Prov` (B2) | ok; values as in B2 |
| Probe `rrprobe.Restand` (B1) | ok (33 s); values as in B1 |
| Own mutant `c6` (C6 removed, `out` kept) on `Build4.test_a20_3_lost_by_revocation`, `Histories4.test_h3_successor_before_revocation_then_revoked` | killed (2 failures: `REREVIEW` beside `REVALIDATE`) |
| Own mutant `nonlive` (form 2 over every visited record, not only live tips) on `Build4.test_a20_2_chain_gives_one_for_the_live_tip` | killed |
| Own mutant `c4` (C4 dropped) on RR-4 (2), RR-8 (covering PASS, PARTITION), `rrprobe.Restand` | survived (Ran 5, OK): equivalent |

The mutants are my own copied `src` trees (`/tmp/claude-1000/s/893777197565/scratchpad/mymut.py`), each with exact
one-occurrence edits to `workflow.py`, logs in `/tmp/claude-1000/rr-s1-check-runs/mut/`. `nonlive` is not in the
plan's list; it tests A20's "live" term. I did not rerun the builder's harness.

## 5. Not examined

- `Build4Schema2`, `OwnerDomained4Schema2`, `Frozen1` and `Frozen3`, the other probe classes, and the five other `/32`
  pin modules. They were not rerun; I rely on the builder's results.
- m1 to m3 and m6 to m15 as the builder ran them. Only C4, C6 and my `nonlive` were checked.
- Row 3 (`REVIEW_BASIS_MINIMUM`) for a passing re-review, and §6's other codes.
- Replay and cache (RR-15, A20-8) and the models (RR-16), which are slice 3. A21 is slice 2. The full suite.
- Whether `UNKNOWN` item-level authorship is reachable through signed Admission (B3).
- Whether the standing-loop residual in §2.7 is reachable.
- A C3 history in which outputs move while the part stays discharged (§2.3).
- Production ledgers.
