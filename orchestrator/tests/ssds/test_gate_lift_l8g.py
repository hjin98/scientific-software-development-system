"""Gate-lift plan L8g: S-6's repository identities, the list in force and the consultation's link check (plan §4.10,
"L8g detailed", revisions 149-150; readings R167-R172; A11 §4.7-§4.8, §4.11-§4.12 and its §8 items 11-14; Manual
§19.9 and §20.3 as amended; SD-187).

* R167: ``REPOSITORY_IDENTITY`` and ``PROJECT_FORK`` are opted in through ``OPT_IN_LIFECYCLE`` on fixture
  compositions only, with ``lifecycle.identity_problems``: ``[identity] designated``, when set, gates both kinds; unset,
  any human under the ledger's own trust roots; an unparseable policy refuses both; the locators are secret-scanned;
  a list shares nothing with any list declared before the latest ``PROJECT_FORK`` (the A11 model's ``forbidden``),
  refused ``EntryInvalid``.
* R168: ``repositories_at`` is the list in force (latest, replacing, ``()`` when none), which ``declared_repositories``
  and the Dispatcher read.
* R169-R170, in one change: the Dispatcher's link check on a qualified head (a failure is ``NOT_ACCEPTED`` with
  ``REPOSITORY_NOT_DECLARED`` and no ``of``), ``repository`` on every ``ACCEPTED`` and ``NOT_ACCEPTED`` and the one
  reason on a ``NOT_ACCEPTED`` naming no triple, both required by the schema, the member guards lifted (``newer``
  kept), Admission's pin check (``REF_TARGET``), and a non-git pin refused before anything is submitted.
* R171 (T-G1): GR37 and R159 are kept, so a declared repository's ``NOT_ACCEPTED`` names ``of`` when a subject was
  identified; A11 §8 item 11's last sentence (the model's M19 case) is not carried.

Admission tests run through the real Admission with signed requests and human-approved lifecycle records; the
lifecycle tests through the opted composition and the F1-composed one; the Dispatcher's link through its real
producer and consumer fixtures (8d's), and a copied-home fork for A11 §8 item 12's Dispatcher half. Expected values
come from the plan's readings, A11 and the A11 model's cases, never from the code under test.
"""

from __future__ import annotations

import importlib.util
import json
import os
import random
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from ssds.admission import genesis as genesis_module
from ssds.admission.engine import OPT_IN_LIFECYCLE, Admission, _BOUNDARY_KINDS
from ssds.admission.genesis import AdmissionHome
from ssds.admission.request import REPORT_KINDS, BoundaryRefused, EntryInvalid, observe_only, shadow_boundary
from ssds.cli import HomeAccess
import ssds.derivation as derivation  # L8g's readers by attribute, so this module also loads on its parent
import ssds.dispatcher.consult as dispatcher
from ssds.derivation import consulted, derive
from ssds.derivation.pem import declared_repositories
from ssds.derivation.state import Policy
from ssds.ledger.qualification import FileWitness, Qualification, lineage_witnesses
from ssds.ledger.read import human_key_id, read_chain, verify_chain, with_id
from ssds.ledger.schema import record_violations

from . import test_admission_genesis, test_ledger
from . import test_gate_lift_l2a as l2a
from . import test_phase_g_step8c_ii as step8c
from . import test_phase_g_step8d as step8d
from ._fixtures import chain_of, commit, entry, human_key, record, sshsig
from ._scenario import HUMAN, Scenario
from .test_admission_requests import RequestFixture
from .test_phase_g_step8a import external
from .test_phase_g_step8b import OF, QUALIFIED, READ, TRIPLE
from .test_phase_g_step8b import consultation as form

# A11 model fixtures (qualification/ssds80/models/cases_a11_model.py:58-65), real values where named
PROTOCOL = "hjin98/scientific-software-development-protocol"  # ssdp-shadow-3's genesis project; the old PEM repository
SYSTEM = "hjin98/scientific-software-development-system"
SYSTEM_URL = "https://github.com/hjin98/scientific-software-development-system"
GIT_A = "https://example.org/producer.git"
GIT_B = "https://example.org/moved/producer.git"
FORKED = "https://example.org/fork.git"
F2 = "https://x/f2.git"
F3 = "https://x/f3.git"
SECRET_LOCATOR = "https://example.org/a?private_token=ghp_" + "A" * 36  # L1a's credential form (GR35)
IDENTITY_KINDS = ("REPOSITORY_IDENTITY", "PROJECT_FORK")
#: the opted composition: 6b's subject form and S-6's identity kinds (GR9; R167)
OPTED = frozenset({"MODE_TRANSITION", *IDENTITY_KINDS})
NOT_DECLARED, NOT_HELD, NO_SINGLE = "REPOSITORY_NOT_DECLARED", "COMMIT_NOT_HELD", "NO_SINGLE_SUBJECT"
MODELS = Path(__file__).resolve().parents[3] / "qualification" / "ssds80" / "models"


def a11_model():
    """The A11 design model, the oracle for R167-R168 (read only, never edited); None outside a full checkout."""

    path = MODELS / "a11_model.py"
    if not path.is_file():
        return None
    spec = importlib.util.spec_from_file_location("a11_model_l8g", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class _Lenient:
    """A stand-in for ``Policy`` at genesis only, so a fixture ledger stores a policy this parser refuses, as a later
    tightening would leave one (``policy_at``'s safe side, L1a's precedent); every other reader parses for real."""

    @staticmethod
    def parse(data, *, system="ssds-rules/1"):
        return Policy.parse(b"schema = 1\n", system=system)


class _Identities(test_admission_genesis.GenesisFixture):
    """A fixture product whose policy is ``POLICY`` (``{a}`` and ``{b}`` the two humans' ids), whose genesis roots two
    humans, ``self.private`` (A) and ``self.private_b`` (B), and declares ``REPOSITORIES``."""

    POLICY: str | None = None
    REPOSITORIES: tuple[str, ...] | None = (GIT_A,)

    def setUp(self) -> None:
        super().setUp()
        self.private_b, self.public_b = human_key(self.root, "other")
        if self.POLICY is not None:
            text = self.POLICY.format(a=human_key_id(self.public), b=human_key_id(self.public_b))
            (self.product / ".ssds" / "policy.toml").write_text("schema = 1\n" + text)
            self.baseline = commit(self.product, "policy")

    def spec(self, **overrides):
        overrides.setdefault("human_keys", (self.public, self.public_b))
        overrides.setdefault("repositories", self.REPOSITORIES)
        return super().spec(**overrides)


class Identities(RequestFixture, _Identities):
    """``RequestFixture``'s ledger over ``_Identities``' genesis, with the opted composition's helpers."""

    UNPARSEABLE = False

    def setUp(self) -> None:
        if self.UNPARSEABLE:
            with mock.patch.object(genesis_module, "Policy", _Lenient):
                super().setUp()
        else:
            super().setUp()

    def opted_in(self, **extra) -> Admission:
        return Admission(self.home, "demo", self.trees, lifecycle_kinds=OPTED, **extra)

    def human_b(self) -> str:
        return human_key_id(self.public_b)

    def declare(self, kind: str, admission=None, by_b: bool = False, **fields) -> int:
        """A human-approved ``kind`` record through ``admission`` (default the opted composition), by A or B."""

        admission = admission or self.opted_in()
        rec = record(kind, target=None, actor=self.human_b() if by_b else self.human(), fields=fields)
        private = self.private_b if by_b else self.private
        return admission.admit_lifecycle(rec, sshsig(private, admission.lifecycle_message(rec)), self.baseline)

    def chain(self):
        return read_chain(self.home.ledger_repository("demo"), "demo")

    def refused(self, kind: str, pattern: str, admission=None, by_b: bool = False, **fields) -> None:
        """Refused ``EntryInvalid`` matching ``pattern``, the head and the entry count unchanged and replay intact."""

        before = [e.digest for e in self.entries()]
        with self.assertRaisesRegex(EntryInvalid, pattern):
            self.declare(kind, admission, by_b, **fields)
        self.assertEqual([e.digest for e in self.entries()], before, "the head and the entry count unchanged")
        chain = self.chain()
        self.assertIsNone(chain.halt)
        derive(chain, self.trees)

    def in_force(self, position: int | None = None) -> tuple[str, ...]:
        chain = self.chain()
        n = len(chain.entries) - 1 if position is None else position
        return derivation.repositories_at(chain, n)


def fork(**extra) -> dict:
    return {"project": "fork", **extra}


# -- test item 1: who may declare, the scan, the list (R167) -------------------------------------------------------


class Designated(Identities):
    """R167, "Who may declare", with the key set to A: A declares both kinds; B, a rooted human the key does not name,
    declares neither (R171's T-G2: the key gates ``PROJECT_FORK`` too, revision 150)."""

    POLICY = '[identity]\ndesignated = ["{a}"]\n'

    def test_admitted_by_a_designated_human(self) -> None:
        """Test item 1: admitted by a designated human, each kind; the list changes exactly at its position."""

        n = self.declare("REPOSITORY_IDENTITY", repositories=[GIT_B])
        self.assertEqual((self.in_force(n - 1), self.in_force(n)), ((GIT_A,), (GIT_B,)))
        m = self.declare("PROJECT_FORK", **fork(repositories=[FORKED]))
        self.assertEqual((m, self.in_force(m - 1), self.in_force(m)), (n + 1, (GIT_B,), (FORKED,)))

    def test_refused_for_a_non_designated_human(self) -> None:
        """Test item 1 (revision 150): B is refused for ``REPOSITORY_IDENTITY`` and for ``PROJECT_FORK``; the mutant
        dropping the fork's designation dies on the second."""

        self.refused("REPOSITORY_IDENTITY", "designated", by_b=True, repositories=[GIT_B])
        self.refused("PROJECT_FORK", "designated", by_b=True, **fork(repositories=[]))
        self.assertEqual(self.in_force(), (GIT_A,), "the list in force unchanged")


class Undesignated(Identities):
    """R167: with no key, A11's default, any human under the trust roots in force, declares both kinds."""

    def test_admitted_by_any_rooted_human(self) -> None:
        """Test item 1: B, rooted and no key set, declares; then forks to ``[]``, returning the ledger to none
        declared (R172's corrected disclosure)."""

        n = self.declare("REPOSITORY_IDENTITY", by_b=True, repositories=[GIT_A, GIT_B])
        self.assertEqual(self.in_force(n), (GIT_A, GIT_B))
        m = self.declare("PROJECT_FORK", by_b=True, **fork(repositories=[]))
        self.assertEqual((self.in_force(m - 1), self.in_force(m)), ((GIT_A, GIT_B), ()))

    def test_a_human_outside_the_roots_is_refused(self) -> None:
        """§3.5's floor, unchanged: a human the trust roots do not name is refused before the content check."""

        stranger_private, stranger_public = human_key(self.root, "stranger")
        admission = self.opted_in()
        rec = record("REPOSITORY_IDENTITY", target=None, actor=human_key_id(stranger_public),
                     fields={"repositories": [GIT_B]})
        before = len(self.entries())
        with self.assertRaisesRegex(EntryInvalid, "verifying approval"):
            admission.admit_lifecycle(rec, sshsig(stranger_private, admission.lifecycle_message(rec)), self.baseline)
        self.assertEqual(len(self.entries()), before)

    def test_refused_content(self) -> None:
        """Test item 1: a credential in a locator (R167's secret scan, R10's precedent) and a schema-invalid list
        (``[]`` and a repeat on ``REPOSITORY_IDENTITY``, a repeat and an absent list on ``PROJECT_FORK``), each
        ``EntryInvalid`` with the head unchanged."""

        self.refused("REPOSITORY_IDENTITY", "SECRET_DETECTED", repositories=[GIT_B, SECRET_LOCATOR])
        self.refused("PROJECT_FORK", "SECRET_DETECTED", **fork(repositories=[SECRET_LOCATOR]))
        self.refused("REPOSITORY_IDENTITY", "cannot be admitted", repositories=[])
        self.refused("REPOSITORY_IDENTITY", "cannot be admitted", repositories=[GIT_B, GIT_B])
        self.refused("PROJECT_FORK", "cannot be admitted", **fork(repositories=[FORKED, FORKED]))
        self.refused("PROJECT_FORK", "cannot be admitted", **fork())
        self.assertEqual(self.in_force(), (GIT_A,))


class Unparseable(Identities):
    """R167 (revision 150, R2): a stored policy the parser refuses (here ``designated = []``, an open form R158 closes)
    refuses both kinds, even for the human who signed genesis."""

    POLICY = "[identity]\ndesignated = []\n"
    UNPARSEABLE = True

    def test_both_kinds_are_refused(self) -> None:
        """Test item 1: refused for each kind; the mutant dropping the fork's gate dies on ``PROJECT_FORK``."""

        from ssds.derivation.state import policy_at
        from ssds.derivation import History

        chain = self.chain()
        self.assertIsNone(policy_at(History(chain, self.trees), len(chain.entries) - 1), "the fixture: unparseable")
        self.refused("REPOSITORY_IDENTITY", "does not parse", repositories=[GIT_B])
        self.refused("PROJECT_FORK", "does not parse", **fork(repositories=[]))


# -- test item 2: PROJECT_FORK and disjointness (A11 §8 item 12, Admission's half; cases_a11_model.py:510-546) -------


class Disjointness(Identities):
    """R167's fork disjointness on this ledger itself (G-G12: a ``PROJECT_FORK`` makes it the fork), genesis declaring
    ``GIT_A`` as the model's ``PRODUCER``."""

    def test_a_fork_states_its_own_list(self) -> None:
        """``fork_must_not_inherit_an_identity``: no list (the schema), or one sharing genesis's locator, is refused;
        a fresh list, or ``[]``, is admitted."""

        self.refused("PROJECT_FORK", "cannot be admitted", **fork())
        self.refused("PROJECT_FORK", "shares", **fork(repositories=[GIT_A, FORKED]))
        n = self.declare("PROJECT_FORK", **fork(repositories=[FORKED]))
        self.assertEqual(self.in_force(n), (FORKED,))

    def test_an_empty_fork_list_is_admitted(self) -> None:
        """R158: ``PROJECT_FORK`` with ``[]`` is admitted; nothing is declared afterwards."""

        n = self.declare("PROJECT_FORK", **fork(repositories=[]))
        self.assertEqual(self.in_force(n), ())

    def test_after_a_move_the_fork_takes_neither_locator(self) -> None:
        """``fork_after_a_move_may_not_retake_the_genesis_locator`` and ``fork_checked_against_every_list_before_it``
        (M23: not genesis's alone)."""

        self.declare("REPOSITORY_IDENTITY", repositories=[GIT_B])
        self.refused("PROJECT_FORK", "shares", **fork(repositories=[GIT_A]))
        self.refused("PROJECT_FORK", "shares", **fork(repositories=[GIT_B]))

    def test_a_later_identity_on_the_fork_cannot_readd_a_producer_locator(self) -> None:
        """``later_identity_record_on_a_fork_cannot_readd_the_producers`` (B2: not the fork record alone): after a
        move and a fork, ``[FORKED, GIT_A]`` and ``[GIT_B]`` are refused, ``[FORKED, F2]`` admitted."""

        self.declare("REPOSITORY_IDENTITY", repositories=[GIT_B])
        self.declare("PROJECT_FORK", **fork(repositories=[FORKED]))
        self.refused("REPOSITORY_IDENTITY", "shares", repositories=[FORKED, GIT_A])
        self.refused("REPOSITORY_IDENTITY", "shares", repositories=[GIT_B])
        n = self.declare("REPOSITORY_IDENTITY", repositories=[FORKED, F2])
        self.assertEqual(self.in_force(n), (FORKED, F2))

    def test_a_fork_of_a_fork_is_checked_against_the_latest_fork(self) -> None:
        """``fork_of_a_fork_checked_against_the_latest_fork`` (re-check N4): after a second fork, the first fork's
        locators may not return."""

        self.declare("PROJECT_FORK", **fork(repositories=[FORKED]))
        self.declare("REPOSITORY_IDENTITY", repositories=[FORKED, F2])
        self.declare("PROJECT_FORK", project="fork-2", repositories=[F3])
        self.refused("REPOSITORY_IDENTITY", "shares", repositories=[F3, FORKED])
        self.refused("REPOSITORY_IDENTITY", "shares", repositories=[F3, F2])
        self.refused("REPOSITORY_IDENTITY", "shares", repositories=[GIT_A])
        n = self.declare("REPOSITORY_IDENTITY", repositories=[F3, "https://x/f4.git"])
        self.assertEqual(self.in_force(n), (F3, "https://x/f4.git"))

    def test_without_a_fork_a_dropped_locator_returns(self) -> None:
        """``identity_record_without_a_fork_may_restore_a_locator``."""

        self.declare("REPOSITORY_IDENTITY", repositories=[GIT_B])
        n = self.declare("REPOSITORY_IDENTITY", repositories=[GIT_A, GIT_B])
        self.assertEqual(self.in_force(n), (GIT_A, GIT_B))


# -- test item 3: F1 (survey §3) -------------------------------------------------------------------------------


#: Phase F's accepted kinds, F1's frozen boundary (Phase G plan GR13), written out from ``_ACCEPTED``'s Phase F block
PHASE_F_KINDS = REPORT_KINDS | {
    "CHALLENGE", "ADJUDICATION", "WITHDRAWAL", "NON_AUTHORSHIP_ATTESTATION", "MATERIALITY_RECLASSIFICATION",
    "COORDINATION_DECISION", "ACCEPTANCE", "LEGACY_ACCEPTANCE", "REVIEW", "EQUIVALENCE", "INTAKE_DISPOSITION",
    "LINEAGE_ATTESTATION", "REALIZATION", "EVIDENCE_ASSESSMENT", "COMPLETENESS", "IMMATERIALITY",
    "CUSTODY_ENUMERATION", "AVAILABILITY"}


class F1(Identities):
    """F1 stays frozen (survey §3; A11 decision 10 stays the stakeholder's own): the production compositions name no
    lifecycle kinds, so both identity kinds are refused before F1 is reached; the opted composition with
    ``shadow_boundary`` installed refuses them ``BoundaryRefused``; ``_BOUNDARY_KINDS`` is Phase F's set."""

    def test_the_production_compositions_refuse_both(self) -> None:
        scripts = Path(__file__).resolve().parents[2] / "scripts"
        spec = importlib.util.spec_from_file_location("retire_shadow_l8g", scripts / "retire_shadow.py")
        retire = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(retire)
        before = len(self.entries())
        for name, admission in (
                ("observe_only", observe_only(self.home.root, "demo", self.trees, self.product, None, shadow_boundary)),
                ("retire_shadow.py", retire.admission(self.home, "demo", self.product)),
                ("the fixture default", self.admission)):
            for kind, fields in (("REPOSITORY_IDENTITY", {"repositories": [GIT_B]}),
                                 ("PROJECT_FORK", fork(repositories=[]))):
                with self.subTest(name, kind=kind):
                    with self.assertRaisesRegex(EntryInvalid, "not admitted through this path"):
                        self.declare(kind, admission, **fields)
        self.assertEqual(len(self.entries()), before, "nothing appended")

    def test_the_opted_composition_under_f1_refuses_both(self) -> None:
        bounded = self.opted_in(entry_policy=shadow_boundary)
        before = len(self.entries())
        for kind, fields in (("REPOSITORY_IDENTITY", {"repositories": [GIT_B]}),
                             ("PROJECT_FORK", fork(repositories=[]))):
            with self.subTest(kind):
                with self.assertRaises(BoundaryRefused):
                    self.declare(kind, bounded, **fields)
        self.assertEqual(len(self.entries()), before)

    def test_the_boundary_is_unchanged_and_the_opt_in_names_them(self) -> None:
        self.assertEqual(set(_BOUNDARY_KINDS), PHASE_F_KINDS)
        self.assertFalse({*IDENTITY_KINDS, "EXTERNAL_CONSULTATION", "LEGACY_RELEASE"} & _BOUNDARY_KINDS)
        self.assertEqual(OPT_IN_LIFECYCLE, OPTED | {"LEGACY_RELEASE", "SCHEMA_MIGRATION", "RULESET_ADOPTION"})


# -- test item 4: the list reader (R168) ---------------------------------------------------------------------------


def scenario(repositories=(GIT_A,)) -> Scenario:
    return Scenario(l2a.MANIFEST, {"other/a.md": "a\n"}, repositories=list(repositories) if repositories else None)


def declare(sc: Scenario, kind: str, repositories: list[str], **fields) -> int:
    """A Scenario lifecycle entry stating ``repositories``; its position."""

    if kind == "PROJECT_FORK":
        fields.setdefault("project", "fork")
    sc.lifecycle(record(kind, target=None, actor=HUMAN, fields={"repositories": repositories, **fields}))
    return sc.position - 1


def chain(sc: Scenario):
    return chain_of("demo", sc.entries, sc.objects)


class TheListInForce(unittest.TestCase):
    """R168: ``repositories_at`` is the latest list at or before the position, replacing and never merging, ``()``
    when none; equal to the A11 model's ``declared``. Its mutants (genesis only, merging, off by one, ignoring a fork)
    each die here."""

    def at(self, c, position: int) -> tuple[str, ...]:
        return derivation.repositories_at(c, position)

    def test_genesis_only(self) -> None:
        sc = scenario()
        sc.absorb({"other/a.md": "b\n"})
        self.assertEqual([self.at(chain(sc), n) for n in (0, 1)], [(GIT_A,), (GIT_A,)])
        self.assertEqual(self.at(chain(scenario(None)), 0), (), "ssdp-shadow-3's genesis: none declared")

    def test_replacement_at_its_position(self) -> None:
        sc = scenario()
        sc.absorb({"other/a.md": "b\n"})
        n = declare(sc, "REPOSITORY_IDENTITY", [GIT_B])
        sc.absorb({"other/a.md": "c\n"})
        c = chain(sc)
        self.assertEqual([self.at(c, k) for k in (n - 1, n, n + 1)], [(GIT_A,), (GIT_B,), (GIT_B,)],
                         "one before, at and after the declaration; replaced, never merged")
        self.assertEqual(derivation.repository_lists(c, n),
                         [(0, "GENESIS", (GIT_A,)), (n, "REPOSITORY_IDENTITY", (GIT_B,))])

    def test_a_fork_with_an_empty_list(self) -> None:
        sc = scenario()
        n = declare(sc, "PROJECT_FORK", [])
        self.assertEqual((self.at(chain(sc), n - 1), self.at(chain(sc), n)), ((GIT_A,), ()))
        m = declare(sc, "PROJECT_FORK", [FORKED])
        self.assertEqual(self.at(chain(sc), m), (FORKED,))

    def test_the_derivation_reads_it(self) -> None:
        """``declared_repositories`` at the state's own position (its four PEM consumers read it unchanged)."""

        sc = scenario()
        n = declare(sc, "REPOSITORY_IDENTITY", [GIT_B, GIT_A])
        self.assertEqual(declared_repositories(sc.derive(n - 1).s), (GIT_A,))
        self.assertEqual(declared_repositories(sc.derive(n).s), (GIT_B, GIT_A), "its own order, exact")

    def test_equal_to_the_a11_model(self) -> None:
        """R167-R168 against the A11 model's ``declared`` and ``forbidden`` over random lifecycle chains."""

        model = a11_model()
        if model is None:
            self.skipTest("the qualification models are not in this checkout")
        rng = random.Random(8)
        pool = [GIT_A, GIT_B, FORKED, F2, F3]
        for _ in range(400):
            sc = scenario(rng.sample(pool, rng.randint(1, 2)) if rng.random() < 0.7 else None)
            lifecycle = [(0, "GENESIS", {"repositories": sc.entries[0]["lifecycle"]["fields"]["repositories"]}
                          if "repositories" in sc.entries[0]["lifecycle"]["fields"] else {})]
            for _ in range(rng.randint(0, 6)):
                if rng.random() < 0.3:
                    sc.absorb({"other/a.md": f"{rng.random()}\n"})
                    continue
                kind = rng.choice(IDENTITY_KINDS)
                listed = rng.sample(pool, rng.randint(0 if kind == "PROJECT_FORK" else 1, 2))
                p = declare(sc, kind, listed)
                lifecycle.append((p, kind, {"repositories": listed}))
            c = chain(sc)
            for k in range(len(sc.entries)):
                self.assertEqual(self.at(c, k), model.declared(lifecycle, k))
                lists = derivation.repository_lists(c, k)
                self.assertEqual(derivation.forbidden_repositories(lists, k), model.forbidden(lifecycle, k))


# -- test item 5: the PEM foreign predicate with identity entries (A11 §8 item 14) ----------------------------------


class TheForeignPredicate(unittest.TestCase):
    """A11 §8 item 14 with the real genesis values: ``ssdp-shadow-3``'s genesis declares nothing, so both roots are
    foreign until a ``REPOSITORY_IDENTITY`` declares this repository's spellings, and before its position; the
    protocol project's root stays foreign; a spelling the list lacks is foreign; a route through another declared
    spelling names this project."""

    def declared_after(self, text: str):
        sc = l2a.published(text, repositories=None)
        n = declare(sc, "REPOSITORY_IDENTITY", [SYSTEM, SYSTEM_URL])
        return sc, n

    def test_the_fresh_root_local_after_the_declaration_only(self) -> None:
        sc, n = self.declared_after(l2a.memory(repository=SYSTEM))
        self.assertTrue(l2a.facts(sc, position=n - 1).foreign, "before the declaration's position")
        self.assertFalse(l2a.facts(sc, position=n).foreign, "after it: local")

    def test_the_protocol_root_stays_foreign(self) -> None:
        sc, n = self.declared_after(l2a.memory(repository=PROTOCOL))
        self.assertEqual((l2a.facts(sc, position=n - 1).foreign, l2a.facts(sc, position=n).foreign), (True, True))

    def test_a_spelling_the_list_lacks_is_foreign(self) -> None:
        for spelling in (SYSTEM.upper(), SYSTEM_URL + ".git", "hjin98-scientific-software-development-system"):
            with self.subTest(spelling):
                sc, n = self.declared_after(l2a.memory(repository=spelling))
                self.assertTrue(l2a.facts(sc, position=n).foreign)

    def test_a_route_through_another_declared_spelling_names_this_project(self) -> None:
        """The root names ``SYSTEM_URL`` and the overlay's base route names ``SYSTEM`` (a route's source carries no
        scheme): it composes after the declaration, and does not name this project on the same ledger without it."""

        blocks = (l2a.family(), l2a.family("SP-001", "SUCCESS_PATTERN"))
        for declared in (True, False):
            with self.subTest(declared=declared):
                sc = l2a.published(l2a.memory(*blocks, repository=SYSTEM_URL), repositories=None)
                if declared:
                    declare(sc, "REPOSITORY_IDENTITY", [SYSTEM, SYSTEM_URL])
                sc.absorb({l2a.ROOT_PATH: l2a.memory(*blocks, repository=SYSTEM_URL, overlay=l2a.based(sc, SYSTEM))})
                f = l2a.facts(sc, l2a.Graph(sc))
                if declared:
                    self.assertEqual((f.state, f.cause, f.foreign), ("READABLE", None, False), f.detail)
                else:
                    self.assertEqual((f.cause, f.detail), ("CONFLICTING_COMPOSITION",
                                                           "the overlay's base does not name this project"))


# -- test item 6: the Dispatcher (A11 §8 items 11-13; R169) --------------------------------------------------------


class Producer(step8d.Consultation):
    """8d's producer and consumer; the producer's identity records go through its own opted Admission."""

    def producer_state(self) -> tuple[dict, dict]:
        """The producer's SSDS home and product repository, byte for byte (the human's signing scratch beside them
        is the fixture's, not the ledger's)."""

        return step8d.snapshot(self.producer.home.root), step8d.snapshot(self.producer.product)

    def producer_declares(self, kind: str, home=None, **fields) -> int:
        p = self.producer
        admission = Admission(home or p.home, "demo", p.trees, lifecycle_kinds=OPTED)
        rec = record(kind, target=None, actor=p.human(), fields=fields)
        return admission.admit_lifecycle(rec, sshsig(p.private, admission.lifecycle_message(rec)), p.head())

    def link_failure(self, rec: dict, head: str) -> None:
        """Item 13's record: ``NOT_ACCEPTED`` with ``head``, ``repository`` and ``REPOSITORY_NOT_DECLARED``, no
        ``of``."""

        self.assertEqual((rec["outcome"], rec["reason"]), ("NOT_ACCEPTED", [NOT_DECLARED]))
        self.assertEqual((rec["fields"]["head"], rec["fields"]["repository"]), (head, self.pin["git"]))
        self.assertNotIn("of", rec["fields"], "a link failure names no triple (R169)")


class TheRepositoryMove(Producer):
    """A11 §8 item 11 and item 13's "a move at the qualified head itself is read"."""

    def test_a_dropped_locator_supersedes_the_import(self) -> None:
        self.producer.accept()
        self.run_consult()
        first = self.last()
        self.assertEqual((first["outcome"], first["fields"]["repository"]), ("ACCEPTED", step8d.PRODUCER_GIT))
        imported = self.importing(first["id"])
        self.assertIn(imported["id"], self.as_human(imported).admitted)
        self.producer_declares("REPOSITORY_IDENTITY", repositories=[GIT_B])
        before = self.producer_state()
        decision = self.run_consult()
        self.assertEqual((decision.decision, decision.reasons, decision.refused), ("ACCEPT", (), ()), decision)
        rec = self.last()
        # the qualified head is the move itself: read at it, not before it
        self.link_failure(rec, self.access.chain().entries[-1].digest)
        self.assertEqual(rec["supersedes"], [first["id"]], "superseding the earlier ACCEPTED")
        self.assertEqual((self.state().current(imported["id"]), self.state().valid("model")), (step8d.F, step8d.F))
        self.assertEqual(self.producer_state(), before, "the producer byte-identical")

    def test_keeping_both_locators_keeps_it(self) -> None:
        self.producer.accept()
        self.run_consult()
        imported = self.importing(self.last()["id"])
        self.as_human(imported)
        self.producer_declares("REPOSITORY_IDENTITY", repositories=[GIT_B, step8d.PRODUCER_GIT])
        self.run_consult()
        rec = self.last()
        self.assertEqual((rec["outcome"], rec["fields"]["repository"], rec["reason"], rec["supersedes"]),
                         ("ACCEPTED", step8d.PRODUCER_GIT, [], []))
        self.assertEqual(self.state().valid("model"), step8d.T)


class TheSharedGenesisFork(Producer):
    """A11 §8 item 12's Dispatcher half on a copied-home fork (G-G12; PC-B6): the producer's SSDS home (ledger
    repository, file witness, host key) copied, ``PROJECT_FORK`` appended through an opted Admission on the copy. Both
    share the genesis digest, so only the link tells them apart. The copy's file witness answers at the location its
    genesis names only while the fork appends, swapped in and back, so the producer's witness is never written."""

    def forked(self) -> HomeAccess:
        p = self.producer
        root = Path(tempfile.mkdtemp(prefix="fork-", dir=self.root))
        shutil.copytree(p.home.root, root / "ssds-home", symlinks=True)
        home = AdmissionHome(root / "ssds-home")
        mine, aside = p.home.witness_root, p.home.witness_root.with_name("witness.producer")
        os.rename(mine, aside)
        os.rename(home.witness_root, mine)
        try:
            self.producer_declares("PROJECT_FORK", home=home, project="fork", repositories=[FORKED])
        finally:
            os.rename(mine, home.witness_root)
            os.rename(aside, mine)
        self.fork_witness = FileWitness(home.witness_root)
        return HomeAccess(home, "demo")

    def fork_reports(self, chain):
        witnesses = lineage_witnesses(chain)
        return ({w.id: self.fork_witness.read("demo") for w in witnesses},
                {w.id: self.fork_witness.statement("demo") for w in witnesses})

    def test_the_fork_does_not_answer_for_the_producers_pin(self) -> None:
        self.producer.accept()
        before = self.producer_state()
        fork_access = self.forked()
        self.assertEqual(fork_access.chain().entries[0].digest, self.expected, "a shared genesis")
        self.assertEqual(self.producer_state(), before, "the producer byte-identical after the fork")
        self.run_consult()
        first = self.last()
        self.assertEqual(first["outcome"], "ACCEPTED", "on the producer")
        decision = self.run_consult(read_chain=fork_access.chain, read_reports=self.fork_reports)
        self.assertEqual((decision.decision, decision.refused), ("ACCEPT", ()), decision)
        rec = self.last()
        fork_chain = fork_access.chain()
        self.link_failure(rec, fork_chain.entries[-1].digest)
        self.assertEqual(rec["supersedes"], [first["id"]])
        held = len(fork_chain.entries) - 1
        self.assertIsNotNone(consulted(derive(fork_chain, self.producer.trees), self.pin, held),
                             "the fork's subject would map: only the link refuses it")
        self.assertEqual(self.producer_state(), before, "and after both consultations")


class TheUndeclaredLedger(Producer):
    """A11 §8 item 13: on a ledger declaring no repository (``ssdp-shadow-3`` as it is) a git-pin consultation is
    recorded, a link failure naming no triple; the four non-reading outcomes carry no ``repository``."""

    PRODUCER_REPOSITORIES = None

    def test_the_link_failure_is_recorded(self) -> None:
        self.producer.accept()
        before = self.producer_state()
        decision = self.run_consult()
        self.assertEqual((decision.decision, decision.reasons, decision.refused), ("ACCEPT", (), ()), decision)
        rec = self.last()
        self.link_failure(rec, self.access.chain().entries[-1].digest)
        self.assertEqual(rec["supersedes"], [], "nothing standing")
        self.assertEqual(self.producer_state(), before)

    def test_the_non_reading_outcomes_carry_no_repository(self) -> None:
        for n, state in enumerate(("FORK", "ROLLBACK", "RETIRED", "UNQUALIFIED")):
            with self.subTest(state), mock.patch("ssds.dispatcher.consult.currentness",
                                                 return_value=Qualification(state)):
                self.run_consult()
                rec = self.last()
                self.assertEqual((rec["outcome"], rec["reason"]), (state, []))
                self.assertFalse({"repository", "head", "of"} & set(rec["fields"]))


class TheReadingReasons(Producer):
    """R169: a declared repository's ``NOT_ACCEPTED`` names ``of`` with no reason when a subject was identified
    (R171's T-G1: GR37 and R159 kept); otherwise ``unconsulted_reason``'s cause."""

    def test_a_not_accepted_naming_the_triple_carries_no_reason(self) -> None:
        self.run_consult()
        rec = self.last()
        self.assertEqual((rec["outcome"], rec["fields"]["of"], rec["fields"]["repository"], rec["reason"]),
                         ("NOT_ACCEPTED", self.producer_triple(), step8d.PRODUCER_GIT, []))

    def test_the_sibling_query(self) -> None:
        self.producer.accept()
        other = derive(self.access.chain(), self.producer.trees)
        head = other.s.n
        reason = derivation.unconsulted_reason
        self.assertEqual(reason(other, {**self.pin, "commit": "f" * 40}, head), NOT_HELD)
        self.assertEqual(reason(other, {**self.pin, "path": "nowhere.md"}, head), NO_SINGLE)
        self.assertIsNone(reason(other, self.pin, head), "one subject: no reason")
        self.assertIsNone(reason(other, {**self.pin, "path": "src"}, head), "a directory naming one subject")


class TheUnreachedCommit(Producer):
    PIN = {"commit": "f" * 40}

    def test_commit_not_held(self) -> None:
        self.producer.accept()
        self.run_consult()
        rec = self.last()
        self.assertEqual((rec["outcome"], rec["reason"], rec["fields"]["repository"]),
                         ("NOT_ACCEPTED", [NOT_HELD], step8d.PRODUCER_GIT))
        self.assertNotIn("of", rec["fields"])


class TheUnmatchedPath(Producer):
    PIN = {"path": "nowhere.md"}

    def test_no_single_subject(self) -> None:
        self.producer.accept()
        self.run_consult()
        rec = self.last()
        self.assertEqual((rec["outcome"], rec["reason"], rec["fields"]["repository"]),
                         ("NOT_ACCEPTED", [NO_SINGLE], step8d.PRODUCER_GIT))
        self.assertNotIn("of", rec["fields"])


class TheNonGitPin(step8c.External):
    """R169 (G-G8; GR37 builds no package, dataset or DOI consultation): a pin without ``git`` is refused before any
    read, and nothing is submitted."""

    MANIFEST = test_admission_genesis.MANIFEST + external(step8c.FORMS_PKG)

    def test_nothing_is_read_or_submitted(self) -> None:
        reads, submitted = [], []
        before = len(self.entries())

        def read_chain():
            reads.append(1)
            raise AssertionError("never read")

        refusal = getattr(dispatcher, "NotAGitPin", None)
        self.assertIsNotNone(refusal, "the Dispatcher's refusal of a non-git pin (R169)")
        with self.assertRaises(refusal):
            dispatcher.consult(self.state(), self.issuer, submitted.append, "model", expected="sha256:" + "0" * 64,
                               read_chain=read_chain, read_reports=lambda chain: ({}, {}), trees=self.trees,
                               recorded_at="2026-11-13T00:00:00Z", governs={"mode": "LEGACY", "protocol": "7.2.1"})
        self.assertEqual((reads, submitted, len(self.entries())), ([], [], before))


# -- test item 7: Admission (R170) ---------------------------------------------------------------------------------


class TheAdmission(step8c.External):
    """R170 at the real Admission, Dispatcher-signed requests: ``repository`` other than the local pin's git is
    ``REF_TARGET`` on both reading outcomes; a missing one, or a ``NOT_ACCEPTED`` naming no triple without its reason,
    is ``SCHEMA_RECORD``; a schema-valid ``newer`` is admitted, R176's narrow L8h lift
    (``test_newer_is_consumed_at_l8h``)."""

    def with_fields(self, rec: dict, drop=(), **fields) -> dict:
        kept = {k: v for k, v in rec["fields"].items() if k not in drop}
        return with_id({**rec, "fields": {**kept, **fields}})

    def test_the_local_pins_repository_is_admitted(self) -> None:
        adverse = self.consultation("NOT_ACCEPTED")
        self.assertEqual(adverse["fields"]["repository"], step8c.GIT["git"])
        self.assertEqual(self.dispatch(adverse), (True, ()))
        named = self.with_fields(self.consultation("NOT_ACCEPTED", n=1), of=self.triple())
        named = with_id({**named, "reason": [], "supersedes": [adverse["id"]]})
        self.assertEqual(self.dispatch(named), (True, ()), "of named, no reason")
        self.assertEqual(self.dispatch(self.consultation()), (True, ()))

    def test_another_repository_is_ref_target(self) -> None:
        """A11 §8 item 13's last sentence; the model's ``admit_consultation``."""

        for name, rec in (("ACCEPTED", self.consultation()),
                          ("NOT_ACCEPTED with a reason", self.consultation("NOT_ACCEPTED", n=1)),
                          ("NOT_ACCEPTED naming of", with_id({**self.with_fields(self.consultation("NOT_ACCEPTED", n=2),
                                                                                  of=self.triple()), "reason": []}))):
            for repository in (GIT_A, step8c.GIT["git"].upper(), step8c.GIT["git"] + "/"):
                with self.subTest(name, repository=repository):
                    self.assertEqual(self.dispatch(self.with_fields(rec, repository=repository)),
                                     (False, ("REF_TARGET",)))

    def test_the_schema_requires_both(self) -> None:
        cases = {
            "ACCEPTED without repository": self.with_fields(self.consultation(), drop=("repository",)),
            "NOT_ACCEPTED without repository": self.with_fields(self.consultation("NOT_ACCEPTED"),
                                                                drop=("repository",)),
            "NOT_ACCEPTED without of and without a reason": with_id({**self.consultation("NOT_ACCEPTED", n=3),
                                                                     "reason": []}),
        }
        for name, rec in cases.items():
            with self.subTest(name):
                self.assertTrue(record_violations(rec))
                self.assertEqual(self.dispatch(rec), (False, ("SCHEMA_RECORD",)))

    def test_newer_is_consumed_at_l8h(self) -> None:
        accepted = self.consultation()
        rec = self.with_fields(accepted, newer={**accepted["fields"]["of"], "rev": "sha256:" + "9" * 64})
        self.assertEqual(record_violations(rec), [], "schema-valid first")
        self.assertEqual(self.dispatch(rec), (True, ()))  # R176: the narrow L8h lift


class ThePackagePinnedUnit(step8c.External):
    """R170 (G-G8): a reading consultation of a unit pinned without ``git`` is ``REF_TARGET``, whatever it names."""

    MANIFEST = step8c.PINNED + external(step8c.FORMS_PKG, "lib")

    def test_ref_target(self) -> None:
        lib = self.triple("lib")
        rec = self.consultation(target=lib)
        self.assertEqual(rec["fields"]["repository"], READ["repository"], "no git to name: the form's default")
        self.assertEqual(self.dispatch(rec), (False, ("REF_TARGET",)))
        self.assertEqual(self.dispatch(self.consultation("FORK", target=lib)), (True, ()), "reading no subject")


# -- test item 8: at read --------------------------------------------------------------------------------------------


class AtRead(test_ledger.LedgerFixture):
    """Item 8 (L8e item 5's pattern): each form L8g newly opens halts authenticated reading at its position; its
    closed form reads."""

    raws = test_ledger.ChainVerification.raws
    resigned = test_ledger.ChainVerification.resigned

    def admitted(self, raws: list, records: list) -> dict:
        previous = json.loads(raws[1].files["entry.json"])["prev"]
        section = {"request_id": "sha256:" + "1" * 64, "decision": "ACCEPT", "reasons": [],
                   "base_commit": self.baseline, "admitted_commit": self.baseline, "adopted_deltas": [],
                   "integrates": None, "refused": []}
        return entry("demo", 1, previous, self.key, kind="ADMISSION", obs=self.baseline, admission=section,
                     records=records)

    def test_each_newly_open_form_halts_and_its_closed_form_reads(self) -> None:
        raws = self.raws()
        cases = (
            ("ACCEPTED without repository", form("ACCEPTED", {**QUALIFIED, "of": OF}),
             form("ACCEPTED", {**READ, "of": OF})),
            ("NOT_ACCEPTED without repository", form("NOT_ACCEPTED", QUALIFIED), form("NOT_ACCEPTED", READ)),
            ("NOT_ACCEPTED without of or reason", form("NOT_ACCEPTED", READ, reason=[]),
             form("NOT_ACCEPTED", READ, reason=[NOT_DECLARED])),
        )
        for name, open_form, closed in cases:
            for which, rec, halts in (("open", open_form, True), ("closed", closed, False)):
                with self.subTest(name, form=which):
                    chain = verify_chain("demo", [raws[0], self.resigned(raws[1], self.admitted(raws, [rec]))])
                    self.assertEqual((chain.halt, chain.readable_through), ((1, 0) if halts else (None, 1)),
                                     chain.halt_reasons)
        self.assertEqual(TRIPLE["subject"], "model", "the forms' target")


# -- test item 10: the design models -----------------------------------------------------------------------------


class TheDesignModels(unittest.TestCase):
    """Item 10: L8g changes no model; the G2 Stage S models run unchanged, in their own process."""

    def test_they_run(self) -> None:
        script = MODELS / "run_models.py"
        if not script.is_file():
            self.skipTest("the qualification models are not in this checkout")
        done = subprocess.run([sys.executable, "-I", str(script)], capture_output=True, text=True, timeout=600,
                              env=dict(os.environ), check=False)
        self.assertEqual(done.returncode, 0, done.stdout[-2000:] + done.stderr[-2000:])


if __name__ == "__main__":
    unittest.main()
