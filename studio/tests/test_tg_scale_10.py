"""TG-SCALE-10. Il participio noto entra. Quello assente dal dizionario no."""
from __future__ import annotations

import unittest

from studio.services.oracle_porte_verify import judge
from studio.services.porte_contract import load_contracts


class PatchTests(unittest.TestCase):
    def test_known_participle_types_and_the_gap_remains(self):
        self.assertEqual(load_contracts()["version"], "tg-scale-10-1")
        good = judge("Un volto intraveduto", "racchiude", "un ricordo remoto.", "N")
        gap = judge("Un volto intravisto", "custodisce", "un nome caro.", "N")
        self.assertEqual(good["semantic"], "SEMANTIC_TYPED_PASS")
        self.assertIn("EDITORIAL_REVIEW", good["editorial"])
        self.assertNotIn("EDITORIAL_CLEAR", good["editorial"])
        self.assertEqual(gap["formal"], "FORMAL_FAIL")
        self.assertNotEqual(gap["semantic"], "SEMANTIC_TYPED_PASS")
        clash = judge("Le case antico", "stanno", "qui.", "N")
        self.assertEqual(clash["agreement"], "FAIL")
