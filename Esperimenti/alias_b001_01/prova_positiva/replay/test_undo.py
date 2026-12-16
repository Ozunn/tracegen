"""Real JSON store and import_lot with only view invalidation stubbed."""
import sys, types, tempfile, pathlib, unittest, copy
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'replay/store_fixture'))
view=types.ModuleType('studio.services.library_phrase_view')
view.invalidate_view_cache=lambda:None
sys.modules[view.__name__]=view
from studio.services import alias_b001_staging as S, project_store as PS
from studio.services.identity_pool import staging_pool_reason

class Undo(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        PS.set_data_dir(pathlib.Path(self.tmp.name))
        p=PS.empty_project(); p['snapshot_id']='old';p['pipeline']['P4']='ready'
        p['phrases']=[{'id':'unrelated','text':'Other record'}]
        PS.save_project(p)
        self.assertEqual(S.import_lot(ROOT/'replay/incoming')['inserted'],122)
    def tearDown(self):
        PS.set_data_dir(None); self.tmp.cleanup()
    def change(self,fn):
        p=PS.load_project();fn(p);PS.save_project(p)
    def assert_rejected_unchanged(self):
        before=PS.project_path().read_bytes(); self.assertFalse(S.undo_lot()['ok']); self.assertEqual(before,PS.project_path().read_bytes())
    def test_real_candidates_lock_veto(self):
        p=PS.load_project(); rows=p['phrases'][1:];self.assertEqual(len(rows),122)
        for r in rows:self.assertTrue(staging_pool_reason({'status':'APPROVATO','locked':True},r))
    def test_never_restore(self):
        def edit(p):
            p['snapshot_id']='newer';p['tokens']=[{'phrase_id':'unrelated'}];p['quality']['last_report']={'old':True};p['phrases'][0]['text']='Changed after import'
        self.change(edit);self.assertEqual(S.undo_lot()['removed'],122)
        PS.clear_project_cache();p=PS.load_project(); self.assertIsNone(p['snapshot_id']);self.assertEqual(p['tokens'],[]);self.assertEqual(p['phrases'],[{'id':'unrelated','text':'Changed after import'}]);self.assertEqual(p['pipeline']['P6'],'stale');self.assertIsNone(p['quality']['last_report']);self.assertFalse(p['CERTIFIED_BOOK'])
    def test_edited_candidate(self):
        self.change(lambda p:p['phrases'][1].update(text='Changed'));self.assert_rejected_unchanged()
    def test_locked_candidate(self):
        self.change(lambda p:p['phrases'][1].update(locked=True));self.assert_rejected_unchanged()
    def test_attached_alias(self):
        self.change(lambda p:p['aliases'].update({p['phrases'][1]['id']:{'status':'APPROVATO'}}));self.assert_rejected_unchanged()
    def test_approved(self):
        self.change(lambda p:p['phrases'][1].update(human_approved=True));self.assert_rejected_unchanged()
    def test_duplicate_journal(self):
        self.change(lambda p:p['alias_staging_undo']['ids'].append(p['alias_staging_undo']['ids'][0]));self.assert_rejected_unchanged()
    def test_changed_cut(self):
        self.change(lambda p:p['phrases'][1].update(parts_proposal=['a','b','c']));self.assert_rejected_unchanged()

if __name__=='__main__':unittest.main(verbosity=2)
