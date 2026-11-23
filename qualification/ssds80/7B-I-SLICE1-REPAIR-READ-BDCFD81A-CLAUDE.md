# Read of 7b-i slice 1's B1 repair `bdcfd81a` (Claude)

Governing SSDP 7.2.1. A bounded cross-family read of Codex Sol's one-commit repair of the check's B1
(`7B-I-SLICE1-CHECK-5F1A7A0C-CLAUDE.md`).

## Verdict: PASS (slice 1 as a guarded partial)

- `Policy.reconstruction_minimum` reads an explicit `[domains.<D>] reconstruction_minimum` for any domain (SD-228,
  register revision-10 row, 7b-i-R3), uses the Manual §0.6 default only for D1-D4, and otherwise returns `None`;
  `cutover.conditions` treats `None` as condition 1 unmet (no `KeyError`/`ValueError`) and `CutoverConditions`
  exposes the diagnostic `ENACTMENT_CUTOVER: <subject>: condition 1 has no reconstruction minimum`. The no-key
  behaviour outside D1-D4 is provisional on C-7BI-1 and fail-closed under every option.
- T1/T2 rows for the `plan` domain and a domain-less kind, with and without an explicit key, through real signed
  Admission; the eager-lookup mutant is killed by assertions. N1: the T7 docstring corrected; the reviewer's
  `same_scope` mutant survives because a same-revision scope change cannot be built through the real content owner
  without a hash collision (disclosed limitation).
- Both 7a-R8 guards and `admission/engine.py`, `derivation/history.py`, `frames.py`, `structural.py` are byte-identical
  to `514344de`; nothing of slices 2-3 is built.

## Evidence

The diff `5f1a7a0c..bdcfd81a` read in full (3 files); Codex's report `7B-I-SLICE1-REPAIR-BDCFD81A-CODEX.md` (full SSDS
suite on the final commit 218/218 modules, 0 failed; protocol suite 435 tests, 3 skipped; nine mutants killed, one
survivor disclosed). The merge onto revision 208 is a tree-identical fast-forward (`2abdb934`). Not rerun here.

## Required answers

- Material findings: none new; the `same_scope` survivor and Codex's brief four-workload overlap are disclosed.
- Realized results or gate evidence: software test evidence only, read from the report. Not executed by me.
- Variants: none.
