"""7b-iii test-local signed /4 composition for version rollback; never a production factory.

Every positive trajectory uses the real lifecycle Admission, signature verification, Ledger Store, publisher-backed
integration and History; no ACC, currentness, mode or integration predicate is seeded.
"""
from contextlib import contextmanager

from ssds.admission.request import EntryInvalid
from ssds.ledger.read import with_id
from ._fixtures import record, sshsig
from .test_phase_g_7bi_conditions import Premises
from .test_phase_g_7a_schema import LEGACY, NATIVE

#: A well-formed signed citation (SD-228, register revision-10 row 1): an attestation, never resolved or fetched.
BASELINE = {"protocol": "7.2.1", "public_source": "NONE", "recovery": "a" * 40}


class Rollback(Premises):
    """Premises' signed composition plus the rollback lifecycle record and its single-fault refusal helper."""

    def rollback_record(self, *, subject="s1", frame="ADMITTED", actor=None, basis=(), fields=None, **delta):
        value = fields if fields is not None else {"subject": subject, "from": NATIVE, "to": LEGACY,
                                                   "baseline": dict(BASELINE), **delta}
        r = record("MODE_TRANSITION", target=None, actor=actor or self.human(), frame=frame, basis=list(basis),
                   fields=value)
        return with_id({**r, "ruleset": dict(self.derive().s.h.ruleset(self.last().position))})

    def rollback(self, rec=None, *, private=None):
        rec = rec or self.rollback_record()
        sig = sshsig(private or self.private, self.admission.lifecycle_message(rec))
        return self.admission.admit_lifecycle(rec, sig, self.head())

    def refused(self, code, rec, *, private=None, subject="s1"):
        """A single-fault lifecycle refusal: EntryInvalid naming ``code``, and nothing appended or changed."""
        before = len(self.entries())
        state = self.state()
        kept = (state.mode_spec(subject), state.tenure(subject), self.head())
        with self.assertRaisesRegex(EntryInvalid, code):
            self.rollback(rec, private=private)
        self.assertEqual(len(self.entries()), before)
        state = self.state()
        self.assertEqual((state.mode_spec(subject), state.tenure(subject), self.head()), kept)

    def other_human(self):
        """The second registered human (CutoverFixture.spec's), available before genesis writes the policy."""
        from ssds.ledger.read import human_key_id
        from ._fixtures import human_key
        if not hasattr(self, "private_b"):
            self.private_b, self.public_b = human_key(self.root, "other-holder")
        return human_key_id(self.public_b)

    def policy_text(self):
        state = self.state()
        return state.h.objects[state.h.ruleset(state.n)["policy"]].decode()

    def policy_suffix(self, policy):
        """Recorded-policy suffix diagnostic (Premises.with_policy's pattern), below the staged lifecycle writer:
        a host-signed RULESET_ADOPTION entry replacing the policy object, read by the real Policy/State owners.
        Never an accepted policy-adoption producer or positive Admission qualification."""
        import hashlib
        from dataclasses import replace
        from ssds.derivation import State
        from ssds.derivation.history import History
        from ssds.ledger.read import Chain, read_chain
        from ._fixtures import lifecycle_body
        chain = read_chain(self.ledger, "demo")
        prior = self.state()
        data = policy.encode()
        digest = "sha256:" + hashlib.sha256(data).hexdigest()
        rec = record("RULESET_ADOPTION", target=None, fields={**prior.h.ruleset(prior.n), "policy": digest})
        p = len(chain.entries)
        suffix = replace(chain.entries[-1], position=p, entry=lifecycle_body(p, rec, self.head()),
                         objects={digest: data})
        return State(History(Chain("demo", (*chain.entries, suffix)), self.trees))

    def native(self):
        """An ordinary legacy-origin D3 subject cut over through 7b-i's real six conditions and integration."""
        self.qualify()
        self.review()
        k = self.publish_change()
        self.assertEqual((self.state().mode_spec("s1"), self.state().tenure("s1")), (NATIVE, k))
        return k


@contextmanager
def fixture(cls=Rollback):
    f = cls("runTest")
    try:
        f.setUp()
        yield f
    finally:
        f.doCleanups()


UNGOVERNED = {"mode": "UNGOVERNED"}
OTHER = {"mode": "LEGACY", "protocol": "other"}


class Nested(Rollback):
    """NESTED's s1 > p > u, with carriers for p's promotion, p's and s1's cutovers, demotion and restoration."""

    FOLLOWUPS = ("concurrent", "cut", "demote", "restore")

    def promote_legacy(self):
        """Ordinary legacy promotion of p with its exact release (L8i), never a native cutover."""
        from .test_gate_lift_l8i_integration import NESTED, PROMOTED
        from ._scenario import on_record
        parent = self.acceptance("s1", legacy=True)
        self.prepare_change("item", NESTED, PROMOTED)
        release = self.release("p")
        self.acceptance("p", frame=self.frame(), basis=[*self.source_basis(parent), on_record(release, mode="identity")])
        self.review()
        self.publish_change()
        return release

    def subject_cutover(self, item, subject, source, *, status=True):
        """7b-i's real subject cutover on carrier ``item``: record, status, prospective acceptance, integration.
        ``status=False`` relies on a status record still standing on the unchanged triple (§19.3)."""
        files = {"pkg/a.py": "a = 1\n"}
        self.prepare_candidate(item, files)
        self.cutover(self.cutover_record(subject=subject, **{"from": source}))
        if status:
            self.proposal(subject=subject)
        self.acceptance(subject, frame=self.frame())
        self.review()
        return self.publish_change()

    def demote(self):
        from .test_gate_lift_l8i_integration import NESTED, PROMOTED
        self.prepare_change("demote", PROMOTED, NESTED)
        self.review()
        return self.publish_change()

    def ex_ungoverned_nested(self):
        """T6's construction: p promoted inside s1's frozen declared scope, carved out to UNGOVERNED with its
        release, then cut over to NATIVE; s1 then cuts over from LEGACY. Returns (p's cutover, s1's cutover)."""
        release = self.promote_legacy()
        self.transition("p", UNGOVERNED, release)
        kp = self.subject_cutover("cut", "p", UNGOVERNED)
        ks = self.subject_cutover("concurrent", "s1", LEGACY)
        return kp, ks


class Three(Rollback):
    """7b-ii's native unit geometry (s1 > p > u moving into s2), s2 first cut over from LEGACY, plus a NATIVE s3."""

    from ._unit_cutover_fixture import NativeUnit as _NativeUnit
    S3 = '\n[[unit]]\nid = "s3"\nkind = "D3"\nrole = "composite"\nscope = [{ file = "other.txt" }]\n'
    INITIAL = _NativeUnit.INITIAL + S3
    MOVED = _NativeUnit.MOVED + S3
    EXTRA_FILES = {**_NativeUnit.EXTRA_FILES, "other.txt": "third subject\n"}
    MODES = {**_NativeUnit.MODES, "s2": LEGACY, "s3": NATIVE}
    SOURCE = LEGACY  # the mode of s1, whose unit p enters s2
    AUTHOR_SCOPE = '["ssds.manifest","s1","s2","s3","design","p"]'
    FOLLOWUPS = ("concurrent", "cut")

    def setUp(self):
        from .test_gate_lift_l8i_integration import author_block
        self.MODES = {**self.MODES, "s1": self.SOURCE}
        self.BLOCK = author_block("work", scope=self.AUTHOR_SCOPE)
        super().setUp()

    prepare = _NativeUnit.prepare

    def unit_record(self, **delta):
        return self._NativeUnit.cutover_record(self, **delta)

    def s2_native(self):
        self.prepare_candidate("cut", {"theory.md": "t\n"})
        self.cutover(self.cutover_record(subject="s2"))
        self.proposal(subject="s2")
        witness = self.acceptance("s2", frame=self.frame())
        self.review()
        return self.publish_change(), witness

    def unit_in(self):
        """7b-ii's native unit entry of p (with u) from s1 into s2, all six conditions (§19.5)."""
        self.proposal()
        self.prepare()
        self.cutover(self.unit_record())
        witness = self.acceptance("s2", frame=self.frame())
        if self.SOURCE["mode"] == "LEGACY":
            self.release("p")
        self.review()
        return self.publish_change(), witness

    def move_out(self):
        """An ordinary native-to-native move of p from s2 into s3 (Manual §19.1: no transition)."""
        manifest = (self.product / ".ssds/manifest.toml").read_text()
        moved = manifest.replace('part_of = "s2"', 'part_of = "s3"').replace(
            'scope = [{ file = "theory.md" }, { prefix = "pkg/sub/" }]', 'scope = [{ file = "theory.md" }]').replace(
            'scope = [{ file = "other.txt" }]', 'scope = [{ file = "other.txt" }, { prefix = "pkg/sub/" }]')
        self.assertNotEqual(moved, manifest)
        self.prepare_candidate("concurrent", {".ssds/manifest.toml": moved})
        self.acceptance("s2", frame=self.frame())
        self.acceptance("s3", frame=self.frame())
        self.review()
        return self.publish_change()
