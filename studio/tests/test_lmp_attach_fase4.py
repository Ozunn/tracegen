"""Fase 4 strato 1–2: LMP sui token; Mix esclude lmp_ready=False."""
from __future__ import annotations

import unittest

from studio.services import lmp_attach as LATT
from studio.services.mix_feasibility import pool_by_role


class TestLmpAttachFase4(unittest.TestCase):
    def test_summary_cane_ready(self) -> None:
        s = LATT.summary_from_tags("cane", ["NOUN-M:s"], ["cane"])
        self.assertTrue(s.get("lmp_ready"))
        self.assertGreaterEqual(int(s.get("lmp_observed_n") or 0), 1)
        self.assertIn("NOUN", s.get("lmp_upos") or [])

    def test_summary_empty_tags_not_ready(self) -> None:
        s = LATT.summary_from_tags("xyzzy", [], [])
        self.assertFalse(s.get("lmp_ready"))

    def test_pool_skips_not_ready(self) -> None:
        toks = [
            {
                "form": "cane",
                "role": "NOUN",
                "lmp_ready": True,
                "tags": ["NOUN-M:s"],
                "lemmas": ["cane"],
                "lmp_upos": ["NOUN"],
            },
            {"form": "boh", "role": "NOUN", "lmp_ready": False},
            {"form": "casa", "role": "NOUN"},  # pre-fase4: ammesso
        ]
        pools = pool_by_role(toks)
        forms = {t["form"] for t in pools["NOUN"]}
        self.assertIn("cane", forms)
        self.assertIn("casa", forms)
        self.assertNotIn("boh", forms)

    def test_clitic_still_ready(self) -> None:
        s = LATT.summary_from_tags(
            "abbagliarli", ["VER:inf+pres+li"], ["abbagliare"]
        )
        self.assertTrue(s.get("lmp_ready"))
        self.assertIn("VERB", s.get("lmp_upos") or [])


if __name__ == "__main__":
    unittest.main()
