"""TG-SCALE-11. Aggettivo anche nome, preposizione senza, controlli che restano no."""
from __future__ import annotations

import unittest

from studio.services.oracle_porte_verify import judge


class GrowthTests(unittest.TestCase):
    def test_adjective_reading_and_preposition_close(self):
        house = judge("Una casa abbandonata", "custodisce", "un nome caro.", "N")
        question = judge("Il profumo della pioggia", "custodisce", "una domanda senza risposta.", "N")
        self.assertEqual(house["semantic"], "SEMANTIC_TYPED_PASS")
        self.assertEqual(question["semantic"], "SEMANTIC_TYPED_PASS")
        self.assertFalse(house["printable"])
        self.assertIn("EDITORIAL_REVIEW", house["editorial"])

    def test_counterexamples_stay_untyped(self):
        loop = judge("Una voce distante", "custodisce", "una voce familiare.", "N")
        measure = judge("Un diario", "racchiude", "un chilometro.", "N")
        prep = judge("Una canzone", "richiama", "a un ricordo.", "N")
        number = judge("Un volto stanco", "custodiscono", "un nome caro.", "N")
        clash = judge("Le case antico", "stanno", "qui.", "N")
        self.assertEqual(loop["semantic"], "SEMANTIC_FAIL")
        self.assertNotEqual(measure["semantic"], "SEMANTIC_TYPED_PASS")
        self.assertNotEqual(prep["semantic"], "SEMANTIC_TYPED_PASS")
        self.assertNotEqual(number["semantic"], "SEMANTIC_TYPED_PASS")
        self.assertEqual(clash["agreement"], "FAIL")
