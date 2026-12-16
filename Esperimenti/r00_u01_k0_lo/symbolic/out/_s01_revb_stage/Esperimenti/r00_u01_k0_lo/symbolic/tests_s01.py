"""Test Prompt 033 / S01 REV.B."""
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
from symbolic.candidate_search import cross_check_with_family, query_role_candidates
from symbolic.expansion_s01 import incremental_one_slot, micro_gate_s01, verify_lexica_product
from symbolic.morph_fixture import FIX_DB, build_min_fixture
from symbolic.morph_lock import resolve_db
from symbolic.morph_tags import ROLE_SPECS, reading_matches_spec
from symbolic.preflight import preflight_book
from symbolic.valence_rules import check_od_frame
from symbolic.verify_trace import verify_morphosyntax, verify_trace


class TestS01RevB(unittest.TestCase):
    def test_autonomous_not_seed(self):
        q = query_role_candidates("square", mode="autonomous", max_keep=10)
        self.assertEqual(q["mode"], "autonomous")
        for c in q["candidates"]:
            self.assertNotEqual(c.get("via"), "seed_lookup")
            self.assertTrue(c.get("matched_readings"))
            self.assertTrue(
                reading_matches_spec(
                    c["matched_readings"][0]["tag"], ROLE_SPECS["square"]
                )
            )

    def test_guided_may_seed(self):
        q = query_role_candidates("square", mode="guided", max_keep=15)
        vias = {c.get("via") for c in q["candidates"]}
        self.assertTrue("seed_lookup" in vias or "tag_scan_ordered" in vias)

    def test_valence_od_frame(self):
        ok = check_od_frame("meriti")
        self.assertEqual(ok["status"], "PASS")
        bad = check_od_frame("dormi")
        self.assertEqual(bad["status"], "FAIL")
        unk = check_od_frame("zzzznotaword")
        self.assertEqual(unk["status"], "UNKNOWN")

    def test_dormi_not_full_linguistic_pass(self):
        fam = {
            "symbols": list(FS.SYMBOLS),
            "lexica": {
                "square": ["dormi"],
                "triangle": ["davvero"],
                "rhombus": ["nuove"],
                "circle": ["occasioni"],
            },
            "lock": FS.LOCK,
        }
        r = verify_trace(
            ["dormi", "davvero", "nuove", "occasioni"],
            list(FS.SYMBOLS),
            family=fam,
        )
        self.assertTrue(r.get("PASS_SCHEMA") or r.get("schema_lock", {}).get("status") == "PASS")
        self.assertEqual(r["valence"]["status"], "FAIL")
        self.assertEqual(r["overall_machine"], "FAIL")

    def test_morphosyntax_wrong_tags_not_pass(self):
        words = ["meriti", "davvero", "nuove", "occasioni"]
        fake = []
        for w, role in zip(words, FS.SYMBOLS):
            fake.append(
                {
                    "status": "PASS",
                    "symbol_role": role,
                    "form": w,
                    "word": w,
                    "readings": [{"form": w, "lemma": "x", "tag": "NOUN-M:s"}],
                    "matched": [{"form": w, "lemma": "x", "tag": "NOUN-M:s"}],
                }
            )
        m = verify_morphosyntax(words, fake, expected_roles=list(FS.SYMBOLS))
        self.assertNotEqual(m["status"], "PASS")

    def test_cross_check_no_silent_truncate(self):
        # aggiungi quarta forma incompatibile sul rombo
        base = {s: list(FS.LEXICA[s]) for s in FS.SYMBOLS}
        base["rhombus"] = list(FS.LEXICA["rhombus"]) + ["nuovi"]
        cross = cross_check_with_family("square", "ascolti", base, max_traces=400)
        # teorico = 1 * 3 * 4 * 3 = 36
        self.assertEqual(cross["combos_total_theoretical"], 36)
        self.assertEqual(cross.get("status"), "FULL")
        self.assertFalse(cross["compatible"])
        self.assertGreater(cross["fail"], 0)

    def test_cross_blocked_when_too_large(self):
        big = {s: [f"w{i}" for i in range(10)] for s in FS.SYMBOLS}
        cross = cross_check_with_family("square", "w0", big, max_traces=50)
        self.assertEqual(cross.get("status"), "BLOCKED")
        self.assertFalse(cross["compatible"])

    def test_preflight_empty(self):
        self.assertFalse(preflight_book({}, 81)["preflight_pass"])

    def test_merge_surface_before_mutate(self):
        from app.services.editorial_io import merge_editorial

        existing = [
            {
                "trace_id": "t1",
                "surface": "meriti davvero nuove occasioni",
                "S_human": "UNKNOWN",
                "overall_machine": "PASS_MACHINE",
            }
        ]
        bad = [
            {
                "trace_id": "t1",
                "surface": "SURFACE DIVERSA",
                "S_human": "S3",
            }
        ]
        # write to temp via merge with existing only in memory path:
        # merge writes disk — backup
        from app.services import editorial_io as EO
        from app.services.symbolic_experiment import OUT

        ep = OUT / "TRACES_81_EDITORIAL.jsonl"
        backup = ep.read_text(encoding="utf-8") if ep.is_file() else None
        try:
            EO.save_editorial(existing)
            rep = EO.merge_editorial(bad, existing)
            self.assertEqual(rep["accepted"], 0)
            rows = EO.load_editorial()
            self.assertEqual(rows[0]["S_human"], "UNKNOWN")
        finally:
            if backup is None:
                if ep.is_file():
                    ep.unlink()
            else:
                ep.write_text(backup, encoding="utf-8")

    def test_micro_gate_autonomous(self):
        from app.services.symbolic_experiment import current_book_hash

        h0 = current_book_hash()
        gate = micro_gate_s01()
        self.assertEqual(gate.get("mode_gate"), "autonomous")
        for s, forms in (gate.get("auto_new_per_symbol") or {}).items():
            for f in forms:
                self.assertNotIn(f, FS.LEXICA[s])
        # matched readings pertinenti
        for s, mrs in (gate.get("matched_readings") or {}).items():
            if not mrs:
                continue
            self.assertTrue(reading_matches_spec(mrs[0]["tag"], ROLE_SPECS[s]))
        self.assertEqual(current_book_hash(), h0)
        # non vendere seed come auto
        prop = gate.get("proposal") or {}
        for s in FS.SYMBOLS:
            for c in prop.get("proposed", {}).get(s) or []:
                self.assertNotEqual(c.get("via"), "seed_lookup")
                self.assertTrue(c.get("auto_discovered"))

    def test_fixture_contains_s01_forms(self):
        # offline: rebuild se DB c'e', altrimenti richiedi fixture aggiornata
        db = resolve_db()
        if db.is_file() and db.stat().st_size > 1_000_000:
            man = build_min_fixture(force=True)
            self.assertFalse(man.get("reused_existing_fixture"))
        self.assertTrue(FIX_DB.is_file())
        import sqlite3

        con = sqlite3.connect(f"file:{FIX_DB.as_posix()}?mode=ro", uri=True)
        forms = {r[0] for r in con.execute("SELECT DISTINCT form FROM morph").fetchall()}
        con.close()
        for f in ("dormi", "tavoli", "ascolti", "lentamente", "profonde", "ferite"):
            self.assertIn(f, forms, msg=f"fixture manca {f}")


if __name__ == "__main__":
    unittest.main()
