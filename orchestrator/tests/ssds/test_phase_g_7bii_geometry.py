"""7b-ii slice 1 T5/T15/T28: exact retained geometry before approval."""
from unittest import TestCase
from ._unit_cutover_fixture import NativeUnit, fixture
from .test_phase_g_7a_schema import NATIVE


class Geometry(TestCase):
    def test_t5_leaf_and_subject_demotion(self):
        leaf_initial=NativeUnit.INITIAL[:NativeUnit.INITIAL.index('    [[unit]]\n    id = "u"')] + NativeUnit.INITIAL[NativeUnit.INITIAL.rindex('[[unit]]'):]
        leaf_initial=leaf_initial.replace('part_of = "s1"\n    role = "composite"','part_of = "s1"')
        leaf_moved=leaf_initial.replace('scope = [{ prefix = "pkg/" }]','scope = [{ file = "pkg/a.py" }]').replace(
            'part_of = "s1"','part_of = "s2"').replace('scope = [{ file = "theory.md" }]',
            'scope = [{ file = "theory.md" }, { prefix = "pkg/sub/" }]')
        # A demoted subject preserves its own declared scope; destination expands.
        demoted=NativeUnit.INITIAL.replace('id = "s1"\n    kind = "D3"','id = "s1"\n    part_of = "s2"\n    subject = false').replace(
            'scope = [{ file = "theory.md" }]','scope = [{ file = "theory.md" }, { prefix = "pkg/" }]')
        for initial,moved,root in ((leaf_initial,leaf_moved,'p'),(NativeUnit.INITIAL,demoted,'s1')):
            class Case(NativeUnit):
                INITIAL=initial
                MOVED=moved
            with self.subTest(root=root),fixture(Case) as f:
                frame=f.prepare()
                self.assertEqual(tuple(frame.structural.mode_moves[0]),(root,))
                self.assertTrue(frame.exists)
                f.cutover(f.cutover_record(unit=root))
                self.assertEqual(f.state().view.structure.subj(root),'s1')

    def test_t5_replacements_extent_and_domain_cannot_impersonate_root(self):
        invalid=(NativeUnit.MOVED.replace('id = "p"','id = "replacement"').replace('part_of = "p"','part_of = "replacement"'),
                 NativeUnit.MOVED.replace('scope = [{ prefix = "pkg/sub/" }]','scope = [{ file = "pkg/sub/u.py" }]'),
                 NativeUnit.MOVED.replace('id = "s2"\nkind = "D3"','id = "s2"\nkind = "D2"'),
                 NativeUnit.MOVED.replace('part_of = "s2"','part_of = "missing"'))
        for index,moved in enumerate(invalid):
            class Case(NativeUnit):
                MOVED=moved
            with self.subTest(moved=moved),fixture(Case) as f:
                code=('STRUCT_MODE_MIXED','STRUCT_MODE_MIXED','SCHEMA_UNSUPPORTED','STRUCT_MEMBERSHIP')[index]
                with self.assertRaisesRegex(AssertionError,code):
                    f.prepare()
                frame=f.frame()
                self.assertEqual(frame.no_frame,'ill-formed')
                self.assertIn(code,{finding.code for finding in frame.structural.findings})
                self.assertNotIn('p',frame.structural.mode_moves[0])

    def test_t28_existing_native_destination_only(self):
        class NonNative(NativeUnit):
            MODES={**NativeUnit.MODES,'s2':NativeUnit.MODES['s1']}
        with fixture(NonNative) as f:
            frame=f.prepare()
            self.assertFalse(frame.structural.mode_moves[0])
            f.assert_refused('REF_TARGET',f.cutover_record())
        class NewDestination(NativeUnit):
            INITIAL=NativeUnit.INITIAL[:NativeUnit.INITIAL.rindex('[[unit]]')]
            MODES={k:v for k,v in NativeUnit.MODES.items() if k != 's2'}
        with fixture(NewDestination) as f:
            # The destination is introduced together with the import; it cannot
            # inherit a native genesis row absent from the effective subjects.
            with self.assertRaisesRegex(AssertionError,'STRUCT_MODE_MIXED'):
                f.prepare()
            frame=f.frame()
            self.assertEqual(frame.no_frame,'ill-formed')
            self.assertIn('STRUCT_MODE_MIXED',{finding.code for finding in frame.structural.findings})
            self.assertFalse(frame.structural.mode_moves[0])
