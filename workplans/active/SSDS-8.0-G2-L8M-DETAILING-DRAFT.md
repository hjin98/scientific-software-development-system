# L8m human answers to attention

Proposed detailing under SSDP 7.2.1, revision 6. Claude (Anthropic family) drafted it. Revision 4 was checked by both
families and closed at `1e3edbef`; revisions 5 and 6 apply the stakeholder's SD-219 (SC1, raised by the build's review)
and SD-220 (a qualification of R192's T1).
The revisions so far:
- revision 1 repaired the first checks, and then applied SD-217 and SD-218;
- revision 2 repaired the first rechecks;
- revision 3 repaired the second rechecks;
- revision 4 repairs the third same-family recheck;
- revision 5 applies SD-219 to R189 (a Serious Challenge always blocks);
- revision 6 applies SD-220 to R192's T1 (two kinds' cells derivation-level).
Baseline `c90581eb4285b51076925fbe982afc9b3e7115c3`; gate-lift plan §4.10, row L8m (C-G1 to C-G7, A-G15).

**Authority.** The cycle's decisions are already made; this draft only realizes them.
- SD-188 (C37) routes R30's widening to the nine attentions a human cannot answer today.
- SD-210 to SD-216 (stakeholder item 132) decide the semantics, applied as G2 workplan revision 8's rows. Those
  rows bind on blob `85cde2b6` at `33c646f1` and are bound in
  [round batch 8](../../qualification/ssds80/GATE-LIFT-STAGE-S-ROUND-SSDS-8.0.md#batch-8-r30s-widening-s-18-to-s-23-proposed-2026-11-15).
- The owners are Manual §§3.4, 5.2–5.3, 5.10 (f)/(h)(4), 8.3, 10.3, 15.2–15.6 and 16.8 (blob `38f75696`), and
  catalogue §§3.4, 15.2–15.6 and 16.8, including R8 (blob `90bf3eae`), read through the register.
- The [shared activation](SSDS-8.0-G2-L8K-L8N-SHARED-ACTIVATION.md) (SD-202) owns `ssds-rules/3`.

R181–R192 below are the cycle readings. They choose only how the build realizes the decisions. Where a reading
makes a choice the decisions leave open, it says so and gives the alternative.

**Decided by the stakeholder (C49, C50; item 133).** Two parts of the accepted scope had no realization the author
could choose, so they went to the stakeholder, who took both recommendations:
- **SD-217 (C49):** C-G5's merged inspector entries. The merge record moves to a later §15.6 design round, and C-G5
  is partly closed (R190).
- **SD-218 (C50):** blocking-report suspension. L8m builds the resumption predicate and the resume gate, and
  suspension goes to L9 (R189).

**What does not change.**
- R92, R145, R147 and F1 stay in force on `ssds-rules/1` and `/2`, which includes the real shadow ledger. On those
  systems, derived obligation ids, readiness reasons, suppressions, refusal codes and inspector text stay byte for byte
  as at the baseline.
- There are two exceptions on every system, both disclosed:
  - R191's correction to `Briefing.unfloored_failures`;
  - the schema's static acceptance of `fields.content_ref` (SD-211's in-place change), which Admission still refuses
    outside `/3` (R185).
- The PEM, fence and late-publication rules (R30, R81–R84, SD-204) keep their counting, identity, supersession and
  effects on every system.
- No Manual, catalogue, release-state or PEM text changes.
- `REDIRECT` stays refused (SD-214).

## Readings

#### R181 — activation: exactly `ssds-rules/3`, one predicate

The widened semantics apply when the evaluated state's ruleset system is exactly `ssds-rules/3`, and only then.
One predicate, owned by R182's attention owner, decides this. Derivation, Admission and the inspector all read
it, so a derived attention's readiness and its answer's admissibility can never disagree.

Why `/3` and not a new system: `/3` starts only at a signed fixture genesis, and no `RULESET_ADOPTION` enters or
leaves it (`derivation/history.py`'s transition check), so no ledger outside test fixtures carries it. SD-216
accepts an identity change "for opt-in fixtures only", with affected fixtures rebuilt. A `/4` would repeat the
decoder, history-fold and transition machinery without protecting any ledger. The L8k, L8l and L8n receipts stay
true of the candidates they bind. L8m's build reruns their `/3` tests, and the only expected changes are the ones
R192 lists.

Why no Admission flag, unlike L8l's `fixture_offers`: a flag would let a `/3` composition derive `READY` attentions
that its Admission refuses. That is the ready-but-unanswerable defect §6 lists. F1's boundary is unchanged:
`HUMAN_DECISION` is outside F1's real-ledger boundary kinds, so F1 refuses every HD on the real ledger whatever its
system.

**Stop:** if any ledger carrying `/3` is not a test fixture, or a retained `/3` fixture is evidence whose bytes
the change would reinterpret, stop and ask the stakeholder.

#### R182 — one attention owner and the nine kinds

A new derivation module (its name is the implementer's) owns, for one state:
- the activation predicate;
- each derived `HUMAN_ATTENTION`'s kind;
- S-19's table: the allowed outcomes per kind and the effect of each;
- the counted answer and the answer state (R184);
- a condition's onset (R183);
- the inspector text for outcomes and effects (R190).

`Reports`, `Workflow`, `Briefing`, `Legality`, `authorize` and `render` consume it. No second copy of the table
exists anywhere.

The kind comes from the attention's typed target, never from prose or detail text:

| Target | Kind |
|---|---|
| `{report}`, report kind `HUMAN_QUESTION` | report question |
| `{report}`, any other report kind (including a challenge's attention) | report notification |
| `{escalated}` | escalation |
| `{waiting}` | no eligible judge |
| `{floor: "integrity:CODE:…"}`, CODE not `LATE_PUBLICATION` | other integrity floor |
| `{floor: "objective:…"}` or `{floor: "criteria:…"}` | plan amendment |
| `{floor: "disagreement:…"}` | disagreement floor |
| `{floor: "delegate:…"}` | delegate floor |
| `{intake}` with reason `F-e` | F-e |
| `{intake}` with reason `budget` | spent `INTAKE` budget |
| `{offer, adverse, vetoes}` | unowned-offer disagreement |

`{pem: unavailable}`, `{fence}` and `{floor: "integrity:LATE_PUBLICATION:…"}` are **control families**. They keep
their existing readers and rules on every system. Any other target shape is answerable by nothing, so it fails
closed (R186).

#### R183 — identity and onset (SD-216)

On `/3`, the identity of each new attention is built by one constructor, which `Reports.identities` also uses.
- **Notifications** (report, escalation, and the four floor kinds) are keyed on their typed target with empty
  `params`. Display materiality and the routing plan are excluded from the id. The derived obligation still carries
  the materiality as display data, outside its id. How it carries it (a field or a side table) is the
  implementer's choice, but there is exactly one owner, and every reader in R191 reads it there. The floor keys keep
  their current event components.
- **Conditions** keep the target members that existing readers use: `{waiting: o}` and `{offer, adverse,
  vetoes}`. F-e and spent-budget conditions use the new target `{intake: s}`, where `s` is the investigator step's
  obligation id. `params` add `reason` (for intake) and `onset`.
- **What names the run: a D4 choice.** For a spent budget, the step's target names its absorption, so it names the
  run. An F-e step's target is `{absorption: None, key}`, which names no run. So for F-e, this draft reads S-19's
  "exact run" as the key plus the onset. The alternative was to add a run component to the F-e target; it is not
  taken, because F-e is defined by there being no absorption-origin run to name.

**Onset** is the least position `k` such that the condition holds at every position from `k` to the evaluated
one. It is a pure historical derivation: no counter, no latch and no operator state.

**No recursion.** At each historical position, the condition is read from facts that never contain an
onset-bearing attention:
- the base obligations;
- the underlying obligation's readiness;
- the intake and disposition queries.

On `/3`, that requires every onset-bearing attention (no eligible judge, unowned offer, F-e, spent budget) to be
derived **outside** `base_obligations`. It is derived in the attention owner's layer, which `Workflow.obligations`
appends, as `waiting_attention` already is. Two consequences:
- the unowned-offer attention, built today inside `_disagreement_obligations` (part of `base_obligations`), moves to
  that layer on `/3`;
- the F-e and budget attentions are never placed in `_intake_obligations`.

The offer condition is then read from the standing dispositions and the relief query, not from the attention.
Under `/1` and `/2`, the offer attention stays where it is, byte for byte.

The same invariant covers `binding_index`. A historical readiness can reach the index (through `memory_waits`,
`unavailable` and the conformance binding), so on `/3` no onset-bearing attention may enter the head binding index.
Moving the offer attention out of `_disagreement_obligations` also removes it from that index.

Per kind, the condition holds at a position when:
- **no eligible judge:** `o` is derived there, and its readiness waits on "no eligible judge";
- **F-e:** an investigator step with the same target is derived there and undischarged, and its target names no
  absorption-origin run;
- **spent budget:** an investigator step with the same target is derived there and undischarged, and R145's count
  there is at least the budget then in force;
- **unowned offer:** the triple's standing pair is derived there, meaning the adverse and vetoed dispositions both
  stand and the adverse one is not relieved, read from the disposition queries.

The step's existence is part of the condition: an undischarged-looking query on an absent step does not count. So
the onset never precedes the first appearance of the step or obligation. A condition that ends and later returns has
a new onset, so it is a new attention.

Under `/1` and `/2`, and for the control families everywhere, identities are unchanged. In particular,
`_floor_events` builds every integrity floor in one loop, and its `LATE_PUBLICATION` floor is the late attention, with
the same id as `late_attention(n)`. So that loop keeps the control-family constructor for `LATE_PUBLICATION`, with
its params unchanged, and rekeys only the other integrity codes.

**Cost.** Every derivation of a `/3` state computes the onset of every derived condition attention, Admission's
included, since `Legality` derives every obligation id. Trial histories start with a cold cache. A scan visits at
most as many prefixes as the condition's uninterrupted duration. Each visit costs a historical derivation of the
non-attention facts. That derivation can pull an earlier state's full obligations through `issued_obligation`, so a
visit may cost more than its own prefix's facts. It is reused through the history's `at(k)` cache where that cache is
warm.

**Stop:** if onset cannot be computed exactly at that cost, report it at the build rather than approximate. No
runtime cost qualification of the owner exists yet.

#### R184 — counting, author correction and loss (SD-210)

**Candidates.** For attention `A`, a candidate answer is a `HUMAN_DECISION` that:
- has target `{obligation: A.id}`;
- has actor class `HUMAN`;
- **acts** in the evaluated state, as Manual §5.2 defines acting (`State.acts`). That includes an `ADMITTED` record
  and a record declaring the frame of an integrated enactment. No frame restriction is added;
- is not `REVOKED` or `BLOCKED`, and is not withheld by a loss boundary (`cont`);
- is not superseded by an authorized correction, defined below;
- has an outcome `A`'s kind allows;
- has admissible fields (R185).

**The counted answer** is the candidate at the earliest position.

**Ties.** Admission never admits two answers to one attention at one position (R186), but an injected fixture can.
If the earliest candidates share a position, the attention is **conflicted**:
- no answer counts;
- the inspector shows the conflict;
- the attention is `WAITING` on "conflicting answers `h1`, `h2`";
- Admission refuses every later answer to it with `OBLIGATION_ANSWERED`.

This is fail-closed. Record-id order never chooses a human decision.

**Authorized correction.** A supersession is authorized for counting when the superseding HD:
- names exactly one record in `supersedes`, the answer that counted at the superseding HD's own position;
- has the same actor and the same target;
- acts.

The corrected answer stays superseded from then on, whatever later happens to its replacement. This follows Manual
§5.3, under which supersessions are not gated by continuity; `State` already records acting supersessions
independently of the superseder's later status.

So:
- **a correction chain** `h0 ← h1 ← h2` leaves only `h2` as a candidate;
- **a replacement that is later blocked, revoked or withheld by loss** stops counting, and no earlier answer
  revives. The attention then has no counted answer and reopens (below);
- **an injected second candidate** that a replacement does not name is unaffected by it;
- **any other supersession** (by another actor, on another target, or of an answer that did not count) is ignored
  for counting, and Admission refuses it (R186).

**Loss and force.** When the counted answer stops counting and no candidate remains:
- a notification reopens `READY`;
- a condition attention becomes `READY` for a fresh answer, while the underlying wait stays as it was.

Matching bytes never revive an old answer, since answers are identified by record id. Work already done is not
undone; its own owners re-evaluate it.

PEM's latest-counts rule (R30) and the fence and late first-counts rule (R81) are unchanged.

#### R185 — the closed form and its content (SD-211, SD-214)

**Schema.** `HUMAN_DECISION` gains one closed optional member, `fields.content_ref: {digest}`, with the same
digest checker the existing `content_ref` shape uses. Being static, the schema accepts the member on any system's
ledger. There is no `redirect` member: one is an unknown member, refused `SCHEMA_RECORD`.

**Admission.**
- Under `/1` and `/2`, an HD carrying `content_ref` is refused `SCHEMA_RECORD`, the same code an extra member gets
  today.
- Under `/3`, `ANSWER` requires `content_ref`, and every other outcome, on any HD including the control families,
  must omit it. Either violation is `SCHEMA_RECORD`.

Both rules are **step-1 (schema) refusals**, made where step 1 runs in `admission/engine.py`. They are not made in
`authorize` or `Legality`. `record_violations` is static and cannot see the ruleset, so the engine supplies the
`/3` activation to step 1's record checks. Under `/1` and `/2`, the refusal is then exactly `{SCHEMA_RECORD}` at
step 1, byte for byte as today, and no later step sees the record.

The `offers` fixture flag on `guarded_member` is not used for this, because R181 rejects an Admission flag and that
hook yields `SCHEMA_UNSUPPORTED`.

**The content object.** The digest names a `LEDGER`-store object. `admission/checks.py`'s `referenced_objects` does
not read HD fields at the baseline; the build extends it to read `fields.content_ref.digest`. A missing object is
then `REF_OBJECT`, and the retained-object path keeps it.

An object supplied with the request already passes the existing canonical-JSON, digest, bound and secret checks
(`verified_objects`: `SCHEMA_OBJECT`, `SECRET_DETECTED`).

**Its shape: a D4 choice.** The object may be any canonical JSON value. The alternative was a closed narrative
shape such as `{text}`; this draft does not choose it, because SD-211 asks only for presence, and the answer's prose
is the human's inert data, not machine-checked. Its adequacy is the human's to answer for, and open to challenge.

**L1c closed-object audit.** The member has two consumers:
- R184's admissibility, which reads only its presence;
- R190's inspector, which shows the digest and whether the object is retained, and never executes or
  interprets it.

The member is refused until both consumers are in the same build commit. This is R160's staging pattern.

#### R186 — Admission's gate and refusal codes

**Atomicity already holds for human decisions.** Two independent existing classifications give it:
- Admission accepts only when `blocking(refused, alone)` is empty. Some records are refused alone without rejecting
  the request, such as an ineligible `ADJUDICATION` or step 7's `CONFORMANCE_RESULT`. An HD is never one of them, so
  any refused HD rejects the request.
- A rejected request salvages only never-lost records that pass their own checks. A schema-valid HD is never
  never-lost, because `HUMAN_DECISION` is not an adverse kind, so no HD is salvaged.

So when any HD in a request is refused, no HD in it is admitted, including PEM, fence and late HDs.
That is exactly what SD-210 ("refuse the request's human decisions") and SD-215 ("any refused member refuses all of
the request's human decisions") require. Two points follow:
- the request's never-lost reports are still salvaged as today, subject to their own checks, authentication and
  the cascade;
- the existing refused-alone and salvage rules are unchanged;
- L8m adds no batch mechanism, no extra refused-log entries for siblings and no ledger-entry change. The refused
  entry's closed `{record_id, reasons, object}` shape is unchanged.

**Where the checks run, and the dispatch.** On `/3`, the nine-kind checks run in `Legality`, against the held head's
workflow, as R30/R82's target gate does today. Every `/3` HD is classified once, at the held head (never in the
trial), by the owner.

**The call path.** `admission/engine.py` builds the classification from the same held-head support it already
passes to `Legality`. `authorize`'s only caller is `Engine.authorized`, and `Engine.authorized`'s three callers all
have that held-head support in scope:
- the ordinary rounds;
- the salvage round;
- the final one-request integration round.

Each passes the classification into `authorize`. It is fixed per request, because the refusal loop rebuilds only the
trial. Neither the signed base nor the trial is ever its source, because a notification may arise after the base, and
the trial may already have removed it.

An `authorize` call given no classification keeps today's R30 behaviour. That covers tests that call it directly, and
every `/1` and `/2` request.

There are two outcomes:
- **A control-family attention:** `authorize`'s R30 outcome and supersession branch applies unchanged, and so do
  R30/R81/R84 and SD-204. Membership comes from each family's owner, whether the attention is derived, answered or
  ended, never from the derived set alone, because an answered fence or late attention is no longer derived. The
  owners are:
  - the fence attention of every admission in `s.fences`;
  - the late attention of every position in the publication `late` set;
  - every `pem.unavailable` attention any admitted result has ever raised, answered or not.

  `Workflow.unavailable` holds only each obligation's last result, so it would miss an ended PEM attention. The
  owner therefore enumerates the PEM family by applying `Reports.unavailable`'s construction (target `{pem:
  unavailable, obligation}`, params `{cause}`) to every admitted `TASK_RESULT` that stated a route-2 uncertainty,
  not only to each obligation's last one. That is one pass over the admitted results, done once per request with the
  rest of the classification.
- **Every other target**, whatever its shape: a nine-kind attention, whether derived, answered or ended; an unknown
  id; or the id of an obligation that is not an attention. `authorize` does not apply the R30 branch to it. Its
  HD-specific codes come only from the table below; the generic per-record checks of `_record_codes` that apply to
  every record still run. So an author's correction of an answered notification is admissible, and no code is added
  twice.

Under `/1` and `/2`, the R30 branch applies to every HD, exactly as today.

**Earlier steps refuse first, and their codes stand.** An HD reaches these checks only after passing the existing
earlier steps:
- schema (`SCHEMA_RECORD`);
- authentication and the actor checks (`AUTH_ACTOR` for a nonhuman or task-bound record);
- references. These include `REF_RECORD` for a `supersedes` naming no record, `REF_DUPLICATE` for identical bytes,
  `REF_OBJECT` for missing content, and the request-level object faults.

R186 changes none of those steps.

**The nine-kind checks** then accumulate, as `Legality.codes` does today, with R84's `NOT_SETTLED` still checked
before the target gate:

| Condition | Code |
|---|---|
| target not a nine-kind attention: unknown, other-shaped, never derived, or a condition not derived now | `OBLIGATION_NOT_DERIVED` |
| outcome the table refuses: `ACCEPT`, `REJECT` and `REDIRECT` always; `ACKNOWLEDGE` on a question; `MOOT` on a condition | `OBLIGATION_OUTCOME_INVALID` |
| a counted answer exists, or the attention is conflicted, and this record is not an authorized correction | `OBLIGATION_ANSWERED` |
| `supersedes` that R184 does not authorize | `AUTH_SUPERSEDES` |

**An answered notification.** It has left the open list. The owner therefore enumerates answered notifications
historically from their retained source events, as `pem_attentions` already reads answered memory attentions. A
second answer then gets `OBLIGATION_ANSWERED`, and an author's correction is admissible. `OBLIGATION_NOT_DERIVED` is
reserved for:
- a target that never existed;
- a condition that is no longer derived, where even a correction is refused. This is a D4 reading of S-22's
  exception "except the exact authorized replacement". The exception keeps an answered notification's target
  answerable by its author's correction, because the notification's source event is retained. An ended condition
  has no current occurrence left to answer (S-21), so the exception does not reach it. The alternative was to let
  the author correct an ended condition's answer through the historical target. It is not taken, because the
  corrected answer could change nothing: the attention is no longer derived, and a return is a new occurrence with
  a new id;
- an unanswered notification that left the derived set without an answer (a non-floor report withdrawn by its
  raiser or reclassified to `ROUTINE`). The historical enumeration covers answered notifications only.

**Duplicates.** When two HDs in one request that reach `request_codes` name the same nine-kind attention, the
request is refused with `OBLIGATION_RESULT_DUPLICATE`, in every record order. This is R81's request-level code,
widened to the nine kinds. If one of the two was already refused at an earlier step, the request is rejected by that
refusal instead.

**Unchanged.**
- R81's refusal for fence and late answers.
- SD-204's `REF_BASE` on human recovery events.
- The F1 composition's refusals.
- Under `/1` and `/2`, `authorize`'s R30 branch (`SCHEMA_UNSUPPORTED` for an outcome other than `ACCEPT` or
  `REJECT`, and `AUTH_SUPERSEDES` for any `supersedes`) and `Legality`'s R30/R82 target gate, exactly.
- On `/3`, the control families keep R30's outcome and supersession refusals, apart from R185's `content_ref` rule.

#### R187 — notifications and escalation routes (S-19, S-20)

**What an answer closes.** On `/3`, a counted answer removes a notification attention from the derived obligations,
and changes nothing else:
- integrity: `INTEGRITY` and Phase H recovery remain;
- disagreement: the failure, its veto and its disposition routes remain;
- plan amendment: `PLAN_ACCEPT` and issuability remain, and no plan revision is accepted, rejected or amended;
- Serious Challenge: `ADJUDICATE` and its freeze remain;
- delegate: the material finding remains;
- escalation: the originating decision's counted answer and any item or realignment chain are unchanged.

**Readiness.** On `/3`, R92's wait text is not derived, and an escalation attention is `READY`. Suppression of
report, escalation and floor attentions reads R184's counted answer, not `_resolved_by_human`'s "any human decision".

**Escalation routes.** Each origin keeps S-20's route:
- An item route keeps its `COORDINATE` owed (R85).
- A held item chain stays held.
- A report `COORDINATE`, a detected recurrence, a refused review, `pem.stale_binding` and `NEWER_EXTERNAL` derive
  the attention once answered.
- Late-revert and re-apply coordinations stay `AMEND`-only (R86, R91).

**S-1 realignment.** On `/3`, an `ESCALATE` that is the counted answer of an S-1 realignment decision derives no
escalation attention, because R142's human-held continuation already carries it (PC-2). This changes L8n's `/3`
fixtures that escalate a realignment (R192). Under `/1` and `/2`, the duplicate attention remains, and is disclosed at
L10.

#### R188 — persisting conditions (SD-213)

On `/3`, each condition attention is derived while its condition holds, keyed as R183 says. Before a counted answer
it is `READY`. After one it is `WAITING`, with a reason that names the answer record, its outcome and the missing
remedy, for example "answered by `h` (`ACKNOWLEDGE`); still waits on an eligible judge for `o`". It is never closed
for good, and it is never re-prompted. When the condition ends, the attention is no longer derived. A return is a new
occurrence.

- **No eligible judge.** The underlying obligation's `WAITING ('no eligible judge',)` and its veto are unchanged.
  The remedy is an eligible route under Manual §5.10, or legitimately changed or withdrawn work.
- **Unowned offer.** The "awaits L8m" text is not derived on `/3`. The answer is to the attention only: it never
  assigns an owner, makes an `ABSORB` stand or lifts an adverse disposition. The remedy is the standing pair ending
  through its existing routes. R161/R166's challenge-route discrepancy stays at L10.
- **F-e.** Derive `HUMAN_ATTENTION({intake: s}, {reason: "F-e", onset})`. On `/3`, `FE_WAIT`'s text names that
  attention instead of "waits on L8m". The step stays `WAITING`, because the F-e impossibility remains. This restores
  S-3's `waits: HUMAN_ATTENTION` assertion. No classification or disposition form is invented. Ordinary realignment
  or the end of the intake object ends the instance. C39's admission-entry intake is separate.
- **Spent budget.** Derive the attention with `reason: "budget"` while R145's count is at least the budget in force.
  On `/3`, `BUDGET_WAIT`'s text names that attention instead of "waits on L8m". An answer never resets the count or
  grants another task. A standing classification or disposition discharges the step first, and then no attention is
  derived. A legitimate rise in the policy budget makes the step `READY` under R145's unchanged count, so the
  condition ends.

#### R189 — report resolution and blocking resumption (SD-212, SD-218)

**Separate records.** An HD answers only its attention. A `COORDINATION_DECISION` answers only `COORDINATE`, and an
`ADJUDICATION` answers only `ADJUDICATE`. No reader treats one as another's resolving record. The baseline already
behaves this way, and R192's negative tests keep it so.

**The resumption predicate.** One derivation query owns it. A **blocking report** of task `t` is a report or
challenge record whose binding names `t` and whose `fields.blocking` is true, or an acting `CHALLENGE` whose binding
names `t` and whose `fields.serious` is true, whatever its `blocking` flag (Manual §15.1: a Serious Challenge always blocks;
SD-219, revision 5). For each such record `r`, the query
composes two existing routing owners, never a kind list:
- `Reports.obligations`, for the obligations keyed `{report: r}`: its attention, and its `COORDINATE` when it is
  routed one. That covers a `BLOCKER`, an `AMENDMENT_REQUEST`, a `MATERIAL` or `CRITICAL` report bearing on a plan
  (which includes every plan-bound `HUMAN_QUESTION`), and a routine finding naming an open item's unit;
- `Workflow`'s challenge obligations, for a challenge's `ADJUDICATE` keyed `{record: r}`. That owner is part of the
  base obligations, not of `Reports.obligations`.

It also includes the escalation attention of every `ESCALATE` naming `r`. An escalated report waits for the human
response the escalation owes; this is a D4 choice. The alternative was to treat the `ESCALATE` alone as the
decision, but that would resume a task while the human it escalated to has not answered.

The query gives which of those obligations are still derived and unresolved in force. A task may resume only when
none is, across every blocking report of the task. A report whose obligations are no longer derived (a non-floor
report withdrawn by its raiser, for example) requires nothing more.

**Its consumer.** The real owner of resumption is the Dispatcher (Manual §15.3). Its journal's `resume` refuses while
the query names an unresolved decision. A resumed task is a new attempt in Manual §10.3's sense, an execution of the
same task, which is consistent with the journal resuming the same task identity.

**Suspension (SD-218).** No production path calls `Journal.suspend` or `Journal.resume`. So the Manual §15.3 row
"any blocking report suspends the raising task" is not realized today, and the resume gate has nothing to act on.
Suspension is Dispatcher runtime work outside SD-188's nine attentions.

Under SD-218, L8m builds the predicate and the resume gate, tested with a directly journaled suspension, and claims
no more. Three things go to L9's Dispatcher real-owner work, with an L10 disclosure:
- the suspension trigger;
- repeated suspension after an answer's loss;
- the new attempt's execution.

Until then, SD-212's resumption clause is not reported as realized end to end.

#### R190 — the inspector (S-22) and merged entries (SD-215, SD-217)

**Each nine-kind entry on `/3`** in `render`'s `_r3_outcomes`, `_attention_core` and `consequence`, and in the
decision brief's attention lines, shows:
- the owner's allowed outcomes, each with its effect, and that `ANSWER` requires `fields.content_ref`;
- the counted answer (record, actor, outcome, content digest, and whether the object is retained) and whether it is
  in force, or the conflict (R184);
- for a condition, the missing remedy and the onset;
- the source identity;
- the existing "target changed since raised" and "withdrawn by raiser" annotations;
- display materiality from its new home (R183).

A condition entry stays an R3 inspector entry while it is derived, not a cold digest item. The content is shown only
by reference, through the existing `_inert` projection. `_external_lines`' statement that a `NEWER_EXTERNAL`
attention waits for the human-answer path becomes `/3`-aware. The inspector's ordering and weight, `Briefing.r3`
and `NEVER_PROVISIONAL` keep consuming the kind.

Under `/1` and `/2`, all inspector entry and brief text stays byte-identical, so it never offers an answer that
Admission refuses there. The digest's unfloored-failures list is the one disclosed exception (R191).

**Merged entries (SD-217).** The register accepts C-G5's merged entries:
- members enumerated exactly;
- the intersection of their allowed outcomes, with an empty intersection split;
- no discharge of an unlisted member or a later event;
- one signed request carrying one HD per member, refused atomically (SD-215).

R186 already gives the atomic answer side for every request. But no record kind represents §15.6's principal merge,
and survey C's C-G5 recorded that the target form is closed to one obligation id. So no merged entry can be built
from the authorized forms. The same holds for §15.6's annotation and upgrade, which are separate gaps that SD-215
did not address.

Under SD-217, L8m keeps SD-215's answer side. The merge representation, with the intersection display, moves to a
later design round for §15.6's principal actions, with an L10 disclosure. C-G5 is recorded as partly closed: the
outcomes and effects are shown, but there is no merge.

#### R191 — readers of the open attention set, identity and materiality (S-22's inventory)

The search covered `src/ssds` at the baseline. It looked for:
- `of_kind("HUMAN_ATTENTION")` and `kind == "HUMAN_ATTENTION"`;
- `params.get(...)` with `"materiality"` or `'materiality'` (either quote);
- `_resolved_by_human`, `decision_attentions` and `identities()`;
- the attention target keys.

Each reader it found, and its disposition:

| Reader | What it infers or reads | Disposition |
|---|---|---|
| `Briefing.unfloored_failures` (`briefing.py`) | "no floor event" from no open `disagreement:` attention | **Defect.** Read `Reports._disagreement_events()`, the latched events, on every system. Under `/1` the two readings differ only in states Admission cannot write, because R82 refuses that answer. Fixtures that inject one change, and this is disclosed |
| `render` decision brief's attention lines | what still needs the human on the plan, and `h.params.get('materiality')` | correct as a list. On `/3`, read display materiality (R183) and add the answer state for a `WAITING` condition |
| `render.waits`, the `{waiting}` edge | that the underlying obligation waits on its attention | kept, because R183 keeps the `waiting` target member |
| `render.opened_at` | an entry's latest uninterrupted presence | consistent: a new occurrence opens at its onset |
| `render.consequence`, `_attention_core` | materiality from `params` | read display materiality (R183) |
| `render._external_lines` | that a `NEWER_EXTERNAL` attention awaits the answer path | `/3`-aware text (R190) |
| `render.attention_brief` | the shared core, outcomes and order | follows R190 |
| `render.inspector` | its discharge filter, ordering and weight | unchanged; a condition stays an entry |
| `Legality.request_codes`, `Legality.codes` | the answerable set | the owner (R186) |
| `Reports.identities` | attention ids in the head binding index | the R183 constructor |
| `Workflow.obligations` | removing a `pem.unavailable` duplicate | control family, unchanged |
| `Briefing.r3`, `NEVER_PROVISIONAL` | the kind | unchanged |
| `interface/operations.py` | readiness, for display only | unchanged |
| `dispatcher/checks.py`'s `HUMAN_ATTENTION` | an operator-journal state, a different object | unchanged |

The implementer reruns this search at the build commit, with both quote styles, and records any new reader. A reader
that infers that an event never happened from the event's absence from the open set is a blocker.

#### R192 — owned surface, tests owed and deferred closure

**Owned surface.**
- the new attention module;
- `derivation/{reports,workflow,briefing}.py`;
- `admission/{authorize,legality,checks}.py`;
- `admission/engine.py`, for two call-site changes only: carrying the held-head classification into `authorize`
  (R186), and carrying the `/3` activation into step 1's record checks for R185's `content_ref` rules;
- `ledger/schema.py`;
- `interface/render.py`;
- the Dispatcher's resume gate (SD-218);
- the tests.

Nothing else. In particular, none of the Manual, the catalogue, source distributions, release state, PEM, or the
ledger-entry schema.

**Tests owed.** Answers are admitted through real signed Admission on `/3` fixtures. Derivation-only tests are
marked as such.

| # | What | Includes |
|---|---|---|
| T1 | the table | every kind-by-outcome cell; an admitted cell changes only the attention; each `X` cell is `OBLIGATION_OUTCOME_INVALID` |
| T2 | content | `ANSWER` without `content_ref`, and other outcomes with it, are `SCHEMA_RECORD`; a missing object is `REF_OBJECT`; a secret is `SECRET_DETECTED`; a `redirect` member is `SCHEMA_RECORD`; `content_ref` under `/1` and `/2` is `SCHEMA_RECORD`; a control-family HD with `content_ref` on `/3`; under `/1` and `/2` the refusal is exactly `{SCHEMA_RECORD}` at step 1, and the record reaches no later step |
| T3 | counting | first counts; a second is `OBLIGATION_ANSWERED`, both for a notification that has left the open list and for a waiting condition; author correction admitted and counted; a foreign supersession, or one of a non-counted answer, is `AUTH_SUPERSEDES`; a `supersedes` naming no record is `REF_RECORD`; a correction after a notification leaves the open list; a correction of an ended condition is `OBLIGATION_NOT_DERIVED`; an equal-position tie (derivation-only, injected) with a later answer refused; exact code sets on `/3`: an unknown-target `ACKNOWLEDGE` is exactly `{OBLIGATION_NOT_DERIVED}`, an HD naming a non-attention obligation likewise, a second notification answer exactly `{OBLIGATION_ANSWERED}`, an author correction of an answered notification admitted with no R30 code, an ended condition's correction exactly `{OBLIGATION_NOT_DERIVED}`, an unanswered withdrawn or reclassified notification `{OBLIGATION_NOT_DERIVED}`; a control-family HD keeps R30's codes; on `/3`, a second answer to an answered fence attention, a fence correction and an answer to an answered late attention keep R30's exact code sets; on `/3`, an answer naming an ended PEM attention, and one naming a fence attention ended unanswered by lateness, keep R30's exact code sets |
| T4 | atomicity and duplicates | two same-attention HDs in both record orders give `OBLIGATION_RESULT_DUPLICATE`; one of them failing an earlier step (that step's code, request rejected); identical bytes give `REF_DUPLICATE`; a mixed control and new-kind request failing at schema, authentication, reference and legality in turn admits no HD; never-lost reports salvaged in each; a valid multi-member request admitted |
| T5 | identity | a materiality upgrade or standing-plan change keeps the id and the answer; `/1` and `/2` ids, reasons and inspector text byte-identical to the baseline, as a golden comparison |
| T6 | acting, force and loss | an acting answer declaring an integrated frame counts, paired with a genuinely nonacting frame that does not; a pre-loss answer is withheld and the attention reopens; continuity holding only the superseded original does not revive it; revoked and blocked answers; correction, then the replacement blocked or revoked, reopens with no earlier answer revived; a correction chain; a lost condition answer makes it `READY` with the underlying wait unchanged |
| T7 | escalation routes | each S-20 origin separately: the item route still owes `COORDINATE`; a held chain; no S-1 duplicate on `/3`; report `ESCALATE`; recurrence; refused review; `pem.stale_binding`; late-revert stays `AMEND`-only; L8h's `NEWER_EXTERNAL` answer end to end (a new test) |
| T8 | conditions and onset | no-judge `READY` then `WAITING` with the veto kept, and `MOOT` refused. F-e's restored `waits: HUMAN_ATTENTION` (R147's carried assertion), still `WAITING` after the answer, with the `FE_WAIT` text. Budget: no reset; discharge by classification; a budget rise ends it; the `BUDGET_WAIT` text. The offer triple, never a disposition. For each of the four: onset at a genesis boundary; absent before first appearance; end and return giving a new id with the old answer not counted; cold versus reused history. No recursion: on `/3` no onset-bearing attention is in `base_obligations`, and a long-lived condition computes its onset without re-entering it; on `/3` the head binding index holds no onset-bearing attention |
| T9 | resolution and resumption | HD separate from `ADJUDICATE` and `COORDINATE`; a blocking question not routed a `COORDINATE` resumes after `ANSWER` or `MOOT`; a plan-bound blocking question waits for both its attention and its `COORDINATE`; a `BLOCKER` also needs `COORDINATE`; a challenge needs `ADJUDICATE`; two blocking reports on one task; the Dispatcher refuses to resume; a blocking Serious Challenge whose attention is answered while its `ADJUDICATE` is open keeps the gate closed, then the resolved case opens it; an escalated blocking report keeps the gate closed until the escalation attention is answered |
| T10 | consumers | `unfloored_failures` with an answered floor, on `/3` and on an injected `/1` fixture; the inspector's per-kind outcomes, effects, counted answer and conflict; the decision brief's materiality and answer state; the no-judge waits edge; `_external_lines` on `/3` |
| T11 | control families | PEM latest-counts, fence and late first-counts, `NOT_SETTLED` before the target, SD-204's `REF_BASE`, R81's duplicate code, on `/3` and `/1`, including the answered fence and late cases of T3, and the ended PEM and lateness-ended fence cases |
| T12 | `/1` and `/2` unchanged | R92, R145 and R147's waits and states; the R30/R82 codes |

**Carried assertions and expected fixture changes.**
- `test_gate_lift_l6_coverage`'s and `test_gate_lift_l6d`'s R92 escalation waits stay on `/1`, and gain `/3`
  counterparts.
- `test_gate_lift_l8d`'s F-e and budget waits stay on `/1`, and the attention is restored on `/3`.
- `test_gate_lift_l8f`'s no-judge attention.
- L8n's `/3` fixtures that escalate an S-1 realignment lose the duplicate attention (R187).
- L8l's offer on `/3` and L8h's end-to-end answer are new tests, not carried assertions.

**Mutants.** Each must be killed by a named test:
- the model's readings: `today_gate`, `today_intake`, `any_outcome`, `last_wins`, `record_order`,
  `no_supersession`, `foreign_supersession`, `loss_keeps_answer`, `nonacting_counts`, `materiality_rekeys`,
  `permanent_close`, `repeat_prompt`, `answer_repairs`, `reset_budget`, `reuse_episode`, `all_held`,
  `all_attention`, `human_answers_item`, `advisory_reopens`, `adjudication_closes_all`, `any_answer_resumes`,
  `redirect_admitted` and `contentless_answer`;
- the production mutants:
  - HD-any counting;
  - an `ADMITTED`-only acting rule;
  - a replacement's loss reviving the corrected answer;
  - an onset that ignores the step's existence;
  - `unfloored_failures` read from the open set;
  - a resumption set built from a kind list, or from `Reports.obligations` alone;
  - `authorize`'s R30 branch keyed on the derived set;
  - an onset-bearing attention inside `base_obligations`;
  - `OBLIGATION_NOT_DERIVED` for a second notification answer;
  - the S-1 duplicate attention.

**Regression.** The SSDS and Core suites, the protocol suite, and `run_models.py --seeds` (191 attention cases).

**Deferred, and not claimed by this draft.**
- **F1:** real-ledger qualification, and the interim waits under `/1` (R92, R145, R147) until F1 and L10.
- **L9 (SD-218):** blocking suspension, its repetition after an answer's loss, and new-attempt execution (R189).
- **A later §15.6 design round (SD-217):** the merge representation and its intersection display (R190).
- **L10:** disclosures of both of those; §15.6's annotation and upgrade; R161/R166's challenge-route discrepancy; the non-standing passing foreign
  `ABSORB`.
- **Elsewhere:** revision 7's unaccepted recurrence.discrepancy; C39's round; L9's and L10's other obligations; final
  stakeholder acceptance.

## Questions for the stakeholder (answered: item 133, SD-217 and SD-218, both as recommended)

| Question | Recommended answer | Alternative and its consequence |
|---|---|---|
| **C49: C-G5's merged entries.** There is no record for a principal's merge, so a merged entry cannot be built from the authorized forms. | Keep SD-215's answer side in L8m: one HD per attention, atomic refusal, which already holds. Move the merge record and its intersection display to a later design round for §15.6's principal actions (merge, annotation, upgrade), with an L10 disclosure. C-G5 is partly closed. | Design a merge record in L8m: a new closed record kind, needing a Stage S batch and acceptance before L8m's build |
| **C50: blocking suspension.** Nothing in production suspends a task on a blocking report, so SD-212's resumption rule has nothing to act on. | L8m builds the resumption predicate and the Dispatcher's resume gate, tested with a journaled suspension. Suspension itself, its repetition after an answer's loss, and new-attempt execution go to L9's Dispatcher real-owner work, with an L10 disclosure. | Build suspension in L8m: new Dispatcher runtime behaviour, a larger build, and a detailing of its own |

## Revision 1: repairs after both families' checks of `75a9129b`

The Codex Astra check returned NO-PASS on B1–B6, and the same-family check returned NO-PASS on B1–B4. Neither
raised a SERIOUS CHALLENGE. Both checks are recorded in `qualification/ssds80/`. What changed:
- **R184, acting (Codex B1).** The `ADMITTED`-only frame restriction is removed; acting is Manual §5.2's.
- **R184, correction (Codex B2).** An authorized supersession holds whatever happens to its replacement later.
  Chains, ties and loss are specified (same-family N4).
- **R189, the resumption set (Codex B3, same-family B3).** It is read from the routing owner, and the false
  "new attempt" tension is withdrawn. Suspension was put to the stakeholder as C50 (SD-218).
- **R183, onset (Codex B4, same-family N1 and N3).** The step's existence is required, the condition is read from
  non-attention facts, the cost claim is corrected, and the F-e run identity is stated.
- **R190, merged entries (Codex B5).** C-G5's merge was put to the stakeholder as C49 (SD-217) instead of being
  deferred unilaterally.
- **R186, atomicity and codes (Codex B6, same-family B1 and B2, N9 and N13).**
  - The existing whole-request rejection is recognized, so there is no batch mechanism and no sibling codes.
  - The earlier steps' codes stand.
  - A second answer to an answered notification is `OBLIGATION_ANSWERED`.
  - An unknown target is `OBLIGATION_NOT_DERIVED`.
  - The checks run in `Legality` at the held head.
  - Duplicates are R81's request-level code.
- **R191, readers (same-family B4, Codex notes).** The decision brief's materiality, `_external_lines`,
  `attention_brief` and `operations.py` are added, and the search covers both quote styles.
- **Smaller corrections.**
  - `referenced_objects` must be extended (same-family N2).
  - `BUDGET_WAIT`'s text (N5).
  - Inspector changes are limited to `/3` (N6).
  - The every-system exceptions are stated (N7).
  - The carried assertions are corrected (N8).
  - The content shape is flagged as a D4 choice (N11).
  - Every model reading is named as a mutant (N12).
- **R192's tests.** Extended to the boundary inputs both checks asked for.

## Revision 2: repairs after both families' rechecks of `68ba14ed`

The Codex Astra recheck returned NO-PASS on B1, B2 and N1, and the same-family recheck NO-PASS on B1 and B2, with
notes N1–N8. Neither raised a SERIOUS CHALLENGE, and both found item 133 and SD-217/SD-218 faithful. What changed:
- **R186's dispatch (Codex B2, same-family B1).** Every `/3` HD is classified once at the held head. Only a
  control-family attention takes `authorize`'s R30 branch; every other target gets only the table's codes. So an
  author's correction of an answered notification is admissible, an unknown target is exactly
  `OBLIGATION_NOT_DERIVED`, and no code is added twice. T3 now asserts exact code sets.
- **R183's recursion (same-family B2).** Onset-bearing attentions are derived outside `base_obligations`, and the
  unowned-offer attention moves out of `_disagreement_obligations` on `/3`.
- **R189's resumption set (Codex B1, same-family N4).** It composes `Reports.obligations` with `Workflow`'s
  challenge obligations, because a challenge's `ADJUDICATE` is not in `Reports.obligations`. It defines "blocking
  report", and it includes the escalation attention, flagged as a D4 choice.
- **R186's atomicity premise (Codex N1, same-family N1).** It is restated from the two real classifications: no
  refused-alone HD, and no never-lost HD.
- **Notes.**
  - The code for an unanswered notification that left the derived set (same-family N2).
  - R190's digest exception (N3).
  - F-e's run identity flagged as a D4 choice (N5).
  - The options' descriptions added to item 133 (N6).
  - Re-suspension restored to plan revision 168's L9 list, through revision 169 (N7).
  - The revision label (N8).

## Revision 3: repairs after both families' second rechecks of `de98692e`

The Codex Astra recheck returned NO-PASS on B1, with N1, and the same-family recheck NO-PASS on B1, with notes N1–N3.
Neither raised a SERIOUS CHALLENGE. Both confirmed that the held-head dispatch, the layering outside
`base_obligations` and the composed resumption set are viable. What changed:
- **The call path (Codex B1).** `admission/engine.py` joins R192's owned surface, only to carry the held-head
  classification into `authorize`, kept across the refusal rounds and the final one-request round.
- **Control-family membership (same-family B1).** It comes from each family's owner, whether the attention is
  derived, answered or ended, so an answered fence or late attention keeps R30's codes on `/3`. T3 and T11 add
  exact-code cases for it.
- **The ended-condition refusal (Codex N1).** It is labelled as the D4 reading of S-22's replacement exception.
- **No recursion through the binding index (same-family N1).**
- **The onset cost sentence (N2).**
- **The generic per-record checks that still run (N3).**

## Revision 4: repairs after the third rechecks of `958065ea`

The Codex Astra recheck **passed** `de98692e..958065ea`, with no SERIOUS CHALLENGE and no new finding. The
same-family recheck returned NO-PASS on one blocker, B1, which predates that interval, with notes N1–N4. It confirmed
that the call path and the control-family membership are sound. What changed:
- **R185's step-1 placement (same-family B1).** The `content_ref` refusals are step-1 schema refusals in
  `admission/engine.py`, with the `/3` activation supplied to step 1's record checks, so `/1` and `/2` stay exactly
  `{SCHEMA_RECORD}`. R192's `engine.py` entry now names both call-site changes; revision 3's "only" clause had
  excluded this one.
- **N1.** The PEM enumeration is realized over every admitted result, with its cost stated, and T3 and T11 gain the
  ended PEM and lateness-ended fence cases.
- **N2.** The ended-condition reading gives its alternative.
- **N3.** The salvage caller is named, and `authorize` given no classification keeps today's behaviour.
- **N4.** `_floor_events` keeps the control-family constructor for `LATE_PUBLICATION`.

## Revision 5: SD-219 applied after the build's GPT-family review

Codex Astra's review of the build at `1b2ee224` raised SERIOUS CHALLENGE SC1: R189 read a blocking report from
`fields.blocking` alone, so a `serious: true, blocking: false` challenge, which the schema admits, let a suspended
task resume while its `ADJUDICATE` and attention were open, against Manual §15.1. The stakeholder decided SD-219
(record item 134): R189 now also counts every acting serious challenge bound to the task. R192 gains, for T9, a
signed test of that counterexample (a `serious: true, blocking: false` challenge keeps the journal from resuming while
its `ADJUDICATE` or attention is open), and the production mutant "the resumption set ignores a non-blocking serious
challenge". Every-system behaviour is unchanged; the schema's acceptance of that flag combination and `State.status1`'s reading of `blocking` alone are
pre-existing divergences from §15.1, disclosed at L10.

## Revision 6: SD-220 applied after the build's GPT-family recheck

Codex Astra's recheck of the build at `bdb4d064` kept B1 open on R192's signed T1 cells. Nine kinds now have them.
The stakeholder decided SD-220 (record item 135): for the integrity floor, which an `INTEGRITY_HALT` makes unreachable
through signed Admission, and the disagreement floor, until a signed fixture builds a §6.8 counting D1/D2 failure
through the step-9 machinery, T1's cells are tested through the real step-3 and step-7 owners on hand-built chains,
with every allowed outcome's effect. The disagreement floor's signed cells are disclosed at L10 as owed.

## Evidence state, memory and scientific checks

**Basis.** The readings rest on these sources:
- reading the baseline's production owners;
- both families' checks and their probes;
- the bound batch 8 text;
- SD-210 to SD-216;
- the design models.

The checks' probes confirmed four baseline facts:
- the acting integrated-frame HD;
- supersession after a blocked replacement;
- the plan-bound blocking question's `COORDINATE`;
- the F-e step's absence at position 0.

They also ran a signed `/3` Admission refusal with `REF_RECORD`. These observations are of the baseline only. No
orchestrator code or test was changed for this draft, and no live ledger was touched. The design models' `settled`
branch is the decided semantics, but model agreement does not qualify a production owner (DS-001).

**Project memory.** The round's PEM basis still applies unchanged: accepted state `af02a1ac`, and HAS DS-001
applicable as a caution. No PEM is modified.

**Scientific checks.**
- Findings: two material inspectability findings, decided as SD-217 and SD-218. There is no scientific finding.
- Realized results: none were produced or reviewed by this draft, and no gate evidence was prepared.
- Variants: none were selected.
- Retention: the realized record is unchanged in kind. It is the HD record, its content object and its force, kept
  through the existing ledger and inspector (§16.8). Its reader is the deciding human or reviewer, asking what was
  answered, what still waits and why. No new storage or export surface is proposed.

**Stop conditions.**
- R181's non-fixture `/3` ledger.
- R183's onset cost.
- Any build finding that a decision cannot be realized as decided: stop and route it to its owner, rather than
  patching around it.
- A reader that infers an event's absence from the open set (R191).
