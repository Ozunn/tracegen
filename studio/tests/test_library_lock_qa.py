"""Lock Libreria + Alias + scansione residui."""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from studio.services import exclusion_registry as EX
from studio.services import identity_pool as IP
from studio.services import library_lock as LL
from studio.services import library_qa_scan as LQA
from studio.services import rastrello_cascade as RC
from studio.services.alias_service import set_locked
from studio.services.corpus_ocr import still_broken
from studio.services.project_store import (
    empty_project,
    load_project,
    save_project,
    temporary_data_dir,
)


class TestLibraryLockQa(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory(prefix="tg_liblock_")
        self._ctx = temporary_data_dir(Path(self._tmp.name))
        self._ctx.__enter__()
        proj = empty_project()
        proj["phrases"] = [
            {
                "id": "ph_good",
                "n": 1,
                "text": "I rami son radici nell'aria",
                "source": "t",
                "provenance": "t",
                "screen": {
                    "status": "AMMESSA_MECCANICA",
                    "ok_mechanical": True,
                    "reasons": [],
                },
            },
            {
                "id": "ph_black",
                "n": 2,
                "text": "boh e mistero",
                "source": "t",
                "provenance": "t",
                "screen": {
                    "status": "AMMESSA_MECCANICA",
                    "ok_mechanical": True,
                    "reasons": [],
                },
            },
            {
                "id": "ph_ocr",
                "n": 3,
                "text": "La castita deriva da esu beranza damore",
                "source": "t",
                "provenance": "t",
                "screen": {
                    "status": "AMMESSA_MECCANICA",
                    "ok_mechanical": True,
                    "reasons": [],
                },
            },
        ]
        proj["aliases"] = {
            "ph_black": {"alias": "boh nella notte", "status": "BOZZA"},
        }
        proj["exclusion_registry"] = []
        save_project(proj)
        EX.add_exclusion(
            object_type="forma",
            key="boh",
            reason_code="test",
            reason_text="test",
            origin="POLICY",
            rule="test",
        )

    def tearDown(self) -> None:
        self._ctx.__exit__(None, None, None)
        self._tmp.cleanup()

    def test_son_not_black_hit(self) -> None:
        hits = RC.text_hits("I rami son radici nell'aria")
        self.assertNotIn("son", [h.casefold() for h in hits])

    def test_punct_not_hit(self) -> None:
        # Apostrofo solo non deve colpire anche se in blacklist.
        hits = RC.text_hits("''")
        self.assertEqual(hits, [])

    def test_library_lock_shows_black_phrase(self) -> None:
        view0 = RC.list_phrases_view("", show_hidden=False)
        ids0 = {r.get("id") for r in view0.get("rows") or []}
        self.assertNotIn("ph_black", ids0)
        g = LL.grant_library_lock("ph_black")
        self.assertTrue(g.get("ok"), g)
        view1 = RC.list_phrases_view("", show_hidden=False)
        ids1 = {r.get("id") for r in view1.get("rows") or []}
        self.assertIn("ph_black", ids1)

    def test_toggle_revoke(self) -> None:
        LL.grant_library_lock("ph_black")
        r = LL.toggle_library_lock("ph_black")
        self.assertTrue(r.get("ok"), r)
        self.assertNotIn("ph_black", LL.library_locked_ids())

    def test_alias_lock_skips_suspend_and_stays_visible(self) -> None:
        set_locked("ph_black", True)
        sus = RC.suspend_aliases_for_black(forms=["boh"])
        self.assertEqual(sus.get("suspended") or 0, 0)
        pairs = RC.list_pairs_view("", show_hidden=False)
        ids = {r.get("id") for r in pairs.get("rows") or []}
        self.assertIn("ph_black", ids)
        a = (load_project().get("aliases") or {}).get("ph_black") or {}
        self.assertTrue(IP.alias_eligible_for_productive_pool(a))

    def test_ocr_residue_detected(self) -> None:
        self.assertTrue(still_broken("esu beranza d'amore"))
        fl = LQA.flag_text("La castita deriva da esu beranza damore")
        self.assertIn("ocr_residue", fl)
        scan = LQA.scan_library_residuals(persist=True)
        self.assertTrue(scan.get("ok"), scan)
        ids = {r.get("id") for r in scan.get("rows") or []}
        self.assertIn("ph_ocr", ids)

    def test_good_rami_not_flagged_as_ocr(self) -> None:
        fl = LQA.flag_text("I rami son radici nell'aria")
        self.assertEqual(fl, [])

    def test_true_ocr_splits(self) -> None:
        self.assertTrue(still_broken("mu sica dell'Eterno"))
        self.assertTrue(still_broken("ri cordanza"))
        fl = LQA.flag_text("Lo strepito irride alla mu sica dell'Eterno")
        self.assertIn("ocr_residue", fl)

    def test_visibility_modes(self) -> None:
        active = RC.list_phrases_view("", visibility="active")
        hidden = RC.list_phrases_view("", visibility="hidden")
        allv = RC.list_phrases_view("", visibility="all")
        a_ids = {r.get("id") for r in active.get("rows") or []}
        h_ids = {r.get("id") for r in hidden.get("rows") or []}
        all_ids = {r.get("id") for r in allv.get("rows") or []}
        self.assertIn("ph_good", a_ids)
        self.assertNotIn("ph_black", a_ids)
        self.assertIn("ph_black", h_ids)
        self.assertNotIn("ph_good", h_ids)
        self.assertEqual(all_ids, a_ids | h_ids)
        self.assertTrue(all(not r.get("cascade_hidden") for r in active.get("rows") or []))
        self.assertTrue(all(r.get("cascade_hidden") for r in hidden.get("rows") or []))

    def test_null_screen_residual_is_not_in_the_active_list(self) -> None:
        proj = load_project()
        proj["phrases"].append(
            {
                "id": "ph_noscreen",
                "n": 99,
                "text": "^, er 6ua vita e fuor di rischio",
                "screen": None,
            }
        )
        save_project(proj)
        active = RC.list_phrases_view("", visibility="active")
        ids = {r.get("id") for r in active.get("rows") or []}
        self.assertNotIn("ph_noscreen", ids)
        scan = LQA.scan_library_residuals(persist=False)
        row = next(r for r in scan.get("rows") or [] if r.get("id") == "ph_noscreen")
        self.assertTrue(row.get("cascade_hidden"))
        self.assertEqual(
            scan.get("visible_flagged"),
            sum(1 for r in scan.get("rows") or [] if not r.get("cascade_hidden")),
        )


if __name__ == "__main__":
    unittest.main()
