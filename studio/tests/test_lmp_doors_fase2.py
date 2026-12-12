"""Prove empiriche mappa porte LMP (fase 2)."""
from __future__ import annotations

import unittest

from studio.services import lmp_doors as LD


class TestLmpDoorsFase2(unittest.TestCase):
    def test_core_loads_173(self) -> None:
        s = LD.door_summary()
        self.assertTrue(s.get("ok"), s)
        self.assertEqual(s.get("fields_registry_n"), 173)
        self.assertEqual(s.get("doors_n"), 173)
        self.assertGreaterEqual(s.get("day1_mix_n") or 0, 20)

    def test_mix_only_subset(self) -> None:
        all_d = LD.list_doors()
        mix = LD.list_doors(mix_only=True)
        self.assertTrue(all_d.get("ok"))
        self.assertTrue(mix.get("ok"))
        self.assertEqual(all_d.get("n"), 173)
        self.assertLess(mix.get("n"), all_d.get("n"))
        for row in mix.get("rows") or []:
            self.assertIn(
                row["door_class"],
                {
                    "DOOR_HARD_OBSERVABLE",
                    "DOOR_HARD_PARTIAL",
                    "DOOR_HARD_APPLICABLE",
                    "DOOR_HARD_WHEN_VALIDATED",
                },
            )

    def test_observable_gender_present(self) -> None:
        r = LD.list_doors(query="morphology.gender")
        self.assertGreaterEqual(r.get("n") or 0, 1)
        row = (r.get("rows") or [])[0]
        self.assertEqual(row["field_id"], "morphology.gender")
        self.assertEqual(row["door_class"], "DOOR_HARD_OBSERVABLE")
        self.assertEqual(row["observe_path"], "morph_map")

    def test_zipf_is_soft(self) -> None:
        r = LD.list_doors(query="usage.zipf_frequency")
        self.assertEqual((r.get("rows") or [])[0]["door_class"], "SOFT_PREFERENCE")

    def test_theme_is_policy_qualita(self) -> None:
        r = LD.list_doors(query="editorial.theme_ids")
        row = (r.get("rows") or [])[0]
        self.assertEqual(row["door_class"], "POLICY")
        self.assertIn("Qualita", row.get("consumer_station") or "")


if __name__ == "__main__":
    unittest.main()
