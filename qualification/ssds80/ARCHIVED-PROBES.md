# Review probes archived as text (F3)

Accepted by SD-292 (record item 153, 2026-12-03). Two committed review probes import `ssds` outside `orchestrator/`,
which the containment check (`orchestrator/tests/test_layout_and_fitness.py`) refuses. They are kept as evidence, not
run as live regressions, so each was renamed to `.py.txt`. Only the names changed.

| Path at `1ee2d877` and earlier | Path now | Git blob | SHA-256 |
|---|---|---|---|
| `CODE218-REVIEW-CADA46D9-D6FDC743-CODEX/test_review_c1.py` | `CODE218-REVIEW-CADA46D9-D6FDC743-CODEX/test_review_c1.py.txt` | `efec51caf2cf7e6ec393e4419758b19b785a7290` | `865d05b54a75f8a06c4def70b2b28fc694f2f92ebd9336a0950fddbdaae55ee3` |
| `ROUND220-REVIEW-26E9ED8C-CODEX/probe_review.py` | `ROUND220-REVIEW-26E9ED8C-CODEX/probe_review.py.txt` | `8dba3ac0b658608dd2dca6455237a45721b5ab94` | `d69230ca0d4cb199e38a53aed05844eddc1663962d693972dda40e8760db36b1` |

- **Links:** the two review records and their logs keep their original file names. Read those names through this table.
- **Manifest:** CODE218's `SHA256SUMS.json` is unedited and still names `test_review_c1.py`. Its record's statement that
  the manifest verifies holds for the original names. To check it now, restore that one name in a separate copy, or
  compare the digest above. ROUND220 has no manifest.
- **Running a probe again:** copy it out of the repository under its original name. That run is new evidence.
