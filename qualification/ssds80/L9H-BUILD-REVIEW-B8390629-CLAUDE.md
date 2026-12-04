<!-- Verbatim record, saved by Claude for plan revision 236, from scratch-l9-2026-11-20/7b0-slice2/check-l9h-build-b8390629-claude.md (trailing whitespace stripped). -->
# Claude review of the L9h build `b8390629`: NO-PASS (one blocker)

Reviewer: Claude Opus 5.5 (Claude family). The build is Codex's. Governing SSDP 7.2.1. Base `f8ef835f`. Read: the whole production diff, both new test modules, S-42 and S-43 with R42-1 to R42-9, SD-280/281/284/288, the detailing as changed by its check, and the implementer's report. The authority, relief and secret attacks found no hole. The blocker is what happens after an adoption succeeds.

## Blocker

**B1. After any accepted adoption, the system's own machinery can record nothing that stamps the ruleset.** Admission refuses the records with `SCHEMA_RECORD`.

- **Cause.** A record's `ruleset.analyzers` must be a digest (`ledger/schema.py:720`). An adoption makes `History.ruleset()["analyzers"]` a list (`derivation/history.py`, `_adopted`). Five producers copy that ruleset into their records unchanged:
  - `dispatcher/realize.py:337` (`REALIZATION`) and `:373` (`AVAILABILITY`)
  - `dispatcher/checks.py:190` (`CHECK_EXECUTION`)
  - `dispatcher/consult.py:114` (`EXTERNAL_CONSULTATION`)
  - `derivation/offers.py:34` (`INTAKE_OFFER`)
- **Signed probe.** I ran the existing tests of three real producers, unchanged, after one signed L9h adoption.

| Producer test (`test_gate_source_producers`) | Without adoption | After one adoption | After it, analyzers mapped back to their digest |
|---|---|---|---|
| `REALIZATION` (then `AVAILABILITY`) | pass | refused at the `REALIZATION`, `SCHEMA_RECORD` | pass |
| `CHECK_EXECUTION` | pass | refused, `SCHEMA_RECORD` | pass |
| `INTAKE_OFFER` | pass | refused, `SCHEMA_RECORD` | pass |

  `EXTERNAL_CONSULTATION` is by reading only.
- **Effect.** Adding one stakeholder stops evidence runs, check runs, offers and consultations. Removing the stakeholder does not help, because that is another adoption.
- **Authority.** L9h must change only `missing_record_stakeholders` (detailing sections 3 and 4; S-42). The producers are old code, but L9h is the first owner that can reach this state through Admission.
- **Why the tests missed it.** The L9h tests build post-adoption records with the fixture helper `record(...)`, which stamps a constant valid ruleset. No real machinery producer runs after an adoption.
- **Minimal repair.** One helper that returns a record's ruleset with the known analyzer list mapped to its digest, used at the five sites. `prepare_adoption` already does this mapping inline and can use the helper. Do not change `_adopted`: it also serves the older systems. Add the producer tests above, run after a real adoption.

## Notes

- **N1 (fix with B1). The old-system policy parser is not unchanged.** On `/1` to `/3`, a policy with `[domains]` then `D9 = []` (or `""`, or `["owner"]`) parsed at the base and is refused now. Apply the new table-shape check on `/4` only. Other malformed shapes only change exception type.
- **N2 (fix with B1). An empty `/4` policy file used to read as the defaults and now raises**, so a scratch `/4` ledger that has one becomes unreadable. The adoption check already refuses empty bytes by itself (`policy.schema must be integer 1`), so the parser change is not needed.
- **N3. Wrong code for a TOML syntax error in a normal policy.** Raw scanning reads the `human:SHA256:...` ids as secrets, so a broken policy that names real people gives `SECRET_DETECTED`, and its bytes are withheld, instead of `SCHEMA_POLICY`. It fails safe. The existing test uses a broken policy without ids.
- **N4. One malformed policy gives no coded refusal.** `[runners.x] kind = []` raises `TypeError` out of `admit_lifecycle`. Nothing is appended. Catch `TypeError` beside `ValueError` in `selected_policy` and `policy_refusal_detail`.
- **N5. The impact showing is larger than it needs to be.** It carries every obligation, before and after, for every frame (15 to 49 KB on tiny fixtures). `reopening` was empty in every adoption I ran, matching the real before/after obligations, because gate discharge does not read missing-record exclusions. No test asserts `reopening`. Keep the changed memberships, gaps, exclusions and `reopening`; drop the full obligation lists.
- **N6. Re-enrollment revives an old answer.** An answer given while designated stops counting on removal and counts again on re-enrollment. This follows the two-position rule (detailing section 3). An answer given while not designated stays ineffective after later enrollment.

## What held

- **Authority.** The signer is checked against the previous head's trust roots. The signature binds ledger, position, head and record. Unknown, retired and machine signers, moved heads, stale showings and tampered bytes are refused. `_entry` (F1) runs before any state read, the production composition does not opt in, and ordinary requests cannot carry the record.
- **Scope.** System, analyzers, doctrine and the rest of the policy are compared before effect.
- **Relief.** Late enrollment, another domain, gate holder only, subject author, original asserter and a retired key give no relief.
- **Secrets.** I found no refused adoption that retains bytes the secret rules withhold. The raw scan of malformed policies is stricter than the scan of valid ones.

## Ran

- `test_gate_lift_l9h_adoption`: 21 tests, pass.
- Four tests of `test_gate_lift_l9h_stakeholders` (holder and dual role, known author, answer time and domain, trust retirement): pass.
- The three producer tests: without adoption, after adoption, and after adoption with the mapping.
- Probes for N3 to N6, and a parser comparison with the base for N1 and N2. Probe source: `$TMPDIR/probe/test_zz_probe.py` (`/tmp/claude-1000/probe/`), not committed.

## Not examined

The full suite, the implementer's mutation and archive evidence, the rest of the stakeholder module, real ledgers, `LEDGER_LOSS` after an adoption, scale, and `test_interface`.

## Required answers

1. **Material findings:** B1 and N1 to N6. I launched no agents.
2. **Realized results or gate evidence:** yes, synthetic signed software test results for this review. No scientific results and no gate evidence. Examined and not examined are listed above.
3. **More than one variant:** yes, software only. Two code variants of the candidate (as built; with the analyzers mapping patched in by the probe, to confirm B1's cause, made after seeing the failure), and the base parser beside the new one. Criterion: agreement with the accepted text. Data: synthetic fixtures, reused across variants; nothing held out. Lineage: `f8ef835f`, `b8390629`, then the uncommitted probe patch.
