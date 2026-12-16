"""Prove cascata rastrello: hide frasi, passport, sospensione alias."""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from studio.services import exclusion_registry as EX
from studio.services import rastrello_cascade as RC
from studio.services import rastrello_service as RST
from studio.services.project_store import (
    empty_project,
    load_project,
    save_project,
    temporary_data_dir,
)


class TestRastrelloCascade(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory(prefix="tg_cascade_")
        self._ctx = temporary_data_dir(Path(self._tmp.name))
        self._ctx.__enter__()
        proj = empty_project()
        _scr = {
            "status": "AMMESSA_MECCANICA",
            "ok_mechanical": True,
            "reasons": [],
        }
        proj["phrases"] = [
            {
                "id": "ph_cascade_1",
                "n": 1,
                "text": "boh e mistero",
                "source": "test",
                "provenance": "test",
                "screen": dict(_scr),
            },
            {
                "id": "ph_cascade_2",
                "n": 2,
                "text": "luce e silenzio",
                "source": "test",
                "provenance": "test",
                "screen": dict(_scr),
            },
        ]
        proj["aliases"] = {
            "ph_cascade_1": {"alias": "boh nella notte", "status": "BOZZA"},
            "ph_cascade_2": {"alias": "luce nel silenzio", "status": "BOZZA"},
        }
        proj["exclusion_registry"] = []
        save_project(proj)
        EX.add_exclusion(
            object_type="forma",
            key="boh",
            reason_code="test_cascade",
            reason_text="test",
            origin="POLICY",
            rule="test",
        )

    def tearDown(self) -> None:
        self._ctx.__exit__(None, None, None)
        self._tmp.cleanup()

    def test_phrase_hidden_by_default(self) -> None:
        view = RC.list_phrases_view("", show_hidden=False)
        ids = {r.get("id") for r in view.get("rows") or []}
        self.assertNotIn("ph_cascade_1", ids)
        self.assertIn("ph_cascade_2", ids)
        self.assertGreaterEqual(view.get("hidden_n") or 0, 1)

    def test_passport_shows_phrase(self) -> None:
        g = RC.grant_passport("ph_cascade_1")
        self.assertTrue(g.get("ok"), g)
        view = RC.list_phrases_view("", show_hidden=False)
        ids = {r.get("id") for r in view.get("rows") or []}
        self.assertIn("ph_cascade_1", ids)

    def test_suspend_alias(self) -> None:
        r = RC.suspend_aliases_for_black(forms=["boh"])
        self.assertTrue(r.get("ok"), r)
        self.assertGreaterEqual(r.get("suspended") or 0, 1)
        pairs = RC.list_pairs_view("", show_hidden=False)
        ids = {row.get("id") for row in pairs.get("rows") or []}
        self.assertNotIn("ph_cascade_1", ids)
        proj = load_project()
        self.assertEqual(
            (proj.get("aliases") or {}).get("ph_cascade_1", {}).get("status"),
            "SOSPESO_BLACK",
        )

    def test_preview_confirm_flag(self) -> None:
        prev = RST.preview_rastrello(["morph_interjections"])
        self.assertTrue(prev.get("ok"), prev)
        self.assertTrue(prev.get("confirm_needed"))
        self.assertIn("Anteprima", prev.get("message") or "")

    def test_restore_form_resumes_alias(self) -> None:
        RC.suspend_aliases_for_black(forms=["boh"])
        proj = load_project()
        self.assertEqual(
            (proj.get("aliases") or {}).get("ph_cascade_1", {}).get("status"),
            "SOSPESO_BLACK",
        )
        rows = EX.list_exclusions(object_type="forma", status="ACTIVE", query="boh")
        eid = (rows.get("rows") or [{}])[0].get("id")
        self.assertTrue(eid)
        out = EX.restore_exclusion(str(eid))
        self.assertTrue(out.get("ok"), out)
        proj2 = load_project()
        st = (proj2.get("aliases") or {}).get("ph_cascade_1", {}).get("status")
        self.assertNotEqual(st, "SOSPESO_BLACK")
        self.assertGreaterEqual(
            int((out.get("cascade_resume") or {}).get("resumed") or 0), 1
        )


if __name__ == "__main__":
    unittest.main()
