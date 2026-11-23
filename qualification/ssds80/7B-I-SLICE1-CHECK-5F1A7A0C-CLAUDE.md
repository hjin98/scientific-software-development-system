# Claude-family check of 7b-i slice 1 at `5f1a7a0c` and SC-7BI-SLICE1-PLAN-MIN-1

Governing SSDP 7.2.1. Asserter: Claude (Anthropic, Claude-family AI), acting as the cross-family independent reviewer
named in the brief. No subagents. Candidate: local `codex/7b-i-build` at `5f1a7a0c954c1ec42b910858aa5247aa6bb82039`,
one commit above `514344de` (plan revision 208). I reviewed a fresh clone,
`/tmp/claude-1000/-home-samjin-agent-skills-scientific-software-development-system/b40e5782-cd76-4a02-a1d4-96922b498644/scratchpad/7bi-s1-review`.
The bundle `codex-7b-i-build.bundle` has SHA-256 `49d378f5…e21e`, the same as the stop report's. It verifies and
lists exactly that head. Nothing tracked in the main repository was edited. No push, no network, no real ledger.

## 1. SC-7BI-SLICE1-PLAN-MIN-1: upheld, narrowed and widened

**Verdict.** The challenge is genuine. One part of it is already settled by an owner, and that part is a D4 blocker
(B1). The rest has no owner text. The gap also covers more than `plan`: it reaches every subject whose domain is
not D1-D4.

**Settled by owner: an explicit key.** SD-228, the register's revision-10 policy row and 7b-i-R3 define
`[domains.<D>] reconstruction_minimum` for every `<D>`, and say an explicit token replaces the default. The build's
parser accepts the key in any domain table. Its accessor, though, evaluates the default eagerly:
`self.get(domain, "reconstruction_minimum", RECONSTRUCTION_MINIMUM[domain])`. So an explicit
`[domains.plan] reconstruction_minimum = "OPAQUE"` still raises `KeyError: 'plan'`. My probe shows this on a real
signed `/4` carrier: the cutover record is admitted at position 5, the frame exists, and then the query fails
(`review/probe-plan-explicit.log`). This needs no owner decision. It is B1 below.

**Not settled: what condition 1 means for a subject outside D1-D4 when policy gives no key.** I checked each owner:

- **Manual §0.6** and **catalogue §19.5(1)** give defaults only for D1-D3 and D4. The register row and SD-228 say
  "absent meaning Manual §0.6's default", and that default does not exist for `plan`.
- **Manual §19.3** gives a reconstruction status only to "authority-bearing subjects", and never defines the term.
  - **§1.1** marks only `EVIDENCE_RECORD` as "none (non-authority)". It gives `PLAN` its own domain, `plan`.
  - **§19.8** speaks of "change plans and authority documents", which treats them as two different things.
  - **L8j** (the accepted reconstruction owner) reads "authority-bearing" as D1-D4 "for this cycle". Its
    `_subject_scope` gives `None` for any other domain. So a `PLAN` subject's status is always `OPAQUE`, and no
    proposal can ever count for it.
- **No owner says a PLAN subject cannot be cut over.** Several say it can:
  - §19.1: every subject has a mode.
  - Manual §19.5 and catalogue §19.5: the carrier is "a `MIGRATE` item otherwise", which is not limited to D4.
  - §19.8: natively governed plans exist after cutover.
  - Phase G plan GR29 and accepted 7a-R3 step 1 exclude only parts and `UNCLASSIFIED`, `MANIFEST`, `POLICY` and
    `EXTERNAL`.

  Reading "not eligible" would therefore need an owner change.
- **No owner says condition 1 is vacuous for a subject with no status.** Reading it that way from silence would go
  against the project's fail-closed practice.

So there are two silences: whether PLAN is authority-bearing, and what condition 1 needs when no default exists.
§19.3's undefined term also conflicts with the Manual's own §1.1 table. This is a real owner gap, not a D4 slip.
Codex was right not to invent a rule.

**Widened: subjects with no domain also reach the query.** In the implementation's `structure.DOMAINS`,
`EVIDENCE_RECORD`, `EVIDENCE_SPEC` and `GENERATED` have domain `None`. `Policy.get` maps `None` to `""`, and
`Policy.parse` accepts a `[domains.""]` table. With such a table designating a cutover holder, a real signed `/4`
cutover of an `EVIDENCE_RECORD` subject is admitted at position 5 with an existing frame, and the query then raises
`KeyError: None` (`review/probe-evidence-record.log`). No other kind gets through: 7a refuses parts,
`UNCLASSIFIED`, `MANIFEST`, `POLICY`, `EXTERNAL` and `ssds.*` before the query.

Two related defects already existed before this build. Both are outside slice 1 and go to their own owners:

- **(i) The `""` table.** Mapping `None` to `""` lets a TOML `[domains.""]` table designate acceptors and cutover
  holders for kinds that have no domain. That belongs to the `Policy`/7a-R3 designation owner. A domain with no
  table should have no designation.
- **(ii) Wrong domains.** Manual §1.1 gives `EVIDENCE_SPEC` the domain of its claims and `GENERATED` the domain of
  its generator, but `DOMAINS` gives both `None`. That belongs to the structure owner. Which default condition 1
  should use for these kinds depends on fixing it.

**Earliest owner.** Manual §19.3/§19.5(1)/§0.6 (D3), reached through a G2 register row and a stakeholder decision.
7a-R3 is reopened only if the "not eligible" option is chosen.

**What stays fail-closed meanwhile, and real-ledger reach (F1).** Nothing can enact any cutover today:

- `cutover.conditions` has no production caller (`workflow.py`'s `conditions` is an unrelated method of
  `Attentions`).
- The 7a-R8 integration guard (`engine.py:2518`, `SCHEMA_UNSUPPORTED`) and the readback guard (`history.py:181`)
  are byte-identical to the baseline.
- The `MODE_TRANSITION` lifecycle opt-in is closed by default in every production constructor, and F1 refuses on
  real ledgers.
- `/4` exists only at signed fixture genesis.

So there is **no real-ledger reach**. Before slice 2 connects the query to `integration_codes` or replay, the
KeyError must become a fail-closed refusal: T23 says "never KeyError".

Interim, labelled provisional on this challenge:

- read an explicit key in any domain;
- default only D1-D4 per §0.6;
- with no default, have no minimum, so condition 1 is unmet and the diagnostic is inspectable.

That interim is correct under options A, C and D below, and only stricter than option B. It is still a bounded
7b-i-R3/T1/T2 delta, so it goes through the plan's route rather than a silent build edit.

### Stakeholder question (C-7BI-1)

> Cutover condition 1 needs a "reconstruction minimum" for the subject's domain. The Manual gives one only for
> D1-D4, and gives a status only to "authority-bearing" subjects, which it never defines. How should a plan (or an
> evidence record) be cut over?
> **(A, recommended)** Only by policy opt-in: no default outside D1-D4, and an explicit domain minimum (in practice
> `OPAQUE`) lets it pass.
> **(B)** Condition 1 does not apply outside D1-D4.
> **(C)** Only D1-D4 subjects can be cut over (7a refuses others).
> **(D)** Plans get a status and a default like D4.

Why A:

- It uses SD-228's per-domain key literally and keeps L8j unchanged.
- It fails closed when policy says nothing, and it invents no status meaning for plans.
- It leaves the choice per project with the policy holder.
- B relaxes a condition from silence. C contradicts §19.5's "`MIGRATE` otherwise" and §19.8. D reopens L8j and §0.6.

Whatever is chosen goes to the later Manual batch for §0.6 and §19.3 ("authority-bearing").

## 2. Partial build: blockers and notes

**B1 (D4, owner-settled; `derivation/state.py` `Policy.reconstruction_minimum`, consumed at `cutover.py:241`).**
The accessor crashes with `KeyError` for any domain outside D1-D4. That includes:

- an explicit SD-228 key in a `[domains.plan]` table, which R3 says must replace the default;
- a domain-less kind (`None`) reaching the query.

It must read an explicit key first and fall back to the §0.6 default only for D1-D4. With no default, it must give
no minimum, and condition 1 is then unmet and diagnosed, provisional on the SC. It must never raise. T1 and T2 need
rows for `plan` (explicit and absent) and for a domain-less kind (explicit and absent). The absent-key behavior
waits on C-7BI-1 through the R3 delta above. Slice 1 cannot be called complete until this is repaired and rerun.

No other blocker. I checked the rest against the 7b-i detailing:

- **Condition 1** reads `reconstruction_status` on `H` (`Support(State(n))`) and `state.policy` at `n`, never base,
  candidate or frame state (R3; T3 covers live-file and candidate policy).
- **Condition 2:**
  - Requires one exact `{unit, from, to, class: MIGRATION}` target with outcome `EQUIVALENT`, taken only from
    records admitted at or before `n`, and `T` in `Support(F)`.
  - The unchanged-subject exemption needs both the same scope and the same revision (SD-232(a)-(d), R4).
  - Reverse direction, other classes, the part, and two hops do not count (T5).
- **Condition 3** reuses `enactment_preflight` with no substitute (T8/T9, including final rebase and stale context).
- **Condition 4** uses real `eligible_releases(..., carried=True)`. T11 shows `carried=False` gives `()`, so there is
  no direct fallback. T12 covers drift and then a fresh direct release. T13 covers whole and `UNGOVERNED` subjects.
- **Conditions 5/6** are the own acting record in an existing `F`, with no `Support.current` (T14/T15).
- **Unadmitted request records** do not fill conditions 1-4 (T27 halves).
- **`ENACTMENT_CUTOVER`** sits in integration `REASONS` beside `ENACTMENT_MISSING`. It is outside `MERIT_CODES`, and
  `STRUCT_`/`RELATION_` prefixes do not match it, so `on_merits` is false. No caller emits it yet.
- **The freeze proof** qualifies the existing `structural._freeze` with no new predicate. It uses real admitted
  challenges and covers:
  - the exact code sets `SOURCE|DESTINATION`, `SOURCE`-only and `DESTINATION`-only;
  - `exists=False` with `no_frame='freeze'`, and no positive `frame_state`;
  - non-merit codes and unchanged mode/tenure;
  - the SD-165 wait for `BLOCKED`/`PROVISIONAL`, and `3a no frame (REVOKED)` latched;
  - resolution on the same carrier, and an ill-formed latched end with a fresh carrier.
- **Scope:** nothing outside slice 1 was built. The `checks.py` edit is the handoff's explicit slice-1 scope, even
  though the detailing's table lists `checks.py` under slice 2. The `reconstruction.py` edit only reuses the shared
  status tuple. `admission/engine.py`, `derivation/history.py`, `frames.py` and `structural.py` are byte-identical
  to `514344de`. There is no fold, integration, trial, replay or positive gate, and `_ACCEPTED`/`GATE_DECISION` are
  untouched.

**N1 (my mutant survived).** I removed `same_scope` from the unchanged-subject exemption
(`review/mutant-scope-unchanged.patch`). `EndpointControls` (4 tests) and the T7 unchanged-subject test still pass
(`review/mutant-scope-unchanged.log`).

The reason: `test_t7_changed_scope_does_not_become_same_revision_exemption` changes the subject's revision as well
as its scope. Its endpoints differ (`review/probe-scope-change.log`), so it is the ordinary
changed-revision-without-equivalence case, not the "same-byte scope change" its docstring claims.

This conjunct is a delegated D4 safety choice, not a mandated T7 contrast, so N1 does not block. With B1's repair,
either add a control where the revision stays the same and only the scope changes (if one can be built), or correct
the docstring. Codex's eight required mutants are unaffected.

**N2 (disclosed cost, ownership confirmed).** The shared parser already accepts the typed key on `/1`-`/3` (R3's
D4 choice). Its historical-replay control, T24, is in slice 3. Until then, slice 1 has changed old-system policy
acceptance without that row qualified. Keep it listed as open in slice 3.

**N3 (pre-existing, not this build).** These are the defects (i) and (ii) in §1, the `[domains.""]` designation and
the `None` domain for `EVIDENCE_SPEC`/`GENERATED`. They go to their owners and are not repaired here.

**N4 (performance, not material now).** `_promotion` builds a view for every position back to the last subject
boundary, on every query. That is acceptable for a diagnostic. Look at it again when slice 2 puts it on the
integration path.

## 3. Executed evidence

| Check | Result |
|---|---|
| New modules `test_phase_g_7bi_conditions`, `test_phase_g_7bi_freeze` on the clone | **29 tests, OK** (206 s, one process) |
| Full SSDS suite, `SSDS_JOBS=2`, `run-full-jobs.sh`, clone at `5f1a7a0c` (load about 5 at start) | **218/218 modules, 0 failed** (`review/full-ssds-5f1a7a0c.txt`; the helper reports per module only, so I give no per-test total) |
| `git diff --check 514344de 5f1a7a0c` | clean |
| Guard and owner files (`engine.py`, `history.py`, `frames.py`, `structural.py`) | `git diff --quiet` against baseline |
| Bundle | SHA-256 matches the stop report; verifies; head `5f1a7a0c` |
| `review/probe-domain-reach.py plan-explicit` | explicit `[domains.plan]` OPAQUE: record admitted (position 5), frame exists, `KeyError: 'plan'` |
| `review/probe-domain-reach.py evidence-record` | `EVIDENCE_RECORD` subject, domain `None`, `[domains.""]` holder: record admitted (position 5), frame exists, `KeyError: None` |
| Direct `Policy.parse` check | `[domains.""]` accepted and read by `get(None, …)`; explicit `plan` minimum raises `KeyError` |
| Own mutant (drop `same_scope`) in a separate clone | **survived**: 5 targeted tests pass (N1); `review/probe-scope-change.log` explains why |

Not rerun: the protocol suite, models, snapshot, Core/package checks, Codex's eight mutants and no-op controls. I
reused Codex's logs for those as its recorded evidence only. The protocol and model surfaces are unchanged in this
diff.

## 4. Not examined

- Slice 2 and 3 surfaces: integration, trial, fold, replay, checkpoints, consumers, positive gates, T16-T26.
- SC-7BI-BUILD-GATE-1 (already checked in `gate-producer/check-741deb0e.md`).
- Whether a same-revision, different-scope carrier can be built (N1).
- Condition 4 for a newly declared, never-promoted `LEGACY` subject: the query would report "unresolved" and fail
  closed. Whether such a subject can exist is unexamined; if it can, this may be over-strict.
- Real ledgers, deployment, G4.
- Inherited SC-G2 and SC-L9T1-1 are unchanged.

## 5. Verdict

**SC-7BI-SLICE1-PLAN-MIN-1: upheld** for the absent-default case, for PLAN and widened to subjects with no domain.
It goes to the stakeholder as C-7BI-1, recommending A. The explicit-key case is **settled by SD-228/R3** and is B1.

**Partial build: NO-PASS** as a slice, because of B1. As a **guarded partial** it is sound and safe to hold: the
predicates conform to the detailing, the freeze proof is correct, the guards are byte-identical, nothing outside
slice 1 was built, there is no real-ledger reach and the full suite passes 218/218 modules. Repair B1, address N1, apply the
R3/T1/T2 delta once C-7BI-1 is answered, then recheck.

## 6. Required answers

- **Material findings:** SC upheld (narrowed and widened as in §1); B1; N1 (surviving mutant, non-discriminating
  control); N2; N3 (two pre-existing defects outside this build); N4. No material scientific finding.
- **Realized results, gate evidence, null envelope:** I ran engineering tests and probes on synthetic signed fixtures
  only. There are no scientific results and no human scientific-gate evidence.
  - Examined: the six-file diff, the condition predicates, the freeze tests, the guard files, the bundle, the owners
    in §1 and the domain reachability of the query.
  - Not examined: §4.
  - Materiality basis: whether a permitted record and frame reach a well-typed, owner-supported decision without an
    invented rule.
- **Variants:** one mutant of mine (drop `same_scope`), one run, which survived. One probe script with two cases, run
  once each. One diagnostic script that failed on JSON serialization, was edited (printing the trees removed) and
  rerun once. These were review probes, not selected product variants; no product was selected. There was no
  held-out data and no delegated or resumed work. Codex's earlier variant history is as its stop report states and
  is not counted here.
- **Tension search (the challenge is upheld):**
  - Searched for "authority-bearing", "non-authority", `reconstruction_minimum`/"reconstruction minimum", PLAN with
    reconstruction or cutover, `domains.plan`, and Q-G16.
  - Places searched:
    - in the clone: the Manual, the catalogue, the G2 register, the SD record, the Phase G plan (GR29/GR30, Q-G16),
      the L8j, 7a and 7b-i detailings, the A11 proposal, `qualification/ssds80` and the models `cases_gl_cutover`,
      `cases_s5_14_25`, `a11_model` and `cases_a11_model`;
    - in the main repository: `scratch-l9-2026-11-20`.
  - Unreachable: GitHub issues (no network), older scratch folders not searched, and PEM (kept cold).
  - Found: no recorded tension or decision about condition 1 for PLAN or domain-less subjects. The nearest records
    are GR30's note that §19.3 gives status "to authority-bearing subjects only" and L8j's "for this cycle … D1–D4"
    scope. Both are readings, not dispositions of this case.
