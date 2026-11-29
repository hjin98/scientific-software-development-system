Verbatim report of the Claude (Opus 5.5, Anthropic family) cross-family check of codex/7b0-slice2-detailing at 158ca661; NO-PASS on B1, B2; ruling on C-7b0s2-1. AI-asserted.

# Claude-family check of 7b-0 slice 2 detailing draft `158ca661`

Governing SSDP 7.2.1. Independent Claude-family (Opus 5.5) cross-family check of Codex's D3->D4 detailing draft
`workplans/active/SSDS-8.0-G2-7B0-SLICE2-DETAILING-DRAFT.md` (blob `130d7eaf`, 676 lines), commit `158ca661` on
`codex/7b0-slice2-detailing`, base `e5383ffe`. Read-only clone `/tmp/claude-1000/check-7b0s2`; nothing committed.
Governing semantics and code were reconstructed first (Manual/catalogue §13.5, §13.6, §16.6; A14 decided form and
§27.2 paragraph; SD-255..SD-278; S-34, S-37, S-38; the models' `slot_shape`/`roots`/`covered`; D01 R1-R5, G01-G18;
`gate_core.py`, `engine.py`, `schema.py`, `state.py`, `support.py`, `workflow.py`, `attention.py`, `briefing.py`,
`history.py`); Codex's report and evidence were read afterwards. All bound blobs in draft §2 match `e5383ffe`.

## SERIOUS CHALLENGE

None. A14 as applied, SD-261, SD-262 and SD-272 are mutually consistent on every point this draft concretizes. The
catalogue's unnamed `GapRef` and "proposed"/"this draft" leftovers are the known wording residue the decided form
records; they do not make the accepted rule contradictory or unrealizable.

## Verdict: NO-PASS

Two blockers, both local repairs. The rest of the draft is faithful: the unanswered-versus-malformed boundary,
all-result duty, finite P(H,T), witnesses and exemption, the two clearance routes and who may clear, the §16.6
three-term exclusion with unknown coverage separate, old-schema non-re-adjudication, REJECT's SD-258 scope, the 2a/2b
order and the cell accounting all match their owners.

## Blockers

### B1. The /1 `roots` row leaves the RECLASSIFY tip's state undefined where the exclusion reads it

- **Where:** draft l.294 (`roots`: `applicability: DIRECT|CARRY|NOT_APPLICABLE, effective_class: Class|null,
  state: OPEN|RESOLVED|CONFLICT|CARRY`), l.342 and l.396 ("U unresolved applicable MATERIAL_UNCERTAINTY or BLOCKER"),
  tests A06 l.435, A08 l.437, A09 l.438.
- **Source text:** catalogue §16.6: "Let `classes(H,T)` be the effective classes of **unresolved applicable** roots";
  catalogue §13.5: "`RECLASSIFY` replaces the class for that target only and retains the original class and asserter
  in history ... A resolution may carry an old root to a new exact triple by `RECLASSIFY`, or judge it
  `NOT_APPLICABLE` there". The model (`missing_records_gl.py` `roots`, l.237-240) keeps a RECLASSIFY tip as a live
  root whose value is the new class, while RECOVERED alone becomes `RESOLVED`.
- **Defect:** the draft never maps a tip's action to `state`/`applicability`/`effective_class`. A builder may label a
  RECLASSIFY tip `RESOLVED` (it is a resolution). The exclusion then reads only unresolved roots and drops it, so an
  upward reclassification (NON_MATERIAL_LIMITATION to BLOCKER), or a carried root reclassified as BLOCKER at the new
  triple, stops excluding UNQUALIFIED ACCEPT. That grants relief A14 withholds. No planned cell discriminates it: A06
  only says the actions "act only on named root and T", and A09 is single-root five-class without dispositions.
- **Repair:** state the mapping in §4. For an effective RECLASSIFY tip: `state` OPEN (unresolved), `effective_class`
  the new class, and for carry `applicability` becomes DIRECT at T. For RECOVERED: RESOLVED with null class. For
  NOT_APPLICABLE: NOT_APPLICABLE with null class. With no effective tip: the original class, or for carry
  CARRY/unscreened (unknown coverage). Incompatible tips give CONFLICT, which keeps the original excluding class. Say
  that the §6 code `OBLIGATION_GATE_MISSING_RECORDS` reads `effective_class` of OPEN applicable roots. Add owned A09/A08
  contrasts at real owners: an upward RECLASSIFY excludes U; a downward one lifts only the class term; a carried root
  RECLASSIFIED as BLOCKER at the new T excludes; carry NOT_APPLICABLE clears only coverage for that root; RECLASSIFY
  versus RECOVERED tips conflict.

### B2. The schema-2 transition's code inventory omits the record-envelope discriminator and the other schema-1 producers

- **Where:** draft l.106-111 ("The entry effect selects schema 2 for subsequent new records/entries ... A late new
  schema-1 request after activation cannot evade the slot duty"), l.113-116 ("Base `ledger/schema.py` only reads
  schema 1; Admission constructs entries with literal `schema: 1`, and `History.checkpoint_key` also uses the schema
  constant. 2a must route these through the in-force schema ..."), l.103-105 (the declaration "must be complete over
  the actual old/new schema diff, including the schema discriminator"), l.559-561 (affected families).
- **Source text and code:** Manual §3.6: "A system version declares the ledger schema versions it reads ... Any change
  to a kind, field or enumeration is a new schema version adopted by `SCHEMA_MIGRATION`". At the base, every **record**
  envelope is checked by `ledger/schema.py:657` (`"schema": lambda v: v == SCHEMA_VERSION`). Schema-1 records and
  entries are built literally, beyond Admission and checkpoint keys, in `dispatcher/realize.py:337` (REALIZATION),
  `dispatcher/checks.py:189` (CHECK_EXECUTION), `dispatcher/consult.py:114` (EXTERNAL_CONSULTATION),
  `derivation/extension.py:86` (the trial integration entry), `derivation/offers.py:36` (via the constant) and
  `admission/genesis.py:333/428`.
- **Defect:** the draft says new records select schema 2, but it never states the per-record `schema` member's rule
  after activation. Must a new record carry 2? Is a post-activation record carrying `schema: 1` refused, and with
  which code, or read under schema 2? "Cannot evade" names the goal but not the encoding. Meanwhile 2a's inventory
  and §9's affected families leave out the Dispatcher and the derivation trial entry. Those producers would then emit
  schema-1 records on a migrated fixture. Depending on the unstated rule, they are either refused (breaking the
  realization and evidence paths the slice-3 consumer cells need) or admitted under the old reading. Admitting a
  post-activation schema-1 `TASK_RESULT` under schema-1 rules is exactly the slot-duty bypass SD-261 forbids.
- **Repair:** in §3.1, state the closed rule for the envelope `schema` member at and after the activating position:
  the value a new record and entry must carry; how a post-activation record or request carrying 1 is treated, with
  its step-1 code (for example `SCHEMA_UNSUPPORTED`), including a `TASK_RESULT`; and that historical records keep
  their own value under the per-position reader. List every literal or constant schema producer above in 2a, add
  Dispatcher producers and the derivation trial entry to §9's families, and add the post-activation schema-1
  `TASK_RESULT` and REALIZATION contrasts to A01.

## Notes

- **N1 (A14 "Before build" ordering).** A14's accepted text says "Before build: ... freeze 7b-0's actual schema,
  reason codes, policy-qualified review and human routes, population query, retained-core form, witness enumeration
  and real-owner cases". The draft offers the /1 contract "for review/freeze with 2a" (l.248) and freezes it at 2a.3
  (l.422), after 2a.1/2a.2 are built. Say that acceptance of this detailing freezes those items. 2a.3 then only
  verifies the adapters against the built readers, and any member change goes back to detailing review. Not a
  blocker: the member set is already fixed in §4, and 2a.3 blocks on any missing adapter.
- **N2 (slice-1 N1/N2 timing).** The carried note says to add N1's sole-guard trajectory "before slice 2". The draft
  makes N1 "Mandatory before 2b closure" and lists N1/N2 in the 2b row (l.423, l.473). Neither depends on the source,
  so put both in 2a.1 and qualify them before any ACCEPT stop is lifted. The N1 design itself is sound: `change` not
  None, `one is None`, `authorized(...)` with empty `checks` (`engine.py` ~l.1563, l.1884, l.1929), so the l.877
  final call is the only guard, and the mutant must change admission or effect.
- **N3 (C-7b0s2-1's blocking scope).** l.37-46 says prerequisites block "their dependent build/closure", but 2a.1's
  exit "Complete §1's register/detailing decisions" (l.420) can be read as C-7b0s2-1 blocking all of 2a. State that
  it blocks only the distinct-stakeholder leg and A07's stakeholder subcell. Undecided, that leg is disclosed as
  waiting: A14 allows "or disclose that member as waiting", and the owner leg plus the review route still close A07.
- **N4 (`context.system` and the cache).** `context` takes `History.checkpoint_key`'s `system`, which is
  `DERIVATION_VERSION` (`ssds-derivation/19`), into the signed core (l.268). Exact H0 reconstruction then fails for a
  pending showing across the cache bump §9 requires (l.556). That conflicts with "no re-signing merely because a
  cache implementation changed". The failure is conservative, since ACCEPT is refused. Either say that a pending
  showing is re-shown after a derivation-version change, or keep the cache identity out of reconstruction equality.
- **N5 (digest-string selection).** §3.2 forbids "generic scans of every digest-shaped string as semantic edges"
  for P(H,T), and A04 tests for that. But the `disclosures` selector `selected-records-and-reachable-citations/1` is
  the base `_record_refs`, which scans every `sha256:` string (`gate_core.py` l.181-194), and §4 keeps it. Say which
  selector keeps the scan. Over-inclusion is conservative in both places.
- **N6 (`PEM_UNAVAILABLE`).** Revision 14 (`995bad68`, reconciliation 2 and "Effect on older rows") reads
  `{none: PEM_UNAVAILABLE}` on `missing_records` as a schema refusal. The draft agrees only implicitly: its general
  NONE row lists exactly the three `GENERAL_NONE_REASONS`, and "unknown ... enum" goes to SCHEMA_RECORD. Name it
  explicitly in the §3.1 table and as an A01/A02 negative. Otherwise the draft is consistent with revision 14 on the
  boundary, the human route's built and unbuilt parts, `READ`/no `MIGRATE`, the migration position as the old/new
  divide, and the unchanged §4.3 minimum. Revision 14 has no reason-code members, so the draft's "supplementary
  disposition before build" path (l.403-404) is the one that applies to the four starred codes. They are properly
  routed through F6/Stage S and are not self-adopted.
- **N7 (PEM wording).** "matching local `origin/main`" (l.615) is true of Codex's clone, whose origin is the local
  repository. In the main repository, local `main` is `af02a1ac` (SD-144), while `origin/main` is `af045575` and is
  not its descendant. Say "local `main` (SD-144)".
- **N8 (consumer fixtures).** §8's 2b and slice-3 trajectories need the schema-2 migration and a typed slot on every
  post-activation `TASK_RESULT` in those fixtures (revision 14's "Reach" flag). Say so in §8, so that no cell is kept
  on schema 1 to stay green.
- **N9 (minor).** A06 could add the Manual's named non-dischargers as explicit negatives: principal, peer implementer
  and later empty result. They are covered by the independence and route rules but are not listed.

## Ruling on C-7b0s2-1

**Genuinely new at D4. It is not settled elsewhere and does not reopen SD-262 or SD-272.** SD-272 settles the rule
only: "policy authorizes both; acting without a policy entry would be a separate decision". Neither SD-262 (C76 A
with C), the catalogue's human-route content contract nor Manual §13.5 names an encoding. At the base, `Policy.parse`
(`derivation/state.py` l.191-192) closes `[domains.<D>]` to `owner, adjudicators, acceptors, required_judgments,
gates, gate_holders, evidence, claim_owner, humans, unattested_agents, cutover_holders, reconstruction_minimum`. None
of these designates a stakeholder:

- `humans` feeds the SD-48 owner exception and route eligibility.
- `adjudicators` feeds ADJUDICATE routing.
- `acceptors` feeds acceptance qualification.
- `gate_holders` is excluded by A14 itself ("holding the gate alone confers no such authority").

Catalogue §25.3's "product-scope owner" is a different designation and is unbuilt: `PRODUCT_SCOPE_ACCEPTANCE` is
refused `SCHEMA_UNSUPPORTED` at `admission/authorize.py` l.146. Reusing any of these keys would be "a convenient
existing code with a different meaning", which the draft rightly forbids. A new key in the closed policy grammar has
gone through Stage S and the register before (R156 `cutover_holders`, SD-273 `[domains.plan] acceptors`), so routing
it to the policy/register owner and the stakeholder is right.

**The proposed default, an empty list, is safe.** It fails closed, matches SD-272's conservative reading, and needs
no wildcard or class form. A14 makes the absence of an eligible human a visible wait. It blocks nothing but the
distinct-stakeholder leg: the domain-owner leg and the review route are unaffected, and the A14 end-to-end
demonstration can go through the owner or disclose the member as waiting. Two conditions for the owner:

- Policy parsing on `/1`-`/3` must keep refusing, or treat as inert, the new key (frozen old systems, SD-229/SD-259).
- The draft's §7 should not let C-7b0s2-1 gate all of 2a (N3).

## Not checked

- Ran no model: neither `cases_gl_missing_records.py` nor `run_models.py`.
- Ran no suite beyond the slice-1 baseline module. In particular, I did not run the human `ANSWER` content-ref path
  on `/4`, the 11 consumer cells or any mutant.
- Read integration design revision 18 and the gate-lift plan only where cited (end 9 is confirmed built:
  `items.py` l.335, `history.py` l.78-85). I did not reconcile I1/I6/I12 text line by line.
- Checked D01 §5's four L9d/7a subcells and the PG12-Q/L9g rebinding only for presence and consistency, not against
  their owners' records.
- Read revision 14 only for its added rows and reconciliations, not its whole text; I did not check its acceptance
  state beyond "proposed".
- Did not verify the bundle, Manual §§21.4/22.3-22.4/27 beyond §27.2, catalogue §§3.4/8.4 in full, or the 7a fixture
  internals behind §8's subcells.
- Did not judge the scientific adequacy of any future core.

## Probes

- `cat /proc/loadavg`: 1.38 / 1.37 / 1.13 before cloning, 1.20 / 1.31 / 1.19 before the test. One process at a time.
- `git diff --check e5383ffe` on the clone: clean (rc 0). One file changed (676 insertions). It ends with a single
  newline. 149 lines exceed 120 characters, all table rows, as in sibling workplans.
- From `orchestrator/`: `PYTHONPATH=src /tmp/claude-1000/ssds-runtime-20261115/bin/python -B -m unittest
  tests.ssds.test_gate_producer_slice1`. Result: 21 tests OK in 15.8 s, which reproduces the author's baseline. This
  shows only that the unchanged slice-1 module passes.
- Recounted the gate cells by `grep expectedFailure` over the five files: 3 + 2 + 2 + 2 + 2 = 11. The class and
  method locators match draft §8, and the four 7b-iv methods match SD-265's two boundary-probe families in D1/D2. The
  4-in-2b / 7-at-3 split is sound.
- Verified the code claims at the base:
  - `gate_core.py`: the five pinned selectors, the ten `DISCLOSURE_SLOTS`, the preview row shapes, and `predecessor`
    `{selection, history, nested_subject_only_cause}`.
  - `_ACCEPTED`/`_BOUNDARY_KINDS`: F1 is frozen before `GATE_DECISION`, `TASK_RESULT` and `HUMAN_DECISION`.
  - The ACCEPT stops in `validate` (l.1272-1277) and `gated` (l.2455).
  - `gate_reject_salvage_codes`, which searches historical triple existence for REJECT (S-34 C73 A; N3 correct, no
    code repair needed).
  - The `eligible_gate_decisions` `/4` holder guard; the `gterm` P cap.
  - `Briefing.required_evidence`' closed row; `Presented.head`; `Checkpoint`/`RetirementStatement.to_json`;
    `Run = (subject, event)`.
  - `CONTENT_REF` and the `HUMAN_DECISION` `content_ref = {digest}`; `content_ref_problems` and `referenced_objects`.
  - `record_violations`' ACCEPT+INADEQUATE refusal; `REASONS`/`MERIT_CODES`. Every non-starred code exists; the
    four starred codes are absent.
  - `_was_current` (F-REVAL-1 `/4`); cache `ssds-derivation/19`; N7's `gate_preview(w, g, {})` with standing-only
    basis.

## Required answers

1. **Material findings:** B1 (RECLASSIFY's root state is unmapped where the U exclusion reads it, which can drop an
   excluding class) and B2 (the schema-2 per-record discriminator rule and the non-Admission schema-1 producers are
   unspecified, which can break the consumer paths or open a slot-duty bypass). Notes N1-N9. C-7b0s2-1 is genuinely
   new and safe as proposed.
2. **Realized results or gate evidence:** this review read code, documents and model definitions, and ran one
   synthetic regression module (21 OK) and a whitespace check. No scientific results were produced, run or reviewed,
   and no gate evidence was prepared. Null envelope: examined the bound A14/SD/S-34..S-38/D01 owners, the named
   production code and the disclosed test bodies. Unexamined: model execution, the human `ANSWER` path at run time,
   consumer and mutant execution, scale, real ledgers and scientific adequacy. Materiality means an omission that
   could grant relief, hide uncertainty, suppress a veto, mutate history or falsely close a cell.
3. **Variants:** none. One candidate (`158ca661`) was reviewed. No alternative implementations, analyses or
   parameters were evaluated or selected.
