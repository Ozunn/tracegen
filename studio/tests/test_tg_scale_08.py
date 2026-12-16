"""TG-SCALE-08. Participio dopo il nome, testa senza genere, giro a vuoto, classe."""
from __future__ import annotations

import unittest

from studio.services.oracle_porte_verify import judge


class CasellarioTests(unittest.TestCase):
    def test_participle_and_missing_gender_can_type(self):
        letter = judge("Una lettera ingiallita", "custodisce", "una scena domestica.", "N")
        voice = judge("Una voce materna", "evoca", "un nome caro.", "N")
        self.assertEqual(letter["formal"], "FORMAL_PASS")
        self.assertEqual(letter["semantic"], "SEMANTIC_TYPED_PASS")
        self.assertEqual(voice["formal"], "FORMAL_PASS")
        self.assertEqual(voice["semantic"], "SEMANTIC_TYPED_PASS")

    def test_same_head_is_a_loop(self):
        row = judge("Una voce distante", "custodisce", "una voce familiare.", "N")
        self.assertEqual(row["semantic"], "SEMANTIC_FAIL")
        self.assertNotEqual(row["semantic"], "SEMANTIC_TYPED_PASS")

    def test_class_widening_is_measured_apart(self):
        smell = judge("Il profumo del pane", "custodisce", "un nome caro.", "N")
        song = judge("Una canzone lontana", "risveglia", "un ricordo estivo.", "N")
        self.assertEqual(smell["semantic"], "SEMANTIC_TYPED_PASS")
        self.assertEqual(song["semantic"], "SEMANTIC_TYPED_PASS")
        clash = judge("Le case antico", "stanno", "qui.", "N")
        self.assertEqual(clash["agreement"], "FAIL")
