"""7a slice 2, T3-T7/T12/T14/T15 at lifecycle Admission and pre-entry replay.

Manufactured Chain objects below isolate semantic replay after ledger authentication;
they are explicitly corruption diagnostics, never accepted-history/integration evidence.
"""

from copy import deepcopy
from dataclasses import replace

from ssds.admission.engine import Admission, integration_codes
from ssds.admission.request import BoundaryRefused, EntryInvalid, observe_only, shadow_boundary
from ssds.derivation import State, Support
from ssds.derivation.cutover import records as cutover_records, transition_problems
from ssds.derivation.frames import frame_at, integration_target
from ssds.derivation.history import History
from ssds.derivation.publication import Undecidable
from ssds.ledger.read import Chain, CUTOVER_RULESET, human_key_id, read_chain, with_id
from ._cutover_fixture import CutoverFixture
from ._fixtures import admission_body, record, sshsig
from ._scenario import on_record
from .test_phase_g_7a_schema import LEGACY, NATIVE


class Window(CutoverFixture):
    def test_undeclared_merge_branch_cutover_integration_is_unsupported_on_readback(self):
        """T15/N2; 7a-R8, Manual §7.6/§19.5: refuse premature X' first discovered in k itself.

        Real merge construction; manufactured accepted entry only at the semantic
        readback boundary, cold and checkpoint-resumed. Replace this staged
        refusal when 7b-i installs all cutover conditions and the integrating fold.
        """
        from ssds.admission.engine import integration_frame
        from ssds.derivation.icommit import icommit_spec
        from ssds.dispatcher.effects import IntegrationCommitWriter

        self.prepare(files={"pkg/a.py": "a = 2\n"})
        self.cutover()
        saved = self.saved_carrier()
        self.prepare("concurrent", {"design.md": "# Design\n\nUnrelated accepted change.\n"})
        self.review()
        self.publish_change()
        self.restore_carrier(saved)
        final = integration_frame(self.cand, Support(self.state()))
        self.assertEqual(final.x.rebases, self.x)
        spec = icommit_spec(self.frame().x, self.head(), self.trees, ".ssds/manifest.toml", "demo")
        written = IntegrationCommitWriter(self.product, governed_product=self.governed).write(spec, final.x.id)
        self.assertEqual(written, final.x.candidate)
        chain = read_chain(self.ledger, "demo")
        self.assertIsNone(History(chain, self.trees).rebased(final.x.id, len(chain.entries) - 1))
        p = len(chain.entries)
        body = admission_body(p, self.head(), final.x.candidate, integrates=final.x.id)
        bad = Chain("demo", (*chain.entries, replace(chain.entries[-1], position=p, entry=body)))
        for checkpoint in (None, History(chain, self.trees).checkpoint(p - 1)):
            with self.subTest(checkpoint=checkpoint is not None):
                history = History(bad, self.trees, checkpoint)
                with self.assertRaisesRegex(Undecidable, "unsupported cutover integration"):
                    State(history, p)

    def test_record_admits_before_conditions_without_enacting_mode(self):
        """T4/T12/T15; Manual §19.5: record after result, before conditions, mode/tenure unchanged."""
        self.prepare()
        before = self.state()
        position = self.cutover()
        state = self.state()
        self.assertEqual(position, before.n + 1)
        self.assertEqual((state.mode_spec("s1"), state.tenure("s1")), (LEGACY, before.tenure("s1")))
        self.assertEqual(len(cutover_records(state, self.task.envelope["task_id"], "s1")), 1)
        chain = read_chain(self.ledger, "demo")
        cold = History(chain, self.trees, ancestry=self.graph, parents=self.admission.parents)
        for checkpoint in (cold.checkpoint(position - 1), cold.checkpoint(position)):
            warm = History(chain, self.trees, checkpoint, ancestry=self.graph, parents=self.admission.parents)
            self.assertEqual(dict(warm.mode(position, "s1")), LEGACY)
            self.assertEqual(State(warm, position).tenure("s1"), before.tenure("s1"))
            self.assertEqual(cutover_records(State(warm, position), self.task.envelope["task_id"]),
                             cutover_records(state, self.task.envelope["task_id"]))

    def test_carrier_must_be_admitted_and_frame_must_be_transformation(self):
        """T4; §19.5: journal/issued candidate and bogus/ADMITTED frame are not an admitted result."""
        self.item = "plan.work.item"
        o = next(i.obligation for i in self.w().items.all if i.unit == self.item)
        issued = self.issue_for(o)
        self.result, self.x = self.submission(issued, {"pkg/a.py": "a = 1\n"}, slots=self.BUILDER_SLOTS)
        from ssds.dispatcher.journal import Journal
        journal = Journal(self.home, "demo")
        task = issued.envelope["task_id"]
        journal.intent(task, o.id, self.last().position, self.last().digest)
        journal.issued(task, issued.binding())
        journal.handed(task)
        self.assertIsNotNone(journal.envelope(task))
        journal.submitted(self.signed(issued, [self.result]))
        self.assertEqual(len(journal.undecided()), 1)
        self.assert_refused("ENACTMENT_FRAME", self.cutover_record())
        self.assert_refused("ENACTMENT_FRAME", self.cutover_record(declaration="ADMITTED"))
        self.assert_refused("ENACTMENT_FRAME", self.cutover_record(declaration={"transformation": "sha256:" + "f" * 64}))
        got = self.admit(self.signed(issued, [self.result]))
        self.assertIn(self.result["id"], got.admitted, got)
        self.cutover()

    def test_ordinary_request_refuses_cutover_before_replay_trial(self):
        """T4; Manual §3.3/§19.5 and R3: ordinary signed submission is a controlled refusal, never a lifecycle."""
        self.prepare()
        r = self.cutover_record()
        before = self.state()
        got = self.by_human(r)
        self.assertEqual(got.decision, "REJECT")
        self.assertIn("SCHEMA_UNSUPPORTED", dict(got.refused).get(r["id"], ()))
        self.assertNotIn(r["id"], self.state().records)
        self.assertEqual((self.state().mode_spec("s1"), self.state().tenure("s1")),
                         (before.mode_spec("s1"), before.tenure("s1")))

    def test_duplicate_is_subject_and_enactment_not_bytes(self):
        """T6; §19.5: a fresh signed list/timestamp cannot spend the same subject window twice (7b prefix recoding)."""
        self.prepare()
        self.cutover()
        self.assert_refused("ENACTMENT_FRAME.*already admitted", self.cutover_record(quiescence=[
            {"run": {"kind": "BRANCH", "locator": "another"}, "disposition": "PINNED"}]))

    def test_integrated_carrier_refuses_even_without_a_prior_cutover(self):
        """T5/T6; §19.5: late window closes on integration membership, no mode effect or violation."""
        self.prepare(files={"pkg/a.py": "a = 2\n"})
        self.review()
        self.publish_change()
        before = self.state()
        self.assert_refused("ENACTMENT_FRAME.*already integrated", self.cutover_record())
        self.assertEqual(self.state().of_kind("VIOLATION"), before.of_kind("VIOLATION"))

    def test_source_target_and_form_refusals(self):
        """T7; SD-228/R3/RN9: full source, exact system, S-25 precedence; a quiescence-only native exit is a
        missing-baseline rollback (7b-iii-R1/R7: ENACTMENT_ROLLBACK, replacing the staged SCHEMA_RECORD)."""
        self.prepare()
        for delta, code in (({"from": {"mode": "LEGACY", "protocol": "other"}}, "REF_TARGET"),
                            ({"to": {"mode": "NATIVE", "ruleset": "ssds-rules/3"}}, "AUTH_VERSION"),
                            ({"from": NATIVE}, "SCHEMA_RECORD"),
                            ({"from": NATIVE, "to": {"mode": "NATIVE", "ruleset": "other"}}, "SCHEMA_RECORD"),
                            ({"to": {"mode": "UNGOVERNED"}}, "SCHEMA_RECORD"),
                            ({"from": NATIVE, "to": LEGACY}, "ENACTMENT_ROLLBACK"),
                            ({"from": {"mode": "UNCLASSIFIED"}}, "REF_MODE"),
                            ({"to": {"mode": "UNCLASSIFIED"}}, "REF_MODE"),
                            ({"from": LEGACY, "to": LEGACY}, "SCHEMA_RECORD")):
            with self.subTest(delta=delta):
                self.assert_refused(code, self.cutover_record(**delta))
        for subject in ("p", "ssds.policy", "ssds.manifest", "ssds.unclassified", "missing"):
            self.assert_refused("REF_TARGET", self.cutover_record(subject=subject))
        old = record("MODE_TRANSITION", target=None, actor=self.human(), fields={"subject": "s1", "mode": NATIVE})
        self.assert_refused("SCHEMA_RECORD", old)

    def test_authentication_and_designation_are_separate(self):
        """T3; §3.5/SD-230: authentication precedes domain holder check; each fault appends nothing."""
        self.prepare()
        human_b = human_key_id(self.public_b)
        self.assert_refused("AUTH_ACTOR", self.cutover_record(actor=human_b), private=self.private_b)
        agent = with_id({**self.cutover_record(), "actor": "agent:untrusted/1", "actor_class": "AGENT"})
        self.assert_refused("verifying approval", agent)
        self.assert_refused("verifying approval", self.cutover_record(actor="human:SHA256:unknown"))
        before = len(self.entries())
        r = self.cutover_record()
        with self.assertRaisesRegex(EntryInvalid, "verifying approval"):
            self.admission.admit_lifecycle(r, "not-a-signature", self.head())
        sig = sshsig(self.private, self.admission.lifecycle_message(r))
        self.lifecycle("REGISTER", self.issuer_at("move-head").trust_root())
        with self.assertRaisesRegex(EntryInvalid, "verifying approval"):
            self.admission.admit_lifecycle(r, sig, self.head())
        self.assertEqual(len(self.entries()), before + 1)
        self.cutover()

    def test_cutover_conditions_are_non_merit_before_publisher(self):
        """7b-i-R8 replaces T12's staged guard: ordinary review remains owed before the pure cutover wait."""
        self.prepare()
        self.cutover()
        self.review()
        before = self.state()
        merits = set()
        self.assertEqual(integration_codes(self.cand, Support(before), self.task.binding(self.integrating_request()),
                                           integration_merits=merits), {"ENACTMENT_CUTOVER"})
        self.assertEqual(merits, set())
        admission = self.composed()
        initial_ref = self.ref()
        got = admission.admit(self.integrating_request())
        self.assertIn("ENACTMENT_CUTOVER", got.reasons, got)
        self.assertEqual(self.ref(), initial_ref)
        self.assertEqual(self.state().mode_spec("s1"), LEGACY)
        self.assertIsNone(self.last().entry["admission"]["integrates"])

    def test_corrupt_pre_entry_proofs_and_premature_integration_withhold_replay(self):
        """T15; R3/R8: manufactured semantic corruption refuses cold/warm, before a mode fold."""
        self.prepare()
        position = self.cutover()
        chain = read_chain(self.ledger, "demo")
        prefix = History(Chain("demo", chain.entries[:position]), self.trees)
        original = chain.entries[position]
        corruptions = []
        for delta in ({"from": {"mode": "LEGACY", "protocol": "other"}},
                      {"to": {"mode": "NATIVE", "ruleset": "other"}}):
            r = deepcopy(original.lifecycle); r["fields"].update(delta)
            corruptions.append(with_id(r))
        r = deepcopy(original.lifecycle); r["actor"] = human_key_id(self.public_b)
        corruptions.append(with_id(r))
        r = deepcopy(original.lifecycle); r["provenance"]["approval"]["signature"] = "bad"
        corruptions.append(with_id(r))
        for r in corruptions:
            body = {**original.entry, "lifecycle": r}
            bad = Chain("demo", (*chain.entries[:position], replace(original, entry=body)))
            for cached in (None, prefix.checkpoint(position - 1)):
                h = History(bad, self.trees, cached)
                with self.assertRaises(Undecidable):
                    State(h, position)
        body = admission_body(position + 1, self.head(), self.head(), integrates=self.x)
        premature = replace(original, position=position + 1, entry=body)
        bad = Chain("demo", (*chain.entries, premature))
        for cached in (None, History(chain, self.trees).checkpoint(position)):
            h = History(bad, self.trees, cached)
            with self.assertRaisesRegex(Undecidable, "unsupported cutover integration"):
                State(h, position + 1)

    def test_production_opt_in_and_f1_guards(self):
        """T14; GR9/F1: valid signed cutover still cannot cross a production constructor or installed F1."""
        self.prepare()
        r = self.cutover_record()
        sig = sshsig(self.private, self.admission.lifecycle_message(r))
        before = len(self.entries())
        default = Admission(self.home, "demo", self.trees)
        with self.assertRaisesRegex(EntryInvalid, "not admitted through this path"):
            default.admit_lifecycle(r, sig, self.head())
        seen = []
        def boundary(request):
            seen.append(shadow_boundary(request))
            return seen[-1]
        guarded = replace(self.admission, entry_policy=boundary)
        with self.assertRaises(BoundaryRefused):
            guarded.admit_lifecycle(r, sig, self.head())
        self.assertEqual((len(self.entries()), len(seen)), (before, 1))
        self.assertIn("later phase", seen[0])

    BUILDER_SLOTS = {"claims": [], "unverified_assumptions": [], "deviations": [], "o1_content": {"none": "NONE_MADE"}}


class NoDesignation(CutoverFixture):
    def extra_policy(self):
        return f'[domains.D3]\nacceptors = ["{self.human()}"]\n'

    def test_acceptor_is_not_implicitly_a_cutover_holder(self):
        """T3; SD-230: absent domain designation refuses even its authenticated acceptor."""
        self.prepare()
        self.assert_refused("AUTH_ACTOR", self.cutover_record())


class MultipleSubjects(CutoverFixture):
    def test_other_named_subject_is_not_a_duplicate(self):
        """T6; §19.5: once per subject/enactment, not one global carrier lock."""
        self.prepare()
        self.cutover()
        self.cutover(self.cutover_record(subject="design", **{"from": {"mode": "UNGOVERNED"}}))
        self.assertEqual(len(cutover_records(self.state(), self.task.envelope["task_id"])), 2)


class Older1(CutoverFixture):
    SYSTEM = "ssds-rules/1"
    MODES = {**CutoverFixture.MODES, "plan.work": {"mode": "NATIVE", "ruleset": SYSTEM}}

    def test_old_system_refuses_shape_valid_native_record(self):
        """T2; SD-229: a closed subject cutover is unsupported on each old signed fixture."""
        self.prepare()
        self.assert_refused("SCHEMA_UNSUPPORTED", self.cutover_record())


class Older2(Older1):
    SYSTEM = "ssds-rules/2"
    MODES = {**CutoverFixture.MODES, "plan.work": {"mode": "NATIVE", "ruleset": SYSTEM}}


class Older3(Older1):
    SYSTEM = "ssds-rules/3"
    MODES = {**CutoverFixture.MODES, "plan.work": {"mode": "NATIVE", "ruleset": SYSTEM}}


class CarrierKinds(CutoverFixture):
    def test_correct_authoring_kind_is_required_even_with_empty_writes(self):
        """T5; catalogue §19.5/§13.2: accepted D1-D3 AUTHOR authority equals subject kind; D4 uses MIGRATE."""
        # Each row is a separate real signed ledger. No mutated item/result or replacement Workflow.
        from . import test_gate_lift_l8i_integration as fixture
        from .test_lint import item_block
        for kind, authority, item_kind, expected in (
            ("D1", "D1", "AUTHOR", True), ("D2", "D2", "AUTHOR", True), ("D3", "D3", "AUTHOR", True),
            ("D4", None, "MIGRATE", True), ("D4", "D3", "AUTHOR", False),
            ("D1", None, "MIGRATE", False), ("D2", None, "MIGRATE", False), ("D3", None, "MIGRATE", False),
            ("D3", "D2", "AUTHOR", False),
        ):
            with self.subTest(kind=kind, authority=authority, item_kind=item_kind):
                slots = '["claims", "unverified_assumptions", "deviations", "o1_content"' + (
                    ', "revision_assessments"' if authority in ("D1", "D2") else '') + ']'
                block = item_block(kind=item_kind, extra_item=f'authority = "{authority}"\n' if authority else '',
                                   write_scope='[]', affected='["s1"]', scientific="NOT_APPLIES", o1_verifier='"REVIEW"',
                                   secondary="[]", dependencies="{}", slots=slots)
                cls = type("BoundKindFixture", (CutoverFixture,), {
                    "INITIAL": fixture.NESTED.replace('kind = "D3"', f'kind = "{kind}"'), "BLOCK": block,
                    "FOLLOWUPS": (), "extra_policy": lambda f: f'[domains.{kind}]\ncutover_holders = ["{f.human()}"]\n',
                })
                f = cls(methodName="runTest")
                try:
                    f.setUp()
                    values = dict(fixture.AUTHOR_SLOTS)
                    if authority in ("D1", "D2"):
                        values["revision_assessments"] = {"none": "NONE_MADE"}
                    f.prepare_candidate("item", {"pkg/a.py": "a = 1\n"}, values)
                    if expected:
                        f.cutover()
                    else:
                        f.assert_refused("ENACTMENT_FRAME", f.cutover_record())
                finally:
                    f.doCleanups()

    def test_names_means_affected_not_governing_or_write_scope(self):
        """T5; RB1/catalogue §19.5: bound affected resolved as regions, no other naming fact."""
        from .test_lint import item_block
        from . import test_gate_lift_l8i_integration as fixture
        for affected, governing, admitted in (('["p"]', '[]', True), ('[]', '["s1"]', False),
                                              ('["design"]', '["s1"]', False)):
            with self.subTest(affected=affected, governing=governing):
                block = item_block(kind="AUTHOR", extra_item='authority = "D3"\n', write_scope='[]',
                                   affected=affected, scientific="NOT_APPLIES", o1_verifier='"REVIEW"',
                                   secondary="[]", dependencies="{}",
                                   slots='["claims", "unverified_assumptions", "deviations", "o1_content"]')
                from ._scenario import Scenario
                if governing != '[]':
                    rev = Scenario(fixture.NESTED, fixture.SignedCarrier.EXTRA_FILES).rev("s1")
                    block = block.replace('[contract]', f'governing = ["s1@{rev}"]\n[contract]', 1)
                cls = type("NamedFixture", (CutoverFixture,), {"BLOCK": block, "FOLLOWUPS": ()})
                f = cls(methodName="runTest")
                try:
                    f.setUp()
                    if governing != '[]':
                        f.acceptance("s1", legacy=True)
                    f.prepare()
                    if admitted:
                        f.cutover()
                    else:
                        f.assert_refused("ENACTMENT_FRAME.*affected", f.cutover_record())
                finally:
                    f.doCleanups()


class BoundRevision(CutoverFixture):
    def test_affected_comes_from_bound_item_not_a_newer_admitted_revision(self):
        """T5; RB1/R3: a later plan-content amendment neither renames nor unnames the bound carrier item."""
        from ._fixtures import commit
        from .test_lint import item_block
        for original, later, allowed in (("s1", "design", True), ("design", "s1", False)):
            with self.subTest(original=original, later=later):
                block = item_block(kind="AUTHOR", extra_item='authority = "D3"\n', write_scope='[]',
                                   affected=f'["{original}"]', scientific="NOT_APPLIES", o1_verifier='"REVIEW"',
                                   secondary="[]", dependencies="{}",
                                   slots='["claims", "unverified_assumptions", "deviations", "o1_content"]')
                cls = type("BoundRevisionFixture", (CutoverFixture,), {"BLOCK": block, "FOLLOWUPS": ()})
                f = cls(methodName="runTest")
                try:
                    f.setUp(); f.prepare()
                    bound = f.result["binding"]["item"]["rev"]
                    path = f.product / "plans/work.md"
                    path.write_text(path.read_text().replace(f'affected = ["{original}"]', f'affected = ["{later}"]'))
                    f.admission.absorb(f.entries(), commit(f.product, "foreign plan content amendment"))
                    self.assertNotEqual(f.state().cur("plan.work.item"), bound)
                    if allowed:
                        f.cutover()
                    else:
                        f.assert_refused("ENACTMENT_FRAME.*affected", f.cutover_record())
                finally:
                    f.doCleanups()


class PrefixControls(CutoverFixture):
    def test_malformed_incoming_objects_are_schema_record_without_append(self):
        """T1/T7; R2/R3: signed malformed nested fields refuse SCHEMA_RECORD before semantic use."""
        self.prepare()
        for delta in ({"quiescence": None}, {"quiescence": [{"run": {"kind": "TASK", "locator": "x"}}]},
                      {"from": {**LEGACY, "extra": "closed"}}):
            self.assert_refused("SCHEMA_RECORD", self.cutover_record(**delta))

    def test_policy_is_read_at_each_lifecycle_pre_entry_prefix(self):
        """T3/T15; §19.5/§21.6: later designation does not rewrite a historical record's admissibility."""
        import hashlib
        from ._fixtures import lifecycle_body
        self.prepare()
        position = self.cutover()
        self.prepare("concurrent", {"design.md": "# Design\n\nA second pending carrier.\n"})
        candidate = self.cutover_record()
        chain = read_chain(self.ledger, "demo")
        prior = History(chain, self.trees)
        policy = f'schema = 1\n[domains.D3]\ncutover_holders = ["{human_key_id(self.public_b)}"]\n'.encode()
        digest = "sha256:" + hashlib.sha256(policy).hexdigest()
        adoption = record("RULESET_ADOPTION", target=None, fields={**prior.ruleset(len(chain.entries)-1), "policy": digest})
        p = len(chain.entries)
        entry = replace(chain.entries[-1], position=p, entry=lifecycle_body(p, adoption, self.head()), objects={digest: policy})
        diagnostic = Chain("demo", (*chain.entries, entry))
        for cached in (None, prior.checkpoint(position)):
            state = State(History(diagnostic, self.trees, cached))
            self.assertEqual(transition_problems(Support(state), candidate)[0].split(":")[0], "AUTH_ACTOR")
            designated = with_id({**candidate, "actor": human_key_id(self.public_b)})
            self.assertEqual(transition_problems(Support(state), designated), [])
            self.assertEqual(state.h.mode(position, "s1"), LEGACY)

    def test_bound_item_and_acceptance_faults_refuse_at_the_shared_owner(self):
        """T5/T15; §19.5: fabricated historic result bindings cannot acquire an accepted carrier item."""
        self.prepare()
        candidate = self.cutover_record()
        chain = read_chain(self.ledger, "demo")
        p = self.state().position_of(self.result["id"])
        entry = chain.entries[p]
        for fault in ("missing binding", "wrong revision", "other item", "no acceptance"):
            recs = list(entry.records)
            modified = deepcopy(self.result)
            if fault == "missing binding":
                modified["binding"]["item"] = None
            elif fault == "wrong revision":
                modified["binding"]["item"]["rev"] = "sha256:" + "f" * 64
            elif fault == "other item":
                modified["binding"]["item"] = {"unit": "plan.work.objective", "rev": self.state().cur("plan.work.objective")}
            modified = with_id(modified)
            recs = [modified if r["id"] == self.result["id"] else r for r in recs]
            entries = list(chain.entries)
            entries[p] = replace(entry, entry={**entry.entry, "records": recs})
            if fault == "no acceptance":
                for k, e in enumerate(entries):
                    entries[k] = replace(e, entry={**e.entry, "records": [r for r in e.records if r["kind"] != "PLAN_ACCEPTANCE"]})
            state = State(History(Chain("demo", tuple(entries)), self.trees))
            self.assertTrue(transition_problems(Support(state), candidate)[0].startswith("ENACTMENT_FRAME"), fault)
