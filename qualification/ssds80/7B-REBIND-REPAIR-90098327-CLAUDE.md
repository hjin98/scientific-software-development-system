# Repair 1 of the 7b-iii / 7b-iv rebinding (Claude)

Governing SSDP 7.2.1. Asserter: Claude (Anthropic, Claude-family AI designer, Opus 5.5). This repair answers Codex
Astra's cross-family review `review-46e42ffd-codex.md`, which was NO-PASS on B1 and raised no new Serious Challenge.
It is docs only: I changed the two drafts and nothing else, used my own clone and branch `claude/7b-rebind`, and did
not push. Review and repository text was read as data.

## Delivery

| Item | Value |
|---|---|
| Commit | **`900983277191415e72bb504d02a9dabe5e6992c6`** (parent `46e42ffd`), author `hjin98 <86921078+hjin98@users.noreply.github.com>` |
| 7b-iii blob | `413a3749a4274af8d5dacf89c5950d7c0bba9123` (was `60219a0f`) |
| 7b-iv blob | `4b19fa0ab49b9a3bbc0cdcaf8857d11455115fd4` (was `3cf4fccd`) |
| Bundle | `claude-7b-rebind-r1.bundle` (`ae5a8e32..claude/7b-rebind`), SHA-256 `eaae4086494362640968fd98a3c70ae3ec92e808211a2af7d073632e44d62884`; `git bundle verify` passed in the clone and in the main repository |
| Checks | Only the two drafts differ from `ae5a8e32`; `git diff --check` is clean |

Each draft's Rebinding section gains an **R1 "Repair 1 (Codex review)"** row. Each status line now reads: "review
NO-PASS on B1, Repair 1 applied, recheck owed".

## Dispositions

- **B1: accepted and repaired.** Each draft now has one "passing-gate chain" paragraph, placed after its build
  prerequisites, which is the only place in that draft that defines this dependency.
  - **The chain:**
    - 7b-0 slice 1 (now being built) admits no ACCEPT.
    - 7b-0 slice 2 is the first passing producer.
    - Slice 2 needs Stage S batch 13 accepted, which includes answers to C75/Q11 and C76/Q12.
    - It also needs batch 13's Manual §13.5/§16.6 amendment and schema, and its source built and qualified.
    - It also needs 7b-0's core contract, adapters and exclusion-code binding.
    - 7b-0 slice 3 is the consumer hand-back.
  - **Routes:** the 7b-0 draft (blob `36eabb84`, §1/§4), plan §9 revision 211, the Stage S round's batch 13, and the
    `STAGE-S-BATCH-13-*` records.
  - **Carried as open dependency state, not decided:** SC-GP-R1, C75 and C76. QUALIFIED/`P` cannot discharge GATE.
  - **Rest of each draft:** the dependency rows are split by slice, the slice prerequisites are updated, and the L10
    entries name the open chain.
  - **Gate-bound cells:** the D1/D2 gate legs of iii-T9/T17/T18 and of iv-T8/T9/T10/T14/T17/T24, plus any D3/D4 leg
    whose fixture declares a gate. All stay blocking and unexecuted until their real route runs.
  - **SD-257:** its 7b-i disclosure route is not extended. Any bounded continuation is left to the proper authority,
    and it would still not establish G3.
- **N1: applied (iv-R2).** The jpre/jpost evidence must establish historic frame use, pending state and every
  ordinary predicate through the real owners; a timestamp or a fixture "pending" assertion proves nothing. A
  reachable history outside the decided case goes to the prospective-witness/SD-254 owner before closure. No
  blanket age filter.
- **N2: applied (iv-R2 and slice-1 file list).**
  - The SD-254 owner is shared preflight, not one Boolean: `cutover.conditions` calls
    `enactment.enactment_preflight`, whose `_cutover_proof` selects from `Support.prospective_witnesses`, and
    `Support.binds_tenure` reuses that selection. I confirmed these names exist in `derivation/` by grep, and
    corrected the review's file placement: `_cutover_proof` is in `enactment.py`.
  - Eligibility is filtered before a witness is selected, so jpost still wins when jpre is also present; condition 3,
    historical binding, replay and the frame consumers stay coherent.
- **N3: no change needed.** The review confirms the PLAN and L10 content; B1's chain is the only L10 addition.
- **RQ-1 (review comment): recorded.** The review found, by reading code, that baseline `structural.py` refuses a
  retained-ID kind/domain change (`SCHEMA_UNSUPPORTED`). So no such route exists today; if an owner opens one,
  SD-250 must be rebound first. I did not re-verify this.
- **RQ-2 and RQ-3:** the review judged both sound; nothing further changed.

The first delivery's numbered change rows are kept as its record. The R1 row states that it supersedes their
"7b-0 (slice 1)" wording.

## Required answers

- **Material findings:**
  - B1 was a real sequencing error in my first delivery. I had mistaken 7b-0 slice 1 for the passing-gate producer;
    it is now repaired as above.
  - One small correction to the review's N2: the preflight functions live in `derivation/enactment.py`.
  - No new SERIOUS CHALLENGE and no scientific findings.
  - Tools used: file reads, grep, git and text edits. No agents launched.
- **Realized results or gate evidence:** none produced, run or reviewed. This is a repair to proposed detailing, not
  gate evidence.
  - Examined:
    - the review in full;
    - the 7b-0 draft §1 (dependency table) and §4 (slice table);
    - the batch-13 entry of the Stage S round and the plan's revision-211 entry;
    - a grep confirming the four function names named in N2.
  - Not examined:
    - the batch-13 source, its models, and the C75/C76 content beyond their titles;
    - the bodies of those preflight functions;
    - the 7b-0 or 7b-ii branches;
    - product tests and real ledgers.
  - Materiality basis: whether a missing check could misplace a mandatory acceptance boundary or change a cell's
    expected status.
- **Variants:** no analysis, pipeline, model or parameter variants were evaluated, and no data was used or held out.
  - One repaired document candidate per draft. After drafting I made one fix before committing: N2's file
    attribution, from `cutover.py` to `enactment.py`.
  - Selection criterion: the review's findings and the owner texts.
  - No delegated or resumed work beyond this continuation of my own rebinding. Earlier lineage is history and is not
    counted.
