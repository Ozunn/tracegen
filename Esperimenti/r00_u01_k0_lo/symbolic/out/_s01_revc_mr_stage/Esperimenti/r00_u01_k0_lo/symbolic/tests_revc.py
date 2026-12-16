"""Test Prompt 032 REV.C — laboratorio onesto, morphosyntax, fixture, T-PAS."""
from __future__ import annotations

import json
import os
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TRACE = ROOT.parents[1]  # .../Tracegen
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(TRACE) not in sys.path:
    sys.path.insert(0, str(TRACE))

from symbolic import family_spec as FS
from symbolic.morph_fixture import FIX_DB, FIX_MANIFEST, build_min_fixture, fixture_ready
from symbolic.negative_fixtures import run_all_negatives
from symbolic.preflight import preflight_symbol
from symbolic.tpas_valence import check_nominal_object, load_frames
from symbolic.verify_trace import verify_morphosyntax, verify_trace


class TestRevC(unittest.TestCase):
    def test_morphosyntax_fake_pass_not_pass(self):
        m = verify_morphosyntax(
            ["meriti", "davvero", "nuove", "occasioni"],
            [{"status": "PASS"}],
        )
        self.assertNotEqual(m["status"], "PASS")
        self.assertEqual(m["status"], "UNKNOWN")

    def test_partial_wrong_path_is_fail(self):
        r = verify_trace(["meriti", "davvero"], ["square", "rhombus"])
        self.assertEqual(r["formal_path"]["status"], "FAIL")
        self.assertEqual(r["overall_machine"], "FAIL")

    def test_explicit_family_lexicon(self):
        fam = {
            "symbols": list(FS.SYMBOLS),
            "lexica": {
                "square": ["meriti"],
                "triangle": ["davvero"],
                "rhombus": ["nuove"],
                "circle": ["occasioni"],
            },
            "lock": FS.LOCK,
        }
        bad = verify_trace(
            ["desideri", "davvero", "nuove", "occasioni"],
            list(FS.SYMBOLS),
            family=fam,
        )
        self.assertEqual(bad["family"]["status"], "FAIL")
        self.assertEqual(bad["overall_machine"], "FAIL")

    def test_lab_negative_not_ok(self):
        from app.services import symbolic_experiment as SX

        neg = SX.verify_experiment(SX.NEG_PRESET, d=2, r_max=2)
        self.assertFalse(neg["ok"])
        self.assertGreater(neg["counts"]["FAIL"], 0)
        self.assertTrue(neg["counterexamples"])
        self.assertTrue(neg["current_unchanged"])
        self.assertEqual(neg["verification_mode"], "FULL")
        self.assertFalse((neg.get("integral_formal") or {}).get("linguistic_proof", True))

    def test_lab_positive_ok(self):
        from app.services import symbolic_experiment as SX

        pos = SX.verify_experiment(SX.POS_PRESET, d=2, r_max=2)
        self.assertTrue(pos["ok"], msg=pos.get("human"))
        self.assertEqual(pos["counts"]["FAIL"], 0)
        self.assertEqual(pos["counts"]["PASS"], 81)
        self.assertTrue(pos["current_unchanged"])

    def test_negatives_level_specific(self):
        neg = run_all_negatives()
        self.assertTrue(neg["all_detected"], msg=json.dumps(neg, ensure_ascii=False)[:1500])
        by = {x["id"]: x for x in neg["negatives"]}
        self.assertEqual(by["NEG1_agreement_schema"]["got"], "FAIL")
        self.assertEqual(by["NEG9_symbol_order_full_verify"]["got"], "FAIL")
        self.assertEqual(by["NEG11_morphosyntax_empty_evidence"]["result"]["status"], "UNKNOWN")
        self.assertNotEqual(by["NEG12_morphosyntax_fake_pass"]["result"]["status"], "PASS")
        self.assertTrue(by["NEG15_partial_wrong_path_fail"]["detected"])

    def test_preflight_distinct_n_and_empty_pages(self):
        r = preflight_symbol(["a", "a", "b"], [["a", "b"]], d=2, r_max=2)
        self.assertEqual(r["N"], 2)
        self.assertGreater(r["duplicate_vocab_entries"], 0)
        empty = preflight_symbol(["a", "b", "c"], [], d=2, r_max=2)
        self.assertFalse(empty["all_necessary_ok"])

    def test_fixture_minimal_without_delete(self):
        self.assertTrue(fixture_ready())
        before = FIX_DB.read_bytes()
        man = build_min_fixture(src_db=Path("Z:/no/such/morphit.sqlite"))
        self.assertTrue(man.get("reused_existing_fixture"))
        self.assertEqual(FIX_DB.read_bytes(), before)
        self.assertTrue(FIX_MANIFEST.is_file())

    def test_fixture_with_env_db(self):
        self.assertTrue(FIX_DB.is_file())
        os.environ["TRACEGEN_MORPH_DB"] = str(FIX_DB)
        try:
            r = verify_trace(
                ["desideri", "ancora", "diverse", "prospettive"],
                list(FS.SYMBOLS),
            )
            self.assertEqual(r["overall_machine"], "PASS_MACHINE")
        finally:
            os.environ.pop("TRACEGEN_MORPH_DB", None)

    def test_tpas_license_unknown_and_od_not_gsem(self):
        frames = load_frames()
        meta = frames.get("meta") or {}
        self.assertEqual(meta.get("license_status"), "LICENSE_UNKNOWN")
        self.assertEqual(meta.get("license"), "LICENSE_UNKNOWN")
        self.assertIn("fbk_download_page", meta.get("license_claims") or {})
        r = check_nominal_object("meriti")
        self.assertEqual(r["status"], "PASS")
        self.assertTrue(r.get("not_semantic_pass"))
        self.assertTrue(r.get("allows_nominal_object"))

    def test_editorial_merge_protects_canon(self):
        from app.services import symbolic_experiment as SX

        ep = SX.OUT / "TRACES_81_EDITORIAL.jsonl"
        backup = ep.read_text(encoding="utf-8") if ep.is_file() else None
        try:
            existing = [
                {
                    "trace_id": "t1",
                    "surface": "meriti davvero nuove occasioni",
                    "overall_machine": "PASS_MACHINE",
                    "S_human": "UNKNOWN",
                }
            ]
            incoming = [
                {
                    "trace_id": "t1",
                    "surface": "meriti davvero nuove occasioni",
                    "S_human": "S2",
                    "notes": "ok",
                    "provenance": "test_revc",
                },
                {"trace_id": "evil", "surface": "x", "S_human": "S0"},
                {"trace_id": "t1", "surface": "meriti davvero nuove occasioni", "S_human": "BAD"},
                {"surface": "no id"},
            ]
            rep = SX.merge_editorial(incoming, existing)
            self.assertEqual(rep["accepted"], 1)
            self.assertGreaterEqual(rep["rejected_n"], 2)
            self.assertTrue(rep["preserved_previous"])
        finally:
            if backup is None:
                if ep.is_file():
                    ep.unlink()
            else:
                ep.write_text(backup, encoding="utf-8")


if __name__ == "__main__":
    unittest.main()
