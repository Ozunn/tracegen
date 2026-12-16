"""Pack nell'elenco unico: origine, filtri, pagine, rimozione del solo pack."""
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from studio.services import pack_console as PK
from studio.services import pack_pages as PP
from studio.services.book_service import current_hash, load_book_pages, validate_choice
from studio.services.library_phrase_view import list_phrases_view
from studio.services.project_store import empty_project, load_project, save_project, set_data_dir


def _row(rid: str, text: str, tokens: list[str]) -> dict:
    return {
        "id": rid,
        "text": text,
        "role": "RIFLESSIONE",
        "theme": "prova",
        "block_id": "T-B01",
        "length": len(tokens),
        "symbols": ["square", "triangle", "circle"][: len(tokens)],
        "tokens": tokens,
        "rectangle_experimental": False,
    }


class PackConsoleTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.mkdtemp(prefix="tg_pack_")
        set_data_dir(Path(self.tmp))
        proj = empty_project()
        proj["phrases"] = [
            {
                "id": "ph_vecchia",
                "n": 1,
                "text": "Una frase gia' presente nel libro di prova",
                "source": "oracolo_riflessioni",
                "provenance": "gia' in libreria",
                "rights": "author_owned",
                "screen": {"ok_mechanical": True, "status": "AMMESSA_MECCANICA", "reasons": []},
            }
        ]
        proj["vocabulary"] = {"blacklist": ["pazienza"], "whitelist": []}
        save_project(proj)
        self.current_before = current_hash()

    def test_one_list_filters_pages_and_single_remove(self) -> None:
        rows = [
            _row("T1", "ascoltare richiede misura", ["ascoltare", "richiede", "misura"]),
            _row("T2", "accogli comporta pazienza", ["accogli", "comporta", "pazienza"]),
        ]
        added = PK.ingest_rows("PTEST", rows, Path(self.tmp) / "ptest.csv")
        self.assertTrue(added["ok"], added)
        self.assertEqual(added["added"], 2)
        proj = load_project()
        texts = [p["text"] for p in proj["phrases"]]
        self.assertIn("Una frase gia' presente nel libro di prova", texts)
        self.assertEqual(sum(1 for p in proj["phrases"] if p.get("pack_id") == "PTEST"), 2)
        view = list_phrases_view("", visibility="active")
        visible = " ".join(p.get("text") or "" for p in view.get("rows") or view.get("phrases") or [])
        self.assertIn("ascoltare richiede misura", visible)
        self.assertNotIn("accogli comporta pazienza", visible)
        filled = PP.fill_pages("PTEST")
        self.assertTrue(filled["ok"], filled)
        self.assertGreater(filled["pages_n"], 0)
        self.assertLess(filled["widest"], 300)
        book = load_book_pages()
        self.assertTrue(book["ok"], book)
        forms = [f for page in book["pages"] for f in page["forms"]]
        self.assertIn("ascoltare", forms)
        self.assertNotIn("pazienza", forms)
        choice = validate_choice([], book["pages"][0], book["pages"][0]["forms"][0])
        self.assertTrue(choice.get("ok"), choice)
        self.assertFalse(load_project().get("CERTIFIED_BOOK"))
        self.assertEqual(current_hash(), self.current_before)
        gone = PK.remove("PTEST")
        self.assertEqual(gone["removed"], 2)
        left = load_project()["phrases"]
        self.assertEqual(len(left), 1)
        self.assertEqual(left[0]["source"], "oracolo_riflessioni")


if __name__ == "__main__":
    unittest.main()
