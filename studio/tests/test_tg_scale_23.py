"""La copia di revisione non cambia il giudice del libro vivo."""
from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "Esperimenti" / "tg_scale_23"))

from scale23_guard import label
from studio.services.oracle_porte_verify import judge
from studio.services.porte_contract import load_contracts


class Scale23GuardTest(unittest.TestCase):
    def test_version_and_bare_consentire_stay(self) -> None:
        self.assertEqual(load_contracts()["version"], "tg-scale-16-1")
        hit = judge("Una passeggiata in solitudine", "ci consente a", "ascoltare i propri desideri.", "NP_V_A_INF")
        self.assertNotEqual(hit.get("semantic"), "SEMANTIC_TYPED_PASS")

    def test_three_labels_stay_distinct(self) -> None:
        passed = {"formal": "FORMAL_PASS", "semantic": "SEMANTIC_TYPED_PASS", "sense_id": "s", "printable": False, "agreement": "PASS", "editorial": ["EDITORIAL_REVIEW"]}
        failed = {"formal": "FORMAL_FAIL", "semantic": "SEMANTIC_FAIL", "sense_id": "s", "printable": False, "editorial": ["EDITORIAL_REVIEW"]}
        self.assertEqual(label(passed, "QUARANTENA_PROPOSTA", "s", "D"), "QUARANTINE_PROPOSED")
        self.assertEqual(label(passed, "REVISIONE_CONTESTUALE", "s", "D"), "EDITORIAL_REVIEW")
        self.assertEqual(label(failed, "QUARANTENA_PROPOSTA", "s", "D"), "FORMAL_FAIL")

    def test_recorded_controls_keep_their_bucket(self) -> None:
        path = ROOT / "Esperimenti/tg_scale_23/evidence/TEST_CONTROESEMPI.json"
        if not path.is_file():
            self.skipTest("controesempi non ancora eseguiti")
        rows = json.loads(path.read_text(encoding="utf-8"))["rows"]
        self.assertEqual(len(rows), 21)
        self.assertTrue(all(row["judge_pass"] for row in rows if row["bucket"] == "positive"))
        self.assertEqual(sum(row["bucket"] == "negative" for row in rows), 11)


if __name__ == "__main__":
    unittest.main()
