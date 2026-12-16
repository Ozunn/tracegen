"""Prove di TG-SCALE-02. Il progetto vivo non entra in queste prove."""
from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from studio.services.oracle_porte_verify import judge
from studio.services.pack_intake import stage
from studio.services.scale_job_check import RULES_VERSION, check_link
from studio.services.scale_measures import density
from studio.services.scale_search import compare_small, grow_verified, old_search_is_narrow


def _thought(ident: str, origin: str, start: str, verb: str, end: str) -> dict:
    text = f"{start} {verb} {end}"
    return {"id": ident, "origin": origin, "text": text, "fragments": [start, verb, end], "intent": "RIFLESSIONE"}


class GovernmentTests(unittest.TestCase):
    def test_bare_object_is_a_proven_government_failure(self) -> None:
        row = judge("Il coraggio", "dipende", "la volontà.", "N")
        self.assertEqual(row["formal"], "FORMAL_FAIL")
        self.assertIn("reggenza", row["formal_reasons"])
        self.assertFalse(row["printable"])

    def test_matching_preposition_is_only_government(self) -> None:
        articulated = judge("Il coraggio", "dipende", "dalla volontà.", "N")
        plain = judge("Il coraggio", "dipende", "da una scelta.", "N")
        wrong = judge("Il coraggio", "dipende", "alla volontà.", "N")
        held = judge("La porta", "dipende", "dal cardine.", "N")
        other = judge("Il risultato", "dipende", "con la fortuna.", "N")
        direct = judge("La memoria", "custodisce", "una traccia.", "N")
        self.assertNotIn("reggenza", articulated["formal_reasons"])
        self.assertNotIn("reggenza", plain["formal_reasons"])
        self.assertNotIn("reggenza", held["formal_reasons"])
        self.assertIn("reggenza", wrong["formal_reasons"])
        self.assertIn("reggenza", other["formal_reasons"])
        self.assertNotIn("reggenza", direct["formal_reasons"])
        self.assertFalse(articulated["printable"])
        self.assertEqual(articulated["semantic_scope"], "testa_del_complemento")

    def test_missing_card_stays_unknown(self) -> None:
        row = judge("Il gruppo", "contribuisce", "un aiuto.", "N")
        self.assertEqual(row["formal"], "FORMAL_UNKNOWN")

    def test_modal_uses_the_lexical_verb(self) -> None:
        row = judge("La cura", "può proteggere", "la misura.", "N")
        self.assertEqual(row["lemma"], "proteggere")
        self.assertNotEqual(row["lemma"], "potere")

    def test_nested_infinitive_does_not_force_singular(self) -> None:
        plural = judge("I ricordi di partire", "restano", "la meta.", "N")
        singular = judge("I ricordi di partire", "resta", "la meta.", "N")
        self.assertNotIn("accordo", plural["formal_reasons"])
        self.assertIn("accordo", singular["formal_reasons"])


class MeasureTests(unittest.TestCase):
    def test_mean_is_not_the_global_total(self) -> None:
        families = [{"letter": "A", "banks": [["casa mare"], ["casa sole"], []]}]
        row = density(families)
        self.assertEqual(row["forms_max"], 2)
        self.assertNotEqual(row["forms_mean"], row["forms_global_over_pages"])
        self.assertGreater(row["words_content"], 0)


class StagingTests(unittest.TestCase):
    def test_pack_roundtrip_stays_off_the_live_project(self) -> None:
        rows = [{"id": "p1", "text": "alfa uno due tre quattro", "parts": ["alfa", "uno", "due tre quattro"],
                 "intent": "RIFLESSIONE", "contract_id": "NP_V_OBJ", "rights_state": "DECLARED_NOT_VERIFIED",
                 "human_approved": False, "production_allowed": False}]
        with tempfile.TemporaryDirectory() as folder:
            done = stage(Path(folder), rows, "sha-pack")
        self.assertTrue(done["ok"])
        self.assertTrue(done["reimport"])
        self.assertEqual(done["conflict"], "conflitto_versione")
        self.assertEqual(done["undo_removed"], 1)
        self.assertFalse(done["undo_kept_snapshot"])
        self.assertEqual(done["recovered_aborted"], 1)
        self.assertEqual(done["persisted_phrases"], 1)


class SearchTests(unittest.TestCase):
    def test_later_records_can_beat_the_first_three(self) -> None:
        early = [
            _thought("a1", "A", "Il coraggio", "dipende", "la volontà."),
            _thought("a2", "A", "Il coraggio", "dipende", "la sorte."),
            _thought("a3", "A", "Il limite", "dipende", "la fortuna."),
        ]
        late = [
            _thought("b1", "B", "La memoria", "custodisce", "una traccia."),
            _thought("b2", "B", "Il limite", "custodisce", "una misura."),
            _thought("b3", "C", "La cura", "mostra", "una strada."),
        ]
        narrow = old_search_is_narrow(early + late)
        self.assertTrue(narrow["uses_first_three_per_family"])
        found = grow_verified(late, 3)
        self.assertGreater(found["paths"], 0)
        self.assertEqual(found["formal"]["FORMAL_FAIL"], 0)
        compared = compare_small(late, 3)
        self.assertTrue(compared["optimum_is_local"])
        self.assertIn(compared["cpsat"]["status"], {"OPTIMAL", "FEASIBLE"})


class LinkTests(unittest.TestCase):
    def test_altered_pdf_and_discordant_snapshot_are_refused(self) -> None:
        snapshot = {
            "schema": "tracegen_tg_scale_02_snapshot_v1",
            "snapshot_id": "uno",
            "pdf_sha256": "aaa",
            "rules_version": RULES_VERSION,
            "input_sha256": "bbb",
            "domains": [{"letter": "A"}],
        }
        pointer = {"snapshot_id": "uno", "rules_version": RULES_VERSION, "input_sha256": "bbb"}
        self.assertFalse(check_link(snapshot, "diverso", pointer)["ok"])
        pointer["snapshot_id"] = "due"
        self.assertIn("snapshot_discordante", check_link(snapshot, "aaa", pointer)["reasons"])


if __name__ == "__main__":
    raise SystemExit(unittest.main(verbosity=1))
