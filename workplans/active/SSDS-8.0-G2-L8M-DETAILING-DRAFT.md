# L8m human answers to attention

Proposed detailing under SSDP 7.2.1, for independent checking. Claude (Anthropic family) drafted it. Baseline
`c90581eb4285b51076925fbe982afc9b3e7115c3`; gate-lift plan revision 165 §4.10, row L8m (C-G1 to C-G7, A-G15).

**Authority.** The cycle's decisions are already made; this draft only realizes them.
- SD-188 (C37) routes R30's widening to the nine attentions a human cannot answer today.
- SD-210 to SD-216 (stakeholder item 132) decide the semantics, applied as G2 workplan revision 8's rows. Those
  rows bind on blob `85cde2b6` at `33c646f1` and are bound in
  [round batch 8](../../qualification/ssds80/GATE-LIFT-STAGE-S-ROUND-SSDS-8.0.md#batch-8-r30s-widening-s-18-to-s-23-proposed-2026-11-15).
- The owners are Manual §§3.4, 5.2, 5.10 (f)/(h)(4), 10.3, 15.2–15.6 and 16.8 (blob `38f75696`), and catalogue
  §§3.4, 15.2–15.6 and 16.8, including R8 (blob `90bf3eae`), read through the register.
- The [shared activation](SSDS-8.0-G2-L8K-L8N-SHARED-ACTIVATION.md) (SD-202) owns `ssds-rules/3`.

R181–R192 below are the cycle readings. They choose only how the build realizes the decisions. Where a reading
makes a choice the decisions leave open, it says so and gives the alternative.

**What does not change.**
- R92, R145, R147 and F1 stay in force on `ssds-rules/1` and `/2`, which includes the real shadow ledger.
- The PEM, fence and late-publication rules (R30, R81–R84, SD-204) are unchanged on every system.
- No Manual, catalogue, release-state or PEM text changes.
- `REDIRECT` stays refused (SD-214).

## Readings

#### R181 — activation: exactly `ssds-rules/3`, one predicate

The widened semantics apply when the evaluated state's ruleset system is exactly `ssds-rules/3`, and only then.
One predicate, owned by R182's attention owner, decides this. Derivation, Admission and the inspector all read
it, so a derived attention's readiness and its answer's admissibility can never disagree. Under `/1` and `/2`, every
derived obligation id, readiness reason, suppression and refusal code stays byte for byte as at the baseline.

Why `/3` and not a new system: `/3` starts only at a signed fixture genesis, and no `RULESET_ADOPTION` enters or
leaves it, so no ledger outside test fixtures carries it. SD-216 accepts an identity change "for opt-in fixtures
only", with affected fixtures rebuilt. A `/4` would repeat the decoder, history-fold and transition machinery
without protecting any ledger. The L8k, L8l and L8n receipts stay true of the candidates they bind. L8m's build
reruns their `/3` tests, and the only expected changes are the carried assertions R192 lists.

Why no Admission flag, unlike L8l's `fixture_offers`: a flag would let a `/3` composition derive `READY` attentions
that its Admission refuses. That is the ready-but-unanswerable defect §6 lists. F1's boundary (the real ledger's `/1`
system and the composition root's entry policy) is unchanged and is the boundary that matters.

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
| `{report}`, any other report kind (including a Serious Challenge's attention) | report notification |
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
closed.

#### R183 — identity (SD-216)

On `/3`, the identity of each new attention is built by one constructor, which `Reports.identities` also uses.
- **Notifications** (report, escalation, and the four floor kinds) are keyed on their typed target with empty
  `params`. Display materiality and the routing plan are excluded from the id. The derived obligation still carries
  the materiality as display data, outside its id. How it carries it (a field or a side table) is the
  implementer's choice, but there is exactly one owner. The floor keys keep their current event components.
- **Conditions** keep the target members that existing readers use: `{waiting: o}` and `{offer, adverse,
  vetoes}`. F-e and spent-budget conditions use the new target `{intake: s}`, where `s` is the investigator step's
  obligation id; that id already names the intake object, so it names the run. `params` add `reason` (for intake)
  and `onset`.
- **Onset** is the least position `k` such that the condition holds at every position from `k` to the evaluated
  one. It is a pure historical derivation: no counter, no latch and no operator state. Per kind, the condition is:
  - no eligible judge: `o` is derived and its readiness waits on "no eligible judge";
  - F-e: the step is undischarged and no absorption began its delta's run;
  - spent budget: the step is undischarged and R145's count is at least the budget in force;
  - unowned offer: the triple is derived.

  A condition that ends and later returns has a new onset, so it is a new attention.

Under `/1` and `/2`, and for the control families everywhere, identities are unchanged.

**Cost.** One onset scan is bounded by the condition's uninterrupted duration and reuses the existing `at(k)`
derivations through a per-history cache. Admission computes onsets only for the attentions its records name.
**Stop:** if onset cannot be computed exactly within that cost class, report it rather than approximate.

#### R184 — counting, author correction and loss (SD-210)

**Candidates.** For attention `A`, a candidate answer is a `HUMAN_DECISION` that:
- has target `{obligation: A.id}`;
- has actor class `HUMAN` and acts in the evaluated state, at frame `ADMITTED`;
- is in force (`Reports._in_force`), except that supersession counts only as defined below;
- has an outcome `A`'s kind allows;
- has admissible fields (R185).

**The counted answer** is the candidate at the earliest position. Admission never admits two at one position, but a
fixture can inject them. If two candidates share the earliest position, neither counts, and the inspector shows the
conflict. Record-id order never chooses a human decision.

**Author correction.** The counted answer stops counting when a candidate HD supersedes it. That HD's `supersedes`
must be exactly the counted answer's id, its actor must be the same, and its target must be the same. Derivation
ignores any other supersession for counting, and Admission refuses it (R186). The replacement then counts while it
is in force.

**Loss.** An answer before an admitted `LEDGER_LOSS`, with no continuity attestation, is not in force. So are a
`REVOKED` or `BLOCKED` answer and a nonacting one. When the counted answer loses force:
- a notification reopens `READY`;
- a condition attention becomes `READY` for a fresh answer, while the underlying wait stays as it was.

Matching bytes never revive an old answer, since answers are identified by record id. Work already done is not
undone; its own owners re-evaluate it.

PEM's latest-counts rule (R30) and the fence and late first-counts rule (R81) are unchanged.

#### R185 — the closed form and its content (SD-211, SD-214)

**Schema.** `HUMAN_DECISION` gains one closed optional member, `fields.content_ref: {digest}`, with the same
digest checker the existing `content_ref` shape uses. There is no `redirect` member: one is an unknown member,
refused `SCHEMA_RECORD`.

**Admission.**
- Under `/1` and `/2`, an HD carrying `content_ref` is refused `SCHEMA_RECORD`, as any extra member is today.
- Under `/3`, `ANSWER` requires `content_ref`, and every other outcome, on any HD including the control families,
  must omit it. Either violation is `SCHEMA_RECORD`.

**The content object.** The digest names a `LEDGER`-store object, and `referenced_objects` reads it, so a missing
object is `REF_OBJECT`. An object supplied with the request already passes the existing canonical-JSON, digest and
secret checks (`SCHEMA_OBJECT`, `SECRET_DETECTED`). Its shape is any canonical JSON value. Its prose is the human's
inert answer: the mechanism checks only that it is present, and its adequacy is the human's to answer for and open
to challenge.

**L1c closed-object audit.** The member has two consumers:
- R184's admissibility, which reads only its presence;
- R190's inspector, which shows the digest and whether the object is retained, and never executes or
  interprets it.

The member is refused until both consumers are in the same build commit. This is R160's staging pattern.

#### R186 — Admission's gate and refusal codes

On `/3`, an HD naming one of the nine kinds is checked by the owner's table. The codes below are existing tokens;
no new token is introduced. `NOT_SETTLED` is still checked before the target (R84).

| Condition | Code |
|---|---|
| nonhuman actor, or a task-bound record | `AUTH_ACTOR` (existing) |
| target not a derived nine-kind attention (see below) | `OBLIGATION_NOT_DERIVED` |
| outcome the table refuses: `ACCEPT`, `REJECT` and `REDIRECT` always; `ACKNOWLEDGE` on a question; `MOOT` on a condition | `OBLIGATION_OUTCOME_INVALID` |
| `content_ref` absent on `ANSWER` or present otherwise | `SCHEMA_RECORD` |
| content object neither stored nor supplied | `REF_OBJECT` |
| a counted answer exists and this record does not supersede it | `OBLIGATION_ANSWERED` |
| `supersedes` other than exactly the counted answer, by its own author, on the same attention | `AUTH_SUPERSEDES` |
| two HDs in one request name the same attention | `OBLIGATION_RESULT_DUPLICATE` on each, in every record order |

**What counts as derived.** The target must be derived at the evaluated state. There is one exception: an author's
correction of a counted notification answer, whose attention has left the open list, resolves by the owner's
historical enumeration of answered notifications. This is how `pem_attentions` already reads answered memory
attentions. A condition that has ended has no attention, so a correction to it is `OBLIGATION_NOT_DERIVED`.

**The batch (SD-210, SD-215).** On `/3`, when any HD in a request is refused, every HD in that request is refused.
This includes PEM, fence and late HDs, because both decisions say "the request's human decisions". A sibling refused
this way carries the union of the refused members' codes, and the refusal log names the member that caused it. The
request's other records, and the never-lost salvage of reports, are unaffected. R81's request-level refusal of a
duplicate fence or late answer is unchanged.

**Unchanged.**
- SD-204's `REF_BASE` on human recovery events.
- The F1 composition's refusals.
- Under `/1` and `/2`, `authorize`'s R30 branch (`SCHEMA_UNSUPPORTED` for an outcome other than `ACCEPT` or
  `REJECT`, and `AUTH_SUPERSEDES` for any `supersedes`) and `Legality`'s R30/R82 target gate, exactly.

Today `authorize` reads only the outcome. It must now consult the owner for system and family before applying
either branch.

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
escalation attention, because R142's human-held continuation already carries it (PC-2). Under `/1` and `/2`, the
duplicate attention remains, and is disclosed at L10.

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
- **F-e.** Derive `HUMAN_ATTENTION({intake: s}, {reason: "F-e", onset})`. The step's wait text on `/3` names that
  attention instead of "waits on L8m". The step stays `WAITING`, because the F-e impossibility remains. This restores
  S-3's `waits: HUMAN_ATTENTION` assertion. No classification or disposition form is invented. Ordinary realignment
  or the end of the intake object ends the instance. C39's admission-entry intake is separate.
- **Spent budget.** Derive the attention with `reason: "budget"` while R145's count is at least the budget in force.
  An answer never resets the count or grants another task. A standing classification or disposition discharges the
  step first, and then no attention is derived. A legitimate rise in the policy budget makes the step `READY` under
  R145's unchanged count, so the condition ends.

#### R189 — report resolution and blocking resumption (SD-212)

**Separate records.** An HD answers only its attention. A `COORDINATION_DECISION` answers only `COORDINATE`, and an
`ADJUDICATION` answers only `ADJUDICATE`. No reader treats one as another's resolving record. The baseline already
behaves this way, and R192's negative tests keep it so.

**The resumption predicate.** One derivation query owns it: for task `t`, the decisions required by every open
blocking report that `t` raised, and which of them are not yet resolved in force. The decisions are:
- the report's attention, for a question or a material report;
- `COORDINATE`, for a `BLOCKER` or `AMENDMENT_REQUEST`;
- `ADJUDICATE`, for a challenge, plus the attention for a Serious one.

A task may resume only when that set is empty, and that includes every other blocking report of the same task.

**Its consumer.** The real owner of resumption is the Dispatcher (Manual §15.3). Its journal's `resume` refuses while
the query names an unresolved decision.

**Finding, carried to L9 and L10.** No production path calls `Journal.suspend`, so Manual §15.3's row "any blocking
report suspends the raising task" is not realized today. Building suspension triggers is outside SD-188's
nine-attention scope, and L8m does not invent them. The predicate and the resume gate are built and tested with a
directly journaled suspension. Two things are carried to L9's Dispatcher owner:
- the missing suspension trigger;
- a recorded tension: the journal says a resumed task "continues by its identity", while Manual §15.3 says it
  resumes "as a new attempt".

#### R190 — the inspector (S-22) and merged entries (SD-215)

**Each nine-kind entry** in `render`'s `_r3_outcomes`, `_attention_core` and `consequence` shows:
- the owner's allowed outcomes, each with its effect, and that `ANSWER` requires `fields.content_ref`;
- the counted answer (record, actor, outcome, content digest, and whether the object is retained) and whether it is
  in force;
- for a condition, the missing remedy and the onset;
- the source identity;
- the existing "target changed since raised" and "withdrawn by raiser" annotations;
- display materiality from its new home (R183).

A condition entry stays an R3 inspector entry while it is derived, not a cold digest item. The content is shown only
by reference, through the existing `_inert` projection.

**Merged entries: a finding, carried to L10.** No record kind represents §15.6's principal merge, annotation or
upgrade. `MATERIALITY_RECLASSIFICATION` is the only §15.6 action built. So no merged entry can be built, and the
inspector names none. SD-215's answer side, one signed request carrying one HD per member with atomic refusal, is
realized for every request by R186. The intersection-of-outcomes display waits for a merge representation. That
surface is disclosed at L10 beside C-G7.

#### R191 — readers of the open attention set (S-22's inventory)

The search covered `src/ssds` at the baseline. It looked for:
- `of_kind("HUMAN_ATTENTION")` and `kind == "HUMAN_ATTENTION"`;
- `params.get("materiality")`;
- `_resolved_by_human`, `decision_attentions` and `identities()`;
- the attention target keys.

Each reader it found, and its disposition:

| Reader | What it infers from the open set | Disposition |
|---|---|---|
| `Briefing.unfloored_failures` | "no floor event" from no open `disagreement:` attention | **Defect.** Read `Reports._disagreement_events()`, the latched events, on every system. Under `/1` the two readings differ only in states Admission cannot write, because R82 refuses that answer. Fixtures that inject one change, and this is disclosed |
| `render` decision brief, its "attention" lines | what still needs the human on the plan | correct; on `/3`, add the answer state for a `WAITING` condition |
| `render.waits`, the `{waiting}` edge | that the underlying obligation waits on its attention | kept, because R183 keeps the `waiting` target member |
| `render.opened_at` | an entry's latest uninterrupted presence | consistent: a new occurrence opens at its onset |
| `render.consequence`, `_attention_core` | materiality from `params` | read the display materiality (R183) |
| `render.inspector` | its discharge filter | unchanged; a condition stays an entry |
| `Legality.request_codes`, `Legality.codes` | the answerable set | the owner (R186) |
| `Reports.identities` | attention ids in the head binding index | the R183 constructor |
| `Workflow.obligations` | removing a `pem.unavailable` duplicate | control family, unchanged |
| `Briefing.r3` | the kind | unchanged |
| `dispatcher/checks.py`'s `HUMAN_ATTENTION` | an operator-journal state, a different object | unchanged |

The implementer reruns this search at the build commit and records any new reader. A reader that infers that an
event never happened from the event's absence from the open set is a blocker.

#### R192 — owned surface, tests owed and deferred closure

**Owned surface.**
- the new attention module;
- `derivation/{reports,workflow,briefing}.py`;
- `admission/{authorize,legality,checks}.py`, and `engine.py` if the batch pass lives there;
- `ledger/schema.py`;
- `interface/render.py`;
- the Dispatcher's resume gate;
- the tests.

Nothing else. In particular, none of the Manual, the catalogue, source distributions, release state or PEM.

**Tests owed.** Answers are admitted through real signed Admission on `/3` fixtures. Derivation-only tests are
marked as such.

| # | What | Includes |
|---|---|---|
| T1 | the table | every kind-by-outcome cell; an admitted cell changes only the attention; each `X` cell is `OBLIGATION_OUTCOME_INVALID` |
| T2 | content | R185's `SCHEMA_RECORD`, `REF_OBJECT` and `SECRET_DETECTED` cases; `content_ref` under `/1` |
| T3 | counting | first counts; a second is `OBLIGATION_ANSWERED`, for a notification and a waiting condition; author correction admitted and counted; a foreign or non-counted supersession is `AUTH_SUPERSEDES`; correction after a notification leaves the open list; correction of an ended condition is `OBLIGATION_NOT_DERIVED` |
| T4 | the batch | duplicates in both record orders; one invalid member refuses a valid fence answer in the same request; never-lost salvage intact; a valid multi-member batch admitted |
| T5 | identity | a materiality upgrade or standing-plan change keeps the id and the answer; a condition's end and return give a new id with the old answer not counted; `/1` ids and reasons byte-identical to the baseline, as a golden comparison |
| T6 | loss and force | a pre-loss answer is withheld and the attention reopens; revoked, blocked and nonacting answers; a lost condition answer makes it `READY` with the underlying wait unchanged |
| T7 | escalation routes | the item route still owes `COORDINATE`; no S-1 duplicate on `/3`; report `ESCALATE`; late-revert stays `AMEND`-only; L8h's carried `NEWER_EXTERNAL` answer scenario end to end |
| T8 | conditions | no-judge `READY` then `WAITING` with the veto kept, and `MOOT` refused; F-e's restored `waits: HUMAN_ATTENTION` (R147's carried assertion), still `WAITING` after the answer; budget: no reset, discharge by classification, a budget rise ends it; the offer triple, never a disposition |
| T9 | resolution and resumption | HD versus `ADJUDICATE` and `COORDINATE` separation; a blocking question resumes after `ANSWER` or `MOOT`; a `BLOCKER` also needs `COORDINATE`; two blocking reports on one task; the Dispatcher refuses to resume |
| T10 | consumers | `unfloored_failures` with an answered floor; the inspector's per-kind outcomes, effects and counted answer; the decision brief; the no-judge waits edge |
| T11 | control families | PEM latest-counts, fence and late first-counts, `NOT_SETTLED` before the target, SD-204's `REF_BASE`, on `/3` and `/1` |
| T12 | `/1` and `/2` unchanged | R92, R145 and R147's waits and states; R30/R82 codes |

**Carried assertions migrated.**
- `test_gate_lift_l6_coverage`'s R92 escalation wait: keep it on `/1` and add the `/3` counterpart.
- `test_gate_lift_l8d`'s F-e and budget waits: keep them on `/1` and restore the attention on `/3`.
- `test_gate_lift_l8f`'s no-judge attention.
- L8l's offer "awaits L8m" wait on `/3`.
- L8h's end-to-end attention answer.

**Mutants.** Each must be killed by a named test: HD-any counting, `any_outcome`, `last_wins`, `record_order`,
`foreign_supersession`, `materiality_rekeys`, `permanent_close`, `repeat_prompt`, `reset_budget`, `reuse_episode`,
`unfloored_failures` read from the open set, the S-1 duplicate attention, and a member-only batch refusal.

**Regression.** The SSDS and Core suites, the protocol suite, and `run_models.py --seeds` (191 attention cases).

**Deferred, and not claimed by this draft.**
- **F1:** real-ledger qualification, and the interim waits under `/1` (R92, R145, R147) until F1 and L10.
- **L10:** the §15.6 merge, annotation and upgrade representation (R190); R161/R166's challenge-route discrepancy; the
  non-standing passing foreign `ABSORB`.
- **L9:** the unwired Dispatcher suspension and the resume tension (R189).
- **Elsewhere:** revision 7's unaccepted recurrence.discrepancy; C39's round; L9's and L10's other obligations; final
  stakeholder acceptance.

## Evidence state, memory and scientific checks

**Basis.** The readings rest on four sources:
- reading the baseline's production owners (the `admission`, `derivation`, `interface`, `ledger` and `dispatcher`
  modules named above);
- the bound batch 8 text;
- SD-210 to SD-216;
- the design models.

No orchestrator code or test was changed or run for this draft, and no live ledger was touched. The design models'
`settled` branch is the decided semantics, but model agreement does not qualify a production owner (DS-001).

**Project memory.** The round's PEM basis still applies unchanged: accepted state `af02a1ac`, and HAS DS-001
applicable as a caution. No PEM is modified.

**Scientific checks.**
- Findings: the draft makes two material inspectability findings and carries both: R189's unwired suspension and
  R190's unbuilt merge surface. It has no scientific finding.
- Realized results: none were produced, run or reviewed, and no gate evidence was prepared.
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
