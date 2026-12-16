"""SD-264 (F-7BII-R1-ORDINARY-DELTA): an integration entry's recorded membership changes against its carrier's.

Real owners on signed scratch fixtures: the host-signed chain reader, ``History``'s fold, the ``/4`` replay owner
(``unit_cutover.integration_effect``), ``carrier_deltas`` and the inspector. A mismatching entry is made only by a
host-signed append outside Admission (``append_diagnostic``): a replay negative, never a valid Admission. Matching
entries come from the real composed Admission (``publish_change``).

- ``ssds-rules/1`` to ``/3``: the mismatch is reported, and nothing derived changes (the complete S0 fold, the
  checkpoint body, and S3 at the head are equal with and without the report having been computed, and the recorded
  deltas fold as they always did);
- ``ssds-rules/4``: the comparison is strict, ``Undecidable`` at the mismatching entry, cold and warm;
- matching entries are unchanged on every system.
"""
import json
from contextlib import contextmanager
from unittest import TestCase

from ssds.admission.engine import integration_frame
from ssds.derivation import DERIVATION_VERSION, State, Support, Workflow, delta_mismatches
from ssds.derivation.frames import integration_fields, integration_target, transformation_of
from ssds.derivation.history import CheckpointInvalid, History
from ssds.derivation.publication import Undecidable
from ssds.interface.render import Renderer
from ssds.ledger.append import append_entry
from ssds.ledger.read import read_chain
from ._fixtures import admission_body
from ._unit_cutover_fixture import NativeUnit, fixture
from .test_phase_g_7bi_replay import append_diagnostic, history

OLD = ("ssds-rules/1", "ssds-rules/2", "ssds-rules/3")


def ungoverned(system):
    class Ordinary(NativeUnit):
        """A same-mode p/u move (s1 -> s2) with every subject UNGOVERNED: an ordinary, non-native carrier."""
        SYSTEM = system
        MODES = {"*": {"mode": "UNGOVERNED"}, "plan.work": {"mode": "NATIVE", "ruleset": system},
                 "s1": {"mode": "UNGOVERNED"}, "s2": {"mode": "UNGOVERNED"}}
    return Ordinary


def derived(h):
    """The derived projection: the complete S0 fold (the checkpoint body) and S3 at the head (every declared unit's
    subject, every obligation's readiness and discharge)."""
    body = json.loads(h.checkpoint(h.last))["body"]
    s = State(h)
    w = Workflow(Support(s))
    return body, (tuple((u, s.view.structure.subj(u)) for u in sorted(s.view.structure.units)),
                  tuple((o.id, w.readiness(o).state, w.discharge(o)) for o in w.obligations))


def inspector(h):
    return Renderer(Workflow(Support(State(h))), {}, lambda *_: None).inspector()


def forge(f):
    """The first carrier's (p/u move) deltas, then an ordinary design-only X2 under review: returns
    (the first carrier's deltas, X2's own deltas, X2)."""
    f.prepare()
    moving, _ = integration_fields(integration_frame(f.cand, f.derive()), f.head())
    f.assertTrue(moving["adopted_deltas"])
    f.prepare_candidate("concurrent", {"design.md": "# Design\n\nOrdinary X2.\n"})
    f.review()
    own, _ = integration_fields(integration_frame(f.cand, f.derive()), f.head())
    return moving["adopted_deltas"], own, f.x


def targetless(f, ordinary, fields, deltas):
    """A host-signed entry integrating ``ordinary`` after a conflicting head left it without a target."""
    f.prepare_candidate("cut", {"design.md": "# Design\n\nConflicting head.\n"})
    f.review(); f.publish_change()
    s = f.state()
    f.assertIsNone(integration_target(s.h, f.head(), transformation_of(s, ordinary)))
    last = f.last()
    body = admission_body(last.position + 1, f.head(), f.head(), integrates=ordinary)
    body.update(prev=last.digest, host_key_id=f.admission.key.key_id, incarnation_id=f.admission.incarnation_id)
    body["admission"].update(fields)
    body["admission"].update(integrates=ordinary, adopted_deltas=deltas)
    append_entry(f.ledger, body, f.admission.key, last.commit, referenced=[f.head()])
    chain = read_chain(f.ledger, "demo")
    f.assertIsNone(chain.halt)
    return chain


class OldSystemsReport(TestCase):
    def test_mismatch_reported_and_nothing_derived_changes(self):
        for system in OLD:
            for forged in (False, True):
                with self.subTest(system=system, forged=forged), fixture(ungoverned(system)) as f:
                    moving, own, ordinary = forge(f)
                    old = history(f)
                    chain = append_diagnostic(f, **({"adopted_deltas": moving} if forged else {}))
                    k = old.last + 1
                    for checkpoint in (None, old.checkpoint(old.last)):
                        plain = History(chain, f.trees, checkpoint, ancestry=f.graph, parents=f.admission.parents)
                        expected = derived(plain)
                        reported = History(chain, f.trees, checkpoint, ancestry=f.graph, parents=f.admission.parents)
                        found = delta_mismatches(reported)  # the report first, then every derived reader
                        self.assertEqual(derived(reported), expected)
                        self.assertIsNone(reported.undecided)
                        # the recorded deltas fold as they always did: old systems stay as recorded
                        self.assertEqual(State(reported).view.structure.subj("u"), "s2" if forged else "s1")
                        self.assertEqual(State(reported, old.last).view.structure.subj("u"), "s1")
                        view = inspector(reported)
                        if not forged:
                            self.assertEqual(found, ())
                            self.assertNotIn("replay_mismatches", view)
                            continue
                        self.assertEqual(len(found), 1)
                        m = found[0]
                        self.assertEqual((m.position, m.system, m.integrates, m.carrier, m.reason),
                                         (k, system, ordinary, ordinary, "differs from the carrier's final Y"))
                        self.assertEqual(list(m.recorded), moving)
                        self.assertEqual(list(m.expected), own["adopted_deltas"])
                        self.assertNotEqual(moving, own["adopted_deltas"])
                        self.assertEqual(view["replay_mismatches"], [m.as_dict()])
                        # a historical view before the entry shows nothing
                        before = Renderer(Workflow(Support(State(reported, old.last))), {}, lambda *_: None)
                        self.assertNotIn("replay_mismatches", before.inspector())

    def test_targetless_carrier_reported(self):
        with fixture(ungoverned("ssds-rules/1")) as f:
            moving, own, ordinary = forge(f)
            chain = targetless(f, ordinary, own, moving)
            h = History(chain, f.trees, ancestry=f.graph, parents=f.admission.parents)
            expected = derived(History(chain, f.trees, ancestry=f.graph, parents=f.admission.parents))
            found = delta_mismatches(h)
            self.assertEqual([(m.position, m.reason, m.expected) for m in found],
                             [(h.last, "the carrier has no integration target", ())])
            self.assertEqual(derived(h), expected)
            self.assertIsNone(h.undecided)


class StrictOnFour(TestCase):
    SYSTEM = "ssds-rules/4"

    def test_mismatch_is_undecidable_cold_and_warm(self):
        for forged in (False, True):
            with self.subTest(forged=forged), fixture(ungoverned(self.SYSTEM)) as f:
                moving, own, ordinary = forge(f)
                old = history(f)
                chain = append_diagnostic(f, **({"adopted_deltas": moving} if forged else {}))
                for checkpoint in (None, old.checkpoint(old.last)):
                    h = History(chain, f.trees, checkpoint, ancestry=f.graph, parents=f.admission.parents)
                    self.assertEqual(delta_mismatches(h), ())  # /4 is strict, never only reported
                    self.assertEqual(h.view(old.last).structure.subj("u"), "s1")
                    if not forged:
                        self.assertIsNone(h.undecided)
                        self.assertEqual(State(h).view.structure.subj("u"), "s1")
                        continue
                    with self.assertRaisesRegex(Undecidable, "ordinary integration deltas differ from final Y"):
                        State(h)
                    self.assertEqual(h.undecided[0], old.last + 1)
                    self.assertEqual(State(h, old.last).view.structure.subj("u"), "s1")

    def test_targetless_carrier_with_deltas_is_undecidable(self):
        for deltas in ("forged", "none"):
            with self.subTest(deltas=deltas), fixture(ungoverned(self.SYSTEM)) as f:
                moving, own, ordinary = forge(f)
                chain = targetless(f, ordinary, own, moving if deltas == "forged" else [])
                h = History(chain, f.trees, ancestry=f.graph, parents=f.admission.parents)
                if deltas == "none":  # no membership change recorded: SD-264 has nothing to compare (RN2 stays)
                    self.assertIsNone(h.undecided)
                    continue
                with self.assertRaisesRegex(Undecidable, "differ from its carrier's .*no integration target"):
                    State(h)
                self.assertEqual(h.undecided[0], h.last)

    def test_version_bump_refuses_earlier_checkpoints(self):
        self.assertEqual(DERIVATION_VERSION, "ssds-derivation/38")  # /16 on its own branch; /17 with SD-268 merged; /18 I1 end 9 or 7b-i-R13; /19 both; /25 SD-285 and SD-287; /26 I1 end 10 (SD-282); /32 REREVIEW, A20, A21
        with fixture(ungoverned(self.SYSTEM)) as f:
            f.prepare()
            h = history(f)
            cache = json.loads(h.checkpoint(h.last))
            for old in ("ssds-derivation/15", "ssds-derivation/19", "ssds-derivation/20", "ssds-derivation/21",
                        "ssds-derivation/25"):
                cache["key"]["system"] = old
                with self.assertRaises(CheckpointInvalid):
                    history(f, json.dumps(cache).encode())


class MatchingUnchanged(TestCase):
    def test_real_admission_integration_folds_on_every_system(self):
        for system in (*OLD, "ssds-rules/4"):
            with self.subTest(system=system), fixture(ungoverned(system)) as f:
                f.prepare(); f.review()
                k = f.publish_change()
                self.assertTrue(f.last().entry["admission"]["adopted_deltas"])
                old = History(read_chain(f.ledger, "demo"), f.trees, ancestry=f.graph, parents=f.admission.parents)
                for checkpoint in (None, old.checkpoint(k - 1)):
                    h = history(f, checkpoint)
                    self.assertIsNone(h.undecided)
                    self.assertEqual(State(h).view.structure.subj("u"), "s2")
                    self.assertEqual(delta_mismatches(h), ())
                    self.assertNotIn("replay_mismatches", inspector(h))


# -- B2: the dropped-delta direction and merge-branch resolution (integrates = id(X')) -----------------------------


def merge_carrier(f):
    """The p/u move X, then a concurrent design change published first: X now integrates on the merge branch, as
    ``X'_{B_n}`` (``integrates = id(X')``)."""
    f.prepare(); f.review(); saved = f.saved_carrier()
    f.prepare_candidate("concurrent", {"design.md": "# Design\n\nConcurrent head.\n"})
    f.review(); f.publish_change(); f.restore_carrier(saved)
    fields, overlay = integration_fields(integration_frame(f.cand, f.derive()), f.head())
    f.assertNotEqual(fields["integrates"], f.x)  # the merge branch
    f.assertTrue(fields["adopted_deltas"])
    f.assertIsNotNone(overlay)
    return fields, overlay


class MergeBranch(TestCase):
    def test_genuine_merge_branch_integration_folds(self):
        for system in ("ssds-rules/1", "ssds-rules/4"):
            with self.subTest(system=system), fixture(ungoverned(system)) as f:
                fields, _ = merge_carrier(f)
                got = f.submit(f.composed())
                self.assertEqual(got.decision, "ACCEPT", got)
                section = f.last().entry["admission"]
                self.assertEqual((section["integrates"], section["adopted_deltas"]),
                                 (fields["integrates"], fields["adopted_deltas"]))
                prior = history(f)
                for checkpoint in (None, prior.checkpoint(prior.last - 1)):
                    h = history(f, checkpoint)
                    self.assertIsNone(h.undecided)
                    self.assertEqual(State(h).view.structure.subj("u"), "s2")
                    self.assertEqual(delta_mismatches(h), ())
                    self.assertNotIn("replay_mismatches", inspector(h))

    def test_dropped_deltas_on_the_merge_branch(self):
        for system in ("ssds-rules/1", "ssds-rules/4"):
            with self.subTest(system=system), fixture(ungoverned(system)) as f:
                fields, (merged, tree) = merge_carrier(f)
                trees = lambda c: tree if c == merged else f.trees(c)  # noqa: E731  C' is never written here
                old = history(f)
                chain = append_diagnostic(f, adopted_deltas=[])
                self.assertEqual(chain.entries[-1].entry["admission"]["integrates"], fields["integrates"])
                k = old.last + 1
                for checkpoint in (None, old.checkpoint(old.last)):
                    h = History(chain, trees, checkpoint, ancestry=f.graph, parents=f.admission.parents)
                    if system == "ssds-rules/4":
                        with self.assertRaisesRegex(Undecidable, "ordinary integration deltas differ from final Y"):
                            State(h)
                        self.assertEqual(h.undecided[0], k)
                        continue
                    expected = derived(History(chain, trees, checkpoint, ancestry=f.graph,
                                               parents=f.admission.parents))
                    found = delta_mismatches(h)
                    self.assertEqual([(m.position, m.reason, m.recorded, list(m.expected)) for m in found],
                                     [(k, "differs from the carrier's final Y", (), fields["adopted_deltas"])])
                    self.assertEqual(derived(h), expected)
                    self.assertEqual(State(h).view.structure.subj("u"), "s1")  # the recorded (dropped) fold


# -- B1: carriers submitted in the same entry (R120's one-request path, L8n's human carrier) ------------------------


def forging_commit(drop):
    """``Admission.commit`` with the integrating ACCEPT's ``adopted_deltas`` replaced: the entry is host-signed by
    Admission's own key but its deltas are not Admission's (a replay negative only, never a valid Admission)."""
    from ssds.admission.engine import Admission
    real = Admission.commit
    seen = {}

    def commit(adm, entry, head, **kw):
        section = entry.get("admission") or {}
        if section.get("decision") == "ACCEPT" and section.get("integrates"):
            seen["genuine"] = list(section["adopted_deltas"])
            section["adopted_deltas"] = drop(section["adopted_deltas"])
        return real(adm, entry, head, **kw)
    return commit, seen


def admitted_with_forgery(f, put, drop):
    from unittest import mock
    from ssds.admission.engine import Admission
    commit, seen = forging_commit(drop)
    with mock.patch.object(Admission, "commit", commit):
        try:
            put()
        except Exception:  # a /4 reader of the forged head may stop; the chain is what replay reads
            pass
    return read_chain(f.ledger, "demo"), seen.get("genuine")


def integration_position(chain, carrier):
    (k,) = [e.position for e in chain.entries if e.entry["entry_kind"] == "ADMISSION"
            and e.entry["admission"]["decision"] == "ACCEPT" and e.entry["admission"]["integrates"] == carrier]
    return k


def principal_class(system):
    from functools import partial
    from unittest import mock
    from ssds.admission.genesis import admit_genesis
    from ssds.ledger.read import with_id
    from . import test_admission_requests as requests
    from . import test_gate_lift_l7f as l7f

    if system == "ssds-rules/1":
        return type("Principal1", (l7f.Principal,), {"add_item": l7f.AmendRefusals.add_item, "runTest": lambda self: None})

    class Ported(l7f.Principal):
        """L7f's principal on a fixture genesis of ``system``, as l9d's ``_WithPlan3`` ports it to /3."""
        MODES = {**l7f.Principal.MODES, "*": {"mode": "NATIVE", "ruleset": system}}
        add_item = l7f.AmendRefusals.add_item

        def runTest(self):
            pass

        def spec(self, **overrides):
            return super().spec(**{"system": system, **overrides})

        def setUp(self):
            with mock.patch("tests.ssds.test_gate_lift_l3c.admit_genesis", partial(admit_genesis, fixture_ruleset=True)):
                super().setUp()
            self.assertEqual(self.state().h.ruleset(0)["system"], system)

        def issue_for(self, obligation, contract=None, route="HARNESS"):
            self.branches += 1
            return self.issuer.issue(task_id=f"t-{self.branches}-{obligation.kind}", obligation_id=obligation.id,
                                     role=obligation.holder,
                                     contract_revision=contract or self.w().contract_revision(obligation),
                                     governs={"mode": "NATIVE", "ruleset": system}, route=route,
                                     issued_at_position=len(self.entries()) - 1)

        def bind(self, rec, issued, keep_id=False, keep_actor=False):
            return requests.RequestFixture.bind(self, with_id({**rec, "governs": issued.envelope["governs"]}), issued,
                                                keep_id, keep_actor)
    return Ported


def human_class(system):
    from functools import partial
    from unittest import mock
    from ssds.admission.genesis import admit_genesis
    from . import test_gate_lift_l8n_human_carrier as l8n

    class Ported(l8n.HumanCarrierFixture):
        """L8n's direct human carrier on a fixture genesis of ``system``."""
        MODES = {"*": {"mode": "NATIVE", "ruleset": system}}

        def runTest(self):
            pass

        def spec(self, **overrides):
            return super(l8n.HumanCarrierFixture, self).spec(system=system, **overrides)

        def setUp(self):
            with mock.patch("tests.ssds.test_gate_lift_l3c.admit_genesis", partial(admit_genesis, fixture_ruleset=True)):
                super(l8n.HumanCarrierFixture, self).setUp()
            self.assertEqual(self.state().h.ruleset(0)["system"], system)

        def issue_for(self, obligation, contract=None, route="HARNESS"):
            self.branches += 1
            return self.issuer.issue(task_id=f"t-{self.branches}-{obligation.kind}", obligation_id=obligation.id,
                                     role=obligation.holder,
                                     contract_revision=contract or self.w().contract_revision(obligation),
                                     governs={"mode": "NATIVE", "ruleset": system}, route=route,
                                     issued_at_position=len(self.entries()) - 1)
    return Ported


@contextmanager
def running(cls):
    f = cls("runTest")
    try:
        f.setUp()
        yield f
    finally:
        f.doCleanups()


def fold_of(f, chain, checkpoint=None):
    from ssds.content.git import commit_parents
    return History(chain, f.trees, checkpoint, ancestry=f.graph, parents=commit_parents(f.product))


class SameEntryCarrier(TestCase):
    def check(self, f, chain, carrier, genuine, forged, unit, system):
        k = integration_position(chain, carrier)
        recorded = chain.entries[k].entry["admission"]["adopted_deltas"]
        self.assertTrue(genuine, "the genuine integration changes the structure")
        self.assertEqual(recorded, [] if forged else genuine)
        prior = fold_of(f, chain)
        for checkpoint in (None, prior.checkpoint(k - 1)):
            h = fold_of(f, chain, checkpoint)
            if forged and system == "ssds-rules/4":
                with self.assertRaisesRegex(Undecidable, "differ from final Y .*carrier submitted in the same entry"):
                    State(h)
                self.assertEqual(h.undecided[0], k)
                self.assertNotIn(unit, State(h, k - 1).view.structure.units)
                continue
            expected = derived(fold_of(f, chain, checkpoint))
            found = delta_mismatches(h)
            self.assertIsNone(h.undecided)
            self.assertEqual(derived(h), expected)
            if not forged:
                self.assertEqual(found, ())
                self.assertIn(unit, State(h).view.structure.units)
                self.assertNotIn("replay_mismatches", inspector(h))
                continue
            self.assertEqual([(m.position, m.system, m.carrier, m.reason, m.recorded, list(m.expected)) for m in found],
                             [(k, system, carrier, "differs from the carrier's final Y (carrier submitted in the same entry)",
                               (), genuine)])
            self.assertNotIn(unit, State(h).view.structure.units)  # the recorded (dropped) fold, as recorded
            self.assertEqual(inspector(h)["replay_mismatches"], [found[0].as_dict()])

    def test_one_request_integration(self):
        for system in ("ssds-rules/1", "ssds-rules/4"):
            for forged in (False, True):
                with self.subTest(system=system, forged=forged), running(principal_class(system)) as f:
                    o = f.coordinate()
                    req, result, amend, x, cand, issued = f.principal(o, files=f.add_item("plan.work.two", "plan.work"))
                    chain, genuine = admitted_with_forgery(f, lambda: f.put(req), (lambda d: []) if forged else list)
                    self.assertEqual(chain.entries[integration_position(chain, x)].entry["records"][0]["id"],
                                     result["id"], "the carrier's submitting result is in the integrating entry")
                    self.check(f, chain, x, genuine, forged, "plan.work.two", system)

    def test_human_carrier_integration(self):
        for system in ("ssds-rules/3", "ssds-rules/4"):
            for forged in (False, True):
                with self.subTest(system=system, forged=forged), running(human_class(system)) as f:
                    from .test_gate_lift_l7f import AmendRefusals
                    held, _ = f.escalated()
                    base = f.head()
                    candidate = f.candidate_on(base, AmendRefusals.add_item(f, "plan.work.two", "plan.work"))
                    request, result, amend = human_request(f, held, base, candidate)
                    chain, genuine = admitted_with_forgery(f, lambda: f.put(request), (lambda d: []) if forged else list)
                    x = result["target"]["transformation"]
                    self.check(f, chain, x, genuine, forged, "plan.work.two", system)


    def test_injected_delta_on_four(self):
        """A same-entry forgery that adds a delta (recorded longer than ``Y``'s) is ``Undecidable`` on ``/4``, cold and
        warm: the comparison is the full list, not only the dropped direction (recheck R1)."""
        system = "ssds-rules/4"
        with running(principal_class(system)) as f:
            o = f.coordinate()
            req, result, amend, x, cand, issued = f.principal(o, files=f.add_item("plan.work.two", "plan.work"))
            chain, genuine = admitted_with_forgery(f, lambda: f.put(req), lambda d: list(d) + [d[-1]])
            k = integration_position(chain, x)
            self.assertTrue(genuine)
            self.assertEqual(chain.entries[k].entry["admission"]["adopted_deltas"], genuine + [genuine[-1]])
            prior = fold_of(f, chain)
            for checkpoint in (None, prior.checkpoint(k - 1)):
                h = fold_of(f, chain, checkpoint)
                with self.assertRaisesRegex(Undecidable, "differ from final Y .*carrier submitted in the same entry"):
                    State(h)
                self.assertEqual(h.undecided[0], k)

def human_request(f, held, base, candidate):
    """L8n's direct human carrier request (``HumanCarrierFixture.human_carrier``) for an explicit candidate."""
    import hashlib
    from ssds.admission.request import request_message
    from ssds.core.api.v1 import canonical_json
    from ssds.ledger.read import HUMAN_CARRIER_PREFIX, transformation_id
    from ._fixtures import record, sshsig
    from .test_gate_lift_l7f import CLAIMS
    head = f.entries()[-1]
    transformation = transformation_id(base, candidate)
    actor = f.human()
    amend = record("COORDINATION_DECISION", target={"records": [held.id]}, outcome="AMEND", actor=actor,
                   fields={"tasks": []})
    task_basis = [head.entry["ledger_id"], actor, held.id, amend["id"], transformation, head.digest]
    task = HUMAN_CARRIER_PREFIX + hashlib.sha256(canonical_json(task_basis)).hexdigest()
    result = record("TASK_RESULT", target={"task": task, "base": base, "candidate": candidate,
                                           "transformation": transformation},
                    outcome="COMPLETE", actor=actor, fields={"slots": dict(CLAIMS)},
                    frame={"transformation": transformation})
    request = f.request([result, amend], base_position=head.position, candidates=[candidate])
    request["binding"] = {"human": {"actor": actor, "signature": sshsig(f.private, request_message(request))}}
    return request, result, amend
