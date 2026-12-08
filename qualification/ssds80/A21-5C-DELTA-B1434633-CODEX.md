<!-- Verbatim record, saved by Claude for plan revision 239, from scratch-l9-2026-11-20/7b0-slice2/CODEX-A21-5C-DELTA.md (trailing whitespace stripped). -->
# PASS — A21 revision 5c, bounded cross-family delta

The ordinary provisional-validity blocker from the revision 5a recheck is repaired. C2-10 specifies the three ordinary validity controls, and its R18 pointer reaches the intended prospective-tenure frame. I found no blocker or new Serious Challenge in the delta. This is a technical draft check. Stakeholder acceptance, D4 authorization and signed real-owner qualification remain separate and outstanding for A21.

## Findings

**CB1 is repaired across the affected text.** Manual and Catalogue §5.5 give the ordinary equation `min(base(triple), ok(s), max(real acceptance terms), qual(s))`. Each real term takes the minimum of the acceptance's currency and the applicable kinds, gates and evidence. A21 §4 (lines 331–335, 379–383) excludes `j₀` when any member of `ACC(s)` acts and preserves every ordinary factor. R-6 (lines 272–275), the §3 explanation (306–312), the Manual §5.5 and Manual/Catalogue §§19.2 and 20.2 summaries (400–408, 448–451), S-46 (472), the population note (477–479) and R10 (545) carry that rule. The changed §19.5 summaries (428–430, 443–444) route the otherwise case to ordinary validity. In X9 (513), `current(old) = F` zeros the old import's term while the fresh import supplies the `T` term under the row's stated premises.

**C2-10 distinguishes ordinary `T`, `P` and `F` with `j₀` absent** (lines 652–665). Trace an acting, qualified passing acceptance in `ACC(s)` with `current(j) = T` and the other ordinary factors at `T`. In the native cutover frame and enacted-state reading, the resulting ordinary value follows the required subject gate.

| Control | Ordinary result |
| --- | --- |
| Natural carrier with all applicable factors satisfied at `T` | `T` |
| Exactly one eligible, current `QUALIFIED` passing decision | `P`, from `min(T, P)` in the gate term |
| A required gate with an empty eligible set, while the passing acceptance still acts in `ACC(s)` | `F` |

Catalogue §5.5 and `Support._valid`, `gterm` and `eligible_gate_decisions` give these outcomes. On `/4`, leaving out the holder designation empties the eligible set (S-34/SD-259). Term (3)'s gate exception belongs to the synthetic term only. The same equation also preserves the outer caps, for example an ordinary join of `T` with `qual(s) = P` gives `P` when `base` and `ok` are `T`. The older-triple enacted contrast separately isolates (c).

**R18 points to the correct fixture adaptation** (lines 671–682). `test_a18_edges.py::Tenure` composes `SchemaTwo` with `Recut` and calls `activate()`. The plain `acceptance('s1')` helper submits a human `PASS` of kind `ACCEPTANCE` in the `ADMITTED` frame. The existing test uses `legacy=True`, which submits a `LEGACY_ACCEPTANCE` outside (c)'s record population. Admit the plain acceptance while `s1` is `LEGACY`, then use the proposal, carrier preparation and signed cutover prefix, stopping before `j1`, review and integration in `Recut.first()`. Under SD-308 and Catalogue §§5.2, 5.5 and 7.6, the old `ADMITTED` record still acts in that `NATIVE` frame. `State.prospective_tenure` selects `Support._prospective_candidate`, which excludes the `ADMITTED` record from `ACC` and from (c)'s tenure test. With (a), (b), (d) and the remaining support premises in place, the forecast is `P`. M-ordinal, scoped to (c), would count the old record and give `F`. Claude's pre-A21 probe reported the predicate split on schema 2 (frame ordinal 0, acceptance position 5, acting true, prospective count false and empty `ACC`). The probe omitted the status proposal. The signed A21 cell still owes the full witness, including (a), (b) and the support premises for `P`.

## Notes

- C2-10's `GateTerm` reference supports the ordinary `P` result with two eligible decisions, one of each qualification (`test_support.py:220–227`). The singleton result follows directly from `gterm`. `test_gate_slice2b.py::Native.test_g01q_supports_provisionally_and_never_discharges` also specifies a signed schema-2 frame control with a `QUALIFIED` decision at currency `T`. In the signed A21 cell, assert the eligible decision's currency separately so a stale singleton cannot masquerade as the intended gate cap. Use a domain-required subject gate apart from the carrier item's discharge gates when exercising the enacted `P` and `F` controls. Catalogue §10.4 and `items.py::_subject_term_parts` bind the latter to the item, while the cutover proof reads a prospective acceptance witness under §7.6 and §19.5 condition 3.
- The inherited §3 heading at line 306 still says “validity is still the join.” Its revised body specifies the full equation. “Validity follows the ordinary §5.5 equation” would make the heading match.

## What I ran

Local clone and detached checkout at the named assembly. Git object, branch, ancestry, changed-path and diff checks, including `git diff --check` on 5a → 5b, 5b → 5c and 5a → 5c. The delta changes only the A21 draft and the whitespace checks were clean. Static reads covered the changed text and a targeted wording scan, the prior GPT blocker, Claude's 5b check, the pinned protocol and decision clauses, and the support, acting, tenure, gate and fixture sources named above. The local clone remained clean. This report is the sole main-workspace write.

## What I did not examine

Executed tests, new probes, A21 implementation, signed C2-10 outcomes or mutants, R18's status bridge end to end, production consumers, replay, transition, frozen-system regression, A20, and unchanged A21 questions outside the delta. No ledger, install, commit, push or network operation was used. `~/.ssds` was untouched.

## Identity and pins

Codex, assigned GPT-family checker `gpt-6.2-sol`, against Claude Opus 5.5's draft. The deployment model identity was not independently verified. The prior GPT finding, Claude's probe summary, shared source corpus and toolchain limit epistemic independence.

Governing SSDP 7.2.1. The assembly release-state blob `1ba0135f3d34930867041b01fa48f1130970456a` binds public source `aaeaf8b6b2121b9fb8aba31917c8265649c43954` and recovery `efdd1b59a7592b1cecef0a0013c35b54a7a6315d`. Local branch `claude/a20-a21-final` resolved to assembly `b143463325247c4b27f3613bd4d1b8f210aad549`.

| Revision | Commit | A21 draft blob |
| --- | --- | --- |
| 5a, previously checked baseline | `46bd0ee747ef275a3ac7641fdfbfaaa5fcccd0aa` | `d9dbe275623e1fdcf7d0f3ef38825040800a3763` |
| 5b, provisional-validity repair | `8145cf8a04e701b36e1f69a8e8f2b729665725d6` | `f11203fd30d6a36af692400cf88c1a39ae1614b3` |
| 5c, candidate in assembly | `723f1e8535704830111b86f01677e7efc0c14818` | `13908792bb4dbda241604539f0b7f41223bb23f7` |

Authority blobs at the assembly are Manual `1741c8a52b2dfb77e15568966dd8668466e563aa`, Catalogue `1ef3aa4b091a12274685014182eb58016d6ea7fc`, gate-lift plan `64e1c1e592edc111ee7f3b0b36e86786adc8730a` and the stakeholder decision record through item 160 `a4315eac35e1f63e3a0686ddcbf2ede318aa8099`. The compared draft path is `qualification/ssds80/PROPOSED-LEGACY-RELIANCE-AMENDMENT-DRAFT.md`.

## Required answers

1. **Material findings.** CB1 closes throughout the affected current wording. C2-10's `T/P/F` controls and R18's corrected schema-2 pointer hold at the static design level. No new blocker. Git verified the pins and draft-only delta. No agents were launched.
2. **Realized results and gate evidence.** I reviewed Claude's reported synthetic schema-2 R18 probe. I produced and ran no new behavioral result and prepared no gate-qualification evidence. The null envelope covers the reported pre-A21 predicate and mode observations, the named textual delta, the ordinary equation, the gate and tenure source predicates, and the cited fixture code. It excludes the signed full A21 cells, their mutations, R18's status bridge, replay, real transition and the other areas listed above. No D1/D2 inference or scientific gate was evaluated.
3. **Variants and lineage.** Three fixed textual snapshots in one delta check, with baseline 5a → repair 5b → candidate 5c. The criterion was consistency with the ordinary §5.5 equation and SD-308, plus whether the stated controls and fixture distinguish the required predicates. The inputs were the pinned draft and owner sources, the prior GPT record, and Claude's existing schema-2 probe summary. The `T/P/F` premises and prospective-filter versus ordinal contrast were traced statically. No alternate implementation, new probe, post-result edit or held-out dataset reuse occurred.
