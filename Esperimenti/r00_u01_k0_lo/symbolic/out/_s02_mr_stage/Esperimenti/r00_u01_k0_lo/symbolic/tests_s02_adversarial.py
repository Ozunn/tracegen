"""GATE 6 — audit avversariale S02 (held-out, contaminazione, schema ignoto)."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TRACE = ROOT.parents[1]
sys.path[:0] = [str(ROOT), str(TRACE)]

from symbolic.coexistence import build_mixed_book, detect_wrong_path, PATH_A, PATH_B
from symbolic.family_contract import load_family, validate_family
from symbolic.freq_rank import compare_strategies, DOC
from symbolic.verify_trace import verify_trace
from app.services.symbolic_experiment import current_book_hash


class TestAdversarialS02(unittest.TestCase):
    def test_unknown_schema_not_pass(self) -> None:
        r = verify_trace(
            ["domani", "scoprirai", "nuove", "occasioni"],
            PATH_B,
            family={"family_id": "ALIEN", "status": "UNKNOWN", "ok": False},
        )
        self.assertEqual(r["overall_machine"], "UNKNOWN")
        self.assertFalse(r.get("PASS_FORMAL"))
        self.assertFalse(r.get("PASS_SCHEMA"))

    def test_incomplete_family_blocked(self) -> None:
        fam = {
            "family_id": "INCOMPLETE_X",
            "schema_version": "1.0",
            "symbol_path": PATH_A,
            "linguistic_roles": {},
            "lexica": {},
            "locks": {},
        }
        v = validate_family(fam)
        self.assertFalse(v["ok"])
        self.assertEqual(v["status"], "BLOCKED")

    def test_no_silent_s00_fallback_on_alien_lock(self) -> None:
        r = verify_trace(
            ["mandi", "certo", "salutari", "occasionali"],
            PATH_A,
            family={
                "family_id": "ALIEN_NO_LOCK",
                "symbols": PATH_A,
                "lexica": {},
                "lock": {},
            },
        )
        self.assertIn(r["overall_machine"], {"UNKNOWN", "FAIL", "PARTIAL"})
        self.assertNotEqual(r.get("family", {}).get("status"), "PASS")

    def test_family_contamination_detected(self) -> None:
        book = build_mixed_book()
        pages = book["pages"]
        a = next(p for p in pages if p["family_id"].startswith("S0") and p["symbol"] == "square")
        b = next(p for p in pages if p["family_id"].startswith("S02") and p["symbol"] == "rhombus")
        det = detect_wrong_path([a, b], expected_family_id=a["family_id"])
        self.assertEqual(det["status"], "FAIL")
        self.assertEqual(det["reason"], "family_contamination")

    def test_same_symbol_not_interchangeable(self) -> None:
        book = build_mixed_book()
        pages = book["pages"]
        sq_s0 = next(p for p in pages if p["family_id"].startswith("S0") and p["symbol"] == "square")
        sq_s2 = next(p for p in pages if p["family_id"].startswith("S02") and p["symbol"] == "square")
        self.assertNotEqual(sq_s0["page_id"], sq_s2["page_id"])
        self.assertNotEqual(sq_s0["family_id"], sq_s2["family_id"])

    def test_wrong_sequence_same_family(self) -> None:
        book = build_mixed_book()
        pages = [p for p in book["pages"] if p["family_id"].startswith("S02")]
        by_sym = {p["symbol"]: p for p in pages}
        # ordine errato: square, triangle, rhombus (path B vuole square,rhombus,...)
        chosen = [by_sym["square"], by_sym["triangle"], by_sym["rhombus"]]
        det = detect_wrong_path(chosen, expected_family_id=chosen[0]["family_id"])
        self.assertEqual(det["status"], "FAIL")
        self.assertEqual(det["reason"], "wrong_symbol_sequence")

    def test_s00_regression_trace(self) -> None:
        loaded = load_family("S0_SUPERVISOR_V2S_ADJFP")
        self.assertTrue(loaded.get("ok"))
        fam = loaded["verify"]
        r = verify_trace(["mandi", "certo", "salutari", "occasionali"], PATH_A, family=fam)
        self.assertIn(r["overall_machine"], {"PASS_MACHINE", "PARTIAL", "FAIL"})
        self.assertEqual((r.get("valence") or {}).get("valence_slot"), "square")

    def test_s02_valence_not_first_word(self) -> None:
        loaded = load_family("S02_ADV_VFUT_ADJ_N")
        fam = loaded["verify"]
        r = verify_trace(["domani", "scoprirai", "nuove", "occasioni"], PATH_B, family=fam)
        self.assertEqual((r.get("valence") or {}).get("valence_surface"), "scoprirai")
        self.assertNotEqual((r.get("valence") or {}).get("valence_surface"), "domani")

    def test_ranking_doc_not_corpus_freq(self) -> None:
        self.assertIn("NON frequenza corpus", DOC["paradigm_breadth"])
        cmp = compare_strategies(
            [
                {"form": "aaa", "lemma": "a", "readings_n": 1, "lemma_forms_n": 2},
                {"form": "bbb", "lemma": "b", "readings_n": 5, "lemma_forms_n": 40},
            ],
            top_n=2,
        )
        self.assertEqual(cmp["strategy_b"], "paradigm_breadth")
        self.assertIn("!= frequenza corpus", cmp["note"])

    def test_mixed_book_preserves_current(self) -> None:
        h0 = current_book_hash()
        book = build_mixed_book()
        self.assertTrue(book.get("ok"))
        self.assertFalse(book.get("id_collisions"))
        self.assertEqual(h0, current_book_hash())

    def test_held_out_weak_editorial_not_certified(self) -> None:
        """Controesempio editoriale: macchina puo' passare, qualita' resta UNKNOWN."""
        loaded = load_family("S0_SUPERVISOR_V2S_ADJFP")
        fam = loaded["verify"]
        # traccia tipica REV.C — non e' certificazione umana
        r = verify_trace(["meriti", "davvero", "nuove", "occasionali"], PATH_A, family=fam)
        self.assertEqual((r.get("semantic_editorial") or {}).get("status"), "UNKNOWN")
        self.assertFalse(r.get("CERTIFIED_BOOK"))


if __name__ == "__main__":
    unittest.main()
