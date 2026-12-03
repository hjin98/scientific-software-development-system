"""Reviewer-authored signed-history negative; candidate code unchanged."""
from unittest import TestCase
from tests.ssds.test_sd264_ordinary_deltas import (
    running, principal_class, admitted_with_forgery, integration_position, fold_of)
from ssds.derivation import State, delta_mismatches
from ssds.derivation.publication import Undecidable

class SourceOnly(TestCase):
    def test_same_length_source_only_forgery(self):
        for system in ("ssds-rules/1", "ssds-rules/4"):
            with self.subTest(system=system), running(principal_class(system)) as f:
                req, result, amend, x, cand, issued = f.principal(
                    f.coordinate(), files=f.add_item("plan.work.two", "plan.work"))
                def alter(deltas):
                    out=[dict(d) for d in deltas]
                    out[0]["source"] = "ADOPTED" if out[0]["source"] == "AUTHORED" else "AUTHORED"
                    return out
                chain, genuine = admitted_with_forgery(f, lambda: f.put(req), alter)
                k=integration_position(chain,x)
                recorded=chain.entries[k].entry["admission"]["adopted_deltas"]
                self.assertEqual(len(recorded),len(genuine))
                self.assertNotEqual(recorded,genuine)
                self.assertEqual([{k:v for k,v in d.items() if k != "source"} for d in recorded],
                                 [{k:v for k,v in d.items() if k != "source"} for d in genuine])
                h=fold_of(f,chain)
                if system.endswith("/4"):
                    with self.assertRaisesRegex(Undecidable,"carrier submitted in the same entry"):
                        State(h)
                    self.assertEqual(h.undecided[0],k)
                else:
                    self.assertIsNone(h.undecided)
                    self.assertIn("plan.work.two",State(h).view.structure.units)
                    found=delta_mismatches(h)
                    self.assertEqual([m.position for m in found],[k])
                    self.assertEqual(list(found[0].expected),genuine)
                print("SOURCE_ONLY",system,"position",k,"recorded",recorded,"expected",genuine,flush=True)
