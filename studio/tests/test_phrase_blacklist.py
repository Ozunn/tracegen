"""Blacklist frasi separata dal rastrello; purge nonsense deterministico."""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from studio.services import phrase_blacklist as PBL
from studio.services.project_store import (
    load_project,
    save_project,
    temporary_data_dir,
)


class TestPhraseBlacklist(unittest.TestCase):
    def test_score_v_i_tao(self) -> None:
        rs = PBL.score_phrase("V ì tao.")
        self.assertTrue(PBL.is_nonsense("V ì tao."))
        self.assertIn("short_non_autonomous", rs)

    def test_keeps_editorial_bracket(self) -> None:
        t = "Quando Fortuna vin, prendila [a] man salva, dinanti dico."
        self.assertFalse(PBL.is_nonsense(t))

    def test_keeps_ocr_long_for_fix(self) -> None:
        t = "A sera, rinverde in aureo frutto di ri cordanza"
        rs = PBL.score_phrase(t)
        self.assertIn("ocr_short", rs)
        self.assertFalse(PBL.is_nonsense(t))

    def test_purge_hard_remove(self) -> None:
        td = Path(tempfile.mkdtemp(prefix="tg_pbl_"))
        with temporary_data_dir(td):
            save_project(
                {
                    "phrases": [
                        {
                            "id": "bad1",
                            "text": "V ì tao.",
                            "screen": {"ok_mechanical": True},
                        },
                        {
                            "id": "good1",
                            "text": "Ci avviciniamo al grande in umilta.",
                            "screen": {"ok_mechanical": True},
                        },
                    ],
                    "aliases": {},
                    "pipeline": {},
                    "vocabulary": {},
                    "exclusion_registry": [],
                }
            )
            out = PBL.purge_nonsense(hard_remove=True)
            self.assertTrue(out.get("ok"))
            self.assertGreaterEqual(out.get("removed") or 0, 1)
            ids = {p["id"] for p in load_project()["phrases"]}
            self.assertNotIn("bad1", ids)
            self.assertIn("good1", ids)
            bl = PBL.blocked_ids()
            self.assertIn("bad1", bl)


if __name__ == "__main__":
    unittest.main()
