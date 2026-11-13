# L8h detailing re-check: revision 1 and the missing canonical-reference coverage

**Verdict: PASS**, within the brief's bounds: my ten notes, the revision-1 dispositions, and the five canonical owners I had not read. No Serious Challenge, no blocker. All ten notes are closed as dispositions in the draft. N8's feasibility probe is still owed before any build.

## Subject identity

| Item | Value |
|---|---|
| Subject | `workplans/active/SSDS-8.0-G2-L8H-DETAILING-DRAFT.md`, revision 1 (127 lines) |
| SHA-256 stated by the brief | `807b172741803c0eb6aa8d924a11ed11f1cf8b2f0773a7dbf0603dc329ce457a`. I could not check it: Read, Glob and Grep cannot hash. The coordinator says it checked the hashes directly. |
| Original candidate | `06aadc1a…`, archived at `qualification/ssds80/L8H-DETAILING-CANDIDATE-06AADC1A-CODEX.md`. I did not re-read the archive. |
| Baseline | `2d79e8d8…`, plan revision 153, SSDP 7.2.1. Authority for this re-check is SD-193 (Claude CLI reviews). |

## Canonical reference coverage (the gap is now closed)

I read the five owners at the exact paths the brief gave: `source/shared/references/architecture-and-design.md`, `workflow-and-workplans.md`, `specification-and-implementation.md`, `testing-and-validation.md` and `semantic-definition-and-traceability.md`.

None of them changes a decision or contradicts the revised draft. The points that bear on the draft:

- **Architecture-and-design (cycle freeze vs durable D3, delegated helpers, the handoff contents):** satisfied. R173–R180 are a cycle-scoped D4 reading of an accepted register row. Helpers and their placement stay delegated, and no Manual or durable D3 mutation is claimed.
- **Workflow-and-workplans (out-of-matrix pass, open blockers kept visible, no inherited conclusions):** satisfied. My first review's out-of-matrix pass produced N1–N10, and revision 1 keeps every unexecuted prerequisite open: P4, the Codex/Claude checks, L8m, L8n and C39.
- **Testing-and-validation:**
  - *Proxy-proof real-owner boundaries:* satisfied by R179/R180. Absorption or adoption is excluded as a qualifying route, and seeded fixtures that only contain `newer` cannot qualify the missing producer.
  - *An unavailable real-owner boundary is unavailable/blocking:* satisfied. N8 is required and still pending.
  - *Discriminating counterfactuals, and no double-counting:* satisfied by N6 and N10.
- **Specification-and-implementation (outcomes such as refused / not derived / answered must not be conflated):** satisfied. R177 and R178 now name `OBLIGATION_NOT_DERIVED`, the consumed key, and "admitted but answers nothing" as separate outcomes.
- **Semantic-definition-and-traceability:**
  - *Imported-result hypotheses are discharged or propagated:* R175 carries SD-128's predicate and its recorded limitations without strengthening them.
  - *Default binding:* `reconsult_after` being unset means there is no age trigger, which is the parser-owned D4 default.
  - *Typed namespaces:* local revision, producer revision and Git commit stay distinct types.

**One minor representation note (R1, not blocking):** the draft's "Initial Claude-note dispositions" section and its review-status prose (lines 5, 110, 114–126) are review history. When the draft is inserted into plan §4.10, the workflow owner's no-amendment-replay rule applies. Keep only the governing readings and their disclosures, and route the disposition history to the review record.

## Note dispositions

| Note | Revision 1 | Assessment |
|---|---|---|
| N1 | Keeps the literal latest-observation reading (R177, lines 61–63; test 1). It discloses and tests three consequences: the advisory retires, an in-flight answer meets `OBLIGATION_NOT_DERIVED`, and the stable id is re-derived if no answer was admitted. Old imports do not flap. | **Closed.** My first review allowed this reading if disclosed. The UNQUALIFIED-filter alternative is not presented as accepted authority. |
| N2 | R174's "F1 boundary disclosure" (line 37) and L10: a known §10.3 boundary that is not qualified. L8h qualifies the shadow composition only. No composition flag, no weakening of F1, no real-ledger read, no absence inferred from tracked files. | **Closed for L8h.** See the owner check below. |
| N3/N4 | Line 63 discloses that an unaccepted producer tip retires the advisory. Line 69 discloses that an admitted AMEND consumes the key even if its effect is later refused or fenced. No restoration chain and no S-1 held chain are added; a distinct newer triple is a new decision (test 4). | **Closed.** This matches the settled model's answered-key semantics, with no drift toward S-1. |
| N5 | Line 61: the family derives in both admitted states and frames. A frame is a pure preview (no external read, append or task), and Admission decides answerability at the actual held head (test 1). | **Closed.** Consistent with Legality reading `w.obligations` at the head (`legality.py:83`, `legality.py:227-230`). |
| N6 | R180, line 85, names all three partial builds: the guard kept while the producer emits `newer`; no consumer after producer plus lift; no producer while the consumer is built. Each must be killed on the real source-to-record-to-decision path. | **Closed.** Test 8 still says only "missing narrow guard", but R180 is the binding statement, so this is cosmetic. |
| N7 | R178, line 71: "condition-keyed", using the same generic `Conformance.bound`/`issued_obligation` fallback and no fence-only selector. | **Closed.** |
| N8 | R180, line 87: a pre-build feasibility probe of both ordinary integrating Admissions on the unchanged parent is required and pending. A concrete failure goes to its real owner before any dependent work. | **Closed as a disposition; the check itself is open.** I have not counted it as executed. No build until it returns a result or a concrete blocker is reconciled. |
| N9 | R180, line 87: the final report must disposition both Phase G step 8 disclosures, separating shadow-qualified closure from the deferred human AMEND, attention-answer and F1 limits. | **Closed.** |
| N10 | "Parent discrimination" paragraph, line 102: the pin-moved case discriminates the local-triple filter, not the comparison. The revision-namespace and scope-only mutant is kept and not double-counted. | **Closed.** |

## N2 owner check (as the brief asked)

The relevant parents are Manual §10.3 ("A ready obligation whose every answer Admission must refuse is a defect") and the F1 boundary (`engine.py:141-167`, `engine.py:1812`).

The plan already has an accepted precedent with the same structure: R148 (plan lines 5583–5591). There, the investigator step is ready on every ledger, F1 refuses its answers on `ssdp-shadow-3`, and the known deviation is disclosed rather than blocking.

L8h claims no real-ledger capability. Its RECONSULT is a Dispatcher-held mechanical obligation (not a task) that blocks nothing. The only causal route to a stranded obligation is a git-pinned EXTERNAL subject on an F1-composed ledger. I have no evidence that such content exists, and I did not look for it, so treating it as speculative is correct.

I find no coherent parent that requires immediate blocking. Resolving the boundary before any production claim belongs to the owner of the real-composition qualification: L10's disclosures, and the stakeholder under plan §8 for any widening of F1. That is where revision 1 routes it.

## Findings

- **Serious Challenge:** none.
- **Blockers:** none.
- **Open notes:** R1 (representation, at insertion) only.

## Evidence

- **Inspected:** draft revision 1 in full; the five canonical owners in full; plan R148 (lines 5583–5591). The Legality and F1 anchors I cite above come from my first review and were not re-read.
- **Executed:** nothing. No test, model, mutant, P4 feasibility probe or hash check ran, and no pass is claimed for any of them.
- **Still owed before a build:**
  - N8's feasibility result;
  - every focused, affected and final test in tests 1–8, all unexecuted;
  - complete inherited regression and the snapshot/frozen-profile checks.
- **Remaining dependencies:** L8m (attention answers), L8n/SD-189 (no-plan human AMEND), C39, L8i–L8l, L9, and L10's disclosures, exit Review and stakeholder acceptance. This re-check authorizes no plan insertion, build, real-ledger access, campaign or push.
- **Tools:** no material findings, beyond the inability to hash.
- **PEM:** not activated. The coordinator's stated basis was taken as data; I did not resolve or change it.

## Scientific scope

No scientific results were realized, and there was no human scientific gate and no scientific variant search. This was a deterministic review of a software contract, so no scientific null envelope or variant lineage was triggered.
