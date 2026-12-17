"""La reggenza di consentire resta di, e le prove avverse non entrano."""
from __future__ import annotations

import json
import unittest
from pathlib import Path

from studio.services.oracle_porte_verify import judge
from studio.services.porte_contract import load_contracts

ROOT = Path(__file__).resolve().parents[2]
PROBES = ROOT / "Esperimenti" / "tg_scale_20" / "PROVE_Q.json"
TYPED = {"QDI01", "QDI02", "QDI11", "QDI12"}


class ConsentireDiTest(unittest.TestCase):
    def test_version_stays(self) -> None:
        self.assertEqual(load_contracts()["version"], "tg-scale-16-1")

    def test_probes(self) -> None:
        rows = json.loads(PROBES.read_text(encoding="utf-8"))["direct_di"]
        self.assertEqual(len(rows), 12)
        for row in rows:
            hit = judge(*row["parts"], "NP_V_A_INF")
            typed = hit["formal"] == "FORMAL_PASS" and hit["semantic"] == "SEMANTIC_TYPED_PASS" and hit.get("sense_id") == "ritrovare_ascolto"
            if row["id"] in TYPED:
                self.assertTrue(typed, row["id"])
            else:
                self.assertFalse(typed, row["id"])


if __name__ == "__main__":
    unittest.main()
