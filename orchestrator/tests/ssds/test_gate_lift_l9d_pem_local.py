"""Gate-lift L9d, slice 5: PEM on a scratch genesis whose memory root is local (L9d-R6's harness L; L9d-R13; L9d-R15).

Harness L is ``test_gate_lift_l8i_integration.SignedCarrier`` with ``MEMORY``: a signed ``ssds-rules/2`` fixture genesis
prepared now, so the reader is pinned (``SYSTEM_ANALYZERS`` hashed into ``ruleset.analyzers``, ``pem.pinned``), which
declares this repository (genesis ``repositories``, l8i:74-77), so l2a's ``REPO`` root is local and owner routes can
resolve against the ledger's admitted heads. Every step a case owns runs through a production entrypoint (L9d-R1):
- ``Admission.admit`` and ``admit_lifecycle`` over the scratch ledger, composed as the production composition root
  composes it, with the ledger repository's commit graph (``cli.HomeAccess.ancestry``; R15: without it every route
  of this project reads unresolved, so a stale-binding decision is not even derived there, and a human's answer to it
  is ``OBLIGATION_NOT_DERIVED``) and the product's parent reader; ``Admission.absorb`` for a foreign push;
- the real ``Publisher`` (``Lifted.composed``) for an integration;
- the Dispatcher's ``brief_for`` and ``issue`` (R99's composition: the same graph), then ``Session.open_task``
  reproducing the brief (L9d-R6's "The Dispatcher and the interface");
- the interface's ``Session``: ``ask("memory", ...)``, ``status``, ``open``;
- derivation read from the ledger the run wrote (``derive(read_chain(...))``, ``Workflow``).

Cases (A10 §7,
``qualification/ssds80/MANUAL-AMENDMENT-A10-PROPOSAL-SSDS-8.0-PROJECT-ENGINEERING-MEMORY.md:255-280``, and the settled
models of ``qualification/ssds80/models/cases_gl_pem.py``, each named in its test): #6, #7, #8 (both roots, by git blob
id), #10, #11, #15, #19, #20, #22, #23, register row A10-R2 (``:314-321``), and L9d-R13's route classes
(T6), asserted as the baseline's fail-closed values conditional on the stakeholder's question Q2. Expected values come
from those texts and from Manual §16.11 (``orchestrator/docs/ssds-8.0-architecture.md``), never from the code under
test.

Builders (L9d-R15, N8): each scenario is a ``build_*`` method of ``LocalMemoryScenarios`` (a mixin with no ``test_``
methods) that writes the whole ledger its test checks and returns the fixture with that ledger written. A test calls its
builder with a checkpoint callback ``at(point, **values)``, which the builder calls at each named point, so every
expected value stays in the test while the builder alone writes the ledger; slice 7 calls the same builders without a
callback and replays exactly the tested ledgers. ``BUILDERS`` lists them, as slice 4's module does. Read-outs a
checkpoint makes may issue a Dispatcher task (``issued_brief``), which writes the Dispatcher's journal, never the
ledger. No real ledger, SSDS home or governed product repository is touched (F1).
"""

from __future__ import annotations

import hashlib
import json
import sys
import unittest
from dataclasses import replace
from pathlib import Path
from unittest import mock

from ssds.cli import HomeAccess
from ssds.content.git import commit_parents
from ssds.derivation.pem import Bindings
from ssds.dispatcher import Task, brief_for, issue, task_id
from ssds.dispatcher.journal import Journal
from ssds.interface.operations import Session
from ssds.ledger.read import ledger_ref, read_chain, with_id

from . import test_gate_lift_l3d as l3d
from . import test_gate_lift_l8i_integration as l8i
from . import test_lint
from ._fixtures import commit, git, record, sshsig
from ._scenario import Scenario, attested
from .test_gate_lift_l2a import REPO, ROOT_PATH, URL, based, family, memory, notice
from .test_gate_lift_l2c import tagged
from .test_gate_lift_l2d import bound
from .test_gate_lift_l2e import CLOSEOUT, activation
from .test_gate_lift_l3c import ITEM_SLOTS

NATIVE, UNGOVERNED = l8i.NATIVE, l8i.UNGOVERNED
DATA = Path(__file__).parent / "data"
MAIN_ROOT = DATA / "pem-main-PROJECT-ENGINEERING-MEMORY.md"  # main's root, git blob e389eea6 (l2a:144-152)
BRANCH_ROOT = DATA / "pem-branch-1561797-PROJECT-ENGINEERING-MEMORY.md"  # 5bd71a21's root, git blob 1561797
#: S-10 item 3's scheme-less second spelling of this repository, and the URL spelling (l2a's ``URL``)
HOST = URL.removeprefix("https://")
#: the owner ``design``'s content at genesis (test_lint's ``design.md``), its revision computed before the genesis so
#: an item can declare it ``GOVERNING`` (``governing = ["<unit>@<rev>"]``, content/plan.py:480); setUp asserts it
DESIGN_REV = Scenario(test_lint.MANIFEST, {**test_lint.FILES, "other/a.md": "a\n"}).rev("design")
DESIGN_A = test_lint.FILES["design.md"]
DESIGN = "# Design\n\n{}\n"
S1_A = l8i.structure_fixture.NESTED_FILES["pkg/a.py"]
#: the slots of an item whose ``change_intent`` is ``rework``: one ``mature_change`` answer and its closeout (§16.11
#: (b), (h)); l2e's ``OWED``
MEMORY_SLOTS = {"pem_activation": activation(("mature_change", False)), "closeout_learning": CLOSEOUT}
_AUTHOR_BLOCK = l8i.author_block
DOCTRINE = lambda source, path: None  # noqa: E731  (the fixture ruleset pins no doctrine)


def _item(name: str, *, restoration: bool = False, scope: str = l8i.SignedCarrier.AUTHOR_SCOPE) -> str:
    """SignedCarrier's AUTHOR items, plus three read through their briefs:
    - ``brief``: an AUTHOR item declaring ``design`` ``GOVERNING``, ``change_intent = ["rework"]`` (the
      ``mature_change`` occasion, §16.11 (b)) and ``memory.terms = ["solver"]``: its brief carries owner-bound
      (§16.11 (d)(2)) and tag candidates;
    - ``memory``: a DOCUMENT item writing the PEM subject (an AUTHOR item's domain is D1-D3, content/plan.py), the
      same declarations, so a candidate's overlay is read in its review's frame (§16.11 (a), (d));
    - ``whole``: a DOCUMENT item with ``memory.bind = ["PEM"]``, which binds every entry, a foreign one shown external
      (Manual §13.1; S-10 item 6)."""

    governing = f'governing = ["design@{DESIGN_REV}"]\n'
    declared = 'change_intent = ["rework"]\nmemory = { terms = ["solver"] }\n'
    if name == "brief":
        block = test_lint.item_block(
            kind="AUTHOR", extra_item='authority = "D3"\n' + governing, extra_contract=declared, write_scope=scope,
            affected=scope, scientific="NOT_APPLIES", o1_verifier='"REVIEW"', secondary="[]", dependencies="{}",
            slots='["claims", "unverified_assumptions", "deviations", "o1_content"]', objective_ref="#brief")
    elif name == "memory":
        block = test_lint.item_block(kind="DOCUMENT", write_scope='["pem"]', affected='["pem"]', o1_verifier='"REVIEW"',
                                     secondary="[]", dependencies="{}", extra_item=governing, extra_contract=declared,
                                     objective_ref="#memory")
    elif name == "whole":
        block = test_lint.item_block(kind="DOCUMENT", write_scope='["records.md"]', affected='["records.md"]',
                                     o1_verifier='"REVIEW"', secondary="[]", dependencies="{}",
                                     extra_contract='memory = { bind = ["PEM"] }\n', objective_ref="#whole")
    else:
        return _AUTHOR_BLOCK(name, restoration=restoration, scope=scope)
    return block.replace('item = "work"', f'item = "{name}"')


def blob_id(data: bytes) -> str:
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


class LocalMemory(l8i.SignedCarrier):
    """Harness L (L9d-R6): this repository declared, ``design`` and ``s1`` NATIVE D3 owners accepted by the human at
    genesis's content, the PEM subject UNGOVERNED and published (R13: the human's ``LEGACY_ACCEPTANCE``), so the
    reader is ``READABLE``. No ``test_`` methods."""

    MEMORY = True
    PUBLISH_MEMORY = True
    DECLARED: tuple[str, ...] = (REPO,)
    MODES = {"*": UNGOVERNED, "plan.work": NATIVE, "s1": NATIVE, "design": NATIVE, "pem": UNGOVERNED}
    FOLLOWUPS = ("brief", "memory", "whole")

    def spec(self, **overrides):
        if self.MEMORY:
            overrides["repositories"] = self.DECLARED  # SignedCarrier's own override declares (REPO,) alone
        return l8i.publication_fixture.Lifted.spec(self, system=self.SYSTEM, **overrides)

    def extra_policy(self):
        return super().extra_policy() + l3d.MemoryLedger.extra_policy(self)

    def setUp(self):
        with mock.patch.object(l8i, "author_block", _item):
            super().setUp()
        # the production composition's graph and parent reader (cli.Composition; HomeAccess.ancestry)
        self.admission = replace(self.admission, ancestry=self.graph, parents=commit_parents(self.product))
        self.assertEqual(self.state().view.rev("design"), DESIGN_REV, "the declared governing revision")
        self.publications = 0
        self.owners = {"design": self.acceptance("design"), "s1": self.acceptance("s1")}

    def candidate(self, files):
        """A candidate branched from the admitted head (a foreign push may have moved it since the checkout)."""

        git(self.product, "checkout", "-q", "--detach", self.head())
        return super().candidate(files)


class LocalMemoryScenarios:
    """The ledger-building steps and production read-outs of slice 5 (no ``test_`` methods; slice 7 imports this)."""

    # -- building the ledger through Admission --------------------------------------------------------------------

    def push(self, files: dict) -> str:
        """A foreign push at the head, absorbed by the real Admission (catalogue §8.6); bytes written exactly."""

        git(self.product, "checkout", "-q", "--detach", self.head())
        for path, data in files.items():
            (self.product / path).write_bytes(data if isinstance(data, bytes) else data.encode("utf-8"))
        moved = commit(self.product, "a foreign change")
        git(self.product, "checkout", "-q", "-")
        self.admission.absorb(list(self.entries()), moved)
        self.assertEqual(self.head(), moved)
        return moved

    def owner_route(self, path: str = "design.md", source: str = REPO, revision: str | None = None) -> str:
        """S-10 item 3's ``SOURCE@REVISION:path``, at the admitted head unless given."""

        return f"{source}@{revision or self.head()}:{path}"

    def publish(self) -> dict:
        """R13: the human's ``LEGACY_ACCEPTANCE`` of the PEM subject's current triple (``[pem] acceptors``, C1); a
        distinct record each time (a re-import of the same revision is a new record)."""

        self.publications += 1
        triple = dict(zip(("subject", "scope_id", "rev"), self.derive().s.subject_triple("pem")))
        rec = record("LEGACY_ACCEPTANCE", target=triple, outcome="IMPORTED", actor=self.human(),
                     fields={"legacy": ["PROTOCOL-RELEASE-STATE.yaml"]})
        rec = with_id({**rec, "provenance": {"attempt": self.publications}})
        got = self.by_human(rec)
        self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)
        return rec

    def write_root(self, *blocks: str, publish: bool = True, repository: str = REPO) -> str:
        """The memory written by a foreign push and, unless not ``publish``, published; returns its text."""

        text = memory(*blocks, repository=repository)
        self.push({ROOT_PATH: text})
        if publish:
            self.publish()
        return text

    def owner_change(self, text: str, path: str = "design.md", subject: str = "design", accepted: bool = True) -> int:
        """An owner change pushed and absorbed and, unless not ``accepted``, accepted by the human (§16.11 (e): "an
        accepted owner change"); returns the position at which the owner became valid at the new content. A return to
        content the human already accepted needs no new acceptance (that acceptance still names the triple, and an
        identical record is ``REF_DUPLICATE``): the owner is valid there again from the absorption itself."""

        self.push({path: text})
        pushed = len(self.entries()) - 1
        if not accepted:
            return pushed
        s = self.derive().s
        triple = dict(zip(("subject", "scope_id", "rev"), s.subject_triple(subject)))
        if any(s.record(r)["target"] == triple for r in s.of_kind("ACCEPTANCE")):
            return pushed
        acceptance = self.acceptance(subject)
        return self.derive().s.position_of(acceptance["id"])

    def reaccept(self, subject: str) -> dict:
        """The human's acceptance of ``subject``'s current triple again, as a distinct record (``provenance``)."""

        s = self.derive().s
        subject, scope, rev = s.subject_triple(subject)
        rec = record("ACCEPTANCE", target={"subject": subject, "scope_id": scope, "rev": rev}, outcome="PASS",
                     actor=self.human(), basis=[{"mode": "content", "target": {"unit": subject, "rev": rev},
                                                 "class": "EXACT"}])
        rec = with_id({**rec, "provenance": {"attempt": len(self.entries())}})
        got = self.by_human(*attested(rec))
        self.assertIn(rec["id"], got.admitted, got)
        return rec

    def decide(self, o_id: str, outcome: str, *extra: dict):
        """An authenticated human's ``COORDINATION_DECISION`` naming ``o_id``, with ``extra`` records co-submitted."""

        rec = with_id({**record("COORDINATION_DECISION", target={"records": [o_id]}, outcome=outcome,
                                fields={"tasks": []}), "actor": self.human()})
        return rec, self.by_human(rec, *extra)

    def challenge_owner_change(self, o, acceptance_id: str) -> tuple[dict, dict]:
        """Answer the stale-binding decision ``o`` with ``CHALLENGE`` and its co-submitted ``CHALLENGE`` of the owner
        change's acceptance (l8c's T7 form), then the owner dismisses that challenge: a rejected challenge."""

        objection = with_id({**record("CHALLENGE", target={"record": acceptance_id},
                                      fields={"blocking": True, "serious": False, "inquiry": "CONFIRMATORY"}),
                             "actor": self.human()})
        answer, got = self.decide(o["id"], "CHALLENGE", objection)
        self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)
        dismissal = record("ADJUDICATION", target={"record": objection["id"]}, outcome="DISMISSED", actor=self.human())
        got = self.by_human(*attested(dismissal))
        self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)
        return answer, dismissal

    def ledger_loss(self) -> int:
        """A real ``LEDGER_LOSS`` (catalogue §23.6; step 7c's ``Loss``): an admitted entry is lost from the ledger ref,
        the ledger reads ``ROLLBACK``, and the human's loss record, with the fields this host recomputes, is admitted
        through ``admit_lifecycle``. Returns its position, the boundary."""

        decision = self.admission.admit(self.human_request(), self.head())
        self.assertEqual(decision.decision, "ACCEPT", decision)
        ledger = self.home.ledger_repository("demo")
        tip = git(ledger, "rev-parse", ledger_ref("demo"))
        git(ledger, "update-ref", ledger_ref("demo"), git(ledger, "rev-parse", f"{tip}~1"))
        self.assertEqual(self.admission.qualification(self.admission.chain()).state, "ROLLBACK")
        loss = record("LEDGER_LOSS", target=None, actor=self.human(), fields=self.admission.prepare_loss())
        return self.admission.admit_lifecycle(loss, sshsig(self.private, self.admission.lifecycle_message(loss)), None)

    # -- the production read-outs ---------------------------------------------------------------------------------

    def session(self) -> Session:
        return Session(HomeAccess(self.home, "demo"), self.trees, DOCTRINE, parents=commit_parents(self.product))

    def asked(self, x: str = "design") -> dict:
        """``Session.ask("memory", x)``: the reader and the owner bindings bearing on ``x`` (§16.2; §16.11 (e))."""

        return self.session().ask("memory", x)["answer"]

    def binding_states(self, x: str = "design") -> dict[str, str]:
        return {b["entry"]: b["binding_state"] for b in self.asked(x)["bindings"]}

    def stale_decisions(self) -> list[dict]:
        """The ``pem.stale_binding`` decisions derived from the ledger the run wrote, each also in ``Session.status``'s
        obligations: ``{id, entry, owner, position, holder, plan}``."""

        status = {o["id"]: o for o in self.session().status()["obligations"]}
        out = []
        for o in self.workflow().obligations:
            if o.kind == "COORDINATE" and o.target.get("pem") == "stale_binding":
                self.assertIn(o.id, status, "the interface shows the derived decision")
                out.append({"id": o.id, "entry": o.target["entry"], "owner": o.target["owner"],
                            "position": o.params["position"], "holder": o.holder, "plan": o.plan})
        return sorted(out, key=lambda d: (d["entry"], d["position"]))

    def item_of(self, name: str):
        return next(i.obligation for i in self.w().items.all if i.unit == f"plan.work.{name}")

    def issued_brief(self, o) -> str:
        """``o``'s brief as the Dispatcher issues it (``brief_for``, then ``issue`` with its bytes, R99's graph), and
        ``Session.open_task`` reproducing it at the task's basis (it refuses a brief other than the envelope's)."""

        chain = read_chain(self.home.ledger_repository("demo"), "demo")
        held = self.admission.qualification(chain)
        task = Task(task_id(o.id, held.head), o.id, o.kind, o.holder, self.workflow().contract_revision(o))
        text = brief_for(chain, self.trees, held, task, "HARNESS", DOCTRINE, ancestry=self.graph,
                         parents=commit_parents(self.product))
        issue(Journal(self.home, "demo"), self.issuer, task, held, governs={"mode": "NATIVE", "ruleset": self.SYSTEM},
              route="HARNESS", brief=text)
        opened = self.session().open_task(task.task_id, Journal(self.home, "demo"))
        self.assertEqual(opened["answer"]["text"], text.decode("utf-8"), "open(task) reproduces the issued brief")
        return text.decode("utf-8")

    def memory_section(self, o) -> str:
        return self.issued_brief(o).split("Project Engineering Memory (§16.11)", 1)[1].split("\n## ", 1)[0]

    def candidates_shown(self, section: str) -> list[tuple[str, dict, str]]:
        """(path title, HISTORICAL item, the rest of its line) for each candidate line of a brief's memory section."""

        out = []
        for line in section.splitlines():
            if line.startswith("- ") and ": {" in line:
                title, rest = line[2:].split(": ", 1)
                item, tail = rest.split("}; ", 1)
                out.append((title, json.loads(item + "}"), tail))
        return out

    def integrate_x(self):
        """``X`` integrated through the real publisher where ``integration_due`` says so (``Lifted.submit``, R99)."""

        got = self.submit(self.composed())
        self.assertEqual((got.decision, got.reasons), ("ACCEPT", ()), got)
        self.assertEqual(self.ref(), self.last().entry["admission"]["admitted_commit"], "published")
        return got

    def x_review(self):
        return next(o for o in self.w().obligations if o.kind == "REVIEW" and o.target.get("transformation") == self.x)

    def route_revision(self, x: str = "design") -> str:
        """The revision the published binding's route names for ``x``."""

        return self.asked(x)["bindings"][0]["route"].split("@", 1)[1].split(":", 1)[0]

    def acceptance_at(self, position: int) -> str:
        s = self.derive().s
        return next(r for r in s.of_kind("ACCEPTANCE") if s.position_of(r) == position)

    @staticmethod
    def _check(at, point: str, **values) -> None:
        """A builder's checkpoint: the test's callback, if any, reads the ledger written so far."""

        if at is not None:
            at(point, **values)



STALE, CURRENT, REVIEW_REQUIRED = "STALE", "CURRENT", "REVIEW_REQUIRED"
MAIN_BLOB, BRANCH_BLOB = "e389eea6f0820760d7fe8e0b9ea1d7e4b923b621", "1561797125622f355f84eb27319f87e8fa4227d9"


# ---------------------------------------------------------------------------------------------------------------
# The builders: each writes the whole ledger its test checks (L9d-R15, N8)


class LocalMemoryBuilders(LocalMemoryScenarios):
    """Slice 5's scenarios, one ``build_*`` per tested ledger; each returns the fixture with its ledger written and
    calls ``at(point, **values)`` at its checkpoints. No ``test_`` methods."""

    def build_owner_change(self, at=None):
        """#6: PC-001 bound to ``design``; an EDITORIAL hop accepted; an owner change, unaccepted then accepted; a
        second accepted change."""

        written = self.head()  # the revision the builder writes into PC-001's route
        self.write_root(bound("PC-001", self.owner_route(revision=written)))
        self._check(at, "published", written=written)
        a = self.state().view.rev("design")
        self.push({"design.md": DESIGN.format("Editorially reworded.")})
        b = self.state().view.rev("design")
        hop = record("EQUIVALENCE", target={"unit": "design", "from": a, "to": b, "class": "EDITORIAL"},
                     outcome="EQUIVALENT", actor=self.human())
        got = self.by_human(*attested(hop))
        self.assertIn(hop["id"], got.admitted, got)
        self.acceptance("design")
        self._check(at, "editorial hop")
        self.owner_change(DESIGN.format("Fixed step."), accepted=False)
        self._check(at, "unaccepted change")
        accepted = self.acceptance("design")  # admitted before the state that places it is derived
        first = self.derive().s.position_of(accepted["id"])
        self._check(at, "accepted change", first=first)
        second = self.owner_change(DESIGN.format("Hybrid step."))
        self._check(at, "second change", first=first, second=second)
        return self

    def build_unparseable_interval(self, at=None):
        """#7, #19: PC-001 to ``design`` (A->B->A) and PC-002 to ``s1`` (A->B), accepted while the root is
        unparseable; the root parses again; PC-001's decision answered ``ESCALATE``; a publication changing PC-001's
        record."""

        text = self.write_root(bound("PC-001", self.owner_route()), bound("PC-002", self.owner_route("pkg/a.py")))
        self._check(at, "published")
        self.push({ROOT_PATH: "not a memory\n"})
        self._check(at, "unparseable")
        design_b = self.owner_change(DESIGN.format("Fixed step."))
        self.owner_change(DESIGN_A)
        s1_b = self.owner_change("a = 2\n", "pkg/a.py", "s1")
        self._check(at, "changed")
        self.push({ROOT_PATH: text})  # parses again: the publication's own bytes
        self._check(at, "parses again", design_b=design_b, s1_b=s1_b)
        (first,) = [d for d in self.stale_decisions() if d["entry"] == "PC-001"]
        answer, got = self.decide(first["id"], "ESCALATE")
        self._check(at, "answered", answer=answer, got=got)
        self.write_root(bound("PC-001", self.owner_route()),
                        bound("PC-002", self.owner_route("pkg/a.py", revision=self.route_revision("s1"))))
        self._check(at, "record changed")
        return self

    def build_reverse_impact(self, at=None):
        """#20: PC-002 bound to ``s1``; an accepted owner change with no task open; the decision answered ``CHALLENGE``
        with a challenge of the change's acceptance, which the owner dismisses; a second change."""

        self.write_root(bound("PC-002", self.owner_route("pkg/a.py")))
        self._check(at, "published")
        changed = self.owner_change("a = 2\n", "pkg/a.py", "s1")
        self._check(at, "changed", changed=changed)
        (o,) = self.stale_decisions()
        self.challenge_owner_change(o, self.acceptance_at(changed))
        self._check(at, "challenge dismissed")
        again = self.owner_change("a = 3\n", "pkg/a.py", "s1")
        self._check(at, "second change", first=o, again=again)
        return self

    def build_two_changes(self, at=None):
        """#23: two accepted owner changes; the first's decision answered with a dismissed challenge; a re-import and a
        publication leaving PC-001's record unchanged."""

        self.write_root(bound("PC-001", self.owner_route()))
        first = self.owner_change(DESIGN.format("Fixed step."))
        second = self.owner_change(DESIGN.format("Hybrid step."))
        self._check(at, "two changes", first=first, second=second)
        decisions = self.stale_decisions()
        self.challenge_owner_change(decisions[0], self.acceptance_at(first))
        reference = self.asked()["bindings"][0]["reference"]
        self._check(at, "challenge dismissed", second=second)
        self.publish()  # a re-import of the same publication
        unchanged = bound("PC-001", self.owner_route(revision=self.route_revision("design")))
        self.write_root(unchanged, notice())  # another entry new, PC-001's record unchanged
        self._check(at, "delayed reconciliation", reference=reference)
        return self

    def build_late_import(self, at=None):
        """#22: PC-002 published early; PC-001's root held unpublished across A->B->A of both owners, then imported;
        re-imported; its record changed; a real ``LEDGER_LOSS``; a publication after it changing the record."""

        early_block = bound("PC-002", self.owner_route("pkg/a.py"))
        self.write_root(early_block)
        early = len(self.entries()) - 2  # the root's absorption, which held the published revision first
        self.write_root(bound("PC-001", self.owner_route()), early_block, publish=False)
        held = len(self.entries()) - 1
        design_b = self.owner_change(DESIGN.format("Fixed step."))
        self.owner_change(DESIGN_A)
        s1_b = self.owner_change("a = 2\n", "pkg/a.py", "s1")
        self.owner_change(S1_A, "pkg/a.py", "s1")
        self.publish()  # the late import
        self._check(at, "late import", early=early, held=held, design_b=design_b, s1_b=s1_b)
        self.publish()  # re-importing the same publication
        self._check(at, "re-import", held=held)
        self.write_root(bound("PC-001", self.owner_route()), early_block)  # E's record changed after the change
        self._check(at, "record changed", changed=len(self.entries()) - 2)
        boundary = self.ledger_loss()
        self.reaccept("design")  # the owner's acceptance is withheld by the boundary (cont, §5.3); re-accepted
        self._check(at, "loss", boundary=boundary)
        self.write_root(bound("PC-001", self.owner_route()), early_block)
        self._check(at, "published after the loss")
        return self

    def build_root(self, at=None, which: str = "main"):
        """#8: one frozen root (``main``'s or this branch's), its exact bytes pushed and published."""

        data = (MAIN_ROOT if which == "main" else BRANCH_ROOT).read_bytes()
        self._check(at, "frozen copy", data=data)
        self.push({ROOT_PATH: data})
        self.publish()
        self._check(at, "published")
        return self

    def build_cap(self, at=None):
        """#10: three owner-bound entries and twelve tag matches, published."""

        owners = [bound(f"PC-00{i}", self.owner_route(), tags="  - solver\n") for i in (1, 2, 3)]
        self.write_root(*owners, *(tagged(f"SP-{i:03d}", "solver") for i in range(12)))
        self._check(at, "published")
        return self

    def submit_overlay(self, *blocks: str) -> None:
        """The ``memory`` item's candidate writing an overlay based on the accepted publication (R16), with PC-001
        unchanged."""

        overlay = memory(bound("PC-001", self.asked()["bindings"][0]["route"]), *blocks,
                         overlay=based(self, revision=self.head()))
        self.prepare_candidate("memory", {ROOT_PATH: overlay}, {**ITEM_SLOTS, **MEMORY_SLOTS})

    def build_retired_overlay(self, at=None):
        """#11: FF-001 tagged ``solver`` published; a candidate whose overlay retires it."""

        self.write_root(bound("PC-001", self.owner_route()), tagged("FF-001", "solver", kind="FAILURE_FAMILY"))
        self.submit_overlay(tagged("FF-001", "solver", state="RETIRED", kind="FAILURE_FAMILY"))
        self._check(at, "submitted")
        return self

    def build_candidate_only(self, at=None):
        """#15: an overlay adding PC-002; its candidate reviewed and integrated; the human publishes; a candidate
        changing ``design``."""

        self.write_root(bound("PC-001", self.owner_route()))
        publication = self.asked()["reader"]["publication"]
        self.submit_overlay(bound("PC-002", self.asked()["bindings"][0]["route"]))
        self._check(at, "overlay submitted")
        self.review()
        self.integrate_x()
        self._check(at, "integrated", publication=publication)
        before = len(self.entries()) - 1
        self.publish()
        self._check(at, "published", publication=publication, before=before)
        self.prepare_candidate("brief", {"design.md": DESIGN.format("Reworked.")},
                               {**l8i.AUTHOR_SLOTS, **MEMORY_SLOTS})
        self._check(at, "owner candidate")
        return self

    def build_unpublished(self, at=None):
        """#15's last clause: a routed root absorbed and never accepted."""

        self.write_root(bound("PC-001", self.owner_route()), publish=False)
        self._check(at, "absorbed")
        return self

    def build_route_classes(self, at=None):
        """T6: five owner routes, one per class S-10 item 3 distinguishes, published."""

        self.write_root(bound("PC-001", self.owner_route()), bound("PC-002", self.owner_route(source=HOST)),
                        bound("PC-003", self.owner_route(source=REPO.upper())),
                        bound("PC-004", self.owner_route(source=URL)),
                        bound("PC-005", self.owner_route(source="https://github.com/other/repo")))
        self._check(at, "published")
        return self


class HarnessFBuilders(LocalMemoryScenarios):
    """#8 on harness F (``test_gate_lift_l3d.MemoryLedger``: no repository declared). No ``test_`` methods."""

    def setUp(self) -> None:
        super().setUp()
        self.publications = 0

    def session(self) -> Session:
        return Session(HomeAccess(self.home, "demo"), self.trees, DOCTRINE)

    def build_roots_on_f(self, at=None):
        """Both frozen roots pushed and published in turn."""

        for path, blob in ((MAIN_ROOT, MAIN_BLOB), (BRANCH_ROOT, BRANCH_BLOB)):
            data = path.read_bytes()
            self.push({ROOT_PATH: data})
            self.publish()
            self._check(at, "published", blob=blob, data=data)
        return self


class LocalBuild(LocalMemoryBuilders, LocalMemory):
    """Harness L with slice 5's builders."""


class UnpublishedBuild(LocalBuild):
    PUBLISH_MEMORY = False


class RouteClassesBuild(LocalBuild):
    """Declared: ``REPO``, its scheme-less second spelling ``HOST`` and the ``https://`` spelling ``URL`` (genesis
    ``repositories``). The draft names ``[REPO, URL]``; ``HOST`` is added so that "the scheme-less second spelling" is
    a spelling other than the root's own (as l2d:140-148 declares it)."""

    DECLARED = (REPO, HOST, URL)


class HarnessFBuild(HarnessFBuilders, l3d.MemoryLedger):
    """Harness F with the #8 builder."""


#: Every ledger slice 5's tests check, for slice 7's replay (L9d-R17): (name, builder class, build method, its keyword
#: arguments). Slice 7 mixes a builder class into its own test case, runs ``setUp`` and the build method with no
#: callback, and replays the ledger the fixture's ``home`` holds; no builder class carries a ``test_`` method.
BUILDERS = (
    ("#6 owner change", LocalBuild, "build_owner_change", {}),
    ("#7/#19 unparseable interval", LocalBuild, "build_unparseable_interval", {}),
    ("#20 reverse impact", LocalBuild, "build_reverse_impact", {}),
    ("#23 two changes", LocalBuild, "build_two_changes", {}),
    ("#22 late import", LocalBuild, "build_late_import", {}),
    ("#8 main's root", LocalBuild, "build_root", {"which": "main"}),
    ("#8 this branch's root", LocalBuild, "build_root", {"which": "branch"}),
    ("#8 both roots on F", HarnessFBuild, "build_roots_on_f", {}),
    ("#10 cap", LocalBuild, "build_cap", {}),
    ("#11 retired in overlay", LocalBuild, "build_retired_overlay", {}),
    ("#15 candidate-only owner bytes", LocalBuild, "build_candidate_only", {}),
    ("#15 unpublished", UnpublishedBuild, "build_unpublished", {}),
    ("T6 route classes", RouteClassesBuild, "build_route_classes", {}),
)


class TheBuildersCarryNoTest(unittest.TestCase):
    """N8: slice 7 imports builders, never test classes, so no inherited ``test_*`` method reruns."""

    def test_every_tested_ledger_has_its_builder(self) -> None:
        """Each test class of this module (other than this one) is a builder of ``BUILDERS`` or a subclass of one, so
        slice 7 replays exactly the tested ledgers (slice 4's check, ``test_gate_lift_l9d_pem_foreign``)."""

        import inspect

        builders = {cls for _, cls, _, _ in BUILDERS}
        module = sys.modules[__name__]
        for name, cls in inspect.getmembers(module, inspect.isclass):
            if not issubclass(cls, unittest.TestCase) or cls.__module__ != __name__ or cls is TheBuildersCarryNoTest \
                    or not any(m.startswith("test") and callable(getattr(cls, m)) for m in dir(cls)):
                continue
            with self.subTest(name):
                self.assertTrue(any(issubclass(cls, b) for b in builders), name)

    def test_no_builder_has_a_test_method(self) -> None:
        for name, cls, method, _ in BUILDERS:
            with self.subTest(name):
                self.assertTrue(callable(getattr(cls, method)))
                self.assertEqual([m for m in dir(cls) if m.startswith("test")], [])


# ---------------------------------------------------------------------------------------------------------------
# T18: the bindings (A10 §7 #6, #7, #19, #20, #22, #23; A10-R2)


class OwnerChanges(LocalBuild):
    def test_6_owner_change_equivalence_and_a_second_change(self) -> None:
        """A10 §7 #6: "An owner unit change without an equivalence makes its bindings stale and derives one
        ``COORDINATE`` decision per binding; an ``EDITORIAL`` equivalence on the hop leaves it current; a second owner
        change derives a new decision" (``owner_change_stale_equivalence_current``, ``one_decision_per_owner_change``;
        Manual §16.11 (e): "one for each accepted owner change after the reference position, keyed on the entry, the
        owner unit and the admitted position of that change"; ``owner_not_valid_now_review_required``: an owner change
        not yet accepted is review required and derives nothing)."""

        def at(point, **v):
            if point == "published":
                self.assertEqual(self.asked()["bindings"][0] | {"reference": None},
                                 {"entry": "PC-001", "owner": "design",
                                  "route": f"{REPO}@{v['written']}:design.md",  # as written, not read back
                                  "binding_state": CURRENT, "healthy": True, "reference": None})
            elif point == "editorial hop":
                self.assertEqual((self.binding_states(), self.stale_decisions()), ({"PC-001": CURRENT}, []),
                                 "an EDITORIAL hop in its recorded direction: still current")
            elif point == "unaccepted change":
                self.assertEqual((self.binding_states(), self.stale_decisions()), ({"PC-001": REVIEW_REQUIRED}, []),
                                 "owner not valid now: review required, no accepted change")
            elif point == "accepted change":
                self.assertEqual(self.binding_states(), {"PC-001": STALE})
                self.assertFalse(self.asked()["bindings"][0]["healthy"], "only CURRENT is healthy")
                (one,) = self.stale_decisions()
                self.assertEqual({k: one[k] for k in ("entry", "owner", "position", "holder", "plan")},
                                 {"entry": "PC-001", "owner": "design", "position": v["first"], "holder": "HUMAN",
                                  "plan": None}, "one decision for the binding, the human's with no standing plan")
            elif point == "second change":
                decisions = self.stale_decisions()
                self.assertEqual([d["position"] for d in decisions], [v["first"], v["second"]],
                                 "a second change: a new decision")
                self.assertEqual(len({d["id"] for d in decisions}), 2, "distinct keys")
                self.assertEqual(self.binding_states(), {"PC-001": STALE})
            seen.append(point)

        seen: list[str] = []
        self.build_owner_change(at)
        self.assertEqual(seen, ["published", "editorial hop", "unaccepted change", "accepted change", "second change"])

    def test_7_19_changes_while_the_root_is_unparseable(self) -> None:
        """A10 §7 #7: "An owner change made while the PEM root is unparseable produces the stale binding once the root
        parses again; so does a change and its restoration (A→B→A) in that interval"; #19: "With the reader
        unreadable, the owner changes A→B and, separately, A→B→A, both accepted, with no equivalence and no
        reconciliation; once readable, both bindings are stale and both derive a decision; answering the decision
        leaves the binding stale; an accepted publication that changes the entry's record reconciles it"
        (``restored_owner_change_still_counts``, refuting ``endpoint``). PC-001 is bound to ``design`` (A→B→A), PC-002
        to ``s1`` through ``pkg/a.py`` (A→B)."""

        def at(point, **v):
            if point == "published":
                self.assertEqual(self.binding_states("design"), {"PC-001": CURRENT})
                self.assertEqual(self.binding_states("s1"), {"PC-002": CURRENT})
            elif point == "unparseable":
                reader = self.asked()["reader"]
                self.assertEqual((reader["state"], reader["cause"]), ("UNREADABLE", "UNPARSEABLE"))
                self.assertIsNone(self.asked()["candidates"], "§16.11 (g): no candidate while unreadable")
            elif point == "changed":
                self.assertEqual(self.state().view.rev("design"), DESIGN_REV, "the owner is back at the bound content")
            elif point == "parses again":
                self.assertEqual(self.asked()["reader"]["state"], "READABLE")
                self.assertEqual(self.binding_states("design"), {"PC-001": STALE}, "A->B->A: stale (#7, #19)")
                self.assertEqual(self.binding_states("s1"), {"PC-002": STALE}, "A->B: stale")
                self.assertEqual([(d["entry"], d["owner"], d["position"]) for d in self.stale_decisions()],
                                 [("PC-001", "design", v["design_b"]), ("PC-002", "s1", v["s1_b"])],
                                 "both derive a decision")
            elif point == "answered":
                self.assertEqual(v["got"].admitted, (v["answer"]["id"],), v["got"])
                self.assertEqual([d["entry"] for d in self.stale_decisions()], ["PC-002"],
                                 "PC-001's decision is answered")
                self.assertEqual(self.binding_states("design"), {"PC-001": STALE}, "answering leaves the binding stale")
            elif point == "record changed":
                self.assertEqual(self.binding_states("design"), {"PC-001": CURRENT},
                                 "a publication changing its record")
                self.assertEqual(self.binding_states("s1"), {"PC-002": STALE}, "an unchanged record reconciles nothing")
            seen.append(point)

        seen: list[str] = []
        self.build_unparseable_interval(at)
        self.assertEqual(len(seen), 6)

    def test_20_reverse_impact_with_no_open_task_and_no_standing_plan(self) -> None:
        """A10 §7 #20 (register A10-R2): "Reverse impact over a binding no open task's brief carries; no standing plan
        (the decision goes to the human); a ``CHALLENGE`` rejected and a later second owner change (a new decision)"
        (``no_standing_plan_decision_to_human``; Manual §16.11 (e): "every bound entry of the accepted publication
        whether or not a task is open"; "Answering the decision does not make the binding current"; S-10 item 9: the
        decision's brief lists the binding). PC-002 is bound to ``s1``, which no item's brief carries ``GOVERNING``."""

        def at(point, **v):
            if point == "published":
                self.assertEqual(Journal(self.home, "demo").open_tasks(), [], "no task is open")
            elif point == "changed":
                brief = self.memory_section(self.item_of("brief"))
                self.assertNotIn("PC-002", brief, "the open item's brief (design GOVERNING) does not carry the binding")
                (o,) = self.stale_decisions()
                self.assertEqual((o["entry"], o["owner"], o["position"], o["holder"], o["plan"]),
                                 ("PC-002", "s1", v["changed"], "HUMAN", None), "derived anyway, for the human")
                opened = self.session().open(o["id"])["answer"]["text"]
                self.assertIn("memory binding: entry PC-002, owner s1", opened)
                self.assertIn(f"owner change at position {v['changed']}; binding STALE", opened)
            elif point == "challenge dismissed":
                self.assertEqual(self.stale_decisions(), [], "the CHALLENGE answers it")
                self.assertEqual(self.binding_states("s1"), {"PC-002": STALE}, "the rejected challenge leaves it stale")
            elif point == "second change":
                (new,) = self.stale_decisions()
                self.assertEqual((new["position"], new["id"] != v["first"]["id"]), (v["again"], True),
                                 "a second change: a new decision")
            seen.append(point)

        seen: list[str] = []
        self.build_reverse_impact(at)
        self.assertEqual(len(seen), 4)

    def test_23_two_changes_two_keys_and_a_rejected_challenge(self) -> None:
        """A10 §7 #23 (register A10-R2): "Two accepted owner changes after the reference position, the second while the
        binding is already stale, derive two decisions with distinct keys; a rejected ``CHALLENGE`` and a delayed
        reconciliation leave the binding stale" (``one_decision_per_owner_change``, refuting ``first_only``;
        ``reimport_keeps_record_change_moves``: a re-import or another entry's change moves no reference)."""

        def at(point, **v):
            if point == "two changes":
                decisions = self.stale_decisions()
                self.assertEqual([(d["entry"], d["owner"], d["position"]) for d in decisions],
                                 [("PC-001", "design", v["first"]), ("PC-001", "design", v["second"])])
                self.assertEqual(len({d["id"] for d in decisions}), 2, "distinct keys")
            elif point == "challenge dismissed":
                self.assertEqual([d["position"] for d in self.stale_decisions()], [v["second"]],
                                 "the second stays owed")
                self.assertEqual(self.binding_states(), {"PC-001": STALE})
            elif point == "delayed reconciliation":
                self.assertEqual((self.binding_states(), self.asked()["bindings"][0]["reference"]),
                                 ({"PC-001": STALE}, v["reference"]),
                                 "a delayed reconciliation that does not change PC-001's record leaves it stale")
            seen.append(point)

        seen: list[str] = []
        self.build_two_changes(at)
        self.assertEqual(len(seen), 3)


class LateImport(LocalBuild):
    def test_22_late_import_and_its_controls(self) -> None:
        """A10 §7 #22: "An accepted publication carrying entry E (record h) exists in project history before an A→B→A
        change of its local owner ... its ``LEGACY_ACCEPTANCE`` is imported only after the change. E is stale and
        derives a decision. Controls: an early import (stale as well); a publication accepted after the change with a
        changed record for E (current); re-importing the same publication ... (still stale); an interval crossing a
        ``LEDGER_LOSS`` boundary (review required until a later publication changes E's record)" (Manual §16.11 (e):
        the reference position "for an import, the earliest admitted position whose observed integration head contains
        the accepted revision"; ``late_import_keeps_reference_position`` refuting ``record_position``,
        ``reimport_keeps_record_change_moves``, ``loss_boundary_review_required``). PC-001 (``design``) is imported
        late; PC-002 (``s1``, its record unchanged) was published early.

        Not executed here: "a new tenure of the PEM subject over it" (no PEM-subject tenure change is built on harness
        L); its derivation case stays l2d's."""

        def at(point, **v):
            if point == "late import":
                design, s1 = self.asked("design")["bindings"][0], self.asked("s1")["bindings"][0]
                self.assertEqual((design["binding_state"], design["reference"]), (STALE, v["held"]),
                                 "late import: stale")
                self.assertEqual((s1["binding_state"], s1["reference"]), (STALE, v["early"]),
                                 "early import: stale as well")
                self.assertEqual([(d["entry"], d["position"]) for d in self.stale_decisions()],
                                 [("PC-001", v["design_b"]), ("PC-002", v["s1_b"])])
            elif point == "re-import":
                binding = self.asked()["bindings"][0]
                self.assertEqual((binding["binding_state"], binding["reference"]), (STALE, v["held"]),
                                 "a re-import moves nothing")
            elif point == "record changed":
                design = self.asked()["bindings"][0]
                self.assertEqual((design["binding_state"], design["reference"]), (CURRENT, v["changed"]))
            elif point == "loss":
                self.assertEqual(self.entries()[v["boundary"]].entry["lifecycle"]["kind"], "LEDGER_LOSS")
                self.assertEqual(self.workflow().d.valid("design"), 2, "the owner valid now (T), at the bound content")
                self.assertEqual(self.binding_states(), {"PC-001": REVIEW_REQUIRED},
                                 "an interval crossing the boundary")
            elif point == "published after the loss":
                self.assertEqual(self.binding_states(), {"PC-001": CURRENT},
                                 "until a later publication changes E's record")
            seen.append(point)

        seen: list[str] = []
        self.build_late_import(at)
        self.assertEqual(len(seen), 5)


# ---------------------------------------------------------------------------------------------------------------
# T19: candidates and roots (A10 §7 #8 both roots, #10, #11, #15)


class Roots(LocalBuild):
    def assert_root(self, which: str, blob: str, *, foreign: bool) -> None:
        def at(point, **v):
            if point == "frozen copy":
                self.assertEqual(blob_id(v["data"]), blob, "the frozen copy, by git blob id")
                return
            reader = self.asked()["reader"]
            self.assertEqual((reader["state"], reader["foreign"]), ("READABLE", foreign))
            self.assertEqual(self.asked()["bindings"], [], "no owner-bound binding")
            section = self.memory_section(self.item_of("whole"))  # memory.bind = ["PEM"]: every entry, bound
            shown = self.candidates_shown(section)
            self.assertEqual(sorted(i["id"] for _, i, _ in shown), ["DS-001", "FF-001", "PC-001", "SP-001", "SP-002"])
            self.assertEqual({t for t, _, _ in shown}, {"bound"})
            self.assertEqual({("external evidence (foreign)" in tail) for _, _, tail in shown}, {foreign})
            (pc,) = [i for _, i, _ in shown if i["id"] == "PC-001"]
            self.assertEqual(pc["binding_state"], "EXTERNAL", "PC-001's owner route names the protocol repository")

        self.build_root(at, which=which)

    def test_8_mains_root_is_local(self) -> None:
        """A10 §7 #8: "A route naming another project is external and never an owner-bound candidate; a PEM root naming
        another project makes every entry foreign (this repository's PEM today)"; L9d-R6 (A9-G9): ``main``'s root
        ``e389eea6`` (the accepted and base memory under this repository's PEM policy, AGENTS.md: ``main`` is the
        integrated publication line) names this repository, so it is local here; this branch's root ``1561797``
        (``5bd71a21``) names ``hjin98/scientific-software-development-protocol``, so every entry is foreign and every
        owner route external. ``undeclared_root_is_foreign``; ``route_classes`` (another project's route external)."""

        self.assert_root("main", MAIN_BLOB, foreign=False)
        self.assertNotIn("The publication's root is foreign", self.memory_section(self.item_of("brief")))

    def test_8_this_branchs_root_is_foreign(self) -> None:
        """#8's second clause on harness L: this branch's root ``1561797`` is foreign under the declared list."""

        self.assert_root("branch", BRANCH_BLOB, foreign=True)
        self.assertIn("The publication's root is foreign: every entry is external evidence, every owner route "
                      "external; no owner-bound candidate", self.memory_section(self.item_of("brief")))


class RootsOnHarnessF(HarnessFBuild):
    """The same two frozen roots on harness F (``test_gate_lift_l3d.MemoryLedger``: no repository declared, so every
    root is foreign, ``undeclared_root_is_foreign``)."""

    def test_8_both_roots_are_foreign_where_nothing_is_declared(self) -> None:
        def at(point, **v):
            with self.subTest(v["blob"]):
                self.assertEqual(blob_id(v["data"]), v["blob"])
                reader = self.session().ask("memory", "records")["answer"]["reader"]
                self.assertEqual((reader["state"], reader["foreign"]), ("READABLE", True))
            seen.append(v["blob"])

        seen: list[str] = []
        self.build_roots_on_f(at)
        self.assertEqual(seen, [MAIN_BLOB, BRANCH_BLOB])


class Candidates(LocalBuild):
    def test_10_owner_bound_survive_the_cap_and_truncation_is_counted(self) -> None:
        """A10 §7 #10: "Owner-bound candidates survive any cap; match-path truncation is shown with the omitted count"
        (``owner_bound_survive_the_cap``: three owner-bound and twelve tag matches under the default cap of 10, A10
        open decision 6, give all three owner-bound, ten tag and ``omitted`` 2; refutes ``cap_all``; Manual §16.11 (d):
        "a truncation is shown with the omitted count"). Read through the item's issued brief."""

        self.build_cap()
        section = self.memory_section(self.item_of("brief"))
        shown = self.candidates_shown(section)
        self.assertEqual([i["id"] for t, i, _ in shown if t == "owner-bound"], ["PC-001", "PC-002", "PC-003"])
        self.assertEqual(len([1 for t, _, _ in shown if t == "tag"]), 10)
        self.assertIn("Truncated: 2 more typed or tag matches beyond the cap of 10", section)

    def test_11_an_overlay_retiring_a_base_entry_keeps_it_marked(self) -> None:
        """A10 §7 #11: "In a frame whose overlay retires or narrows a base entry, that entry is still a candidate,
        marked" (``overlay_retired_entry_still_a_candidate``, refuting ``overlay_only``; Manual §16.11 (d): "In a frame,
        the candidates are the union ... each entry the overlay changes or retires marked so"), read in the review's
        brief of a candidate whose overlay retires FF-001; the admitted state's brief shows it unmarked."""

        self.build_retired_overlay()
        framed = {i["id"]: (t, i) for t, i, _ in self.candidates_shown(self.memory_section(self.x_review()))}
        self.assertEqual((framed["FF-001"][0], framed["FF-001"][1]["mark"], framed["FF-001"][1]["state"]),
                         ("tag", "RETIRED_IN_OVERLAY", "RETIRED"))
        admitted = {i["id"]: i for _, i, _ in self.candidates_shown(self.memory_section(self.item_of("brief")))}
        self.assertEqual((admitted["FF-001"]["mark"], admitted["FF-001"]["state"]), (None, "CURRENT"))

    def test_15_candidate_only_owner_bytes_and_a_later_acceptance(self) -> None:
        """A10 §7 #15: "an absorbed foreign change to the PEM units changes no accepted publication ...; an overlay
        whose route matches candidate-only owner bytes yields a review-required binding, never a current one; a later
        real acceptance makes the corresponding transition without rewriting history" (``candidate_content_never_
        current``; Manual §16.11 (a): the accepted publication is "never inferred from the observed tree"; (e): "in a
        frame ... candidate content never makes an authority binding current"). The owner half on harness L:
        - X's overlay adds PC-002, routed to ``design``: in X's review brief it is owner-bound, ``REVIEW_REQUIRED``;
        - X integrates through the real publisher: the accepted publication is unchanged, PC-002 is no binding;
        - the human publishes: PC-002 becomes a ``CURRENT`` binding, and the state before reads as it did;
        - a candidate changing ``design``: in its review brief PC-001 reads ``REVIEW_REQUIRED`` and is listed among the
          bindings it would make stale, while the admitted state reads it ``CURRENT``."""

        def at(point, **v):
            if point == "overlay submitted":
                framed = {i["id"]: i for _, i, _ in self.candidates_shown(self.memory_section(self.x_review()))}
                self.assertEqual((framed["PC-002"]["path"], framed["PC-002"]["mark"],
                                  framed["PC-002"]["binding_state"]),
                                 ("owner_bound", "NEW_IN_OVERLAY", REVIEW_REQUIRED), "never current")
            elif point == "integrated":
                self.assertEqual(self.asked()["reader"]["publication"], v["publication"],
                                 "an integrated change publishes nothing")
                self.assertEqual(self.binding_states(), {"PC-001": CURRENT})
            elif point == "published":
                self.assertNotEqual(self.asked()["reader"]["publication"], v["publication"])
                self.assertEqual(self.binding_states(), {"PC-001": CURRENT, "PC-002": CURRENT},
                                 "the later real acceptance")
                then = self.workflow().at(v["before"])
                self.assertEqual(sorted(Bindings.of(then.d).states), ["PC-001"], "history is not rewritten")
            elif point == "owner candidate":
                brief = self.issued_brief(self.x_review())
                framed = {i["id"]: i for _, i, _ in self.candidates_shown(
                    brief.split("Project Engineering Memory (§16.11)", 1)[1].split("\n## ", 1)[0])}
                self.assertEqual(framed["PC-001"]["binding_state"], REVIEW_REQUIRED, "candidate-only owner bytes")
                stale = brief.split("## Memory bindings the candidate would make stale", 1)[1].split("\n## ", 1)[0]
                self.assertIn("PC-001 bound to design", stale)
                self.assertEqual(self.binding_states()["PC-001"], CURRENT, "the admitted state")
            seen.append(point)

        seen: list[str] = []
        self.build_candidate_only(at)
        self.assertEqual(len(seen), 4)


class Unpublished(UnpublishedBuild):
    def test_15_no_acceptance_no_publication(self) -> None:
        """A10 §7 #15: "with no acceptance at all there is no accepted publication and the reader is ``UNREADABLE``";
        a root carrying an owner-bound entry, absorbed but never accepted, binds nothing
        (``no_acceptance_no_publication``, ``reader_without_publication_unreadable``, refuting ``observed_tree``)."""

        self.build_unpublished()
        reader = self.asked()["reader"]
        self.assertEqual((reader["state"], reader["cause"], reader["publication"]),
                         ("UNREADABLE", "NO_ACCEPTED_PUBLICATION", None))
        self.assertEqual(self.asked()["bindings"], [])


# ---------------------------------------------------------------------------------------------------------------
# T6: S-10's route classes through harness L's brief and Session.ask (L9d-R13; conditional on Q2)


class RouteClasses(RouteClassesBuild):
    def test_route_classes_conditional_on_q2(self) -> None:
        """S-10 item 3 (``qualification/ssds80/GATE-LIFT-STAGE-S-S10-DRAFT.md:152-155``) and Manual §16.11 (a) as A11
        §4.9 amends it ("A route names this project when its source is a declared identity"; "the list holds every
        spelling"), with ``route_classes`` and ``route_from_another_declared_spelling_names_this_project``
        (``cases_gl_pem.py:132-147``), read through the brief (owner-bound; "Completeness ... not over ...") and
        ``Session.ask("memory", "design")``:
        - the scheme-less second spelling resolves: owner-bound, ``CURRENT``;
        - a case variant the list lacks is external;
        - **conditional on Q2 (open):** the declared ``https://`` spelling reads ``UNRESOLVED`` and is not owner-bound,
          and another project's ``https://`` route reads ``UNRESOLVED``, never owner-bound. These are the baseline's
          fail-closed values: the PEM owner's grammar excludes ``:`` from ``SOURCE``
          (``source/project_engineering_memory.py:52``, ``:200-207``; SSDS's reader copies it,
          ``analyzers/pem.py:6-11``), so the case's ``RESOLVED`` and ``EXTERNAL`` for these two are reported unmatched
          (L9d-R13). If Q2 is answered for a widening through the PEM schema owner, these two elements invert with that
          release."""

        self.build_route_classes()
        section = self.memory_section(self.item_of("brief"))
        owner_bound = {i["id"]: i["binding_state"] for t, i, _ in self.candidates_shown(section) if t == "owner-bound"}
        self.assertEqual(owner_bound, {"PC-001": CURRENT, "PC-002": CURRENT}, "the declared spellings resolve")
        self.assertIn("Completeness is declared only for owner-bound candidates, over resolved routes: not over "
                      "PC-003 (EXTERNAL), PC-004 (UNRESOLVED), PC-005 (UNRESOLVED)", section)
        self.assertEqual(self.binding_states(), {"PC-001": CURRENT, "PC-002": CURRENT})
