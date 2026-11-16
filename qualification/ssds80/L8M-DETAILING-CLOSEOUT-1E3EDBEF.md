# L8m detailing closeout

**Detailed and checked by both families; not built.** SSDP 7.2.1, gate-lift plan revision 172 §4.10. Claude
(Anthropic family) wrote this AI-asserted closeout. It records the checks; it adds no PASS of its own, and it is not
stakeholder acceptance.

**The frozen draft.** The exact [draft](../../workplans/active/SSDS-8.0-G2-L8M-DETAILING-DRAFT.md), revision 4,
is at commit `1e3edbef8c4c49df1b14d4836f6adc215b7dbefb`:
- blob `db786a003e4a52dcff42090bce17958d712f3949`;
- SHA-256 `47f2e746d722552d8c17e6e780b18db5b78d8eedfb43991579851b9bf891c166`.

It is based on `c90581eb`. It realizes SD-210 to SD-216 (item 132) through G2 workplan revision 8's rows, and SD-217
and SD-218 (item 133). Its cycle readings are R181–R192. The draft's "Proposed" status line is historical; this record
gives its disposition.

## The checks

| Subject | GPT family (Codex Astra) | Same family (Claude subagent) |
|---|---|---|
| `c90581eb..75a9129b`, the first draft | [NO-PASS B1–B6](L8M-DETAILING-CHECK-75A9129B-CODEX.md) | [NO-PASS B1–B4](L8M-DETAILING-CHECK-75A9129B-CLAUDE.md) |
| `75a9129b..68ba14ed`, revision 1 and SD-217/218 | [NO-PASS B1, B2](L8M-DETAILING-RECHECK-68BA14ED-CODEX.md) | [NO-PASS B1, B2](L8M-DETAILING-RECHECK-68BA14ED-CLAUDE.md) |
| `68ba14ed..de98692e`, revision 2 | [NO-PASS B1](L8M-DETAILING-RECHECK-DE98692E-CODEX.md) | [NO-PASS B1](L8M-DETAILING-RECHECK-DE98692E-CLAUDE.md) |
| `de98692e..958065ea`, revision 3 | [PASS](L8M-DETAILING-RECHECK-958065EA-CODEX.md) | [NO-PASS B1, predating the interval](L8M-DETAILING-RECHECK-958065EA-CLAUDE.md) |
| `958065ea..1e3edbef`, revision 4 | [PASS](L8M-DETAILING-RECHECK-1E3EDBEF-CODEX.md) | the author's own code check of the step-1 site (below) |

No check raised a SERIOUS CHALLENGE. Each repair is recorded in the draft's revision sections.

The blocker count fell from round to round (6 and 4, then 2 and 2, then 1 and 1, then 0 and 1), and each finding
was on a different mechanism, so the rounds converged.

**Revision 4's same-family coverage.** The project's review allocation sends a small repair of a pre-existing
blocker to a code check, not another full same-family pass. Here the author confirmed the step-1 site in the code:
`record_problems(record, record_violations)` in `admission/engine.py`'s request validation loop. The author also
confirmed that `guarded_member`'s `offers` hook yields `SCHEMA_UNSUPPORTED`. Codex's PASS covers the same delta.

## Stakeholder decisions this cycle

- **Item 132 (SD-210 to SD-216):** the semantics, decided in the Stage S round.
- **Item 133 (SD-217, SD-218):** C49 and C50, both taken as recommended.
  - SD-217: the principal's merge record moves to a later §15.6 design round, and C-G5 is partly closed.
  - SD-218: L8m builds the resumption predicate and the resume gate, and blocking suspension goes to L9.

## What stays open

**Next is L8m's build** against R181–R192, with R192's tests, mutants and regression suites. None of that has run.
Until it is built:
- R92, R145 and R147 stay in force on every system;
- F1 and the real ledger are unchanged.

**Carried:**
- **to L9 (SD-218):** blocking suspension, re-suspension after an answer's loss, and new-attempt execution;
- **to a later §15.6 design round (SD-217):** the merge representation;
- **to L10:** disclosures of both, §15.6's annotation and upgrade, R161/R166's challenge-route discrepancy, the
  non-standing passing foreign `ABSORB`, and the `/1` S-1 duplicate escalation attention;
- **elsewhere:** C39's Stage S round, L9, L10, F1 and final stakeholder acceptance.

**Evidence limits.** These checks reviewed the specification. They did not review an implementation.
- The reviewers' probes observed baseline behaviour only. They ran real derivation, schema and signed `/3`
  Admission refusals, and existing tests (59 baseline tests, and one signed-Admission test).
- The design models passed 191 attention cases.
- No orchestrator code changed.

Agreement between the models and the reviewers does not qualify a production owner (DS-001).
