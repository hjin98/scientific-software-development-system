"""7b-iii slice 2 test-local signed /4 composition for unit rollback; never a production factory.

Four D3 subjects with one movable composite root p (part u): s1 > p by default. ``layout(home)`` renders the exact
manifest unit block with p under ``home``; a move rewrites one layout into another, so geometry stays exact.
"""
from ssds.ledger.read import with_id
from ._fixtures import record
from ._rollback_fixture import BASELINE, OTHER, UNGOVERNED, Rollback
from .test_gate_lift_l8i_integration import author_block
from .test_phase_g_7a_schema import LEGACY, NATIVE

FILES = {"s1": None, "s2": "theory.md", "s3": "other.txt", "s4": "fourth.txt"}


def layout(home, kind="D3", q=None):
    """The unit block with p (and u) under ``home`` and, when ``q`` names a home, a second leaf root q (q.txt)
    there; s1 owns pkg/ when it is p's home, else only pkg/a.py."""
    out = []
    for s in ("s1", "s2", "s3", "s4"):
        spans = ['{ prefix = "pkg/" }' if home == "s1" else '{ file = "pkg/a.py" }'] if s == "s1" else \
            [f'{{ file = "{FILES[s]}" }}'] + (['{ prefix = "pkg/sub/" }'] if home == s else [])
        if q == s:
            spans.append('{ file = "q.txt" }')
        out.append(f'\n[[unit]]\nid = "{s}"\nkind = "{kind}"\nrole = "composite"\nscope = [{", ".join(spans)}]\n')
    out.append(f'\n[[unit]]\nid = "p"\npart_of = "{home}"\nrole = "composite"\nsubject = false\n'
               'scope = [{ prefix = "pkg/sub/" }]\n')
    out.append('\n[[unit]]\nid = "u"\npart_of = "p"\nsubject = false\nscope = [{ file = "pkg/sub/u.py" }]\n')
    if q is not None:
        out.append(f'\n[[unit]]\nid = "q"\npart_of = "{q}"\nsubject = false\nscope = [{{ file = "q.txt" }}]\n')
    return "".join(out)


class Units(Rollback):
    """Signed unit-rollback composition: s1 (SOURCE), s2 (LEGACY, cut over when needed), s3 (NATIVE at genesis),
    s4 (TARGET, the LEGACY destination); p starts under HOME."""

    HOME = "s1"
    Q = None  # the home of a second root q, when the composition has one
    SOURCE = LEGACY
    S2 = LEGACY
    TARGET = LEGACY
    KIND = "D3"
    FOLLOWUPS = ("concurrent", "cut", "demote", "restore")
    AUTHOR_SCOPE = '["ssds.manifest","s1","s2","s3","s4","design","p"]'

    def setUp(self):
        self.INITIAL = layout(self.HOME, self.KIND, self.Q)
        self.EXTRA_FILES = {"pkg/a.py": "a = 1\n", "pkg/sub/u.py": "u = 1\n", "theory.md": "t\n",
                            "other.txt": "third subject\n", "fourth.txt": "fourth subject\n", "q.txt": "q\n"}
        self.MODES = {**Rollback.MODES, "s1": self.SOURCE, "s2": self.S2, "s3": NATIVE, "s4": self.TARGET}
        self.BLOCK = self.block()
        self.p_home, self.q = self.HOME, self.Q
        super().setUp()

    def block(self):
        return author_block("work", scope=self.AUTHOR_SCOPE)

    def manifest(self):
        return (self.product / ".ssds/manifest.toml").read_text()

    def move(self, item, destination, files=None, *, q=None):
        """Prepare the carrier on ``item`` that moves p (with u) from its current home to ``destination`` (and q to
        ``q`` when given)."""
        text = self.manifest()
        current = layout(self.p_home, self.KIND, self.q)
        self.assertIn(current, text)
        moved = text.replace(current, layout(destination, self.KIND, q or self.q))
        frame, _ = self.prepare_candidate(item, {".ssds/manifest.toml": moved, **(files or {})})
        self.pending_p_home, self.pending_q = destination, q or self.q
        return frame

    def integrate(self, **kwargs):
        k = self.publish_change(**kwargs)
        self.p_home, self.q = self.pending_p_home, self.pending_q
        return k

    def unit_rollback_record(self, *, unit="p", declaration=None, actor=None, source=None, target=None,
                             recorded_at=None, **delta):
        target = target or self.TARGET
        fields = {"unit": unit, "from": dict(source or NATIVE), "to": dict(target), **delta}
        if "protocol" in target and "baseline" not in delta:
            fields["baseline"] = {**BASELINE, "protocol": target["protocol"]}
        elif "baseline" not in delta:
            fields["baseline"] = dict(BASELINE)
        r = record("MODE_TRANSITION", target=None, actor=actor or self.human(),
                   frame=declaration if declaration is not None else {"transformation": self.x}, fields=fields)
        r = {**r, "ruleset": dict(self.state().h.ruleset(self.last().position))}
        if recorded_at is not None:
            r["recorded_at"] = recorded_at
        return with_id(r)

    def unit_cutover_record(self, source):
        fields = {"unit": "p", "from": dict(source), "to": NATIVE, "quiescence": []}
        r = record("MODE_TRANSITION", target=None, actor=self.human(), frame={"transformation": self.x}, fields=fields)
        return with_id({**r, "ruleset": dict(self.state().h.ruleset(self.last().position))})

    def s2_native(self):
        """s2's own whole-subject cutover from its genesis mode (7b-i)."""
        self.prepare_candidate("cut", {"theory.md": "t\n"})
        self.cutover(self.cutover_record(subject="s2", **{"from": self.S2}))
        self.proposal(subject="s2")
        self.acceptance("s2", frame=self.frame())
        self.review()
        return self.publish_change()

    def unit_in(self, destination="s2"):
        """7b-ii's native unit entry of p from its current (non-native) home into ``destination``."""
        source = self.state().mode_spec(self.p_home)
        self.proposal(subject=self.p_home)
        self.move("item", destination)
        self.cutover(self.unit_cutover_record(source))
        self.acceptance(destination, frame=self.frame())
        if source["mode"] == "LEGACY":
            self.release("p")
        self.review()
        return self.integrate()

    def native_move(self, item, destination):
        """An ordinary native-to-native move (Manual §19.1: no transition), both changed scopes accepted."""
        source = self.p_home
        self.move(item, destination)
        self.acceptance(source, frame=self.frame())
        self.acceptance(destination, frame=self.frame())
        self.review()
        return self.integrate()

    def exit_carrier(self, item="concurrent", destination="s4"):
        """Prepare the carrier moving p out of its NATIVE home into the LEGACY ``destination``. No rollback item kind,
        no cutover item or prospective acceptance for T; only what ordinary Admission requires of the carrier."""
        return self.move(item, destination)


def gated(domain):
    """A D1/D2 composition whose ordinary route needs a passing GATE_DECISION (policy and item gate "ordinary").
    The historical schema-1 composition refuses at the producer. The slice-3
    schema-2 adapter reaches native U; other retained carrier subjects still owe
    their item gates (accepted slice-2 detailing §8)."""
    from ._cutover4_dispatch_fixture import Cutover4DispatchFixture
    from .test_gate_lift_l3c import REF
    from .test_gate_lift_l8i_integration import AUTHOR_SLOTS

    class Gated(Units):
        KIND = domain
        HOME = "s3"
        frame_workflow = Cutover4DispatchFixture.frame_workflow

        def block(self):
            return super().block().replace('authority = "D3"', f'authority = "{domain}"').replace(
                '"o1_content"]', '"o1_content", "revision_assessments"]').replace(
                'kind = "AUTHOR"', 'kind = "AUTHOR"\ngates=["ordinary"]')

        def extra_policy(self):
            text = super().extra_policy().replace("[domains.D3]", f"[domains.{domain}]")
            return text.replace("\n\n[legacy_owners]",
                                f'\ngates=["ordinary"]\ngate_holders=["{self.human()}"]\n\n[legacy_owners]')

        def exit_carrier(self, item="item", destination="s4", *, accept=True):
            text = self.manifest()
            moved = text.replace(layout(self.p_home, self.KIND, self.q), layout(destination, self.KIND, self.q))
            files = {".ssds/manifest.toml": moved}
            candidate = self.candidate(files)
            from ssds.ledger.read import transformation_id
            from ssds.derivation.frames import Frame, Transformation
            s = self.state()
            x = Transformation(transformation_id(self.head(), candidate), self.head(), candidate)
            rev = Frame(s.h, s.n, x, "prospective-inspection").view.rev(self.p_home)
            slots = {**AUTHOR_SLOTS, "revision_assessments": [{"subject": self.p_home, "rev": rev, "assessment": REF}]}
            source = self.p_home
            self.prepare_candidate(item, files, slots)
            self.pending_p_home, self.pending_q = destination, self.q
            from ._scenario import on_record
            # the ordinary ACCEPT the residual D1/D2 S's gate follows, standing on the revision assessment (§10.2)
            if accept:
                self.residual = self.acceptance(source, frame=self.frame(), basis=[on_record(self.result["id"], mode="standing")])
            return self.frame()

    return Gated
