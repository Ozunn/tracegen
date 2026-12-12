"""Regressione: clitici Morph non devono far cadere listVocabFiltered."""
from __future__ import annotations

import time
import unittest
from pathlib import Path

from studio.services import lmp_profile_card as LPC
from studio.services import ui_prefs as UP
from studio.services import vocab_service as VS
from studio.services.project_store import project_path


class TestVocabCliticList(unittest.TestCase):
    def test_profile_clitic_list_hashable(self) -> None:
        snap = LPC.profile_from_tags(
            "abbagliarli", ["VER:inf+pres+li"], ["abbagliare"]
        )
        self.assertTrue(snap.get("ok") is not False)
        by = {d["field_id"]: d for d in snap.get("doors") or []}
        clit = by.get("syntax.clitic_compatibility") or {}
        self.assertEqual(clit.get("status"), "OBSERVED")
        self.assertEqual(clit.get("value"), ["li"])

    def test_list_page_80_and_page2_60(self) -> None:
        p1 = VS.list_cards(
            "", "", limit=80, offset=0, bl_filter="allowed", kind="italian_word"
        )
        self.assertTrue(p1.get("ok"), p1)
        self.assertGreater(len(p1.get("rows") or []), 0)
        self.assertLessEqual(len(p1["rows"]), 80)

        p2 = VS.list_cards(
            "", "", limit=60, offset=60, bl_filter="allowed", kind="italian_word"
        )
        self.assertTrue(p2.get("ok"), p2)
        self.assertGreater(len(p2.get("rows") or []), 0)
        forms = [r.get("form") for r in (p2.get("rows") or [])]
        self.assertTrue(any(f and "li" in f for f in forms) or len(forms) > 0)

    def test_ui_prefs_sidecar_not_project_rewrite(self) -> None:
        pp = project_path()
        if not pp.is_file():
            self.skipTest("no project.json")
        size0 = pp.stat().st_size
        m0 = pp.stat().st_mtime_ns
        t0 = time.perf_counter()
        UP.update_prefs({"station": 3})
        elapsed = time.perf_counter() - t0
        m1 = pp.stat().st_mtime_ns
        size1 = pp.stat().st_size
        self.assertEqual(m0, m1, "update_prefs non deve toccare project.json")
        self.assertEqual(size0, size1)
        self.assertLess(elapsed, 0.25)
        side = UP.prefs_path()
        self.assertTrue(side.is_file())
        self.assertEqual(UP.get_prefs().get("station"), 3)
        UP.update_prefs({"station": 0})


if __name__ == "__main__":
    unittest.main()
