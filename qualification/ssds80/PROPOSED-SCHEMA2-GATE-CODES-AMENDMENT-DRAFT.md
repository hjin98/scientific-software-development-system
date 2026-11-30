# Proposed catalogue §8.4 supplement: schema-2 gate reason codes

Governing SSDP 7.2.1. **Unaccepted and unapplied.** This is wording for the S-43 / G2 revision 16 bounded
checks and stakeholder decision. No A-number, Manual change or production implementation is supplied.
Base `ccb4be30b3da6137f65d0bf03b7ce86af4f9f621`; catalogue blob `d79a2720bb13377871c58ba17ad27159a506e38f`.
The proposal's detailed meanings, discriminants, input bindings and unbuilt boundaries have one owner in
[Stage S batch 16, R43-1–R43-8](GATE-LIFT-STAGE-S-ROUND-SSDS-8.0.md#batch-16-schema-2-gate-reason-codes-s-43-proposed-2026-11-29).
Insert the following after §8.4's existing paragraph only if its checked text is accepted through revision 16.

## Proposed insertion

**Schema-2 additions (S-43).** The following five exact members extend the closed vocabulary of schema 2;
they are absent from schema 1. Other reviewed schema-2 reason members remain unchanged. Code membership
neither enables a producer nor authorizes a lifecycle operation. No historical refusal is rewritten or
re-adjudicated, and no host installation changes the schema/ruleset reading at a historical position.

| Member | Failing check and boundary |
|---|---|
| `REF_GATE_SHOWING` | Ordinary step 2, ACCEPT with either qualification: after successful named-head reconstruction, the material §13.5/§16.6 source projection changed between showing and held head. Require a newly shown, retained and signed core. Unrelated append without material projection change is not this failure; failed original reconstruction remains `REF_OBJECT`. |
| `OBLIGATION_GATE_EVIDENCE` | Ordinary step 7, UNQUALIFIED ACCEPT: required evidence is unavailable, disputed or stale. Preserve offending required-evidence identities and statuses; a prior failed relied-on basis premise remains step-6 `STALE_BASIS`. |
| `OBLIGATION_GATE_MISSING_RECORDS` | Ordinary step 7, UNQUALIFIED ACCEPT: an unresolved applicable exact-target root has effective class `MATERIAL_UNCERTAINTY` or `BLOCKER`. Use OPEN/DIRECT effective class including reclassification; conflicting dispositions of an originally excluding root retain that class. Retain GapRefs and target/class attribution. The other three classes alone do not trigger it. |
| `OBLIGATION_GATE_COVERAGE` | Ordinary step 7, UNQUALIFIED ACCEPT: unknown/incomplete classification coverage, uncovered sources, unresolved carry applicability or other unresolved conflicts. Retain source/root identities and causes separately. Empty known entries do not establish coverage; an applicable blocker alone does not imply this additional code. |
| `SCHEMA_POLICY` | S42-ADOPTION's lifecycle target-policy grammar validation step, after content reconstruction and before effect, on an otherwise supported adoption under the previous ruleset. Bad designation grammar or forbidden key presence under the target system grammar refuses adoption. Valid grammar passes only that check. Missing content, unsupported operation/system and malformed ledger record retain their own reference/version/schema failures. |

For the last row, the lifecycle check is unbuilt: Phase F milestone 7g is not ordinary Admission step 7.
Once built and qualified, carry the code in the lifecycle refusal diagnostic associated with the **submitted**
adoption identity, plus policy digest, target grammar and path/member detail; the refused adoption is never
admitted and the prior policy remains selected. Current `EntryInvalid` plain diagnostics are not a coded
ledger refusal. Local parse/genesis errors remain local. This row adds no ledger field/kind or diagnostic
transport implementation; the lifecycle owner must detail and qualify retention/transport before emission.
Schema-2 membership is fixed now; schema-1 operation cannot emit the new member. Existing unsupported and
unbuilt boundaries remain until their owners are implemented and qualified.

All five members are non-merit waits/refusals, excluded from `MERIT_CODES` and merit prefixes, and never end a
candidate. Preserve the all-reasons merit criterion, request-versus-record scope, never-lost salvage and
retained refusal bytes. At a reached ordinary step 7, report all independent UNQUALIFIED exclusions with
distinct codes and attributed identities; diagnostic ordering is not predicate precedence. Earlier failures
remain earlier failures. These additions impose no new ACCEPT-only check on REJECT and do not replace
`OBLIGATION_PREDICATE_UNMET`'s claimed-discharge meaning, `SCHEMA_RECORD`'s closed-record shape check or
`CONFORMANCE_RESULT` for a readable unanswered result slot. QUALIFIED stays capped at P and cannot discharge
the gate. No gap clearance/coverage/code overrides holder authority, required evidence, revision assessments,
standing adverse judgments, F1 or frozen-system restrictions.

## Application boundary

The insertion is the whole proposed delta; §8.3's order and the rest of §8.4 are unchanged. Both bounded checks
and stakeholder acceptance remain owed. Later integration must reconcile the exact reviewed schema-2 full
vocabulary and lifecycle carrier at their real owners; this five-member delta is not a replacement full list.
No ordinary acceptance route or runtime qualification follows from this document.
