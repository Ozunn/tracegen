"""036: densita' tipografica distinta dal motore; max_occ; no auto-AMMESSA."""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from studio.services import editorial_classify as EC
from studio.services import mix_service as MX
from studio.services.project_store import empty_project, save_project, temporary_data_dir


class Test036MixDensityAlign(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory(prefix="tg036d_")
        self._ctx = temporary_data_dir(Path(self._tmp.name))
        self._ctx.__enter__()
        MX.clear_live_mix()
        proj = empty_project()
        toks = []
        for role, n in (("VERB", 30), ("ADV", 30), ("ADJ", 30), ("NOUN", 30)):
            for i in range(n):
                toks.append({"form": f"{role[0].lower()}{i}", "role": role})
        proj["tokens"] = toks
        save_project(proj)

    def tearDown(self) -> None:
        MX.clear_live_mix()
        self._ctx.__exit__(None, None, None)
        self._tmp.cleanup()

    def test_words_per_page_not_mapped_to_density(self) -> None:
        r = MX.update_mix(
            n_pages=100,
            density=2,
            words_per_page=60,
            max_occ=1,
            family_balance=0,
            verb_bias=25,
            adv_bias=25,
            adj_bias=25,
            noun_bias=25,
            persist=False,
        )
        feas = r["feasibility"]
        self.assertEqual(feas.get("words_per_page_target"), 60)
        self.assertEqual(feas.get("engine_forms_per_page"), 2)
        self.assertEqual(feas.get("typo_forms_min_cap"), 6000)
        self.assertFalse(feas.get("typo_feasible_pool"))
        # 60 tipografiche NON implica density motore 1
        self.assertNotEqual(feas.get("density"), 1)

    def test_max_occ_exposed(self) -> None:
        r = MX.update_mix(
            n_pages=8,
            density=2,
            words_per_page=60,
            max_occ=5,
            family_balance=50,
            verb_bias=25,
            adv_bias=25,
            adj_bias=25,
            noun_bias=25,
            persist=False,
        )
        self.assertEqual(r["feasibility"].get("max_occ"), 5)

    def test_no_auto_ammessa(self) -> None:
        r = EC.classify_form_editorial("casa", ["NOUN"])
        self.assertEqual(r["status"], "DA_VALUTARE")
        r2 = EC.classify_form_editorial("123", [])
        self.assertEqual(r2["status"], "ESCLUSA")
        r3 = EC.classify_form_editorial("Mario", ["NPR"])
        self.assertEqual(r3["status"], "CONTESTUALE")


if __name__ == "__main__":
    unittest.main()
