"""Chiusura sperimentale P001. Non tocca CURRENT e non certifica."""
from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from studio.services import closure_models as CM
from studio.services import closure_pipeline as CP
from studio.services import pack_console as PK
from studio.services.book_service import current_hash
from studio.services.closed_corpus_parse import load_csv, text_tokens, validate_rows
from studio.services.project_store import empty_project, load_project, save_project, set_data_dir


class ClosureTests(unittest.TestCase):
    def test_preflight_accepts_p001_and_rejects_a_mismatch(self) -> None:
        rows = load_csv()
        check = validate_rows(rows)
        self.assertTrue(check["ok"], check["issues"][:5])
        self.assertEqual(check["n"], 1000)
        bad = json.loads(json.dumps(rows[0]))
        bad["tokens"] = ["una", "frase", "altra"]
        bad["text"] = "Ascoltare richiede pazienza."
        self.assertNotEqual(bad["tokens"], text_tokens(bad["text"]))
        rejected = validate_rows([bad])
        self.assertFalse(rejected["ok"])
        self.assertTrue(any(x.startswith("testo_diverso_da_parole") for x in rejected["issues"]))

    def test_register_does_not_write_catalog_before_preflight(self) -> None:
        folder = Path(tempfile.mkdtemp(prefix="tg_reg_"))
        csv_path = folder / "P9.csv"
        csv_path.write_text(
            "id;testo;tipo;tema;blocco;lunghezza;simboli;parole\n"
            "P9-1;Ascoltare richiede pace.;RIFLESSIONE;t;P9-B01;3;square triangle circle;uno | due | tre\n",
            encoding="utf-8",
        )
        writes = []
        original = PK._write_catalog
        PK._write_catalog = lambda data: writes.append(data)
        try:
            result = PK.register_csv(str(csv_path), pack_id="P9")
        finally:
            PK._write_catalog = original
        self.assertFalse(result["ok"])
        self.assertEqual(writes, [])

    def test_models_and_reader_choice(self) -> None:
        rows = CM.load_rows()
        full = CM.measure(rows)
        four = CM.without_rectangle(rows)
        self.assertEqual(full["sentences"], 1000)
        self.assertEqual(full["roles"], {"RIFLESSIONE": 800, "CONSIGLIO_DIRETTO": 200})
        self.assertEqual(full["groups_closed"], 40)
        self.assertEqual(full["model_c_intruders"], 0)
        self.assertEqual(full["model_c_missing"], 0)
        self.assertEqual(full["max_group_sentences"], 25)
        self.assertLess(full["max_forms_in_one_group"], 300)
        self.assertTrue(all(sig["model_a_intruders"] > 0 for sig in full["signatures"]))
        self.assertTrue(all(sig["model_b_intruders"] > 0 for sig in full["signatures"]))
        self.assertTrue(four["ok"])
        self.assertEqual(four["sentences"], 800)
        self.assertEqual(four["dropped_sentences"], 200)
        self.assertNotIn("rectangle", {s for row in four["signatures"] for s in []})
        self.assertTrue(all("rectangle" not in sig["signature"] for sig in four["signatures"]))
        proof = json.loads(
            (ROOT / "Esperimenti" / "p001_corpus_chiuso" / "audit_gpt" / "RIPRODUZIONE.json").read_text(
                encoding="utf-8"
            )
        )
        gpt = json.loads(
            (ROOT / "Esperimenti" / "p001_corpus_chiuso" / "audit_gpt" / "PROVA_INDIPENDENTE.json").read_text(
                encoding="utf-8"
            )
        )
        self.assertEqual(proof, gpt)
        self.assertTrue(all(s["exact_maximum"] == 25 for s in proof["signatures"]))
        block = next(b for b in full["blocks"] if b["n"] == 25)
        words = [col[0] for col in block["domains"]]
        self.assertTrue(CM.allows("C", block, words, rows))
        self.assertTrue(CM.in_corpus(rows, words))
        other = next(
            b for b in full["blocks"] if b["signature"] == block["signature"] and b["block_id"] != block["block_id"]
        )
        mixed = None
        for word in other["domains"][0]:
            if word in block["domains"][0]:
                continue
            candidate = [word] + words[1:]
            if not CM.in_corpus(rows, candidate):
                mixed = candidate
                break
        self.assertIsNotNone(mixed)
        self.assertFalse(CM.allows("C", block, mixed, rows))
        self.assertTrue(CM.allows("A", block, mixed, rows))
        self.assertFalse(CM.in_corpus(rows, mixed))
        page = CM.diagnostic_forms(rows)
        self.assertTrue(page["ok"], page["n"])
        self.assertEqual(len(page["words"]), 300)
        self.assertEqual(len(set(page["words"])), 300)

    def test_conflict_does_not_overwrite_and_rights_stay_unverified(self) -> None:
        tmp = Path(tempfile.mkdtemp(prefix="tg_conf_"))
        set_data_dir(tmp)
        before = current_hash()
        save_project(empty_project())
        row = {
            "id": "T1",
            "text": "ascoltare richiede misura",
            "role": "RIFLESSIONE",
            "theme": "prova",
            "block_id": "T-B01",
            "length": 3,
            "symbols": ["square", "triangle", "circle"],
            "tokens": ["ascoltare", "richiede", "misura"],
        }
        first = PK.ingest_rows("PTEST", [row], tmp / "a.csv")
        self.assertTrue(first["ok"], first)
        proj = load_project()
        self.assertEqual(proj["phrases"][0]["rights"], "")
        self.assertEqual(proj["phrases"][0]["rights_status"], "RIGHTS_UNVERIFIED")
        self.assertEqual(proj.get("snapshot_id"), "")
        changed = dict(row)
        changed["text"] = "ascoltare richiede altro"
        changed["tokens"] = ["ascoltare", "richiede", "altro"]
        second = PK.ingest_rows("PTEST", [changed], tmp / "b.csv")
        self.assertFalse(second["ok"])
        self.assertEqual(second["reason"], "conflitto_id")
        self.assertEqual(load_project()["phrases"][0]["text"], "ascoltare richiede misura")
        self.assertEqual(current_hash(), before)

    def test_chain_on_a_copy(self) -> None:
        before = current_hash()
        result = CP.run_chain()
        self.assertTrue(result["ok"], result)
        self.assertFalse(result["certified"])
        self.assertEqual(result["added"], 1000)
        self.assertEqual(result["rights"], [""])
        self.assertGreater(result["tokens"], 0)
        self.assertGreater(result["forms_with_upos"], 0)
        self.assertEqual(result["combinations_removed"], 0)
        self.assertEqual(result["doors_used"], ["morphology.upos"])
        self.assertEqual(current_hash(), before)


if __name__ == "__main__":
    unittest.main()
