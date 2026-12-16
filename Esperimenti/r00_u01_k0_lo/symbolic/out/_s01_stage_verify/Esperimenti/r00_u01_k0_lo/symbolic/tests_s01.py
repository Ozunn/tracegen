"""Test Prompt 033 / S01 — prerequisiti + ricerca + espansione."""
from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TRACE = ROOT.parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(TRACE) not in sys.path:
    sys.path.insert(0, str(TRACE))

from symbolic import family_spec as FS
from symbolic.candidate_search import query_role_candidates
from symbolic.expansion_s01 import incremental_one_slot, micro_gate_s01, verify_lexica_product
from symbolic.morph_lock import resolve_db
from symbolic.morph_tags import parse_morph_tag, reading_matches_spec
from symbolic.preflight import preflight_book
from symbolic.tpas_valence import check_nominal_object
from symbolic.verify_trace import verify_morphosyntax, verify_trace


class TestS01(unittest.TestCase):
    def test_tpas_missing_is_unknown(self):
        r = check_nominal_object("trovi")
        self.assertEqual(r["status"], "UNKNOWN")
        self.assertTrue(r.get("experimental"))

    def test_morphosyntax_fake_roles_not_pass(self):
        fake = [
            {
                "status": "PASS",
                "symbol_role": "wrong",
                "form": w,
                "word": w,
                "matched": [],
                "readings": [],
            }
            for w in ["meriti", "davvero", "nuove", "occasioni"]
        ]
        m = verify_morphosyntax(
            ["meriti", "davvero", "nuove", "occasioni"],
            fake,
            expected_roles=list(FS.SYMBOLS),
        )
        self.assertNotEqual(m["status"], "PASS")

    def test_preflight_book_empty_reports(self):
        r = preflight_book({}, 81)
        self.assertFalse(r["preflight_pass"])

    def test_parse_lex_reports_dupes(self):
        from app.services.symbolic_experiment import parse_lex_field_report

        rep = parse_lex_field_report("meriti, meriti, desideri")
        self.assertTrue(rep["had_duplicates"])
        self.assertEqual(rep["unique"], ["meriti", "desideri"])
        self.assertIn("meriti", rep["dropped_duplicates"])

    def test_structured_tags(self):
        p = parse_morph_tag("VER:ind+pres+2+s")
        self.assertEqual(p["pos"], "VER")
        self.assertEqual(p["person"], "2")
        self.assertTrue(
            reading_matches_spec(
                "ADJ:pos+f+p",
                {"pos": "ADJ", "degree": "pos", "gender": "f", "number": "p"},
            )
        )

    def test_morphit_full_db_used(self):
        db = resolve_db()
        self.assertTrue(db.is_file())
        self.assertGreater(db.stat().st_size, 1_000_000)
        q = query_role_candidates("square", max_keep=5)
        self.assertGreater(q["metrics"]["initial"], 0)
        self.assertGreaterEqual(q["metrics"]["verified"], 1)
        forms = {c["form"] for c in q["candidates"]}
        self.assertTrue(forms - set(FS.LEXICA["square"]))

    def test_unknown_vs_incompatible(self):
        unk = verify_trace(
            ["zzzznotaword", "davvero", "nuove", "occasioni"],
            list(FS.SYMBOLS),
        )
        self.assertEqual(unk["schema_lock"]["status"], "UNKNOWN")
        bad = verify_trace(
            ["meriti", "davvero", "nuovi", "occasioni"],
            list(FS.SYMBOLS),
        )
        self.assertEqual(bad["schema_lock"]["status"], "FAIL")
        self.assertEqual(bad["overall_machine"], "FAIL")

    def test_s00_regression_pass(self):
        r = verify_trace(
            ["meriti", "davvero", "nuove", "occasioni"],
            list(FS.SYMBOLS),
        )
        self.assertEqual(r["overall_machine"], "PASS_MACHINE")

    def test_incremental_and_micro_gate(self):
        from app.services.symbolic_experiment import current_book_hash

        h0 = current_book_hash()
        one = incremental_one_slot("square", "ascolti")
        self.assertEqual(one["expanded"]["product_n"], 108)
        self.assertTrue(one["expanded"]["ok"], msg=json.dumps(one["expanded"])[:500])
        gate = micro_gate_s01()
        self.assertTrue(gate.get("auto_new_per_symbol"))
        for s, forms in gate["auto_new_per_symbol"].items():
            self.assertGreaterEqual(len(forms), 1, msg=s)
            self.assertNotIn(forms[0], FS.LEXICA[s])
        self.assertIn(gate["status"], {"PASS_MACHINE_EXPANSION", "PARTIAL"})
        if gate["status"] == "PASS_MACHINE_EXPANSION":
            self.assertEqual(gate["product"]["product_n"], 256)
            self.assertTrue(gate["product"]["ok"])
        self.assertEqual(current_book_hash(), h0)
        self.assertTrue(gate.get("current_unchanged", True) or current_book_hash() == h0)

    def test_negative_outside_fixture(self):
        # nuova parola ok + rombo incompatibile non in fixture storica NEG
        r = verify_trace(
            ["ascolti", "lentamente", "profonde", "tavoli"],
            list(FS.SYMBOLS),
            family={
                "symbols": list(FS.SYMBOLS),
                "lexica": {
                    "square": ["ascolti"],
                    "triangle": ["lentamente"],
                    "rhombus": ["profonde"],
                    "circle": ["tavoli"],
                },
                "lock": FS.LOCK,
            },
        )
        self.assertEqual(r["overall_machine"], "FAIL")
        self.assertEqual(r["schema_lock"]["status"], "FAIL")
        # specifica: NOUN-F:p assente su tavoli (NOUN-M:p)
        detail = r["schema_lock"]["details"][3]
        self.assertEqual(detail["status"], "FAIL")
        self.assertEqual(detail["failure_kind"], "schema_role_mismatch")


if __name__ == "__main__":
    unittest.main()
