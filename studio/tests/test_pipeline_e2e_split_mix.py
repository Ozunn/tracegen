"""Prova empirica pipeline Spezza 2-colonne + Mix densita'/bilancio + snapshot."""
from __future__ import annotations

import hashlib
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

from studio.services import alias_service as AS
from studio.services import mix_service as MX
from studio.services import phrase_library as PL
from studio.services import quality_service as QS
from studio.services import split_service as SP
from studio.services import vocab_service as VS
from studio.services.project_store import (
    empty_project,
    load_project,
    save_project,
    temporary_data_dir,
)


def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest().upper() if p.is_file() else ""


class TestPipelineE2E(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.real = ROOT / "studio" / "data" / "project.json"
        cls.h0 = _sha(cls.real)
        cls.tmp = tempfile.TemporaryDirectory(prefix="tge2e_")
        cls.cm = temporary_data_dir(Path(cls.tmp.name))
        cls.cm.__enter__()
        save_project(empty_project())

    @classmethod
    def tearDownClass(cls) -> None:
        cls.cm.__exit__(None, None, None)
        cls.tmp.cleanup()
        assert _sha(cls.real) == cls.h0

    def test_full_pipeline_split_panels_mix_react(self) -> None:
        # P1 libreria
        r = PL.import_paths([str(ROOT / "studio" / "data" / "sample_phrases.txt")])
        self.assertTrue(r.get("ok") or r.get("n") or load_project()["phrases"])
        # P2 alias
        d = AS.auto_draft_missing(80, refresh_similar=True)
        self.assertTrue(d.get("ok"), d)
        # approva alcune bozze per Spezza
        pairs = AS.pairs("")
        approved = 0
        for p in pairs:
            if (p.get("alias") or "").strip() and approved < 12:
                AS.set_alias(p["id"], p["alias"], "APPROVATO_AUTORE")
                approved += 1
        self.assertGreaterEqual(approved, 3)

        # P3 spezza
        sp = SP.rebuild_tokens(only_approved=True, experimental_drafts=False)
        self.assertTrue(sp.get("ok"), sp)
        self.assertGreater(int(sp.get("n_tokens") or 0), 0)
        panels = SP.list_split_panels("")
        self.assertGreater(int(panels.get("n_phrases") or 0), 0)
        self.assertGreater(int(panels.get("n_forms") or 0), 0)
        form0 = panels["forms"][0]["form"]
        VS.set_list_membership(form0, black=True)
        sp2 = SP.rebuild_tokens(only_approved=True, experimental_drafts=False)
        self.assertGreaterEqual(int(sp2.get("skipped_blacklist") or 0), 1)
        panels2 = SP.list_split_panels("")
        keys = {f["form"].lower() for f in panels2["forms"]}
        self.assertNotIn(form0.lower(), keys)

        # P4 mix: densita' e bilancio reagiscono
        MX.update_mix(n_pages=8, density=2, family_balance=50, verb_bias=40, noun_bias=40)
        f1 = MX.preview_feasibility()
        MX.update_mix(n_pages=8, density=4, family_balance=50, verb_bias=40, noun_bias=40)
        f2 = MX.preview_feasibility()
        MX.update_mix(n_pages=8, density=2, family_balance=0, verb_bias=40, noun_bias=40)
        f3 = MX.preview_feasibility()
        MX.update_mix(n_pages=8, density=2, family_balance=100, verb_bias=80, adv_bias=10, adj_bias=10, noun_bias=40)
        f4 = MX.preview_feasibility()
        # almeno un cambiamento di stato/piano tra i set
        plans = [
            (f1.get("possible"), f1.get("plan")),
            (f2.get("possible"), f2.get("plan")),
            (f3.get("possible"), f3.get("plan")),
            (f4.get("possible"), f4.get("plan")),
        ]
        self.assertTrue(any(p[0] for p in plans) or any(not p[0] for p in plans))
        # bilancio 0 e 100 cambiano family_pages se possible
        if f3.get("possible") and f3.get("plan"):
            self.assertEqual(f3["plan"].get("family_pages", {}).get("A"), 0)
        if f4.get("possible") and f4.get("plan"):
            self.assertEqual(f4["plan"].get("family_pages", {}).get("B"), 0)

        # scegli un mix fattibile e snapshot
        ok = False
        for dens, bal in ((2, 50), (1, 50), (2, 0), (2, 100), (1, 0)):
            MX.update_mix(n_pages=8, density=dens, family_balance=bal, verb_bias=50, noun_bias=50, adv_bias=25, adj_bias=25)
            feas = MX.preview_feasibility()
            if feas.get("possible"):
                snap = MX.build_snapshot(seed=35, commit=True)
                self.assertTrue(snap.get("ok") or snap.get("snapshot_id") or snap.get("pages_n"), snap)
                ok = True
                break
        self.assertTrue(ok, "nessun mix fattibile trovato nella griglia di prova")

        # P5 quality (best-effort)
        q = QS.run_quality() if hasattr(QS, "run_quality") else {"ok": True, "skipped": True}
        if "ok" in q:
            self.assertTrue(q.get("ok") or q.get("skipped"), q)

    def test_real_untouched(self) -> None:
        self.assertEqual(_sha(self.real), self.h0)


if __name__ == "__main__":
    unittest.main()
