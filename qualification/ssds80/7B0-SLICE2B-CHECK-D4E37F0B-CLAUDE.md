<!-- Verbatim record, saved by Claude for plan revision 234, from scratch-l9-2026-11-20/7b0-slice2/check-d4e37f0b-claude.md (trailing whitespace stripped). -->
# Claude check of the Codex repair d4e37f0b (slice 2b, B1-B3)

Checker: Claude Opus 5.5 (Claude family), coordinator; the repair is Codex's. Governing SSDP 7.2.1. Verdict: **PASS for B2 and B1**, with
one defect found and repaired; B3 needs a stakeholder decision.

- **B2.** `_item_gates` applies an item's gates to `retained_subjects`, the set the item's own predicate reads, and to the write set of its
  own frame. Activated schema-2 `/4` only, accepted and lint-clean items only. Holders, showing and the minimum are unchanged.
- **Defect found (existed before, reachable since the stops were lifted):** after a recorded loss no gate could be prepared, not even a REJECT. The
  showing displays the loss record, whose trust roots hold SSH public keys, and the entropy check called them secrets. Repaired at `75e16c5a`:
  the key's own token is an identity (catalogue §24.1), and its comment is still scanned.
- **B1.** G01 and G03 pass. G07's loss-withheld contrast now reaches `OBLIGATION_REVIEW_OPEN`. G10's row asks that a duplicate discharge claim
  be refused; it is, after a real U discharge.
- **Ran:** `test_gate_slice2b_repair` and `test_gate_core_c1`, 36 tests, passed. **Not run:** the two other new modules, the full suite at this
  commit, Codex's mutants. **Variants:** one exemption form.
