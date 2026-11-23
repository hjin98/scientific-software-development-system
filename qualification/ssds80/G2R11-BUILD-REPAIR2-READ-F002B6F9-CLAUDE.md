# Read of the G2 revision 11 build's repair 2 `f002b6f9` (Claude) and the merged-tree run

Governing SSDP 7.2.1. A bounded cross-family read of Codex Sol's one-commit repair of the recheck's remaining finding
(`G2R11-BUILD-RECHECK-CA630BA9-CLAUDE.md`, N4: a HUMAN-held REVALIDATE's selector fell back to an agent after a
revocation with no eligible human).

## Verdict: PASS

- `dispatcher/schedule.py::select_judge`: after a revocation, a HUMAN holder's candidates are filtered to humans with no
  fallback to the full set; the revoked-judge preference then prefers another human, falls back to the same human, and
  yields `None` when no human is eligible. The no-revocation path and every non-HUMAN path are unchanged; eligibility
  and readiness are unchanged. The owner reading (Manual §10.2/§10.3; `authorize.authorize` refuses an envelope whose
  role is not in `ROLE_TEMPLATES`, which lacks HUMAN) is the recheck's, and the code matches it.
- `SelectorScope`: the post-revocation agent-only expectation now `None` with owner citations; new same-human
  fallback and non-HUMAN preservation tests; the no-revocation expectation kept with a scope comment.
- Disclosed and not changed (pre-existing, step 8d): without a revocation the selector still prefers the fresh agent
  for a HUMAN-held obligation, which Admission would not accept; `select_judge` has no production caller (N3); readiness
  can be READY while `select_judge` returns `None` at a synthetic no-human boundary. Routed to the step 8d selector owner.

## Evidence

The diff `ca630ba9..f002b6f9` read in full; Codex's report `G2R11-BUILD-REPAIR2-F002B6F9-CODEX.md` (full suite 207
modules, 4,067 tests, 3 expected failures, 10 skips, no unexpected failure; the agent-fallback mutant killed). The
revision 11 line merged onto plan revision 205 at `06f16a5c` (no conflicts); **the full SSDS suite on the merged tree:
212 modules, 0 failed** (`run-full-jobs.sh`, 3 jobs).

## Required answers

- Material findings: none new; the pre-existing step 8d selector defect is disclosed and routed.
- Realized results or gate evidence: software test evidence only (one merged-tree full suite). Not examined: mutants,
  the protocol suite (run at recording), the real ledger.
- Variants: none.
