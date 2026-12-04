"""G10 boundary: an integrating task may claim only its own pending item, not a gate as well.

Pins the real refusal; it does not qualify a successful task-bound gate-discharge claim.
"""
from unittest import mock

from ssds.derivation import F, T, Workflow, integration_trial
from ssds.ledger.read import with_id
from . import test_gate_slice2b as b
from . import test_gate_lift_l8i_integration as carrier
from . import test_gate_slice2b_repair as repair
from ._fixtures import git
from .test_lint import item_block


@b.without_inherited
class BoundClaim(repair.AdmittedU):
    FOLLOWUPS = ('restore',)

    def setUp(self):
        original = carrier.author_block

        def block(name, **kwargs):
            if name != 'restore':
                return original(name, **kwargs)
            return item_block(kind='DOCUMENT', write_scope='["records"]', affected='["records"]',
                              scientific='NOT_APPLIES', o1_verifier='"REVIEW"', secondary='[]', dependencies='{}',
                              slots='["claims", "unverified_assumptions", "deviations", "o1_content"]',
                              objective_ref='#restore').replace('item = "work"', 'item = "restore"')

        with mock.patch.object(carrier, 'author_block', block):
            super().setUp()
        self.relied = self.w().s.cur('records')
        self.original_records = (self.product / 'records.md').read_text()

    def unsigned(self, *args, **kwargs):
        rec = super().unsigned(*args, **kwargs)
        return with_id({**rec, 'basis': [*rec['basis'], {'mode': 'content', 'target': {
            'unit': 'records', 'rev': self.relied}, 'class': 'EXACT'}]})

    def test_g10_task_bound_integration_cannot_claim_gate(self):
        # Builds the real independent witness and HUMAN U decision; every claim there resolves in ADMITTED.
        super().test_g10_u_claim_and_duplicate_at_admitted_head()
        gate = self.w().required_gate(self.gate_target())
        self.move_head('records.md', '# Records\nChanged external support.\n')
        self.assertEqual(self.gate(), (F, 'OPEN'))
        git(self.product, 'checkout', '-q', '--detach', self.head())
        self.prepare_candidate('restore', {'records.md': self.original_records})
        self.review()
        trial = Workflow(integration_trial(self.w().d, self.frame()))
        self.assertEqual(trial.d.gterm('s1', 'ordinary', trial._value), T,
                         [(r, trial.d.base(r), trial.d.current(r), trial.s.record(r)['basis'])
                          for r in trial.d.eligible_gate_decisions('s1', 'ordinary')])
        self.assertTrue(self.due().due, self.due())
        request = self.integrating_request()
        request['claims'] = [*request['claims'], gate.id]
        request['binding'] = self.task.binding(request)
        self.assertIn('envelope', request['binding'])
        self.assertIn(gate.id, {o.id for o in self.w().obligations})
        got = self.composed().admit(request)
        # §11.5(3), pending_codes: every integration claim must own this pending enactment. GATE is no item.
        self.assertEqual((got.decision, got.reasons, got.refused),
                         ('REJECT', ('OBLIGATION_PREDICATE_UNMET',), ()), got)
        self.assertEqual(self.gate(), (F, 'OPEN'))
        accepted = self.composed().admit(self.integrating_request())
        self.assertEqual((accepted.decision, accepted.reasons), ('ACCEPT', ()), accepted)
        self.assertEqual(self.gate(), (T, 'DISCHARGED'))
        duplicate = {**request, 'base_position': self.last().position, 'base_commit': self.head()}
        duplicate['binding'] = self.task.binding(duplicate)
        refused = self.composed().admit(duplicate)
        self.assertEqual(refused.decision, 'REJECT', refused)
        self.assertIn('REF_OBLIGATION', refused.reasons)
        self.assertEqual(self.gate(), (T, 'DISCHARGED'))
