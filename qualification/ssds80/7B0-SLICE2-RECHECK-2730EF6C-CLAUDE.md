Verbatim report of the Claude bounded recheck 2 of 2730ef6c; PASS, notes R2N1, R2N2 carried to the build. AI-asserted.

# Claude-family recheck 2 of 7b-0 slice 2 detailing: repair 2 at `2730ef6c`

Governing SSDP 7.2.1. This is a bounded recheck of `67d970b7..2730ef6c` (one file; repaired draft blob `a35690a1`).
I used a fresh read-only clone at `/tmp/claude-1000/recheck2-7b0s2` and committed nothing. Sources, the draft and
`CODEX-7B0-SLICE2-REPAIR2.md` were read as data. I checked the repair against the real re-issue code at the base:

- `admission/request.py` l.205-212 (`resubmitted`);
- `admission/authenticate.py`: `retained` l.111-130, `retained_attestations` l.133-141, `_attestation_retained`
  l.144-164, `_content` l.200, and the resubmission branch at l.374-393;
- `dispatcher/requests.py` l.189-226 (`reissues`, `reissue`, `resubmission`);
- `derivation/workflow.py` `_reissue_obligations` (l.370-391) and `_resubmitted` (l.731-745);
- `admission/engine.py` l.892-905, the retention of refused never-lost records and co-signer attestations;
- `admission/authorize.py` l.144-150, the unlisted `reissue_of` refusal.

## SERIOUS CHALLENGE

None.

## Verdict: PASS

RB1 is closed on the real re-issue path, RN1 and RN2 are answered, and the repair introduces no contradiction.
`git diff --check e5383ffe` is clean (exit 0). The draft is the only tracked change against base: 830 lines.

## RB1: closed

- **The path matches the code.** The Dispatcher copies the retained record unchanged apart from binding and
  provenance (`resubmitted`). Authentication then compares content, apart from id, binding and provenance, with the
  retained copy (`_content`). The Workflow's discharge check makes the same comparison (`_resubmitted`).
- **Option (a) keeps all three comparisons as they are.** The resubmission keeps its retained `schema: 1`, and
  equality includes the version, so changing it to 2 fails with AUTH_ENVELOPE (A01-REISSUE). The trial, the final
  append and cold or checkpoint replay must accept the resulting mixed entry, which is schema 2 containing a listed
  schema-1 record. Only admission of a matching resubmission discharges the re-issue obligation, so the retained
  adverse record regains its ordinary effect. This answers RB1's stranding.
- **Who decides "listed".** Nothing the submitter supplies decides it. `_reissue_obligations` derives the list from
  ledger refusal entries that carry AUTH_ENVELOPE and retain the record's object; `retained` re-derives it at the
  request base from the authenticated prefix. The draft makes the same requirement explicitly: "retained body and
  original binding from the authenticated ledger prefix, not caller-supplied history or a `reissue_of` citation
  alone".
- **A fresh record cannot claim the carve-out.** If it cites an unlisted identity, `resubmission()` returns None,
  so it is treated as an ordinary post-activation schema-1 record and refused at step 1 with SCHEMA_UNSUPPORTED.
  Separately, an unlisted `reissue_of` is already refused SCHEMA_UNSUPPORTED (`authorize.py` l.146). If it cites a
  listed identity but its content differs, it fails with AUTH_ENVELOPE.
- **No bypass of SD-261's slot duty.** Admission retains only never-lost records under a retired envelope
  (`engine.py` l.895-899), and a TASK_RESULT is not never-lost. The draft also states "TASK_RESULT is never
  eligible", and A01-REISSUE tests a TASK_RESULT citing a listed refusal. The carve-out therefore reaches only
  kinds whose fields A14 leaves unchanged and READ, for which schema 1 and 2 are read identically.
- **The co-signer attestation path matches the code.**
  - The retained co-signer attestation is not itself listed: it has `binding: None`, so `_reissue_obligations`
    skips it.
  - It authenticates the resubmission's HUMAN_ATTESTED_FRESH class through `kept.attested`, without being
    re-admitted.
  - The fallback is a fresh co-signer attestation in the resubmission request, matched by `record.get("id") in
    attested`. The draft requires that attestation at schema 2, and a new schema-1 one is refused (A01-ATTESTATION).

## RN1 and RN2: answered

- **RN1.** A wrong record version keeps SCHEMA_RECORD before activation, on `/4` before m, and on `/1` to `/3`.
  SCHEMA_UNSUPPORTED is used only on activated schema-2 `/4`. §3.1, the §6 step-1 row and A01 agree. No leftover of
  the earlier "pre-activation schema 2 is unsupported" wording remains.
- **RN2.** A task issued before m whose result is first submitted after m gets its brief and contract re-rendered,
  or is told of the active-schema duty. Its result is rebuilt at schema 2 with the typed slot and signed in a new
  request. A pre-m signature grants nothing, and the re-issue carve-out cannot exempt it (§8 paragraph,
  A01-IN-FLIGHT).

## Notes (non-blocking)

- **R2N1 (check order after m).** The carve-out is safe because a retained schema-1 body can only come from a
  refusal at or before m. That holds only if, after m, the step-1 version check runs before the retired-envelope
  retention at `engine.py` l.892-899. Otherwise a fresh schema-1 never-lost record could be retained after m,
  listed, and then resubmitted at schema 1. Only never-lost kinds whose fields A14 leaves unchanged would be
  affected, and no TASK_RESULT, so this grants no relief. Still, state that the carve-out applies only to retained
  bodies whose retaining refusal is at a position at or before m (or whose version equals the schema in force
  there), and that the version check precedes retention. Add that contrast to A01-REISSUE.
- **R2N2 (where the eligibility check sits).** `_reissue_obligations` lists any refusal that carries AUTH_ENVELOPE
  and retains a body; it does not check the record's kind. Eligibility today rests on Admission retaining only
  never-lost records. The build should check "never-lost and not TASK_RESULT" directly in the carve-out predicate,
  as the draft's text already states, rather than relying on the listing's provenance.

## Probes

- `cat /proc/loadavg`: 1.48 / 1.71 / 1.62 before cloning. One process at a time.
- `git diff --check e5383ffe`: clean.
- Code reading only. No tests were run: repair 2 changes only the document, and the code tree equals the base.

## Required answers

1. **Material findings:** none blocking. RB1, RN1 and RN2 are closed. R2N1 and R2N2 are hardening notes.
2. **Realized results or gate evidence:** none. This was a document and code review with a whitespace check, and no
   scientific results or gate evidence were produced or reviewed. Null envelope: I examined the repair diff and the
   real re-issue, attestation and retention code. Unexamined: execution of A01-REISSUE, A01-ATTESTATION and
   A01-IN-FLIGHT or any other case, mixed-entry replay at run time, and the repair report's bundle.
3. **Variants:** none. I rechecked one candidate (`2730ef6c`).
