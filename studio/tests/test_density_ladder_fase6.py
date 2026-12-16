"""Fase 6 — ladder densita' onesta (no claim 100x300 finto)."""
from __future__ import annotations

import json
import unittest
from pathlib import Path

from studio.services.product_density_ladder import LADDER, ladder_probe, snapshot_vs_target


_SNAP = (
    Path(__file__).resolve().parents[2]
    / "studio"
    / "data"
    / "snapshots"
    / "snap_20261211_171303_5e4e3a.json"
)


class TestDensityLadderFase6(unittest.TestCase):
    def test_ladder_has_target_step(self) -> None:
        labels = [s["label"] for s in LADDER]
        self.assertIn("target_104x300", labels)
        self.assertIn("micro_8x2", labels)

    def test_ladder_probe_no_false_claim(self) -> None:
        r = ladder_probe(tokens=[])
        self.assertTrue(r.get("ok"))
        self.assertFalse(r.get("claims_100x300"))
        self.assertFalse((r.get("product_target") or {}).get("demonstrated"))
        self.assertEqual(len(r.get("steps") or []), len(LADDER))
        # pool vuoto: tutto bloccato o non dimostrabile
        for step in r["steps"]:
            if step["density"] >= 2:
                self.assertFalse(step.get("ok"), msg=step)

    def test_build_book_8x2_respects_global_max_occ(self) -> None:
        """Radice: A/B non devono riusare forme con max_occ=1 (falso verde feasibility)."""
        import sys
        from pathlib import Path

        from studio.services import mix_engine as ME
        from studio.services.project_store import load_project
        from studio.services.split_service import list_tokens

        lab = Path(__file__).resolve().parents[2] / "Esperimenti" / "r00_u01_k0_lo"
        if str(lab) not in sys.path:
            sys.path.insert(0, str(lab))
        toks = list(list_tokens() or []) or list(load_project().get("tokens") or [])
        if len(toks) < 10:
            self.skipTest("token Spezza insufficienti")
        mix = {
            "n_pages": 8,
            "density": 2,
            "verb_bias": 25,
            "adv_bias": 25,
            "adj_bias": 25,
            "noun_bias": 25,
            "family_balance": 50,
            "max_occ": 1,
        }
        b = ME.build_book(toks, mix, seed=35)
        self.assertTrue(b.get("ok"), msg=b)
        aud = b.get("audit") or {}
        self.assertTrue(aud.get("ok"), msg=aud)
        self.assertEqual(aud.get("duplicate_pages") or [], [])
        self.assertEqual(aud.get("frequency_issues") or [], [])

    def test_snapshot_vs_target_shape(self) -> None:
        snap = json.loads(_SNAP.read_text(encoding="utf-8"))
        out = snapshot_vs_target(snap)
        self.assertFalse(out.get("claims_100x300"))
        self.assertIn("snapshot_density", out)
        self.assertIn("ladder", out)


if __name__ == "__main__":
    unittest.main()
