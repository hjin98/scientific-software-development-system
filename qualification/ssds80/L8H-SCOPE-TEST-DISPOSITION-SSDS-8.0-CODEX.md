# Scope-only/equal-revision producer case: independent disposition

**The proposed replacement evidence is technically sound, but the explicit governing test obligation needs a narrow recorded refinement before closure.** Do not silently mark plan revision 154 Tests 2's source-to-record scope-only/equal-rev case passed. This is a bounded D4 acceptance-method issue; it does not require changing R175/R177's product semantics or the Manual.

## Exact construction examined

Read the actual current owners in `orchestrator/src/ssds/content/view.py`:

- `_field` and `_hash` (42–51): every hash field is length-delimited.
- `cid` (276–293): for ordinary units every branch incorporates JCS of the declared term and its type/branch identity, plus resolution/content information. Pins also incorporate their exact term JSON.
- `content` (303–305): hashes the ordered vector of term CIDs.
- `scope_id` (335–336) and `scope_identity` (399–402): hash the ordered declared term JSON sequence.
- `rev` (332–333): hashes the content digest and semantic digest as separate length-delimited fields.
- `Term.to_json`, `content/manifest.py:44–55`: path and file are distinct JSON declarations, even when they resolve to the same bytes.

For an ordinary subject, a different scope identity requires a different ordered declared-term sequence, absent hash collision. That changes at least one term CID or its vector/order, then the content digest, and therefore revision under collision resistance. An alteration of semantic declarations cannot cancel that change because the two inputs to the revision hash remain separate. A path→file rewrite of identical bytes is therefore correctly expected to change both scope_id and rev.

This is an engineering reachability argument under the existing collision-resistance assumption, not a mathematical injectivity proof for SHA256. **Do not generalize it to all special units**: `content` has a separate `ssds.unclassified` owned-content construction (295–302), so this argument explicitly excludes that special case. No broader search or claim about arbitrary schema triples was performed.

## Required disposition

Plan revision 154 Tests 2 explicitly places “scope-only unequal triple/equal revision” under **actual qualified producer and real consult/signed Admission**. Moving that exact case to synthetic observation construction changes the stated protected boundary, even though it preserves the intended discrimination. Record the refinement in the governing workplan/evidence route before counting it closed, with this structural justification and exact owner. This is not authority to waive other source-to-record cases or accept a proxy for an actually reachable producer behavior.

A suitable bounded replacement is:

1. At the real producer→consult→signed Admission→advisory path, change declared scope while retaining source bytes; assert changed scope_id **and changed revision**, complete recorded newer triple and advisory.
2. Independently construct a **schema-valid synthetic observation** whose newer differs only in producer scope_id, admit it through actual signed Admission, and assert it is retained while the newer-revision advisory does not derive. Mark it synthetic and consumer-contract evidence; do not claim actual Dispatcher construction or an independently warranted producer status.
3. Retain the explicit producer-revision comparison/namespace mutants. Do not count the local pin-moved case as comparison discrimination, and do not replace actual producer tests with copied hash/query code or monkeypatched digests.

R175's complete-triple record condition and R177's producer-revision advisory condition remain distinct and unchanged. The closed schema permits the abstract shape; this does not establish that every permitted triple shape is reachable from every concrete producer identity construction. An externally observed/schema-carried shape can remain a meaningful guarded consumer contract even where this producer cannot ordinarily synthesize it.

The source case must be reported **structurally excluded/refined under the named construction**, not executed, passed, killed, or universally impossible. My initial review E2's scope-only producer item is subject to this explicit disposition; the other missing producer cases retain their original boundaries.

## Evidence limits

Only read-only source/workplan/test inspection was executed. I did not run the attempted fixture, modify any repository file, forge a hash/query result, or execute a test. The new real scope-change test visible in the mutable test file was inspected but not independently run here. This is software evidence-method adjudication, not a scientific result or D1/D2 acceptance. No new agent or external tool was used. Final candidate review remains owed after the implementation/tests stabilize.
