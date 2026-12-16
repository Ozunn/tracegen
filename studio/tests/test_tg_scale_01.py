"""Prove del giornale isolato e dei giudizi che non vanno promossi."""
from __future__ import annotations

import hashlib
import unittest
from pathlib import Path

from studio.services import alias_lot_journal as journal
from studio.services.scale_domain import judge_triple, provenance_counter, search_cube, witnesses


def _row(ident: str, text: str) -> dict:
    return {"id": ident, "text": text, "locked": False}


class JournalTests(unittest.TestCase):
    def setUp(self) -> None:
        self.proj = {"phrases": [], "snapshot_id": "vecchio", "pipeline": {}}

    def test_second_lot_keeps_the_first(self) -> None:
        first = journal.import_rows(self.proj, "lotto_a", [_row("a1", "alfa uno")], "sha-a")
        second = journal.import_rows(self.proj, "lotto_b", [_row("b1", "beta due")], "sha-b")
        self.assertTrue(first["saved"] and second["saved"])
        undone = journal.undo(self.proj, "lotto_b")
        self.assertEqual(undone["removed"], 1)
        self.assertFalse(undone["restored_snapshot"])
        self.assertEqual([row["id"] for row in self.proj["phrases"]], ["a1"])
        self.assertIsNone(self.proj["snapshot_id"])

    def test_reimport_is_idempotent(self) -> None:
        rows = [_row("a1", "alfa uno")]
        journal.import_rows(self.proj, "lotto_a", rows, "sha-a")
        again = journal.import_rows(self.proj, "lotto_a", rows, "sha-a")
        self.assertTrue(again["idempotent"])
        self.assertEqual(len(self.proj["alias_staging_journal"]), 1)

    def test_version_conflict(self) -> None:
        journal.import_rows(self.proj, "lotto_a", [_row("a1", "alfa uno")], "sha-a")
        blocked = journal.import_rows(self.proj, "lotto_a", [_row("a1", "alfa uno")], "sha-b")
        self.assertEqual(blocked["reason"], "conflitto_versione")
        self.assertEqual(len(self.proj["phrases"]), 1)

    def test_lock_and_blacklist(self) -> None:
        locked = journal.import_rows(self.proj, "lotto_a", [{"id": "a1", "text": "alfa", "locked": True}], "sha-a")
        listed = journal.import_rows(self.proj, "lotto_b", [_row("b1", "beta")], "sha-b", blacklist={"b1"})
        self.assertEqual(locked["reason"], "lock_o_blacklist")
        self.assertEqual(listed["reason"], "lock_o_blacklist")
        self.assertEqual(self.proj["phrases"], [])

    def test_crash_does_not_drop_the_other_lot(self) -> None:
        journal.import_rows(self.proj, "lotto_a", [_row("a1", "alfa uno")], "sha-a")
        self.proj["alias_staging_journal"].append({
            "lot_id": "lotto_b",
            "ids": ["b1"],
            "source_sha256": "sha-b",
            "version": 2,
            "undone": False,
            "aborted": False,
        })
        recovered = journal.recover(self.proj)
        self.assertEqual(recovered["aborted"], 1)
        self.assertEqual([row["id"] for row in self.proj["phrases"]], ["a1"])

    def test_live_project_is_refused(self) -> None:
        live = Path(__file__).resolve().parents[1] / "data" / "project.json"
        before = hashlib.sha256(live.read_bytes()).hexdigest()
        blocked = journal.import_rows(
            self.proj, "lotto_a", [_row("a1", "alfa")], "sha-a", data_dir=live.parent,
        )
        after = hashlib.sha256(live.read_bytes()).hexdigest()
        self.assertEqual(blocked["reason"], "progetto_vivo_protetto")
        self.assertEqual(before, after)


class DomainTests(unittest.TestCase):
    def test_cross_origin_is_not_an_automatic_veto(self) -> None:
        thoughts = [
            {"id": "1", "origin": "A", "intent": "RIFLESSIONE", "text": "La memoria resta la soglia.", "fragments": ["La memoria", "resta", "la soglia."]},
            {"id": "2", "origin": "A", "intent": "RIFLESSIONE", "text": "Il limite cerca la misura.", "fragments": ["Il limite", "cerca", "la misura."]},
            {"id": "3", "origin": "B", "intent": "CONSIGLIO", "text": "La cura mostra la strada.", "fragments": ["La cura", "mostra", "la strada."]},
        ]
        found = search_cube(thoughts, budget=4)
        self.assertIsNotNone(found)
        self.assertEqual(found["paths"], 27)
        self.assertGreaterEqual(len({item["origin"] for item in found["thoughts"]}), 2)
        self.assertEqual(provenance_counter()["admitted"], 0)

    def test_dipende_is_not_promoted(self) -> None:
        row = judge_triple("Il coraggio", "dipende", "la volontà.")
        self.assertNotEqual(row["formal"], "FORMAL_PASS")
        self.assertFalse(row["production_allowed"])
        self.assertEqual(row["author"], "ASSENTE")
        packed = witnesses()
        self.assertNotEqual(packed["cases"]["reggenza"]["formal"], "FORMAL_PASS")
        self.assertEqual(packed["admitted"], 0)


if __name__ == "__main__":
    raise SystemExit(unittest.main(verbosity=1))
