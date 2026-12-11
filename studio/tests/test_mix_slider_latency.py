"""Prove empiriche: anteprima Mix senza save/dataChanged vs commit su disco."""
from __future__ import annotations

import json
import tempfile
import time
import unittest
from pathlib import Path

from studio.services import mix_service as MX
from studio.services.project_store import (
    empty_project,
    load_project,
    project_path,
    save_project,
    temporary_data_dir,
)


def _seed_tokens(n: int = 40) -> list[dict]:
    roles = ["VERB", "ADV", "ADJ", "NOUN"]
    out = []
    for i in range(n):
        out.append(
            {
                "form": f"forma{i}",
                "role": roles[i % 4],
                "lemma": f"lem{i}",
                "family_hint": "A" if i % 2 == 0 else "B",
            }
        )
    return out


class MixSliderLatencyTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self._ctx = temporary_data_dir(Path(self._tmp.name))
        self._ctx.__enter__()
        MX.clear_live_mix()
        proj = empty_project()
        # gonfia il JSON come in produzione (~liste grandi) per stress save
        proj["phrases"] = [
            {"id": f"ph_{i}", "text": ("parola " * 40) + str(i), "source": "t"}
            for i in range(200)
        ]
        proj["tokens"] = _seed_tokens(80)
        save_project(proj)

    def tearDown(self) -> None:
        MX.clear_live_mix()
        self._ctx.__exit__(None, None, None)
        self._tmp.cleanup()

    def test_preview_does_not_touch_disk(self) -> None:
        pp = project_path()
        before = pp.read_bytes()
        mtime = pp.stat().st_mtime_ns
        r = MX.update_mix(
            n_pages=20,
            density=3,
            family_balance=25,
            verb_bias=40,
            adv_bias=20,
            adj_bias=20,
            noun_bias=20,
            persist=False,
        )
        self.assertTrue(r.get("ok"))
        self.assertFalse(r.get("persisted"))
        self.assertIn("feasibility", r)
        after = pp.read_bytes()
        self.assertEqual(before, after)
        self.assertEqual(mtime, pp.stat().st_mtime_ns)
        disk_mix = load_project().get("mix") or {}
        self.assertNotEqual(int(disk_mix.get("n_pages") or 0), 20)
        self.assertEqual(int(MX.effective_mix().get("n_pages")), 20)

    def test_commit_writes_disk(self) -> None:
        r = MX.update_mix(
            n_pages=24,
            density=2,
            family_balance=50,
            verb_bias=25,
            adv_bias=25,
            adj_bias=25,
            noun_bias=25,
            persist=True,
        )
        self.assertTrue(r.get("persisted"))
        disk = load_project().get("mix") or {}
        self.assertEqual(int(disk.get("n_pages")), 24)
        self.assertIsNone(MX._live_mix)  # noqa: SLF001

    def test_preview_faster_than_commit_burst(self) -> None:
        # 25 tick come durante un drag
        t0 = time.perf_counter()
        for i in range(25):
            MX.update_mix(
                n_pages=8 + (i % 5) * 4,
                density=2 + (i % 3),
                family_balance=10 * (i % 11),
                verb_bias=30,
                adv_bias=20,
                adj_bias=25,
                noun_bias=25,
                persist=False,
            )
        preview_ms = (time.perf_counter() - t0) * 1000

        t0 = time.perf_counter()
        for i in range(25):
            MX.update_mix(
                n_pages=8 + (i % 5) * 4,
                density=2 + (i % 3),
                family_balance=10 * (i % 11),
                verb_bias=30,
                adv_bias=20,
                adj_bias=25,
                noun_bias=25,
                persist=True,
            )
        commit_ms = (time.perf_counter() - t0) * 1000

        avg_p = preview_ms / 25
        avg_c = commit_ms / 25
        report = {
            "preview_burst_ms": round(preview_ms, 1),
            "commit_burst_ms": round(commit_ms, 1),
            "preview_avg_ms": round(avg_p, 2),
            "commit_avg_ms": round(avg_c, 2),
            "speedup": round(commit_ms / max(preview_ms, 0.001), 2),
        }
        out = Path(__file__).resolve().parents[1] / "out" / "mix_latency_bench.json"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(report, indent=2), encoding="utf-8")
        # soglie empiriche: anteprima deve essere nettamente piu' veloce del commit
        self.assertLess(avg_p, 25.0, report)
        self.assertGreater(commit_ms, preview_ms * 1.5, report)

    def test_bridge_preview_no_notify(self) -> None:
        from PySide6.QtCore import QCoreApplication
        import sys

        app = QCoreApplication.instance() or QCoreApplication(sys.argv)
        from studio.bridge import StudioBridge

        br = StudioBridge()
        hits = {"n": 0}
        br.dataChanged.connect(lambda: hits.__setitem__("n", hits["n"] + 1))
        before = hits["n"]
        br.previewMix(12, 2, 25, 25, 25, 25, 50)
        self.assertEqual(hits["n"], before)
        br.updateMix(16, 2, 25, 25, 25, 25, 50)
        self.assertGreater(hits["n"], before)
        _ = app


if __name__ == "__main__":
    unittest.main()
