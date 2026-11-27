"""Phase G step 6: migration records on fixture ledgers (plan §3.6; readings GR28-GR30, GR9 amended; SC-G2).

6b, a non-cutover ``MODE_TRANSITION`` and GR9's guard: Manual §19.1 ("changed only by an admitted
``MODE_TRANSITION`` … any other at its admission. It ends the subject's tenure"), §3.5 (an authenticated human),
§19.4's second lock through modes, GR1 (never on a real ledger), GR29's refusals.

6c, refinement, demotion, lock 1 and mode mixing, by records-only adoption (SD-69) at the real Admission, and
§19.3's reliance on parts on a fixture ledger: Manual §19.3 ("A byte-preserving refinement leaves ``scope_id``,
content identity, signature and tenure unchanged … the acceptance stays valid"; "every ``validity`` reliance on a
part routes to the subject; ``content`` reliance on a part is local to its bytes"; relations redirected to parts
are "a semantic change needing a new accepted subject revision"), §19.4 (demotion "ends ``A``'s tenure; ``A``'s
acceptances leave ``ACC(A)`` permanently"; lock 1, "repository presence never changes ``Σ``"), §19.1 ("neither an
ordinary request nor an adopted foreign declaration can do it silently").

6a, D-C7-OBJECTS for the migration fields: ``MODE_TRANSITION.mode`` is closed to Manual §19.1's four modes in the
forms the code already uses (``governs``' ``NATIVE`` and ``LEGACY`` forms, ``UNGOVERNED`` and ``UNCLASSIFIED``
alone; GR28), refused at admission (``record_violations``) and halting authenticated reading (plan §10 D1 (2));
a ``RECONSTRUCTION_PROPOSAL`` carries no ``execution`` basis (catalogue §4.1; GR15's closure). Expected values come
from those texts, never from the code under test.
"""

from __future__ import annotations

import json
import unittest

from ssds.ledger.read import verify_chain, with_id
from ssds.ledger.schema import record_violations

from . import test_ledger
from ._fixtures import entry, record

ACCEPTED = ({"mode": "NATIVE", "ruleset": "ssds-rules/1"}, {"mode": "LEGACY", "protocol": "7.2.1"},
            {"mode": "UNGOVERNED"}, {"mode": "UNCLASSIFIED"})
REFUSED = {
    "an extra member": {"mode": "UNGOVERNED", "protocol": "7.2.1"},
    "LEGACY without protocol": {"mode": "LEGACY"},
    "NATIVE without ruleset": {"mode": "NATIVE"},
    "LEGACY with a ruleset": {"mode": "LEGACY", "ruleset": "ssds-rules/1"},
    "an unknown mode": {"mode": "OPAQUE"},
    "an empty object": {},
    "not an object": "LEGACY",
    "a non-token protocol": {"mode": "LEGACY", "protocol": "7.2.1\n"},
    "a non-token ruleset": {"mode": "NATIVE", "ruleset": "x\n"},
}


def transition(mode) -> dict:
    return with_id(record("MODE_TRANSITION", target=None, fields={"subject": "doc", "mode": mode}))


class TheModeObject(unittest.TestCase):
    def test_the_four_modes_in_their_forms(self) -> None:
        for mode in ACCEPTED:
            with self.subTest(mode=mode):
                self.assertEqual(record_violations(transition(mode)), [])

    def test_every_other_form_is_refused(self) -> None:
        for name, mode in REFUSED.items():
            with self.subTest(name):
                self.assertTrue(any("mode" in p for p in record_violations(transition(mode))),
                                record_violations(transition(mode)))
                # PG12-Q Q15-02 (L9g.2 account table Q11-Q15 §A1): the exact GR28 message, not any "mode" text
                self.assertIn("kind field mode outside its grammar", record_violations(transition(mode)))
                # PG12-Q Q13 A-1: exactly that one violation (the ACCEPTED control shows a clean base)
                self.assertEqual(record_violations(transition(mode)), ["kind field mode outside its grammar"])

    def test_a_reconstruction_proposal_carries_no_execution_basis(self) -> None:
        execution = {"mode": "execution", "target": {}, "class": "CONSUMER:REALIZATION"}
        proposal = with_id(record("RECONSTRUCTION_PROPOSAL", target={"units": ["doc"]}, outcome="PROPOSED",
                                  basis=[execution]))
        self.assertIn("a reconstruction proposal carries no execution basis", record_violations(proposal))
        plain = with_id(record("RECONSTRUCTION_PROPOSAL", target={"units": ["doc"]}, outcome="PROPOSED"))
        self.assertNotIn("a reconstruction proposal carries no execution basis", record_violations(plain))


class AtRead(test_ledger.LedgerFixture):
    """An admitted ``MODE_TRANSITION`` whose mode is outside GR28 halts authenticated reading at its position (the
    F125 rule, as for 2a's paths); one inside it reads."""

    raws = test_ledger.ChainVerification.raws
    resigned = test_ledger.ChainVerification.resigned

    def body(self, raws: list, lifecycle: dict) -> dict:
        previous = json.loads(raws[1].files["entry.json"])["prev"]
        return entry("demo", 1, previous, self.key, lifecycle=lifecycle, obs=self.baseline)

    def test_an_open_mode_halts_and_a_closed_one_reads(self) -> None:
        raws = self.raws()
        for name, mode, halts in (("open", {"mode": "LEGACY", "protocol": "7.2.1", "note": "x"}, True),
                                  ("closed", {"mode": "LEGACY", "protocol": "7.2.1"}, False)):
            with self.subTest(name):
                chain = verify_chain("demo", [raws[0], self.resigned(raws[1], self.body(raws, transition(mode)))])
                self.assertEqual((chain.halt, chain.readable_through), ((1, 0) if halts else (None, 1)),
                                 chain.halt_reasons)
                if halts:  # PG12-Q Q15-04: the halt names the GR28 refusal itself
                    self.assertIn("record: kind field mode outside its grammar", chain.halt_reasons)


class Guard(object):
    """Shared helpers for 6b on ``RequestFixture``: ``guide`` NATIVE, ``code`` and the rest UNGOVERNED by ``"*"``."""

    def transition(self, admission, subject: str, mode, actor=None, actor_class="HUMAN", private=None,
                   reason=()) -> int:
        from ._fixtures import sshsig

        rec = record("MODE_TRANSITION", target=None, actor=actor or self.human(), actor_class=actor_class,
                     fields={"subject": subject, "mode": mode}, reason=reason)
        return admission.admit_lifecycle(rec, sshsig(private or self.private, admission.lifecycle_message(rec)),
                                         self.baseline)

    def opted(self, **extra):
        from ssds.admission.engine import Admission

        return Admission(self.home, "demo", self.trees, lifecycle_kinds=frozenset({"MODE_TRANSITION"}), **extra)


LEGACY = {"mode": "LEGACY", "protocol": "7.2.1"}
UNGOVERNED = {"mode": "UNGOVERNED"}


def _requests():
    from .test_admission_requests import RequestFixture

    return RequestFixture


class TheGuard(Guard, _requests()):
    """GR9 amended: refused on every production composition; the opt-in is per kind and passes the entry policy."""

    def test_every_production_constructor_refuses_it(self) -> None:
        import importlib.util
        from pathlib import Path

        from ssds.admission.engine import EntryInvalid
        from ssds.admission.request import observe_only, shadow_boundary

        scripts = Path(__file__).resolve().parents[2] / "scripts"
        spec = importlib.util.spec_from_file_location("retire_shadow_6b", scripts / "retire_shadow.py")
        retire = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(retire)
        from unittest import mock

        from ssds.admission.engine import Admission

        before = len(self.entries())
        for name, admission in (
                ("retire_shadow.py", retire.admission(self.home, "demo", self.product)),
                ("observe_only", observe_only(self.home.root, "demo", self.trees, self.product, None, shadow_boundary)),
                ("the fixture default", self.admission)):
            with self.subTest(name):
                with self.assertRaisesRegex(EntryInvalid, "not admitted through this path"):
                    self.transition(admission, "code", LEGACY)
                # PG12-Q Q13 B-18 (§3.6 6b row: "no state read"; GR9): the guard refuses before the head, the chain
                # or any derivation is read. The approval is signed first (signing reads the chain's head message)
                from ._fixtures import sshsig

                rec = record("MODE_TRANSITION", target=None, actor=self.human(),
                             fields={"subject": "code", "mode": LEGACY})
                signature = sshsig(self.private, admission.lifecycle_message(rec))
                with mock.patch.object(Admission, "held_head", side_effect=AssertionError) as held, \
                        mock.patch.object(Admission, "chain", side_effect=AssertionError) as chain, \
                        mock.patch("ssds.admission.engine.derive", side_effect=AssertionError) as derived:
                    with self.assertRaisesRegex(EntryInvalid, "not admitted through this path"):
                        admission.admit_lifecycle(rec, signature, self.baseline)
                self.assertEqual((held.called, chain.called, derived.called), (False, False, False))
        self.assertEqual(len(self.entries()), before, "nothing appended")

    def test_no_production_code_passes_the_opt_in(self) -> None:
        from pathlib import Path

        root = Path(__file__).resolve().parents[2]
        users = sorted(str(p.relative_to(root)) for p in [*(root / "src").rglob("*.py"), *(root / "scripts").rglob("*.py")]
                       if "lifecycle_kinds" in p.read_text(encoding="utf-8"))
        self.assertEqual(users, ["src/ssds/admission/engine.py"], "only its definition and its reader")
        # PG12-Q Q13 B-19 (GR9): no call anywhere passes the opt-in as a keyword (engine.py only declares the field)
        import ast

        passed = [(str(p.relative_to(root)), node.lineno)
                  for p in [*(root / "src").rglob("*.py"), *(root / "scripts").rglob("*.py")]
                  for node in ast.walk(ast.parse(p.read_text(encoding="utf-8")))
                  if isinstance(node, ast.keyword) and node.arg == "lifecycle_kinds"]
        self.assertEqual(passed, [])

    def test_the_opt_in_passes_the_installed_entry_policy_first(self) -> None:
        from ssds.admission.request import BoundaryRefused, shadow_boundary

        logged = []
        policy = lambda request: logged.append(shadow_boundary(request)) or logged[-1]  # noqa: E731
        before = len(self.entries())
        with self.assertRaises(BoundaryRefused):
            self.transition(self.opted(entry_policy=policy), "code", LEGACY)
        self.assertEqual((len(self.entries()), len(logged)), (before, 1))
        self.assertIn("later phase", logged[0])
        from ._fixtures import sshsig

        rec = record("MODE_TRANSITION", target=None, actor=self.human(), fields={"subject": "code", "mode": LEGACY})
        bounded = self.opted(entry_policy=policy)
        for name, obs, signature in (("a moved head", "0" * 40, sshsig(self.private, bounded.lifecycle_message(rec))),
                                     ("a bad signature", self.baseline, "not a signature")):
            with self.subTest(name):  # the policy runs first: before the head, the signature or any state is read
                with self.assertRaises(BoundaryRefused):
                    bounded.admit_lifecycle(rec, signature, obs)
        with self.subTest("literal_observe_only"):
            # PG12-Q Q13 B-20 (GR9: "F1 where the observe-only composition is in force"): the opt-in under the literal
            # production composition, not a wrapping policy
            import dataclasses

            from ssds.admission.request import observe_only

            that = dataclasses.replace(observe_only(self.home.root, "demo", self.trees, self.product, None,
                                                    shadow_boundary), lifecycle_kinds=frozenset({"MODE_TRANSITION"}))
            before = len(self.entries())
            with self.assertRaisesRegex(BoundaryRefused, "later phase"):
                self.transition(that, "code", LEGACY)
            self.assertEqual(len(self.entries()), before)

    def test_an_opted_kind_is_admitted_at_the_expected_head_only(self) -> None:
        from ssds.admission.engine import AdmissionHalted

        from ._fixtures import sshsig

        admission = self.opted()
        rec = record("MODE_TRANSITION", target=None, actor=self.human(), fields={"subject": "code", "mode": LEGACY})
        with self.assertRaises(AdmissionHalted):
            admission.admit_lifecycle(rec, sshsig(self.private, admission.lifecycle_message(rec)), "0" * 40)

    def test_the_opt_in_is_per_kind_and_keeps_phase_fs_kinds(self) -> None:
        from ssds.admission.engine import Admission, EntryInvalid

        from ._fixtures import sshsig

        self.admission = self.opted()
        release = record("LEGACY_RELEASE", target=None, actor=self.human(), fields={"scope": ["code"]})
        with self.assertRaisesRegex(EntryInvalid, "not admitted through this path"):
            self.admission.admit_lifecycle(release, sshsig(self.private, self.admission.lifecycle_message(release)),
                                           self.baseline)
        wide = Admission(self.home, "demo", self.trees, lifecycle_kinds=frozenset({"MODE_TRANSITION", "LEGACY_RELEASE"}))
        with self.assertRaisesRegex(EntryInvalid, "activated fixture ruleset"):
            wide.admit_lifecycle(release, sshsig(self.private, wide.lifecycle_message(release)), self.baseline)
        self.assertGreater(self.lifecycle("REGISTER", self.issuer_at("opted").trust_root()), 0,
                           "KEY_LIFECYCLE as before")


class ModeTransition(Guard, _requests()):
    def derive(self):
        from ssds.derivation import derive

        from ssds.ledger.read import read_chain

        return derive(read_chain(self.home.ledger_repository("demo"), "demo"), self.trees)

    def import_codes(self):
        from ssds.admission.request import request_message

        from ._fixtures import sshsig

        subject, scope, rev = self.derive().s.subject_triple("code")
        rec = with_id({**record("LEGACY_ACCEPTANCE", target={"subject": subject, "scope_id": scope, "rev": rev},
                                outcome="IMPORTED", fields={"legacy": ["x"]}), "actor": self.human()})
        req = self.request([rec], base_position=len(self.entries()) - 1)
        req["binding"] = {"human": {"actor": self.human(), "signature": sshsig(self.private, request_message(req))}}
        decision = self.admission.admit(req, self.baseline)
        return rec["id"], dict(decision.refused).get(rec["id"])

    def test_it_acts_at_its_admission_and_ends_the_tenure(self) -> None:
        _, codes = self.import_codes()
        self.assertEqual(codes, ("AUTH_VERSION",), "UNGOVERNED: no legacy protocol governs code")
        position = self.transition(self.opted(), "code", LEGACY)
        s = self.derive().s
        self.assertEqual((s.h.mode(position - 1, "code").get("mode"), s.mode("code")), ("UNGOVERNED", "LEGACY"))
        self.assertEqual(s.tenure("code"), position)
        imported, codes = self.import_codes()
        self.assertIsNone(codes, "admitted once code is LEGACY(7.2.1)")
        self.assertIn(imported, self.derive().acceptances("code"))

    def test_another_legacy_protocol_is_a_change(self) -> None:
        """GR29 compares the whole mode: ``LEGACY(p)`` → ``LEGACY(p')`` ends the tenure as any transition does."""

        admission = self.opted()
        self.transition(admission, "code", LEGACY)
        position = self.transition(admission, "code", {"mode": "LEGACY", "protocol": "8.0.0"})
        s = self.derive().s
        self.assertEqual((s.h.mode(s.n, "code"), s.tenure("code")), ({"mode": "LEGACY", "protocol": "8.0.0"}, position))

    def test_lock_two_through_modes(self) -> None:
        """An import before ``LEGACY(p)`` → ``UNGOVERNED`` → ``LEGACY(p)`` does not count after (§19.4)."""

        admission = self.opted()
        self.transition(admission, "code", LEGACY)
        imported, codes = self.import_codes()
        self.assertIsNone(codes, "the import is admitted first")
        self.transition(admission, "code", UNGOVERNED)
        self.transition(admission, "code", LEGACY, reason=["again"])  # a new record: an equal one is a duplicate
        self.assertNotIn(imported, self.derive().acceptances("code"))

    def test_the_refusals(self) -> None:
        from ssds.admission.engine import EntryInvalid

        from ._fixtures import human_key

        admission = self.opted()
        _, stranger = human_key(self.root, "stranger")
        stranger_private = self.root / "stranger"
        cases = (("a part", "guide.intro", LEGACY, {}), ("an absent unit", "nowhere", LEGACY, {}),
                 ("the reserved leaf", "ssds.unclassified", LEGACY, {}), ("the manifest", "ssds.manifest", LEGACY, {}),
                 ("the same mode", "code", UNGOVERNED, {}), ("from NATIVE", "guide", LEGACY, {}),
                 ("to NATIVE", "code", {"mode": "NATIVE", "ruleset": "ssds-rules/1"}, {}),
                 ("to UNCLASSIFIED", "code", {"mode": "UNCLASSIFIED"}, {}),
                 ("an agent", "code", LEGACY, {"actor": "agent:x", "actor_class": "AGENT"}),
                 ("an unregistered human", "code", LEGACY,
                  {"actor": __import__("ssds.ledger.read", fromlist=["human_key_id"]).human_key_id(stranger),
                   "private": stranger_private}))
        before = len(self.entries())
        for name, subject, mode, extra in cases:
            with self.subTest(name):
                with self.assertRaises(EntryInvalid):
                    self.transition(admission, subject, mode, **extra)
        self.assertEqual(len(self.entries()), before)


class UnmovedKinds(unittest.TestCase):
    def test_an_external_or_reserved_subject_keeps_its_mode(self) -> None:
        """GR29 at its owner: the kind set, on a state stub (a fixture ledger with an ``EXTERNAL`` unit needs step
        8's pins)."""

        from types import SimpleNamespace

        from ssds.admission.lifecycle import mode_transition_problems

        for kind in ("EXTERNAL", "UNCLASSIFIED", "MANIFEST", "POLICY", "D3"):
            with self.subTest(kind=kind):
                structure = SimpleNamespace(units={"u": None}, subj=lambda u: u, kind=lambda u: kind)
                state = SimpleNamespace(view=SimpleNamespace(structure=structure), n=0,
                                        h=SimpleNamespace(mode=lambda n, u: UNGOVERNED))
                problems = mode_transition_problems({"subject": "u", "mode": LEGACY}, state)
                self.assertEqual(bool(problems), kind != "D3", problems)


    def test_a_current_mode_outside_the_closed_forms_fails_closed(self) -> None:
        """GR29: a fixture genesis form such as ``{"mode": "LEGACY", "ruleset": …}`` is outside GR28's forms."""

        from types import SimpleNamespace

        from ssds.admission.lifecycle import mode_transition_problems

        structure = SimpleNamespace(units={"u": None}, subj=lambda u: u, kind=lambda u: "D3")
        for current, refused in (({"mode": "LEGACY", "ruleset": "ssds-rules/1"}, True), (UNGOVERNED, False)):
            with self.subTest(current=current):
                state = SimpleNamespace(view=SimpleNamespace(structure=structure), n=0,
                                        h=SimpleNamespace(mode=lambda n, u: current))
                problems = mode_transition_problems({"subject": "u", "mode": {"mode": "LEGACY", "protocol": "8"}},
                                                    state)
                self.assertEqual(any("outside the closed mode forms" in p for p in problems), refused, problems)

    def test_unclassified_as_the_source_and_a_malformed_subject(self) -> None:
        """GR29: ``UNCLASSIFIED`` on either side, here the source a fixture genesis's open ``modes`` can set; a
        subject outside the grammar is the grammar's to report, never a ``TypeError``."""

        from types import SimpleNamespace

        from ssds.admission.lifecycle import mode_transition_problems

        structure = SimpleNamespace(units={"u": None}, subj=lambda u: u, kind=lambda u: "D3")
        state = SimpleNamespace(view=SimpleNamespace(structure=structure), n=0,
                                h=SimpleNamespace(mode=lambda n, u: {"mode": "UNCLASSIFIED"}))
        problems = mode_transition_problems({"subject": "u", "mode": LEGACY}, state)
        self.assertTrue(any("UNCLASSIFIED" in p for p in problems), problems)
        self.assertEqual(mode_transition_problems({"subject": ["u"], "mode": LEGACY}, state), [])


REFINED_PART = '''

[[unit]]
id = "guide.usage"
subject = false
part_of = "guide"
scope = [{ file = "guide.md", heading = ["Usage"] }]'''


class Adopting(object):
    """A foreign manifest absorbed, then adopted whole by a human's ``ABSORB`` of each quarantined key."""

    def chain_state(self):
        from ssds.derivation import derive
        from ssds.ledger.read import read_chain

        return derive(read_chain(self.home.ledger_repository("demo"), "demo"), self.trees)

    def signed(self, records, **overrides):
        from ssds.admission.request import request_message

        from ._fixtures import sshsig

        req = self.request(records, base_position=len(self.entries()) - 1, **overrides)
        req["binding"] = {"human": {"actor": self.human(), "signature": sshsig(self.private, request_message(req))}}
        return req

    def foreign(self, manifest: str, note: str) -> str:
        from ._fixtures import commit
        from .test_admission_requests import finding

        (self.product / ".ssds" / "manifest.toml").write_text(manifest)
        obs = commit(self.product, note)
        self.real.admit(self.signed([with_id({**finding(note=note), "actor": self.human()})], base_commit=obs), obs)
        return obs

    def adopt(self, obs: str):
        from ssds.content import decl_to_json

        from .test_phase_f_step4c import _decl_value

        s = self.chain_state().s
        elements, absorbs = [], []
        for key in sorted(s.s0.quarantine):
            absorption, value = s.current_delta(key)
            elements.append({"absorption": absorption, "key": list(key),
                             "value": _decl_value(decl_to_json({key: value}), key)})
            absorbs.append(with_id({**record("INTAKE_DISPOSITION", target={"absorption": absorption, "key": list(key)},
                                             outcome="ABSORB"), "actor": self.human()}))
        return self.real.admit(self.signed(absorbs, adopted_deltas=elements, base_commit=obs), obs)

    def accept(self, subject: str) -> str:
        from ._scenario import content

        s = self.chain_state().s
        subject, scope, rev = s.subject_triple(subject)
        acceptance = with_id({**record("ACCEPTANCE", target={"subject": subject, "scope_id": scope, "rev": rev},
                                       outcome="PASS", basis=[content(subject, rev)]), "actor": self.human()})
        attestation = with_id({**record("NON_AUTHORSHIP_ATTESTATION", target={"record": acceptance["id"]},
                                        outcome="NOT_AUTHOR"), "actor": self.human()})
        decision = self.real.admit(self.signed([acceptance, attestation]), self.baseline)
        self.assertEqual(decision.decision, "ACCEPT", decision)
        return acceptance["id"]


class RefinementAndLockOne(Adopting, _requests()):
    def setUp(self) -> None:
        from ssds.admission.engine import Admission

        super().setUp()
        self.real = Admission(self.home, "demo", self.trees, product=self.product)

    def test_a_byte_preserving_refinement_keeps_the_acceptance(self) -> None:
        from ssds.derivation import T

        from .test_admission_genesis import MANIFEST

        accepted = self.accept("guide")
        before = self.chain_state()
        self.assertEqual(before.valid("guide"), T, "the fixture")
        decision = self.adopt(self.foreign(MANIFEST + REFINED_PART, "a part declared"))
        self.assertEqual((decision.decision, decision.reasons), ("ACCEPT", ()), decision)
        after = self.chain_state()
        self.assertIn("guide.usage", after.s.view.structure.units)
        self.assertEqual(after.s.subject_triple("guide"), before.s.subject_triple("guide"), "scope_id and rev")
        self.assertEqual((after.s.tenure("guide"), after.valid("guide")), (before.s.tenure("guide"), T))
        self.assertIn(accepted, after.acceptances("guide"))

    def test_lock_one_repository_presence_never_changes_sigma(self) -> None:
        from .test_admission_genesis import MANIFEST

        accepted = self.accept("guide")
        self.adopt(self.foreign(MANIFEST + REFINED_PART, "a part declared"))
        state = self.chain_state().s
        sigma = dict(state.h.sigma(state.n))
        self.foreign(MANIFEST, "the old declaration's bytes restored")
        after = self.chain_state()
        self.assertEqual(dict(after.s.h.sigma(after.s.n)), sigma, "Σ unchanged until an ABSORB")
        self.assertIn(("guide.usage", "scope"), after.s.s0.quarantine)
        self.assertIn(accepted, after.acceptances("guide"), "ACC unchanged")

    def test_an_adopted_move_across_modes_is_refused(self) -> None:
        """``guide`` is NATIVE and ``code`` UNGOVERNED: a foreign ``part_of`` moving ``guide.intro`` under ``code``
        is refused at Admission with ``STRUCT_MODE_MIXED``, beside the move's other findings (its kind follows its
        new subject, F16; its region leaves its composite)."""

        from .test_admission_genesis import MANIFEST

        decision = self.adopt(self.foreign(MANIFEST.replace('part_of = "guide"', 'part_of = "code"'), "a move"))
        self.assertEqual(decision.decision, "REJECT")
        self.assertIn("STRUCT_MODE_MIXED", decision.reasons)
        self.assertEqual(self.chain_state().s.view.structure.units["guide.intro"].part_of, "guide", "Σ unchanged")


NESTED_SUBJECT_MARK = ('id = "guide.intro"\nsubject = false\npart_of = "guide"',
                       'id = "guide.intro"\nsubject = true\nkind = "D3"\npart_of = "guide"')


class NestedGenesis(Adopting, _requests()):
    """A fixture genesis in which ``guide.intro`` is a subject nested in NATIVE ``guide``, in ``INTRO_MODE``."""

    INTRO_MODE = {"mode": "NATIVE", "ruleset": "ssds-rules/1"}

    def setUp(self) -> None:
        from unittest import mock

        from ssds.admission.engine import Admission
        from ssds.admission.genesis import admit_genesis, prepare_genesis

        from ._fixtures import commit, sshsig
        from .test_admission_genesis import MANIFEST, GenesisFixture

        GenesisFixture.setUp(self)
        (self.product / ".ssds" / "manifest.toml").write_text(MANIFEST.replace(*NESTED_SUBJECT_MARK))
        self.baseline = commit(self.product, "a nested subject")
        native = {"mode": "NATIVE", "ruleset": "ssds-rules/1"}
        with mock.patch("ssds.admission.genesis.SHADOW_MODES", ("LEGACY", "UNGOVERNED", "NATIVE")):
            prepared = prepare_genesis(self.spec(modes={"guide": native, "guide.intro": self.INTRO_MODE,
                                                        "*": UNGOVERNED}),
                                       self.home, self.trees)
            admit_genesis(self.home, "demo", sshsig(self.private, prepared.message))
        self.admission = Admission(self.home, "demo", self.trees)
        self.real = Admission(self.home, "demo", self.trees, product=self.product)


class Demotion(NestedGenesis):
    def test_demotion_ends_the_tenure_and_its_acceptances_leave(self) -> None:
        from .test_admission_genesis import MANIFEST

        accepted = self.accept("guide.intro")
        before = self.chain_state()
        self.assertEqual((before.s.view.structure.subj("guide.intro"), before.s.tenure("guide.intro")),
                         ("guide.intro", 0), "the fixture")
        self.assertIn(accepted, before.acceptances("guide.intro"))
        decision = self.adopt(self.foreign(MANIFEST, "guide.intro made a part again"))
        self.assertEqual((decision.decision, decision.reasons), ("ACCEPT", ()), decision)
        after = self.chain_state()
        self.assertEqual(after.s.view.structure.subj("guide.intro"), "guide", "now a part of guide")
        self.assertIsNone(after.s.tenure("guide.intro"), "its tenure ended")
        self.assertEqual(after.acceptances("guide.intro"), [], "its acceptances left ACC(guide.intro)")
        self.assertIn(accepted, after.s.records, "and stay as history")
        self.assertNotIn(accepted, after.acceptances("guide"), "it never moves to the subject")
        self.assertEqual(after.s.subject_triple("guide")[:2], before.s.subject_triple("guide")[:2],
                         "guide's scope_id is unchanged: guide.intro lies inside it")
        self.assertEqual(after.s.tenure("guide"), before.s.tenure("guide"))

    def test_the_old_acceptance_never_becomes_current_again(self) -> None:
        """§19.4: "An old acceptance cannot become current again because structure changed". After the demotion,
        the nested subject's declaration bytes restored by a foreign commit change nothing (lock 1), and adopting
        them is a restoration, which fails closed (SD-70; ``test_phase_f_step4c`` re-cited)."""

        from .test_admission_genesis import MANIFEST

        self.accept("guide.intro")
        self.adopt(self.foreign(MANIFEST, "guide.intro made a part again"))
        obs = self.foreign(MANIFEST.replace(*NESTED_SUBJECT_MARK), "the nested subject's bytes restored")
        restored = self.chain_state()
        self.assertEqual((restored.s.view.structure.subj("guide.intro"), restored.s.tenure("guide.intro"),
                          restored.acceptances("guide.intro")), ("guide", None, []))
        self.assertTrue({("guide.intro", "kind"), ("guide.intro", "subject")} <= restored.s.s0.quarantine)
        decision = self.adopt(obs)
        self.assertEqual((decision.decision, decision.reasons), ("REJECT", ("SCHEMA_UNSUPPORTED",)), decision)
        self.assertEqual(self.chain_state().acceptances("guide.intro"), [])


class ModesOnly(NestedGenesis):
    """The same genesis with ``guide.intro`` UNGOVERNED: demoting it would move it into NATIVE ``guide``, and only
    the modes differ, so the refusal is ``STRUCT_MODE_MIXED`` alone (§19.1; derivation's half is
    ``test_phase_f_step4c.FrameWriteSet.test_a_governance_signature_changed_only_by_mode_is_in_it``)."""

    INTRO_MODE = UNGOVERNED

    def test_an_adopted_move_across_modes_alone_is_refused(self) -> None:
        from .test_admission_genesis import MANIFEST

        decision = self.adopt(self.foreign(MANIFEST, "guide.intro made a part of NATIVE guide"))
        self.assertEqual((decision.decision, decision.reasons), ("REJECT", ("STRUCT_MODE_MIXED",)), decision)
        self.assertEqual(self.chain_state().s.view.structure.subj("guide.intro"), "guide.intro", "Σ unchanged")


PARTS = '''
    [[unit]]
    id = "arch"
    kind = "D3"
    role = "composite"
    scope = [{ path = "arch.md" }]
    [[unit]]
    id = "arch.a"
    subject = false
    part_of = "arch"
    scope = [{ file = "arch.md", heading = ["A"] }]
    [[unit]]
    id = "impl"
    kind = "D4"
    scope = [{ path = "impl.md" }]
'''
PARTS_FILES = {"arch.md": "# A\n\na\n\n# B\n\nb\n", "impl.md": "i\n"}


class PartReliance(unittest.TestCase):
    """§19.3 on a fixture ledger: a ``validity`` entry on a part reads its subject's validity; a ``content`` entry on
    a part reads that part's bytes alone; a relation redirected to a part changes the subject's revision."""

    def consumer(self, sc, entry) -> dict:
        from ._scenario import attested, content, judgment

        t = sc.triple("impl")
        return sc.admit(*attested(judgment("ACCEPTANCE", t, "PASS", basis=[content("impl", t["rev"]), entry])))[0]

    def test_validity_on_a_part_routes_to_the_subject(self) -> None:
        from ssds.derivation import F, T

        from ._scenario import Scenario, attested, validity
        from .test_support import accept

        sc = Scenario(PARTS, PARTS_FILES)
        z = self.consumer(sc, validity("arch.a", sc.rev("arch.a")))
        self.assertEqual((sc.derive().valid("arch"), sc.derive().current(z["id"])), (F, F), "arch not yet accepted")
        sc.admit(*attested(accept(sc, "arch")))
        self.assertEqual((sc.derive().valid("arch"), sc.derive().current(z["id"])), (T, T))

    def test_content_on_a_part_is_local_to_its_bytes(self) -> None:
        from ssds.derivation import F, T

        from ._scenario import Scenario, content

        sc = Scenario(PARTS, PARTS_FILES)
        z = self.consumer(sc, content("arch.a", sc.rev("arch.a")))
        self.assertEqual(sc.derive().current(z["id"]), T)
        sc.absorb({"arch.md": "# A\n\na\n\n# B\n\nb changed\n"})
        self.assertEqual(sc.derive().current(z["id"]), T, "a change outside the part")
        sc.absorb({"arch.md": "# A\n\na changed\n\n# B\n\nb changed\n"})
        self.assertEqual(sc.derive().current(z["id"]), F, "a change inside it")

    def test_a_relation_redirected_to_a_part_changes_the_subjects_revision(self) -> None:
        """An authored relation (§1.7) moved from the subject to its part; the revision's semantic half is
        ``test_group1_content.SemanticDeclarations`` (re-cited)."""

        from ._fixtures import tree
        from .test_group1_content import view

        relation = '\n    [unit.semantic]\n    relations = [{ type = "USES_DEFINITION", object = "physics.units" }]'
        on_subject = PARTS.replace('scope = [{ path = "arch.md" }]', 'scope = [{ path = "arch.md" }]' + relation)
        on_part = PARTS.replace('scope = [{ file = "arch.md", heading = ["A"] }]',
                                'scope = [{ file = "arch.md", heading = ["A"] }]' + relation)
        a, b = view(tree(PARTS_FILES, on_subject)), view(tree(PARTS_FILES, on_part))
        self.assertEqual(a.content("arch"), b.content("arch"))
        self.assertNotEqual(a.rev("arch"), b.rev("arch"))


class ReconstructionProposals(_requests()):
    """6d: Manual §19.3 ("recorded by admitted ``RECONSTRUCTION_PROPOSAL`` judgments … proposals alone enact
    nothing"), §19.5 ("Reconstruction that cannot recover intent records ``PROVISIONAL`` or ``UNKNOWN``"); GR30: on
    units of admitted structure; F1 unchanged (GR13)."""

    def human_request(self, records):
        from ssds.admission.request import request_message

        from ._fixtures import sshsig

        req = self.request(records, base_position=len(self.entries()) - 1)
        req["binding"] = {"human": {"actor": self.human(), "signature": sshsig(self.private, request_message(req))}}
        return req

    def proposal(self, units, outcome="PROPOSED") -> dict:
        return with_id({**record("RECONSTRUCTION_PROPOSAL", target={"units": list(units)}, outcome=outcome),
                        "actor": self.human()})

    def test_a_humans_proposal_is_admitted_and_enacts_nothing(self) -> None:
        from ssds.derivation import Workflow, derive
        from ssds.ledger.read import read_chain

        def facts():
            d = derive(read_chain(self.home.ledger_repository("demo"), "demo"), self.trees)
            return (dict(d.s.h.sigma(d.s.n)), {u: d.s.mode(u) for u in ("guide", "code")}, d.valid("guide"),
                    sorted(o.id for o in Workflow(d).obligations))

        before = facts()
        for outcome in ("PROPOSED", "PROVISIONAL", "UNKNOWN"):
            with self.subTest(outcome=outcome):
                rec = self.proposal(["guide.intro"], outcome)
                decision = self.admission.admit(self.human_request([rec]), self.baseline)
                self.assertIn(rec["id"], decision.admitted, (decision.reasons, decision.refused))
                self.assertEqual(facts(), before, "Σ, modes, validity and obligations unchanged")

    def test_another_roles_proposal_is_refused(self) -> None:
        """A reviewer on its own obligation: the Reviewer's template does not list the kind (catalogue §12.3)."""

        request, (bound,) = self.bound([record("RECONSTRUCTION_PROPOSAL", target={"units": ["guide.intro"]},
                                               outcome="PROPOSED")])
        decision = self.admission.admit(request, self.baseline)
        self.assertNotIn(bound["id"], decision.admitted)
        self.assertIn("AUTH_ROLE_KIND", dict(decision.refused).get(bound["id"], ()), (decision.reasons, decision.refused))

    def test_a_target_naming_no_unit_of_admitted_structure_is_refused(self) -> None:
        """GR30: it names units of admitted structure, each once; an empty list names nothing (as 2c's paths)."""

        for name, units in (("absent", ["guide.missing"]), ("empty", []), ("repeated", ["guide", "guide"])):
            with self.subTest(name):
                rec = self.proposal(units)
                decision = self.admission.admit(self.human_request([rec]), self.baseline)
                self.assertEqual(dict(decision.refused).get(rec["id"]), ("REF_TARGET",))

    def test_the_real_ledger_still_refuses_it(self) -> None:
        from ssds.admission.engine import shadow_boundary

        self.assertIn("later phase", shadow_boundary(self.request([self.proposal(["guide"])])))
        # PG12-Q Q13 D-1 (GR13; §3.6 6d row "F1 unchanged"): the units-form proposal through a composed Admission
        import dataclasses

        from ssds.admission.request import BoundaryRefused

        request = self.human_request([self.proposal(["guide"])])
        bounded = dataclasses.replace(self.admission, entry_policy=shadow_boundary)
        before = len(self.entries())
        with self.assertRaisesRegex(BoundaryRefused, "later phase"):
            bounded.admit(request, self.baseline)
        self.assertEqual(len(self.entries()), before)
        decision = self.admission.admit(request, self.baseline)
        self.assertIn(request["records"][0]["id"], decision.admitted, decision)


def _investigators():
    from .test_phase_g_step2d import AnInvestigatorsEnvelope

    return AnInvestigatorsEnvelope


class AnInvestigatorsProposal(_investigators()):
    """The Investigator's role template lists ``RECONSTRUCTION_PROPOSAL`` (catalogue §12.3); a reviewer's does not
    name the envelope's obligation."""

    def bound_proposal(self, issued) -> dict:
        rec = self.bind(with_id(record("RECONSTRUCTION_PROPOSAL", target={"units": ["code"]}, outcome="PROPOSED",
                                       actor=self.human())), issued)
        return with_id({**rec, "binding": {**rec["binding"], "item": issued.envelope["contract_revision"]}})

    test_an_investigator_classification_is_admitted = None  # step 2d's own test, not repeated here

    test_a_reviewer_cannot_name_it = None  # step 2d's; the role-template refusal is ReconstructionProposals'

    def own_result(self, issued) -> dict:
        """The investigator's ``TASK_RESULT``, which carries its task's records (R9; gate-lift C11, SD-159)."""

        from ssds.ledger.read import with_id

        from ._fixtures import record

        none = {"claims": {"none": "NONE_MADE"}, "findings": {"none": "NONE_FOUND"},
                "unverified_assumptions": {"none": "NONE_MADE"}}
        rec = self.bind(record("TASK_RESULT", target={"task": issued.envelope["task_id"]}, outcome="FOUND",
                               fields={"slots": none}), issued)
        return with_id({**rec, "binding": {**rec["binding"], "item": issued.envelope["contract_revision"]}})

    def test_an_investigators_proposal_is_admitted(self) -> None:
        issued = self.issue_for("INVESTIGATOR")
        rec = self.bound_proposal(issued)
        decision = self.real.admit(self.signed(issued, [rec, self.own_result(issued)], base_commit=self.observed),
                                   self.observed)
        self.assertIn(rec["id"], decision.admitted, (decision.reasons, decision.refused))


class CaseD(unittest.TestCase):
    """§19.9 Case D: "a production edit makes non-current exactly the reconstruction judgments whose basis named
    it"."""

    def test_an_edit_makes_exactly_the_proposals_whose_basis_named_it_non_current(self) -> None:
        """Mixed modes (``code`` LEGACY, ``doc`` NATIVE), and each proposal's basis names the other unit than its
        target, so "whose basis named it" is told apart from "whose target was edited"."""

        from ssds.derivation import F, T

        from ._scenario import Scenario, attested, content, judgment
        from .test_phase_f_step4c import LAYERED, LAYERED_FILES

        sc = Scenario(LAYERED, dict(LAYERED_FILES), modes={"code": LEGACY})
        self.assertNotEqual(sc.derive().s.mode("code"), sc.derive().s.mode("doc"), "the fixture: mixed modes")
        about_doc = sc.admit(*attested(judgment("RECONSTRUCTION_PROPOSAL", {"units": ["doc"]}, "PROPOSED",
                                                basis=[content("code", sc.rev("code"))])))[0]
        about_code = sc.admit(*attested(judgment("RECONSTRUCTION_PROPOSAL", {"units": ["code"]}, "PROPOSED",
                                                 basis=[content("doc", sc.rev("doc"))])))[0]
        d = sc.derive()
        self.assertEqual((d.current(about_doc["id"]), d.current(about_code["id"])), (T, T))
        sc.absorb({"src/a.py": "a = 2\n"})  # a production edit of the legacy unit, absorbed
        d = sc.derive()
        self.assertEqual((d.current(about_doc["id"]), d.current(about_code["id"])), (F, T),
                         "the proposal whose basis named code, not the one about code")


if __name__ == "__main__":
    unittest.main()
