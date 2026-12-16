"""Test S00 — unitari e integrazione leggera."""
from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from symbolic import family_spec as FS
from symbolic.build_book import build_bundle, build_pages
from symbolic.combinatorics import comb, page_set_key
from symbolic.negative_fixtures import run_all_negatives
from symbolic.preflight import preflight_symbol
from symbolic.tpas_valence import check_nominal_object, load_frames
from symbolic.verify_trace import verify_trace


class TestS00(unittest.TestCase):
    def test_comb_and_pages(self):
        self.assertEqual(comb(3, 2), 3)
        built = build_pages(FS.SEED)
        self.assertEqual(len(built["pages"]), 12)
        forms = [w for p in built["pages"] for w in p["form_set"]]
        self.assertEqual(len(forms), 24)
        # ogni forma 2 volte
        from collections import Counter

        c = Counter(forms)
        self.assertTrue(all(v == 2 for v in c.values()))
        self.assertEqual(len(c), 12)

    def test_no_duplicate_page_sets_per_symbol(self):
        built = build_pages(FS.SEED)
        for sym in FS.SYMBOLS:
            keys = [page_set_key(p["form_set"]) for p in built["pages"] if p["symbol"] == sym]
            self.assertEqual(len(keys), len(set(keys)))

    def test_product_81_machine(self):
        built = build_pages(FS.SEED)
        bundle, machine, pre = build_bundle(built)
        self.assertEqual(len(machine), 81)
        self.assertTrue(pre["preflight_pass"])
        self.assertEqual(bundle["verification"]["machine_pass_n"], 81)

    def test_jaccard_one_third(self):
        built = build_pages(FS.SEED)
        for sym in FS.SYMBOLS:
            pforms = [p["form_set"] for p in built["pages"] if p["symbol"] == sym]
            r = preflight_symbol(FS.LEXICA[sym], pforms, d=2, r_max=2)
            self.assertAlmostEqual(r["jaccard_mean"], 1.0 / 3.0, places=5)

    def test_negatives_detected(self):
        neg = run_all_negatives()
        self.assertTrue(neg["all_detected"], msg=json.dumps(neg, ensure_ascii=False)[:800])

    def test_polysemy_does_not_invalidate(self):
        # desideri ha anche NOUN, ma lettura V.2s presente
        r = verify_trace(
            ["desideri", "ancora", "diverse", "prospettive"],
            list(FS.SYMBOLS),
        )
        self.assertEqual(r["overall_machine"], "PASS_MACHINE")

    def test_tpas_https_subset_loaded(self):
        frames = load_frames()
        meta = frames.get("meta") or {}
        self.assertEqual(meta.get("license_status"), "LICENSE_UNKNOWN")
        self.assertEqual(meta.get("license"), "LICENSE_UNKNOWN")
        url = str(meta.get("secure_download_url") or "")
        self.assertTrue(url.startswith("https://"))
        for form in FS.LEXICA["square"]:
            r = check_nominal_object(form)
            self.assertEqual(r["status"], "PASS", msg=form)
            self.assertTrue(r.get("allows_nominal_object"))
            self.assertTrue(r.get("not_semantic_pass"))
        bad = check_nominal_object("mangia")
        self.assertEqual(bad["status"], "UNKNOWN")
        self.assertTrue(bad.get("experimental"))


if __name__ == "__main__":
    unittest.main()
