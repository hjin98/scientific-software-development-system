"""Test-local signed /4 composition. No production opt-in and no publisher on lifecycle Admission."""

from dataclasses import replace
from copy import deepcopy

from ssds.admission.request import EntryInvalid
from ssds.ledger.read import CUTOVER_RULESET, human_key_id, with_id
from . import test_gate_lift_l8i_integration as source
from ._fixtures import human_key, record, sshsig
from .test_phase_g_7a_schema import LEGACY, NATIVE, fields


class CutoverFixture(source.SignedCarrier):
    SYSTEM = CUTOVER_RULESET
    MODES = {"*": source.UNGOVERNED, "plan.work": NATIVE, "s1": LEGACY}
    FOLLOWUPS = ("concurrent",)

    def spec(self, **overrides):
        if not hasattr(self, "private_b"):
            self.private_b, self.public_b = human_key(self.root, "other-holder")
        return super().spec(**{"human_keys": (self.public, self.public_b), **overrides})

    def extra_policy(self):
        return f'[domains.D3]\nacceptors = ["{self.human()}"]\ncutover_holders = ["{self.human()}"]\n'

    def setUp(self):
        super().setUp()
        self.admission = replace(self.admission, lifecycle_kinds=frozenset({"MODE_TRANSITION"}))

    def cutover_record(self, *, subject="s1", declaration=None, actor=None, **delta):
        r = record("MODE_TRANSITION", target=None, actor=actor or self.human(),
                   frame=declaration if declaration is not None else {"transformation": self.x},
                   fields=fields(subject=subject, **delta))
        return with_id({**r, "ruleset": dict(self.derive().s.h.ruleset(self.last().position))})

    def cutover(self, rec=None, *, private=None):
        rec = rec or self.cutover_record()
        sig = sshsig(private or self.private, self.admission.lifecycle_message(rec))
        return self.admission.admit_lifecycle(rec, sig, self.head())

    def prepare(self, item="item", files=None):
        return self.prepare_candidate(item, files or {"pkg/a.py": "a = 1\n"})[0]

    def assert_refused(self, code, rec, *, private=None):
        before = len(self.entries())
        mode, tenure = self.state().mode_spec("s1"), self.state().tenure("s1")
        with self.assertRaisesRegex(EntryInvalid, code):
            self.cutover(rec, private=private)
        self.assertEqual(len(self.entries()), before)
        self.assertEqual((self.state().mode_spec("s1"), self.state().tenure("s1")), (mode, tenure))

    def saved_carrier(self):
        return self.item, self.o, self.task, self.result, self.x, self.cand

    def restore_carrier(self, saved):
        self.item, self.o, self.task, self.result, self.x, self.cand = saved
