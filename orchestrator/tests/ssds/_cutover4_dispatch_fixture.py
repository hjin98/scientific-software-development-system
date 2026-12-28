"""cutover4_dispatch_fixture (7a-R6): signed fixture only, no publication.

The test-local policy allows precisely these scratch record kinds. The real
AdmissionHome, trust roots, reader, qualification and Dispatcher remain in use.
"""
from dataclasses import replace

from ssds.content import TreeView
from ssds.derivation import State, Support, Workflow
from ssds.derivation.frames import frame_state
from ssds.dispatcher import brief_for, issue
from ssds.dispatcher.journal import Journal
from ssds.dispatcher.schedule import issuable, ready
from ssds.interface.render import Renderer
from ssds.ledger.read import read_chain

from ._cutover_fixture import CutoverFixture
from ._fixtures import record
from .test_gate_lift_l3c import REF
from .test_gate_lift_l8i_integration import AUTHOR_SLOTS, NESTED
from .test_lint import item_block
from .test_phase_g_7a_schema import LEGACY


class Cutover4DispatchFixture(CutoverFixture):
    DOMAIN = "D2"
    GATES = ()
    FOLLOWUPS = ()
    MODES = {**CutoverFixture.MODES, "plan.work": LEGACY}

    def setUp(self):
        self.INITIAL = NESTED.replace('kind = "D3"', f'kind = "{self.DOMAIN}"')
        authority = self.DOMAIN in ("D1", "D2", "D3")
        slots = '["claims", "unverified_assumptions", "deviations", "o1_content"' + (
            ', "revision_assessments"' if self.DOMAIN in ("D1", "D2") else '') + ']'
        self.BLOCK = item_block(kind="AUTHOR" if authority else "MIGRATE",
                                extra_item=(f'authority = "{self.DOMAIN}"\n' if authority else '')
                                           + ('gates = ["ordinary"]\n' if self.GATES else ''),
                                write_scope='["s1"]', affected='["s1"]', scientific="NOT_APPLIES",
                                o1_verifier='"REVIEW"', secondary="[]", dependencies="{}", slots=slots)
        super().setUp()
        allowed = {"TASK_RESULT", "PLAN_ACCEPTANCE", "NON_AUTHORSHIP_ATTESTATION", "REVIEW", "ACCEPTANCE",
                   "LEGACY_ACCEPTANCE", "GATE_DECISION", "MODE_TRANSITION", "CHALLENGE", "ADJUDICATION"}
        self.admission = replace(self.admission, publisher=None,
                                 entry_policy=lambda req: None if all(r["kind"] in allowed for r in req.get("records", ()))
                                 else "scratch composition permits only its qualification records")

    def extra_policy(self):
        h = self.human()
        return (f'[domains.{self.DOMAIN}]\nacceptors = ["{h}"]\nhumans = ["{h}"]\n'
                f'cutover_holders = ["{h}"]\ngates = ["ordinary"]\ngate_holders = ["{h}"]\n')

    def issue_for(self, obligation, contract=None, route="HARNESS", *, ruleset=None):
        # The carrier keeps its issued legacy process; native tasks use dispatch().
        self.branches += 1
        w = self.w()
        rendered = Renderer(w, {}, lambda *_: None).brief(obligation)
        issued = self.issuer.issue(task_id=f"t-{self.branches}-{obligation.kind}", obligation_id=obligation.id,
                                   role=obligation.holder, contract_revision=contract or w.contract_revision(obligation),
                                   governs={k: v for k, v in rendered.governs.items() if k != "profile"}, route=route, issued_at_position=self.last().position,
                                   brief=rendered.text.encode())
        self.issued = [*getattr(self, "issued", []), issued]
        return issued

    def prepare_assessed(self, *, changed=False, assessment="exact"):
        files = {"pkg/a.py": "a = 2\n" if changed else "a = 1\n"}
        candidate = self.candidate(files)
        rev = TreeView(self.trees(candidate), self.state().view.structure).rev("s1")
        values = dict(AUTHOR_SLOTS)
        if self.DOMAIN in ("D1", "D2"):
            values["revision_assessments"] = ([{"subject": "s1", "rev": rev, "assessment": REF}]
                                                if assessment == "exact" else {"none": "NONE_MADE"})
        if assessment == "absent":
            values.pop("revision_assessments", None)
        elif assessment == "incomplete":
            values["revision_assessments"] = []
        if assessment in ("absent", "incomplete"):
            self.item = "plan.work.item"
            self.o = next(i.obligation for i in self.w().items.all if i.unit == self.item)
            self.task = self.issue_for(self.o)
            self.result, self.x = self.submission(self.task, files, slots=values)
            got = self.admit(self.signed(self.task, [self.result]))
            self.assertIn(self.result["id"], got.admitted, got)
            self.cand = self.result["target"]["candidate"]
            self.assertTrue(self.frame().exists)
        else:
            self.prepare_candidate("item", files, values)
        return rev

    def frame_workflow(self, history=None):
        s = self.state() if history is None else State(history)
        return Workflow(Support(frame_state(s.h, s.n, self.x, s)))

    def dispatch(self, kind="REVIEW_REVISION"):
        chain = read_chain(self.ledger, "demo")
        held = self.admission.qualification(chain)
        self.assertTrue(held.current)
        journal = Journal(self.home, "demo")
        tasks = ready(chain, self.trees, held, self.graph, self.admission.parents, frame=self.x)
        allowed, _ = issuable(tasks, journal.open_tasks())
        task = next(t for t in allowed if t.kind == kind)
        text = brief_for(chain, self.trees, held, task, "HARNESS", lambda *_: None,
                         self.graph, self.admission.parents, frame=self.x)
        w = self.frame_workflow()
        o = next(o for o in w.obligations if o.id == task.obligation_id)
        governs = Renderer(w, {}, lambda *_: None).governs(o)
        issued = issue(journal, self.issuer, task, held, governs=governs, route="HARNESS", brief=text, workflow=w)
        return task, issued, text

    def revising_result(self, issued):
        rev = self.frame().view.rev("s1")
        return self.bind(record("TASK_RESULT", target={"task": issued.envelope["task_id"]}, outcome="COMPLETE",
                                frame={"transformation": self.x}, fields={"slots": {
                                    "claims": [{"claim": REF}], "findings": {"none": "NONE_FOUND"},
                                    "revision_assessments": [{"subject": "s1", "rev": rev, "assessment": REF}]}}), issued)
