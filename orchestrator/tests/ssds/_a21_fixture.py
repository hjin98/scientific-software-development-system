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


#: The carriers' plan (``plan.work``, UNGOVERNED at genesis). Per kind class D3 / D4 of the class's NATIVE subjects,
#: ``cut3`` / ``cut4`` cut the cover ``nat3`` / ``nat4`` over to NATIVE, and ``decl3`` / ``decl4`` then declare those
#: subjects over its bytes (an AUTHOR item of authority D3 for D3 units, a MIGRATE item for D4 units).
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
#: The cover subject of each kind the NATIVE subjects of that kind are carved from.
COVER = {"D3": "nat3", "D4": "nat4"}


def toml_value(value):
    import json
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (int, float)):
        return str(value)
    if isinstance(value, str):
        return json.dumps(value)
    if isinstance(value, list):
        return "[" + ", ".join(toml_value(v) for v in value) + "]"
    return "{ " + ", ".join(f"{k} = {toml_value(v)}" for k, v in value.items()) + " }"


def manifest_text(units):
    return "schema = 1\n" + "".join("\n[[unit]]\n" + "".join(f"{k} = {toml_value(v)}\n" for k, v in u.items())
                                    for u in units)


class Ledger(RequestFixture):
    """``SYSTEM`` at genesis, schema 2 activated when ``SCHEMA2`` (only ``ssds-rules/4`` has A19 and A21).
    ``guide`` (D3) and ``code`` (D4) come from the genesis fixture; ``UNITS`` adds path units with their files.

    **How ``NATIVE`` is reached (N5, revision 3g; the RR-fix recheck's R1).** On ``ssds-rules/4`` the genesis declares
    only deployed modes (``genesis.SHADOW_MODES``, unpatched). The subjects ``MODES`` declares ``NATIVE`` (with their
    parts) are not declared at genesis: their scope terms belong to a cover subject of their kind, ``nat3`` (D3) or
    ``nat4`` (D4), ``UNGOVERNED`` by ``"*"``. Then, through the real owners:
    - each cover is cut over to ``NATIVE`` (``cut3``/``cut4``): an accepted plan item naming it (D3 ``AUTHOR``, D4
      ``MIGRATE``), the task's result in a transformation frame, a counting status record, the signed
      ``MODE_TRANSITION`` (lifecycle Admission), the frame acceptance, a review and the publisher-backed integration;
    - a carrier of the same kind (``decl3``/``decl4``) writes only the manifest: it declares each subject and part as
      the class's manifest has them, the subject with ``part_of`` its cover. A newly declared subject is no tenure
      start (``structural.tenure_starts``), so no enactment acceptance is asked of it (``ENACTMENT_MISSING``), and it
      takes the mode of the bytes it covers (``modes.initial_modes``): ``NATIVE``.
    Each such subject is then ``NATIVE`` with no ``ACCEPTANCE`` record naming it, in a tenure that starts at that
    integration (``carve`` pins it). Whether the accepted text (Manual §7.6, §19.4) means a subject newly declared
    over ``NATIVE`` bytes to start its tenure without an acceptance is recorded, not adjudicated, in detailing §11
    item 18.

    **What keeps a genesis-declared start (claim-limited stops).** A system other than ``/4`` (no cutover, so no
    ``NATIVE`` bytes to declare over) and a mode with no writer at all (``UNCLASSIFIED``, X4's mode leg). Such a class
    widens ``SHADOW_MODES`` for exactly the modes its genesis declares, during prepare and admit; before widening, the
    unpatched ``prepare_genesis`` is run on the same spec and must refuse it, naming each widened mode, so every such
    cell pins that its start is one the deployed genesis refuses. Its cells support claims about the real derivation,
    Admission and status owners downstream of that state, not about how the state is reached. ``MODE_TRANSITION`` and
    ``SCHEMA_MIGRATION`` are opt-in lifecycle kinds of the fixture's Admission composition
    (``Admission.lifecycle_kinds``), as the fixture ruleset opt-in is, for every ``/4`` cell."""

    SYSTEM = CUTOVER_RULESET
    SCHEMA2 = True
    UNITS = ""
    FILES: dict = {}
    MODES = {"guide": LEGACY, "code": native(), "*": UNGOVERNED}
    DOMAIN_POLICY = ""  # extra lines for every D-domain table
    DOMAIN_EXTRA: dict = {}  # domain -> extra lines; "HUMAN" stands for the fixture human's key id

    def setUp(self):
        """``RequestFixture``'s genesis, with the fixture ruleset opt-in for ``SYSTEM``; then the carving."""
        import tomllib
        from contextlib import nullcontext
        from ssds.admission.engine import Admission
        from ssds.admission.genesis import SHADOW_MODES, prepare_genesis
        from .test_admission_genesis import GenesisFixture

        self.carved = tuple(sorted(s for s, m in self.MODES.items() if s != "*" and m.get("mode") == "NATIVE")) \
            if self.SYSTEM == CUTOVER_RULESET else ()
        self.genesis_modes = {s: m for s, m in self.MODES.items() if s not in self.carved}
        manifest = test_admission_genesis.MANIFEST + self.UNITS
        if self.carved:
            units = tomllib.loads(manifest)["unit"]
            kinds = {u["id"]: u.get("kind") for u in units}
            self.assertFalse({kinds[c] for c in self.carved} - {"D3", "D4"}, "D3 and D4 subjects only")
            self.kinds = tuple(sorted({kinds[c] for c in self.carved}))
            self.items = tuple(f"cut{k[1]}" for k in self.kinds) + tuple(f"decl{k[1]}" for k in self.kinds)
            units = tomllib.loads(manifest + PLAN_UNITS + "".join(item_declaration(i) for i in self.items))["unit"]
            kept = [u for u in units if self.carved_root(u, units) is None]
            self.declared = {k: [{**u, "part_of": COVER[k]} if u["id"] in self.carved else u for u in units
                                 if self.carved_root(u, units) is not None and kinds[self.carved_root(u, units)] == k]
                             for k in ("D3", "D4")}
            covers = [{"id": COVER[k], "kind": k, "role": "composite",
                       "scope": [{"path": f"{COVER[k]}.md"}, *(t for u in units if u["id"] in self.carved
                                                              and kinds[u["id"]] == k for t in u["scope"])]}
                      for k in self.kinds]
            self.genesis_units = [*kept, *covers]
            manifest = manifest_text(self.genesis_units)
            self.FILES = {**self.FILES, "plans/work.md": self.plan_text(),
                          **{f"{COVER[k]}.md": f"{COVER[k]}\n" for k in self.kinds}}
        with mock.patch.object(test_admission_genesis, "MANIFEST", manifest):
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
        if self.carved:
            self.carve()
        if self.SCHEMA2:
            from .test_gate_source_schema2 import SchemaFixture
            from dataclasses import replace
            kinds = self.admission.lifecycle_kinds
            SchemaFixture.migrate(self)
            self.admission = replace(self.admission, lifecycle_kinds=kinds)
            patch = mock.patch.object(_fixtures, "RECORD_SCHEMA", 2)
            patch.start()
            self.addCleanup(patch.stop)

    # -- NATIVE without a NATIVE genesis: cut a cover over, then declare the subjects over its bytes -----------

    def carved_root(self, unit, units):
        """The carved subject ``unit`` is or belongs to (through ``part_of``), or None."""
        by_id = {u["id"]: u for u in units}
        while unit is not None:
            if unit["id"] in self.carved:
                return unit["id"]
            unit = by_id.get(unit.get("part_of"))
        return None

    def plan_text(self):
        from .test_lint import item_block
        sections = []
        for name in self.items:
            kind = f"D{name[-1]}"
            ids = [COVER[kind]] + (["ssds.manifest", *(u["id"] for u in self.declared[kind])] if "decl" in name else [])
            scope = "[" + ", ".join(f'"{i}"' for i in ids) + "]"
            block = item_block(kind="AUTHOR" if kind == "D3" else "MIGRATE",
                               extra_item='authority = "D3"\n' if kind == "D3" else "",
                               write_scope=scope, affected=scope, scientific="NOT_APPLIES",
                               o1_verifier='"REVIEW"', secondary="[]", dependencies="{}",
                               slots='["claims", "unverified_assumptions", "deviations", "o1_content"]',
                               objective_ref=f"#{name}").replace('item = "work"', f'item = "{name}"')
            sections.append(f"\n## {name.title()}\n\nMake the subjects native.\n\n### o1\n\nThe change is "
                            "independently accepted.\n\n### o2\n\nThe change is reviewed.\n\n"
                            f"```ssds-item\n{block}```\n")
        return "# Work\n\n## Objective\n\nNative subjects.\n" + "".join(sections)

    def derive_full(self):
        from ssds.content import ancestry
        from ssds.content.git import commit_parents
        ledger = self.home.ledger_repository("demo")
        return derive(read_chain(ledger, "demo"), self.trees, ancestry=ancestry(ledger),
                      parents=commit_parents(self.product))

    def carve(self):
        """Accept the plan; cut each cover over; declare the NATIVE subjects over its bytes; pin the end state."""
        from dataclasses import replace
        before = self.admission
        self.admission = replace(self.admission, lifecycle_kinds=before.lifecycle_kinds | {"MODE_TRANSITION"})
        s = self.derive_full().s
        items = [f"plan.work.{name}" for name in self.items]
        objective = {"unit": "plan.work.objective", "rev": s.view.rev("plan.work.objective")}
        bound = [{"unit": u, "rev": s.view.rev(u)} for u in items]
        plan = record("PLAN_ACCEPTANCE", target={"units": ["plan.work"]}, outcome="ACCEPTED", actor=self.human(),
                      basis=[{"mode": "content", "target": e, "class": "PLAN_CONTROL"} for e in [objective, *bound]],
                      fields={"objective": objective, "items": bound})
        self.cut_took(plan, record("NON_AUTHORSHIP_ATTESTATION", target={"record": plan["id"]}, outcome="NOT_AUTHOR",
                                   actor=self.human()))
        for k in self.kinds:
            self.carry(f"plan.work.cut{k[1]}", [COVER[k]])
        self.admission = before
        from ssds.derivation import Support
        declared = list(self.genesis_units)
        for name in (i for i in self.items if i.startswith("decl")):
            batch = self.declared[f"D{name[-1]}"]
            declared += batch
            self.carry(f"plan.work.{name}", [], {".ssds/manifest.toml": manifest_text(declared)})
            d = Support(self.derive_full().s)
            k = len(self.entries()) - 1
            for subject in (u["id"] for u in batch if u["id"] in self.carved):
                named = [r for r in d.s.of_kind("ACCEPTANCE", "LEGACY_ACCEPTANCE")
                         if d.s.record(r)["target"].get("subject") == subject]
                self.assertEqual((dict(d.s.mode_spec(subject)), d.s.tenure(subject), named, d.acceptances(subject),
                                  d.s.view.structure.units[subject].part_of),
                                 (native(self.SYSTEM), k, [], [], COVER[f"D{name[-1]}"]), subject)

    def cut_took(self, *records):
        req = RequestFixture.request(self, list(records), base_position=len(self.entries()) - 1)
        req["binding"] = {"human": {"actor": self.human(), "signature": sshsig(self.private, request_message(req))}}
        got = self.admission.admit(req, self.baseline)
        for rec in records:
            self.assertIn(rec["id"], got.admitted, got)
        return records[0]

    def carry(self, unit, subjects, files=None):
        """One carrier through the real owners: the item task's result, then for each of ``subjects`` a status
        record, a signed ``MODE_TRANSITION`` and the frame acceptance, then a review and the integration."""
        from ssds.admission.engine import Admission
        from ssds.admission.publish import Publisher
        from ssds.content import ancestry
        from ssds.content.git import commit_parents
        from ssds.derivation.frames import frame_of, transformation_of
        from ssds.dispatcher.requests import integration_due, integration_request
        from ssds.ledger.read import transformation_id
        from ._fixtures import git, init_repo
        from .test_gate_lift_l3c import ITEM_SLOTS
        from .test_phase_g_7a_schema import fields as transition_fields
        w = Workflow(self.derive_full())
        o = next(item.obligation for item in w.items.all if item.unit == unit)
        n = len(self.entries()) - 1
        governs = {"mode": "NATIVE", "ruleset": self.SYSTEM}
        task = self.issuer.issue(task_id=f"carrier-{n}-{o.kind}", obligation_id=o.id, role=o.holder,
                                 contract_revision=w.contract_revision(o), governs=governs, route="HARNESS",
                                 issued_at_position=n)
        git(self.product, "checkout", "-q", "--detach", self.baseline)
        for path, text in (files or {}).items():
            (self.product / path).write_text(text)
        cand = commit(self.product, f"carrier {unit}")  # no files: the head's bytes (``Recut.first``'s carrier)
        x = transformation_id(self.baseline, cand)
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
        basis = [content(unit, state.view.rev(unit))] + [content(u, frame.candidate_rev(u))
                                                         for u in sorted(frame.changed)
                                                         if frame.candidate_rev(u) is not None]
        review = record("REVIEW", target={"transformation": x}, outcome="PASS", actor=self.human(),
                        frame={"transformation": x}, basis=basis)
        self.cut_took(*attested(review))
        ledger = self.home.ledger_repository("demo")
        self.governed = getattr(self, "governed", None) or init_repo(self.root / "governed")
        ref = "refs/heads/integration"
        head = Admission.expected_head(self.entries())
        git(self.product, "update-ref", ref, head)
        composed = Admission(self.home, "demo", self.trees, ancestry=ancestry(ledger),
                             parents=commit_parents(self.product),
                             publisher=Publisher(self.product, ref, governed_product=self.governed, clock=lambda: 0.0))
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
