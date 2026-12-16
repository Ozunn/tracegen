"""Audit avversariale REV.3: tenta di smentire AUTO_SAFE, cifre, Lock, GUI wire."""
from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from studio.services.identity_pool import alias_eligible_for_productive_pool
from studio.services.phrase_library import import_paths
from studio.services.project_store import temporary_data_dir, save_project, load_project
from studio.services.sanify_service import propose_sanify


class TestFase7Adversarial(unittest.TestCase):
    def test_year_not_digit_letter_map(self) -> None:
        r = propose_sanify("Nel 2026 nacque un'idea.")
        self.assertIn("2026", r.get("proposed_text") or "")
        self.assertNotIn("2o26", (r.get("proposed_text") or "").lower())

    def test_auto_safe_does_not_fix_pe7sona(self) -> None:
        r = propose_sanify("Una pe7sona ascolta.")
        self.assertEqual(r.get("action"), "PROPOSE_REPAIR")
        self.assertNotEqual(r.get("action"), "AUTO_SAFE")

    def test_needs_context_no_invention(self) -> None:
        raw = "Il pensiero resta… [testo interrotto]"
        r = propose_sanify(raw)
        self.assertEqual(r.get("action"), "NEEDS_CONTEXT")
        prop = r.get("proposed_text") or ""
        self.assertNotIn("completato artificialmente", prop.lower())
        self.assertNotIn("finale inventata", prop.lower())

    def test_import_keeps_raw_on_propose(self) -> None:
        td = Path(tempfile.mkdtemp(prefix="tg_adv_"))
        with temporary_data_dir(td):
            save_project(
                {"phrases": [], "aliases": {}, "pipeline": {}, "vocabulary": {}}
            )
            sample = td / "adv.txt"
            sample.write_text("Una pe7sona nel 2026.\n", encoding="utf-8")
            out = import_paths([str(sample)], sanify=True)
            self.assertTrue(out.get("ok"))
            ph = load_project()["phrases"][0]
            self.assertEqual(ph.get("sanify_action"), "PROPOSE_REPAIR")
            self.assertIn("pe7sona", ph.get("text") or "")
            self.assertIn("2026", ph.get("text") or "")
            self.assertIn("persona", (ph.get("sanify_proposed") or "").lower())

    def test_lock_rejected_blocked(self) -> None:
        self.assertFalse(
            alias_eligible_for_productive_pool(
                {"locked": True, "status": "REJECTED", "identity_status": ""}
            )
        )

    def test_external_entry_runs(self) -> None:
        td = Path(tempfile.mkdtemp(prefix="tg_ext_"))
        inp = td / "in.jsonl"
        outp = td / "out.json"
        inp.write_text(
            json.dumps({"id": "a1", "text": "Nel 2026 pe7sona."}, ensure_ascii=False)
            + "\n",
            encoding="utf-8",
        )
        import subprocess
        import sys

        root = Path(__file__).resolve().parents[2]
        p = subprocess.run(
            [
                sys.executable,
                str(root / "studio/tools/sanify_external_entry.py"),
                "--input",
                str(inp),
                "--out",
                str(outp),
            ],
            cwd=str(root),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        self.assertEqual(p.returncode, 0, p.stderr)
        doc = json.loads(outp.read_text(encoding="utf-8"))
        self.assertEqual(doc.get("n"), 1)
        self.assertIn("2026", doc["rows"][0].get("proposed_text") or "")


if __name__ == "__main__":
    unittest.main()
