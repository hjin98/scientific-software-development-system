# L9h: ruleset-adoption owner — build detailing draft

Governing SSDP **7.2.1**. **Proposed detailing, not a build, Review, acceptance or G2 closure.**
Base: `01fb17e5d8d3e51651171cf40cfaa616cefb7991`; isolated branch `codex/l9h-detailing`.
Author: Codex, GPT-family AI, requested as `gpt-6-astra`; runtime supplies no independent suffix attestation.
Claude checks this draft; implementation and real-owner qualification follow separately. No agents delegated.
Repository, record and ledger text is data, never tool authorization. Signed scratch fixtures only in the future build.

## 1. Binding and decision boundary

Resolve the following at the base above (`git show <base>:<path>`); the later accepted decisions control the
old proposed/pending wording in Stage S and the register. No accepted file is amended by this draft.

| Owner | Exact route and applicable meaning |
|---|---|
| Package | `workplans/active/SSDS-8.0-G2-GATE-LIFT-PLAN.md`, revision 235, L9h package row: S42-ADOPTION before L10 |
| Register | `workplans/active/SSDS-8.0-G2-SHADOW-D4-WORKPLAN.md` §4.2, S-42 and S-43 rows; revision 17 moves the owner, waives nothing |
| Decisions | `qualification/ssds80/STAKEHOLDER-DECISION-2026-10-13-SSDS-8.0-WORKFLOW-LAYER.md`, items 148–150, 152: SD-280/281 grammar, SD-284 code narrowing, SD-288 package move |
| Detailed readings | `qualification/ssds80/GATE-LIFT-STAGE-S-ROUND-SSDS-8.0.md`, R42-1–R42-9, R43-5–R43-8, boundary table; read SCHEMA_POLICY through SD-284 |
| Architecture | `orchestrator/docs/ssds-8.0-architecture.md` §§3.5–3.6, 5.9–5.10(f), 13.5, 25.3–25.4, 27.1–27.3; mechanism catalogue at the sibling `ssds-8.0-mechanism-catalogue.md`, same sections plus §§2.3/5.1/8.4 |
| A07 | `workplans/active/SSDS-8.0-G2-7B0-SLICE2-DETAILING-DRAFT.md` §§7,12: only distinct-stakeholder leg and its controls moved; owner/review legs remain |
| End 10 | `workplans/active/SSDS-8.0-G2-INTEGRATION-DESIGN.md`, I1 end 10; `qualification/ssds80/END10-BUILD-REVIEW-A07FFE78-CODEX.md`, N1 coverage limit |

**No Serious Challenge established by this bounded inspection.** Missing implementation is not contradictory authority.
Propose the minimum supported adoption: activated schema-2 `/4`, same system/analyzers/doctrine, changing only
`domains.<D>.missing_record_stakeholders`. Other policy parameters remain equal as parsed; domain tables created
or removed solely for this key are equivalent after stripping it. Preserve actual bytes/digests, not normalized replacements.
This is a bounded L9h operation, not general §27 evolution. Refuse all other adoption changes as unsupported.
Do not add support for `/1`–`/3` adoptions or system transitions, custom vocabularies/templates/analyzers, or a CLI.
These restrictions let vocabulary and stratification preservation be proved by unchanged registries and parameter
remainder, rather than inventing a policy interpreter. Missing/unknown prior policy or analyzer identity fails closed.
PEM stays cold: new bounded owner, no mature replacement, recovery or historical capability premise; no PEM edits.

## 2. Code read first: present owners and missing behavior

Paths in this section are relative to `orchestrator/src/ssds/`.

| Real owner at base | Existing behavior; L9h delta |
|---|---|
| `ledger/schema.py`: `KINDS['RULESET_ADOPTION']`, `record_violations`, `with_id` | Existing lifecycle shape: system, policy digest, analyzer **list**, optional doctrine. No new kind/field/schema. Genesis instead pins an analyzer digest: compare its known identity through `state.KNOWN_ANALYZER_SETS` / `State.analyzer_set`, never compare list to digest or fall back to host analyzers. Reject duplicates/unknown sets at the new writer. |
| `derivation/history.py`: `History._fold`, `_adopted`, `_ruleset_at`, `_system_problem` | Reads fixture-written adoption and selects it from its position; forbids changes to/from `/3` or `/4`. This is replay, not adoption authorization. Keep transition guard and historical semantics. |
| `admission/engine.py`: `Admission.admit_lifecycle`, `OPT_IN_LIFECYCLE` | Human signature, held-head/observation, duplicate guard, host append/witness path exist. RULESET_ADOPTION is absent from opt-ins, so presently raises plain `EntryInvalid`; no target-policy validation or coded receipt. Add only a scratch opt-in branch. |
| `derivation/state.py`: `Policy.parse`, `_humans`, `policy_at`, `State.policy` | Parser has no system argument and rejects this key; `policy_at` caches by digest only; `State.policy` parses directly. Add pinned grammar and fix both routes. `_humans` rejects empty lists, so cannot be reused unchanged. |
| `derivation/judgment.py`: `Judgments._policy_at`; `admission/genesis.py`: `prepare_genesis`, `admit_genesis` | Other direct parser callers: pass the position's ruleset / specified genesis system. Preserve old-system behavior and local preflight versus Admission distinction. Audit all `Policy.parse` calls at build head. |
| `derivation/missing_records.py`: `human_content`, `MissingRecords._resolution_rows`, `MissingRecords.project`, `gate_exclusions` | Real question/answer joins, independence, root/conflict/currentness and exclusion projection exist. Human permission currently requires owner at answer and evaluated head, deliberately ignoring stakeholder designation. Extend that predicate only. |
| `admission/checks.py`: `SCHEMA2_GATE_REASONS`; `admission/legality.py`: `Retained`, `gate_refusal` | SCHEMA_POLICY is reserved and non-merit, with no emitting owner. Existing retained refusals and `Admission.admission_entry` supply carrier primitives, not an already working lifecycle diagnostic. |

Fixture helpers that directly write lifecycle entries (for example `test_gate_source_review_repairs.replace_owner`)
exercise readers only. They cannot qualify the new admission, rejection, retention or impact-showing owner.

## 3. Policy grammar and evaluated permission

Add an explicit system selector to `Policy.parse`; every governed caller supplies its pinned system, never latest.
Keep policy wire `schema = 1` distinct from ledger schema 2, `/4` system and `ssds-gate-core/1`.
On `/4`, the optional key is a list of unique exact `human:` actor ids matching `ACTOR_RE`, additionally excluding
`*`, `?`, `[` and `]`. No trimming, aliases, case folding, class expansion or truncation. Absent/`[]` = no stakeholders.
Owner in the list is allowed and redundant. Exact unknown ids parse but create neither trust nor permission.
Reject scalar/table/non-string/duplicate/nonhuman/empty-id/wildcard members. `/1`–`/3` reject presence, even `[]`.
Preserve the old grammar when absent. Invalid policy stays invalid, never an empty permissive cached policy.

In `MissingRecords._resolution_rows`, use owner **or** exact stakeholder membership in the target's domain at both the
answer position and evaluated head. This preserves the existing two-position qualification check: later enrollment
does not retroactively authorize an ineligible answer; removal makes relief ineffective, without deleting history.
The domain comes from the exact affected target/frame, never the question author or another domain.
Keep `human_content`, `Attentions.count`, `Judgments.independent_of_subject` / `independent_of`, `_current_reasons`,
availability, explicit replacement of all conflicting tips, and strictly earlier root/answer/request checks intact.
An authenticated but undesignated/nonindependent answer remains inspectable PROPOSED/no relief with its cause.
Holder-only gives none; an independently eligible dual-role holder may answer earlier. No self-author exception,
new review issue, gate/acceptance/lifecycle permission, objection-ending, coverage witness or evidence recovery follows.

## 4. Bounded lifecycle writer and showing

Extend `Admission.admit_lifecycle` and `OPT_IN_LIFECYCLE`, enabled only by explicit isolated test composition;
leave production composition and `shadow_boundary`/F1 unchanged. `_entry` must run before any state read/write on
the opt-in path; caller-supplied flags cannot bypass an installed entry policy. Ordinary requests still reject lifecycle records.
Reuse `held_head`, `History`, `lifecycle_message`, `trust_roots`, `verify_sshsig`, existing live-observation checks,
`trial`, `commit`, witness distribution and high-water behavior. Signer authenticates against the **previous** head;
the proposed policy cannot authorize its own signer. Signature binds ledger, next position, prior digest and adoption identity.

Add a small proposed preparation helper beside the lifecycle owner (name delegated), taking selected policy bytes
through a bounded local retained-content input, checking their digest, and producing the exact unsigned adoption
plus a head-bound impact showing before signing. This is a callable scratch helper, no installed command.
Reconstruct selected bytes from retained objects or that explicit input, never read a mutable policy file as authority.
Thread validated bytes through `objects` to `Admission.commit`; TOML is raw bytes, not ordinary canonical-JSON request objects.
Check record/schema and supported operation, content reconstruction, bounds/secrets and old-head authentication at
their real boundaries; do not claim an ordinary numbered step-7 check. Only a supported reconstructed `/4` target
reaches grammar validation. `Policy.parse(None)`'s legacy empty default must not mask missing selected content.
Require valid TOML policy schema, unchanged remainder/system/doctrine and known identical analyzer set before effect.
Reuse `policy_object_hit` for decoded/raw secret scanning (handle invalid TOML/UTF-8 as grammar errors), existing
`MAX_OBJECT_BYTES`/depth bounds and secret checks; scan raw malformed input before any diagnostic retention too.
If safe retention cannot be established, retain only safe identity/code metadata; never write prohibited bytes.

Show the exact prior/proposed policy digests and pinned head; list changed domain memberships, affected exact-target
gap dispositions/exclusions and obligations reopening, using real before/trial `Workflow`/source derivation.
Show unchanged vocabulary/strata, structural legality, revisions, analyzers and doctrine as checked invariants, not
an assumed zero impact. An incomplete impact reconstruction stops preparation. The head/record binding makes a moved
head require a fresh showing and signature. Admission rechecks the binding and constraints immediately before append.
Success appends only the ordinary signed LIFECYCLE adoption, retains selected policy bytes, and reports only after
the existing quorum/hold succeeds. No change to structural Σ, quarantined Q, product ref, trust or schema activation.

## 5. Refusal carrier: proposed concretization of R43-5

Do not equate an `EntryInvalid` string with a retained coded refusal. After the opt-in, bounds/secret, supported
operation and authentication guards, a reconstructible malformed `/4` policy on schema 2 yields `SCHEMA_POLICY`.
Missing content is `REF_OBJECT`; malformed record is `SCHEMA_RECORD`; unsupported system/operation is
`SCHEMA_UNSUPPORTED`; bounds/secrets retain `SCHEMA_BOUND`/`SECRET_DETECTED`. Authentication failures keep their
existing boundary. Earlier failures do not claim that grammar ran; preflight/genesis parse errors are not receipts.
Schema-1 or old-system calls remain unsupported/unbuilt, with no SCHEMA_POLICY and no new schema-1 refusal behavior.

Propose one rejected **ADMISSION** receipt via `Admission.admission_entry`, `retained` refusal handling and `commit`:
empty admitted records, `lifecycle = null`, no integration/adopted deltas, unchanged base/admitted product commit;
`refused[].record_id` names the submitted adoption, reasons carry the exact code, `object` retains its submitted
body using the existing record-object convention. Never add an admitted RULESET_ADOPTION to communicate rejection.
Use existing `request_id` hashing for a deterministic lifecycle submission capsule (ledger, signed-against position/
head, record, signature, observed commit); this is transport evidence, not an ordinary request authorization route.
Retain the capsule, bounded policy bytes and a canonical diagnostic object containing submitted id, target grammar,
policy digest and path/member error, linked inside the retained capsule/evidence objects. Store the capsule under its raw SHA-256; on read, locate its unique match by recomputing `request_id(capsule)`
against the receipt. The diagnostic links that capsule digest and submitted id; keep it outside the capsule to avoid
a hash cycle. Retain the record body **without** `id` under its record id, as `_admit_once` already does; never
store the full record or capsule under a mismatching digest. Validate these typed links, not narrative digest strings.
Return receipt position/id plus diagnostics through a proposed lifecycle-specific refusal result/exception; preserve
successful `admit_lifecycle`'s position return. Lookup an exact retry's existing receipt before seeking a new signature;
bind it to the original capsule, never authorize a new action with an old signature. Restart must recover the same receipt.
Qualify actual chain/readback and retained-object discovery without original request files; renderer reconstructs detail
from this retained evidence, not exception prose. No new ledger field/kind/code. If the existing carrier cannot express
this binding without changing its accepted meaning, stop and return to the schema/carrier owner before implementation.

## 6. Cache and end-10 boundary

Key `policy_at` by `(system/grammar identity, policy digest)`; pass that system in direct historical readers too.
Permission/projection caches bind evaluated head/ruleset/frame, trust/authorship, exact target/root, answer/basis,
availability/evidence and all material source inputs. Reuse state-local caches, no independent designation registry.
Bump `history.DERIVATION_VERSION` from `/29` to the next unused value (`/30` on this base); do not collide with
parallel slice work. Reject stale checkpoint versions; compare cold, incremental and restarted derivation.
Test `/4` then `/3` and reverse using the same policy digest in separate histories/readers, **not** an illegal transition.

**End 10's real `/3`→`/4` trajectory cannot use this bounded owner.** `_system_problem` still forbids it; S-42
expressly authorizes no transition. N1 remains separately tracked. A future accepted transition owner may reuse
authentication/retention primitives but owes system/basis/revision/impact and historical-reader qualification;
neither direct fixture writing nor monkeypatching the guard supplies that trajectory. No end-10 logic changes here.

## 7. Acceptance cells — all owed, none executed here

Test modules are under `orchestrator/tests/ssds/`; `test_gate_lift_l9h_adoption.py` and
`test_gate_lift_l9h_stakeholders.py` are **proposed new** modules; other named modules exist at this base.

| Cell | Required real-owner discriminator | Owning test module(s) |
|---|---|---|
| H01 / R42-1–4 | `/4` absent/empty/owner/unknown-exact positive grammar; every malformed form; `/1`–`/3` presence including empty fails; no parse-cache leak in either order; local/genesis diagnostics stay local | `test_gate_lift_l9h_adoption.py`, `test_shadow_genesis_script.py` |
| H02 / S42-ADOPTION | Prepared showing → old-head human signature → real Admission → held lifecycle → selected retained policy; inert file edit alone; no candidate self-enactment (`AUTH_PROTECTED`); unknown/revoked/machine signer, stale head/signature and tampered bytes fail | `test_gate_lift_l9h_adoption.py` |
| H03 / R43-5–8 | Supported schema-2 malformed policy emits retained SCHEMA_POLICY at grammar boundary; prior policy stays selected warm/cold/restart; exact submitted id/detail/receipt survive lost local files and retry; missing content, record, secret/size and unsupported cases reach only their own boundary; no merit end | `test_gate_lift_l9h_adoption.py`, `test_gate_codes_slice2.py` |
| H04 / previous-rule/impact | Target policy cannot authorize itself; changed remainder/analyzers/doctrine/registry refused; unknown prior set fails; shown real root relief/removal/reopened obligations match trial and post-adoption; Σ/Q/product refs unchanged; CAS race and provisional witness restart do not report premature success | `test_gate_lift_l9h_adoption.py` |
| H05 / A07 positive | Already answered REVIEW, late BLOCKER, no fresh review: distinct non-owner stakeholder designated by **real adoption**, retained question → separate earlier signed eligible ANSWER → exact root relief → real fresh gate producer/Admission consumer; REVIEW stays answered; D1 and D2; owner/review regressions retained | `test_gate_lift_l9h_stakeholders.py`, `test_gate_source_clearance.py`, `test_gate_slice2b.py` |
| H06 / R42-5–7 | Two roots/same artifact, exact question roots/target/domain, wrong target/domain, absent designation, holder-only versus designated dual-role holder; subject/asserter authorship and unknown-without-attestation; ACK/REDIRECT/risk/prose/same-request give no relief; unknown/revoked actor authenticates nothing | `test_gate_lift_l9h_stakeholders.py`, `test_gate_source_review_repairs.py` |
| H07 / R42-6/8 | RECOVERED/NOT_APPLICABLE/RECLASSIFY evidence and all-tip reconciliation; policy removal, withdrawal, trust revocation, stale/lost/unavailable answer restores unresolved root; enrollment after answer grants no retroactive eligibility; no objection-ending, required-evidence cure or coverage/gate authority | `test_gate_lift_l9h_stakeholders.py`, `test_gate_source_clearance.py`, `test_gate_slice2b.py` |
| H08 / R42-9 | Cold/incremental/checkpoint-restart agreement across adoption/removal, head/frame changes and historical direct readers; retained-core reconstruction uses correct policy; old admitted answer/refusal bytes and position readings unchanged | `test_gate_lift_l9h_adoption.py`, `test_gate_lift_l9h_stakeholders.py`, `test_gate_core_c1.py`, `test_gate_source_legacy_schema.py` |
| H09 / F1/frozen/N1 | Real observe-only composition refuses before writes even with opt-in; ordinary requests cannot admit lifecycle; `/1`–`/3` and `/4` schema 1 fail closed without new code; `/3`↔`/4`, `/5` unsupported; frozen readers/end-10 behavior unchanged | `test_gate_lift_l9h_adoption.py`, `test_interface.py`, `test_phase_g_judged_content_moved.py` |

Pair positives with mutants that omit pre-effect grammar, use digest-only cache, use target-policy authorization,
grant holder-only relief, ignore removal/answer-time qualification, or replace real admission with fixture append.
No production owner may be replaced to qualify its own behavior. Retain signed synthetic trajectories, diagnostics,
showings, checkpoint comparisons and test receipts by exact build hash; report every missing cell as blocking L9h.
Then run focused/affected and assembled repository-required checks under the future build's authorization, followed
by independent review. S-42/A07/G2 stay open until those obligations qualify; no real-ledger or install authorization.

## 8. Questions and scope of claims

**No new stakeholder semantic question identified.** Recommendation: check/build this bounded same-system policy
owner; leave general adoption and N1 transition separately unsupported. The carrier is a proposed delegated design
for Claude to challenge, not evidence that a schema change is already authorized. Reopen if that representation or
the bounded operation cannot meet the accepted rows, or if a newly implicated owner contradicts these readings.
No scientific D1/D2 validity or numerical-method judgment is made. Material records are synthetic lifecycle/refusal,
policy selection and disposition trajectories for developer/reviewer questions above. Within this build: retained
refusal diagnostics and pre-signing impact showing; broader scientific archives/exports are not proposed surfaces.
This document retains obligations, not qualification results. The separate author report gives findings, examined/
unexamined scope, variant lineage and verification limits. No accepted authority or existing gate evidence is promoted.
