"""TG-SCALE-07. Accordo di genere, seconda accezione, incompatibilità ternaria."""
from __future__ import annotations

import unittest

from studio.services.oracle_porte_verify import judge
from studio.services.porte_contract import apply_sense, load_contracts


def _sense(contract_id: str, sense_id: str) -> dict:
    for contract in load_contracts()["contracts"]:
        if contract["id"] == contract_id:
            for sense in contract["senses"]:
                if sense["id"] == sense_id:
                    return sense
    raise AssertionError(contract_id)


class ContractTests(unittest.TestCase):
    def test_gender_agreement_is_positive_or_failed(self):
        bad_f = judge("Le case antico", "stanno", "qui.", "N")
        good_f = judge("Le case antiche", "stanno", "qui.", "N")
        bad_m = judge("Il ricordo antica", "contiene", "un errore.", "N")
        good_m = judge("Il ricordo antico", "contiene", "un errore.", "N")
        self.assertEqual(bad_f["agreement"], "FAIL")
        self.assertIn("accordo", bad_f["formal_reasons"])
        self.assertEqual(good_f["agreement"], "PASS")
        self.assertNotIn("accordo", good_f["formal_reasons"])
        self.assertEqual(bad_m["agreement"], "FAIL")
        self.assertEqual(good_m["agreement"], "PASS")
        self.assertNotEqual(good_m["semantic"], "SEMANTIC_TYPED_PASS")

    def test_form_is_not_typed_evidence(self):
        row = judge("Le fotografie di strada", "assegnano", "autentico consenso.", "N")
        self.assertEqual(row["formal"], "FORMAL_PASS")
        self.assertNotEqual(row["semantic"], "SEMANTIC_TYPED_PASS")
        self.assertFalse(row["typed"])

    def test_second_sense_is_found(self):
        row = judge("Il dubbio", "accoglie", "una domanda.", "N")
        self.assertEqual(row["sense_id"], "accogliere_domanda")
        self.assertEqual(row["semantic"], "SEMANTIC_TYPED_PASS")
        blocked = judge("Il dubbio", "accoglie", "un chilometro.", "N")
        self.assertEqual(blocked["semantic"], "SEMANTIC_FAIL")
        self.assertFalse(blocked["typed"])

    def test_three_valid_pieces_need_one_contract(self):
        sense_n = _sense("custodire_traccia", "custodire_ricordo")
        sense_d = _sense("consiglio_imperativo", "rispettare_distanza")
        self.assertTrue(apply_sense("N", sense_n, "La memoria", "custodisce", "un ricordo.") == "MATCH")
        self.assertEqual(apply_sense("D", sense_d, "Prima di rispondere,", "ascolta", "la domanda.") , "MATCH")
        mixed = judge("La memoria", "ascolta", "un ricordo.", "N")
        self.assertFalse(mixed["typed"])
        self.assertNotEqual(mixed["semantic"], "SEMANTIC_TYPED_PASS")


if __name__ == "__main__":
    unittest.main()
