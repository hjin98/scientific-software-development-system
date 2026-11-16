# Bounded L8m Stage S decision-application check

*Committed by Claude from the untracked scratch report, verbatim. B1 and N1 are repaired in the follow-up commit; see the addendum of [Claude's review](L8M-STAGE-S-REVIEW-CB55780A-CLAUDE.md).*

Governing SSDP version: **7.2.1**. Date: 2026-11-15. Reviewer: Codex, GPT family,
engaged as `gpt-6-astra`. AI-asserted review evidence; no subagents were launched.

**SERIOUS CHALLENGE: none raised by this check.** The defect below is an inaccurate
authority attribution in the review/application, not evidence that the accepted Manual
or the stakeholder's chosen attention behavior is contradictory or unrealizable.

| Subject | Verdict | Reason |
|---|---|---|
| 1. `cb55780a..4f25321c`: review and two text repairs | **NO-PASS** | B1: the R8 repair incorrectly presents author-only supersession as R8's complete existing rule. The support-tier classification, consumer finding and D1/D2 recommendations check out. |
| 2. `4f25321c..dadd6ddb`: decisions and application | **NO-PASS on the exact text** | The seven decisions faithfully implement the recommendations and the model discriminates the rejected behavior. B1 remains in the assembled round and is propagated as the basis of the application. Correct that attribution before certifying the exact text. |

This does **not** reject the author's-only replacement choice in C42/SD-210, require
an owner-replacement implementation, reopen C44/C45's Manual-amendment question, or
authorize any production change. It withholds this handoff's exact-text check; no
Stage D permission, refusal lift, production qualification or final G2 acceptance is
conferred. No candidate file was repaired during this review.

## B1 — R8 supports author reassessment, but does not establish the claimed exclusive rule

**Finding, ordinary review blocker; owner: review/round authority attribution.**

- `qualification/ssds80/L8M-STAGE-S-REVIEW-CB55780A-CLAUDE.md:40-42` says that only
  the author may replace an answer and that this is R8's existing rule for every
  support-tier record, hence not a new choice. Lines 66-67 repeat the inference.
- `qualification/ssds80/GATE-LIFT-STAGE-S-ROUND-SSDS-8.0.md:839-841` adds the same
  categorical statement: a support-tier record is superseded only by its author's
  reassessment, and C42 introduces no new choice.
- The application retains that statement and carries the attribution into
  `workplans/active/SSDS-8.0-G2-SHADOW-D4-WORKPLAN.md:316`, the stakeholder record's
  SD-210 at line 1531, and the gate-lift plan's revision-165 account at lines 6922-6924.

**Observed source.** `HUMAN_DECISION` is indeed in the catalogue's **Support tier**
(`orchestrator/docs/ssds-8.0-mechanism-catalogue.md:474-495`). R8 at line 113 says
that the residual support-tier category may be superseded by its own author's
reassessment **or the owner's adjudication on the same target**. Catalogue §8.3
step 3 at line 1206 repeats both alternatives, with same-kind, same-target and
applicable independence constraints. R8 also contains other kind-specific rules;
it is not an author-only rule for every support-tier record.

**Counterexample to the attribution.** An assessment replaced on the same target
by an eligible independent owner adjudication satisfies R8 but falsifies the added
sentence's universal author-only description. For `HUMAN_DECISION` specifically,
membership in the residual support tier alone does not eliminate R8's owner
disjunct. No separate owner-inapplicability argument is supplied by the repair.
This is a source-level counterexample, not a claim that a second human currently
has an admitted L8m replacement route: today's target/supersession guards remain.

**Consequence and narrow closure.** The behavior has a sufficient explicit local
source: C42 already recommends author-only exact-target replacement, and SD-210
accepts that choice. The problem is attributing its exclusivity to an older generic
rule and denying that any selection was made. Correct the review and current round
to distinguish R8's author-reassessment basis from C42/SD-210's selected restriction;
make the dependent R8 citations unambiguous. Preserve the stakeholder's recorded
answer and the chosen behavior. No model change or new stakeholder choice is needed
to fix this finding. Recheck only that corrective textual delta and its references.

## Checks that support the proposed application

**Consumer repair: supported.** `Briefing.unfloored_failures()` at
`orchestrator/src/ssds/derivation/briefing.py:561-568` tests whether a counting,
non-stale failure has a floor target in the currently derived `HUMAN_ATTENTION`
set. `Reports._disagreement_floor()` at
`orchestrator/src/ssds/derivation/reports.py:481-489` removes an answered attention;
`_disagreement_events()` at lines 492-505 preserves the historically raised event.
The digest at `orchestrator/src/ssds/interface/render.py:1141-1143` labels the
result “failure counted, no floor event.” Thus answering a floor can produce a
false historical label while the failure still counts. Catalogue §6.8, line 1113,
latches the event and distinguishes it from its human attention. S-22's added
consumer paragraph and S-23's carry are justified. This is a source-traced defect;
I did not execute a signed Admission trajectory or repair the consumer. The other
attention references inspected in these two consumers concern open-attention
display or holder classification; this was not an exhaustive repository consumer audit.

**Review recommendation D1: supported within this scope.** Manual §15.2
(`orchestrator/docs/ssds-8.0-architecture.md:903-905`) gives a necessary persistence
condition, not a rule that every resolving record closes every obligation. Read
with the separate §15.3 routes and §15.6/A8 (lines 907-936), typed attention-to-report
indirection and separate attention/adjudication records preserve those constraints.
A principal's coordination cannot discharge human attention. For PC-5, §5.10(f)
and (h)(4), lines 551 and 558, require a continuing missing-judge state to remain
visible with human attention and the veto intact. Answered-but-visible `WAITING`
meets that condition without another ready prompt. I found no surviving
counterexample that forces a Manual amendment before these register readings.
The G2 workplan §4.3 stop rule (lines 323-327) is therefore not triggered by these
readings. SD-188 at stakeholder-record lines 1372-1379 expressly routes this
mechanism choice through Stage S and later stakeholder acceptance.

**Review recommendation D2: supported.** Refusing `REDIRECT` leaves admissible
answers for every new kind, including `ANSWER` for a human question. The simplified
choice avoids a new redirect member and destination mapping without losing the
required answer mechanism. The review's ACKNOWLEDGE comparison is not literally
applicable to human questions, whose ACKNOWLEDGE is refused; ANSWER supplies their
remaining route. This does not defeat the refusal recommendation.

**Decision-by-decision comparison.** Locations below refer to the final candidate;
the original C42-C48 recommendations remain at round lines 769-777. The recorded
question and answer are at stakeholder-record lines 1527-1529. I checked faithful
transcription/application against that supplied record, not external authentication
of the conversation or Git commit author identity.

| Decision | Result of comparison |
|---|---|
| SD-210 / C42, line 1531 | Same table/counting/exact-author correction/duplicate-request and no-underlying-work effects; REDIRECT changed only as D2 recommends. B1 concerns the attribution, not an added behavior. |
| SD-211 / C43, line 1532 | Retained, secret-checked `content_ref` required for ANSWER only; no redirect member; in-place schema-1 and consumer/audit guards preserved. Exactly the C43 reduction in D2. |
| SD-212 / C44, line 1533 | Separate typed decisions, report indirection and all-required-decisions resumption preserved; amendment precondition removed as D1 recommends. |
| SD-213 / C45, line 1534 | Answered conditions remain visibly WAITING on actual remedies, without repeated prompts or permanent closure; ending/return and staging-wait limits preserved. Amendment precondition removed as D1 recommends. |
| SD-214 / C46, line 1535 | Adopts C46's refusal alternative as D2 recommends. No redirect authority or new route introduced. |
| SD-215 / C47, line 1536 | One signed request, one HD per listed member, a commonly allowed outcome and atomic HD refusal; no wildcard or multi-target record. |
| SD-216 / C48, line 1537 | Typed event/condition-occurrence identity excludes display materiality/routing plan; fixture-only identity change and rebuild, old IDs/live ledgers and controls preserved. |

**No current redirect or amendment-precondition residue found.** The round's
decision overlay at lines 647-659 expressly identifies the retained draft and
rejects the D/W(D) cells, redirect rules and REF_TARGET mapping. The actual table
at lines 804-818 refuses every REDIRECT cell. S-20 lines 899-901 and S-22 lines
932-934 explicitly override the historical alternatives. The C43-C46 question rows
and old refusal prose are preserved history, not competing current requirements.
G2 revision 8's operative rows at lines 316-321 implement the chosen readings;
the gate-lift plan's revision-165 status preserves detailing/build and F1 boundaries.
The `redirect` member, Route object and REF_TARGET branch remaining in the design
model serve the rejected reading, not its settled admissibility path. For settled
new attentions, outcome rejection happens at `attention_gl.py:130-131`; a redirect
field on ANSWER is rejected at lines 133-135. These are design-model observations,
not production schema qualification.

**N1, nonblocking navigation defect.** G2 workplan line 301 still links to
`#batch-8-r30s-widening-s-18-to-s-23-proposed-2026-11-15`; the round's line-639
heading now appends “decided 2026-11-15,” changing its ordinary generated Markdown
anchor. Update the fragment or retain an explicit compatible anchor. The named
file and section remain readily recoverable, so this does not independently block
the decision check.

## Identity, executed evidence and preservation

The source clone existed and was cloned with `git clone --no-hardlinks` to
`/tmp/codex-l8m-decision-check-20261115`. Its clean HEAD and parent chain were verified:

```text
baseline   688bac934422866483fcc8e4bc58c1ba80720c80
draft      cb55780a617d878f2c170339e7a0481d5359db81
review     4f25321c603e500938666d42e986a71e6e668eb3
application dadd6ddb16d658049a3386b9c4f683ab689e3557
```

The governing version was verified from source/PROTOCOL_VERSION and the release
state owner. The latter binds accepted 7.2.1 to public source
`aaeaf8b6b2121b9fb8aba31917c8265649c43954` and recovery
`efdd1b59a7592b1cecef0a0013c35b54a7a6315d`; branch position was not used as authority.
Manual and catalogue blobs remain `38f75696a94a3eb8565fccb3f09f2eba6bbc09c9` and
`90bf3eae031966bc7f2324082428ef33c381fd46`. The final round, review, decision record,
G2 workplan and gate-lift plan blobs are, respectively:

```text
a13e3a70faed7b51b7ac9cb2447d13891521eca7
c8b1d52fadb463bd5659d080c6aa50c247ce6658
44dacebab4233ffde85fbc32ea34471ed576feb5
608c8cde3d1ee56450d3861aec85ad57757e2f7e
6eb536f0b25210bcdc874e1b6541d2fa8281722b
```

Executed in the clone with the specified interpreter,
`/tmp/claude-1000/ssds-runtime-20261115/bin/python` (Python 3.13.13, PyYAML 6.0.3):

1. `python -I qualification/ssds80/models/run_models.py --seeds`: exit 0, overall
   OK; batch 8 **191 cases, zero settled misses, zero unreproduced refutations**;
   seeds OK. Earlier rejected rulesets' printed misses are intended discriminators.
2. `/tmp/codex-l8m-check-probes.py`: baseline 191/191; two in-memory model mutations,
   unchanged expected values and no tracked-file edits:
   - Add REDIRECT to the ordinary allowed set and require its content: **14 mismatches**,
     including all 11 per-kind table cases and all three explicit refusal cases.
     The route-less case returned REF_TARGET instead of the required outcome refusal.
   - Remove the redirect-member closed-form check: **2 mismatches**,
     `ack_has_no_redirect_member` and `answer_has_no_redirect_member`, both ADMIT
     instead of SCHEMA_RECORD.
3. PyYAML safe-load of all three changed front matters: valid mappings, governing
   version 7.2.1. Exact comparisons verified unchanged batches 1-7, prior stakeholder
   items and “Not covered,” gate-plan revision-164-and-earlier review history and
   prior status suffix, and G2 revision-7-and-earlier review history. Revision 7
   remains proposed; its recurrence changes were not accepted by revision 8.
4. Both commit diffs and changed-path inventories inspected; `git diff --check
   cb55780a..dadd6ddb` clean. Subject 1 changes only the round and new review;
   subject 2 changes only the round, decision record, two model files and two plans.
   No source, distribution, orchestrator, release-state or PEM file differs.

Retained local evidence (SHA-256):

```text
/tmp/codex-l8m-models-20261115.log
c325e48e72489dd1276f3990b84b8030006863a50f711c8e9b8ce868fec12071
/tmp/codex-l8m-check-probes.py
91324334328f9726163312500a6a218a56227e571707b5f724d53bf3697b67f5
/tmp/codex-l8m-check-probes.log
4fe7280c746b66f360a62d642f926a80c3e2826a4ba114e978efc436148b0885
```

## Coverage, independence and required disclosures

**Material findings, including tools/agents:** B1 and N1 above; the consumer defect
is confirmed as an already-recorded build carry. No additional material scientific
finding was found. No agents were launched. Model success does not repair B1.

**Realized results / null envelope:** yes, deterministic design-model results and
negative controls were run, and this report prepares bounded design-acceptance
evidence. Examined: both diffs, seven recommendation/decision mappings, the named
Manual/catalogue/register clauses, relevant consumer source, current document
statuses/history, model/case changes and the required runner. Materiality was whether
an observation could change fidelity to the chosen decisions, their attributed
authority, refusal behavior, retained evidence or permission to start detailing.

Not examined or qualified: live ledgers, signed Admission, secrets/authentication,
actual human narratives, production condition/event identity derivation, concurrency,
loss/frame replay through real owners, Dispatcher resumption, complete consumer
inventory, L8m detailing/build, L9/L10, or scientific/empirical outcomes. No
orchestrator suite was needed or run. No protocol build/parity/frozen-resource or
full repository regression was rerun because no such source changed and this was a
bounded review. I did not independently reproduce Claude's earlier regression runs,
audit all earlier model-family internals, authenticate the external stakeholder
conversation, or re-audit the proposal's PEM/HAS publication history. None of those
unexamined areas is claimed closed. The inherited generic memory note was used only
as an intake reminder to rebind current identities; no old L8l result supplies evidence
for this decision. No project-memory update or historical capability claim is made.

**Variants and selection:** yes. The batch-8 runner evaluates one decided reading
and 23 documentary rejected readings, with shared constructed cases; the separate
probe reruns the decided reading and evaluates two code mutants. The redirect
mutant overlaps the existing `redirect_admitted` alternative and is not independent
corroboration or a newly discovered semantic option. The full inherited runner also
executes other families: metadata enumerates 193 S5 module/reading configurations
(including batch 8's 24), five S1 rulesets, two S2 rulesets and four S3 routing
readings: **204 top-level family/reading configurations**, plus the **two code
mutations** in this check. Repeated baseline execution, overlapping S3 property and
identity checks, and the batch-8 subtotal are not added again. This is a configuration
count, not 206 independent hypotheses or production variants. Seed/self-test internal
variants and pre-handoff exploratory history are not exhaustively counted: the known
executed configuration lower bound is 206, with an unknown additional interval and
no whole-history search-size claim. Claude's review cites an original disclosure of
two instrument revisions; those were not separately rerun or added to this count.

Selection criterion: keep the stakeholder-decided semantics, and deliberately break
REDIRECT refusal or closed-field rejection to test discrimination. No performance
optimization, fitting, empirical dataset, held-out set or held-out reuse occurred.
Cases were reused as regression/counterexample oracles. No candidate was changed
after observing results. Lineage is the exact draft -> Claude review/repairs ->
Claude application chain above, followed by this read-only check and ephemeral
in-memory mutants; earlier authors' full exploratory history is unavailable here.

**Independence and limits:** this is GPT-family review of Claude-authored commits,
but the original draft and model expectations are GPT-family authored. Shared owner
texts, case framework and oracles impose common-mode limits; rerunning them and
killing mutants do not establish independent prose adequacy or production behavior.
The source reconstruction and B1 counterexample are a distinct review route. No
scientific D1/D2 authority is relied on for an empirical judgment; the review's
labels D1 and D2 denote its two recommendations, not SSDP's scientific domains.
