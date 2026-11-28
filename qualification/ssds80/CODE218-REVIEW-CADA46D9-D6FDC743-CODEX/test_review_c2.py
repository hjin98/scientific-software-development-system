"""Reviewer-authored placement probe; candidate code unchanged."""
from unittest import TestCase
from tests.ssds.test_phase_g_judged_content_one_structure import Members, signed
from tests.ssds.test_phase_g_7a_schema import NATIVE

UNITS = '''    [[unit]]
    id = "h"
    kind = "D3"
    scope = [{ file = "docs/h.py", symbol = "first" }, { file = "docs/h.py", symbol = "second" }]
'''
FIRST="def first():\n    return 1\n"
SECOND="def second():\n    x = 0\n    y = 0\n    z = 0\n    value = 2\n    p = 0\n    q = 0\n    return value\n"
MINE=SECOND.replace("value = 2", "value = 200")
class SymbolPlacement(Members,TestCase):
    def test_symbol_reorder(self):
        with signed(NATIVE,units=UNITS,files={"docs/h.py":FIRST+"\n\n"+SECOND},modes={"h":NATIVE}) as f:
            f.prepare(files={"docs/h.py":FIRST+"\n\n"+MINE})
            f.acceptance("h",frame=f.frame()); f.review()
            saved=f.saved_carrier()
            f.prepare_candidate("concurrent",{"docs/h.py":SECOND+"\n\n"+FIRST})
            f.review(); f.publish_change(); f.restore_carrier(saved)
            frame=f.frame()
            self.assertTrue(frame.exists,frame.structural.findings)
            self.assertFalse(frame.own_unit_moved)
            self.assertEqual(frame.candidate_view.rev("h"),frame.view.rev("h"))
            support=self.supported(f)
            self.assertTrue(support)
            self.assertTrue(all(support),support)
            print("SYMBOL_REORDER",support,frame.view.tree["docs/h.py"].data,flush=True)
            self.integrates(f)
