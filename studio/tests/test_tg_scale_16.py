"""TG-SCALE-16. Il nucleo porta gia' i suoi argomenti. L'aggiunta non li sostituisce."""
from __future__ import annotations

import unittest

from studio.services.oracle_porte_verify import judge
from studio.services.porte_constituent import closed_circumstance
from studio.services.oracle_porte_verify import _morph, _tokens


class NewFrameTests(unittest.TestCase):
    def test_a_complete_nucleus_accepts_a_real_adjunct(self):
        good = judge("Un ponte", "può mostrare i segni del passato", "dopo molti anni.", "NP_VP_ADJ")
        self.assertEqual(good["formal"], "FORMAL_PASS")
        self.assertNotIn("accordo", good["formal_reasons"])

    def test_agreement_and_missing_argument_and_a_second_object_fail(self):
        plural = judge("Una piazza", "possono raccontare una storia", "dopo molti anni.", "NP_VP_ADJ")
        missing = judge("Una piazza", "può custodire", "anche dopo molti anni.", "NP_VP_ADJ")
        doubled = judge("Una piazza", "può mostrare i segni del passato", "una seconda storia.", "NP_VP_ADJ")
        suspended = judge("Un temporale", "può cambiare il programma di un incontro", "prima di.", "NP_VP_ADJ")
        self.assertIn("accordo", plural["formal_reasons"])
        self.assertIn("predicato", missing["formal_reasons"])
        self.assertIn("argomento", doubled["formal_reasons"])
        self.assertIn("espansione", suspended["formal_reasons"])
        self.assertFalse(plural.get("typed"))
        self.assertFalse(missing.get("typed"))

    def test_an_imperative_with_its_object_is_not_a_third_person_verb(self):
        good = judge("Dopo una giornata di lavoro,", "concediti una pausa", "senza sentirti in colpa.", "CIRC_IMP_ADJ")
        person = judge("Dopo una giornata di lavoro,", "concede una pausa", "senza sentirti in colpa.", "CIRC_IMP_ADJ")
        bare = judge("Dopo una giornata di lavoro,", "rimanda", "senza sentirti in colpa.", "CIRC_IMP_ADJ")
        tail = judge("Dopo una giornata di lavoro,", "concediti una pausa", "poi.", "CIRC_IMP_ADJ")
        self.assertNotIn("imperativo", good["formal_reasons"])
        self.assertNotIn("predicato", good["formal_reasons"])
        self.assertIn("imperativo", person["formal_reasons"])
        self.assertTrue("predicato" in bare["formal_reasons"] or "imperativo" in bare["formal_reasons"])
        self.assertIn("espansione", tail["formal_reasons"])

    def test_a_clause_with_si_and_dopo_plus_infinitive_close(self):
        self.assertTrue(closed_circumstance(_tokens("Quando due opinioni si incontrano,"), _morph))
        self.assertTrue(closed_circumstance(_tokens("Dopo aver ascoltato una storia diversa,"), _morph))
        self.assertFalse(closed_circumstance(_tokens("Quando una scelta,"), _morph))
