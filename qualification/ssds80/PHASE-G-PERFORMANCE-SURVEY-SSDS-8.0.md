Governing SSDP version: 7.2.1.

# SSDS 8.0: time and storage survey of the deterministic machinery (Phase G, 2026-12-17)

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
- **F-PERF-5, the ledger repository is never repacked.** No SSDS code runs `repack`, `gc` or `pack-objects` on the
  ledger, and every Git call sets `gc.auto=0`. Each entry adds a commit, a tree and two blobs as loose files, each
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

## 7. Proposed tiers

| Tier | Holds | Key | Lifetime | Cost to build |
|---|---|---|---|---|
| T0, in-process | blob bytes; interned directory nodes; memoized `cid`, normalization and parse results; query dependency graph (6.3) | blob, tree, commit identity (+ term, structure part, analyzer version) | one command; bytes-bounded LRU | D4, no format change |
| T1, persistent local | S0 checkpoints; verified-prefix marker; record index; generation numbers and Bloom filters; analyzer results | checkpoint key; entry digest; commit or blob identity + version | rebuildable; host-signed or re-verified before use | medium; a trust rule for the stakeholder, likely a Manual clarification |
| T2, cold | Git object store, repacked | object identity | permanent | maintenance command (6.5) |

## 8. Recommended order

1. **Step 12a, the measurement harness.** A synthetic `mdstats`-sized generator: 3,000 files, 150 MB, a chain of
   absorptions with realistic churn, `UNGOVERNED` coarse regions. It reports time and peak memory per command, and
   gives the "before" numbers. This is fixture data, so no window is needed.
2. **Step 12b, T0 with 6.1 and 6.2**: lazy content-addressed trees, Merkle skipping, a bytes-bounded blob store,
   `cid` memoized by subtree identity. D4 only. The acceptance test is equality: every derived value with T0 on
   equals T0 off, across the determinism generators and the harness. A memory-bound test is included.
3. **11e on the optimized code**, which gives the real-size measurement.
4. **Step 12c, T1 and 6.4-6.5** (checkpoints wired, verified prefix, own reachability index, ledger maintenance),
   sized by 11e's numbers, with its trust rule settled by the stakeholder.
5. **6.3, incremental queries,** only if per-position work still dominates after 12b and 12c.

Each step is detailed, checked and built under this plan's usual cycle, and asked for separately.
