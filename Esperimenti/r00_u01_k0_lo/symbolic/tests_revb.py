"""Test Prompt 032 REV.B — entry point, preflight, 1296, morph fixture."""
from __future__ import annotations

import json
import os
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from symbolic import family_spec as FS
from symbolic.build_book import build_bundle, build_pages
from symbolic.integral_accept import integral_compatibility
from symbolic.morph_fixture import FIX_DB, FIX_MANIFEST, build_min_fixture
from symbolic.negative_fixtures import run_all_negatives
from symbolic.physical_paths import audit_all_physical
from symbolic.preflight import preflight_symbol
from symbolic.verify_trace import verify_morphosyntax, verify_trace


class TestRevB(unittest.TestCase):
    def test_fix01_wrong_path_not_replaced(self):
        r = verify_trace(
            ["meriti", "davvero", "nuove", "occasioni"],
            ["square", "rhombus", "triangle", "circle"],
        )
        self.assertEqual(r["overall_machine"], "FAIL")
        self.assertEqual(r["formal_path"]["status"], "FAIL")
        self.assertEqual(
            r["formal_path"]["got"],
            ["square", "rhombus", "triangle", "circle"],
        )

    def test_fix01_good_path_pass(self):
        r = verify_trace(
            ["meriti", "davvero", "nuove", "occasioni"],
            list(FS.SYMBOLS),
        )
        self.assertEqual(r["overall_machine"], "PASS_MACHINE")

    def test_fix01_no_path_is_linguistic(self):
        r = verify_trace(["meriti", "davvero", "nuove", "occasioni"], None)
        self.assertEqual(r["formal_path"]["status"], "UNKNOWN")
        self.assertEqual(r["overall_machine"], "PASS_LINGUISTIC")

    def test_fix02_rmax_real_pages(self):
        r = preflight_symbol(
            ["a", "b", "c", "d"],
            [["a", "b"], ["a", "c"]],
            d=2,
            r_max=1,
        )
        self.assertFalse(r["all_necessary_ok"])
        self.assertEqual(r["max_freq"], 2)
        self.assertFalse(r["checks_actual_pages"]["max_freq_le_r_max"])

    def test_fix02_positive_ok(self):
        r = preflight_symbol(
            ["a", "b", "c"],
            [["a", "b"], ["a", "c"], ["b", "c"]],
            d=2,
            r_max=2,
        )
        self.assertTrue(r["all_necessary_ok"])
        self.assertEqual(r["max_freq"], 2)

    def test_fix03_negatives(self):
        neg = run_all_negatives()
        self.assertTrue(neg["all_detected"], msg=json.dumps(neg, ensure_ascii=False)[:1200])
        by = {x["id"]: x for x in neg["negatives"]}
        self.assertFalse(by["NEG4_sparse_accept_sets"]["result"]["integral"])
        self.assertEqual(by["NEG9_symbol_order_full_verify"]["result"]["overall_machine"], "FAIL")
        self.assertNotEqual(by["NEG11_morphosyntax_empty_evidence"]["result"]["status"], "PASS")

    def test_fix04_morphosyntax_empty_not_pass(self):
        m = verify_morphosyntax(["meriti", "davvero", "nuove", "occasioni"], [])
        self.assertEqual(m["status"], "UNKNOWN")
        fake = verify_morphosyntax(
            ["meriti", "davvero", "nuove", "occasioni"],
            [{"status": "PASS"}],
        )
        self.assertNotEqual(fake["status"], "PASS")

    def test_fix04_meritano_schema_not_grammar_label(self):
        r = verify_trace(
            ["meritano", "davvero", "nuove", "occasioni"],
            list(FS.SYMBOLS),
        )
        self.assertEqual(r["overall_machine"], "FAIL")
        self.assertEqual(r["schema_lock"]["status"], "FAIL")

    def test_physical_1296(self):
        built = build_pages(FS.SEED)
        audit = audit_all_physical(built["pages"])
        self.assertEqual(audit["n_paths"], 1296)
        self.assertEqual(audit["closed_n"], 1296)
        self.assertTrue(audit["all_closed"])
        self.assertEqual(audit["dead_ends"], 0)

    def test_integral_family_accept(self):
        built = build_pages(FS.SEED)
        bundle, machine, pre = build_bundle(built)
        lex = [FS.LEXICA[s] for s in FS.SYMBOLS]
        accept = [tuple(r["words"]) for r in machine]
        ic = integral_compatibility(accept, lex)
        self.assertTrue(ic["integral"])
        self.assertEqual(len(machine), 81)
        self.assertTrue(all(r["overall_machine"] == "PASS_MACHINE" for r in machine))

    def test_morph_fixture_subset(self):
        man = build_min_fixture()
        self.assertTrue(FIX_DB.is_file())
        self.assertTrue(FIX_MANIFEST.is_file())
        self.assertEqual(man.get("license"), "CC BY-SA 2.0 / LGPL")
        os.environ["TRACEGEN_MORPH_DB"] = str(FIX_DB)
        try:
            r = verify_trace(
                ["desideri", "ancora", "diverse", "prospettive"],
                list(FS.SYMBOLS),
            )
            self.assertEqual(r["overall_machine"], "PASS_MACHINE")
        finally:
            os.environ.pop("TRACEGEN_MORPH_DB", None)


if __name__ == "__main__":
    unittest.main()
