# Phase H, part H9e: the resource measurements M1 to M4

Protocol SSDP 7.2.1. Measured 2026-12-26 on fixture ledgers and synthetic repositories only, by Claude, with H9c's harness `orchestrator/tests/ssds/resource_harness.py`, at commit `0c909d15c437d643c5455a0a1110695292e7c2b4` of the scratch combination `claude/phase-h-combined` (21 parts; not an integration). M2 also measures `045d7a2f4`, before H1. Every repeat, the load at each trial, the versions and the harness's own limits stand in `h9e-2026-12-26/M1.jsonl` to `M4.jsonl`.

Conditions: ext4 on the real disk; Python 3.13.13, Git 2.34.1; warm page cache; other work ran on the machine (load 13 to 20 on 32 threads), so times are rough and the filesystem was not quiet. One workload at a time.

## M1: length and witnesses (medians of 5, in seconds)

| Deployment, entries | walk of the home | chain read | witness read | qualify | derive | one admission | highest sampled memory |
|---|---|---|---|---|---|---|---|
| `LOCAL_TRUST`, 100 | 0.005 | 0.071 | 0.006 | 0.011 | 0.005 | 0.56 | 50 MB |
| `LOCAL_TRUST`, 400 | 0.010 | 0.333 | 0.025 | 0.045 | 0.006 | 1.70 | 58 MB |
| `LOCAL_TRUST`, 1,600 | 0.029 | 2.203 | 0.089 | 0.207 | 0.010 | 8.48 | 84 MB |
| `TEAM`, 400 | 0.010 | 0.328 | 0.067 | 0.131 | 0.006 | 2.19 | 59 MB |
| `HARDENED`, 400 | 0.010 | 0.334 | 0.096 | 0.183 | 0.006 | 2.48 | 60 MB |

Memory stays far under the ceiling (half of the installed memory), so nothing here changes a decision. An admission grows somewhat faster than the ledger. This is F-H9-4 as known (H9R9), to be looked at again when a ledger reaches 1,000 entries. The admission's time includes two calibration walks and the fixture's signature by `ssh-keygen`. The entries are small and the derivation is that of a plain ledger; M2 has the real-shaped one.

## M2: a replay of real shape (3,000 files, 150 MB, 130 absorbed commits)

| Order | Commit | `serve` | digests | Git processes | highest sampled memory |
|---|---|---|---|---|---|
| 1 | `045d7a2f4` (before H1) | 160.5 s | 71.5 s | 4,291 | 515 MB |
| 2 | `0c909d15c` | 166.6 s | 81.2 s | 4,681 | 512 MB |
| 3 | `045d7a2f4` | 179.8 s | 77.6 s | 4,291 | 515 MB |

The rule for a finding: the new total stands above both old ones by more than those differ. For `serve` it stands between them. For the digests it is above both, by 3.6 s where the old ones differ by 6.1 s. **No finding.** The new version starts three more Git processes per step (9 %). Each run's re-derivation equals its own digests; digests of different runs differ, because each run makes its own key.

## M3: several writers

*Imports of 1 MB each, all past the check together* (overshoot sampled; I is the sum of the estimates in flight):

| Writers | I | over the cap | under the floor |
|---|---|---|---|
| 2 | 2.03 MB | 0.51 MB | 0.72 MB |
| 4 | 4.05 MB | 2.53 MB | 3.68 MB |
| 8 | 8.10 MB | 6.58 MB | 7.17 MB |

No overshoot is above I: **no finding.** The next check refused every writer in all six trials. The floor trials include what other programs wrote meanwhile.

*Ordinary admissions:* on one ledger, one writer succeeds and the others are refused because the ledger moved; on a ledger each, all succeed. The longest wait for a lock was 0.28 s (8 writers on one ledger). *Calibration:* a file of one byte grows the home by 4,097 bytes, because its folder grows (F24, Q-H9-1).

H9R6's trigger for a shared reservation is not met: its first condition fails, and caps invented by a trial never count for the second.

## M4: a run that passes the cap

An output 1, 10 and 50 MB above a small cap: the home stood 1.002, 10.002 and 50.002 MB above it before cleanup. After cleanup, and at the next check, it was under the cap again. The run's own files explain each crossing, as SD-357 describes: **no finding.**

## What is not shown

No bound and no enforcement (samples can miss a peak); no full disk; no loss of power; no real or remote witness (M5 waits for H3); nothing on a real ledger. The first start of M4 made no measurement: SSDS refused the fixture home because its long temporary path looked like a token to the check of what a genesis records; a shorter path was used for all four. H9R7's three enforcement tests in `test_phase_g_step13b.py` pass at this commit in the interim run, not timed beside M1.
