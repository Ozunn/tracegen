"""Prove tubo corpus: OCR, merge, registry reject, certify."""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from studio.services import corpus_ocr as OCR
from studio.services import corpus_registry as REG
from studio.services import corpus_units as UNITS
from studio.services import phrase_screening as PS


class CorpusSealTests(unittest.TestCase):
    def test_ocr_fixes_tagore_artifacts(self) -> None:
        r = OCR.clean_ocr("E 1’ albero glielo concesse")
        low = r["text"].casefold()
        self.assertIn("l’albero", low.replace("'", "’"))
        self.assertNotIn("1’", r["text"])
        r2 = OCR.clean_ocr("ri spose la lampada")
        self.assertIn("rispose", r2["text"].casefold())
        self.assertNotIn("ri spose", r2["text"].casefold())

    def test_merge_incomplete_pair(self) -> None:
        merged = UNITS.merge_incomplete_units(
            [
                "La scure chiese il manico all'albero",
                "E l'albero glielo concesse",
                "I rami son radici nell'aria",
            ]
        )
        self.assertEqual(len(merged), 2)
        self.assertIn("concesse", merged[0])

    def test_screen_rejects_residual_ocr(self) -> None:
        r = PS.screen_text("E 1' albero glielo concesse")
        self.assertFalse(r.get("ok_mechanical"))
        self.assertIn("ocr_artifact", r.get("reasons") or [])

    def test_registry_rejects_leopardi(self) -> None:
        g = REG.assert_batch_eligible("leopardi_zibaldone")
        self.assertFalse(g.get("ok"))
        self.assertEqual(g.get("reason"), "policy_rejected")

    def test_registry_rejects_florio_proverbs(self) -> None:
        g = REG.assert_batch_eligible("florio_giardino_pg48530")
        self.assertFalse(g.get("ok"))


if __name__ == "__main__":
    unittest.main()
