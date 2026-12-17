"""L'indizio storico non certifica e non blocca. La versione del contratto resta."""
from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "Esperimenti" / "tg_scale_22"))
sys.path.insert(0, str(ROOT / "Esperimenti" / "tg_scale_17"))

from scale22_common import FROZEN, KIND, attempt_slots, close, good
from studio.services.oracle_porte_verify import judge
from studio.services.porte_contract import load_contracts

SPIKE = ROOT / "Esperimenti" / "tg_scale_22" / "evidence" / "SPIKE.json"


class Scale22RuleTest(unittest.TestCase):
    def test_version_stays(self) -> None:
        self.assertEqual(load_contracts()["version"], "tg-scale-16-1")

    def test_hint_orders_and_never_drops(self) -> None:
        hinted = attempt_slots({"NP_V_OBJ"}, {0})
        empty = attempt_slots(set(), set())
        self.assertEqual(len(hinted), 66)
        self.assertEqual({tuple(item) for item in hinted}, {tuple(item) for item in empty})
        letters = [door for door, _index in hinted]
        self.assertLess(letters.index("E"), letters.index("A"))
        for letter in FROZEN:
            self.assertNotIn(letter, letters)
        roles = [index for door, index in attempt_slots(set(), {2}) if door == "Q"]
        self.assertEqual(roles, [2, 0, 1])

    def test_near_variant_is_one_or_two_words(self) -> None:
        self.assertTrue(close("Una rinuncia fatta per amore", "Una rinuncia per amore"))
        self.assertFalse(close("il silenzio del mattino", "una porta chiusa"))

    def test_open_doors_cover_every_structure(self) -> None:
        seen = {door for door, _index in attempt_slots(set(), set())}
        self.assertEqual(seen, {letter for letter in KIND if letter not in FROZEN})

    def test_spike_when_present(self) -> None:
        if not SPIKE.is_file():
            self.skipTest("spike locale assente")
        spike = json.loads(SPIKE.read_text(encoding="utf-8"))
        self.assertEqual(spike["hint_np"]["slots"], 66)
        self.assertEqual(spike["hint_vuoto"]["slots"], 66)
        good_row = spike.get("compatibile")
        if good_row:
            hit = judge(*good_row["parts"], good_row["structure"])
            self.assertTrue(good(hit, good_row["sense"], good_row["structure"]))
        bad = spike.get("incompatibile")
        if bad:
            self.assertNotEqual(bad["cause"], "")
        multi = spike.get("multi")
        if multi:
            self.assertGreater(multi["role_hits"], len(multi["doors"]))


if __name__ == "__main__":
    unittest.main()
