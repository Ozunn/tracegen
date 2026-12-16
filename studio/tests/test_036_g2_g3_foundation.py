"""Gate fondativi 036: screening libreria + stop cancellazione-as-alias + A5."""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from studio.services import alias_service as AS
from studio.services import exclusion_registry as ER
from studio.services import kdp_layout as KDP
from studio.services import phrase_screening as PS
from studio.services.project_store import empty_project, save_project, temporary_data_dir


class Test036Foundation(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory(prefix="tg036_")
        self._ctx = temporary_data_dir(Path(self._tmp.name))
        self._ctx.__enter__()
        proj = empty_project()
        proj["phrases"] = [
            {
                "id": "ph_ok",
                "text": "La pazienza apre uno spazio dove il dolore puo trasformarsi.",
                "source": "test",
            },
            {
                "id": "ph_bad",
                "text": "Il Buddha disse: 1.4.",
                "source": "sutta_header",
            },
            {
                "id": "ph_head",
                "text": "Sutta Nipata — Indice",
                "source": "meta",
            },
        ]
        save_project(proj)

    def tearDown(self) -> None:
        self._ctx.__exit__(None, None, None)
        self._tmp.cleanup()

    def test_screening_quarantine_headers(self) -> None:
        r = PS.screen_all_phrases(persist=True)
        self.assertTrue(r.get("ok"))
        self.assertEqual(r["counts"].get("QUARANTENA"), 2)
        self.assertEqual(r["counts"].get("AMMESSA_MECCANICA"), 1)

    def test_g3_no_deletion_rewrite(self) -> None:
        src = "Cio che appare chiuso puo ancora aprirsi se lo sguardo cambia"
        # versione con accenti come nel mandato
        src = "Ciò che appare chiuso può ancora aprirsi se lo sguardo cambia"
        legacy = AS.legacy_deletion_preview(src)
        self.assertEqual(legacy.get("alias"), "Ciò ancora sguardo cambia")
        cur = AS.conservative_simplify(src)
        self.assertEqual(cur.get("alias"), "")
        self.assertEqual(cur.get("reason"), "semantic_rewrite_required")
        self.assertEqual(cur.get("legacy_deletion_preview"), "Ciò ancora sguardo cambia")

    def test_a5_preset(self) -> None:
        ids = [p["id"] for p in KDP.list_presets()["presets"]]
        self.assertIn("kdp_a5", ids)
        b = KDP.estimate_budget("kdp_a5", 100)
        self.assertTrue(b.get("ok"))
        self.assertAlmostEqual(float(b["trim_in"]["w"]), 5.83, places=2)
        self.assertAlmostEqual(float(b["trim_in"]["h"]), 8.27, places=2)

    def test_exclusion_add_restore(self) -> None:
        a = ER.add_exclusion(
            object_type="forma",
            key="ombra",
            reason_code="manual_test",
            persist=True,
        )
        self.assertTrue(a.get("ok"))
        eid = a["row"]["id"]
        self.assertIn("ombra", ER.active_form_keys())
        r = ER.restore_exclusion(eid, persist=True)
        self.assertTrue(r.get("ok"))
        self.assertNotIn("ombra", ER.active_form_keys())


if __name__ == "__main__":
    unittest.main()
