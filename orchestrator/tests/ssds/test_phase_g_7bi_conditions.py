"""7b-i slice 1: admitted premises and real frame owners, behind both R8 guards.

Oracles are Manual §19.5/§7.6, SD-228/230/232 and the detailing's R2–R7.
No cutover integration or positive gate acceptance is claimed.
"""
from contextlib import contextmanager
from dataclasses import replace
from itertools import product
from unittest import TestCase

from ssds.admission.checks import REASONS, on_merits
from ssds.admission.request import request_message
from ssds.derivation import F, State, Support
from ssds.derivation.cutover import conditions, records
from ssds.derivation.frames import Frame
from ssds.derivation.legacy_release import Source, eligible_releases
from ssds.derivation.state import Policy
from ssds.ledger.read import human_key_id, with_id
from ._cutover_fixture import CutoverFixture
from ._fixtures import commit, git, record, sshsig
from ._scenario import adjudication, attested, challenge, content, on_record
from .test_admission_requests import finding
from .test_gate_lift_l8i_integration import LegacyReleaseCarrier, NESTED, PROMOTED, author_block
from . import test_gate_lift_l8k_subject_transition as subject_transitions
from .test_phase_g_7a_schema import LEGACY, NATIVE


class Premises(CutoverFixture):
    FOLLOWUPS = ("concurrent", "cut")
    AUTHOR_SCOPE = '["ssds.manifest","s1","design","p"]'
    BLOCK = author_block("work", scope=AUTHOR_SCOPE)
    MINIMUM = None

    def extra_policy(self):
        policy = super().extra_policy()
        if self.MINIMUM is not None:
            policy += f'reconstruction_minimum = "{self.MINIMUM}"\n'
        return policy + f'\n[legacy_owners]\n"7.2.1" = "{self.human()}"\n"other" = "{self.human()}"\n'

    def setUp(self):
        super().setUp()
        self.admission = replace(self.admission, lifecycle_kinds={"MODE_TRANSITION", "LEGACY_RELEASE"})

    def query(self):
        state = self.state()
        return conditions(Support(state), Frame(state.h, state.n, self.frame().x, self.task.envelope["task_id"]))

    def one(self):
        result, = self.query()
        return result

    def with_policy(self, policy):
        """Recorded-policy suffix diagnostic, below the staged lifecycle writer.

        No policy-adoption Admission or authenticated replay acceptance claim:
        the real Policy/State/Support/query read the exact stored object digest.
        """
        import hashlib
        from ssds.derivation.history import History
        from ssds.ledger.read import Chain, read_chain
        from ._fixtures import lifecycle_body
        chain = read_chain(self.ledger, "demo")
        prior = self.state()
        data = policy.encode()
        digest = "sha256:" + hashlib.sha256(data).hexdigest()
        rec = record("RULESET_ADOPTION", target=None,
                     fields={**prior.h.ruleset(prior.n), "policy": digest})
        p = len(chain.entries)
        suffix = replace(chain.entries[-1], position=p,
                         entry=lifecycle_body(p, rec, self.head()), objects={digest: data})
        state = State(History(Chain("demo", (*chain.entries, suffix)), self.trees))
        frame = Frame(state.h, state.n, self.frame().x, self.task.envelope["task_id"])
        result, = conditions(Support(state), frame)
        return result

    def proposal(self, status="RECONSTRUCTED", *, subject="s1", **delta):
        s, scope, rev = self.state().subject_triple(subject)
        rec = record("RECONSTRUCTION_PROPOSAL", target={"subject": s, "scope_id": scope, "rev": rev},
                     actor=self.human(), outcome="PROPOSED", fields={"status": status}, **delta)
        got = self.by_human(rec)
        self.assertIn(rec["id"], got.admitted, got)
        return rec

    def equivalence(self, *, target=None, outcome="EQUIVALENT", **delta):
        frame = self.frame()
        target = target or {"unit": "s1", "from": frame.head_view.rev("s1"),
                            "to": frame.view.rev("s1"), "class": "MIGRATION"}
        rec = record("EQUIVALENCE", target=target, actor=self.human(), outcome=outcome,
                     frame={"transformation": self.x}, **delta)
        got = self.by_human(*attested(rec))
        self.assertIn(rec["id"], got.admitted, got)
        return rec

    def qualify(self):
        self.proposal()
        self.prepare(); self.cutover()
        self.acceptance("s1", frame=self.frame())
        self.assertEqual(self.one().conditions, (True,) * 6, "Manual §19.5(1–6)")

    def observe(self, files):
        git(self.product, "checkout", "-q", "--detach", self.head())
        for path, value in files.items():
            (self.product / path).write_text(value)
        observed = commit(self.product, "observe held-prefix premise change")
        rec = with_id({**finding(units=("s1",), note="held-prefix qualification " + observed), "actor": self.human()})
        req = self.request([rec], base_position=self.state().n, base_commit=self.head())
        req["binding"] = {"human": {"actor": self.human(), "signature": sshsig(self.private, request_message(req))}}
        got = self.admission.admit(req, observed)
        self.assertIn(rec["id"], got.admitted, got)
        self.assertEqual(self.head(), observed)

    release = LegacyReleaseCarrier.release
    transition = subject_transitions.WholeSubjectTransition.transition

    def promoted_cutover(self):
        parent = self.acceptance("s1", legacy=True)
        self.prepare_change("item", NESTED, PROMOTED)
        selected = self.release("p")
        self.acceptance("p", frame=self.frame(), basis=[*self.source_basis(parent), on_record(selected, mode="identity")])
        self.review()
        position = self.publish_change()  # ordinary legacy promotion, never a native cutover
        self.assertEqual(self.state().tenure("p"), position)
        self.prepare_candidate("cut", {"pkg/a.py": "a = 1\n"})
        self.cutover(self.cutover_record(subject="p"))
        self.proposal(subject="p")
        self.acceptance("p", frame=self.frame())
        return selected, position


@contextmanager
def fixture(minimum=None, source=LEGACY):
    class Signed(Premises):
        MINIMUM = minimum
        MODES = {**Premises.MODES, "s1": source}
    f = Signed("runTest")
    try:
        f.setUp()
        yield f
    finally:
        f.doCleanups()


class PolicyAndReasons(TestCase):
    def test_t1_defaults_exact_tokens_and_malformed_values(self):
        """T1; SD-228/R3: defaults are not floors, parser is exact and shared on all systems."""
        p = Policy.parse(b"schema = 1\n")
        self.assertEqual(tuple(p.reconstruction_minimum(d) for d in ("D1", "D2", "D3", "D4")),
                         ("RECONSTRUCTED", "RECONSTRUCTED", "RECONSTRUCTED", "PARTIAL"))
        for domain, status in product(("D1", "D2", "D3", "D4"), ("OPAQUE", "PARTIAL", "RECONSTRUCTED")):
            p = Policy.parse(f'schema=1\n[domains.{domain}]\nreconstruction_minimum="{status}"\n'.encode())
            self.assertEqual(p.reconstruction_minimum(domain), status)
        for raw in ('"partial"', '"UNKNOWN"', '["PARTIAL"]', 'true', '2', '2.0', '{}'):
            with self.subTest(raw=raw), self.assertRaisesRegex(ValueError, "reconstruction_minimum"):
                Policy.parse(f'schema=1\n[domains.D4]\nreconstruction_minimum={raw}\n'.encode())

    def test_t1_other_domains(self):
        """SD-228/R3 any explicit domain; absent provisional on C-7BI-1."""
        for domain, table in (("plan", "plan"), (None, '\"\"')):
            for minimum in (None, "OPAQUE", "PARTIAL", "RECONSTRUCTED"):
                with self.subTest(domain=domain, minimum=minimum):
                    text = f"schema=1\n[domains.{table}]\n"
                    if minimum is not None:
                        text += f'reconstruction_minimum="{minimum}"\n'
                    try:
                        observed = Policy.parse(text.encode()).reconstruction_minimum(domain)
                    except KeyError as error:
                        observed = ("raised KeyError", error.args)
                    self.assertEqual(observed, minimum, "explicit key wins; no undefined default lookup")

    def test_nonmerit_reason(self):
        """R8/B9-G11/G19: registered step-4 reason, non-merit; freeze stays non-merit."""
        self.assertIn("ENACTMENT_CUTOVER", REASONS)
        for reasons in (("ENACTMENT_CUTOVER",), ("FREEZE_SOURCE",), ("FREEZE_DESTINATION",)):
            self.assertFalse(on_merits(reasons))
        self.assertTrue(on_merits(["REGRESSION"]))


class ConditionPredicates(TestCase):
    def test_t2_equal_above_below_and_explicit_opaque(self):
        """T2; §19.3/§19.5(1), SD-228: ordered minimum, no proposals at explicit OPAQUE."""
        for minimum, status, expected in (("PARTIAL", "OPAQUE", False), ("PARTIAL", "PARTIAL", True),
                                          ("PARTIAL", "RECONSTRUCTED", True), ("OPAQUE", None, True)):
            with self.subTest(minimum=minimum, status=status), fixture(minimum) as f:
                f.prepare(); f.cutover()
                if status:
                    f.proposal(status)
                q = f.one()
                self.assertEqual(q.conditions[0], expected)
                self.assertEqual(q.minimum, minimum)
                self.assertEqual(q.reconstruction.status, status or "OPAQUE")
                self.assertEqual(q.conditions[1:], (True, False, True, True, True))

    def test_t3_later_lowering_and_held_policy_not_base_or_candidate(self):
        """T3; R3/§19.5(1): held policy/status after result/decision controls, never base/candidate."""
        with fixture() as f:
            high = f.proposal()
            policy = (f.product / ".ssds/policy.toml").read_text()
            f.item = "plan.work.item"
            f.o = next(item.obligation for item in f.w().items.all if item.unit == f.item)
            f.task = f.issue_for(f.o)
            f.result, f.x = f.submission(f.task, {".ssds/policy.toml": policy.replace(
                '[domains.D3]', '[domains.D3]\nreconstruction_minimum="OPAQUE"')})
            got = f.admit(f.signed(f.task, [f.result]))
            self.assertIn(f.result["id"], got.admitted, got)
            f.cand = f.result["target"]["candidate"]
            # Candidate-policy diagnostic only: protected AUTHOR-policy edits cannot integrate.
            f.cutover()
            low = f.proposal("PARTIAL")
            q = f.one()
            self.assertFalse(q.conditions[0])
            self.assertEqual(q.reconstruction.counting, (high["id"], low["id"]))
            f.observe({".ssds/policy.toml": policy.replace('[domains.D3]',
                       '[domains.D3]\nreconstruction_minimum="PARTIAL"')})
            self.assertFalse(f.one().conditions[0], "live policy file does not replace the recorded digest")
            lowered = policy.replace('[domains.D3]', '[domains.D3]\nreconstruction_minimum="PARTIAL"')
            self.assertTrue(f.with_policy(lowered).conditions[0])
            self.assertFalse(f.with_policy(policy).conditions[0])

    def test_t4_superseded_and_candidate_only_proposals_use_l8j(self):
        """T4; §19.3: standing minimum, unqualified human candidate doesn't lower it."""
        with fixture() as f:
            f.prepare(); f.cutover()
            low = f.proposal("PARTIAL")
            f.proposal("RECONSTRUCTED", supersedes=[low["id"]])
            self.assertTrue(f.one().conditions[0])
            subject, scope, rev = f.state().subject_triple("s1")
            actor = human_key_id(f.public_b)
            r = record("RECONSTRUCTION_PROPOSAL", actor=actor, outcome="PROPOSED", fields={"status": "OPAQUE"},
                       target={"subject": subject, "scope_id": scope, "rev": rev})
            req = f.request([r], base_position=f.state().n)
            req["binding"] = {"human": {"actor": actor, "signature": sshsig(f.private_b, request_message(req))}}
            got = f.admit(req)
            self.assertIn(r["id"], got.admitted, got)
            self.assertEqual(f.one().reconstruction.candidates, (r["id"],))
            self.assertTrue(f.one().conditions[0])

    def test_t5_exact_subject_direction_class_and_direct_edge(self):
        """T5; SD-232(a,b)/R4: direct exact subject MIGRATION, not reverse/other class."""
        with fixture() as f:
            f.prepare(files={"pkg/a.py": "a = 2\n"}); f.cutover()
            before, after = f.one().endpoints
            self.assertNotEqual(before, after)
            self.assertFalse(f.one().conditions[1])
            for target in ({"unit": "s1", "from": after, "to": before, "class": "MIGRATION"},
                           {"unit": "s1", "from": before, "to": after, "class": "EDITORIAL"}):
                f.equivalence(target=target)
                self.assertFalse(f.one().conditions[1])
            good = f.equivalence()
            self.assertEqual(f.one().equivalences, (good["id"],))
            self.assertTrue(f.one().conditions[1])

    def test_t6_veto_revocation_and_provisional_equivalence_fail_closed(self):
        """T6; §4.4/§5.5/§5.10, SD-232: T only; veto and P aren't current equivalence facts."""
        for fault in ("NOT_EQUIVALENT", "BLOCKED", "PROVISIONAL", "REVOKED"):
            with self.subTest(fault=fault), fixture() as f:
                f.prepare(files={"pkg/a.py": "a = 2\n"}); f.cutover()
                good = f.equivalence()
                self.assertTrue(f.one().conditions[1])
                if fault == "NOT_EQUIVALENT":
                    f.equivalence(outcome=fault)
                else:
                    ch = challenge({"record": good["id"]}, actor=f.human())
                    self.assertIn(ch["id"], f.by_human(ch).admitted)
                    if fault == "PROVISIONAL":
                        override = record("RISK_OVERRIDE", target={"record": ch["id"]}, actor=f.human(),
                                          fields={"continuation": {"subjects": ["s1"], "items": [], "kinds": []}})
                        self.assertIn(override["id"], f.by_human(override).admitted)
                    elif fault == "REVOKED":
                        verdict = adjudication(ch["id"], "UPHELD", actor=f.human())
                        self.assertIn(verdict["id"], f.by_human(*attested(verdict)).admitted)
                self.assertFalse(f.one().conditions[1])

    def test_t7_unchanged_subject_exemption_with_unrelated_changed_path(self):
        """T7; item 141/S-27(d)/SD-232: equal subject revisions exempt with changed carrier tree."""
        with fixture() as f:
            f.prepare(files={"design.md": "# Design\n\nUnrelated allowed change.\n"}); f.cutover()
            q = f.one()
            self.assertNotEqual(f.frame().base_tree, f.frame().candidate_tree)
            self.assertEqual(q.endpoints[0], q.endpoints[1])
            self.assertEqual(q.equivalences, ())
            self.assertTrue(q.conditions[1])
            self.assertFalse(q.conditions[2], "§19.5(3) acceptance remains owed")

    def test_t8_t9_prospective_proof_no_legacy_or_other_enactment_substitute(self):
        """T8/T9; §7.6/§19.5(3): native proof filters legacy/admitted/foreign witnesses."""
        with fixture() as f:
            f.acceptance("s1", legacy=True)
            f.prepare(); f.cutover()
            self.assertFalse(f.one().conditions[2])
            saved = f.saved_carrier()
            f.prepare("concurrent", {"design.md": "# Design\n\nOther task.\n"})
            f.cutover()
            foreign = f.acceptance("s1", frame=f.frame())
            f.restore_carrier(saved)
            self.assertFalse(f.one().conditions[2])
            own = f.acceptance("s1", frame=f.frame())
            self.assertTrue(f.one().conditions[2])
            self.assertEqual(f.one().acceptance, own["id"])
            self.assertNotEqual(own["id"], foreign["id"])

    def test_t10_predicate_success_is_not_mode_tenure_or_binding(self):
        """T10 predicate half; §7.6/§19.1: proof enacts nothing, no guessed n+1 binding."""
        with fixture() as f:
            f.qualify()
            q = f.one(); state = f.state()
            self.assertEqual((state.mode_spec("s1"), state.tenure("s1")), (LEGACY, 0))
            self.assertFalse(f.derive().binds_tenure(q.acceptance, "s1", state.n + 1))
            self.assertEqual(f.frame().structural.tenure_starts, ("s1",))

    def test_t13_original_whole_and_ungoverned_have_no_carveout_release(self):
        """T13; §19.5(4)/SD-195: no invented ancestry/release; UNGOVERNED stays non-G4."""
        for source in (LEGACY, {"mode": "UNGOVERNED"}):
            with self.subTest(source=source), fixture(source=source) as f:
                f.prepare(); f.cutover(f.cutover_record(**{"from": source}))
                q = f.one()
                self.assertIsNone(q.promotion)
                self.assertFalse(q.release_required)
                self.assertTrue(q.conditions[3])

    def test_t14_t15_record_attestation_is_own_admitted_fact_not_s2(self):
        """T14/T15; SD-230/S-26/R7: inert quiescence, own fact; no lifecycle current()."""
        with fixture() as f:
            f.prepare(); before = f.state()
            self.assertEqual(f.query(), ())
            quiescence = [{"run": {"kind": k, "locator": "$(inert)/../" + k + d}, "disposition": d}
                          for k, d in product(("WORKPLAN", "BRANCH", "TASK"), ("DRAINED", "PINNED", "MIGRATED"))]
            pos = f.cutover(f.cutover_record(quiescence=quiescence))
            fact, = records(f.state(), f.task.envelope["task_id"])
            self.assertEqual(fact.record["fields"]["quiescence"], quiescence)
            self.assertEqual(f.one().record, fact.record["id"])
            self.assertEqual(f.one().conditions[4:], (True, True))
            self.assertEqual(f.derive().current(fact.record["id"]), F, "§5.4: S0, not S2")
            self.assertEqual(records(State(f.state().h, before.n), f.task.envelope["task_id"]), ())
            self.assertEqual(pos, before.n + 1)
            saved = f.saved_carrier()
            f.prepare("concurrent", {"design.md": "# Design\n\nOther carrier.\n"})
            self.assertEqual(f.query(), ())
            f.restore_carrier(saved)
            policy = (f.product / ".ssds/policy.toml").read_text().replace(
                f'cutover_holders = ["{f.human()}"]', f'cutover_holders = ["{human_key_id(f.public_b)}"]')
            self.assertEqual(f.with_policy(policy).conditions[4:], (True, True), "R7: original designation")

    def test_t15_source_mismatch_is_no_frame_not_permission(self):
        """T15; 7a-R4/§7.4: signed source drift is structural; neither record condition acts."""
        with fixture() as f:
            f.prepare(); f.cutover()
            released = f.release("s1")
            f.transition("s1", {"mode": "LEGACY", "protocol": "other"}, released)
            self.assertFalse(f.frame().exists)
            self.assertEqual(f.frame().no_frame, "ill-formed")
            q = f.one()
            self.assertEqual(q.conditions[4:], (False, False))
            self.assertIn(5, q.missing); self.assertIn(6, q.missing)

    def test_t27_unadmitted_request_records_do_not_supply_conditions_1_2_3(self):
        """T27 predicate halves; R2/§7.6: request records don't fill held conditions 1/2/3."""
        with fixture() as f:
            f.prepare(files={"pkg/a.py": "a = 2\n"}); f.cutover()
            before = f.one(); frame = f.frame()
            triple = {"subject": "s1", "scope_id": frame.view.scope_id("s1"), "rev": frame.view.rev("s1")}
            pending = [record("RECONSTRUCTION_PROPOSAL", target=dict(zip(("subject", "scope_id", "rev"),
                              f.state().subject_triple("s1"))), actor=f.human(), outcome="PROPOSED", fields={"status": "RECONSTRUCTED"}),
                       record("EQUIVALENCE", target={"unit": "s1", "from": before.endpoints[0], "to": before.endpoints[1],
                              "class": "MIGRATION"}, actor=f.human(), outcome="EQUIVALENT", frame={"transformation": f.x}),
                       record("ACCEPTANCE", target=triple, actor=f.human(), outcome="PASS", frame={"transformation": f.x},
                              basis=[content("s1", triple["rev"])])]
            for rec in pending:
                self.assertEqual(f.request([rec])["records"], [rec])
                self.assertNotIn(rec["id"], f.state().records)
                self.assertEqual(f.one(), before)
            self.assertEqual(before.conditions[:3], (False, False, False))


class CarriedRelease(TestCase):
    def test_t11_real_selected_source_release_on_later_mode_only_frame(self):
        """T11/R6/SD-194/195: real _carried after promotion, no direct fallback approval."""
        with fixture() as f:
            selected, position = f.promoted_cutover()
            state = f.state(); frame = Frame(state.h, state.n, f.frame().x, f.task.envelope["task_id"])
            self.assertEqual(frame.base_tree, frame.candidate_tree)
            self.assertEqual(frame.structural.tenure_starts, ("p",))
            self.assertEqual(frame.mode_spec("p"), NATIVE)
            self.assertEqual(eligible_releases(Support(state), "p", "p", frame), ())
            self.assertEqual(eligible_releases(Support(state), "p", "p", frame, carried=True),
                             ((selected, Source("s1", 0, "7.2.1")),))
            q = f.one()
            self.assertEqual(q.promotion, (position, "s1"))
            self.assertTrue(q.release_required)
            self.assertEqual(q.releases, (selected,))
            self.assertTrue(q.conditions[3])
            self.assertEqual(tuple(state.of_kind("LEGACY_RELEASE")), (selected,))

    def test_t12_source_drift_invalidates_carried_then_fresh_direct_counts(self):
        """T12/T13; R6/§19.5(4): source drift breaks carried; later direct approval fills it."""
        with fixture() as f:
            selected, _ = f.promoted_cutover()
            saved = f.saved_carrier()
            f.prepare_change("concurrent", 'scope = [{ prefix = "pkg/" }]',
                             'scope = [{ file = "pkg/a.py" }, { prefix = "pkg/sub/" }]')
            f.review(); f.publish_change()
            f.restore_carrier(saved)
            q = f.one()
            self.assertTrue(q.release_required)
            self.assertFalse(q.conditions[3]); self.assertEqual(q.releases, ())
            direct = f.release("p")
            self.assertNotEqual(direct, selected)
            self.assertEqual(f.one().releases, (direct,))
            self.assertTrue(f.one().conditions[3])

    def test_t27_unadmitted_release_cannot_rescue_carveout(self):
        """T27 release half; §7.6/R2: request-local lifecycle cannot fill held condition 4."""
        with fixture() as f:
            f.promoted_cutover()
            saved = f.saved_carrier()
            f.prepare_change("concurrent", 'scope = [{ prefix = "pkg/" }]',
                             'scope = [{ file = "pkg/a.py" }, { prefix = "pkg/sub/" }]')
            f.review(); f.publish_change()
            f.restore_carrier(saved)
            rec = record("LEGACY_RELEASE", target=None, actor=f.human(), fields={"scope": ["p"]})
            self.assertEqual(f.request([rec])["records"], [rec])
            self.assertNotIn(rec["id"], f.state().records)
            self.assertFalse(f.one().conditions[3])

class EndpointControls(TestCase):
    def test_t5_wrong_unit_endpoints_parts_and_classes_do_not_replace_direct_edge(self):
        """T5; SD-232(a,b)/R4: exact subject target, no covering class, part or composed path."""
        with fixture() as f:
            f.prepare(files={"pkg/a.py": "a = 2\n"}); f.cutover()
            before, after = f.one().endpoints
            part_before = f.frame().head_view.rev("p")
            part_after = f.frame().view.rev("p")
            # Every target is a known actual base or candidate revision, admitted
            # through the real reference/currentness owners in this same frame.
            targets = [
                {"unit": "p", "from": part_before, "to": part_after, "class": "MIGRATION"},
                {"unit": "s1", "from": before, "to": before, "class": "MIGRATION"},
                {"unit": "s1", "from": before, "to": after, "class": "REPRESENTATION"},
                {"unit": "s1", "from": before, "to": after, "class": "CONSUMER:REALIZATION"},
            ]
            for target in targets:
                rec = f.equivalence(target=target)
                self.assertEqual(f.one().equivalences, ())
                self.assertFalse(f.one().conditions[1])
                self.assertIn(rec["id"], f.state().records)
            f.equivalence()
            self.assertTrue(f.one().conditions[1])

    def test_t7_changed_scope_does_not_become_same_revision_exemption(self):
        """T7/R4; §4.4: changed scope also changes semantic revision; neither is exempt."""
        with fixture() as f:
            f.prepare_change("item", 'scope = [{ prefix = "pkg/" }]',
                             'scope = [{ file = "pkg/a.py" }, { prefix = "pkg/sub/" }]')
            f.cutover()
            self.assertNotEqual(*f.one().endpoints)
            self.assertFalse(f.one().conditions[1])
            self.assertEqual(f.one().equivalences, ())

    def test_t9_final_rebase_reuses_only_exact_current_same_structure_proof(self):
        """T9; Manual §7.6/R4: actual Y's endpoints and basis, no original-base shortcut."""
        from ssds.admission.engine import integration_frame
        with fixture() as f:
            f.qualify()
            saved = f.saved_carrier()
            f.prepare("concurrent", {"design.md": "# Design\n\nDisjoint admitted change.\n"})
            f.review(); f.publish_change()
            f.restore_carrier(saved)
            state = f.state()
            head = Support(state)
            final = integration_frame(f.cand, head)
            self.assertNotIsInstance(final, str)
            # Empty candidate tree relative to its original base is still a
            # real unchanged-subject frame after disjoint head movement.
            q, = conditions(head, final)
            self.assertEqual(q.conditions, (True,) * 6)
            self.assertEqual(q.acceptance, f.one().acceptance)
            self.assertEqual(state.mode_spec("s1"), LEGACY)

    def test_t9_stale_output_basis_removes_prospective_acceptance(self):
        """T9; §7.6(3): native acceptance whose context basis no longer holds isn't a proof."""
        with fixture() as f:
            f.proposal(); f.prepare(); f.cutover()
            f.acceptance("s1", frame=f.frame(), basis=[content("design", f.state().cur("design"))])
            self.assertTrue(f.one().conditions[2])
            saved = f.saved_carrier()
            f.prepare("concurrent", {"design.md": "# Design\n\nChanged context.\n"})
            f.review(); f.publish_change()
            f.restore_carrier(saved)
            self.assertFalse(f.one().conditions[2])
            self.assertIsNone(f.one().acceptance)

class DomainMinimum(TestCase):
    def test_t2_other_domains_signed(self):
        """SD-228/R3; missing-key refusal/diagnostic provisional on C-7BI-1."""
        from unittest.mock import patch
        from . import _cutover4_dispatch_fixture as dispatch
        from .test_lint import item_block
        for domain in ("plan", None):
            for minimum in (None, "OPAQUE"):
                with self.subTest(domain=domain, minimum=minimum):
                    key = '' if minimum is None else f'reconstruction_minimum="{minimum}"\n'
                    if domain == "plan":
                        class Signed(Premises):
                            FOLLOWUPS = ()
                            MODES = {**Premises.MODES, "plan.work": LEGACY}
                            BLOCK = item_block(kind="MIGRATE", write_scope="[]", affected='["plan.work"]',
                                scientific="NOT_APPLIES", o1_verifier='"REVIEW"', secondary="[]", dependencies="{}",
                                slots='["claims","unverified_assumptions","deviations","o1_content"]')
                            issue_for = dispatch.Cutover4DispatchFixture.issue_for
                            def extra_policy(self):
                                h = self.human()
                                return super().extra_policy() + f'\n[domains.plan]\nacceptors=["{h}"]\ncutover_holders=["{h}"]\n' + key
                        subject = "plan.work"
                    else:
                        class Signed(dispatch.Cutover4DispatchFixture):
                            DOMAIN = "D4"
                            def extra_policy(self):
                                h = self.human()
                                return f'[domains.""]\nacceptors=["{h}"]\nhumans=["{h}"]\ncutover_holders=["{h}"]\ngates=["ordinary"]\ngate_holders=["{h}"]\n' + key
                        subject = "s1"
                    f = Signed("runTest")
                    # Only fixture genesis data is controlled, never a semantic owner.
                    with patch.object(dispatch, "NESTED", NESTED.replace('kind = "D3"', 'kind = "EVIDENCE_RECORD"')):
                        try:
                            f.setUp()
                            if domain == "plan":
                                f.prepare()
                            else:
                                f.prepare_assessed()
                            f.cutover(f.cutover_record(subject=subject))
                            state = f.state()
                            self.assertEqual(state.view.structure.domain(subject), domain)
                            frame = Frame(state.h, state.n, f.frame().x, f.task.envelope["task_id"])
                            self.assertTrue(frame.exists)
                            try:
                                q, = conditions(Support(state), frame)
                            except (KeyError, ValueError) as error:
                                self.fail(f"condition 1 must return a fail-closed diagnostic, never raise: {error!r}")
                            self.assertEqual(q.minimum, minimum)
                            self.assertEqual(q.reconstruction.status, "OPAQUE")
                            self.assertEqual(q.reconstruction.counting, ())
                            self.assertEqual(q.conditions[0], minimum is not None)
                            if minimum is None:
                                self.assertIn(1, q.missing)
                                self.assertEqual(q.diagnostics, (f"ENACTMENT_CUTOVER: {subject}: condition 1 has no reconstruction minimum",))
                            else:
                                self.assertEqual(q.diagnostics, ())
                        finally:
                            f.doCleanups()

    def test_t2_d1_explicit_opaque_no_proposals(self):
        """T2; SD-228: D1 default is not a floor, explicit OPAQUE is permitted."""
        from ._cutover4_dispatch_fixture import Cutover4DispatchFixture
        class D1(Cutover4DispatchFixture):
            DOMAIN = "D1"
            def extra_policy(self):
                return super().extra_policy() + 'reconstruction_minimum="OPAQUE"\n'
        f = D1("runTest")
        try:
            f.setUp(); f.prepare_assessed(); f.cutover()
            state = f.state()
            frame = Frame(state.h, state.n, f.frame().x, f.task.envelope["task_id"])
            q, = conditions(Support(state), frame)
            self.assertEqual(q.minimum, "OPAQUE")
            self.assertEqual(q.reconstruction.status, "OPAQUE")
            self.assertEqual(q.reconstruction.counting, ())
            self.assertTrue(q.conditions[0])
        finally:
            f.doCleanups()

class DirectMigration(TestCase):
    def test_t5_two_current_migration_hops_do_not_establish_one_direct_equivalence(self):
        """T5; SD-232(b): composable current edges are still not the required single exact edge."""
        from ssds.derivation.frames import frame_state
        with fixture() as f:
            f.observe({"pkg/a.py": "a = 3\n"})
            middle = f.state().cur("s1")
            f.observe({"pkg/a.py": "a = 1\n"})
            f.prepare(files={"pkg/a.py": "a = 2\n"}); f.cutover()
            before, after = f.one().endpoints
            self.assertEqual(len({before, middle, after}), 3)
            edges = [f.equivalence(target={"unit": "s1", "from": a, "to": b, "class": "MIGRATION"})
                     for a, b in ((before, middle), (middle, after))]
            state = f.state()
            framed = frame_state(state.h, state.n, f.x, state)
            self.assertEqual([Support(framed).current(e["id"]) for e in edges], [2, 2], "§5.5: both T")
            self.assertFalse(f.one().conditions[1])
            self.assertEqual(f.one().equivalences, ())
            direct = f.equivalence()
            self.assertEqual(f.one().equivalences, (direct["id"],))

class UngovernedCarveout(TestCase):
    def test_t13_ungoverned_source_has_no_second_legacy_release_premise(self):
        """T13/R6: a permitted earlier legacy departure already consumed its release; UNGOVERNED is exempt."""
        with fixture() as f:
            released, position = f.promoted_cutover()
            f.transition("p", {"mode": "UNGOVERNED"}, released)
            f.prepare_candidate("concurrent", {"pkg/a.py": "a = 1\n"})
            f.cutover(f.cutover_record(subject="p", **{"from": {"mode": "UNGOVERNED"}}))
            q = f.one()
            self.assertEqual(q.promotion, (position, "s1"), "origin retained, not erased")
            self.assertFalse(q.release_required, "R6: UNGOVERNED source has no carve-out release premise")
            self.assertTrue(q.conditions[3])
