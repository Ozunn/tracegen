"""Adapter dogana: detect + formati + reject policy."""
from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from studio.services.corpus_adapters import detect_kind, run_adapter
from studio.services.corpus_adapters.impl_wikiquote import adapt_wikiquote_xml
from studio.services.corpus_registry import assert_batch_eligible
from studio.services.corpus_units import unitize_text


class CorpusAdaptersTests(unittest.TestCase):
    def test_detect_jsonl(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "a.jsonl"
            p.write_text('{"text":"ciao mondo bello qui"}\n', encoding="utf-8")
            self.assertEqual(detect_kind(p), "jsonl_rows")

    def test_jsonl_adapter(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "a.jsonl"
            p.write_text(
                '{"text":"La pace nasce dall ascolto paziente.","author":"X"}\n',
                encoding="utf-8",
            )
            r = run_adapter(p, source_id="t", registry_kind="local_jsonl")
            self.assertTrue(r.ok)
            self.assertEqual(len(r.records), 1)

    def test_gutenberg_strips_header(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "g.txt"
            p.write_text(
                "*** START OF THIS PROJECT GUTENBERG EBOOK X ***\n\n"
                "Questo e un paragrafo abbastanza lungo per passare.\n\n"
                "*** END OF THIS PROJECT GUTENBERG EBOOK X ***\n",
                encoding="utf-8",
            )
            self.assertEqual(detect_kind(p), "gutenberg_txt")
            r = run_adapter(p, source_id="g")
            self.assertTrue(r.ok)
            self.assertGreaterEqual(len(r.records), 1)
            self.assertNotIn("PROJECT GUTENBERG", r.records[0].text)

    def test_wikiquote_minimal_xml(self) -> None:
        xml = (
            "<mediawiki>"
            "<page><title>Autore Prova</title><revision>"
            "<text>* La vita chiede presenza e coraggio ogni giorno.\n"
            "* troppo corta\n</text></revision></page>"
            "<page><title>Proverbi italiani</title><revision>"
            "<text>* Chi dorme non piglia pesci.</text></revision></page>"
            "</mediawiki>"
        )
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "wq.xml"
            p.write_text(xml, encoding="utf-8")
            r = adapt_wikiquote_xml(p, source_id="wq")
            self.assertTrue(r.ok)
            texts = [x.text for x in r.records]
            self.assertTrue(any("presenza" in t for t in texts))
            self.assertFalse(any("pesci" in t for t in texts))

    def test_unitize_merge_genre(self) -> None:
        u = unitize_text("I rami son radici nell aria", "aforisma")
        self.assertEqual(len(u), 1)
        self.assertEqual(u[0]["genre"], "aforisma")

    def test_epitteto_still_rejected(self) -> None:
        # registry id may not exist; florio/leopardi yes
        self.assertFalse(assert_batch_eligible("leopardi_zibaldone").get("ok"))


if __name__ == "__main__":
    unittest.main()
