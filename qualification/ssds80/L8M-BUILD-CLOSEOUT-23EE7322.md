# L8m build closeout

**Built and checked by both families at signed shadow-fixture boundaries; not integrated.** SSDP 7.2.1, gate-lift
plan revision 173 §4.10. Claude (Anthropic family) built L8m and wrote this AI-asserted closeout. It records the
checks; it adds no PASS of its own, and it is not stakeholder acceptance.

**The candidate.** Branch `claude/l8m-build` at `23ee73221d506f08d338a0ef4b444649029789fa`, eleven commits on
`fe273e90` (this closeout's commit follows it). Production commits: `682ea8cf` (the build), `635acbdf` (the
same-family review's repairs), `1b2ee224` (its recheck's N7), `a28e8451` (Codex's B2), `eaf06ae4` (SD-219); the rest
are tests and records. It realizes the
[detailing](../../workplans/active/SSDS-8.0-G2-L8M-DETAILING-DRAFT.md) readings R181-R192 at revision 6:
revision 4 as [closed](L8M-DETAILING-CLOSEOUT-1E3EDBEF.md) at `1e3edbef`, revision 5 applying SD-219 (item 134) to
R189, and revision 6 applying SD-220 (item 135) to R192's T1.

**What it builds.** One attention owner (`orchestrator/src/ssds/derivation/attention.py`) holds the `ssds-rules/3`
activation, the nine kinds and the three control families, S-19's table and effects, SD-210's counting and author
correction, SD-216's identities with condition onset, the persisting conditions, the held-head classification
Admission reads, and the resumption predicate. `Reports`, `Workflow`, `Briefing`, `Legality`, `authorize`, two engine
call sites, the schema's `content_ref`, the inspector and the Dispatcher's resume gate read it. On `/1` and `/2`
nothing changes but the two disclosed every-system changes (R191's `unfloored_failures`; the static schema member,
refused at step 1 outside `/3`).

## The checks

| Subject | GPT family (Codex Astra) | Same family (Claude subagent) |
|---|---|---|
| `fe273e90..8ff984a4` | — | [NO-PASS B1, B2](L8M-BUILD-REVIEW-8FF984A4-CLAUDE.md) |
| `8ff984a4..635acbdf` | — | [PASS](L8M-BUILD-RECHECK-635ACBDF-CLAUDE.md) |
| `fe273e90..1b2ee224`, the whole build | [NO-PASS: SERIOUS CHALLENGE SC1, B1, B2](L8M-BUILD-REVIEW-1B2EE224-CODEX.md) | — |
| `1b2ee224..eaf06ae4` | — | [NO-PASS B1 (a test's wrong expected actor)](L8M-BUILD-RECHECK-EAF06AE4-CLAUDE.md) |
| `1b2ee224..bdb4d064` | [NO-PASS B1; SC1 resolved, B2 and N1 closed](L8M-BUILD-RECHECK-BDB4D064-CODEX.md) | — |
| `bdb4d064..391c51f6` | [NO-PASS B1 (first signed `ANSWER` cells)](L8M-BUILD-RECHECK-391C51F6-CODEX.md) | [NO-PASS, the same B1](L8M-BUILD-RECHECK-391C51F6-CLAUDE.md) |
| `391c51f6..23ee7322` | [PASS](L8M-BUILD-RECHECK-23EE7322-CODEX.md) | the author's repair of that B1 and the notes, covered by the GPT-family PASS |

The repairs are recorded in the build notes and the commits. The rounds converged: each was on a narrower point than
the last, and every finding after the first two reviews was about test evidence, not production behaviour.

## Stakeholder decisions this build

- **Item 134, SD-219 (SC1):** a serious challenge bound to a task blocks its resumption whatever its `blocking` flag
  (Manual §15.1). The schema's acceptance of `serious: true, blocking: false` and `State.status1`'s reading of
  `blocking` alone are pre-existing every-system divergences, disclosed at L10.
- **Item 135, SD-220 (R192's T1):** the integrity and disagreement floors' cells are tested through the real step-3
  and step-7 owners on hand-built chains, with every outcome's effect; the disagreement floor's signed cells are owed
  at L10. Item 135 carries a dated correction of two coverage statements that were not yet true when it was decided.

## The regression

At `dafe950f`, the last commit before the test-and-record-only tip:
- the full SSDS orchestrator suite, 183 of 183 modules OK (`test_fitness`, which fails in a working tree holding the
  untracked `scratch-*` folders, passes in the clean clone);
- 47 mutants, R192's named readings and production mutants and every reviewer's, each killed by an assertion after
  its named tests passed unmutated, with no bytecode cache; the no-op control survives.

At `23ee7322`: the three L8m modules (131 tests), the 47 mutants again, the Core suites (13 modules, with network
access for the installed-product build), the protocol suite (435 tests, 3 skipped), `run_models.py --seeds`, release
state and `git diff --check`, all clean. On `/1` and `/2`, seven scenarios' obligations, readiness, inspector, briefs
and binding index are byte-identical to `fe273e90` (the goldens).

## What stays open

**Carried, as decided:**
- **to L9 (SD-218):** blocking suspension, re-suspension after an answer's loss, and new-attempt execution;
- **to a later §15.6 design round (SD-217):** the merge representation;
- **to L10:**
  - disclosures of both;
  - the signed disagreement-floor cells (SD-220);
  - the integrity kind's other codes, if one proves reachable through signed Admission;
  - SD-219's two pre-existing divergences;
  - the `/1` S-1 duplicate escalation attention;
  - R161/R166's challenge-route discrepancy;
  - the non-standing passing foreign `ABSORB`;
  - §15.6's annotation and upgrade;
  - a runtime cost qualification of onset and classification before any real ledger like `/3`;
- **elsewhere:** C39's Stage S round, L9, L10, F1 and final stakeholder acceptance.

R92, R145, R147 and F1 stay in force on `/1` and `/2`, the real shadow ledger included. No live ledger was touched.

**Evidence limits.** The checks reviewed the build at signed `/3` fixture boundaries. Agreement between the
reviewers and the tests does not qualify a production owner beyond them (DS-001).

## Scientific checks

- Findings: none scientific; no D1/D2 authority read or changed.
- Realized results: none produced or reviewed; the records are software review evidence, not gate evidence.
- Variants: none selected. The mutants are fault-injection discriminators, not candidates.
- Retention: unchanged in kind (the human decision, its content object by reference and its force, through the
  ledger and the inspector, §16.8).
