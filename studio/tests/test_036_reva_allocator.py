"""036 REV.A: allocatore bilanciato, fixture 100x60, max_occ, guardian id."""
from __future__ import annotations

import unittest
from collections import Counter

from studio.services.layout_verifier import (
    reproduce_gpt_counterexample_distinct_combos,
    verify_layout,
)
from studio.services.mix_allocator import (
    abstract_fixture_gpt_100x60,
    allocate_pages,
    greedy_cap_pages,
)
from studio.services.guardian import check_snapshot_book
from studio.services.project_store import (
    write_snapshot,
    temporary_data_dir,
    load_project,
    save_project,
)
from pathlib import Path
import tempfile


class TestRevaAllocator(unittest.TestCase):
    def test_gpt_counterexample_old_generator_violates(self) -> None:
        c = reproduce_gpt_counterexample_distinct_combos()
        self.assertTrue(c["old_violates_max_occ"])
        self.assertEqual(c["old_first_count"], 26)

    def test_new_allocator_respects_max_occ_counterexample(self) -> None:
        forms = [f"f{i:02d}" for i in range(27)]
        res = allocate_pages(forms, n_pages=26, density=2, max_occ=5)
        self.assertTrue(res.get("ok"), res)
        pages = [{"page_id": f"p{i}", "forms": pg} for i, pg in enumerate(res["pages"])]
        v = verify_layout(pages, density=2, max_occ=5, n_pages_expected=26)
        self.assertTrue(v["LAYOUT_VALID"], v)
        self.assertLessEqual(v["max_freq"], 5)

    def test_abstract_fixture_100x60_independent(self) -> None:
        fx = abstract_fixture_gpt_100x60()
        self.assertTrue(fx.get("ok"), fx)
        self.assertEqual(fx["n_pages"], 100)
        self.assertEqual(fx["density"], 60)
        self.assertEqual(fx["n_forms_total"], 1200)
        self.assertEqual(fx["n_occurrences"], 6000)
        v = verify_layout(
            fx["pages"], density=60, max_occ=5, n_pages_expected=100
        )
        self.assertTrue(v["LAYOUT_VALID"], v)
        self.assertEqual(v["max_freq"], 5)
        freq: Counter[str] = Counter()
        for p in fx["pages"]:
            for f in p["forms"]:
                freq[f] += 1
        self.assertTrue(all(c == 5 for c in freq.values()))
        self.assertEqual(len(freq), 1200)

    def test_density_60_not_hard_blocked_by_allocator_api(self) -> None:
        forms = [f"e{i:03d}" for i in range(300)]
        res = allocate_pages(forms, n_pages=25, density=60, max_occ=5)
        self.assertTrue(res.get("ok"), res)
        self.assertEqual(res.get("algorithm"), "sliding_window_groups")

    def test_guardian_rejects_duplicate_page_id(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            with temporary_data_dir(root):
                pages = [
                    {
                        "page_id": "same",
                        "forms": ["a", "b"],
                        "family_id": "F",
                        "symbol": "square",
                    },
                    {
                        "page_id": "same",
                        "forms": ["c", "d"],
                        "family_id": "F",
                        "symbol": "triangle",
                    },
                ]
                snap = write_snapshot(
                    {
                        "pages": pages,
                        "pages_n": 2,
                        "mix": {"density": 2, "max_occ": 5, "n_pages": 2},
                        "book_valid": False,
                        "status": "PARTIAL",
                    }
                )
                sid = snap["snapshot_id"]
                proj = load_project()
                proj["snapshot_id"] = sid
                save_project(proj)
                g = check_snapshot_book(sid)
                self.assertFalse(g.get("ok"))
                self.assertEqual(g.get("status"), "FAIL")
                codes = {i.get("code") for i in (g.get("issues") or [])}
                self.assertIn("duplicate_page_id", codes)


if __name__ == "__main__":
    unittest.main()
