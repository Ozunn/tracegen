"""Prove bottone setaccio libro-oracolo (INT + trattini + seed)."""
from __future__ import annotations

import unittest

from studio.services import editorial_classify as EC
from studio.services import vocab_frequency as VF
from studio.services import vocab_sieve as VS


class TestVocabSieve(unittest.TestCase):
    def test_int_excluded(self) -> None:
        r = EC.classify_form_editorial("boh", ["INT"])
        self.assertEqual(r["status"], "ESCLUSA")
        self.assertEqual(r["reason_code"], "morph_interjections")

    def test_hyphen_excluded(self) -> None:
        r = EC.classify_form_editorial("a-storico", ["ADJ:pos+m+s"])
        self.assertEqual(r["status"], "ESCLUSA")
        self.assertEqual(r["reason_code"], "hyphen_compounds")
        self.assertTrue(VS.is_hyphen_compound("a-storico"))
        self.assertTrue(VS.is_hyphen_compound("afro-americano"))

    def test_function_and_noun_kept(self) -> None:
        a = EC.classify_form_editorial("a", ["PRE"])
        self.assertEqual(a["status"], "DA_VALUTARE")
        cane = EC.classify_form_editorial("cane", ["NOUN-M:s"])
        self.assertEqual(cane["status"], "DA_VALUTARE")
        self.assertFalse(VS.is_hyphen_compound("a"))
        self.assertFalse(VS.is_hyphen_compound("cane"))

    def test_zipf_still_soft(self) -> None:
        pref = VF.frequency_preference("cane")
        self.assertFalse(pref.get("hard_exclude"))

    def test_collectors_nonempty(self) -> None:
        ints = VS.collect_int_forms(limit=200)
        hyps = VS.collect_hyphen_forms(limit=200)
        self.assertGreater(len(ints), 10)
        self.assertGreater(len(hyps), 10)
        self.assertTrue(any(VS.is_hyphen_compound(h) for h in hyps[:20]))

    def test_run_sieve_pack_report(self) -> None:
        before_int = set(x.casefold() for x in VS.collect_int_forms(limit=50))
        out = VS.run_sieve_pack(
            ["morph_interjections", "hyphen_compounds", "structural_digits"]
        )
        self.assertTrue(out.get("ok"), out)
        self.assertEqual(out.get("policy"), VS.SIEVE_POLICY_ID)
        self.assertGreaterEqual(int(out.get("blacklist_n") or 0), 1)
        self.assertIn("details", out)
        ids = {d.get("id") for d in out.get("details") or []}
        self.assertIn("morph_interjections", ids)
        self.assertIn("hyphen_compounds", ids)
        self.assertIn("structural_digits", ids)
        self.assertTrue(before_int)


if __name__ == "__main__":
    unittest.main()
