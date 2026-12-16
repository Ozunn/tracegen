"""036 REV.A — pilota alias (>=100, diritti, no APPROVED_AUTHOR)."""
from __future__ import annotations

import json
import unittest
from pathlib import Path

from studio.services.alias_pilot_reva import audit_alias_row

ROOT = Path(__file__).resolve().parents[2]
PILOT = ROOT / "studio" / "out" / "run_036" / "alias_pilot_036_reva.jsonl"


def _load_rows() -> list[dict]:
    self_path = PILOT
    if not self_path.is_file():
        return []
    out: list[dict] = []
    for line in self_path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            out.append(json.loads(line))
    return out


class Test036RevaAliasPilot(unittest.TestCase):
    def test_pilot_file_at_least_100(self) -> None:
        rows = _load_rows()
        self.assertGreaterEqual(len(rows), 100, "pilota alias insufficiente")

    def test_no_approved_author_or_identity_batch(self) -> None:
        for row in _load_rows():
            self.assertNotEqual(row.get("status"), "APPROVED_AUTHOR")
            author = str(row.get("batch_author") or row.get("author") or "")
            self.assertFalse(author.startswith("identity_"))

    def test_audit_pass_and_rights_ok(self) -> None:
        rows = _load_rows()
        self.assertGreaterEqual(len(rows), 100)
        fails = []
        for row in rows:
            aud = audit_alias_row(row)
            if not aud.get("pass"):
                fails.append((row.get("phrase_id"), aud.get("reasons")))
            rights = row.get("rights") or {}
            if isinstance(rights, dict):
                self.assertFalse(rights.get("quarantine"))
                self.assertIn(
                    str(rights.get("declared") or ""),
                    {"author_owned", "ADMISSIBLE"},
                )
                eff = str(rights.get("effective") or "")
                self.assertNotEqual(eff, "RIGHTS_UNVERIFIED")
            self.assertTrue(row.get("not_certified"))
        self.assertFalse(fails, f"audit fallite: {fails[:5]}")

    def test_variety_not_only_positive_samples(self) -> None:
        rows = _load_rows()
        themes = {t for row in rows for t in (row.get("themes") or [])}
        self.assertIn("dolore", themes)
        self.assertTrue({"consapevolezza", "memoria", "tempo"} & themes)


if __name__ == "__main__":
    unittest.main()