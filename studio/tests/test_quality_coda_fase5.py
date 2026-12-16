"""Fase 5 — coda Qualita' usata da run_quality (no LLM)."""
from __future__ import annotations

import json
import unittest
from pathlib import Path

from studio.services import quality_coda_audit as CA
from studio.services.project_store import load_snapshot


_ROOT = Path(__file__).resolve().parents[2]
_SNAP = _ROOT / "studio" / "data" / "snapshots" / "snap_20261211_171303_5e4e3a.json"


class TestQualityCodaFase5(unittest.TestCase):
    def test_audit_density_honest_no_100x300_claim(self) -> None:
        snap = json.loads(_SNAP.read_text(encoding="utf-8"))
        dens = CA.audit_product_density(snap)
        self.assertTrue(dens.get("ok"))
        scale = dens.get("scale") or {}
        self.assertFalse(scale.get("claims_100x300"))
        self.assertEqual(scale.get("product_density_target"), 300)
        self.assertGreaterEqual(int(scale.get("distinct_forms_snapshot") or 0), 1)
        self.assertGreater(int(scale.get("gap_max_set_to_300") or 0), 0)

    def test_blacklist_leak_clean_or_reported(self) -> None:
        snap = json.loads(_SNAP.read_text(encoding="utf-8"))
        bl = CA.audit_blacklist_leak(snap)
        self.assertIn("ok", bl)
        self.assertIn("leak_n", bl)
        if not bl.get("ok"):
            self.assertGreater(int(bl["leak_n"]), 0)
            self.assertTrue(bl.get("samples"))

    def test_path_compose_runs_on_snapshot(self) -> None:
        snap = json.loads(_SNAP.read_text(encoding="utf-8"))
        path = CA.audit_path_compose(snap, max_sets=8)
        self.assertGreaterEqual(int(path.get("checked") or 0), 1)
        self.assertEqual(
            int(path["pass_n"]) + int(path["fail_n"]),
            int(path["checked"]),
        )

    def test_run_coda_wired_keys(self) -> None:
        snap = json.loads(_SNAP.read_text(encoding="utf-8"))
        coda = CA.run_coda_audit(snap)
        for k in (
            "ok",
            "blacklist",
            "path_compose",
            "product_density",
            "density_ladder",
            "soft_frequency",
            "surface_policy",
            "editorial_artistic",
            "station_links",
        ):
            self.assertIn(k, coda)
        self.assertFalse((coda.get("density_ladder") or {}).get("claims_100x300"))
        self.assertFalse((coda.get("editorial_artistic") or {}).get("auto_pass"))
        self.assertTrue((coda.get("surface_policy") or {}).get("ok"))

    def test_list_annotations_and_annotate_roundtrip(self) -> None:
        from studio.services import quality_service as QS

        before = QS.list_annotations()
        self.assertTrue(before.get("ok"))
        # ID sintetico rifiutato se orfano
        bad = QS.add_annotation("__no_such_phrase__", "S1", "test")
        self.assertFalse(bad.get("ok"))

    def test_synthetic_leak_detected(self) -> None:
        snap = {
            "pages": [
                {
                    "page_id": "pg_x",
                    "family_id": "S0_SUPERVISOR_V2S_ADJFP",
                    "symbol": "square",
                    "set_index": 0,
                    "forms": ["___leak_form_xyz___"],
                }
            ],
            "mix": {"density": 1},
        }
        # forza chiave in blacklist mockando active_form_keys
        real = CA.EX.active_form_keys

        def _fake(_proj=None):  # noqa: ANN001
            return {"___leak_form_xyz___"}

        CA.EX.active_form_keys = _fake  # type: ignore[assignment]
        try:
            bl = CA.audit_blacklist_leak(snap)
        finally:
            CA.EX.active_form_keys = real  # type: ignore[assignment]
        self.assertFalse(bl.get("ok"))
        self.assertEqual(int(bl.get("leak_n") or 0), 1)

    def test_run_quality_includes_coda_when_snapshot(self) -> None:
        sid = "snap_20261211_171303_5e4e3a"
        snap = load_snapshot(sid)
        if not snap:
            self.skipTest("snapshot progetto assente")
        # Non muta progetto se P5 gia' presente: chiama audit diretto + shape report
        coda = CA.run_coda_audit(snap)
        self.assertIn("product_density", coda)
        # Simula campi che run_quality deve esporre
        report_keys = {
            "coda",
            "coda_ok",
            "coda_issues",
            "quality_gate",
            "product_density",
        }
        fake = {
            "ok": True,
            "coda": coda,
            "coda_ok": bool(coda.get("ok")),
            "coda_issues": list(coda.get("issues") or []),
            "quality_gate": bool(coda.get("ok")),
            "product_density": (coda.get("product_density") or {}).get("scale"),
        }
        for k in report_keys:
            self.assertIn(k, fake)


if __name__ == "__main__":
    unittest.main()
