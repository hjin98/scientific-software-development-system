# SD-323 RecordedAuthor fixture repair

The stakeholder authorized this separate repair under SSDP 7.2.1. The baseline is
`1b25604c9d9b4a7d4b3303af9895ea2077cc279a`. Its SD-323 suite finished all 296 modules with one
error in G03. The case passes on `1360dfc7` and reproduces on a clean export of the SD-323 baseline.
The baseline and this repair have the identical production subtree
`a03f02c83c7bca55b122ff46ea35a752b4c2468b`. The executable test change is confined to
`orchestrator/tests/ssds/test_gate_slice2b_repair.py` in `df2c8c723b4f275928e71f3c004d9189c5bd2530`,
tree `adc4770d107a708b2dfc32023ff70c6fea81c9bd`.

## Signed contrast

SD-323 makes the frame acceptance route see the authenticated producing lineage. G03's
fixture intentionally records the holder among the candidate's authors. The input identifying
that holder has no stored launch attestation, so the lineage also includes `UNKNOWN`.
The baseline fixture named no eligible independent human and still expected a fresh-agent
task. Dispatcher issued no `ACCEPT` task. The test then raised `StopIteration`.

The repaired fixture gives both humans policy authority to accept content. The gate holder's
authorship excludes them from independent content acceptance. The signed holder attempt and
its deliberately false non-authorship claim are admitted together. The acceptance is classified
nonindependent. The peer's unattested attempt is also admitted as nonindependent. Both leave the
content obligation open. In that state the holder signs a qualified gate ACCEPT and then explicitly
supersedes it with REJECT. The gate goes from `P/OPEN` to `F/REFUSED`. Later the peer's signed
acceptance and real non-authorship attestation discharge only the content obligation. The gate
remains refused. The qualified gate decision cites the author's retained result and makes no
fresh-agent coverage claim.

## Cross-family review

All three packets were read-only and authorized for Claude. Their retained receipts identify
only `claude-opus-5-5`. No tool execution or Git verification was available to the reviewer.
The implementer checked the Git identities and ran the signed cases separately.

| Reviewed commit | Independent outcome | Receipt SHA-256 |
|---|---|---|
| `5dab3dff` | Changes requested. Policy alone excluded the holder, and the test needed a direct signed-lineage check and independent classification discriminators. | `fbd35b1dddf9de9853aa72ea2e08cb82756b4daa974259855e0432e5fa8a99a2` |
| `5c255c0d` | Earlier gaps fixed. The gate decision still followed the peer acceptance, and the deliberate false assertion used the helper for genuine attestations. | `94463df4b2dff72591e35acd6ef467c09c0c1a1469646de8a79da8c9f127c444` |
| `4989e36d` | No material blocker. Gate decisions act while content ACCEPT is open. The false claim is built expressly as a negative. Reviewer recommends verifying its admission and position. | `5df714f4e0ce5f9b2ebf85def63e40499b451d8521fd5632b3966e162ee8bb91` |

The final reviewed packet SHA-256 is
`4169f52f5ba9a81a749c6ad3685b4fe17e7bfc3e6834fededfa5c6768738ccac`. Its request SHA-256 is
`639d6164df7ad59ce8e107ab96f65e1b7d5d15d72df8a67ff64aa4f366b26128`. In the final test-only
checkpoint `df2c8c72`, the negative requires the entire submission to be admitted, and checks
that the false attestation has the same authenticated position as the verdict it names.

## Verification bindings

- At `5dab3dff`, all 60 tests passed across the affected repair module, the SD-323 frame-acceptor
  module and fitness. These exercises share the final production subtree. Only the RecordedAuthor
  case changed after this run and was rerun at its final binding.
  `done/87-codex-sd323-exact-regression.log`, SHA-256
  `51d5b26db839250ea7baa51df5a48e3b4497a00c3da125662e37751fa6ecbb48`.
- The final case passes at `df2c8c72` and on a throwaway export of exact A22 candidate `93dc9204`
  with that one test file overlaid. The frozen A22 branch and its ongoing full suite retain their
  original test files. The overlay is a focused compatibility check, with no branch integration.
  `done/96-codex-sd323-verified-comparison.log`, SHA-256
  `695de533e8a1107bdc6a989317eb03b5b59a335e7aa4c4b92170e9a712b62100`.
- Two independent source mutations on disposable copies of `df2c8c72` were detected by the
  signed test. Ignoring the known-author check made the holder's FALSE attestation count.
  Ignoring the attestation requirement made the unattested peer count. Each failed the
  intended nonindependence assertion. `done/97-codex-sd323-final-mutations.log`, SHA-256
  `e70b47979fc3432146864c126f898fcbbcac1e7aa14f700682be7964a0285241`.

This repair addresses the known SD-323 fixture failure. No complete new baseline suite,
integration decision, or A22 full-suite result follows from the targeted checks.

## Full affected-module reruns

The exact SD-323 baseline `1b25604c9d9b4a7d4b3303af9895ea2077cc279a` ran 5,437 tests in
296 modules, with 11 skips, three expected failures and one error in `RecordedAuthor`. Frozen
A22 `93dc9204b532e1142d0861593bb483f987e390ec` finished with the same sole error. Both failing
modules were rerun offline through separate exports with the final fixture from `df2c8c72`
substituted as the only test-file change. All 16 tests passed on each export. The harness
checked the two production subtree hashes and the exact prior and replacement fixture blobs.

| Retained evidence under the scratch directory | SHA-256 |
|---|---|
| `l9g4/full-1b25604c/summary.txt` | `4b4a1f8981ab0ba4d53e2fdf9b1dc23263a2471cb64f1d5d4c58ee4c6dcbfd13` |
| `l9g4/full-1b25604c/tests.ssds.test_gate_slice2b_repair.log` | `7942682786a59b481668d328f04003379ca5595006f300e69e72566f26c8234c` |
| `manual-contain/done/99-codex-sd323-full-module-overlay.log` | `750458ebaa003d3328757529ef8f638d5ec43f90275bf6d40b88712301f9122c` |
| `manual-contain/done/98-codex-a22-sd323-full-module-overlay.log` | `d73f1df38c85ca838b31a45e8029e65bda59a08a045c435b4a1e000e5c6b5c7e` |
| `manual-contain/done/100-codex-a22-suite-handoff.log` | `f0f2495504fdc7017a34f40c630723c26b0152ad10ed8947a1aaadc95f6e6c2a` |

The original full-suite logs and the repaired module reruns retain distinct tested identities.
Integration of the SD-323 branch follows the separate L9g.4 integration decision.
