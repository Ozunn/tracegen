"""GATE 0 consolidamento S01 + smoke S02 multifamiglia."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TRACE = ROOT.parents[1]
sys.path[:0] = [str(ROOT), str(TRACE)]

from symbolic.candidate_search import cross_check_with_family
from symbolic.coexistence import build_mixed_book, detect_wrong_path
from symbolic.expansion_s01 import micro_gate_s01
from symbolic.family_contract import load_family, validate_family
from symbolic.freq_rank import stratified_prefixes
from symbolic.morph_fixture import FIX_DB, build_min_fixture
from symbolic import family_spec as FS
from symbolic.verify_trace import verify_trace
from app.services.symbolic_experiment import current_book_hash


class TestGate0(unittest.TestCase):
    def test_cancel_no_crash_no_commit(self):
        out = ROOT / "symbolic" / "out"
        files = [
            out / "S01_EXPANSION_REPORT.json",
            out / "S01_EXPERIMENTAL_PAGES.json",
            out / "TRACES_S01_EDITORIAL.jsonl",
        ]
        before = {p: (p.read_bytes() if p.is_file() else None) for p in files}
        h0 = current_book_hash()
        r = micro_gate_s01(cancel_flag=[True])
        self.assertEqual(r["status"], "CANCELLED")
        self.assertFalse(r.get("committed"))
        after = {p: (p.read_bytes() if p.is_file() else None) for p in files}
        self.assertEqual(before, after)
        self.assertEqual(h0, current_book_hash())

    def test_cancel_during_propose(self):
        from symbolic.expansion_s01 import propose_expansion

        r = propose_expansion(cancel_flag=[True])
        self.assertEqual(r["status"], "CANCELLED")
        self.assertEqual(set(r["proposed"].keys()), set(FS.SYMBOLS))

    def test_fixture_has_balli(self):
        db = Path(__file__).resolve().parents[1] / "p3c" / "data" / "morphit_048.sqlite"
        if db.is_file() and db.stat().st_size > 1_000_000:
            build_min_fixture(force=True)
        self.assertTrue(FIX_DB.is_file())
        import sqlite3

        con = sqlite3.connect(f"file:{FIX_DB.as_posix()}?mode=ro", uri=True)
        forms = {r[0] for r in con.execute("SELECT DISTINCT form FROM morph").fetchall()}
        con.close()
        self.assertIn("balli", forms)

    def test_balli_compatible_false_with_unknown_valence(self):
        cross = cross_check_with_family("square", "balli", FS.LEXICA)
        if cross.get("status") == "FULL":
            self.assertFalse(cross["compatible"])
            self.assertTrue(cross.get("compatible_machine"))
            self.assertGreater(cross.get("unknown_valence_traces") or 0, 0)

    def test_stratified_all_letters(self):
        prefs = stratified_prefixes(26)
        self.assertEqual(len(prefs), 26)
        self.assertIn("b", prefs)
        self.assertIn("z", prefs)


class TestS02Smoke(unittest.TestCase):
    def test_unknown_family_blocked(self):
        r = verify_trace(
            ["a", "b", "c", "d"],
            ["square", "triangle", "rhombus", "circle"],
            family={"ok": False, "status": "UNKNOWN", "family_id": "NOPE"},
        )
        self.assertEqual(r["overall_machine"], "UNKNOWN")
        self.assertFalse(r.get("PASS_SCHEMA"))

    def test_s02_family_trace(self):
        loaded = load_family("S02_ADV_VFUT_ADJ_N")
        self.assertTrue(loaded.get("ok"), msg=loaded)
        fam = loaded["verify"]
        words = ["domani", "scoprirai", "nuove", "occasioni"]
        path = fam["symbols"]
        r = verify_trace(words, path, family=fam)
        self.assertEqual((r.get("valence") or {}).get("valence_slot"), "rhombus")
        self.assertIn(r.get("overall_machine"), {"PASS_MACHINE", "PARTIAL", "FAIL"})
        # valenza sul verbo futuro, non su ADV
        self.assertEqual((r.get("valence") or {}).get("valence_surface"), "scoprirai")

    def test_mixed_book(self):
        h0 = current_book_hash()
        book = build_mixed_book()
        self.assertTrue(book.get("ok"), msg=book)
        self.assertGreaterEqual(book.get("pages_n") or 0, 8)
        self.assertEqual(h0, current_book_hash())
        # contaminazione
        pages = book["pages"]
        a = next(p for p in pages if p["family_id"].startswith("S0") and p["symbol"] == "square")
        b = next(p for p in pages if p["family_id"].startswith("S02") and p["symbol"] == "rhombus")
        det = detect_wrong_path([a, b], expected_family_id=a["family_id"])
        self.assertEqual(det["status"], "FAIL")


if __name__ == "__main__":
    unittest.main()
