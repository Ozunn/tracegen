"""Prove Rastrello: manifesto JSON + filtri selettivi."""
from __future__ import annotations

import unittest

from studio.services import editorial_classify as EC
from studio.services import rastrello_service as RST
from studio.services import vocab_frequency as VF
from studio.services import vocab_sieve as VS


class TestRastrello(unittest.TestCase):
    def test_registry_loads(self) -> None:
        RST.clear_cache()
        gui = RST.list_filters_for_gui()
        self.assertTrue(gui.get("ok"), gui)
        self.assertGreaterEqual(gui.get("n_checkable") or 0, 10)
        self.assertGreaterEqual(gui.get("n_documented_only") or 0, 1)
        self.assertTrue(any(i.get("locked") for i in (gui.get("invariants") or [])))

    def test_prefs_roundtrip(self) -> None:
        ids = ["morph_interjections", "hyphen_compounds"]
        r = RST.save_rastrello_prefs(ids)
        self.assertTrue(r.get("ok"))
        # sticky: possono restare anche altri gia' applicati al dizionario
        self.assertTrue(set(ids) <= set(RST.get_saved_enabled()))

    def test_applied_filters_stay_checked(self) -> None:
        RST.clear_cache()
        # Simula esecuzione: mark + tentativo di spegnere
        from studio.services import rastrello_prefs as RP

        reg = RST.load_filter_registry()
        RP.mark_applied(reg, ["lexicon_obscenity", "hyphen_compounds"])
        RST.save_rastrello_prefs(["hyphen_compounds"])
        enabled = set(RST.get_saved_enabled())
        self.assertIn("lexicon_obscenity", enabled)
        self.assertIn("hyphen_compounds", enabled)
        applied = set(RST.get_applied_ids())
        self.assertIn("lexicon_obscenity", applied)

    def test_hyphen_off_skips_hyphen_filter(self) -> None:
        # Solo INT: il report non deve includere hyphen_compounds eseguito
        out = RST.run_rastrello(["morph_interjections"])
        self.assertTrue(out.get("ok"), out)
        ids = {d.get("id") for d in (out.get("details") or [])}
        self.assertIn("morph_interjections", ids)
        self.assertNotIn("hyphen_compounds", ids)

    def test_classify_still_oracle(self) -> None:
        self.assertEqual(
            EC.classify_form_editorial("boh", ["INT"])["status"], "ESCLUSA"
        )
        self.assertEqual(
            EC.classify_form_editorial("a-storico", ["ADJ:pos+m+s"])["status"],
            "ESCLUSA",
        )
        self.assertEqual(
            EC.classify_form_editorial("cane", ["NOUN-M:s"])["status"], "DA_VALUTARE"
        )
        self.assertFalse(VF.frequency_preference("cane").get("hard_exclude"))

    def test_compat_sieve_pack(self) -> None:
        out = VS.run_sieve_pack(["morph_interjections"])
        self.assertTrue(out.get("ok"))
        self.assertIn("Rastrello", out.get("message") or "")


if __name__ == "__main__":
    unittest.main()
