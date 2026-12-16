"""Fase libreria: cura Tagore/Laozi/Leonardo/Oracolo, niente Bilara in vista."""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from studio.services import library_curation as LC
from studio.services import phrase_screening as PS
from studio.services import rastrello_cascade as RC
from studio.services import source_catalog as SC
from studio.services.project_store import (
    empty_project,
    save_project,
    temporary_data_dir,
)


class LibraryCurationTests(unittest.TestCase):
    def test_screen_rejects_bilara_fragment(self) -> None:
        r = PS.screen_text("Il Buddha disse: 1.4.")
        self.assertFalse(r.get("ok_mechanical"))

    def test_screen_rejects_np_fragment(self) -> None:
        r = PS.screen_text("della virtuosa condotta...")
        self.assertFalse(r.get("ok_mechanical"))
        self.assertIn("np_fragment", r.get("reasons") or [])

    def test_catalog_has_no_bilara(self) -> None:
        rows = SC.list_sources().get("rows") or []
        ids = [str(r.get("id") or "") for r in rows]
        blob = " ".join(
            f"{r.get('id')} {r.get('title')} {r.get('provenance')}" for r in rows
        ).casefold()
        self.assertNotIn("italian_library_d01", ids)
        self.assertNotIn("bilara", blob)
        self.assertNotIn("suttacentral", blob)
        for need in (
            "tagore_uccelli_migranti",
            "laozi_castellani_capitoli",
            "leonardo_aforismi",
            "oracolo_riflessioni",
        ):
            self.assertIn(need, ids)

    def test_list_view_prefers_mechanical(self) -> None:
        with tempfile.TemporaryDirectory(prefix="tg_libcur_") as td:
            with temporary_data_dir(Path(td)):
                proj = empty_project()
                proj["phrases"] = [
                    {
                        "id": "p_ok",
                        "n": 1,
                        "text": "La pace nasce dall'ascolto paziente.",
                        "screen": {
                            "status": "AMMESSA_MECCANICA",
                            "ok_mechanical": True,
                            "reasons": [],
                        },
                    },
                    {
                        "id": "p_bad",
                        "n": 2,
                        "text": "della virtuosa condotta...",
                        "screen": {
                            "status": "QUARANTENA",
                            "ok_mechanical": False,
                            "reasons": ["np_fragment"],
                        },
                    },
                ]
                proj["exclusion_registry"] = []
                save_project(proj)
                view = RC.list_phrases_view("", show_hidden=False)
                ids = [r.get("id") for r in view.get("rows") or []]
                self.assertIn("p_ok", ids)
                self.assertNotIn("p_bad", ids)
                self.assertGreaterEqual(int(view.get("hidden_n") or 0), 1)

    def test_curated_files_exist_and_sane(self) -> None:
        built = LC.rebuild_curated_files()
        self.assertTrue(built.get("ok"))
        parts = built.get("parts") or {}
        self.assertGreaterEqual(int(parts["tagore"].get("n") or 0), 100)
        self.assertGreaterEqual(int(parts["laozi"].get("n") or 0), 50)
        self.assertGreaterEqual(int(parts["leonardo"].get("n") or 0), 40)
        self.assertGreaterEqual(int(parts["oracolo"].get("n") or 0), 30)


if __name__ == "__main__":
    unittest.main()
