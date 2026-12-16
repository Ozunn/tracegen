"""Importazione di più lotti e tagli esatti. Non tocca il progetto vivo."""
from __future__ import annotations

import hashlib
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

from studio.services import alias_lot_journal as journal
from studio.services.flex_split import exact_cuts
from studio.services.pack_intake import import_onto, load_pack

ROOT = Path(__file__).resolve().parents[2]
ORACLE = ROOT / "Esperimenti" / "tg_scale_04" / "oracle" / "split_reference.py"
PACK3 = ROOT / "Evergreen" / "archive_must_review" / "ingresso_smistato" / "TRACEGEN_PACK_003_1000.zip"


def _oracle():
    spec = importlib.util.spec_from_file_location("split_reference", ORACLE)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _row(ident: str, text: str, **extra) -> dict:
    row = {"id": ident, "text": text, "locked": False}
    row.update(extra)
    return row


class JournalTests(unittest.TestCase):
    def setUp(self) -> None:
        self.proj = {"phrases": [], "snapshot_id": "vecchio", "pipeline": {}}

    def test_three_lots_then_undo_keeps_the_others(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)
            self.assertTrue(import_onto(self.proj, [_row("a", "alfa uno due")], "A", "sha-a", path)["ok"])
            self.assertTrue(import_onto(self.proj, [_row("b", "beta due tre")], "B", "sha-b", path)["ok"])
            self.assertTrue(import_onto(self.proj, [_row("c", "gamma tre quattro")], "C", "sha-c", path)["ok"])
            saved = path / "project.json"
            saved.write_text(json.dumps(self.proj), encoding="utf-8")
            reloaded = json.loads(saved.read_text(encoding="utf-8"))
            again = import_onto(reloaded, [_row("b", "beta due tre")], "B", "sha-b", path)
            self.assertTrue(again["idempotent"])
            undone = journal.undo(reloaded, "B", data_dir=path)
            self.assertEqual(undone["removed"], 1)
            self.assertEqual(sorted(row["id"] for row in reloaded["phrases"]), ["a", "c"])

    def test_shared_id_does_not_eat_an_existing_card(self) -> None:
        self.proj["phrases"] = [{"id": "a", "text": "alfa uno due", "staging_lot": "vecchio"}]
        blocked = journal.import_rows(self.proj, "B", [_row("a", "alfa uno due")], "sha-b")
        self.assertEqual(blocked["reason"], "conflitto_id")
        self.assertEqual(self.proj["phrases"][0]["staging_lot"], "vecchio")

    def test_metadata_survives(self) -> None:
        row = _row(
            "a", "alfa uno due", intent="RIFLESSIONE", concept_id="c1",
            origin_family_id="fam", provenance="prova", rights_state="DECLARED_NOT_VERIFIED",
            parts=["alfa", "uno", "due"], alternative_cuts=[{"parts": ["alfa uno", "due", "x"]}],
            contract_id="FLEX_SPLIT_CANDIDATE",
        )
        done = journal.import_rows(self.proj, "A", [row], "sha-a")
        self.assertTrue(done["ok"])
        saved = self.proj["phrases"][0]
        self.assertEqual(saved["concept_id"], "c1")
        self.assertEqual(saved["contract_id"], "FLEX_SPLIT_CANDIDATE")
        self.assertEqual(saved["parts"], ["alfa", "uno", "due"])
        self.assertFalse(saved["production_allowed"])
        self.assertEqual(saved["profile_state"], "da_profilare")

    def test_crash_keeps_the_written_lots(self) -> None:
        journal.import_rows(self.proj, "A", [_row("a", "alfa uno")], "sha-a")
        journal.import_rows(self.proj, "C", [_row("c", "gamma tre")], "sha-c")
        self.proj["alias_staging_journal"].append({
            "lot_id": "B", "ids": ["b"], "source_sha256": "sha-b",
            "version": 9, "undone": False, "aborted": False,
        })
        recovered = journal.recover(self.proj)
        self.assertEqual(recovered["aborted"], 1)
        self.assertEqual(sorted(row["id"] for row in self.proj["phrases"]), ["a", "c"])

    def test_live_project_stays_untouched(self) -> None:
        live = Path(__file__).resolve().parents[1] / "data" / "project.json"
        before = hashlib.sha256(live.read_bytes()).hexdigest()
        blocked = journal.import_rows(self.proj, "A", [_row("a", "alfa")], "sha-a", data_dir=live.parent)
        after = hashlib.sha256(live.read_bytes()).hexdigest()
        self.assertEqual(blocked["reason"], "progetto_vivo_protetto")
        self.assertEqual(before, after)


class SplitTests(unittest.TestCase):
    def test_oracle_examples_match(self) -> None:
        oracle = _oracle().exact_cuts
        text = "L'attenzione può cambiare il valore di un incontro."
        ours = exact_cuts(text)
        reference = list(oracle(text))
        self.assertEqual(len(ours), 21)
        self.assertEqual([row["parts"] for row in ours], [row["parts"] for row in reference])
        self.assertEqual(exact_cuts("una  frase valida"), [])
        self.assertEqual(exact_cuts("due parole"), [])
        self.assertEqual(len(exact_cuts("Una scelta attenta.")), 1)
        self.assertTrue(all(" ".join(row["parts"]) == text for row in ours))

    def test_pack_three_has_the_expected_hash(self) -> None:
        if not PACK3.is_file():
            self.skipTest("pack 003 non presente su questa copia")
        self.assertEqual(
            hashlib.sha256(PACK3.read_bytes()).hexdigest(),
            "53f7f77294ab330645a5987c6fad5f26797d341613dc5dc9a75eccb8a50bd244",
        )
        loaded = load_pack(PACK3)
        self.assertEqual(loaded["sha256"], "156fd9241aeb73fea7c6174f3dbda562617917b4799aa36aa2541e1dde2d4166")
        self.assertEqual(loaded["lot_id"], "PACK_003")
        self.assertEqual(len(loaded["rows"]), 1000)
        self.assertEqual(loaded["rows"][0]["contract_id"], "FLEX_SPLIT_CANDIDATE")


if __name__ == "__main__":
    raise SystemExit(unittest.main(verbosity=1))
