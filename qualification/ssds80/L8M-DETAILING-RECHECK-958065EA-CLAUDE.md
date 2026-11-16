*Copied from the same-family (Claude subagent) report in the session scratchpad, below this line, with only trailing whitespace removed. Claude repaired B1 and N1-N4 in the draft's revision 4.*

# L8m detailing recheck: `958065ea` (Claude, same family)

Subject: `git diff de98692e..958065ea` in the clone `scratchpad/l8m-detail` (branch `claude/l8m-detailing`). That
covers draft revision 3 (`workplans/active/SSDS-8.0-G2-L8M-DETAILING-DRAFT.md`), gate-lift plan revision 170, and the
two copied recheck reports of `de98692e`. Governing SSDP 7.2.1.

This is an independent same-family check of a repair another Claude context wrote. It was read-only. The only file
written is this report. `orchestrator/`, `source/`, `PROTOCOL-RELEASE-STATE.yaml` and `PROJECT-ENGINEERING-MEMORY.md`
are unchanged across the interval (`git diff --stat` is empty), so every code locator is the baseline's
(`c90581eb`). Draft line numbers are at `958065ea`.

## SERIOUS CHALLENGE

None. Nothing I read shows SD-210 to SD-218, batch 8's S-19 to S-22, or the Manual owners to be false,
contradictory or unrealizable. The blocker below is in the detailing and goes back to it.

## Verdict: NO-PASS (B1)

All four findings are closed: Codex B1 and N1, same-family B1, and same-family N1 to N3. The control-family
membership repair is correct against the code. The late attention id is the floor attention's id.

However, the repair of Codex B1 makes a new exhaustive scope claim: `admission/engine.py`, "only to carry the
held-head classification into `authorize`". That claim excludes a second engine call-site change that R185 already
needs. It is the same defect class as Codex B1. The R185 requirement predates this interval, and none of the earlier
checks raised it. Revision 3's new "only" restates the exclusion and makes it explicit, so Codex B1's class is not
closed. The repair is one clause.

## Blocker

**B1. R185 needs a ruleset-conditional step-1 refusal that only `admission/engine.py` can feed. R192 now limits
`engine.py` to carrying the R186 classification into `authorize`.**

Location: draft `:218-221` (R185 Admission) and `:285-292` (R186 "Earlier steps refuse first … schema
(`SCHEMA_RECORD`)"), against `:488` and `:494` (R192's "only to carry …" and "Nothing else"). The earliest owner is
the L8m detailing: R192's owned surface, read with R185's placement.

R185 requires three things:
- an HD carrying `fields.content_ref` is refused `SCHEMA_RECORD` under `/1` and `/2`, "the same code an extra member
  gets today";
- on `/3`, `ANSWER` without `content_ref`, and any other outcome with it, are `SCHEMA_RECORD`;
- `/1` and `/2` refusal codes stay byte for byte (`:30-32`; T2 `:503`).

Today that code comes from step 1 alone:
- `ledger/schema.py:715-716` reports an HD's unknown kind field.
- `admission/checks.py:301-311` (`record_problems`) maps it to `SCHEMA_RECORD`.
- `admission/engine.py:1166-1175` stops further checks when `own` is non-empty. The baseline set is exactly
  `{SCHEMA_RECORD}`.

Once the schema accepts the member statically (R185, SD-211), the refusal must come back, and it depends on the
ruleset. No step-1 or step-2 hook in the owned files can see the ruleset:
- **Step 1.** `record_problems(record, record_violations)`, `realization_shape`, `custody_problems`, `reading_shape`,
  `unread_target(record, offers=…)` and `guarded_member(record, offers=…)` (`engine.py:1167-1175`) receive only the
  record. `offers` is the `fixture_offers` flag, which R181 rejects as an activation path. `guarded_member` also
  yields `SCHEMA_UNSUPPORTED`, not `SCHEMA_RECORD`.
- **The schema.** `record_violations` (`ledger/schema.py:684`) takes only the record and also validates read
  entries. R185 keeps it static.
- **Step 3.** Moving the refusal into `authorize`, which has the trial's ruleset, breaks `/1` byte-identity:
  - with the object missing, an HD with `content_ref` stops at step 2's `REF_OBJECT` (`engine.py:1245`, once
    `referenced_objects` reads the digest as R185 requires);
  - with the object supplied, it reaches step 3 and collects `SCHEMA_RECORD` plus R30's `SCHEMA_UNSUPPORTED` and
    `Legality`'s `OBLIGATION_NOT_DERIVED`.

  Neither result is the baseline `{SCHEMA_RECORD}`. It also contradicts R186's ordering, which lists schema as an
  earlier step.

So every realization I could find passes the `/3` activation, or the ruleset, from `engine.py` into the step-1 record
checks. That is a second engine call-site change, and the revision-3 text forbids it.

**Repair.** Widen the `:488` entry, for example: "`admission/engine.py`, only to carry the owner's `/3` activation
into step 1's record checks (R185) and the held-head classification into `authorize` (R186)". Also say in R185 that
its refusals are step-1 codes, before step 2. No new semantics or stakeholder decision is needed.

## Closure of the findings of the `de98692e` rechecks

| Finding | State at `958065ea` |
|---|---|
| Codex B1 (engine call path outside R192) | Closed for R186's path. `authorize` has one caller, `Engine.authorized` (`engine.py:1769`). That method has three callers: `:1390` (the ordinary round), `:1425` (salvage) and `:1500` (the final one-request round, inside `_one_request`). The held-head `support` is in scope at each, and it is the same object `Legality(support, …)` receives (`:1386`, `:1488`, `:1498`; `legality.py:81-84`). The classification is fixed per request, because the refusal loop (`:1762-1786`) rebuilds only the trial. The new text (`:263-267`, `:488`) states this correctly. The class is not closed, though: see B1 above. |
| Codex N1 (ended-condition reading unlabelled) | Closed (`:309-312`). It is now labelled a D4 reading of S-22's "except the exact authorized replacement" (round file `:949`), with its reason from S-21. See N2 on the missing alternative. |
| Same-family B1 (membership from the derived set) | Closed (`:269-276`). Membership now comes from each family's owner. Details are under question 1. |
| Same-family N1 (`binding_index`) | Closed (`:133-135`; T8 `:509`). `binding_index` reads `_disagreement_obligations` and `_intake_obligations` directly, plus `Reports.identities` and recurrence identities (`workflow.py:994-1027`). With the offer attention moved out, and F-e and budget never in `_intake_obligations`, it holds no onset-bearing attention. |
| Same-family N2 (cost sentence) | Closed (`:152-157`). |
| Same-family N3 (generic checks still run) | Closed (`:280-282`). For a same-actor, same-target HD correction, `_supersession_authorized` passes (`authorize.py:353-381`). An HD is support-tier, `supersession_target` is `("target", …)`, and an HD carries no independence requirement (`judgment.py:753-761`). So the stated admissibility of an author's correction holds. |

## Answers to question 1

**The call path.** Everything in the Codex B1 row above holds. The draft's parenthetical names only the ordinary and
final callers. The salvage caller (`:1425`) passes only never-lost records, and no HD is one (`request.py:214-227`,
`outcomes.py:9-25`), so leaving it out is harmless (N3).

**Do the owners cover derived, answered and ended fence, late and PEM attentions?** Yes.
- **Fences.** `s.fences` (`state.py:551-559`) maps every admission fenced at or before the state. The ledger is
  append-only, so the map is monotone.
  - An answered fence attention leaves the derived set: `_fence_attentions` stops once `fence_answer(n)` is set
    (`reports.py:1207-1218`).
  - An ended one also leaves it: the fence attention is skipped once `n` is late (`:1213`).
  - In both cases `n` stays in `s.fences`.
- **Late.** `Reports._late` is `publication_at(h, s.n).late`, the keys of `reaching` (`reports.py:1115-1119`,
  `publication.py:167-187`). That is the first later `obs` reaching `C_n`, so it is also monotone. An answered late
  floor leaves the derived set (`reports.py:405-410`), and `n` stays in the set.
- **PEM.** `Workflow.unavailable` lists, per obligation, only the last result's uncertainty (`reports.py:1067-1095`).
  So the PEM ids the history clause adds are exactly those an earlier position listed and the head does not.
  "`Workflow.unavailable`'s history" therefore covers ended PEM attentions. The current list alone would not (N1).

**Are R30's exact codes kept on `/3`, as on `/1`?** Yes, for every member, apart from R185's disclosed
`content_ref` rule.
- **The `/1` rule.** On `/1` every HD gets:
  - `authorize`'s R30 branch (`authorize.py:161-167`);
  - the generic checks;
  - `Legality`'s R84 check, then R30/R82's gate against `decision_attentions`, which is PEM derived-or-answered plus
    fence and late intersected with derived (`workflow.py:284-295`, `legality.py:150-158`).
- **The `/3` rule.** A member classified control-family takes that same path with the same inputs.
- **Examples:**
  - a second answer to an answered fence attention gets `{OBLIGATION_NOT_DERIVED}`, or `NOT_SETTLED` while the fence
    is unsettled;
  - a fence correction gets `{AUTH_SUPERSEDES, OBLIGATION_NOT_DERIVED}`;
  - an answer to an answered late attention gets `{OBLIGATION_NOT_DERIVED}`.
- **R81 is unchanged.** Its duplicate check (`legality.py:116-120`) reads the same derived set, so it is unchanged
  too.
- **What would break without the owner rule.** Without it, any of these ids would reach the table. An `ACCEPT` or
  `REJECT` would then gain `OBLIGATION_OUTCOME_INVALID`.

**Is the late attention id the floor attention's id?** Yes.
- `late_attention(n)` is `make("HUMAN_ATTENTION", {"floor": "integrity:LATE_PUBLICATION:<n>"}, {"materiality":
  "CRITICAL"})` (`reports.py:1110-1113`, `:269-272`).
- `_floor_events` builds `{"floor": f"integrity:{code}:{','.join(about)}"}` with the same params (`:400-404`), and
  `about == (str(n),)` (`s3.py:132`).
- The id hashes kind, target and params only (`workflow.py:78-82`, `obligations.py:27-29`). Detail, plan and holder
  are excluded.
- A probe confirmed the two constructions give the same id, and that an empty-params rekey gives a different one.
  So on `/3`, R183's rekeying of "the four floor kinds" must leave `LATE_PUBLICATION` out. R182's table
  (`:86`, `:94`) and R183's "control families … unchanged" (`:150`) say it does, and T11's `/3` late first-count
  would catch a build that rekeyed it (N4).

## Question 2: new defects or semantics

The delta adds no semantics beyond SD-210 to SD-218.
- The owner-membership rule realizes R30/R81 unchanged.
- The ended-condition label documents an existing reading.
- The binding-index invariant and the cost sentence are statements about the build.

The one defect is B1, which revision 3's new scope clause re-asserts.

Other checks on the delta:
- The plan's front matter parses with `7.2.1` at both endpoints, and the prior status text is kept verbatim as the
  suffix.
- Revision 170 and the §4.10 row describe the repair accurately.
- `git diff --check` is clean.
- Both copied reports are byte-identical to their sources after the two-line wrapper: the Codex one against
  `scratch-l8m-detailing-2026-11-15/CODEX-L8M-DETAILING-RECHECK2.md`, the same-family one against the session
  scratchpad copy.

## Notes

- **N1.** The PEM history clause (`:276`) is the one new enumeration. Nothing in the code has it today. Name the
  positions it reads, or an equivalent exact construction (for example, every admitted route-2 result's stated
  `(obligation, cause)`), and add its cost to the cost paragraph. T3 and T11 have no exact-code case for it. Add
  one, and also one for a fence attention ended by lateness while unanswered:
  - an HD naming a PEM attention after a later result of its obligation clears or changes the cause, giving
    `{OBLIGATION_NOT_DERIVED}` as on `/1`;
  - an HD naming the fence attention of an admission that became late unanswered.
- **N2.** The ended-condition D4 reading (`:309-312`) gives no alternative, although the draft's convention (`:19-20`)
  asks for one. One alternative would be to admit the exact authorized correction as inert, as S-22's literal "not
  current … except the exact authorized replacement" would allow.
- **N3.** At `:264`, name the salvage caller (`engine.py:1425`), and say that no HD reaches it. Also say that
  `authorize` with no classification keeps today's R30 behaviour. Tests call `authorize` directly, for example
  `tests/ssds/test_phase_f_step4b.py`.
- **N4.** At R183, say explicitly that `_floor_events`' shared integrity loop (`reports.py:400-410`) keeps the
  control-family constructor for `LATE_PUBLICATION`.

## What I ran

- **git:** `log`, `diff` (stat, word-diff, `-U0`, `--check`), `show` of the plan at both endpoints, and checks that
  the code, source, release-state and PEM paths are unchanged.
- **Python (`-I`):** parsed the plan's YAML at both endpoints and checked that the status suffix is kept.
- **One probe** (`/tmp/claude-1000/ssds-runtime-20261115/bin/python -I`, with the clone's `orchestrator/src` on
  `sys.path`): compared `make` ids for the late construction against the floor construction (equal) and against an
  empty-params rekey (different). Its first invocation used `/usr/bin/python3` (3.10), which failed on the import of
  `tomllib`, so it produced no result. The second, with the 3.13 venv, ran unchanged.
- **`cmp`:** compared the copied reports with their sources.
- **Reading and grep** over `orchestrator/src/ssds`:
  - `admission/engine.py`: validate's steps 1-3, `Engine.authorized`, `_one_request`, `gated`, `_ACCEPTED`;
  - `admission/authorize.py`, `legality.py`, `checks.py` and `request.py`;
  - `derivation/workflow.py`: `obligations`, `decision_attentions`, `pem_attentions`, `unavailable`,
    `binding_index`, `make`;
  - `derivation/reports.py`: floors, fence and late, `unavailable`, `_memory_unavailable`;
  - `derivation/state.py` (`fences`), `publication.py`, `s3.py`, `judgment.py`, `outcomes.py`, `obligations.py`;
  - `ledger/schema.py` (`record_violations`, kind fields).
- **The round file's S-21 and S-22**, and SD-210 and SD-213 in the register.

## What I did not examine

- I ran no tests, Admission fixtures or `/3` signed requests. B1 and the code-set answers rest on reading the code,
  apart from the single id probe.
- I did not search beyond step 1, step 2 and the `authorize` path for other engine-located changes L8m might need.
  For example, I did not trace the retained-object path for `content_ref` beyond `referenced_objects`' use at
  `engine.py:817`, `:1245` and `:1764`.
- I did not examine the Manual or catalogue text in full, frame-state onset, the Dispatcher resume gate, or the
  PEM-history realization's cost.
- I did not read `scratch-l8m-detailing-2026-11-15/CODEX-L8M-DETAILING-RECHECK3.md` or its log, which appear to be
  the parallel GPT-family recheck of this candidate, so that this check stays independent.

## Required answers

- **"Report your material findings, including from any tools or agents you launched, or state that you have
  none."** B1 is the material finding, and N1 to N4 are notes. I launched no agents. The tool outputs were the
  read-only commands and the single id probe listed above.
- **"Did your work, including any tools or agents you launched, produce, run or review realized results or prepare
  gate evidence? If so, give your null envelope."** No realized scientific results were produced or reviewed, and no
  gate evidence was prepared. This is a design-review record, plus one derivation-identity probe against the
  baseline code.
  - *Examined:* the subject diff, the production owners listed under "What I ran", and the copies' provenance.
  - *Not examined:* everything under "What I did not examine".
- **"Did your work … evaluate more than one analysis, pipeline, preprocessing, model or parameter variant …?"** No
  analysis variants. I reviewed one fixed candidate (`958065ea`) against its predecessor (`de98692e`). The one probe
  had two invocations:
  - the first, with the wrong interpreter (Python 3.10), failed at import and produced no result;
  - the second ran the same probe in the 3.13 venv.

  I selected nothing and changed nothing after seeing results. The probe used no held-out data. No delegated or
  resumed work. Earlier lineage is the two prior rechecks recorded in the copied reports, which this check did not
  rerun.
