"""Open H9g counterexamples. Run this module explicitly for the original assertions."""

import json
import unittest


def diagnostic_gap(kind, owner, file, persistent, message):
    if (kind, file) == ("git", "update-ref") and ("not a valid ref" in message or "couldn't write" in message):
        return "Git update-ref reports a ref or lock failure without the storage cause"
    if owner == "admission.engine:Admission._distribute":
        if "appended but not yet held by a witness quorum" in message:
            return "checkpoint refusal loses the storage cause"
        if (kind, file) == ("fsync", "demo") and not persistent and not message:
            return "visible checkpoint directory-sync refusal can be reported as success"
    return None


def dangling_handoff(home):
    state = home / "state" / "demo" / "offer-workspace"
    for binding in state.glob("*.json"):
        workspace = home / "runs" / "demo" / json.loads(binding.read_bytes())["run"] / "tree"
        if not workspace.is_dir():
            return workspace
    return None


def load_tests(loader, standard, pattern):
    from . import test_phase_h_h9g as h9g

    class MissingCheckpointCause(h9g.PartialWitness):
        def check_refusal(self, refusal):
            self.assertRegex(str(refusal), h9g.CAUSE)

    class GitRefCause(h9g.Envelope):
        reproduce = True

        def candidates(self, sites):
            return (cut for cut in super().candidates(sites) if (cut[1], cut[3]) == ("git", "update-ref"))

    class CheckpointSync(h9g.Collection):
        reproduce = True

        def candidates(self, sites):
            return (cut for cut in super().candidates(sites)
                    if cut[1:] == ("fsync", "admission.engine:Admission._distribute", "demo"))

    class HandoffBindingSync(h9g.Handoff):
        reproduce = True

        def candidates(self, sites):
            return (cut for cut in super().candidates(sites) if cut[-1] == "offer-workspace" and cut[1] == "fsync")

    return unittest.TestSuite(loader.loadTestsFromTestCase(cls) for cls in
                              (MissingCheckpointCause, GitRefCause, CheckpointSync, HandoffBindingSync))
