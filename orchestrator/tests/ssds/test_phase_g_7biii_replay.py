"""7b-iii slice 1, T19-T21/T23 subject halves: fold, cold/warm replay, manufactured histories, activation.

Oracles: Manual §21.6/§7.6 and catalogue §5.9 (a checkpoint resumes and equals the from-scratch fold), 7b-iii-R2/R8
(validated on k-1; old systems refuse before any older fold reads the new form; cache version beyond /9), F1/GR9/
GR13/SD-229 and R10 (no production opt-in), register revision-10 row 1/S-25(e) (no release-state resolver).
Manufactured chains below are labelled invalid replay inputs (host-signed below Admission's decision layer), never
positive admission qualification.
"""
from copy import deepcopy
from dataclasses import replace
from unittest import TestCase

from ssds.derivation import DERIVATION_VERSION, State, Support
from ssds.derivation.history import CheckpointInvalid, History
from ssds.derivation.publication import Undecidable
from ssds.ledger.read import Chain, human_key_id, read_chain, with_id
from ._rollback_fixture import BASELINE, Rollback, fixture
from .test_phase_g_7a_schema import LEGACY, NATIVE


def observations(state, subjects=("s1", "p", "u", "plan.work")):
    """Every historic position's mode, membership, tenure, ACC and record set (head equality is insufficient)."""
    out = []
    for k in range(state.n + 1):
        at = State(state.h, k)
        s = Support(at)
        out.append((k, tuple((u, dict(at.mode_spec(at.view.structure.subj(u) or u)), at.view.structure.subj(u),
                              at.tenure(u) if at.view.structure.subj(u) == u else None)
                             for u in subjects if u in at.view.structure.units),
                    tuple(sorted(s.acceptances("s1"))), tuple(sorted(at.records))))
    return tuple(out)


class Replay(TestCase):
    def test_t19_cold_and_warm_checkpoints_agree_across_cutover_rollback_and_import(self):
        """T19; §21.6/R8: cold and every checkpoint resumption agree at each position; old /9 to /11 keys are refused."""
        from ssds.derivation.rollback import native_stay
        with fixture() as f:
            k_cut = f.native()
            k = f.rollback()
            fresh = f.acceptance("s1", legacy=True)
            chain = read_chain(f.ledger, "demo")
            cold = History(chain, f.trees, ancestry=f.graph, parents=f.admission.parents)
            expected = observations(State(cold))
            self.assertEqual(DERIVATION_VERSION, "ssds-derivation/34", "R8: beyond 7b-ii's /9, slice 1's /10, slice 2's /11, the repair's /12 (7b-iv: /13, its repair /14, F-REVAL-1 /15, SD-268 or SD-264 /16, both /17, I1 end 9 or 7b-i-R13 /18, both /19; SD-285 and SD-287 /25; I1 end 10, SD-282, /26; /32 REREVIEW, A20, A21)")
            for at in (k_cut - 1, k_cut, k - 1, k, len(chain.entries) - 1):
                with self.subTest(checkpoint=at):
                    warm = History(chain, f.trees, cold.checkpoint(at), ancestry=f.graph, parents=f.admission.parents)
                    self.assertEqual(observations(State(warm)), expected)
                    self.assertEqual(warm.mode(k, "s1"), LEGACY)
                    self.assertEqual(warm.mode(k - 1, "s1"), NATIVE)
                    self.assertEqual(native_stay(State(warm, k - 1), "s1").start, k_cut)
            import json
            for old in ("ssds-derivation/9", "ssds-derivation/10", "ssds-derivation/11", "ssds-derivation/12",
                        "ssds-derivation/13", "ssds-derivation/14", "ssds-derivation/15"):
                stale = json.loads(cold.checkpoint(k))
                stale["key"]["system"] = old
                with self.assertRaises(CheckpointInvalid):
                    History(chain, f.trees, json.dumps(stale).encode())
            self.assertEqual(Support(State(cold)).acceptances("s1"), [fresh["id"]])

    def test_t19_append_after_a_cached_query_is_re_evaluated(self):
        """T19; R8: a stay/origin query read before an append never authorizes a later position."""
        from ssds.derivation.rollback import coverage, mixed_origin, native_stay
        with fixture() as f:
            f.native()
            held = f.state()
            self.assertIsNotNone(native_stay(held, "s1").start)
            self.assertIsNone(mixed_origin(held, "s1"))
            self.assertIn("p", coverage(held, "s1"))
            k = f.rollback()
            after = f.state()
            self.assertRegex(native_stay(after, "s1"), "not an effective NATIVE")
            f.refused("REF_TARGET", f.rollback_record())
            self.assertEqual(after.tenure("s1"), k)


class Manufactured(TestCase):
    """T20; §19.1/§21.6, R8: a shape-valid but semantically impossible rollback entry is Undecidable at its own
    position, the earlier prefix stays queryable and no half state is folded. Authentication corruption follows the
    reader's integrity owner (T1's stored-baseline control)."""

    def corrupt(self, f, k, mutate):
        from ._fixtures import sshsig
        chain = read_chain(f.ledger, "demo")
        original = chain.entries[k]
        r = deepcopy(original.lifecycle)
        mutate(r, f)
        private = r.pop("_private", f.private)
        r = with_id({**r, "provenance": None})
        from ssds.ledger.read import lifecycle_message
        signature = sshsig(private, lifecycle_message("demo", k, original.entry["prev"], r))
        r = with_id({**r, "provenance": {"approval": {"actor": r["actor"], "signature": signature}}})
        body = {**original.entry, "lifecycle": r}
        return Chain("demo", (*chain.entries[:k], replace(original, entry=body)))

    def test_t20_wrong_source_target_signer_and_freeze_are_undecidable(self):
        from .test_gate_lift_gr29_freeze import establish
        cases = {
            "wrong source token": lambda r, f: r["fields"].update({"from": {"mode": "NATIVE", "ruleset": "ssds-rules/3"}}),
            "wrong target": lambda r, f: r["fields"].update({"to": {"mode": "LEGACY", "protocol": "other"},
                                                             "baseline": {**BASELINE, "protocol": "other"}}),
            "undesignated signer": lambda r, f: r.update({"actor": human_key_id(f.public_b), "_private": f.private_b}),
            "transformation frame": lambda r, f: r.update({"frame": {"transformation": f.x}}),
        }
        for name, mutate in cases.items():
            with self.subTest(name), fixture() as f:
                f.native()
                k = f.rollback()
                bad = self.corrupt(f, k, mutate)
                for checkpoint in (None, History(Chain("demo", bad.entries[:k]), f.trees).checkpoint(k - 1)):
                    history = History(bad, f.trees, checkpoint)
                    self.assertEqual(history.undecided[0], k)
                    self.assertEqual(State(history, k - 1).mode_spec("s1"), NATIVE, "earlier prefix readable")
                    with self.assertRaises(Undecidable):
                        State(history, k)
        with fixture() as f:  # a forged approval signature on an otherwise valid record
            f.native()
            k = f.rollback()
            chain = read_chain(f.ledger, "demo")
            original = chain.entries[k]
            r = deepcopy(original.lifecycle)
            r["provenance"]["approval"]["signature"] = "bad"
            bad = Chain("demo", (*chain.entries[:k], replace(original, entry={**original.entry, "lifecycle": with_id(r)})))
            self.assertEqual(History(bad, f.trees).undecided[0], k)
        with fixture() as f:  # the freeze is validated on k-1 by replay as well (R3)
            f.native()
            establish(f, "BLOCKED")
            held = f.state()
            from ssds.derivation.rollback import subject_problems
            self.assertEqual([p.split(":")[0] for p in subject_problems(Support(held), f.rollback_record())],
                             ["FREEZE_SOURCE"])


class Activation(TestCase):
    def test_t21_old_systems_refuse_the_form_before_any_fold(self):
        """T21; R2/7a-R1: on /1-/3 the shape-valid form is SCHEMA_UNSUPPORTED at Admission and Undecidable on
        readback, before any older fold reads ``fields['mode']``; malformed input fails schema earlier."""
        from .test_phase_g_7a_activation import SYSTEMS
        from .test_gate_lift_l8i_modes import scenario, NESTED, NESTED_FILES
        from ._fixtures import chain_of, record
        for system in SYSTEMS[:3]:
            class Old(Rollback):
                SYSTEM = system
                MODES = {**Rollback.MODES, "plan.work": {"mode": "NATIVE", "ruleset": system}}
            with self.subTest(system=system), fixture(Old) as f:
                f.refused("SCHEMA_UNSUPPORTED", f.rollback_record(**{"from": {"mode": "NATIVE", "ruleset": system}}))
                f.refused("SCHEMA_RECORD", f.rollback_record(baseline={**BASELINE, "recovery": "main"}))
                # a native rollback diagnostic is no old-system feature: the missing-baseline envelope stays schema
                with self.assertRaises(AssertionError):
                    f.refused("ENACTMENT_ROLLBACK", f.rollback_record(fields={
                        "subject": "s1", "from": {"mode": "NATIVE", "ruleset": system}, "to": LEGACY}))
                f.refused("SCHEMA_RECORD", f.rollback_record(fields={
                    "subject": "s1", "from": {"mode": "NATIVE", "ruleset": system}, "to": LEGACY}))
                f.refused("SCHEMA_UNSUPPORTED", f.rollback_record(fields={
                    "unit": "p", "from": {"mode": "NATIVE", "ruleset": system}, "to": LEGACY, "baseline": dict(BASELINE)}))
            sc = scenario(NESTED, NESTED_FILES, {"s1": LEGACY}, system=system)
            sc.lifecycle(record("MODE_TRANSITION", target=None, fields={
                "subject": "s1", "from": {"mode": "NATIVE", "ruleset": system}, "to": LEGACY, "baseline": dict(BASELINE)}))
            h = History(chain_of("demo", sc.entries, sc.objects), sc.trees.__getitem__)
            self.assertEqual(h.mode(0, "s1"), LEGACY)
            with self.assertRaisesRegex(Undecidable, "rollback is unsupported"):
                State(h)

    def test_t21_defaults_f1_observe_only_and_request_smuggling(self):
        """T21; F1/GR9/GR13/SD-229/R10: no default opt-in, F1 refuses even an opted-in composition, observe-only
        does not opt in, and an ordinary request cannot carry the lifecycle form. Subject rollback has no carrier:
        F1/activation protects it."""
        from ssds.admission.engine import Admission
        from ssds.admission.request import BoundaryRefused, EntryInvalid, observe_only, shadow_boundary
        from ._fixtures import sshsig
        with fixture() as f:
            f.native()
            r = f.rollback_record()
            sig = sshsig(f.private, f.admission.lifecycle_message(r))
            default = Admission(f.home, "demo", f.trees)
            self.assertIsNone(default.publisher)
            self.assertFalse(default.lifecycle_kinds)
            with self.assertRaisesRegex(EntryInvalid, "not admitted through this path"):
                default.admit_lifecycle(r, sig, f.head())
            with self.assertRaises(BoundaryRefused):
                replace(f.admission, entry_policy=shadow_boundary).admit_lifecycle(r, sig, f.head())
            observing = observe_only(f.home.root, "demo", f.trees, f.product, f.graph, shadow_boundary, f.admission.parents)
            self.assertIsNone(observing.publisher)
            self.assertFalse(observing.lifecycle_kinds)
            got = f.by_human(r)
            self.assertNotIn(r["id"], got.admitted)
            self.assertEqual(f.state().mode_spec("s1"), NATIVE)
            self.assertFalse([rid for rid in f.state().of_kind("MODE_TRANSITION")
                              if "baseline" in f.state().record(rid)["fields"]])

    def test_t23_no_release_state_or_commit_resolution(self):
        """T23; register row 1/S-25(e), R1: baseline citations outside the product repository, unavailable locally,
        and a changed or deleted local release-state file change nothing: form/protocol/origin govern."""
        import os
        with fixture() as f:
            f.native()
            missing = {"protocol": "7.2.1", "public_source": "f" * 64, "recovery": "e" * 40}
            release_state = f.product / "PROTOCOL-RELEASE-STATE.yaml"
            release_state.write_text("accepted_current: 9.9.9\n")
            k = f.rollback(f.rollback_record(baseline=missing))
            os.remove(release_state)
            state = f.state()
            self.assertEqual((state.mode_spec("s1"), state.record(state.h.chain.entries[k].lifecycle["id"])
                              ["fields"]["baseline"]), (LEGACY, missing), "the exact signed citation stays")
            for commit in (missing["public_source"], missing["recovery"]):
                with self.assertRaises(Exception):
                    f.trees(commit)
