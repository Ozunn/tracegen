"""036 REV.A — screening diritti, lingua, identity pool."""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from studio.services import identity_pool as IP
from studio.services import phrase_screening as PS
from studio.services import rights_screening as RS
from studio.services import split_service as SP
from studio.services.project_store import empty_project, save_project, temporary_data_dir


class Test036RevaScreening(unittest.TestCase):
    def test_meriti_italian_not_language_uncertain(self) -> None:
        r = PS.screen_text("Meriti davvero nuove occasioni.")
        self.assertEqual(r["status"], "AMMESSA_MECCANICA")
        self.assertNotIn("language_uncertain", r.get("reasons") or [])

    def test_repetition_stutter_quarantine(self) -> None:
        for txt in ("La la la la.", "Non non non non."):
            r = PS.screen_text(txt)
            self.assertEqual(r["status"], "QUARANTENA")
            self.assertIn("repetition_stutter", r.get("reasons") or [])

    def test_tagore_admissible_without_license_rights_unverified(self) -> None:
        ph = {
            "text": "Una frase di prova abbastanza lunga per il filtro.",
            "rights": "ADMISSIBLE",
            "source": "tagore_uccelli_migranti_stream.txt",
            "provenance": "ia_tagore_uccelli_migranti_1918",
            "license": "",
        }
        rs = RS.evaluate_phrase_rights(ph)
        self.assertEqual(rs["effective"], "RIGHTS_UNVERIFIED")
        self.assertTrue(rs["quarantine"])
        r = PS.screen_text(ph["text"])
        r = PS._apply_rights(ph, r)  # noqa: SLF001 — policy unit test
        self.assertEqual(r["status"], "QUARANTENA")
        self.assertIn("rights_unverified", r.get("reasons") or [])

    def test_tagore_with_pd_license_not_quarantined_rights(self) -> None:
        ph = {
            "text": "Una frase di prova abbastanza lunga per il filtro.",
            "rights": "ADMISSIBLE",
            "source": "tagore_uccelli_migranti_stream.txt",
            "license": "PD-IT-UE-translator-1937",
        }
        rs = RS.evaluate_phrase_rights(ph)
        self.assertFalse(rs["quarantine"])
        self.assertEqual(rs["effective"], "ADMISSIBLE_PENDING_REVIEW")

    def test_identity_unreviewed_skipped_in_split(self) -> None:
        with tempfile.TemporaryDirectory(prefix="tg036_scr_") as tmp:
            with temporary_data_dir(Path(tmp)):
                proj = empty_project()
                proj["phrases"] = [
                    {
                        "id": "ph_x",
                        "n": 1,
                        "text": "Custodisci sempre parole vive nel silenzio.",
                        "rights": "author_owned",
                    }
                ]
                proj["aliases"] = {
                    "ph_x": {
                        "phrase_id": "ph_x",
                        "alias": "Custodisci sempre parole vive nel silenzio.",
                        "status": "BOZZA",
                        "not_certified": True,
                        "identity_status": "IDENTITY_UNREVIEWED",
                        "author": "identity_pd_short_036",
                    }
                }
                save_project(proj)
                out = SP.rebuild_tokens(experimental_drafts=True)
                self.assertEqual(out.get("n_tokens"), 0)
                self.assertGreaterEqual(int(out.get("skipped_identity_unreviewed") or 0), 1)

    def test_identity_retained_eligible(self) -> None:
        alias = {
            "alias": "test",
            "author": "identity_batch",
            "not_certified": True,
            "identity_status": "IDENTITY_RETAINED_WITH_REASON",
        }
        self.assertTrue(IP.alias_eligible_for_productive_pool(alias))


if __name__ == "__main__":
    unittest.main()