"""A21's signed scratch composition (REREVIEW/A20/A21 detailing §7.1, §7.4): a fixture ledger on ``ssds-rules/4``
with schema 2 activated by the real ``SCHEMA_MIGRATION`` lifecycle path, or on another system and schema as a
contrast. Genesis declares the modes; every later record is signed and goes through the real Admission; values are
read from the real derivation, status, blocked and brief owners. No support, mode, tenure or workflow fact is seeded.
"""
from unittest import mock

from ssds.admission.genesis import admit_genesis
from ssds.admission.request import request_message
from ssds.derivation import Workflow, derive
from ssds.ledger.read import CUTOVER_RULESET, read_chain, with_id

from . import _fixtures, test_admission_genesis
from ._fixtures import commit, human_key, record, sshsig
from ._scenario import attested, content, on_record, validity
from .test_admission_requests import RequestFixture

UNGOVERNED = {"mode": "UNGOVERNED"}
LEGACY = {"mode": "LEGACY", "protocol": "7.2.1"}


def native(system=CUTOVER_RULESET):
    return {"mode": "NATIVE", "ruleset": system}


def path_unit(uid, kind="D4", path=None, extra=""):
    return f'\n[[unit]]\nid = "{uid}"\nkind = "{kind}"\nscope = [{{ path = "{path or uid + ".md"}" }}]\n{extra}'


class Ledger(RequestFixture):
    """``SYSTEM`` at genesis, schema 2 activated when ``SCHEMA2`` (only ``ssds-rules/4`` has A19 and A21).
    ``guide`` (D3) and ``code`` (D4) come from the genesis fixture; ``UNITS`` adds path units with their files."""

    SYSTEM = CUTOVER_RULESET
    SCHEMA2 = True
    UNITS = ""
    FILES: dict = {}
    MODES = {"guide": LEGACY, "code": native(), "*": UNGOVERNED}
    DOMAIN_POLICY = ""  # extra lines for every D-domain table
    DOMAIN_EXTRA: dict = {}  # domain -> extra lines; "HUMAN" stands for the fixture human's key id

    def setUp(self):
        """``RequestFixture``'s genesis, with the fixture ruleset opt-in for ``SYSTEM``.

        **Claim limit (N5; the Sol review's blocker 3).** The deployed genesis admits only ``LEGACY`` and
        ``UNGOVERNED`` modes (``genesis.SHADOW_MODES``, checked in ``prepare_genesis`` and ``admit_genesis``).
        Every class whose ``MODES`` declares another mode (``NATIVE``; ``UNCLASSIFIED`` in ``Leg3Unclassified``
        alone) widens that set, for exactly the modes it declares, during prepare and admit; this is the lifted
        check ``RequestFixture`` and the other signed fixture families use, and detailing §7.1 grants no exception
        for it. Before widening, the unpatched ``prepare_genesis`` is run on the same spec and must refuse it, naming
        each widened mode, so every cell here pins that its starting state is one the deployed genesis refuses. The
        cells built on it support claims about the real derivation, Admission and status owners downstream of that
        state, not about how the state is reached. A class declaring only deployed modes is not patched."""
        from contextlib import nullcontext
        from ssds.admission.engine import Admission
        from ssds.admission.genesis import SHADOW_MODES, prepare_genesis
        from .test_admission_genesis import GenesisFixture

        with mock.patch.object(test_admission_genesis, "MANIFEST", test_admission_genesis.MANIFEST + self.UNITS):
            GenesisFixture.setUp(self)
        widened = tuple(sorted({m["mode"] for m in self.MODES.values()} - set(SHADOW_MODES)))
        spec = self.spec()
        if widened:
            refused = prepare_genesis(spec, self.home, self.trees)
            self.assertFalse(refused.valid)
            named = {p.split()[4].rstrip(";") for p in refused.problems if p.startswith("shadow genesis declares ")}
            self.assertEqual(named, set(widened), refused.problems)
            self.genesis_widened = widened
        with mock.patch("ssds.admission.genesis.SHADOW_MODES", SHADOW_MODES + widened) if widened else nullcontext():
            prepared = prepare_genesis(spec, self.home, self.trees)
            self.assertTrue(prepared.valid, prepared.problems)
            admit_genesis(self.home, "demo", sshsig(self.private, prepared.message), fixture_ruleset=True)
        self.admission = Admission(self.home, "demo", self.trees, product=self.product)
        self.issuer = self.register_issue_key()
        if self.SCHEMA2:
            from .test_gate_source_schema2 import SchemaFixture
            from dataclasses import replace
            kinds = self.admission.lifecycle_kinds
            SchemaFixture.migrate(self)
            self.admission = replace(self.admission, lifecycle_kinds=kinds)
            patch = mock.patch.object(_fixtures, "RECORD_SCHEMA", 2)
            patch.start()
            self.addCleanup(patch.stop)

    def policy(self):
        h = self.human()
        tables = "".join(f'[domains.{d}]\nacceptors = ["{h}"]\ncutover_holders = ["{h}"]\n{self.DOMAIN_POLICY}'
                         + self.DOMAIN_EXTRA.get(d, "").replace("HUMAN", h) for d in ("D1", "D2", "D3", "D4"))
        return "schema = 1\n" + tables

    def spec(self, **overrides):
        self.private_b, self.public_b = human_key(self.root, "other")
        (self.product / ".ssds/policy.toml").write_text(self.policy())
        for path, text in self.FILES.items():
            target = self.product / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(text)
        self.baseline = commit(self.product, "A21 fixture policy and units")
        overrides["modes"] = self.MODES
        return super().spec(system=self.SYSTEM, human_keys=(self.public, self.public_b), **overrides)

    # -- reading -----------------------------------------------------------------------------

    def w(self):
        return Workflow(derive(read_chain(self.home.ledger_repository("demo"), "demo"), self.trees))

    def d(self):
        return self.w().d

    def triple(self, subject="guide"):
        s, scope, rev = self.d().s.subject_triple(subject)
        return {"subject": s, "scope_id": scope, "rev": rev}

    # -- signed submission ----------------------------------------------------------------------

    def as_human(self, *records, private=None, actor=None):
        req = self.request(list(records), base_position=len(self.entries()) - 1)
        req["binding"] = {"human": {"actor": actor or self.human(),
                                    "signature": sshsig(private or self.private, request_message(req))}}
        return self.admission.admit(req, self.baseline)

    def took(self, *records, private=None, actor=None):
        got = self.as_human(*records, private=private, actor=actor)
        for rec in records:
            self.assertIn(rec["id"], got.admitted, got)
        return records[0]

    def acceptance(self, subject, *basis, outcome="PASS", actor=None, stamp=None, target=None, supersedes=()):
        t = target or self.triple(subject)
        rec = record("ACCEPTANCE", target=t, outcome=outcome, actor=actor or self.human(),
                     basis=[content(subject, t["rev"]), *basis], supersedes=supersedes)
        if stamp:
            rec = with_id({**rec, "recorded_at": stamp})
        return rec

    def accept(self, subject, *basis, **kw):
        rec = self.acceptance(subject, *basis, **kw)
        return self.took(*attested(rec))

    def legacy_import(self, subject="guide", *, target=None, stamp=None):
        t = target or self.triple(subject)
        rec = record("LEGACY_ACCEPTANCE", target=t, outcome="IMPORTED", actor=self.human(),
                     basis=[content(subject, t["rev"])], fields={"legacy": ["fixture:exact-scope-acceptance"]})
        if stamp:
            rec = with_id({**rec, "recorded_at": stamp})
        return self.took(rec)

    def proposal(self, status="RECONSTRUCTED", subject="guide", *, target=None, actor=None, private=None,
                 stamp=None):
        t = target or self.triple(subject)
        rec = record("RECONSTRUCTION_PROPOSAL", target=t, actor=actor or self.human(), outcome="PROPOSED",
                     fields={"status": status})
        if stamp:
            rec = with_id({**rec, "recorded_at": stamp})
        return self.took(rec, private=private, actor=actor)

    def relying(self, consumer, *subjects, stamp=None):
        """A NATIVE consumer's acceptance whose basis holds ``validity`` entries on ``subjects`` (N4's shape)."""
        d = self.d()
        return self.acceptance(consumer, *(validity(s, d.s.cur(s)) for s in subjects), stamp=stamp)

    def move(self, path, text, message="a later fixture revision"):
        """A foreign change of the product, absorbed by Admission at the next request (a new revision)."""
        (self.product / path).write_text(text)
        self.baseline = commit(self.product, message)
        self.admission.admit(self.human_request_empty(), self.baseline)

    def human_b(self):
        from ssds.ledger.read import human_key_id
        return human_key_id(self.public_b)

    def lose_tip(self):
        """A recorded loss boundary through the real path (as ``test_a19_legacy_approvals``' loss cell): one
        sacrificial entry is admitted, the ledger ref loses it, and the human signs the ``LEDGER_LOSS`` record."""
        from ssds.ledger.read import ledger_ref
        from ._fixtures import git
        self.assertEqual(self.admission.admit(self.human_request_empty(), self.baseline).decision, "ACCEPT")
        ledger = self.home.ledger_repository("demo")
        tip = self.entries()[-1]
        git(ledger, "update-ref", ledger_ref("demo"), git(ledger, "rev-parse", tip.commit + "~1"))
        self.assertEqual(self.admission.qualification(self.admission.chain()).state, "ROLLBACK")
        loss = record("LEDGER_LOSS", target=None, actor=self.human(), fields=self.admission.prepare_loss())
        self.admission.admit_lifecycle(loss, sshsig(self.private, self.admission.lifecycle_message(loss)), None)
        return loss

    def human_request_empty(self):
        req = self.request([], base_position=len(self.entries()) - 1)
        req["binding"] = {"human": {"actor": self.human(), "signature": sshsig(self.private, request_message(req))}}
        return req


__all__ = ["LEGACY", "Ledger", "UNGOVERNED", "native", "on_record", "path_unit", "validity"]
