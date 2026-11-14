"""L8i SD-191/196 mode geometry, structural eligibility, and retained-effect replay.

The in-memory authenticated chain fixtures isolate the derivation owner. Signed
genesis and signed integrating Admission have their own scenario coverage.
"""

from __future__ import annotations

import json
import unittest
from unittest import mock

from ssds.admission.engine import Admission
from ssds.admission.genesis import admit_genesis, prepare_genesis
from ssds.derivation import State, trial
from ssds.derivation.frames import integration_frame_at, integration_target, transformation_of
from ssds.derivation.history import CheckpointInvalid, History
from ssds.derivation.publication import Undecidable
from ssds.derivation.structural import adoption_frame
from ssds.ledger.read import L8I_RULESET, SYSTEM_RULESET, with_id

from ._fixtures import admission_body, chain_of, commit, record, sshsig, tree
from ._scenario import OWNER, Scenario, agent, challenge, submit
from .test_phase_f_step4c import NESTED, NESTED_FILES, frame_for
from .test_admission_genesis import MANIFEST, GenesisFixture
from .test_admission_requests import RequestFixture
from .test_phase_g_step6 import Adopting, NESTED_SUBJECT_MARK

NATIVE = {"mode": "NATIVE", "ruleset": L8I_RULESET}
UNGOVERNED = {"mode": "UNGOVERNED"}
LEGACY = {"mode": "LEGACY", "protocol": "7.2.1"}
PROMOTED = NESTED.replace('id = "p"\n', 'id = "p"\n    kind = "D3"\n').replace(
    'subject = false', 'subject = true', 1)


def scenario(manifest, files, modes, *, system=L8I_RULESET):
    sc = Scenario(manifest, files, modes={"*": NATIVE, **modes})
    genesis = sc.entries[0]["lifecycle"]
    sc.entries[0]["lifecycle"] = with_id({**genesis, "ruleset": {**genesis["ruleset"], "system": system}})
    return sc


class SignedAdoption(Adopting, GenesisFixture):
    entries = RequestFixture.entries
    request = RequestFixture.request
    human = RequestFixture.human

    def test_permitted_demotion_and_refused_restoration_through_adoption(self):
        nested = MANIFEST.replace(*NESTED_SUBJECT_MARK)
        (self.product / ".ssds/manifest.toml").write_text(nested)
        self.baseline = commit(self.product, "adoption fixture")
        with mock.patch("ssds.admission.genesis.SHADOW_MODES", ("LEGACY", "UNGOVERNED", "NATIVE")):
            prepared = prepare_genesis(self.spec(
                system=L8I_RULESET, modes={"guide": NATIVE, "guide.intro": NATIVE, "*": UNGOVERNED}
            ), self.home, self.trees)
            self.assertTrue(prepared.valid, prepared.problems)
            admit_genesis(self.home, "demo", sshsig(self.private, prepared.message), fixture_ruleset=True)
        self.real = self.admission = Admission(self.home, "demo", self.trees, product=self.product)
        earlier = self.accept("guide.intro")
        before = self.chain_state()

        demoted = self.adopt(self.foreign(MANIFEST, "foreign demotion"))
        self.assertEqual((demoted.decision, demoted.reasons), ("ACCEPT", ()))
        after = self.chain_state()
        self.assertEqual(after.s.view.structure.subj("guide.intro"), "guide")
        self.assertEqual(after.s.h.mode(after.s.n, "guide"), NATIVE)
        self.assertEqual(after.s.tenure("guide"), before.s.tenure("guide"))
        self.assertIsNone(after.s.tenure("guide.intro"))
        self.assertEqual(after.acceptances("guide.intro"), [])
        self.assertIn(earlier, after.s.records)

        observed = self.foreign(nested, "foreign return")
        self.assertIn(("guide.intro", "subject"), self.chain_state().s.s0.quarantine)
        refused = self.adopt(observed)
        self.assertEqual((refused.decision, refused.reasons), ("REJECT", ("SCHEMA_UNSUPPORTED",)))
        self.assertEqual(self.chain_state().s.view.structure.subj("guide.intro"), "guide")


def subject(uid: str, terms: str, *, kind: str = "D3") -> str:
    return f'\n[[unit]]\nid = "{uid}"\nkind = "{kind}"\nsubject = true\nscope = [{terms}]\n'


def codes(frame) -> set[str]:
    return {finding.code for finding in frame.structural.findings}


def carry(sc: Scenario, frame, decision: str = "ACCEPT") -> int:
    position = sc.position
    sc.entries.append(admission_body(position, sc.head, frame.x.candidate, deltas=frame.entry_deltas(),
                                     decision=decision))
    if decision == "ACCEPT":
        sc.head = frame.x.candidate
    return position


def covers_two_sources():
    base = subject("left", '{ file = "left/a" }, { file = "left/b" }') + subject(
        "right", '{ file = "right/a" }, { file = "right/b" }')
    declaration = subject("left", '{ file = "left/b" }') + subject("right", '{ file = "right/b" }') + subject(
        "new", '{ file = "left/a" }, { file = "right/a" }')
    files = {"left/a": "a", "left/b": "b", "right/a": "c", "right/b": "d"}
    return base, declaration, files


class ModeCoverage(unittest.TestCase):
    def test_unknown_system_withholds_the_unknown_prefix_only(self) -> None:
        unknown = "ssds-rules/unknown"
        sc = scenario(NESTED, NESTED_FILES, {"s1": LEGACY}, system=unknown)
        with self.assertRaisesRegex(Undecidable, "position 0 is unsupported"):
            sc.derive()

        sc = scenario(NESTED, NESTED_FILES, {"s1": LEGACY}, system=SYSTEM_RULESET)
        parent = sc.derive().s.h
        checkpoint = parent.checkpoint(0)
        fields = {"system": unknown, "policy": parent.ruleset(0)["policy"], "analyzers": []}
        sc.lifecycle(record("RULESET_ADOPTION", target=None, fields=fields))
        chain = chain_of("demo", sc.entries, sc.objects)
        for cached in (None, checkpoint):
            history = History(chain, sc.trees.__getitem__, cached)
            self.assertEqual(history.ruleset(0)["system"], SYSTEM_RULESET)
            with self.assertRaisesRegex(Undecidable, "position 1 is unsupported"):
                State(history, 1)

    def test_promotion_inherits_complete_legacy_mode_and_old_system_does_not(self) -> None:
        for system, expected in ((L8I_RULESET, LEGACY), (SYSTEM_RULESET, NATIVE)):
            with self.subTest(system=system):
                sc = scenario(NESTED, NESTED_FILES, {"s1": LEGACY}, system=system)
                frame = frame_for(sc, PROMOTED, NESTED_FILES)
                self.assertEqual(frame.mode_spec("p"), expected)
                self.assertEqual(State(frame.h, frame.n, frame).mode_spec("p"), expected)
                self.assertIn("p", frame.write_set)
                if system == L8I_RULESET:
                    self.assertTrue(frame.exists, frame.structural.findings)
                    self.assertEqual(frame.structural.source_subject("p"), "s1")
                else:
                    self.assertIn("STRUCT_MODE_MIXED", codes(frame), "original Phase F discriminator")

    def test_existing_part_keeps_ungoverned_and_first_declaration_uses_default(self) -> None:
        sc = scenario(NESTED, NESTED_FILES, {"s1": UNGOVERNED})
        promoted = frame_for(sc, PROMOTED, NESTED_FILES)
        self.assertEqual(promoted.mode_spec("p"), UNGOVERNED)
        self.assertTrue(promoted.exists, promoted.structural.findings)
        declared = frame_for(sc, NESTED + subject("q", '{ file = "pkg/a.py" }'), NESTED_FILES)
        self.assertEqual(declared.mode_spec("q"), NATIVE, "an existing composite's residual is ungoverned")

    def test_full_modes_distinguish_protocols_and_legacy_does_not_mix_away(self) -> None:
        base, declaration, files = covers_two_sources()
        for right, expected in ((LEGACY, "SCHEMA_UNSUPPORTED"),
                                ({"mode": "LEGACY", "protocol": "7.2.2"}, "STRUCT_MODE_MIXED"),
                                (UNGOVERNED, "STRUCT_MODE_MIXED")):
            with self.subTest(right=right):
                frame = frame_for(scenario(base, files, {"left": LEGACY, "right": right}), declaration, files)
                self.assertIn(expected, codes(frame))
        both = frame_for(scenario(base, files, {"left": NATIVE, "right": NATIVE}), declaration, files)
        self.assertEqual(both.mode_spec("new"), NATIVE)
        self.assertIsNone(both.structural.source_subject("new"), "equal modes do not collapse source identities")

    def test_native_tokens_are_compared_even_when_labels_match(self) -> None:
        other = {"mode": "NATIVE", "ruleset": SYSTEM_RULESET}
        base, declaration, files = covers_two_sources()
        frame = frame_for(scenario(base, files, {"left": NATIVE, "right": other}), declaration, files)
        self.assertIn("STRUCT_MODE_MIXED", codes(frame))

    def test_uncovered_empty_path_and_pin_have_genesis_default(self) -> None:
        files = {"empty": "", "bytes": "data", "ignored": "data"}
        base = '[governed]\nignore = ["ignored"]\n'
        git = 'git = "https://example.org/repo.git", commit = "' + "a" * 40 + '", path = "src/x.py"'
        forms = [
            ("reserved", base, subject("q", '{ file = "bytes" }'), "bytes"),
            ("empty", base, subject("q", '{ file = "empty" }'), "empty"),
            ("never-governed", "", subject("q", '{ file = "ignored" }'), "ignored"),
            ("pin", base, subject("q", "{ " + git + " }", kind="EXTERNAL"), None),
        ]
        for label, manifest, appended, path in forms:
            with self.subTest(label=label):
                sc = scenario(base, files, {"ssds.unclassified": LEGACY})
                before = sc.derive().s.view
                if label == "never-governed":
                    self.assertFalse(before.governed(path))
                frame = frame_for(sc, manifest + appended, files)
                self.assertEqual(frame.mode_spec("q"), NATIVE)
                self.assertTrue(frame.exists, frame.structural.findings)

    def test_resolvable_default_cannot_erase_standing_quarantine(self) -> None:
        sc = scenario("", {}, {})
        sc.absorb({"quarantined": "new foreign content"})
        declaration = subject("q", '{ file = "quarantined" }')
        self.assertTrue(frame_for(sc, declaration, sc.files).exists)
        absorption = sc.derive().s.h.chain.entries[-1].digest
        sc.admit(record("INTAKE_DISPOSITION", target={"absorption": absorption}, outcome="QUARANTINE", actor=OWNER,
                        fields={"paths": ["quarantined"]}))
        blocked = frame_for(sc, declaration, sc.files)
        self.assertEqual(blocked.mode_spec("q"), NATIVE)
        self.assertIn("AUTH_ILL_FORMED", codes(blocked))
        self.assertFalse(blocked.exists)


class ModeFold(unittest.TestCase):
    def test_retained_tree_preview_trial_replay_and_checkpoint(self) -> None:
        base = subject("outer", '{ prefix = "pkg/" }').replace('kind = "D3"', 'kind = "D3"\nrole = "composite"')
        new = base + subject("returned", '{ file = "pkg/returned" }').replace(
            'id = "returned"', 'id = "returned"\npart_of = "outer"')
        files = {"pkg/other": "stays"}
        sc = scenario(new, {**files, "pkg/returned": "old"}, {"outer": UNGOVERNED, "returned": NATIVE})
        carry(sc, frame_for(sc, base, files))
        # At the observed head the returned scope has no region. On the admitted effect tree, it
        # has exactly one source and inherits UNGOVERNED, although the genesis default is NATIVE.
        frame = frame_for(sc, new, {**files, "pkg/returned": "new"})
        self.assertTrue(frame.exists, frame.structural.findings)
        self.assertEqual(frame.structural.source_subject("returned"), "outer")
        self.assertEqual(frame.mode_spec("returned"), UNGOVERNED)
        prefix = chain_of("demo", sc.entries)
        before = History(prefix, sc.trees.__getitem__)
        entry = admission_body(sc.position, sc.head, frame.x.candidate, deltas=frame.entry_deltas())
        tested = trial(prefix, sc.trees.__getitem__, entry).s
        sc.entries.append(entry)
        chain = chain_of("demo", sc.entries)
        replay = History(chain, sc.trees.__getitem__)
        self.assertEqual(tested.mode_spec("returned"), replay.mode(2, "returned"))
        self.assertEqual(replay.mode(2, "returned"), UNGOVERNED)
        self.assertEqual(replay.mode(0, "returned"), NATIVE)
        self.assertNotIn("returned", replay.modes(1))
        self.assertNotIn("returned", before.modes(1))
        cached = History(chain, sc.trees.__getitem__, checkpoint=before.checkpoint(1))
        self.assertEqual(cached.modes(2), replay.modes(2))
        old = json.loads(before.checkpoint(1))
        old["key"]["system"] = "ssds-derivation/3"
        with self.assertRaises(CheckpointInvalid):
            History(chain, sc.trees.__getitem__, checkpoint=json.dumps(old).encode())
        candidate = frame.x.candidate
        available = {commit: tree for commit, tree in sc.trees.items() if commit != candidate}
        unavailable = History(chain, available.__getitem__)
        self.assertEqual(unavailable.modes(1), replay.modes(1))
        with self.assertRaises(Undecidable):
            unavailable.mode(2, "returned")
        self.assertNotIn(2, unavailable.integrations)
        sc.fence(2)
        fenced = sc.derive().s
        self.assertNotIn("pkg/returned", fenced.view.tree)
        self.assertEqual(fenced.mode_spec("returned"), UNGOVERNED, "the observed fence tree does not reset the mode")

    def test_unchanged_system_replays_same_accepted_delta_under_its_own_modes(self) -> None:
        for system, expected in ((L8I_RULESET, UNGOVERNED), (SYSTEM_RULESET, NATIVE)):
            with self.subTest(system=system):
                sc = scenario(NESTED, NESTED_FILES, {"s1": UNGOVERNED}, system=system)
                pos = carry(sc, frame_for(sc, PROMOTED, NESTED_FILES))
                state = sc.derive().s
                self.assertEqual(state.view.structure.units["p"].subject, True)
                self.assertEqual(state.h.mode(pos, "p"), expected)
                self.assertEqual("p" in state.h.modes(pos), system == L8I_RULESET)

    def test_final_rebase_can_add_a_distinct_covering_mode(self) -> None:
        base = subject("parent", '{ file = "pkg/legacy" }') + "\n# stable manifest context\n"
        sc = scenario(base, {"pkg/legacy": "retained"}, {"parent": LEGACY, "*": UNGOVERNED})
        candidate = base + subject("new", '{ prefix = "pkg/new/" }')
        x, _, _ = submit(sc, {"pkg/new/unowned": "new"}, agent("maker"), "task-modes", manifest=candidate)
        first = sc.derive().s
        transformation = transformation_of(first, x)
        y = integration_target(first.h, sc.head, transformation)
        original = integration_frame_at(first.h, first.n, y, first.enactment(x))
        self.assertTrue(original.exists, original.structural.findings)
        self.assertEqual(original.mode_spec("new"), UNGOVERNED)

        # While X is pending, move a held legacy scope into a path matched by the candidate prefix.
        # Non-overlapping edits to the manifest and the product tree make the merge clean.
        held = base.replace('{ file = "pkg/legacy" }', '{ file = "pkg/new/legacy" }')
        concurrent = frame_for(sc, held, {"pkg/new/legacy": "retained"})
        carry(sc, concurrent)
        current = sc.derive().s
        y = integration_target(current.h, sc.head, transformation)
        self.assertIsNotNone(y)
        self.assertEqual(y.rebases, x)
        final = integration_frame_at(current.h, current.n, y, current.enactment(x))
        self.assertIn("STRUCT_MODE_MIXED", codes(final))

    def test_structural_acceptance_only_and_same_triple_tenure(self) -> None:
        sc = scenario(NESTED, NESTED_FILES, {"s1": UNGOVERNED})
        first = frame_for(sc, PROMOTED, NESTED_FILES)
        denied = carry(sc, first, "REJECT")
        self.assertNotIn("p", sc.derive().s.h.modes(denied))
        promoted = carry(sc, first)
        state = sc.derive().s
        triple = state.subject_triple("p")
        self.assertEqual((state.tenure("p"), state.mode_spec("p")), (promoted, UNGOVERNED))
        demoted = carry(sc, frame_for(sc, NESTED, NESTED_FILES))
        self.assertIsNone(sc.derive().s.tenure("p"))
        self.assertNotIn("p", sc.derive().s.h.modes(demoted))
        candidate = frame_for(sc, PROMOTED, NESTED_FILES)
        self.assertEqual(candidate.restored, ("p",))
        restored = carry(sc, candidate)
        state = sc.derive().s
        self.assertEqual(state.subject_triple("p"), triple)
        self.assertEqual((state.tenure("p"), state.mode_spec("p")), (restored, UNGOVERNED))
        self.assertEqual(state.acceptance_kinds("p"), ())

    def test_from_absence_needs_complete_coverage_by_one_source(self) -> None:
        base, split, files = covers_two_sources()
        for renamed, scope in (("ambiguous", '{ file = "left/a" }, { file = "right/a" }'),
                               ("under-covered", '{ file = "left/a" }, { file = "free" }')):
            with self.subTest(renamed=renamed):
                sc = scenario(split, files, {"new": NATIVE})
                carry(sc, frame_for(sc, base, files))
                left = subject("left", '{ file = "left/b" }')
                right_scope = '{ file = "right/b" }' if renamed == "ambiguous" else '{ prefix = "right/" }'
                declaration = left + subject("right", right_scope) + subject("new", scope)
                candidate = frame_for(sc, declaration, {**files, "free": "addon"})
                self.assertEqual(candidate.restored, ("new",))
                self.assertIsNone(candidate.structural.source_subject("new"))
                self.assertEqual(candidate.mode_spec("new"), {})

    def test_from_absence_does_not_inherit_from_only_the_resolved_term(self) -> None:
        original = NESTED + subject("new", '{ file = "pkg/a.py" }').replace('id = "new"', 'id = "new"\npart_of = "s1"')
        sc = scenario(original, NESTED_FILES, {"s1": UNGOVERNED})
        carry(sc, frame_for(sc, NESTED, NESTED_FILES))
        candidate = original.replace('{ file = "pkg/a.py" }',
                                     '{ file = "pkg/a.py" }, { file = "pkg/missing.py" }')
        restored = frame_for(sc, candidate, NESTED_FILES)
        self.assertIn("new", restored.restored)
        self.assertIsNone(restored.structural.source_subject("new"))
        self.assertEqual(restored.mode_spec("new"), {})
        self.assertIn("STRUCT_TERM_UNRESOLVED", codes(restored))

    def test_observed_declaration_does_not_supply_mode_until_adopted(self) -> None:
        sc = scenario(NESTED, NESTED_FILES, {"s1": UNGOVERNED})
        authored = frame_for(sc, PROMOTED, NESTED_FILES)
        sc.observe(authored.x.candidate)
        s = sc.derive().s
        self.assertFalse(s.view.structure.units["p"].subject)
        self.assertNotIn("p", s.h.modes(s.n))
        absorption = s.h.chain.entries[-1].digest
        elements = [{"key": d["key"], "value": d["value"], "absorption": absorption}
                    for d in authored.entry_deltas()]
        adopted = adoption_frame(s, sc.head, elements)
        self.assertEqual(adopted.structural.source_subject("p"), "s1")
        self.assertEqual(adopted.mode_spec("p"), UNGOVERNED)
        self.assertTrue(adopted.exists, adopted.structural.findings)


class PromotionIntegrity(unittest.TestCase):
    def test_removing_held_sdg_does_not_allow_split(self) -> None:
        files = {**NESTED_FILES, "pkg/a.py": '# ssds:sdg held u peer\n'}
        peer = '\n[[unit]]\nid = "peer"\npart_of = "s1"\nsubject = false\nscope = [{ file = "pkg/peer.py" }]\n'
        files["pkg/peer.py"] = "peer = 1\n"
        sc = scenario(NESTED + peer, files, {"s1": UNGOVERNED})
        self.assertEqual(sc.derive().s.s0.sdgs, (("s1", "held", frozenset({"u", "peer"})),))
        frame = frame_for(sc, PROMOTED + peer, {**files, "pkg/a.py": "a = 1\n"})
        self.assertIn("STRUCT_SDG_MALFORMED", codes(frame))

    def test_source_and_target_are_frozen_even_if_source_retains_structure(self) -> None:
        for target, reason in (("s1", "FREEZE_SOURCE"), ("p", "FREEZE_DESTINATION")):
            with self.subTest(target=target):
                sc = scenario(NESTED, NESTED_FILES, {"s1": UNGOVERNED})
                frame = frame_for(sc, PROMOTED, NESTED_FILES)
                triple = sc.triple("s1") if target == "s1" else {
                    "subject": "p", "scope_id": frame.view.scope_id("p"), "rev": frame.view.rev("p")
                }
                sc.admit(challenge(triple))
                refused = frame_for(sc, PROMOTED, NESTED_FILES)
                self.assertIn(reason, codes(refused))
