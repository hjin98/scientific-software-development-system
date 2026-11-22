# L9c the integrated-result review at Admission

Proposed detailing under SSDP 7.2.1, revision 2. Claude (Anthropic family) drafted it.
- Revision 0 (`5d2e6275`) had a same-family check, NO-PASS on B1.
- Revision 1 (`d46ffc6f`) repairs B1 and applies the check's notes N1-N10.
- Its recheck was NO-PASS on RB1. Revision 2 repairs RB1 and applies RN1-RN5.
- The repairs are listed in the last two sections.
- Nothing is built or accepted.

**Decided after revision 2 (gate-lift plan revision 190; stakeholder decision record item 142).** SC-L9c-1 and
C-L9c-1: option A (SD-234). SD-224 stands for every `ITEM` record, its premise corrected, and L10 discloses the
tightening. The stakeholder owes an operator check of the real shadow ledger for an admitted `REVIEW` with an
`integrated` target; if one exists, A against B reopens. C-L9c-2: option A (SD-235), `ITEM` targets only. The build
may start. This draft's text below is unchanged and is read with these answers.

**Built (gate-lift plan revision 192).** Built on `claude/l9c-build` and same-family checked, B1 repaired. The
build's deviations from L9c-R8's test table are recorded in `test_gate_lift_l9c`'s docstring and the plan's §9 entry.
T5's expected code here, `OBLIGATION_ANSWERED`, misread the route: a discharged item derives no item-level `REVIEW`,
so a second review is refused `OBLIGATION_NOT_DERIVED`.

Baseline `e54d7aa4`, on branch `claude/g2-rev10`: G2 workplan revision 10 accepted on blob `4ca9ffba` after its
bounded GPT-family check passed (plan revision 187). Revision 0 was drafted at `5bd71a21`, and no
`orchestrator/src` change lies between the two. Owner of the row: gate-lift
plan §4.11, part L9c (gaps C9-G1 to C9-G5 of
[survey C](../../qualification/ssds80/L9-SURVEY-C-50A8B284-CLAUDE.md)). Also carried here: F-S28b (the item-level
brief), the L9b recheck's N2 (the re-review brief's cause), §4.11's correction ("what exactly it gates is L9c's to
state") and F-S28a's real-ledger argument. Readings are labelled `L9c-R1` to `L9c-R8`; they are renumbered when merged
into the plan. Source paths are relative to `orchestrator/src/ssds/` and tests to `orchestrator/tests/ssds/` unless
written in full.

## SERIOUS CHALLENGE SC-L9c-1: SD-224's premise is false for adverse reviews

**The accepted text.** SD-224 (record item 138, C52) says: "Because no `REVIEW` of an integrated target has ever been
admissible, refusing the member changes the meaning of no admitted record." C52's question told the stakeholder: "No
such review has ever been admissible, so no ledger holds one." Plan §4.11's correction says such a review "is refused
by `gated` on every system", and survey C's C9-G1 says "no Admission path accepts" one.

**What the code does.** That holds for a passing review only. An adverse one is admitted:
- `gated` adds `SCHEMA_UNSUPPORTED` at the end of `validate` (`admission/engine.py:1450-1451`), so the request is
  rejected;
- the rejection then salvages every never-lost record that passed its own checks (`engine.py:802-812`), and a
  `NO_PASS` `REVIEW` is never-lost (`admission/request.py:214-227`);
- step 2 checks nothing of an `integrated` target but the units of its `scope` (`admission/checks.py:343-376`, read
  at `engine.py:1254-1259`).

This was recorded as intended:
- R25: "a `NO_PASS` `REVIEW` of `{integrated, …}` that is salvaged as never-lost today" (plan §4.3, R25; repeated in
  a later review note of the plan);
- L8e kept it: "other never-lost records outside `_ACCEPTED` stay salvaged" (`test_gate_lift_l8e.py:672-675`);
- in the code, `guarded_member`'s docstring names "a human's `REVIEW NO_PASS`" among the never-lost carriers a
  rejected request salvages (`admission/checks.py:273-274`).

The same-family check reran this probe. It also ran it through `cli.py`'s real-ledger composition
(`test_gate_lift_l3b.Served`): the production boundary policy, over a fixture home, not a real ledger. There too, an `ITEM` `NO_PASS` with and without `scope` was admitted, and the
`PASS` ones were not.

**Probe** (fixture ledger, the real signed Admission; `l9c-probes/probe_salvage.py` in the scratchpad, on
`test_phase_f_step6c.Accepting`). A human's `REVIEW` with target `{integrated, of, at, changes}` was submitted for each
of `ITEM`, `JOINT_INVARIANT` and `HIGH_CONSEQUENCE`, with and without `scope: ["guide"]`, with a key `of` that no
item has, and with `changes: []`:
- every `NO_PASS` one: the decision `REJECT (SCHEMA_UNSUPPORTED)`, and the record admitted (salvaged). All six are in
  the replayed state.
- every `PASS` one: `REJECT`, and not admitted.
- `shadow_boundary` (F1) returned `None` for all nine: F1 passes `REVIEW` by kind.

**Why it matters.**
- An admitted adverse `ITEM` review, with or without a `scope`, can exist on a fixture ledger. By F1's kind-only
  filter, one could also exist on a real shadow ledger. I cannot check that: F1 forbids real-ledger access here.
- So two of L9c's changes can change admitted records' meaning or admissibility:
  - L9c-R3 can change the `W` of an admitted adverse `ITEM` record whose `of` names an item with integrations.
    Where `W` changes, the record's reach, independence and subjects change with it:
    - **A scoped record.** Its raw `scope` is replaced by the item's write scope at `at`. Its `W` changes wherever the
      two differ.
    - **An unscoped record.** Its `W` can only shrink. `_scope_units` returns a subset of the work's changed units
      whatever the scope (`judgment.py:94-97`), so `W` becomes the changed units inside the item's write scope at
      `at`. It changes only where the work changed `ssds.unclassified` (unless the scope names it) or a unit outside
      a later-tightened scope. On `test_partition.partitioned_and_worked`'s derived target, the recheck's probe found
      the same `W` under both readings.
    - **A record naming no item with integrations.** Its `W` is empty before and after. Its raw-scope reads still
      change (L9c-R5).
  - L9c-R2's step-2 references refuse adverse `ITEM` reviews that are salvaged today. They do so on every system,
    real ledgers included: a tightening of never-lost admission there.
- SD-224's choice itself (no `scope`, a derived `W`) is still realizable. Its stated consequence is not established.

**Earliest owner:** the stakeholder's SD-224, through C52's question asked again with the corrected premise
(C-L9c-1 below). The plan-text corrections go to the plan's author. Each holds for passing reviews only:
- §4.11's "refused by `gated` on every system";
- §6's type-3 line;
- revision 180's entry, "no admitted record changes meaning, since no such review was ever admissible", corrected
  at least by a later revision's note;
- survey C's C9-G1 headline.

**What waits on it.** L9c-R2's refusal of adverse records and L9c-R3's treatment of already-admitted records. Every
other reading is unaffected, and the detailing can be checked meanwhile.

## Authority

- **Catalogue §3.4, read through the G2 register's §3.4 row (REPLACE):** "an integrated result named by its kind
  (item-level, joint invariant, high consequence), its subject (item revision, invariant, surface) and the change or
  part integrations that derived it".
- **Manual §3.4** ("Review targets", D3, SD-47): "Its identity names its kind, the item revision, invariant or
  surface, and the admitted state it judges, so it never coincides with a transformation's own review".
- **Manual §5.10 (b):**
  - "the work of a joint-invariant or high-consequence review is the change that derived it";
  - the state is "the item revision's integrated result for an item-level review, and the integrated result after the
    deriving change for a joint-invariant or high-consequence review";
  - "The scope is the task's write scope, the item revision's write scope, or the invariant's declared units or the
    marked surface."
- **Manual §5.10 (d):** an adverse judgment "is never-lost (§8.3 step 6) … and it needs no independence".
- **Manual §8.3 step 2:** "every identity, revision, task, obligation, target and named run exists and matches".
- **Manual §13.7:** "The item is discharged when every required part is and an item-level review of the integrated
  result has passed … its judged content is the item's work in the item's write scope at that result, over whose
  authors its independence is measured … it is derived anew when a part integrates again".
- **Manual §16.11 (g), with:**
  - the G2 register's S-10 template-5 row as revision 10 replaces it (SD-227, record item 141): "An item-level review
    carries only the work it judges, read on current results (each part's latest integration). Its carried set is
    therefore empty, and template 5 on it requires `memory_uncertainty` absent; a carried set that did occur would be
    refused, failing closed. The single-object member stands". The row's "Closes once built" column: "F-S28b, the
    item-level brief, is aligned at L9c".
  - **Binding:** revision 10 is accepted on blob `4ca9ffba` (plan revision 187), and the row text is as quoted.
    L9c-R6 and L9c-R7 realize it.
- **SD-224:** an `ITEM` target carries no `scope`, `W` is derived, and a given scope is refused. Read with SC-L9c-1.
- **The plan's earlier readings:**
  - R25 (F1 unchanged, salvage of never-lost records outside `_ACCEPTED`);
  - R28 (template 5);
  - R31 (`RETAINED`);
  - RRB3, read in the code at `engine.py:1733-1734`: "a passing record for an integrated X" is refused, a never-lost
    one is not;
  - F-S24b and F-S24c (the one context owner, `derivation/context.py`; `_scope_units`' containment rule);
  - SD-225, the integration-time re-read, built in L9b.

## What does not change

- Schema 1, including `INTEGRATED` (`ledger/schema.py:146-147`), under SD-224. F1's `shadow_boundary`
  (`engine.py:132-167`) and `_BOUNDARY_KINDS` (`engine.py:1987`) are unchanged too.
- The derivation of the item-level `REVIEW` obligation and its route (`derivation/workflow.py:766-768`,
  `derivation/items.py:1020-1035`, `1150-1159`, `1198-1208`, `1450-1466`). After L9c it can be answered.
- The transformation and triple `REVIEW` forms. Template 5 on `REVIEW(X)` (`admission/legality.py:437-457`), and
  SD-225/SD-227's re-read at integration (`Workflow.review_records_uncertainty`, `workflow.py:1261-1277`).
- Under C-L9c-2's recommendation, `JOINT_INVARIANT` and `HIGH_CONSEQUENCE` targets stay as today:
  - a passing one is `gated`;
  - an adverse one is salvaged (R25), its raw `scope` and `changes` read as today;
  - `JOINT_INVARIANT(i, k)` stays derived (`workflow.py:958-967`). It is answerable adversely only, as today:
    - a bound or human adverse `JOINT_INVARIANT` review on `{of: i, at: k}` answers it (`workflow.py:1369-1372`,
      `1396-1408`);
    - while that review stands, the obligation is `REFUSED` (`workflow.py:1510-1513`), which derives a `COORDINATE`
      (`reports.py:1549`). The tests `test_obligations.py:232-247` and `test_reports.py:196-206` show it for an
      absorption-derived obligation and a human's `NO_PASS`;
    - it can never be discharged, since a passing answer is `gated`.
- No Manual, catalogue, register, release-state or PEM text changes. Nothing reaches a real ledger beyond L9c-R5's
  stated changes: its refusal, and, conditionally on the operator check, its second item.

## Readings

#### L9c-R1: what the derived item-level review gates today (§4.11's correction)

**Owner text.** Manual §13.7 (above), and §10.3's "no stranded obligation".

**The state at `5bd71a21`.**
- `Workflow.base_obligations` derives `REVIEW(item.item_level_target)`, held by `REVIEWER`, when either:
  - the partitioned item's route is `item-level-review`, every required part discharged; or
  - `carried_review_owed` holds: a no-part objection stands on an earlier result, and a newer result has no review
    yet (`workflow.py:766-768`, `items.py:1198-1208`).
- The obligation is `READY`: `readiness` has no wait for an `integrated` target (`workflow.py:1518-1599`).
- On a scratch composition, the Dispatcher can therefore issue a reviewer task whose passing answer Admission always
  refuses (`SCHEMA_UNSUPPORTED`). An adverse answer is salvaged (SC-L9c-1). On the derived target, that adverse answer
  answers the obligation (`workflow.py:1396-1408`) and stands as an objection (`items.py:1052-1071`).
- Manual §13.7's "waits while a part's outputs have moved" is realized by the route. In the check's probe, an
  absorption moving one part's output reopens that part, and no item-level `REVIEW` is derived.

**What it gates.** Exactly these, all through the item's predicate and nothing at Admission:
1. **The partitioned item's own discharge.** `_composite_predicate` takes the minimum of the parts' predicates and
   the uncovered-subject term, then of the best currency among independent passing item-level reviews of the current
   target, which defaults to `F` (`items.py:1150-1159`). Unless policy waives the kind, the item stays `OPEN` with
   route `item-level-review` though every part is `DISCHARGED`.
2. **Through that `OPEN` discharge, the item's consumers:**
   - each dependent item waits with "depends on `<id>`, not discharged" (`items.py:1483-1485`);
   - a `ROUTINE` `FINDING` on the item's write scope routes a `COORDINATE` (`Reports.open_item_units`,
     `derivation/reports.py:231-238`, `323-326`);
   - a subject whose units the item's moved outputs hold reads `drift` (`queries.py:80-86`);
   - a realignment's restoring item reads "open: its item obligation is undischarged" (`reports.py:1010`).
3. **On the carried route, the standing objection.** An objection naming no part retires only when a later item-level
   review of a newer result is admitted (`items.py:1068-1071`). Until then `no_part_condition` holds and the
   `item-level-no-part` chain is owed (`items.py:1162-1170`, `1450-1460`). Any acting item-level review record counts
   here, an adverse one too, so today a salvaged `NO_PASS` can retire it and a `PASS` cannot.

It gates no part's integration, no other item's integration, and nothing on a real ledger, where it is never derived
(L9c-R5).

**Probe** (scenario ledger, derivation only; `test_partition.partitioned_and_worked`; `l9c-probes/probe_gates.py`):
- the route is `item-level-review`, the item `OPEN`, both parts `DISCHARGED`;
- the obligation's target keys are `at, changes, integrated, of`, held by `REVIEWER`, `READY`;
- `changes` are the integrating entries' digests, `at` the latest;
- no integration's transformation id is in `changes`.

**Correction to carry into §4.11.** "Nothing it gates proceeds" means items 1-3. After L9c a passing review answers
it, and the gap closes as Manual §13.7 states.

#### L9c-R2: the `ITEM` form at Admission

**Owner text.** Manual §3.4 (type 3), §8.3 step 2, §5.10 (d), §13.7; SD-224; RRB3's precedent.

**Steps 1 and 2.**
1. **Shape.** `_shape` (`engine.py:2100-2119`) gains `("integrated", {"integrated"})`. No other entry's key set is a
   subset of an integrated target's keys, so order does not matter. `REVIEW` is supported with that shape only when
   `target["integrated"] == "ITEM"` (`supported_target`, `engine.py:2231-2236`; `_ACCEPTED["REVIEW"]`,
   `engine.py:2003`). Under C-L9c-2's recommendation, `JOINT_INVARIANT` and `HIGH_CONSEQUENCE` stay unsupported,
   exactly as today.
2. **Step-2 references**, a new branch in `validate`'s step-2 chain (`engine.py:1170-1243`), refusing `REF_TARGET`:
   - **Frame.** The record's frame is `ADMITTED`. A type-3 target names an admitted state, and Manual §7.5 makes a
     frame record's target its frame's. A transformation frame naming an `X` no result fixes keeps step 2's existing
     `REF_TRANSFORMATION`.
   - **A passing review:** its target equals, as a whole object, the `item_level_target` of the item whose `key` is
     `of`, derived at the held head (the state step 2 reads).
   - **An adverse (never-lost) review:** its target equals the `item_level_target` of the item with key `of`,
     derived in the state at the position of its `at` entry. That is the admitted state it judges (Manual §3.4), so
     the target "exists and matches" (§8.3 step 2). This follows RRB3: a passing record for an integrated `X` is
     refused, a never-lost one is not (`engine.py:1733-1734`).
3. **A given `scope`** makes the target unequal to every derived target, which carries none (`items.py:1034-1035`).
   So SD-224's refusal is this same `REF_TARGET`, at step 2, per record:
   - a scoped `NO_PASS` is not salvaged;
   - N1, a given scope checked against the item revision's write scope, has nothing left to check (C9-G2);
   - every member, `of`, `at` and `changes` included, is checked by that one equality.

**Later steps, unchanged and now reached:**
- step 3's role and qualification (`authorize._record_codes`), with `domain_of` read from `W` (L9c-R3);
- step 7's `OBLIGATION_ANSWERED` for a second passing review (`legality.py:348-365`) and the task-result rules;
- the answer relation, exact target equality (`workflow.py:1365-1366`);
- independence over the parts' output authors (`Judgments.judged_authors` through `W`; the Dispatcher's
  `Workflow.judged_authors`, `workflow.py:1726-1732`). A non-independent passing review answers nothing
  (`workflow.py:1404-1405`).

**Choices made, with the alternatives.**
- *Refusal code:* `REF_TARGET`, one equality. The alternative was an L8e-style member guard
  (`guarded_member` → `SCHEMA_UNSUPPORTED`) for the scope alone. That adds a second rule for the same fact, and
  `scope` already lives in schema 1's grammar.
- *Adverse targets:* checked at their `at` state. The alternative, the head's target for every record, is simpler but
  stricter than §8.3 step 2. It would refuse a reviewer's late `NO_PASS` of a result a part re-integrated over, and
  lose a never-lost finding about a state that did exist. The cost of the chosen rule is one historical derivation
  per adverse `ITEM` review in a request, which is rare.
- *Passing targets:* only the head's. The alternative admits a passing review of an earlier derived target. That
  review would answer nothing, since the obligation's target has moved on, and it would not count for the item's
  predicate (`item_level_reviews` filters on the current target). It is harmless but inert, and RRB3 refuses its
  analogue.
- *Under C-L9c-1's option C,* adverse records would keep today's salvage with no step-2 check. That includes scoped
  ones, so C also reverses SD-224's scope refusal for adverse records. It is not recommended.
- *Records that pass step 2 keep R25 and §8.3 step 6.* A valid adverse `ITEM` review in a request rejected for
  another reason is still salvaged.

#### L9c-R3: `W` of an `ITEM` target, and no raw `scope` (C9-G4)

**Owner text.** Manual §5.10 (b) ("the item revision's write scope"); SD-224 ("`W` is derived from the item's own
work"); F-S24b/F-S24c (`_scope_units`, the one context owner).

**Today:**
- `_target_work` reads the record's raw `scope` for every integrated target (`derivation/judgment.py:714`). With none,
  `W` is every unit the item's same-key work changed, `ssds.unclassified` included (`_scope_units`, `judgment.py:83-97`).
- `_own_units` adds raw `scope` units (`judgment.py:521-523`).
- `_policy_units` falls back to raw `scope` when `W` is empty (`judgment.py:462`).

**The reading.** For an `ITEM` target, none of the three reads the record's `scope`:
- **`_target_work`.** The scope entries are the write scope of the item with key `of`, in the state at `at`, as the
  one context owner derives it for the whole item (`context._derived`, `item.item.contract.write_scope`).
  `_scope_units` and `_unpieced_makers` are then applied as for a transformation:
  - unowned content enters `W` only when named, and its makers are counted (SC-F1's interim);
  - a unit an earlier iteration changed outside a later-tightened scope is outside `W`.
- **No item with key `of` in the state at `at`.** The scope entries are then empty (`[]`), so `W` is empty (fail
  closed: an empty `W(j⁻)` reaches only its own target, Manual §5.10's reach row). There is no `None` fallback.
  - **When it is reachable.** Never for a record L9c admits: step 2 requires a derived target at the head or at `at`,
    and the item with key `of` exists in the state at `at`, since `at` is one of its parts' integrations.
  - **Where it arises.** Only for an adverse record salvaged before L9c, or a hand-built history. An adverse record
    needs no independence (§5.10 (d)), so an empty `W` makes nothing permissive.
  - **Rejected alternative.** `None` would restore the reading rejected below.
- **`_own_units` and `_policy_units`** take the units of `W` only.

**Alternative:** keep `scope = None`, every unit of the work. It contradicts §5.10 (b) for a tightened scope, and it
puts `ssds.unclassified` into `W`, which F-S24b excluded for transformations.

**Effect on admitted records:** SC-L9c-1. Recommended in C-L9c-1 (A): one reading for every `ITEM` record. The raw
`scope` of a salvaged adverse review was never checked, so it carries no warrant.

#### L9c-R4: `scope` and `changes` on `JOINT_INVARIANT` and `HIGH_CONSEQUENCE` targets (the reading SD-224 left to L9c)

**Owner text.** Manual §5.10 (b) (the invariant's declared units; the marked surface; the work is the deriving
change); Manual §9.2 and catalogue §9.2; the register's §3.4 row ("the change or part integrations that derived it").

**The reading, for whichever part builds these forms:**
- **Scope.** Both scopes are derived, as `ITEM`'s is:
  - for a `JOINT_INVARIANT` review, from the declaration (`semantic_declarations`' `units` for `of`'s invariant id);
  - for a `HIGH_CONSEQUENCE` review, from the policy's marked surface.
  The target gives no `scope`, and one that gives it is refused `REF_TARGET`, by SD-224's reasoning: the member is
  redundant with a derived owner and unchecked.
- **`changes`.** `changes` is the deriving change's entry digest, `[at]`, in the same entry-digest form as `ITEM`'s
  (`items.py:1034-1035`).
- **`W`.** The units the change at `at` altered inside that scope: an integration or an absorption. Its producers are
  the transformation's makers, or `UNKNOWN` for an absorption (`_unpieced_makers`' existing rule).
- **Template 5 on them:** the member is absent (the L2e text: "an acceptance binds once", kept by SD-227).

**Found, recorded for that build.** Today `_target_work` selects a non-`ITEM` target's work by
`integrations[k].transformation in changes` (`judgment.py:711-712`), reading `changes` as transformation ids. The
`ITEM` target and the register name entry digests, and the obligation `JOINT_INVARIANT(i, k)` names the entry digest
of `k` (`workflow.py:964`). So an admitted adverse `JOINT_INVARIANT` review's `W` is empty unless its author wrote
transformation ids.
- **Effect.** It affects only salvaged adverse records today. It has no effect on any answer, since the answer
  relation reads `of` and `at` only (`workflow.py:1371-1372`). An empty `W` does change that record's reach and units.
- **Counter-evidence.** `test_judgment.py:185-186` builds a `JOINT_INVARIANT` target with `changes: [self.x]`, a
  transformation id, so the suite encodes the transformation-id reading. `test_obligations.py:239` and
  `test_reports.py:203` use `changes: []`.
- **Why the entry-digest reading anyway.** The register's "the change or part integrations that derived it" supports
  it, and an absorption-derived change has no transformation id at all. The `test_judgment` expectation is recorded
  as one to re-decide at the later build.
- Disclosed at L10 under C-L9c-2 (A).

**`HIGH_CONSEQUENCE` is an unbuilt Manual mechanism.** Manual §9.2 is accepted D3 meaning: "Policy may mark further
surfaces high-consequence, which derives the same integrated-result review for every change to them". Catalogue §9.2
says the same. But nothing realizes it: no policy key marks a surface, no register row covers it, and no obligation is
derived (grep of `src/ssds`: no occurrence outside `ledger/schema.py:146`). Realizing it is therefore Stage S's work
(a register row and a policy key), not a Manual question. It is disclosed at L10 as an unbuilt Manual mechanism.

#### L9c-R5: the real-ledger argument (F-S28a's; C9-G1's F1 caution)

**Owner text.** F1 (GR13), R25, R109, plan §6's last line ("on every real ledger: everything this plan adds, by F1").

**By construction, with no ledger read.** On a real shadow ledger:
1. **No integration of any part can exist.**
   - F1 refuses every candidate and every `TASK_RESULT`, since `TASK_RESULT` is outside `_BOUNDARY_KINDS`
     (`engine.py:144-150`).
   - So no transformation is ever submitted, no enactment exists, and no part has a `latest_integrated`
     (`items.py:631-632`).
2. **So no item-level target is derived, at any position.** `item_level_target` is `None` whenever a required part
   has no integration, or there are no parts (`items.py:1023-1031`). The item-level `REVIEW` obligation is therefore
   never derived (`workflow.py:766-768`).
3. **So no `ITEM` review passes step 2.** `REVIEW` passes F1 by kind, and L9c-R2 then refuses every `ITEM` review
   `REF_TARGET`, passing or adverse, because no derived target exists at the head or at any `at`. So L9c admits
   none, and the salvage that admits an adverse one today ends.

**The real-ledger changes.**
1. **Always, a refusal.** An adverse `ITEM` review, salvaged today, is refused `REF_TARGET`. Its request is recorded
   as a `REJECT`, as any refused request is. Disclosed at L10 as C8's was.
2. **Only if C-L9c-1 (A)'s operator check finds an admitted adverse `ITEM` review on a real ledger: its reading
   changes.** Its `W` is empty before and after, since no integration exists there. The change comes through
   L9c-R3's removal of the two raw-scope reads:
   - `_policy_units`' fallback to raw `scope` (`judgment.py:462`). It feeds `domain_of` (`judgment.py:447`), and so
     the record's disagreement owner (`judgment.py:408`);
   - `_own_units`' raw `scope` (`judgment.py:521-523`). It feeds `judged_units` (`judgment.py:480`), and so a challenge chain's class,
     and `own_subjects` (`judgment.py:500-505`).
   Both become empty for such a record. Disclosed with the check's result (C-L9c-1 (A)).
3. **Unchanged under C-L9c-2 (A):** adverse `JOINT_INVARIANT` and `HIGH_CONSEQUENCE` reviews stay salvageable on real
   ledgers (R25). A real ledger that declares a joint invariant can therefore have its `JOINT_INVARIANT` obligation
   `REFUSED` by a human's adverse review, as today. Disclosed.

#### L9c-R6: template 5 on item-level reviews (C9-G5; SD-227, revision 10 accepted)

**Owner text.** The register's S-10 row as revision 10 replaces it (SD-227); R28's form.

**The carried set** of an `ITEM` target is owned once in derivation (for example
`Workflow.item_level_carried(target)`). For each required part of the item with key `of`:
- take its `latest_integrated` enactment `e`, and read `r = current_result(e.transformation)` (R46);
- if `r`'s conformance states a route-1 uncertainty `{obligation, cause}`, the uncertainty is carried, unless
  `REVIEW(e.transformation)` was discharged in the state `e`'s integration was validated against.

That discharge is read through `REVIEW(X)`'s own discharge owner, `Workflow.discharge`, over `_answers` and
`_qualifies` (`workflow.py:1384-1390`, `1456-1472`). That owner covers:
- answers in `X`'s frame or a rebase `X'`'s (`in_enactment_frame`);
- SD-227's `review_records_uncertainty` clause.
So "the passing reviews the integration relied on" is the integration's own criterion, not a second search.

A mismatch between the two would fail closed: it could strand an item-level review, never admit a wrong one.

**Why it is empty.**
- SD-227 refuses an integration whose relied-on passing reviews do not record the current uncertainty.
- An integrated result is evaluated at the head its integration merged onto (`derivation/conformance.py:853-864`, `Conformance.evaluated`).
- An integrated `X` derives no re-attestation: `REVALIDATE(x)` is derived only for a pending candidate's result (`workflow.py:1237-1251`).
So the uncertainty cannot change after integration, and the set is empty on every reachable history.

**At Admission** (`memory_refusals`, `legality.py:409-457`), a passing `REVIEW` of an `ITEM` target is refused
`RETAINED` (`CONFORMANCE_RESULT`, its bytes kept; R31) when either:
- it carries `memory_uncertainty`: the carried set is empty, so any member is extra; or
- the carried set is not empty. No single object can record a list, so this fails closed, as a defect, exactly as the
  row says.

**Parity with `REVIEW(X)`.** In its reviewer's request, the refusal also stands in the review task's result-only
templates and refuses the request's other passing judgments and decisions (`legality.py:447-452`'s rule).

**`conformance_alone`'s guard.** It runs the clauses only for a transformation review or a `TASK_RESULT`
(`legality.py:467-470`). It widens to an `ITEM` review, so a human's unbound item-level review is checked too.

**Alternative:** read the member only. It leaves the "a carried set that did occur" clause of the row unrealized.

#### L9c-R7: the item-level brief (F-S28b) and the re-review brief (the recheck's N2)

**Owner text.** SD-227's row ("read on current results (each part's latest integration)"); Manual §16.11 (g)(1),
§16.5.

**F-S28b.** `Briefing.memory_uncertainties`'s `ITEM` branch (`derivation/briefing.py:467-470`) does three things
SD-227 rules out:
- it lists every enactment of the item and its parts, unintegrated ones and the item's own pre-partition iterations
  included;
- it reads each enactment's first result, `e.result`;
- it skips only those that an acting passing review records.

It becomes the carried set of L9c-R6, read from the one owner. The brief and template 5 can then never disagree, and
under SD-227 the brief lists nothing.
- **Carried assertion revised:** `test_gate_lift_l2e.py:1199-1221`
  (`test_an_item_level_review_skips_an_accepted_uncertainty`). Its synthetic target is on an unpartitioned item, so
  under SD-227 both of its cases list `[]`. The test is restated to SD-227 and its old expectation recorded as
  re-decided.

**The recheck's N2.** "`REVALIDATE(review)`'s brief does not say which cause the answer must record"
(`L9B-REPAIR-RECHECK-E6480F61-CLAUDE.md`). It was closed by L9b revision 4 (Codex's review of `2cb1889b`, B3;
`afda4da6`). The `REVALIDATE` branch reads `X`'s current result (`briefing.py:455-459`), and
`test_gate_lift_l9b.py:390` asserts the list. L9c owes nothing more for it beyond the rendered item-level brief in
L9c-R8's T4.

#### L9c-R8: owned surface, tests owed, mutants, regression, deferred

**Owned surface:**
- `admission/engine.py`: `_shape`, `supported_target` or `_ACCEPTED`, and the step-2 branch;
- `admission/legality.py`: `memory_refusals` and `conformance_alone`'s guard;
- `derivation/judgment.py`: `_target_work`, `_own_units` and `_policy_units` for `ITEM`;
- `derivation/briefing.py`: the `ITEM` branch;
- `derivation/workflow.py` or `items.py`: the carried-set owner, and a helper deriving the item-level target at a
  position;
- the tests.

Not touched: `ledger/schema.py`, `shadow_boundary`, the Manual, the catalogue, the register, release state, PEM.

**Tests owed.**
- **Admission tests** run through the real signed Admission and publisher, on a scratch composition: a `PARTITION`
  (`test_gate_lift_l8b.partition_spent`'s form) whose parts integrate as in `test_gate_lift_l7e.Lifted`.
- **Derivation-only tests** are marked as such.
- **Expected values** come from the texts cited, never from running the code under test.

| # | What | Expected, cited |
|---|---|---|
| T1 | a passing, independent `ITEM` review of the head's derived target, with its review task's result | admitted; the `REVIEW` obligation answered; the item `DISCHARGED`; a dependent item `READY` (Manual §13.7; L9c-R1 items 1-2) |
| T2 | the same target with `scope` (the item's own write scope, and another) | exactly `REF_TARGET`, `PASS` and `NO_PASS`; the `NO_PASS` absent from the replayed chain (SD-224; L9c-R2) |
| T3 | `of`, `at`, one `changes` element each perturbed; a frame other than `ADMITTED` | exactly `REF_TARGET` (§8.3 step 2) |
| T4 | after a part re-integrates: a `NO_PASS` of the earlier derived target | admitted, never-lost (§5.10 (d)); the earlier target's `PASS` refused `REF_TARGET` (RRB3's precedent) |
| T5 | a second passing review, bound to the same obligation | `OBLIGATION_ANSWERED` (§10.3; the check reads a bound record's obligation, `legality.py:362-364`) |
| T6 | a passing review by a part's output author (an agent of a part's lineage, and an authenticated human author with no `NON_AUTHORSHIP_ATTESTATION`) | admitted, with `nonind` true; it answers nothing, so the `REVIEW` obligation stays open and the item `OPEN`. Manual §5.10 (f): a record with a requirement is independent only when its judge is not among the authors of the judged content; §5.10 (a)'s classification is fixed at admission; §13.7: its independence is measured over the item's work's authors |
| T7 | template 5: the member present; the member absent | refused `RETAINED`; admitted (SD-227) |
| T8 | template 5, derivation-level (hand-built history): a part's latest integration whose current result states a route-1 uncertainty, with `REVIEW(X)` not discharged in its integrating state; and a part integrated through a rebase `X'` whose review in `X'`'s frame recorded the uncertainty. The rebase case is a hand-built rebase history at the derivation level, so it always runs | first case: carried set non-empty, so the passing item-level review is refused `RETAINED`, the reviewer request's other permissive records too, and the same for a human's unbound review (SD-227's fail-closed clause); rebase case: carried set empty, the review admitted (L9c-R6: reliance read through `REVIEW(X)`'s own discharge owner) |
| T9 | the brief (F-S28b): unintegrated and pre-partition enactments, a first result superseded by a re-attestation before integration | none listed; the rendered brief has no "Required review items" section; l2e's revised test (L9c-R7) |
| T10 | `W` (derivation-level): an `ITEM` record carrying a raw `scope` (hand-built); a part writing `ssds.unclassified`; an R1-tightened later revision | the raw scope ignored by `_target_work`, `_own_units` and `_policy_units`; `ssds.unclassified` outside `W`, its maker among the authors; the narrowed scope applied (§5.10 (b); F-S24b) |
| T11 | the carried route | a no-part objection on an earlier result is retired by an admitted passing review of the newer result. Owner of the retirement: the plan's accepted reading E32, with same-family check of `eccd24bd` B-S8, which `items.py:1069-1071` cites. Manual §16.5 for the brief carrying the objection; Manual §10.4 and catalogue §10.4 for the no-part route until then |
| T12 | the real-ledger argument, through `cli.py`'s composition (`test_gate_lift_l3b.RealComposition`'s form) | passing and `NO_PASS` `ITEM` reviews pass the boundary and are refused `REF_TARGET`; no item-level `REVIEW` obligation derived; `JOINT_INVARIANT` and `HIGH_CONSEQUENCE` unchanged (passing `SCHEMA_UNSUPPORTED`, adverse salvaged) (L9c-R5) |
| T13 | the gate | `test_phase_f_step6c.py:242-245` restated: `ITEM` no longer gated; `JOINT_INVARIANT` and `HIGH_CONSEQUENCE` still are (C-L9c-2 (A)) |
| T14 | a valid adverse `ITEM` review (of the head's derived target, and of its `at`'s) in a request rejected for another reason (a co-submitted record refused at its own step) | salvaged, present in the replayed chain (R25; Manual §8.3 step 6) |

**Carried assertions and expected fixture changes:**
- `test_phase_f_step6c.py:242-245` (T13);
- `test_gate_lift_l2e.py:1199-1221` (L9c-R7);
- the `integrated` cases of `test_gate_lift_f_s24b.py`, which set a raw `ITEM` scope on hand-built histories with no
  plan item (`:28-40`, `:89-95`, `:113-183`). They are re-expressed through a derived item's write scope, or through
  the transformation form, which keeps F-S24b's containment cases. Their old raw-scope expectations are recorded as
  replaced by SD-224;
- `test_partition.py:169-179` stays as it is (derivation level).

**Mutants**, each killed by a named test:
- the shape lifted for `JOINT_INVARIANT` too (T12, T13);
- equality ignoring `scope` (T2);
- salvage withheld from adverse `ITEM` records that pass step 2 (T14);
- the carried set read by a separate search that misses rebase frames (T8's rebase case);
- the head-only rule for adverse targets (T4);
- the at-`at` rule applied to passing ones (T4);
- template 5 reading only the member (T8);
- the brief reading `e.result`, or every enactment (T9);
- `_own_units` reading raw `scope` (T10);
- `W` with `scope = None` (T10);
- `conformance_alone`'s guard left narrow (T8's human case).

**Regression:**
- the SSDS suite file by file;
- the Core suite;
- the protocol suite;
- `run_models.py --seeds` (S-28's cases are already `settled`, relabelled at revision 10's acceptance).

**Deferred, not claimed:**
- `JOINT_INVARIANT` and `HIGH_CONSEQUENCE` admission (C-L9c-2);
- the latent `changes` reading of L9c-R4;
- real-ledger qualification (F1);
- L9d's item-level reruns of §5 row 28 (PEM #17), which consume T1 and T7.

## Questions for the stakeholder

| Question | Recommended answer | Alternatives and their consequences |
|---|---|---|
| **C-L9c-1 (SERIOUS CHALLENGE SC-L9c-1): SD-224 with its premise corrected.** An adverse review of an integrated target has been admissible all along, through never-lost salvage (R25). A salvaged one may exist, with or without a `scope`, on fixture ledgers and possibly on a real one, which is unchecked here (F1). | **(A)** SD-224 stands for every `ITEM` review, admitted ones included. Derivation reads no raw `scope`, and `W` is read in the item's write scope (L9c-R3). Step 2 refuses an `ITEM` review naming no derived target (L9c-R2), on every system. On a real ledger that refuses records salvaged today, disclosed at L10. An operator with real-ledger access checks whether the real shadow ledger holds any `REVIEW` with an `integrated` target. Any found is reported before the build, and its reading change disclosed (L9c-R5 item 2). Cost: on fixture ledgers, admitted adverse `ITEM` records whose `of` names an item with integrations may change their `W`, and where `W` changes, their reach and own subjects change with it. A scoped record's raw `scope` is replaced by the item's write scope at `at`. An unscoped record's `W` can only shrink, to its changed units inside that scope. It changes only where the work changed `ssds.unclassified` or a unit outside a tightened scope, and the typical record is unchanged. A record naming no such item keeps an empty `W`, and loses only its raw-scope reads. | **(B)** Grandfather: keep reading an admitted record's raw `scope` and today's unscoped `W`, and apply L9c-R2 and L9c-R3 only to new records. One target type would then have two meanings, and N1 stays owed for the old records, whose unchecked scope keeps feeding reach and independence. **(C)** Keep today's salvage for adverse `ITEM` reviews: no step-2 check for never-lost ones, so a scoped adverse one is still salvaged. That reverses SD-224's scope refusal for adverse records, bogus adverse records stay admissible on real ledgers, and "a real ledger cannot admit one" fails. |
| **C-L9c-2: `JOINT_INVARIANT` and `HIGH_CONSEQUENCE` reviews.** L9c's row admits the type-3 target with `ITEM`'s references, and asks only a reading for the other two. A `JOINT_INVARIANT` obligation is derived on any admitted change touching the invariant's units, absorptions included (`workflow.py:958-967`), so a real ledger declaring an invariant can derive one. Today a bound or human adverse review answers it and makes it `REFUSED`, which derives a `COORDINATE` (`workflow.py:1510-1513`, `reports.py:1549`). Such a review is salvaged, and F1 passes `REVIEW` by kind. No passing review can be admitted, so the obligation can never be discharged. `HIGH_CONSEQUENCE` is Manual §9.2 meaning with no policy key, register row or derivation. | **(A)** L9c builds `ITEM` only. The other two stay exactly as today: a passing review is `gated`; an adverse one is salvaged (R25), with its raw `scope` and `changes` read as today, and can make a `JOINT_INVARIANT` obligation `REFUSED` and open its decision, real ledgers included. `JOINT_INVARIANT` obligations therefore stay refusable but never dischargeable: one that no adverse review answers stays open, which is a Manual §10.3 stranding, as today. L9c-R4's reading and its `changes` finding are recorded for the later build. Everything is disclosed at L10. `HIGH_CONSEQUENCE` goes to Stage S, disclosed meanwhile as an unbuilt Manual mechanism. Cost: none new; the stranding and the adverse-only path continue. | **(B)** Build `JOINT_INVARIANT` in L9c, with L9c-R4's references and `W`. Its obligations become dischargeable, and adverse reviews are checked at step 2. That has two real-ledger effects, both the stakeholder's under R25 and GR13:
  - a widening: absorption-derived obligations become dischargeable on real ledgers too, so a real ledger could admit a passing `JOINT_INVARIANT` review;
  - a tightening: bogus adverse `JOINT_INVARIANT` records, which real ledgers salvage today, are refused at step 2, as C-L9c-1 discloses for `ITEM`. It also re-decides `test_judgment.py:185-186`'s `changes` form. A larger build. **(B′)** As B, but a passing review only where the deriving change is an integration. That part is fixture-only by construction (L9c-R5's argument). Absorption-derived obligations stay refusable but never dischargeable.
  - The step-2 check still applies to every adverse `JOINT_INVARIANT` review, whatever its deriving change: an adverse one must name a change that derived a `JOINT_INVARIANT` obligation for its invariant.
  - So B′ keeps B's real-ledger tightening, without its widening. |

## Evidence state, memory and scientific checks

**Basis.**
- The readings rest on reading the baseline's owners (file:line above), the accepted texts cited, and two probes.
  The line numbers were taken at `5bd71a21`; no `orchestrator/src` change lies between it and `e54d7aa4`.
- **Probe 1** (the salvage, SC-L9c-1): through the real signed Admission on a fixture ledger.
- **Probe 2** (L9c-R1): derivation only, on a scenario ledger.
- Both probe scripts are in the scratchpad (`l9c-probes/`), were run as temporary copies inside
  `orchestrator/tests/ssds/`, and were removed. No source or test was changed, and no real ledger was touched.
- **Existing modules run, all OK:** `test_phase_f_step6c`, `test_partition`, `test_gate_lift_l2e`,
  `test_gate_lift_l9b`, `test_gate_lift_f_s24b`, `test_judgment`, `test_gate_lift_l3b`, `test_gate_lift_l8e`,
  `test_gate_lift_l3d`.
- The probes observe the baseline only, and qualify no production owner (DS-001).

**Project memory.** Not activated. This is the first build of a carried mechanism, with no recurrence, migration,
restoration or memory-bound workplan question. The round's PEM basis is unchanged, and no PEM is read or modified.

**Scientific checks.**
- **Findings:** SC-L9c-1, L9c-R4's latent `changes` reading, and `HIGH_CONSEQUENCE` as an unbuilt Manual mechanism.
  No scientific finding.
- **Realized results:** none produced or reviewed, and no gate evidence prepared.
- **Variants:** none selected.

**Stop conditions:**
- any admitted `REVIEW` with an `integrated` target found on a real ledger (C-L9c-1 (A)'s check): report it before
  the build;
- a build finding that the at-`at` derivation cannot be computed at Admission's cost: report it rather than fall back
  silently.

## Revision 1: repairs after the same-family check of `5d2e6275`

The check ([report](../../scratch-l9-2026-11-20/l9c/check-5d2e6275.md), untracked) was NO-PASS on B1.
- It confirmed SC-L9c-1, including through `cli.py`'s real-ledger composition, and its routing.
- It raised no new SERIOUS CHALLENGE.
- The branch is rebased onto `e54d7aa4` (G2 workplan revision 10 accepted).

**B1, the stakeholder questions' statements.**
- **B1 (a).** `JOINT_INVARIANT` is no longer called "unanswerable", in "What does not change" or in C-L9c-2. A bound
  or human adverse review answers it and makes it `REFUSED`, deriving a `COORDINATE`. What holds is that it is never
  dischargeable. C-L9c-2's options and costs are restated accordingly, and L9c-R5 item 3 says the same for real
  ledgers.
- **B1 (b).** SC-L9c-1's "Why it matters" and C-L9c-1 (A)'s cost now cover unscoped salvaged adverse `ITEM` records,
  whose `W` changes from every unit the work changed to the units in the item's write scope (overstated: an unscoped
  record's `W` can only shrink, corrected in revision 2's RB1). They also cover records
  naming no item, which keep an empty `W` and lose only their raw-scope reads.

**The notes.**
- **N1.** Revision 10 is accepted. The binding caveat, the stop condition and the "13 cases relabelled" regression
  line are removed. The header records the new baseline.
- **N2.** L9c-R5 lists the real-ledger changes in full: the refusal; conditionally on the operator check, the two
  raw-scope reads' consumers (`domain_of` and the disagreement owner; `judged_units` and `own_subjects`); and the
  unchanged `JOINT_INVARIANT` path.
- **N3.** L9c-R4 cites `test_judgment.py:185-186`'s transformation-id `changes` as counter-evidence. It records that
  expectation as one to re-decide, and narrows "no effect" to "on any answer".
- **N4.** Revision 180's entry is added to the plan corrections, and `checks.py:273-274` is cited in SC-L9c-1.
- **N5.** Option C is stated to keep salvaging scoped adverse records, reversing SD-224's scope refusal for them.
- **N6.** The tests are corrected:
  - T5 is a bound record;
  - T6 states one value (admitted, `nonind`, answers nothing) with its owners;
  - T11 cites Manual §16.5 and §10.4 and catalogue §10.4 instead of code;
  - T14 is added: a valid adverse `ITEM` review salvaged from a request rejected for another reason. Its mutant is
    added.
- **N7.** `HIGH_CONSEQUENCE` cites Manual §9.2. It is recorded as an unbuilt Manual mechanism that Stage S realizes,
  disclosed at L10.
- **N8.** L9c-R3's `None` fallback is removed. With no item at `at`, the scope is empty, which is reachable only for
  pre-L9c salvaged or hand-built records.
- **N9.** L9c-R6 reads reliance through `REVIEW(X)`'s own discharge owner (`_answers` and `_qualifies`, rebase frames
  included). T8 gains a rebase case and its mutant.
- **N10.** L9c-R2 states the alternative to the head-only rule for passing reviews.

## Revision 2: repairs after the bounded recheck of `d46ffc6f`

The recheck ([report](../../scratch-l9-2026-11-20/l9c/recheck-d46ffc6f.md), untracked) was NO-PASS on RB1, with no
new SERIOUS CHALLENGE. B1 (a) and N1-N10 are closed.
- **RB1.** In SC-L9c-1's "Why it matters" and C-L9c-1 (A)'s cost, the `W` change is now stated exactly, by kind of
  record:
  - **Scoped:** the raw scope is replaced by the item's write scope at `at`.
  - **Unscoped:** `W` can only shrink, to its changed units inside that scope (`judgment.py:94-97`). It changes only
    where the work changed `ssds.unclassified` or a unit outside a tightened scope, and the recheck's probe found the
    typical record unchanged.
  - **Either way:** reach, independence and subjects change only where `W` does.
- **RN1.** "What does not change" now says "L9c-R5's stated changes", naming the conditional second item.
- **RN2.** T8's rebase case is a hand-built derivation-level history, unconditional, so its mutant is killed.
- **RN3.** C-L9c-2 (B) names its real-ledger tightening beside the widening. (B′) applies the step-2 check to every
  adverse `JOINT_INVARIANT` review, so it keeps the tightening without the widening.
- **RN4.** T11 cites E32 and same-family check `eccd24bd` B-S8 as the owner of the retirement, as `items.py:1069-1071`
  does, with Manual §16.5 and §10.4 for the brief and the route.
- **RN5.** SC-L9c-1 says that the `cli.py` composition ran over a fixture home, not a real ledger.
