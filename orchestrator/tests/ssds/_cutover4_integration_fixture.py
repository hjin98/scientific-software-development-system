"""7b-i test-local signed product/publisher composition; never a production factory."""
from contextlib import contextmanager
from .test_phase_g_7bi_conditions import Premises
from .test_gate_lift_l8i_integration import author_block
from .test_phase_g_7a_schema import LEGACY
from ._cutover4_dispatch_fixture import Cutover4DispatchFixture
from .test_lint import item_block


class Cutover4IntegrationFixture(Premises):
    """Rebuilt 7a producer, using the real publisher/retention/ancestry/parent adapters."""


class TwoSubjects(Cutover4IntegrationFixture):
    INITIAL = Premises.INITIAL + '''
    [[unit]]
    id = "s2"
    kind = "D3"
    scope = [{ file = "other.txt" }]
'''
    EXTRA_FILES = {**Premises.EXTRA_FILES, 'other.txt': 'second subject\n'}
    MODES = {**Premises.MODES, 's2': LEGACY}
    AUTHOR_SCOPE = '["ssds.manifest","s1","s2","design","p"]'
    BLOCK = author_block('work', scope=AUTHOR_SCOPE)


class PlanCutover(Cutover4IntegrationFixture):
    """SC-7BI-S23-PLAN-WRITE-1 diagnostic; never an authorized PLAN writer."""
    FOLLOWUPS = ()
    MODES = {**Premises.MODES, 'plan.work': LEGACY}
    BLOCK = item_block(kind='MIGRATE', write_scope='[]', affected='["plan.work"]', scientific='NOT_APPLIES',
                       o1_verifier='"REVIEW"', secondary='[]', dependencies='{}',
                       slots='["claims","unverified_assumptions","deviations","o1_content"]')
    issue_for = Cutover4DispatchFixture.issue_for

    def extra_policy(self):
        h = self.human()
        return super().extra_policy() + (f'\n[domains.plan]\nacceptors=["{h}"]\ncutover_holders=["{h}"]\n'
                                        'reconstruction_minimum="OPAQUE"\n')


class D4Cutover(Cutover4IntegrationFixture):
    """Ordinary MIGRATE contract retains §13.3 secondary-check floors."""
    FOLLOWUPS = ()
    INITIAL = Premises.INITIAL.replace('kind = "D3"', 'kind = "D4"')
    BLOCK = item_block(kind='MIGRATE', write_scope='["s1"]', affected='["s1"]',
                       scientific='NOT_APPLIES', o1_verifier='"REVIEW"', dependencies='{}',
                       slots='["claims","unverified_assumptions","deviations","o1_content"]')

    def extra_policy(self):
        return super().extra_policy().replace('[domains.D3]', '[domains.D4]')


@contextmanager
def integration_fixture(cls=Cutover4IntegrationFixture):
    f = cls('runTest')
    try:
        f.setUp()
        yield f
    finally:
        f.doCleanups()
