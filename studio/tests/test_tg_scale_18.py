"""Centri aperti. Le prove non sono tessere da stampare."""
import json
import unittest
from pathlib import Path

from studio.services.oracle_porte_verify import judge
from studio.services.porte_contract import load_contracts

ROOT = Path(__file__).resolve().parents[2]
SENSE = {
    "A": "rispettare_distanza", "C": "invitare_a_riconoscere", "D": "custodire_ricordo",
    "E": "custodire_ricordo", "F": "apprendere_dall_esperienza", "G": "favorire_legame",
    "H": "ponderare_scelta", "K": "dare_forma_idea", "M": "oltre_il_giudizio",
    "P": "custodire_confini", "Q": "ritrovare_ascolto",
}


class OpenCenterTests(unittest.TestCase):
    def test_version_and_old_center(self):
        self.assertEqual(load_contracts()["version"], "tg-scale-16-1")
        hit = judge("Le fotografie di strada", "custodiscono", "un istante di meraviglia.", "N")
        self.assertEqual(hit["sense_id"], "custodire_ricordo")
        self.assertEqual(hit["formal"], "FORMAL_PASS")

    def test_hostile_limit_stays_typed(self):
        hit = judge("Una risposta ostile", "può rafforzare", "la fiducia reciproca.", "N")
        self.assertEqual(hit["semantic"], "SEMANTIC_TYPED_PASS")

    def test_saturated_object_fails(self):
        hit = judge("Le fotografie di strada", "riportano un messaggio", "un istante di meraviglia.", "N")
        self.assertNotEqual(hit["formal"], "FORMAL_PASS")

    def test_independent_probes(self):
        probes = json.loads((ROOT / "Esperimenti/tg_scale_18/PROVE_INDIPENDENTI.json").read_text(encoding="utf-8"))
        for row in probes["probes"]:
            hit = judge(row["parts"][0], row["parts"][1], row["parts"][2], row["structure"])
            expected = row["expected"]
            if row["id"] == "E01":
                self.assertEqual(hit["formal"], "FORMAL_UNKNOWN", row["id"])
                self.assertIn("verbo", hit.get("unknown_reasons") or [])
                continue
            if expected == "FORMAL_PASS":
                self.assertEqual(hit["formal"], "FORMAL_PASS", row["id"])
            elif expected == "NOT_FORMAL_PASS":
                self.assertNotEqual(hit["formal"], "FORMAL_PASS", row["id"])
            elif expected == "NOT_TYPED_FOR_EXPECTED_SENSE":
                typed = hit["formal"] == "FORMAL_PASS" and hit["semantic"] == "SEMANTIC_TYPED_PASS"
                self.assertFalse(typed and hit.get("sense_id") == SENSE[row["door_context"]], row["id"])
            elif expected == "KNOWN_EDITORIAL_LIMIT":
                self.assertEqual(hit["semantic"], "SEMANTIC_TYPED_PASS", row["id"])
            else:
                self.fail(row["id"])


if __name__ == "__main__":
    unittest.main()
