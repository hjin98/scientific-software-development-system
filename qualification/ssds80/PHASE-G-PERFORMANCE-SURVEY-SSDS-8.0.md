Governing SSDP version: 7.2.1.

# SSDS 8.0: time and storage survey of the deterministic machinery (Phase G, 2026-12-17)

Naming: this survey's "step 12" (12a, 12b, 12c) is the Phase G plan's step 13 (13a, 13b, 13c), since step 12 is
the plan's exit (plan §3.10, revision 90).

Status: survey by the author, Claude Opus 5.5, at the stakeholder's request. It proposes and changes nothing by itself:
each change it names is the stakeholder's to schedule, and a change to accepted D3 (the Manual or the catalogue)
goes through its own acceptance. Measurements were taken on synthetic data in the author's scratch space on
`claude/g11` at `41c7ed799`. They are single runs on a lightly loaded machine (load 2.7), so treat them as orders of
magnitude.

The stakeholder asked: "we should systematically consider how the SSDS's deterministic machinery, that is, the
program, should be optimized in terms of space (storage) and time (compute)... if the current data structure and
storage format is not great for fast processing, consider better alternatives. Tiered cache system is an option to
prevent repeated computation or traversal of 'hot' or 'recent' history".

## 1. What is stored, and whether it duplicates Git

| Store | Holds | Overlap with Git | Verdict |
|---|---|---|---|
| Product repository (observed) | the content and its history | — | SSDS writes only `.ssds/` there |
| Ledger repository (bare, under the SSDS home) | one commit per entry (`entry.json`, `entry.sig`), first-parent chain | copies of the observed commits' objects (`ledger/append.py`, `import_commits`) | **Intended.** The ledger must keep the evidence its entries cite even if the product repository is rewritten or garbage-collected. One extra packed copy, linear in the product's history. Sharing the product's store through alternates is refused on purpose, since the product's store could then change what the ledger relies on. Keep. |
| Derived state | nothing persisted in normal use: every command re-derives | none | see §3 |
| PEM (`PROJECT-ENGINEERING-MEMORY.md`) | lessons and rationale in prose | none | different purpose; not redundant |
| Rehearsal only | the copy, the pilot repository and the pilot ledger | three more copies of `mdstats` | temporary, kept until the G2 gate review (SD-335 (iv)) |

Other programs: SSDS ignores other tools' refs in the observed repository (`mdstats` holds `refs/coord/*` and
`refs/codex/*`), and its ledger lives in its own repository, so there is no conflict.

## 2. Measured costs

| Operation | Where | Measured | Scaling |
|---|---|---|---|
| Read the ledger | `ledger/read.py` `read_raw` (one `cat-file --batch` process) | 3,000 entries in 0.18 s (0.06 ms each) | linear in entries, per command |
| Verify a host signature | `ledger/signatures.py` `verify_host` | 0.09 ms each | linear in entries, per command |
| Fold the chain (S0) from genesis, absorptions only | `derivation/history.py` | 0.009 s at 400 entries; one tree read in all | effectively flat at this shape |
| Resume the fold from a checkpoint | `History.checkpoint` / `_resume` (§5.9) | 0.008-0.009 s; checkpoint 4-23 kB | built and tested, **never called** by any command (`cli.py`, `api/`) |
| Read a whole tree | `content/git.py` `read_tree` | 3,000 files, 150 MB: 0.77 s and 150 MB in memory, every time | linear in tree bytes, per tree read |
| Diff two trees | `git diff-tree -r` | 11 ms for the same tree pair | linear in changed paths |
| Walk one tree's objects | `rev-list --objects` | 10 ms | linear in tree entries |
| Per-position intake diffing (earlier record) | step 2d's check, Phase G plan §9 | 5.3 s for 150 positions over 2,000 small in-memory files | linear in positions, per command; each position needs two trees |

## 3. Findings

- **F-PERF-1, whole-tree materialization.** `read_tree` reads every blob of a commit into a Python `bytes` map, even
  when only a few paths changed since the last tree it read. At `mdstats` size that is 0.77 s and 150 MB per tree.
  A step that needs two trees (intake, foreign changes) pays this twice. If that diffing runs over every position on
  every command, as step 2d's record describes, real Git trees turn its 5.3 s into roughly 150 × 2 × 0.77 s ≈ 230 s
  per command. **Whether the pilot's `UNGOVERNED` subjects trigger that path is unmeasured; 11e measures it.**
- **F-PERF-2, a count-bounded cache of byte-heavy objects.** `History._view` caches up to 256 tree views by count,
  and each holds a whole tree's bytes. Trees share no blob bytes between them, so 256 views of a 150 MB tree could
  reach about 38 GB. The synthetic chain read only one tree, so the bound was not approached; the risk lies in
  queries that look at many positions.
- **F-PERF-3, re-derivation per command (corrected).** The author first said re-deriving from genesis makes the
  total work grow with the square of the steps. Measured, the S0 fold of an absorption chain is cheap (9 ms at 400
  entries), so **that claim was wrong for the fold.** What does recur per command is the linear read and
  verification of the whole ledger (§2: about 0.15 ms per entry, so about 1.5 s at 10,000 entries) and any
  per-position tree work (F-PERF-1). The checkpoint mechanism that would bound this exists and is tested, but no
  command uses it.
- **F-PERF-5, the ledger repository is never repacked under SSDS's control.** No SSDS code runs `repack`, `gc` or
  `pack-objects` on the ledger. *Corrected at plan revision 91:* the ledger fetch sets no `gc.auto`, so Git's own
  `gc --auto` may run there unplanned; 13b turns it off and 13c owns a controlled repack. Each entry adds a commit, a tree and two blobs as loose files, each
  fsynced alone (`_DURABLE`); small fetches add loose objects too. Over 10,000 entries that is over 40,000 small
  files, slower lookups and wasted inodes. Content addressing makes repacking safe in principle, but it rewrites
  the authority store's files, so it needs its own durability and crash rule.
- **F-PERF-6, revision digests rehash whole regions.** `TreeView.cid` hashes, for a prefix-scoped unit, the path,
  mode and normalized bytes of every file in the region in one SHA-256 pass (`content/view.py`). A coarse region of
  `mdstats` is tens of MB, rehashed for every view of every tree, even when the region's subtree is byte-identical
  to the previous tree's.
- **F-PERF-4, ancestry queries without the commit-graph.** GR41 sets `core.commitGraph=false` for trust reasons.
  Ancestry questions (`merge-base`, reachability) then walk commit headers, which is fine at `mdstats`'s 184
  first-parent commits but grows with history. This is noted, not measured.

## 4. Principles for any optimization

1. **Derived data stays derived.** The ledger and the content repositories are the only authority. Every cache is a
   pure function of content-addressed inputs plus a version stamp (`DERIVATION_VERSION`, the analyzer identity, the
   schema). A miss, a mismatch or a damaged cache recomputes, and the result equals the from-scratch result
   (catalogue §5.9 already requires this of checkpoints).
2. **Use Git's content addressing as the cache key.** A blob, tree or commit identity fixes its content, and a ledger
   entry's digest chains every earlier entry. So "the parse of blob X", "the region map of tree T" and "the fold
   through entry E" are each exactly keyed by an identity already in hand. No invalidation logic is needed, only
   eviction.
3. **Persistent caches are untrusted inputs.** Phase D's review noted that an unkeyed checksum does not authenticate a
   coherently rewritten private cache. A persisted cache is either signed with the host key (as entry checkpoints
   already are) or treated as a hint that is cheaply re-verified before use.
4. **Bound caches by bytes, not by count.**
5. **Measure before building.** The plan's existing rule for 11e stands: if the measured cost makes 11e impractical,
   move the baseline later first (index 150 gives 33 steps), and §8's cost trigger applies.

## 5. The stakeholder's further direction

While this survey was being written the stakeholder added: "I mean you are the algorithm expert here, so whatever
algorithms you see out there that would improve whatever scaling on paths that are critical, use them. Be creative.
Do no be shy with the computational tricks you know." §6 is therefore a catalogue of techniques per critical path, not
only caching. Every technique keeps every derived value bit-identical to today's, or is marked as a format change
that needs its own acceptance.

## 6. Algorithms by critical path

§6 lists what is possible; §7 decides, by cost model, which to build now and which wait for a trigger.

Notation: N ledger entries, F files in a tree, B tree bytes, Δ paths changed between two trees, d directory depth,
R regions (units).

### 6.1 Reading content: Merkle-aware lazy trees (fixes F-PERF-1, F-PERF-2)

- **Lazy, content-addressed trees.** A tree becomes a map path → (mode, blob id), from `ls-tree` (10 ms), and the bytes
  are fetched on first use through one persistent `cat-file --batch` process into a **blob store keyed by blob id**,
  LRU-bounded in bytes. Blobs are immutable, so the store needs eviction but never invalidation. Two trees sharing
  99% of their files share 99% of their memory: 256 views of `mdstats` cost about one tree's bytes, not 38 GB.
  Cost per new tree: O(F) identities plus O(bytes of blobs not yet held), instead of O(B).
- **Merkle subtree skipping.** Git trees are a Merkle DAG: equal subtree identity means equal content below it.
  Comparing two trees by walking both from the root and descending only where identities differ costs O(Δ·d), not
  O(F). This is how `diff-tree` gets 11 ms against 770 ms, and it serves every "what changed" question (foreign
  changes, intake, write scope, step 2d's per-position diffing).
- **Hash-consed directory nodes.** Directory nodes are interned by tree identity, so successive trees are persistent
  data structures sharing every unchanged subtree, the same structural sharing a HAMT or persistent map gives.
- **Bytes only where bytes matter.** Region membership of prefix scopes, sizes and identities need no blob bytes
  at all. Only anchor/symbol scopes, normalization and analyzers read bytes, and only for files in their scope.

### 6.2 Revision digests: memoization keyed by Merkle identity (fixes F-PERF-6)

`cid` for a prefix term is a pure function of (the term, the structure that shapes its region, the files in the
region with their modes and bytes). Whenever the region is exactly "everything under prefix P minus nested units",
the files are fixed by P's **subtree identity** together with the nested units' scopes. So `cid` is memoized under
the key (term, the whole structure's digest, P's subtree identity); keying on the whole structure is conservative,
since a narrower key would need a proof of which units can shape the region and recomputed only when that subtree
changes. For `mdstats`'s coarse regions an absorption touching one top-level directory rehashes one region, not
thirteen. The digest value is unchanged, so every recorded revision stays valid. Per-blob `normalized(...)` output is
memoized by blob identity in the same way. Anchor and symbol terms key by blob identity and the term.

### 6.3 Derived queries: demand-driven incremental computation

The derivation is a large set of pure queries (regions, ownership, cids, revs, findings, obligations) over
content-addressed inputs. That is the setting of **self-adjusting / demand-driven incremental computation** (Adapton;
the Salsa "red-green" algorithm behind rust-analyzer; Shake-style build systems with **early cutoff**):
- each query records which inputs and sub-queries it read;
- when a new position arrives, only queries whose inputs changed are re-executed (red), and a re-executed query
  that produces the same value stops propagation (early cutoff: a changed file whose region's `rev` is unchanged
  re-triggers nothing downstream);
- unchanged queries are confirmed green without running (O(dependencies), not O(work)).

Per position the work becomes proportional to what actually changed. For `UNGOVERNED`/`OPAQUE` subjects most queries
are trivially green. This is a larger, D4-internal change, worth it only once 6.1, 6.2 and 6.4 are in and measured.

### 6.4 The ledger: verified prefixes and incremental folds (F-PERF-3)

- **Verified-prefix memo.** Entry digests chain every earlier entry (a hash chain, a degenerate Merkle tree), so
  "the chain verified through entry E with digest D" depends only on D and the key set. A T1 record (host-signed,
  like entry checkpoints) lets a command verify only the entries after D: O(new entries), not O(N).
- **Wire the existing checkpoints.** `History.checkpoint` / `_resume` exist and are tested for equality with the
  from-scratch fold. A command loads the newest valid checkpoint, folds the new entries, and writes a checkpoint
  every K entries, with K chosen so resume costs at most a bounded fold.
- **Incremental indices.** `index_records` rebuilds a dictionary over all entries per call. It becomes an
  append-only index kept in the checkpoint, extended by new entries: O(new) per command.
- **Parallel verification.** Signature checks are independent, so verification of a cold chain splits across cores.
  Ed25519 batch verification was considered and is **not** recommended: batch and single verification can disagree
  on edge-case signatures (cofactor handling), and acceptance must not depend on how verification was grouped.

### 6.5 Git operations

- **Completeness checks by boundary, not by `--all`.** `rev-list --objects <new> --not --all` marks every ref's
  objects uninteresting, which grows with refs. With the previous ledger tip as the single boundary
  (`--not <previous>`), or with the 6.1 diff giving exactly the new object identities checked in one
  `cat-file --batch-check`, the cost is O(new objects + Δ·d).
- **Batched fetches during replay.** Absorbing k pilot commits with k fetches pays k negotiations. Fetching the
  whole replay range once and then absorbing entry by entry keeps each entry's evidence identical and pays one
  negotiation.
- **Our own reachability index (F-PERF-4).** Git's commit-graph is off for trust reasons. SSDS can build its own
  generation numbers and changed-path Bloom filters (the technique Git's commit-graph uses) from commit objects it
  has already verified, as a T1 cache keyed by commit identity. Ancestry then costs O(1) to reject and
  O(walk between generations) to confirm, and "did commit C touch region R" is a Bloom filter probe with no tree
  walk.
- **Ledger maintenance (F-PERF-5).** A maintenance command repacks the ledger in one crash-safe step (new pack,
  fsync, index, then remove loose objects only after the pack is durable) and keeps a multi-pack index. Git 2.37 and
  later can batch fsyncs (`core.fsyncMethod=batch`); this machine has 2.34.1, so that waits on the Git upgrade
  already open as Q21.

### 6.6 Storage format

- Entries stay JSON in signed commits: the format is the authority, and it reads at 0.06 ms per entry. A derived,
  rebuildable index (SQLite or a flat sorted file) goes in T1 only if record queries come to dominate.
- Blob bytes are never duplicated in memory (6.1) and never copied on disk beyond the ledger's one deliberate copy
  (§1). Very large blobs that no analyzer reads (`data_or_binary`, `image_or_document`) are identified by blob
  identity and size alone, without reading their bytes.

## 7. Cache discipline: where a cache pays

The stakeholder then added: "And by the way, cache is just one simple, but general trick I know to save repeated
compute. You should use it with discretion. Consider load time difference between CPU cache, RAM and disk storage,
and hit rate etc. I don't know where cache could be used, you know the program architecture better than I do."

A cache pays only when hit rate × (miss cost − hit cost) exceeds its upkeep: memory, writes, a trust rule, a
correctness proof. Typical access costs are L1-L3 CPU cache 1-40 ns, RAM about 100 ns, an NVMe random read 20-100 µs,
and an fsync 1-10 ms. Measured on this machine: a Python dictionary hit 36 ns (interpreter-bound, so CPU-cache
effects are second-order except in hot inner loops); SHA-256 at 2.1 GB/s; a memory copy at 0.7 GB/s; a Git process
spawn 1.0 ms; `import ssds.cli` 0.24 s and 52 MB; one blob through `cat-file --batch` about 0.26 ms (0.77 s for
3,000 files, about 195 MB/s, with the pack already in the OS page cache, so the cost is decompression, the pipe and
building Python objects, not the disk).

| Candidate | Miss cost it saves | Hit cost | Expected hit rate in replay | Upkeep | Verdict |
|---|---|---|---|---|---|
| Blob store by blob identity (RAM) | 0.26 ms per file, about 0.77 s per tree | 36 ns | 1 − Δ/F between consecutive trees, above 99% | bytes of the working set, about one tree, bytes-bounded | **build (12b)**: the largest win |
| Merkle subtree skipping | O(F) walks | — | — | none: an algorithm, not a cache | **build (12b)** |
| `cid` by (term, structure digest, subtree identity) (RAM) | per region: SHA-256 of tens of MB (5-20 ms) plus the concatenation copy (`b"".join`, about 50 ms at 0.7 GB/s) | 36 ns | the share of regions unchanged per step, 12 of 13 for `mdstats` | about 100 bytes per entry | **build (12b)**, together with streamed hashing (`update` per field, the same digest, no copy) |
| `normalized` output by blob identity | the normalization pass | — | as the blob store | a second copy of the bytes | **don't cache the copy.** Cache one flag per blob ("normalization is the identity") and reuse the original bytes |
| Tree views (`History._view`) | rebuilding ownership maps | 36 ns | concentrated on the current and previous position | each view pins derived maps | **shrink**: a recency bound of about 4, not 256 by count |
| Persistent S0 checkpoint (disk) | the fold: 9 ms at 400 entries | about 1-2 ms load, parse and verify, plus an fsynced write every K entries | high | a trust rule and a format | **not now.** It pays when the fold exceeds about 1 s; trigger: a measured fold above 0.5 s per command |
| Verified-prefix marker (disk) | 0.15 ms × N | one signed read, about 0.1 ms | high | a trust rule | **not now.** Trigger: N above about 5,000, or verification above 0.5 s per command |
| Persisted record index (disk) | rebuilding the index over N entries | file read | high | format and trust | **not now**, same trigger |
| Own reachability index with Bloom filters (disk) | commit walks: milliseconds at 184 commits | — | — | format and trust | **not now.** Trigger: ancestry queries above 100 ms |
| Analyzer results by blob identity | unknown | 36 ns in RAM | high | depends on the result size | **measure in 12a** first |
| A resident SSDS process (daemon) | 0.24 s start-up per command | — | — | shared mutable state across commands, invalidation, a trust surface | **rejected.** Run one process per replay range instead, and import lazily |

Non-cache measures that beat caching here:
- **Avoid the work** with Merkle skipping, streamed hashing and lazy bytes.
- **Pay fixed costs once:**
  - one process and one fetch per replay range, not per commit;
  - one persistent `cat-file --batch` process, not one spawn per object (1 ms each).
- **Keep disk access sequential:** a repacked ledger (F-PERF-5) reads packs sequentially with delta compression,
  instead of opening 40,000 loose files.
- **Hot inner loops** (line ownership, span intersection) use sorted arrays with binary search over flat tuples,
  not per-object scans. They are touched only if 12a's profile shows them hot.

## 8. Tiers, revised

| Tier | Holds | When |
|---|---|---|
| T0, in-process, RAM | blob store (bytes-bounded), interned tree nodes, `cid` memo, normalization flags, a 4-view recency cache | 12b |
| T1, persistent | nothing yet; checkpoints, verified prefix, record index and reachability index each wait for their trigger above | on trigger, with a trust rule |
| T2, Git's store | packs, repacked by a crash-safe maintenance command | 12c |

## 9. Recommended order, revised

1. **12a, the harness.** A synthetic `mdstats`-sized generator (3,000 files, 150 MB, realistic churn, coarse
   `UNGOVERNED` regions). It reports per command: wall time, peak memory, start-up, Git spawns, bytes read, and a
   profile of the top functions. This gives the "before" numbers, including what the analyzers cost.
2. **12b, T0 and the fixed-cost measures:**
   - lazy content-addressed trees with Merkle skipping, a bytes-bounded blob store, the `cid` memo with streamed
     hashing, normalization flags, a small view cache;
   - a replay command that absorbs a range in one process with one fetch.

   It is D4 only, and acceptance is equality with T0 off across the determinism generators and the harness, plus a
   memory bound.
3. **11e on the optimized code**, the real-size measurement.
4. **12c:** ledger repacking (crash-safe), boundary completeness checks.
5. **Persistent caches and incremental queries** (§6.3) only when a trigger in §7 fires. Each is detailed, checked
   and built under this plan's cycle and asked for separately.

## 10. Resource limits

The stakeholder then set limits: "The program should set the limit to how much it can load into the RAM depending on
how much RAM is installed on the machine. This is also true for the disk storage. There needs to be some limit. This
is configurable, but by default should not take up memory and disk storage from other program and the system. I will
say a conservative 50% of installed ram should be a default ceiling. For storage, there should also be a default
limit that's large enough for most projects. Let's say it is 20 GB for now, or some number you think is
appropriate."

**Memory.**
- **Ceiling.** By default, 50% of installed RAM, or of the container's memory limit when one is set and lower
  (cgroup `memory.max`). Configurable as a fraction or in bytes. On this machine: 62 GB installed, so 31 GB.
- **Budgets, not process limits.** `RLIMIT_AS` is rejected: it limits virtual address space, which Git's
  memory-mapped packs inflate without using RAM. Instead:
  - the large consumers live inside the ceiling: the blob store and the other T0 caches evict to stay under it;
  - lazy trees and streamed hashing keep working memory at about the largest single blob plus metadata, so even a
    very large project fits a small budget;
  - SSDS checks its resident size (`/proc/self/status`, plus its `cat-file` child) at batch boundaries.
- **When the limit is reached.** If the ceiling is reached with the caches already empty, the command stops with an
  operational resource error: no ledger write, never a partial or different answer, like `AppendUnavailable` today.
- **Limits change speed, never results.** Acceptance: every derived value under a tiny budget, which forces constant
  eviction, equals the value under a large one.

**Disk.**
- **Cap.** By default 20 GB for the whole SSDS home: ledgers, any future persistent cache, drafts. Configurable.
  The author agrees with 20 GB. A ledger holds about one packed copy of its project's history (about 150 MB for
  `mdstats`), so 20 GB fits all but data-heavy projects, and those should raise it deliberately.
- **Free-space floor** (proposed by the author). SSDS never writes if the filesystem's free space would fall below
  10 GB. Configurable. A fixed floor rather than a percentage: 10% of this machine's 920 GB disk would be 92 GB,
  more than the 35 GB free today, and would block SSDS entirely. On this machine now, SSDS may use up to its 20 GB
  cap and would always leave at least 10 GB free. **Note for the stakeholder: this disk is 97% full.**
- **What happens at the limit.**
  - Derived caches are evicted first.
  - Authority data (ledger entries and the objects they cite) is never evicted.
  - A write that would exceed the cap or break the floor is refused before it starts, with an operational error
    stating the space needed. Reads stay allowed.
  - Fetched object sizes aren't known in advance, so a fetch is checked before (by estimate) and after (by
    measurement). If it overran, the entry is not appended, and the unreferenced objects are left for the
    maintenance command (12c) to prune.

**Where the settings live.** Core configuration already has one validated TOML owner with closed sections
(`core/config.py`, the SSDS home of Manual §26.3). A closed `[resources]` section there, with environment overrides
for one-off runs, is the natural place. 12b's detailing settles it, and any Manual §26.3 clarification goes through
its own acceptance.

**Order.** The limits belong in 12b with the blob store, since the store is what the memory ceiling bounds, and
12a's harness measures behavior under a small and a large budget.
