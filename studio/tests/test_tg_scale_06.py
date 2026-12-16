"""I 38 testimoni misurano una proprieta' ciascuno. Non sono una lista di divieti."""
from __future__ import annotations

import json
import unittest
from pathlib import Path

from studio.services.oracle_porte_verify import judge
from studio.services.porte_traits import property_result

WITNESSES = Path(__file__).resolve().parents[2] / "Esperimenti" / "tg_scale_06" / "TRACEGEN_D03_TESTIMONI_GPT.json"


class WitnessPropertyTests(unittest.TestCase):
    def test_every_attached_witness_matches_its_property(self) -> None:
        payload = json.loads(WITNESSES.read_text(encoding="utf-8"))
        missed = []
        for row in payload["witnesses"]:
            judged = judge(row["parts"][0], row["parts"][1], row["parts"][2], row["structure"])
            got = property_result(judged, row)
            if got != row["expected"]:
                missed.append((row["id"], row["expected"], got, judged["formal"], judged["semantic"]))
        self.assertEqual(missed, [])


if __name__ == "__main__":
    raise SystemExit(unittest.main(verbosity=1))
