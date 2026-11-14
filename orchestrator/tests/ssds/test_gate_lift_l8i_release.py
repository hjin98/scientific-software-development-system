"""L8i legacy release qualification through the signed lifecycle and its held-head reader."""

from __future__ import annotations

import unittest

from ssds.admission.engine import Admission, shadow_boundary
from ssds.admission.genesis import admit_genesis, prepare_genesis
from ssds.admission.request import BoundaryRefused, EntryInvalid, request_message
from ssds.derivation import Frame, Policy, Transformation, derive, eligible_releases, trust_roots
from ssds.derivation.legacy_release import Source, applicable
from ssds.ledger.read import L8I_RULESET, SYSTEM_RULESET, human_key_id, ledger_ref, read_chain, transformation_id, with_id

from ._fixtures import commit, git, human_key, record, sshsig
from .test_admission_genesis import GenesisFixture, LEGACY, MANIFEST
from .test_admission_requests import RequestFixture, finding

PROMOTED = MANIFEST.replace(
    'id = "guide.intro"\nsubject = false',
    'id = "guide.intro"\nkind = "D3"\nsubject = true',
)


class SignedRelease(GenesisFixture):
    def setUp(self) -> None:
        super().setUp()
        self.private_b, self.public_b = human_key(self.root, "other")
        self.actor, self.actor_b = human_key_id(self.public), human_key_id(self.public_b)
        self.observed = self.baseline

    def activate(self, system=L8I_RULESET, *, protocol="7.2.1", modes=None):
        (self.product / ".ssds" / "policy.toml").write_text(
            "schema = 1\n" + (f'[legacy_owners]\n"{protocol}" = "{self.actor}"\n' if protocol else "")
        )
        self.baseline = self.observed = commit(self.product, "legacy release policy")
        prepared = prepare_genesis(self.spec(system=system, human_keys=(self.public, self.public_b),
                                             **({"modes": modes} if modes is not None else {})), self.home, self.trees)
        self.assertTrue(prepared.valid, prepared.problems)
        admitted = admit_genesis(self.home, "demo", sshsig(self.private, prepared.message),
                                 fixture_ruleset=system == L8I_RULESET)
        self.assertEqual(admitted.qualification, "QUALIFIED")
        self.admission = Admission(self.home, "demo", self.trees, product=self.product,
                                   lifecycle_kinds=frozenset({"LEGACY_RELEASE", "MODE_TRANSITION"}))

    def chain(self):
        return read_chain(self.home.ledger_repository("demo"), "demo")

    def held(self):
        return derive(self.admission.held_head(), self.trees)

    def release(self, units=("guide.intro",), *, actor=None, **changes):
        rec = record("LEGACY_RELEASE", target=None, actor=actor or self.actor, fields={"scope": list(units)})
        return with_id({**rec, **changes})

    def sign_and_submit(self, rec, *, by=None, admission=None, signature=None):
        admission = admission or self.admission
        if signature is None:
            signature = sshsig(by or self.private, admission.lifecycle_message(rec))
        return admission.admit_lifecycle(rec, signature, self.observed)

    def approved(self, rec=None):
        pos = self.sign_and_submit(rec or self.release())
        chain = self.admission.held_head()
        self.assertEqual(chain.readable_through, pos)
        return chain.entries[pos].lifecycle["id"]

    def refuse(self, pattern, rec=None, error=EntryInvalid, **options):
        before = self.chain().digests()
        with self.assertRaisesRegex(error, pattern):
            self.sign_and_submit(rec or self.release(), **options)
        self.assertEqual(self.chain().digests(), before)

    def frame(self, held, declaration=PROMOTED, content=None):
        (self.product / ".ssds" / "manifest.toml").write_text(declaration)
        if content is not None:
            (self.product / "guide.md").write_text(content)
        candidate = commit(self.product, "prospective scope")
        git(self.product, "reset", "--hard", self.observed)
        return Frame(held.s.h, held.s.n, Transformation(transformation_id(self.observed, candidate),
                                                        self.observed, candidate), None)

    def observe_content(self, *, guide=None, executable=False, more=None):
        path = self.product / "guide.md"
        if guide is not None:
            path.write_text(guide)
        path.chmod(0o755 if executable else 0o644)
        for relative, value in (more or {}).items():
            (self.product / relative).write_text(value)
        held = self.held()
        self.observed = commit(self.product, "observed legacy content")
        request = RequestFixture.request(self, [finding()], base_position=held.s.n,
                                         base_commit=held.s.h.head(held.s.n))
        self.admission.admit(request, self.observed)
        self.assertEqual(self.held().s.h.head(self.held().s.n), self.observed)

    def test_actual_observing_writer_is_opted_in_and_phase_f_still_refuses(self):
        self.activate()
        before = self.held()
        rec = self.release()
        self.refuse("not admitted through this path", rec, admission=Admission(self.home, "demo", self.trees))
        f1 = Admission(self.home, "demo", self.trees, lifecycle_kinds=frozenset({"LEGACY_RELEASE"}),
                       entry_policy=shadow_boundary)
        self.refuse("later phase", rec, BoundaryRefused, admission=f1, signature="unchecked")
        request = RequestFixture.request(self, [rec])
        request["binding"] = {"human": {"actor": self.actor, "signature": sshsig(self.private, request_message(request))}}
        rejected = self.admission.admit(request, self.baseline)
        self.assertEqual(rejected.decision, "REJECT")
        self.assertIn("SCHEMA_UNSUPPORTED", (*rejected.reasons, *dict(rejected.refused).get(rec["id"], ())), rejected)
        self.assertEqual(self.held().s.of_kind("LEGACY_RELEASE"), [])
        rid = self.approved(rec)
        held = self.held()
        fact = held.s.records[rid]
        self.assertEqual(fact.entry_kind, "LIFECYCLE")
        self.assertEqual(held.s.h.chain.entries[fact.position].lifecycle["provenance"]["approval"]["actor"], self.actor)
        self.assertEqual(held.s.h.modes(held.s.n), before.s.h.modes(before.s.n))
        self.assertEqual(held.acceptances("guide"), [])
        self.assertEqual(eligible_releases(held, "guide.intro", "guide", self.frame(held)),
                         ((rid, Source("guide", 0, "7.2.1")),))

    def test_existing_ruleset_refuses_even_with_opt_in_and_policy(self):
        self.activate(SYSTEM_RULESET)
        self.refuse("activated fixture ruleset")

    def test_exact_owner_and_verifying_approval(self):
        self.activate()
        self.refuse("designated owner", self.release(actor=self.actor_b), by=self.private_b)
        self.refuse("verifying approval", by=self.private_b)
        self.refuse("verifying approval", self.release(actor="human:unknown"))
        self.refuse("frame ADMITTED", self.release(frame={"transformation": "sha256:" + "1" * 64}))
        self.refuse("fully resolved ordinary", self.release(("ssds.manifest",)))
        self.refuse("fully resolved ordinary", self.release(("guide.does-not-exist",)))
        self.refuse("scope", self.release(("guide.intro", "guide.intro")))
        self.refuse("scope", self.release(()))

    def test_wrong_protocol_designation_does_not_authorize(self):
        self.activate(protocol="7.2")
        self.refuse("exact legacy protocol")

    def test_absent_designation_does_not_authorize(self):
        self.activate(protocol=None)
        self.refuse("exact legacy protocol")

    def test_scope_must_resolve_under_one_legacy_source(self):
        self.activate(modes={"*": {"mode": "UNGOVERNED"}, "guide": LEGACY, "code": LEGACY})
        self.refuse("one effective legacy source", self.release(("guide.intro", "code")))
        self.sign_and_submit(record("MODE_TRANSITION", target=None, actor=self.actor,
                                    fields={"subject": "guide", "mode": {"mode": "UNGOVERNED"}}))
        self.refuse("one effective legacy source")

    def test_duplicate_body_guard_and_a_fresh_signed_record(self):
        self.activate()
        rec = self.release()
        prior_signature = sshsig(self.private, self.admission.lifecycle_message(rec))
        first = self.approved(rec)
        self.refuse("verifying approval", rec, signature=prior_signature)
        self.refuse("already admitted", rec)
        second = self.approved(self.release(recorded_at="2020-01-01T00:00:00Z"))
        held = self.held()
        matches = eligible_releases(held, "guide.intro", "guide", self.frame(held))
        self.assertEqual([rid for rid, source in matches], [first, second])

    def test_stable_selector_ignores_byte_offsets_but_never_revives_after_absence(self):
        self.activate()
        rid = self.approved()
        shifted = "# Guide\n\nMore before.\n\n## Introduction\n\nEdited.\n\n## Usage\n\nRun it.\n"
        held = self.held()
        self.assertTrue(applicable(held, rid, "guide.intro", "guide", self.frame(held, content=shifted)))
        self.observe_content(guide=shifted)
        held = self.held()
        self.assertTrue(applicable(held, rid, "guide.intro", "guide", self.frame(held)))
        ambiguous = shifted + "\n## Introduction\n\nSecond one.\n"
        self.assertFalse(applicable(held, rid, "guide.intro", "guide", self.frame(held, content=ambiguous)))
        self.observe_content(guide=shifted.replace("## Introduction", "## Other"))
        self.refuse("fully resolved ordinary", self.release(recorded_at="2026-10-20T00:00:00Z"))
        self.observe_content(guide=shifted)
        held = self.held()
        self.assertFalse(applicable(held, rid, "guide.intro", "guide", self.frame(held)))
        fresh = self.approved(self.release(recorded_at="2026-10-20T00:00:00Z"))
        held = self.held()
        self.assertTrue(applicable(held, fresh, "guide.intro", "guide", self.frame(held)))

    def test_required_identity_and_entry_mode_bind_on_same_tree(self):
        self.activate()
        broader = self.approved(self.release(("guide",)))
        exact = self.approved()
        held = self.held()
        self.assertFalse(applicable(held, broader, "guide.intro", "guide", self.frame(held)))
        renamed = PROMOTED.replace('id = "guide.intro"', 'id = "guide.new"\nrenamed_from = ["guide.intro"]')
        self.assertFalse(applicable(held, exact, "guide.new", "guide", self.frame(held, renamed)))
        alias = PROMOTED.replace('id = "guide.intro"', 'id = "guide.new"')
        self.assertFalse(applicable(held, exact, "guide.new", "guide", self.frame(held, alias)))
        different_term = PROMOTED.replace('heading = ["Introduction"]', 'heading = ["Guide", "Introduction"]')
        self.assertFalse(applicable(held, exact, "guide.intro", "guide", self.frame(held, different_term)))
        self.observe_content(executable=True)
        held = self.held()
        self.assertFalse(applicable(held, exact, "guide.intro", "guide", self.frame(held)))
        self.observe_content()
        held = self.held()
        self.assertFalse(applicable(held, exact, "guide.intro", "guide", self.frame(held)))

    def test_loss_withholds_the_retained_release_without_continuity(self):
        self.activate()
        rid = self.approved()
        held = self.held()
        self.assertTrue(applicable(held, rid, "guide.intro", "guide", self.frame(held)))
        retained = self.chain().entries[-1]
        self.approved(self.release(recorded_at="2026-10-20T00:00:00Z"))
        ledger = self.home.ledger_repository("demo")
        git(ledger, "update-ref", ledger_ref("demo"), retained.commit)
        recovered = self.admission.qualification(self.chain())
        self.assertEqual(recovered.state, "ROLLBACK")
        loss = record("LEDGER_LOSS", target=None, actor=self.actor, fields=self.admission.prepare_loss())
        self.admission.admit_lifecycle(loss, sshsig(self.private, self.admission.lifecycle_message(loss)), None)

        held = self.held()
        self.assertIn(rid, held.s.records)
        self.assertFalse(held.s.cont(rid))
        self.assertFalse(applicable(held, rid, "guide.intro", "guide", self.frame(held)))
        fresh = self.approved(self.release(recorded_at="2026-10-20T00:00:01Z"))
        held = self.held()
        self.assertTrue(applicable(held, fresh, "guide.intro", "guide", self.frame(held)))

    def test_protocol_change_breaks_source_tenure_even_after_return(self):
        self.activate()
        rid = self.approved()
        for protocol in ("7.1.0", "7.2.1"):
            self.sign_and_submit(record("MODE_TRANSITION", target=None, actor=self.actor,
                                        fields={"subject": "guide", "mode": {"mode": "LEGACY", "protocol": protocol}}))
        held = self.held()
        self.assertEqual(held.s.h.mode(held.s.n, "guide"), LEGACY)
        self.assertGreater(held.s.tenure("guide"), 0)
        self.assertFalse(applicable(held, rid, "guide.intro", "guide", self.frame(held)))

    def test_compromise_boundary_and_earliest_declaration(self):
        self.activate()
        rid = self.approved()
        release_position = self.held().s.position_of(rid)
        for offset, applies, earliest in ((1, True, 1), (2, True, 1), (0, False, 0), (-1, False, -1)):
            self.sign_and_submit(record(
                "KEY_LIFECYCLE", target=None, actor=self.actor_b,
                fields={"key": {"role": "HUMAN", "id": self.actor, "public_key": self.public},
                        "action": "COMPROMISED", "from_position": release_position + offset},
            ), by=self.private_b)
            held = self.held()
            roots = trust_roots(held.s.h.chain.entries)
            self.assertEqual(roots.compromised_humans[self.actor], release_position + earliest)
            self.assertEqual(applicable(held, rid, "guide.intro", "guide", self.frame(held)), applies)
            self.assertIn(rid, held.s.records)

    def test_retirement_preserves_the_historical_approval(self):
        self.activate()
        rid = self.approved()
        self.sign_and_submit(record(
            "KEY_LIFECYCLE", target=None, actor=self.actor_b,
            fields={"key": {"role": "HUMAN", "id": self.actor, "public_key": self.public}, "action": "RETIRE"},
        ), by=self.private_b)
        held = self.held()
        self.assertTrue(applicable(held, rid, "guide.intro", "guide", self.frame(held)))
        self.refuse("verifying approval")

    def test_rotation_preserves_the_historical_approval(self):
        self.activate()
        rid = self.approved()
        _, public = human_key(self.root, "next")
        self.sign_and_submit(record(
            "KEY_LIFECYCLE", target=None, actor=self.actor_b,
            fields={"key": {"role": "HUMAN", "id": human_key_id(public), "public_key": public,
                            "retires": self.actor}, "action": "ROTATE"},
        ), by=self.private_b)
        held = self.held()
        self.assertTrue(applicable(held, rid, "guide.intro", "guide", self.frame(held)))
        self.refuse("verifying approval")

    def test_prefix_membership_change_breaks_release_even_after_return(self):
        declaration = MANIFEST.replace(
            'scope = [{ file = "guide.md", heading = ["Introduction"] }]',
            'scope = [{ prefix = "guide/" }]',
        ).replace('scope = [{ path = "guide.md" }]', 'scope = [{ prefix = "guide/" }]')
        (self.product / ".ssds" / "manifest.toml").write_text(declaration)
        (self.product / "guide").mkdir()
        (self.product / "guide" / "intro.md").write_text("intro\n")
        self.activate()
        promoted = declaration.replace('id = "guide.intro"\nsubject = false',
                                       'id = "guide.intro"\nkind = "D3"\nsubject = true')
        rid = self.approved()
        held = self.held()
        self.assertTrue(applicable(held, rid, "guide.intro", "guide", self.frame(held, promoted)))
        self.observe_content(more={"guide/new.md": "added\n"})
        held = self.held()
        self.assertFalse(applicable(held, rid, "guide.intro", "guide", self.frame(held, promoted)))
        (self.product / "guide" / "new.md").unlink()
        self.observe_content()
        held = self.held()
        self.assertFalse(applicable(held, rid, "guide.intro", "guide", self.frame(held, promoted)))


class LegacyOwnersPolicy(unittest.TestCase):
    def test_closed_table(self):
        self.assertEqual(Policy.parse(b"schema = 1\n").legacy_owners, {})
        for invalid in ('7.2.1 = "human:alpha"', '"not valid" = "human:alpha"', '"7.2.1" = "agent:alpha"',
                        '"7.2.1" = ["human:alpha"]', '"7.2.1" = ""', '"7.2.1" = "human:"'):
            with self.subTest(invalid=invalid), self.assertRaisesRegex(ValueError, "legacy_owners"):
                Policy.parse(f"schema = 1\n[legacy_owners]\n{invalid}\n".encode())
        self.assertEqual(Policy.parse(b'schema = 1\n[legacy_owners]\n"7.2.1" = "human:alpha"\n').legacy_owners,
                         {"7.2.1": "human:alpha"})
