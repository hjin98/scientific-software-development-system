"""Signed native unit-entry fixture, real Admission/Dispatcher/Git publisher."""
from contextlib import contextmanager
from ssds.ledger.read import with_id
from ._cutover4_integration_fixture import Cutover4IntegrationFixture
from .test_gate_lift_l8k_unit_transition import INITIAL, MOVED
from .test_gate_lift_l8i_integration import author_block
from .test_phase_g_7a_schema import NATIVE
from ._fixtures import record


class NativeUnit(Cutover4IntegrationFixture):
    INITIAL = INITIAL
    MOVED = MOVED
    MODES = {**Cutover4IntegrationFixture.MODES, 's2': NATIVE}
    AUTHOR_SCOPE = '["ssds.manifest","s1","s2","design","p"]'
    BLOCK = author_block('work', scope=AUTHOR_SCOPE)
    FOLLOWUPS = ('concurrent', 'cut')

    def prepare(self, item='item', files=None):
        manifest = (self.product / '.ssds/manifest.toml').read_text()
        return self.prepare_candidate(item, {'.ssds/manifest.toml': manifest.replace(self.INITIAL, self.MOVED),
                                             **(files or {})})[0]

    def cutover_record(self, *, unit='p', declaration=None, actor=None, basis=(), **delta):
        fields = {'unit': unit, 'from': dict(self.MODES['s1']), 'to': NATIVE, 'quiescence': [], **delta}
        return with_id({**record('MODE_TRANSITION', target=None, actor=actor or self.human(), basis=list(basis),
                                frame=declaration if declaration is not None else {'transformation': self.x},
                                fields=fields), 'ruleset': dict(self.state().h.ruleset(self.last().position))})

    def query(self):
        from ssds.derivation.unit_cutover import conditions
        from ssds.admission.engine import integration_frame
        head=self.derive()
        return conditions(head, integration_frame(self.cand, head))

    def qualify(self):
        self.proposal(); self.prepare(); self.cutover()
        self.acceptance('s2', frame=self.frame())
        if self.MODES['s1']['mode'] == 'LEGACY':
            self.release('p')
        self.assertEqual(self.one().conditions, (True,) * 6)


@contextmanager
def fixture(cls=NativeUnit):
    f = cls('runTest')
    try:
        f.setUp()
        yield f
    finally:
        f.doCleanups()
