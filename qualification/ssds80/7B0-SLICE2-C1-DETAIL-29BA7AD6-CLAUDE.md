<!-- Record, verbatim apart from stripped trailing whitespace: Claude's C1 addendum draft report (29ba7ad6); source scratch-l9-2026-11-20/7b0-slice2/CLAUDE-C1-DETAIL.md. -->
# C1 detailing report (Claude, Opus 5.5; governing SSDP 7.2.1)

I am a Claude-family AI designer. I worked from the coordinator's brief; I launched no agents.

## Commit, blob and bundle

| Item | Value |
|---|---|
| Branch | `claude/c1-detail` in `/tmp/claude-1000/c1-detail`, on top of `claude/round-228` at `76beb392` |
| Commit | `29ba7ad6c8c1112848fefca3e872a9d7fcef2532` |
| New file | `workplans/active/SSDS-8.0-G2-7B0-SLICE2-C1-ADDENDUM-DRAFT.md`, blob `ab47e20f49f88d38e9df4acf19d1776efa7eb123` |
| Bundle | `scratch-l9-2026-11-20/7b0-slice2/claude-c1.bundle` (`76beb392..claude/c1-detail`), verified okay |

Nothing was pushed. `git diff --check` is clean, and `tests.test_protocol_80_orchestrator_consolidation` passes (5 OK).

## SERIOUS CHALLENGE SC-7B0S2-C1, to the slice 2 detailing §4 (artifact-row contract)

§4 cannot be met for ordinary native gates. Four parts of the frozen contract combine to cause this:
- the `/1` artifact rows copy retained bytes inline (`retained_text`);
- the `selected-records-and-reachable-citations/1` scan picks up every record envelope's `ruleset.policy` digest;
- every real producer stamps that digest, and the policy object is retained at genesis;
- §4 and N7 keep the existing secret checks.

As a result, **every evidence-bearing native gate on a ledger whose policy names a human is refused
`SECRET_DETECTED`**. That covers every gate-bearing domain, since `gate_holders` are human IDs. No corrected record
can recover this.

The challenge does not reach:
- the Manual, whose §16.6 already allows "links to canonical artifacts";
- the catalogue;
- the register, whose S-38 row 3 needs only that the exact core is retained, with one projection;
- the §24.1 detector, which is correct for typed fields.

The earliest owner is the detailing §4. Its own rule sends any `/1` member change back to detailing review and
acceptance. The addendum is the proposed resolution at that owner.

## Reproduction

All runs used the real owners on the signed scratch fixtures, with in-process probes only.

1. **The refusal reproduces.** On `RequiredShowing`, the first real `Composition.prepare('decide')` passes. After
   the real Dispatcher `REALIZE`, the passing assessment and its attestation, a second prepare is refused
   `SECRET_DETECTED`.
   - The only flagged string is one artifact row's `retained_text`: source record `REALIZATION`, `artifact_ref` the
     in-force policy digest. The flagged line is `gate_holders = ["human:SHA256:…"]`.
   - The policy object is retained at entry 0 and cited at `ruleset.policy` by `GENESIS` and by the `REALIZATION`.
2. **Why 2a's positive fixtures passed.** Fixture-built records carry the placeholder `ruleset.policy = sha256:0…`
   (`tests/ssds/_fixtures.py:107`), which is not retained. They do not represent real ledgers here.
3. **What trips the detector.** The cause is the entropy rule, not a `SHA256:` pattern or a key=value context.
   - An identity is exempt only as a **whole string value** (`_IDENTITY_VALUES.fullmatch`).
   - Inside a larger text, the 43-character base64 fingerprint is a token of about 4.8 bits per character, and only
     hex and digest tokens are exempt.
   - 19,915 of 20,000 random fingerprints reach the 4.5-bit threshold.
   - Any human-ID line trips it, `owner =` included. So does an identity alone on its own line inside a text. The
     pending note should say "as a whole string value", not "alone on its own line".
   - So does the canonical-JSON **text** of `{"asserter": human-id}`, while the same object parsed passes.
   - Runner `ed25519:` hex keys pass, and so does the `tomllib`-parsed policy.
4. **The same mechanism, met three times.**
   - Slice 1: a rendered string; the fixture was changed to a structured object.
   - Slice 2a codes: a historical core re-expanded as text was refused; the repair was a reference plus a skip.
   - C1, now.
   The shared cause is that the `/1` re-encodes typed or retained content as untyped text.
5. **Option what-ifs** (`mock.patch` in the probe process only; no source change).

   | Run | Plain policy | Policy with a credential in a comment |
   |---|---|---|
   | Baseline | refused | refused |
   | (a) no bytes in artifact rows | prepares; reconstruction byte-equal; intake clean; policy row kept; ACCEPT diagnostics `{}` | prepares |
   | (b) detector masks `human:SHA256:<43>` substrings | prepares | refused |

   Genesis **admits** the credential-bearing policy: `genesis_violations` scans only pins and locators.

## The owner reading

The earliest owner is the D4 detailing (§4's `/1` encoding). It is not:
- D1 or D2;
- the Manual;
- the catalogue;
- the register rows S-38 and S-43;
- Admission's detector.

**Not a D4 workaround.** Slice 2a correctly fails closed. Any fix changes a frozen `/1` member or the detector rule.

**The register's U-row for the secret scan.** It accepts the detector as "fail-closed with a human route back".
Its reopen condition, "an effect that cannot be recovered", is met by the pre-addendum `/1`.
- Option A removes the condition, so the row stays as it is.
- Option B would reopen the row and §24.1.

## The options

| Option | Keeps the detector | Keeps byte-equal reconstruction | Cost | Needs |
|---|---|---|---|---|
| **A, recommended: reference transport.** Artifact rows keep `artifact_ref` and `source_state` and drop `retained_text` and `retained_encoding`. Bytes are resolved by digest at the named prefix on inspection. The historical-core skip becomes an ordinary reference row. | Yes, unchanged everywhere. New content is still scanned. Ledger bytes are no longer duplicated. It loses only the incidental re-scan of content already in the ledger. | Yes | `gate_core` `/1` rows, the display, the cache past `/24`, re-derived G12/A04/A10/A12 cells | Detailing review and stakeholder acceptance only |
| A′: reference only for ruleset-cited objects, or drop the envelope citation | Yes | Yes | Leaves the recurring mechanism for JSON text and base64; changes the frozen selector | Rejected |
| A″: typed inline (JSON and TOML parsed) | Yes | Yes | A TOML-to-JSON adapter, lost comments, and a duplicated representation of policy | Rejected |
| B1: global substring exemption for exact human IDs | Weakened on all paths and on `/1`–`/3` | Yes | An old-system mutation. A genesis-policy credential still blocks every showing, unrecoverably. | §24.1 Manual/catalogue text, a U-row reopen, Stage S. Not recommended. |
| B2: the B1 exemption scoped to `/1` text on `/4` | Couples step 1 to the gate format | Yes | Same unrecoverability as B1 | Register and detailing |
| C: exempt bytes that equal an already-retained object | In effect | Yes | Most complex | Register and detailing |
| D: keep refusing | | | 2b's positive showings are impossible on real cones | It is the challenge itself |

## The recommendation

**Option A.** The addendum states:
- the §4 delta;
- the display obligation, from the named prefix, as inert data outside the signed core;
- the unchanged parts: the detector, preview, `/1`–`/3`, `context.ruleset` and N7;
- the version note: whichever of C1 and end 10 lands second takes the next derivation number;
- owned cells C1-P1 to C1-P5 and C1-N1 to C1-N4;
- mutants M1 to M8.

**About the brief's requested negative test,** "a real secret in policy text is still refused": under option A
**it no longer holds at the showing** (cell C1-N4, disclosed as an intended contrast). Whether it holds at the
policy's own entry is C-C1-1.

## The question C-C1-1 (new; it does not block C1 or 2b)

Manual §24.1 scans "every `LEDGER`-store object", but genesis retains the policy object unscanned. Should new
geneses, and `/4` policy adoption, scan the policy object at entry?

Proposed: yes.
- Use the credential patterns over the raw text.
- Use the entropy check over the `tomllib`-parsed values, which probe3 shows passes identities and catches the
  credential.
- The owner decides how comments are handled.
- Do not re-adjudicate existing ledgers.

This goes to the security/register owner, at Admission's genesis and adoption owner.

## Probes run

All runs were in the clone, with `PYTHONPATH=src:.`, `-B` and the `ssds-runtime-20261115` interpreter, one job at a
time. The load was 0.3–0.7 during the probes and rose to 15.6 from other work only at the end. The scripts and
logs are in `scratch-l9-2026-11-20/7b0-slice2/claude-c1-probe/`.

| Probe | What it did | Exit |
|---|---|---|
| probe1 | reproduce and locate | 0 |
| probe2 | the first-prepare cone and placeholder rulesets | 0 |
| probe3 | the detector on 11 inputs plus 20,000 random fingerprints | 0 |
| probe4 | 2 fixtures × (baseline, a, b), plus a before-evidence baseline | 0 |

I also ran `tests.test_protocol_80_orchestrator_consolidation`: OK.

## What I did not do

- I changed no production code or tests, and no Manual, catalogue, register, plan, detailing, PEM or release text.
- No push, no network, no real ledger. `~/.ssds` was untouched; nothing in it is newer than three hours.
- No full suite, and no 2b cells.
- I did not trace the renderer's gate-brief display or `RULESET_ADOPTION`'s object retention.
- I did not establish whether a reachable retained JSON object with an embedded human ID exists on today's
  producers. The mechanism is shown only on a synthetic string.
- I did not touch Q37 or N9.

## Required answers

**(a) Material findings.**
1. **SC-7B0S2-C1:** the §4 composition cannot be met for evidence-bearing native gates.
2. The mechanism, with re-encoding to untyped text as the shared cause of three incidents.
3. 2a's positive `/1` fixtures are unrepresentative here, because of the placeholder ruleset digests.
4. Genesis admits policy text without §24.1's scan (C-C1-1).
5. The register U-row's reopen condition is met by the pre-addendum `/1`.
6. The pending note's "on its own line" wording should be corrected.

These are engineering and authority findings, not scientific ones. I launched no tools or agents beyond my own
probes.

**(b) Realized results or gate evidence.** I ran and reviewed engineering results on signed scratch fixtures. I
prepared no gate evidence.

The null envelope covers what I examined:
- the detector;
- the `/1` disclosure path;
- the producers' ruleset stamping;
- genesis retention and scanning;
- the slice 2 detailing §4 and §7;
- the Manual §16.6 and §24.1–24.2;
- the register rows S-38 row 3 and the secret-scan U-row;
- the earlier incident records;
- PEM, by keyword.

Material areas I did not examine are listed under "What I did not do". The materiality basis was the brief's C1
question and whether 2b's positive showings can exist.

**(c) Variants.** I evaluated three design variants, (a) and (b) against the baseline. Each ran on 2 fixtures (a
plain policy and a policy with a credential), plus 1 before-evidence baseline: 7 executions in probe4.
- I also ran 11 detector inputs and one sampling run of 20,000 random fingerprints (seed 20261130).
- The selection criteria were fixed before I saw the outcomes: keep the detector unchanged, keep byte-equal
  reconstruction, and make the refusal recoverable.
- The data are authored scratch fixtures with no held-out reuse.
- Lineage: this one session. The options A′, A″, B2, C and D were compared analytically and not executed.
