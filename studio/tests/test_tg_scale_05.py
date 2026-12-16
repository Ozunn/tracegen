"""TG-SCALE-05. Un pezzo incompleto non diventa una frase accettata."""
from __future__ import annotations

import unittest

from studio.services.oracle_porte_verify import judge


class ConstituentTests(unittest.TestCase):
    def test_printed_errors_fail_as_classes(self) -> None:
        person = judge("Le storie di famiglia", "abbiamo", "attenzione alle voci più deboli.", "N")
        subject = judge("I cambiamenti di vita ridipingono le", "abbandonano", "contributi meritevoli.", "N")
        extra = judge("La curiosità verso se stessi rivela", "vale", "il tempo delle interpretazioni altrui.", "N")
        self.assertEqual(person["formal"], "FORMAL_FAIL")
        self.assertIn("accordo", person["formal_reasons"])
        self.assertEqual(subject["formal"], "FORMAL_FAIL")
        self.assertIn("costituente", subject["formal_reasons"])
        self.assertEqual(extra["formal"], "FORMAL_FAIL")
        self.assertIn("costituente", extra["formal_reasons"])

    def test_held_out_shapes_fail_without_copying_the_examples(self) -> None:
        bare = judge("I", "restano", "una traccia.", "N")
        pair = judge("La curiosità", "rivela vale", "il tempo.", "N")
        hanging = judge("I cambiamenti", "ridipingono le", "contributi meritevoli.", "N")
        self.assertEqual(bare["formal"], "FORMAL_FAIL")
        self.assertIn("costituente", bare["formal_reasons"])
        self.assertIn("predicato", pair["formal_reasons"])
        self.assertIn("predicato", hanging["formal_reasons"])

    def test_modal_and_government_stay_distinct(self) -> None:
        modal = judge("La cura", "può proteggere", "la misura.", "N")
        plural = judge("I ricordi di partire", "restano", "la meta.", "N")
        singular = judge("I ricordi di partire", "resta", "la meta.", "N")
        bare = judge("Il coraggio", "dipende", "la volontà.", "N")
        good = judge("Il coraggio", "dipende", "dalla volontà.", "N")
        self.assertEqual(modal["formal"], "FORMAL_PASS")
        self.assertEqual(modal["lemma"], "proteggere")
        self.assertNotIn("accordo", plural["formal_reasons"])
        self.assertIn("accordo", singular["formal_reasons"])
        self.assertIn("reggenza", bare["formal_reasons"])
        self.assertNotIn("reggenza", good["formal_reasons"])
        self.assertNotIn("costituente", good["formal_reasons"])

    def test_loose_particle_and_stranded_negation_do_not_pass(self) -> None:
        stranded = judge("Il primo incontro non", "lascia", "una differenza.", "N")
        particle = judge("La distanza dagli eventi", "va", "ciò che non ritorna.", "N")
        self.assertEqual(stranded["formal"], "FORMAL_FAIL")
        self.assertIn("costituente", stranded["formal_reasons"])
        self.assertNotEqual(particle["formal"], "FORMAL_PASS")
        article = judge("Il primo incontro", "modifica", "distinguibili gli oggetti che lo compongono.", "N")
        self.assertNotEqual(article["formal"], "FORMAL_PASS")


if __name__ == "__main__":
    raise SystemExit(unittest.main(verbosity=1))
