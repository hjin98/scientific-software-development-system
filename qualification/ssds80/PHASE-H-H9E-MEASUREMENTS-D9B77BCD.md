# Phase H, part H9e: the resource measurements M1 to M5 on the final version

Protocol SSDP 7.2.1. Measured 2026-12-27 and 28 on fixture ledgers and synthetic repositories only, with H9c's harness `orchestrator/tests/ssds/resource_harness.py`. M1 to M4 were run by Claude at `d9b77bcd1691a38bdea22fee0121e9e5cb34088a` of `claude/phase-h-final` (34 parts; not an integration). M5 was built and run by Codex at `502c2bbd5881d9acc9f0387983922edfcb958214`, which differs from it only in the harness and its tests. M2 also measures `045d7a2f4`, before H1. These results stand beside `PHASE-H-H9E-MEASUREMENTS-0C909D15.md`, which measured 21 parts. The raw files are in `h9e-2026-12-27/`.

Conditions: ext4 on the real disk; Python 3.13.13, Git 2.34.1; warm page cache; 32 threads. M1, M4, M5 and the first run of M3 were made while other work ran (load 14 to 22). The later runs of M3 and M2 started when the load was below 4.

**Two findings, both small, for the stakeholder's judgement:** witness work dominates a `HARDENED` admission (M5), and a replay may be about 4.5 % slower than before Phase H (M2).

## M1: length and witnesses (medians of 5, in seconds)

| Deployment, entries | walk of the home | chain read | witness read | qualify | derive | one admission | highest sampled memory |
|---|---|---|---|---|---|---|---|
| `LOCAL_TRUST`, 100 | 0.005 | 0.081 | 0.006 | 0.011 | 0.005 | 0.63 | 51 MB |
| `LOCAL_TRUST`, 400 | 0.010 | 0.327 | 0.021 | 0.045 | 0.005 | 1.69 | 61 MB |
| `LOCAL_TRUST`, 1,600 | 0.029 | 1.790 | 0.091 | 0.204 | 0.008 | 8.45 | 98 MB |
| `TEAM`, 400 | 0.010 | 0.299 | 0.065 | 0.132 | 0.005 | 2.21 | 63 MB |
| `HARDENED`, 400 | 0.010 | 0.305 | 0.089 | 0.175 | 0.005 | 2.61 | 64 MB |

Memory stays far under the ceiling: **no finding.**

## M2: a replay of real shape (3,000 files, 150 MB, 130 absorbed commits)

Each run is the old commit, the new one and the old one again. All five complete runs are given. Totals in seconds.

| Run | Highest load | `serve`: old, new, old | digests: old, new, old |
|---|---|---|---|
| try 2 | 36 | 93.1, 140.1, 152.1 | 78.8, 93.1, 83.5 |
| **try 3, quiet** | 7 | 93.8, 90.3, 85.7 | 68.0, 66.1, 69.5 |
| try 4 | 9 | 83.0, 99.8, 135.5 | 67.7, 66.0, 67.3 |
| try 5 | 9 | 88.1, 118.1, 93.9 | 66.7, 69.2, 71.7 |
| **try 6, quiet** | 4 | 85.6, 89.4, 85.0 | 66.2, 64.8, 66.5 |

The rule for a finding: the new total stands above both old ones by more than those differ; the plan asks for a quiet machine. After try 2 the run was repeated until two runs had a load below 8 throughout. That condition was set before those runs, and only the load decided, not the timing. For try 2 the highest load is the one seen at its end.

- *Digests.* Try 2 met the rule. Neither quiet run did: the new version was below both old ones in each. Not reproduced.
- *`serve`.* **A finding.** In try 6, the quietest, the new total stands 3.8 s above both old ones, which differ by 0.6 s: about 4.5 %, or 0.03 s a step. Try 3 does not show it. Try 5 meets the rule too, but was not quiet.
- *Likely cause, inferred and not proven:* the new version starts 36 Git processes a step where the old one started 33 (4,681 against 4,291), and 390 processes at about 10 ms each make 3.9 s.

The blobs and bytes read are equal, and the highest sampled memory is too (about 515 MB). In every run the re-derivation equals its own digests.

## M3: several writers

*Imports of 1 MB each, all past the check together.* Overshoot sampled, in MB; I is the sum of the estimates in flight.

| Writers | I | over the cap, every run | under the floor: busy | quiet 1 | quiet 3 | quiet 4 | quiet 5 | quiet 6 |
|---|---|---|---|---|---|---|---|---|
| 2 | 2.03 | 0.51 | 1.41 | **4.01** | 0.53 | 0.54 | 0.55 | 0.65 |
| 4 | 4.05 | 2.53 | **9.57** | 2.62 | 2.77 | 2.00 | 2.77 | 2.77 |
| 8 | 8.10 | 6.58 | 7.70 | 6.67 | 7.41 | 7.06 | 7.00 | 6.68 |

The rule: an overshoot above I is a finding to reproduce. Two floor trials were above I, and neither came back in the four runs after them: **no finding.** The floor counts the free space of the whole filesystem, so it includes what other programs write. In both trials the calibration just before saw 8.1 and 13.9 MB of free space go while it imported 1.0 MB. The cap counts only SSDS's home, and it does not move between the runs. Quiet run 2 did not start, because its folder name was taken.

*Ordinary admissions* never overshot. The longest wait for a lock was 0.28 s.

## M4: a run that passes the cap

Outputs 1, 10 and 50 MB above a small cap: the home stood 1.002, 10.002 and 50.002 MB above it before cleanup and was under it after. The run's own files explain each crossing, as SD-357 describes: **no finding.**

## M5: local Git witnesses

*400 entries, medians of 5, in seconds.*

| Class | walk of the home | chain read | witness read | qualify | derive | one admission | witness reads and writes within it | highest sampled memory |
|---|---|---|---|---|---|---|---|---|
| `TEAM` | 0.012 | 0.304 | 0.338 | 0.134 | 0.005 | 3.84 | 1.626 and 0.194 | 72 MB |
| `HARDENED` | 0.011 | 0.334 | 0.534 | 0.188 | 0.006 | 4.92 | 2.320 and 0.278 | 73 MB |

**A finding.** Witness work is 54.0 % of a `HARDENED` admission (52.7 to 55.1 %, all five) and 47.7 % of a `TEAM` one (46.4 to 48.2 %). The plan takes "witness time dominating an admission" as the sign for Manual §32's reopen trigger. The Manual's own words are that witness latency on the Admission path "proves unacceptable", which is the stakeholder's judgement. A local repository shows no network time, so a remote witness can only be slower.

*Ordinary admissions by 2, 4 and 8 writers,* one trial per row in both classes: on one ledger one writer succeeds and the others are refused because the ledger moved; on a ledger each, all succeed. The longest wait for a lock was 0.72 s. No overshoot. One admission adds 38.6 kB in 9 loose objects (`TEAM`) or 51.4 kB in 12 (`HARDENED`) outside the home.

## What is not shown

No bound and no enforcement: samples can miss a peak. No full disk, no loss of power, no remote witness, nothing on a real ledger. H9R6's trigger for a shared reservation is not met: its first condition fails, and caps invented by a trial never count for the second. Two starts, one of M4 and one of M2, were refused by SSDS because a long or random folder name looked like a token to the check of what a genesis records, a known limit (`M2-refused.log`). Both ran on a shorter path.
