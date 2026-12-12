"""A21's signed scratch composition (REREVIEW/A20/A21 detailing §7.1, §7.4): a fixture ledger on ``ssds-rules/4``
with schema 2 activated by the real ``SCHEMA_MIGRATION`` lifecycle path, or on another system and schema as a
contrast. Genesis declares only deployed modes where a real path reaches the class's modes (``NATIVE`` on ``/4`` by
cutover; see ``Ledger``); every later record is signed and goes through the real Admission; values are read from the
real derivation, status, blocked and brief owners. No support, mode, tenure or workflow fact is seeded.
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
from .test_gate_lift_l8i_integration import item_declaration

UNGOVERNED = {"mode": "UNGOVERNED"}
LEGACY = {"mode": "LEGACY", "protocol": "7.2.1"}


def native(system=CUTOVER_RULESET):
    return {"mode": "NATIVE", "ruleset": system}


def path_unit(uid, kind="D4", path=None, extra=""):
    return f'\n[[unit]]\nid = "{uid}"\nkind = "{kind}"\nscope = [{{ path = "{path or uid + ".md"}" }}]\n{extra}'


#: The cutover carriers' plan (``plan.work``, UNGOVERNED at genesis): one item per kind class, each naming its subjects.
PLAN_UNITS = """
[[unit]]
id = "plan.work"
kind = "PLAN"
role = "composite"
scope = [{ file = "plans/work.md" }]

[[unit]]
id = "plan.work.objective"
part_of = "plan.work"
subject = false
scope = [{ file = "plans/work.md", heading = ["Objective"] }]
"""
#: Classes of modules this repair does not edit (``test_a21_attribution``, the parallel A-8 builder's) that keep the
#: genesis-declared ``NATIVE`` start: (module, class) -> the reason, as ``Ledger.GENESIS_NATIVE`` states it.
GENESIS_NATIVE_ELSEWHERE = {
    ("test_a21_attribution", "Term3Provenance"):
        "term (3) on a NATIVE subject at the admitted head: a cutover's enactment acceptance acts and counts for the "
        "tenure, so (c) fails",
    ("test_a21_attribution", "LiveIndirect"):
        "its exact queries.stale pin on code presumes no other ACCEPTANCE of code; a cutover's enactment acceptance "
        "stays one, with its content entry failing once code moves",
}


class Ledger(RequestFixture):
    """``SYSTEM`` at genesis, schema 2 activated when ``SCHEMA2`` (only ``ssds-rules/4`` has A19 and A21).
    ``guide`` (D3) and ``code`` (D4) come from the genesis fixture; ``UNITS`` adds path units with their files.

    **How ``NATIVE`` is reached (N5; the Sol review's blocker 3, the RR-fix check's blocker 2).** On ``ssds-rules/4``
    a subject ``MODES`` declares ``NATIVE`` is declared ``UNGOVERNED`` at genesis, so the genesis declares only the
    deployed modes (``genesis.SHADOW_MODES``, unpatched), and is then cut over to ``NATIVE`` through the real path
    (``cutover``): an accepted plan item of the subject's kind (D3 ``AUTHOR``, D4 ``MIGRATE``), its task's result in
    a transformation frame, a counting status record, the signed ``MODE_TRANSITION`` admitted by lifecycle Admission,
    the frame acceptance, a review of the transformation and the integration through the publisher-backed
    Admission. Every subject so cut over is then moved by an absorbed foreign change, so its enactment acceptance
    names an earlier revision and is no member of ``ACC``. Two traces stay, by the accepted rules, and bound every
    cell built on this start: the enactment acceptance acts and counts for the tenure the cutover starts (so term
    (3)'s (c) fails for that subject), and ``queries.stale`` lists it with its failing content entry.

    **What keeps the genesis widening (claim-limited stops).** ``GENESIS_NATIVE`` (or ``GENESIS_NATIVE_ELSEWHERE``):
    a class whose premise is a ``NATIVE`` subject with no acting acceptance in its tenure at the admitted head, which
    no deployed /4 path reaches. A system other than ``/4``: no cutover exists there. A mode with no writer at all
    (``UNCLASSIFIED``). Such a class widens ``SHADOW_MODES`` for exactly the modes its genesis declares, during
    prepare and admit; before widening, the unpatched ``prepare_genesis`` is run on the same spec and must refuse it,
    naming each widened mode, so every such cell pins that its start is one the deployed genesis refuses. Its cells
    support claims about the real derivation, Admission and status owners downstream of that state, not about how
    the state is reached. ``MODE_TRANSITION`` and ``SCHEMA_MIGRATION`` are opt-in lifecycle kinds of the fixture's
    Admission composition (``Admission.lifecycle_kinds``), as the fixture ruleset opt-in is, for every ``/4`` cell."""

    SYSTEM = CUTOVER_RULESET
    SCHEMA2 = True
    UNITS = ""
    FILES: dict = {}
    MODES = {"guide": LEGACY, "code": native(), "*": UNGOVERNED}
    DOMAIN_POLICY = ""  # extra lines for every D-domain table
    DOMAIN_EXTRA: dict = {}  # domain -> extra lines; "HUMAN" stands for the fixture human's key id
    GENESIS_NATIVE = ""  # a reason: this class keeps genesis-declared NATIVE (see the class docstring)

    def genesis_native(self):
        cls = type(self)
        return cls.GENESIS_NATIVE or GENESIS_NATIVE_ELSEWHERE.get((cls.__module__.rsplit(".", 1)[-1], cls.__name__), "")

    def setUp(self):
        """``RequestFixture``'s genesis, with the fixture ruleset opt-in for ``SYSTEM``; then the cutovers."""
        from contextlib import nullcontext
        from ssds.admission.engine import Admission
        from ssds.admission.genesis import SHADOW_MODES, prepare_genesis
        from .test_admission_genesis import GenesisFixture

        self.cut_over = tuple(sorted(s for s, m in self.MODES.items() if s != "*" and m.get("mode") == "NATIVE")) \
            if self.SYSTEM == CUTOVER_RULESET and not self.genesis_native() else ()
        self.genesis_modes = {s: (UNGOVERNED if s in self.cut_over else m) for s, m in self.MODES.items()}
        units = self.UNITS
        if self.cut_over:
            units += PLAN_UNITS + "".join(item_declaration(name) for name in self.carrier_items())
            self.FILES = {**self.FILES, "plans/work.md": self.plan_text()}
        with mock.patch.object(test_admission_genesis, "MANIFEST", test_admission_genesis.MANIFEST + units):
            GenesisFixture.setUp(self)
        widened = tuple(sorted({m["mode"] for m in self.genesis_modes.values()} - set(SHADOW_MODES)))
        spec = self.spec()
        self.genesis_widened = widened
        if widened:
            refused = prepare_genesis(spec, self.home, self.trees)
            self.assertFalse(refused.valid)
            named = {p.split()[4].rstrip(";") for p in refused.problems if p.startswith("shadow genesis declares ")}
            self.assertEqual(named, set(widened), refused.problems)
        with mock.patch("ssds.admission.genesis.SHADOW_MODES", SHADOW_MODES + widened) if widened else nullcontext():
            prepared = prepare_genesis(spec, self.home, self.trees)
            self.assertTrue(prepared.valid, prepared.problems)
            admit_genesis(self.home, "demo", sshsig(self.private, prepared.message), fixture_ruleset=True)
        self.admission = Admission(self.home, "demo", self.trees, product=self.product)
        self.issuer = self.register_issue_key()
        if self.cut_over:
            self.cutover_all()
        if self.SCHEMA2:
            from .test_gate_source_schema2 import SchemaFixture
            from dataclasses import replace
            kinds = self.admission.lifecycle_kinds
            SchemaFixture.migrate(self)
            self.admission = replace(self.admission, lifecycle_kinds=kinds)
            patch = mock.patch.object(_fixtures, "RECORD_SCHEMA", 2)
            patch.start()
            self.addCleanup(patch.stop)

    # -- the cutovers (genesis UNGOVERNED -> NATIVE on /4, through the real owners) ---------------------------------

    def carrier_items(self):
        """One plan item per kind class among the subjects cut over: ``d3`` (AUTHOR, authority D3), ``d4`` (MIGRATE).
        Read from the manifest text, since the ledger does not exist yet."""
        import tomllib
        text = test_admission_genesis.MANIFEST + self.UNITS
        kinds = {u["id"]: u.get("kind") for u in tomllib.loads(text)["unit"]}
        self._cut_kinds = {s: kinds[s] for s in self.cut_over}
        unknown = {k for k in self._cut_kinds.values()} - {"D3", "D4"}
        self.assertFalse(unknown, "the fixture cuts over D3 and D4 subjects only")
        return tuple(sorted({k.lower() for k in self._cut_kinds.values()}))

    def plan_text(self):
        from .test_lint import item_block
        sections = []
        for name in self.carrier_items():
            subjects = [s for s, k in self._cut_kinds.items() if k.lower() == name]
            scope = "[" + ", ".join(f'"{s}"' for s in subjects) + "]"
            block = item_block(kind="AUTHOR" if name == "d3" else "MIGRATE",
                               extra_item='authority = "D3"\n' if name == "d3" else "",
                               write_scope=scope, affected=scope, scientific="NOT_APPLIES", o1_verifier='"REVIEW"',
                               secondary="[]", dependencies="{}",
                               slots='["claims", "unverified_assumptions", "deviations", "o1_content"]',
                               objective_ref=f"#{name}").replace('item = "work"', f'item = "{name}"')
            sections.append(f"\n## {name.title()}\n\nCut the subjects over.\n\n### o1\n\nThe change is independently "
                            f"accepted.\n\n### o2\n\nThe change is reviewed.\n\n```ssds-item\n{block}```\n")
        return "# Work\n\n## Objective\n\nNative subjects.\n" + "".join(sections)

    def derive_full(self):
        from ssds.content import ancestry
        from ssds.content.git import commit_parents
        ledger = self.home.ledger_repository("demo")
        return derive(read_chain(ledger, "demo"), self.trees, ancestry=ancestry(ledger),
                      parents=commit_parents(self.product))

    def cutover_all(self):
        """Accept the plan, then one carrier per kind class cutting its subjects over; then move every subject cut
        over (one absorbed foreign change), and pin the end state: NATIVE, the enactment acceptance acting and no
        member of ACC."""
        from dataclasses import replace
        from .test_phase_g_7a_schema import fields as transition_fields
        before = self.admission
        self.admission = replace(self.admission, lifecycle_kinds=before.lifecycle_kinds | {"MODE_TRANSITION"})
        s = self.derive_full().s
        items = [f"plan.work.{name}" for name in self.carrier_items()]
        objective = {"unit": "plan.work.objective", "rev": s.view.rev("plan.work.objective")}
        bound = [{"unit": u, "rev": s.view.rev(u)} for u in items]
        plan = record("PLAN_ACCEPTANCE", target={"units": ["plan.work"]}, outcome="ACCEPTED", actor=self.human(),
                      basis=[{"mode": "content", "target": e, "class": "PLAN_CONTROL"} for e in [objective, *bound]],
                      fields={"objective": objective, "items": bound})
        self.cut_took(plan, record("NON_AUTHORSHIP_ATTESTATION", target={"record": plan["id"]}, outcome="NOT_AUTHOR",
                                   actor=self.human()))
        self.enactment_acceptances = {}
        for name, unit in zip(self.carrier_items(), items):
            subjects = sorted(x for x, k in self._cut_kinds.items() if k.lower() == name)
            self.carry(unit, subjects, transition_fields)
        self.admission = before
        self.move_cut_over()

    def cut_took(self, *records):
        req = RequestFixture.request(self, list(records), base_position=len(self.entries()) - 1)
        req["binding"] = {"human": {"actor": self.human(), "signature": sshsig(self.private, request_message(req))}}
        got = self.admission.admit(req, self.baseline)
        for rec in records:
            self.assertIn(rec["id"], got.admitted, got)
        return records[0]

    def carry(self, unit, subjects, transition_fields):
        from ssds.admission.engine import Admission
        from ssds.admission.publish import Publisher
        from ssds.content import ancestry
        from ssds.content.git import commit_parents
        from ssds.derivation.frames import frame_of, transformation_of
        from ssds.dispatcher.requests import integration_due, integration_request
        from ssds.ledger.read import transformation_id
        from ._fixtures import git, init_repo
        from .test_gate_lift_l3c import ITEM_SLOTS
        w = Workflow(self.derive_full())
        o = next(item.obligation for item in w.items.all if item.unit == unit)
        n = len(self.entries()) - 1
        task = self.issuer.issue(task_id=f"cutover-{n}-{o.kind}", obligation_id=o.id, role=o.holder,
                                 contract_revision=w.contract_revision(o),
                                 governs={"mode": "NATIVE", "ruleset": self.SYSTEM}, route="HARNESS",
                                 issued_at_position=n)
        # the carrier's candidate: the head's bytes unchanged (``_recutover_fixture.Recut.first``'s carrier)
        git(self.product, "checkout", "-q", "--detach", self.baseline)
        cand = commit(self.product, f"carrier {unit}")
        x = transformation_id(self.baseline, cand)
        governs = {"mode": "NATIVE", "ruleset": self.SYSTEM}
        result = record("TASK_RESULT", target={"task": task.envelope["task_id"], "candidate": cand,
                                               "base": self.baseline, "transformation": x},
                        outcome="COMPLETE", frame={"transformation": x},
                        fields={"slots": {**ITEM_SLOTS, "o1_content": {"none": "NONE_MADE"}}})
        result = RequestFixture.bind(self, with_id({**result, "governs": governs}), task)
        got = self.admission.admit(RequestFixture.signed(self, task, [result]), self.baseline)
        self.assertIn(result["id"], got.admitted, got)
        for subject in subjects:
            Ledger.proposal(self, "RECONSTRUCTED", subject)
        for subject in subjects:
            rec = record("MODE_TRANSITION", target=None, actor=self.human(), frame={"transformation": x},
                         fields=transition_fields(subject=subject, **{"from": UNGOVERNED,
                                                                      "to": native(self.SYSTEM)}))
            rec = with_id({**rec, "ruleset": dict(self.derive_full().s.h.ruleset(len(self.entries()) - 1))})
            self.admission.admit_lifecycle(rec, sshsig(self.private, self.admission.lifecycle_message(rec)),
                                           self.baseline)
        state = self.derive_full().s
        frame = frame_of(state, transformation_of(state, x))
        self.assertTrue(frame.exists, frame.structural.findings)
        for subject in subjects:
            triple = {"subject": subject, "scope_id": frame.view.scope_id(subject), "rev": frame.view.rev(subject)}
            j = record("ACCEPTANCE", target=triple, outcome="PASS", actor=self.human(),
                       basis=[content(subject, triple["rev"])], frame={"transformation": x})
            self.cut_took(*attested(j))
            self.enactment_acceptances[subject] = j["id"]
        basis = [content(unit, state.view.rev(unit))] + [content(u, frame.candidate_rev(u)) for u in sorted(frame.changed)]
        review = record("REVIEW", target={"transformation": x}, outcome="PASS", actor=self.human(),
                        frame={"transformation": x}, basis=basis)
        self.cut_took(*attested(review))
        ledger = self.home.ledger_repository("demo")
        governed = getattr(self, "governed", None) or init_repo(self.root / "governed")
        self.governed = governed
        ref = "refs/heads/integration"
        head = Admission.expected_head(self.entries())
        git(self.product, "update-ref", ref, head)
        composed = Admission(self.home, "demo", self.trees, ancestry=ancestry(ledger),
                             parents=commit_parents(self.product),
                             publisher=Publisher(self.product, ref, governed_product=governed, clock=lambda: 0.0))
        due = integration_due(Workflow(self.derive_full()), x)
        self.assertTrue(due.due, due)
        got = composed.admit(integration_request(task, cand, len(self.entries()) - 1, head))
        self.assertEqual((got.decision, got.reasons), ("ACCEPT", ()), got)
        admitted = self.entries()[-1].entry["admission"]["admitted_commit"]
        git(self.product, "checkout", "-q", "--detach", admitted)
        self.baseline = admitted
        d = self.derive_full()
        for subject in subjects:
            self.assertEqual(dict(d.s.h.mode(d.s.n, subject)), native(self.SYSTEM), subject)

    def move_cut_over(self):
        """One absorbed foreign change moving every subject cut over, so each enactment acceptance names an earlier
        revision: it acts and counts for the tenure, and is no member of ACC."""
        from ssds.derivation import Support
        before = self.derive_full().s
        for subject in self.cut_over:
            path = {"guide": "guide.md", "code": "src/tool.py"}.get(subject, f"{subject}.md")
            target = self.product / path
            target.write_text(target.read_text() + ("# " if path.endswith(".py") else "") + "after the cutover\n")
        self.baseline = commit(self.product, "a foreign change after the cutovers")
        self.admission.admit(self.human_request_empty(), self.baseline)
        d = Support(self.derive_full().s)
        for subject in self.cut_over:
            j = self.enactment_acceptances[subject]
            self.assertNotEqual(d.s.cur(subject), before.cur(subject), subject)
            self.assertEqual((d.s.mode(subject), d.s.acts(j), d.counts_for_tenure(j, subject), d.acceptances(subject)),
                             ("NATIVE", True, True, []), subject)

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
        overrides["modes"] = getattr(self, "genesis_modes", self.MODES)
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
