"""Otto prove di undo sul sorgente vivo, in uno store temporaneo."""
import pathlib
import sys
import tempfile
import unittest

TRACE = pathlib.Path(__file__).resolve().parents[4]
INCOMING = pathlib.Path(__file__).resolve().parents[1] / "replay" / "incoming"
sys.path.insert(0, str(TRACE))

from studio.services import alias_b001_staging as S
from studio.services import project_store as PS
from studio.services.identity_pool import staging_pool_reason


class UndoLive(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        PS.set_data_dir(pathlib.Path(self.tmp.name))
        project = PS.empty_project()
        project["snapshot_id"] = "old"
        project["pipeline"]["P4"] = "ready"
        project["phrases"] = [{"id": "unrelated", "text": "Other record"}]
        PS.save_project(project)
        self.assertEqual(S.import_lot(INCOMING)["inserted"], 122)

    def tearDown(self):
        PS.set_data_dir(None)
        self.tmp.cleanup()

    def change(self, fn):
        project = PS.load_project()
        fn(project)
        PS.save_project(project)

    def assert_rejected_unchanged(self):
        before = PS.project_path().read_bytes()
        self.assertFalse(S.undo_lot()["ok"])
        self.assertEqual(before, PS.project_path().read_bytes())

    def test_real_candidates_lock_veto(self):
        project = PS.load_project()
        rows = project["phrases"][1:]
        self.assertEqual(len(rows), 122)
        for row in rows:
            self.assertTrue(staging_pool_reason({"status": "APPROVATO", "locked": True}, row))

    def test_never_restore(self):
        def edit(project):
            project["snapshot_id"] = "newer"
            project["tokens"] = [{"phrase_id": "unrelated"}]
            project["quality"]["last_report"] = {"old": True}
            project["phrases"][0]["text"] = "Changed after import"

        self.change(edit)
        self.assertEqual(S.undo_lot()["removed"], 122)
        PS.clear_project_cache()
        project = PS.load_project()
        self.assertIsNone(project["snapshot_id"])
        self.assertEqual(project["tokens"], [])
        self.assertEqual(project["phrases"], [{"id": "unrelated", "text": "Changed after import"}])
        self.assertEqual(project["pipeline"]["P6"], "stale")
        self.assertIsNone(project["quality"]["last_report"])
        self.assertFalse(project["CERTIFIED_BOOK"])

    def test_edited_candidate(self):
        self.change(lambda project: project["phrases"][1].update(text="Changed"))
        self.assert_rejected_unchanged()

    def test_locked_candidate(self):
        self.change(lambda project: project["phrases"][1].update(locked=True))
        self.assert_rejected_unchanged()

    def test_attached_alias(self):
        self.change(lambda project: project["aliases"].update({project["phrases"][1]["id"]: {"status": "APPROVATO"}}))
        self.assert_rejected_unchanged()

    def test_approved(self):
        self.change(lambda project: project["phrases"][1].update(human_approved=True))
        self.assert_rejected_unchanged()

    def test_duplicate_journal(self):
        self.change(lambda project: project["alias_staging_undo"]["ids"].append(project["alias_staging_undo"]["ids"][0]))
        self.assert_rejected_unchanged()

    def test_changed_cut(self):
        self.change(lambda project: project["phrases"][1].update(parts_proposal=["a", "b", "c"]))
        self.assert_rejected_unchanged()


if __name__ == "__main__":
    unittest.main(verbosity=2)
