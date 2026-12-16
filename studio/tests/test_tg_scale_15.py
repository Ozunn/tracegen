"""TG-SCALE-15. Una circostanza tronca non passa. Una clausola chiusa si'."""
from __future__ import annotations

import unittest

from studio.services.oracle_porte_verify import _morph, _tokens, judge
from studio.services.porte_constituent import closed_circumstance
from studio.services.porte_contract import _verb_person


class CircumstanceClosureTests(unittest.TestCase):
    def test_a_truncated_clause_does_not_pass_for_the_first_word(self):
        self.assertFalse(closed_circumstance(_tokens("Quando una scelta,"), _morph))
        self.assertTrue(closed_circumstance(_tokens("Quando un ricordo ritorna,"), _morph))
        self.assertTrue(closed_circumstance(_tokens("Dopo una lunga attesa,"), _morph))

    def test_indicative_wins_over_an_imperative_homograph(self):
        self.assertEqual(_verb_person(_tokens("aiuta a"), _morph), "3")
        good = judge("Una passeggiata in solitudine", "aiuta a", "ascoltare i propri desideri.", "NP_V_A_INF")
        bad = judge("Le passeggiate", "aiuta a", "ascoltare i propri desideri.", "NP_V_A_INF")
        self.assertNotIn("accordo", good.get("formal_reasons") or [])
        self.assertEqual(good["formal"], "FORMAL_PASS")
        self.assertIn("accordo", bad.get("formal_reasons") or [])

    def test_a_bare_predication_and_a_truncated_circumstance_stay_out(self):
        from studio.services.porte_constituent import closed_predication
        self.assertFalse(closed_predication(_tokens("può suggerire."), _morph, articulated=True))
        self.assertTrue(closed_predication(_tokens("può attirare l'attenzione."), _morph, articulated=True))
        truncated = judge("Quando una scelta,", "valuta", "i costi reali.", "D")
        self.assertIn("circostanza", truncated.get("formal_reasons") or [])
        self.assertFalse(truncated.get("typed"))
