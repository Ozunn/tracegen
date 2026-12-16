"""Modello numerico D: edizione congelata, errori, scala, PDF stampati."""
from __future__ import annotations

import hashlib
import locale
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from studio.services import book_service as BS
from studio.services import oracle_audit as OA
from studio.services import oracle_edition as OD
from studio.services import oracle_print as OP
from studio.services import oracle_scale as OS
from studio.services.project_store import project_path

PACK = OD.PACK


def _sha(path: Path) -> str:
    if not path.is_file():
        return ""
    return hashlib.sha256(path.read_bytes()).hexdigest()


class OracleDTests(unittest.TestCase):
    def test_verify_needs_utf8_on_windows(self) -> None:
        good = subprocess.run(
            [sys.executable, "-X", "utf8", "verify.py"],
            cwd=PACK,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(good.returncode, 0, good.stderr)
        self.assertIn("800/200", good.stdout)
        if locale.getpreferredencoding().lower() not in ("utf-8", "utf8"):
            bad = subprocess.run(
                [sys.executable, "verify.py"],
                cwd=PACK,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertNotEqual(bad.returncode, 0)

    def test_frozen_choices_and_errors(self) -> None:
        before = BS.current_hash()
        project = _sha(project_path())
        cards, digits_a, digits_b = OD.blind_d3()
        self.assertEqual(cards[0], "33")
        self.assertEqual(digits_a, ["1", "5", "3", "4", "2"])
        self.assertEqual(digits_b, ["2", "4", "1", "3", "5"])
        self.assertEqual(OD.load()["selection_a"][0], "92")
        thought = OD.d1_picks("74", "2")
        self.assertTrue(thought["legal"])
        self.assertEqual(thought["text"], "Concediti una parentesi per ascoltarti.")
        self.assertEqual(thought["addr_a"], "0742")
        self.assertNotEqual(OD.d1_key("074")["text"], OD.d1_key("740")["text"])
        self.assertEqual(OD.d1_key("74")["reason"], "malformato")
        self.assertEqual(OD.d1_key("7a2")["reason"], "malformato")
        self.assertEqual(OD.d1_picks("7", "4")["reason"], "malformato")
        crossed = OD.d1_addresses("0742", "1074")
        self.assertFalse(crossed["legal"])
        self.assertFalse(crossed["in_corpus"])
        self.assertEqual(OD.d1_addresses("1742", "0742")["reason"], "malformato")
        self.assertEqual(OD.d1_addresses("0742", "0742")["reason"], "banca_sbagliata")
        self.assertEqual(OD.d3_picks("7", "1", "1")["reason"], "malformato")
        self.assertEqual(OD.d3_picks("40", "1", "1")["reason"], "irraggiungibile")
        self.assertEqual(OD.d3_picks("00", "6", "1")["reason"], "malformato")
        clone = [dict(item) for item in OD.load()["entries"][:2]]
        clone[1]["id"] = clone[0]["id"]
        self.assertFalse(OD.integrity(clone)["ok"])
        self.assertEqual(BS.current_hash(), before)
        self.assertEqual(_sha(project_path()), project)

    def test_every_legal_key_is_in_the_corpus(self) -> None:
        kinds = {"RIFLESSIONE": 0, "CONSIGLIO_DIRETTO": 0}
        seen = set()
        for i in range(1000):
            got = OD.d1_key(f"{i:03d}")
            self.assertTrue(got["legal"])
            self.assertTrue(got["in_corpus"])
            seen.add(got["text"])
            kinds[got["tipo"]] += 1
        self.assertEqual(len(seen), 1000)
        self.assertEqual(kinds, {"RIFLESSIONE": 800, "CONSIGLIO_DIRETTO": 200})
        seen3 = set()
        for g in range(40):
            for a in "12345":
                for b in "12345":
                    got = OD.d3_picks(f"{g:02d}", a, b)
                    self.assertTrue(got["in_corpus"], got)
                    seen3.add(got["text"])
        self.assertEqual(seen3, seen)

    def test_scale_keeps_real_and_synthetic_apart(self) -> None:
        report = OS.run_scale()
        self.assertTrue(report["ok"])
        self.assertFalse(report["definitive"])
        self.assertTrue(report["historical_target_unchanged"])
        self.assertEqual([row["n"] for row in report["rows"]], [1000, 5000, 10000, 15000])
        real = report["rows"][0]
        self.assertEqual(real["corpus"], "reale_P001")
        self.assertEqual(real["d1_pages"], 43)
        self.assertEqual(real["d3"]["pages"], 22)
        self.assertEqual(real["roles"]["reflections"], 800)
        self.assertTrue(real["roles"]["exact_80_20"])
        for row in report["rows"][1:]:
            self.assertEqual(row["corpus"], "fixture_strutturale")
            self.assertIsNone(row["distinct_forms"])
            self.assertTrue(row["roles"]["exact_80_20"])
            self.assertEqual(row["holes"], 0)
        self.assertIsNone(report["nonfactor_10007"]["exact_two_areas"])
        self.assertGreater(report["nonfactor_10007"]["readable_cover"]["holes"], 0)
        self.assertFalse(report["nonfactor_10007"]["adopted"])
        self.assertTrue(report["density"]["not_300_forms_per_page"])
        self.assertLess(report["density"]["d1_widest_page_distinct_forms"], 300)
        self.assertTrue(report["errors"]["example_texts_differ"])
        self.assertGreater(report["errors"]["sum_instead_of_join"]["silent_other_thought"], 0)
        self.assertEqual(report["errors"]["banks_swapped_still_in_corpus"], 0)
        self.assertFalse(report["errors"]["human_study"])

    def test_printed_pdfs_match_the_corpus(self) -> None:
        before = BS.current_hash()
        supervisor_d1 = OA.audit_d1(PACK / "Oracolo_D1_prototipo_A5.pdf", PACK / "P001_symboli.csv")
        supervisor_d3 = OA.audit_d3(PACK / "Oracolo_D3_prototipo_A5.pdf", PACK / "P001_symboli.csv")
        self.assertTrue(supervisor_d1["ok"], supervisor_d1)
        self.assertTrue(supervisor_d3["ok"], supervisor_d3)
        self.assertEqual(supervisor_d1["types"], {"RIFLESSIONE": 800, "CONSIGLIO_DIRETTO": 200})
        self.assertFalse(supervisor_d1["crossed_0742_1074_in_corpus"])
        written = OP.write_books()
        self.assertTrue(written["ok"], written)
        own_d1 = OA.audit_d1(Path(written["d1"]["path"]), PACK / "P001_symboli.csv")
        own_d3 = OA.audit_d3(Path(written["d3"]["path"]), PACK / "P001_symboli.csv")
        self.assertTrue(own_d1["ok"], own_d1)
        self.assertTrue(own_d3["ok"], own_d3)
        self.assertEqual(own_d1["clipped"], [])
        self.assertEqual(own_d3["clipped"], [])
        sample = OA.outside(Path(written["sample"]["path"]))
        self.assertEqual(sample, [])
        self.assertGreaterEqual(written["d1"]["min_point"], 7)
        self.assertEqual(BS.current_hash(), before)


if __name__ == "__main__":
    unittest.main()
