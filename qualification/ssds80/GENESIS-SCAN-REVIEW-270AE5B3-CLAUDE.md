<!-- Record, verbatim apart from stripped trailing whitespace: Claude cross-family review of 270ae5b3 (notes N1, N3 repaired at 1891b544); source scratch-l9-2026-11-20/7b0-slice2/review-270ae5b3-claude.md. -->
# Cross-family review of `270ae5b3` (genesis object-entry scan, SD-286) — Claude family

2026-11-30. Governing SSDP 7.2.1. Reviewer: Claude (Opus 5.5), Claude family, reviewing a GPT-family (Codex)
implementation. Read-only except a private `$TMPDIR` clone and this file. No network, no `~/.ssds`, no real ledger,
no commit or push.

Candidate: `codex/genesis-scan`, sole commit `270ae5b3dcd2cfe4976c5fb2a804c12c0912b329`, parent
`1bb653961b8bcca65b827dc2ec7a11f81dce51d9` (confirmed after fetching the bundle into a clone of `claude/round-229`).
Changed paths: `orchestrator/src/ssds/admission/genesis.py`, `orchestrator/tests/ssds/test_genesis_object_scan.py`
only. Source SHA-256 `0f83ac71…a7f` (matches the receipt).

Authority reconstructed independently: Manual §24.1(2) and §24.2; SD-286 (item 151, as at `1bb65396`, plus the
`848d0c63` wording repair); C1 addendum §6 (b)/(c); C1 recheck N1 and N2; the implementer handoff; the existing
`secret_detected` in `admission/checks.py`.

## SERIOUS CHALLENGE

None. The obligation is realizable as stated, and this commit realizes it at the genesis owner.

## Blockers

None.

## Conformance findings (what holds)

- **Coverage of the entry paths.** `prepare_genesis` (genesis.py:353) and `admit_genesis` (genesis.py:503) both run
  `_object_problems` over the exact policy and analyzer bytes genesis retains. Admission rechecks the digest-bound
  bytes that `append_entry(objects=…)` retains (genesis.py:491-493 bind them to the signed ruleset). A hit lands in
  `problems` and is raised before `create_ledger_repository` (genesis.py:507-516). Preparation refuses before
  `proposal.json`/`objects.json`/`approval-message.txt` are written; only `report.json`, which holds no policy text,
  is written.
- **No other genesis entry path.** Within `src/`, `prepare_genesis`/`admit_genesis` have no callers other than tests
  and `scripts/`. `LINEAGE_MIGRATION` is refused at `engine.py:1021`. `RULESET_ADOPTION` is not admitted (addendum
  §6(b)). Ordinary entry objects are already scanned by `checks.py:204`.
- **The four legs match §6(b) as amended by N1.** (1) The system `CREDENTIAL_PATTERNS` run over the raw policy text.
  (2) The unchanged `secret_detected` runs over the decoded TOML, both patterns and entropy, keys included through
  `_strings`, with §24.1's whole-value identity/digest exemptions. N1's escaped `ghp_` value is refused. (3)
  `_TOKEN`/`_entropy`/`ENTROPY_BITS` run over the lexically projected non-value text, with no exemption. (4)
  Analyzers are parsed canonical JSON run through `secret_detected`.
- **The lexer.** I probed `_policy_non_values` over input that tomllib has already accepted: single-line and
  multiline basic and literal strings, escaped quotes, escaped backslashes before the closing quote, closings of
  4 and 5 quotes, `#` inside strings, comments directly after strings, inline tables, nested arrays spanning lines,
  quoted and dotted keys (`"a" . "b"` included), array-of-tables headers, CRLF, unicode in comments. I found no
  desync. A BOM is refused earlier: tomllib and `Policy.parse` both reject it (this was already the behaviour). The
  runtime is Python 3.13.13, whose tomllib is TOML 1.0: no multiline inline tables and no `\e`/`\x` escapes, so the
  lexer's assumptions hold.
- **Fail-closed comment.** `schema = 1 # <H_high>` and `# <H_high>` on its own line are refused, as §6(b) requires.
- **No false refusal of existing fixtures.** The repository's `.ssds/policy.toml` and `DEFAULT_POLICY` pass. An AST
  sweep of `orchestrator/src` and `orchestrator/tests` found 135 constant string policies that tomllib and
  `Policy.parse` both accept. All 135 pass `_object_problems`. The implementer's full-suite log reports 265 modules,
  failed 0.
- **Scope.** The detector (`checks.py`) is untouched. So are the gate core, `Judgments` and the cache identity. No
  derivation code changed: the commit only adds refusals before anything is retained. `git diff --check` is clean.

## Notes

- **N1 — an escaped quoted key decoding to an identity escapes every leg.** At genesis.py:129, the non-value leg sees
  the raw, escaped spelling of a quoted key. With two `\uXXXX` escapes splitting the 43-character fingerprint into
  pieces shorter than 20 characters, no raw token reaches 20 characters. The decoded leg then exempts the key
  because it fully matches `human:SHA256:<43>`.
  - **Failing input:** `schema = 1\n[domains."human:SHA256:MeONihkupu55OVk8ONkPLluI9OWLr4dGA7d3DEx4MEs"]\nowner = "human:low"\n`
    (the escapes sit at fingerprint offsets 15 and 30). `Policy.parse` accepts it; `_object_problems` returns `[]`.
    The same key written plainly is refused.
  - **What it contradicts:** the invariant the test name `test_quoted_keys_headers_and_comments_are_not_value_exempt`
    claims, for this one spelling.
  - **Why it is not a blocker:** only strings that fully match the detector's identity grammar escape, and §24.1 and
    the unchanged detector (SD-285) already exempt that grammar as a value. A key that decodes to anything else,
    escaped or not, is still caught by the decoded leg (probed).
  - **Repair, if wanted:** a small additive change in genesis.py: run the token-entropy predicate, with no exemption,
    over the decoded keys as well. Or disclose this residual in the receipt.
- **N2 — tokens that join across `=` and `.` can falsely refuse a valid policy.** `_TOKEN` includes `=` and `.`, so an
  unspaced dotted key plus its number becomes one token. `schema = 1\npublication.takeover_wait_seconds=1234.5678\n`
  is a valid policy with no secret, yet it is refused; written with spaces around `=`, it is admitted. Every
  realistic shape I tried, from the schema's key names with typical values, stayed below 4.5 (highest 4.419). The
  refusal is fail-closed, the human route is reformatting, and §24.1 and §6(b) do not define "token" more narrowly.
  It is worth disclosing as a known false-refusal shape.
- **N3 — a surviving mutant: comment skipping is load-bearing but no test pins it.** Mutant MA disabled the comment
  branch (genesis.py:81, `if False and char == "#":`). All 11 tests still pass. In production the branch matters: in
  `schema = 1 # don't\n# <H_high>\n# it's\n`, without it the apostrophes open a literal string that masks the
  identity, and the scan returns `[]`. The real code refuses this input (verified). Add this input, or any comment
  holding a quote character, as a refusal case. The production code is correct; this is a gap in the test.
- **N4 — C1-N5 names both `H_low` and `H_high` as admitted; only `H_high` is exercised.** `H_low` sits below the
  threshold (4.47), so the outcome follows trivially. The receipt still covers half of the named pair.
- **N5 — the tests import private detector names (`_TOKEN`, `_entropy`) into genesis.py.** This is acceptable reuse
  that keeps one predicate, with no change to the detector. A later rename in `checks.py` would break genesis
  loudly, not silently.

## Tests: assessment

The expected values come from authority, not from output: `ENTROPY_BITS == 4.5` (§24.1), the exact
`SECRET_DETECTED in the … object` strings (handoff), admission `QUALIFIED`, and retained bytes equal to the input
under an independently computed SHA-256. The no-Git-write assertions cover product refs and status, the ledger
repository, the witness and the high-water mark. The admission-recheck test re-signs a tampered workspace, so the
check provably runs on the signed, digest-bound bytes. The implementer's five mutants, one per leg plus the
admission recheck, are meaningful. My MB was killed and my MA survived (N3).

## Executed evidence

- Clone and checkout: HEAD `270ae5b3`, parent `1bb65396`; two changed paths; `git diff --check 1bb65396 270ae5b3`
  clean.
- From `orchestrator/`: `PYTHONPATH=src /tmp/claude-1000/ssds-runtime-20261115/bin/python -B -m unittest
  tests.ssds.test_genesis_object_scan tests.ssds.test_admission_genesis tests.ssds.test_fitness` → **Ran 70 tests,
  OK**.
- Probes (in `$TMPDIR/probes`, `p1.py` and `p2.py`, plus inline): the lexer forms listed above; N1's escaped key
  (`[]`); escaped non-identity key and escaped credential key (both refused); CRLF value and comment; unicode
  comment; inline-table values; `.ssds/policy.toml`; the 135-policy AST sweep (0 refused); the N2 entropy sweep and
  its counterexample.
- My mutants, run serially, with `genesis.py` restored byte-exactly each time (SHA-256 `0f83ac71…a7f` re-verified, and
  `git status` clean):
  - MA: comment branch disabled → **survived**, 11/11 pass (N3).
  - MB: basic-string escape handling disabled → **killed** by `test_string_delimiters_do_not_hide_following_comments`.
- Load before the runs was 3.48–3.97, with one job. I did not rerun the full suite and relied on the implementer's
  `full-ssds.log` (265 files, failed 0) only for "existing fixtures pass".

## Required answers

1. **Material findings:** no blocker and no SERIOUS CHALLENGE. Notes N1 to N5 above. The material ones are N1 (an
   escaped identity-shaped key gets the value exemption), N2 (a token-joining false refusal) and N3 (a comment
   handling test gap, shown by a surviving mutant). No scientific finding.
2. **Realized results / gate evidence:** I ran fixture tests, probes and mutants on throwaway fixtures. This is review
   evidence for SD-286's cross-family check, not gate evidence by itself.
   - **Examined:** the two changed files, the genesis prepare and admit paths, entry-path reachability in `src/`,
     the four scan legs, the lexer against the adversarial forms listed, existing constant fixture policies, and
     the focused suite.
   - **Not examined:** the full suite (I did not rerun it), f-string fixture policies individually, the composed
     candidate with the parallel gate-core/`Judgments` build, real ledgers, operational credentials, adoption or
     migration writers (they do not exist yet), and the detector's own inherent limits (credentials split by
     non-token characters, numeric encodings), which are out of scope under SD-285.
3. **Variants:** one candidate reviewed. Two mutants of my own (MA, MB), chosen as lexer branches that no
   per-leg mutant covered. Both were derived from `270ae5b3` and discarded with byte-exact restoration. I did not
   rerun the implementer's five mutants.

VERDICT: PASS
