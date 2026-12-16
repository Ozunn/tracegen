"""Test Prompt 033 / S01 REV.C — gate A–E e avversariali."""
from __future__ import annotations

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
from symbolic.expansion_s01 import micro_gate_s01, propose_expansion
from symbolic.freq_rank import compare_strategies
from symbolic.valence_rules import check_od_frame
from symbolic.verify_trace import verify_morphosyntax, verify_trace


class TestS01RevC(unittest.TestCase):
    def test_essere_not_valence_pass(self):
        self.assertNotEqual(check_od_frame("sei").get("status"), "PASS")

    def test_esistere_fail_or_unknown(self):
        st = check_od_frame("esisti").get("status")
        self.assertIn(st, {"FAIL", "UNKNOWN"})

    def test_noun_only_unknown(self):
        # lettura solo nominale non deve dare PASS valenziale
        fake = [{"lemma": "tavolo", "tag": "NOUN-M:s"}]
        r = check_od_frame("tavoli", readings=fake)
        self.assertEqual(r["status"], "UNKNOWN")

    def test_positive_od_pass(self):
        self.assertEqual(check_od_frame("meriti")["status"], "PASS")
        self.assertEqual(check_od_frame("dici")["status"], "PASS")

    def test_dormi_fail(self):
        self.assertEqual(check_od_frame("dormi")["status"], "FAIL")

    def test_unknown_not_pass(self):
        r = check_od_frame("zzzznotaword")
        self.assertEqual(r["status"], "UNKNOWN")

    def test_matched_form_mismatch_rejected(self):
        words = ["meriti", "davvero", "nuove", "occasioni"]
        fake = []
        for w, role in zip(words, FS.SYMBOLS):
            fake.append(
                {
                    "status": "PASS",
                    "symbol_role": role,
                    "form": w,
                    "word": w,
                    "readings": [{"form": w, "lemma": "x", "tag": "VER:ind+pres+2+s"}],
                    "matched": [
                        {"form": "ALTRO", "lemma": "x", "tag": "VER:ind+pres+2+s"}
                    ],
                }
            )
        # forza tag corretti ma form mismatched sul matched
        fake[0]["matched"] = [{"form": "ALTRO", "lemma": "meritare", "tag": "VER:ind+pres+2+s"}]
        fake[0]["readings"] = [{"form": "meriti", "lemma": "meritare", "tag": "VER:ind+pres+2+s"}]
        fake[1]["matched"] = [{"form": "davvero", "lemma": "davvero", "tag": "ADV"}]
        fake[1]["readings"] = [{"form": "davvero", "lemma": "davvero", "tag": "ADV"}]
        fake[2]["matched"] = [{"form": "nuove", "lemma": "nuovo", "tag": "ADJ:pos+f+p"}]
        fake[2]["readings"] = [{"form": "nuove", "lemma": "nuovo", "tag": "ADJ:pos+f+p"}]
        fake[3]["matched"] = [{"form": "occasioni", "lemma": "occasione", "tag": "NOUN-F:p"}]
        fake[3]["readings"] = [{"form": "occasioni", "lemma": "occasione", "tag": "NOUN-F:p"}]
        m = verify_morphosyntax(words, fake, expected_roles=list(FS.SYMBOLS))
        self.assertNotEqual(m["status"], "PASS")

    def test_ranking_strategies_differ_or_documented(self):
        q = query_role_candidates("square", mode="autonomous", max_keep=30)
        cmp = q.get("ranking_comparison") or {}
        self.assertIn("strategy_a", cmp)
        self.assertIn("strategy_b", cmp)
        self.assertIn("coverage_note", q)
        self.assertIn("NON ricerca globale", q["coverage_note"])

    def test_expansion_retries(self):
        prop = propose_expansion(max_new_per_role=1, mode="autonomous", attempt_budget=12)
        self.assertGreaterEqual(prop.get("attempt_budget"), 12)
        self.assertTrue(isinstance(prop.get("attempts_log"), list))

    def test_micro_gate_levels(self):
        from app.services.symbolic_experiment import current_book_hash

        h0 = current_book_hash()
        gate = micro_gate_s01()
        self.assertIn(gate.get("status"), {"PASS_MACHINE_EXPANSION", "PARTIAL"})
        self.assertTrue(gate.get("levels_summary"))
        self.assertEqual(gate.get("levels_summary", {}).get("editorial"), "UNKNOWN_NOT_CERTIFIED")
        for s, forms in (gate.get("auto_new_per_symbol") or {}).items():
            for f in forms:
                self.assertNotIn(f, FS.LEXICA[s])
        # square auto deve avere valence PASS se presente
        sq = (gate.get("auto_new_per_symbol") or {}).get("square") or []
        if sq:
            self.assertEqual(check_od_frame(sq[0])["status"], "PASS")
        self.assertEqual(current_book_hash(), h0)

    def test_empty_and_dup_input(self):
        r = verify_trace([], list(FS.SYMBOLS))
        self.assertIn(r.get("overall_machine"), {"FAIL", "PARTIAL"})
        from app.services.symbolic_experiment import parse_lex_field_report

        rep = parse_lex_field_report("meriti, meriti, davvero")
        self.assertTrue(rep.get("had_duplicates") or len(rep.get("unique")) < 3)

    def test_compatible_requires_valence_documented(self):
        from symbolic.candidate_search import cross_check_with_family

        # verbo non in lista positiva -> UNKNOWN valenza -> compatible False
        cross = cross_check_with_family("square", "balli", FS.LEXICA, max_traces=400)
        if cross.get("status") == "FULL":
            self.assertFalse(cross.get("compatible"))
            self.assertTrue(cross.get("compatible_machine") or cross.get("fail", 0) > 0)
            if cross.get("compatible_machine"):
                self.assertGreater(cross.get("unknown_valence_traces") or 0, 0)
                self.assertFalse(cross.get("compatible_valence_documented"))

    def test_merge_editorial_target_path(self):
        from app.services import editorial_io as EO
        from app.services.symbolic_experiment import OUT
        import tempfile

        target = OUT / "_tmp_s01_merge_test.jsonl"
        try:
            existing = [
                {
                    "trace_id": "t1",
                    "surface": "meriti davvero nuove occasioni",
                    "S_human": "UNKNOWN",
                    "editorial_tags": ["keep"],
                }
            ]
            EO.save_editorial(existing, target)
            # non deve scrivere su TRACES_81
            s00 = OUT / "TRACES_81_EDITORIAL.jsonl"
            before = s00.read_text(encoding="utf-8") if s00.is_file() else None
            rep = EO.merge_editorial(
                [{"trace_id": "t1", "surface": "meriti davvero nuove occasioni", "S_human": "S2"}],
                existing,
                target_path=target,
            )
            self.assertEqual(rep["accepted"], 1)
            rows = EO.load_editorial(target)
            self.assertEqual(rows[0]["S_human"], "S2")
            after = s00.read_text(encoding="utf-8") if s00.is_file() else None
            self.assertEqual(before, after)
        finally:
            if target.is_file():
                target.unlink()

    def test_editorial_tags_preserved_on_gate(self):
        from symbolic.expansion_s01 import OUT, stable_trace_id, micro_gate_s01
        from symbolic import family_spec as FS
        import json

        # crea un ID stabile noto dopo un gate minimo: preservazione sulla riscrittura
        gate = micro_gate_s01()
        path = OUT / "TRACES_S01_EDITORIAL.jsonl"
        self.assertTrue(path.is_file())
        rows = [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]
        self.assertTrue(rows)
        tid = rows[0]["trace_id"]
        rows[0]["editorial_tags"] = ["audit_tag"]
        path.write_text(
            "\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n",
            encoding="utf-8",
        )
        gate2 = micro_gate_s01()
        rows2 = [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]
        by = {r["trace_id"]: r for r in rows2}
        self.assertEqual(by.get(tid, {}).get("editorial_tags"), ["audit_tag"])
        self.assertTrue(gate2.get("status"))


if __name__ == "__main__":
    unittest.main()
