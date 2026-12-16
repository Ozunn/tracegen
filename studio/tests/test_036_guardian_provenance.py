"""036: Guardian indipendente + ban/restore + provenienza."""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from studio.services import exclusion_registry as ER
from studio.services import guardian as GU
from studio.services import provenance as PV
from studio.services import split_service as SP
from studio.services.project_store import empty_project, save_project, temporary_data_dir


class Test036GuardianProvenance(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory(prefix="tg036g_")
        self._ctx = temporary_data_dir(Path(self._tmp.name))
        self._ctx.__enter__()
        proj = empty_project()
        proj["phrases"] = [
            {
                "id": "ph_a",
                "n": 1,
                "text": "La pace apre lo sguardo quieto.",
                "source": "t",
                "rights": "ADMISSIBLE",
            }
        ]
        proj["aliases"] = {
            "ph_a": {
                "phrase_id": "ph_a",
                "alias": "La pace apre lo sguardo quieto.",
                "status": "BOZZA",
                "not_certified": True,
            }
        }
        save_project(proj)
        SP.rebuild_tokens(only_approved=False, experimental_drafts=True)

    def tearDown(self) -> None:
        self._ctx.__exit__(None, None, None)
        self._tmp.cleanup()

    def test_ban_restore_changes_tokens(self) -> None:
        before = SP.rebuild_tokens(only_approved=False, experimental_drafts=True)
        n0 = before.get("n_tokens")
        ex = ER.add_exclusion(
            object_type="forma",
            key="pace",
            reason_code="test",
            persist=True,
        )
        mid = SP.rebuild_tokens(only_approved=False, experimental_drafts=True)
        self.assertLess(mid.get("n_tokens"), n0)
        ER.restore_exclusion(ex["row"]["id"], persist=True)
        end = SP.rebuild_tokens(only_approved=False, experimental_drafts=True)
        self.assertEqual(end.get("n_tokens"), n0)

    def test_provenance_chain(self) -> None:
        tr = PV.trace_form("pace")
        self.assertTrue(tr.get("ok"))
        self.assertGreaterEqual(tr.get("n_chains"), 1)
        ch = tr["chains"][0]
        self.assertEqual(ch["source"]["phrase_id"], "ph_a")
        self.assertIn("pace", (ch["alias"]["text"] or "").casefold())
        self.assertEqual(ch["token"]["form"].casefold(), "pace")

    def test_guardian_snapshot_gone(self) -> None:
        from studio.services.project_store import load_project, save_project

        proj = load_project()
        proj["snapshot_id"] = "snap_inesistente_036"
        save_project(proj)
        g = GU.check_project_consistency()
        self.assertEqual(g.get("status"), "FAIL")
        self.assertTrue(any(i.get("code") == "snapshot_gone" for i in g.get("issues") or []))


if __name__ == "__main__":
    unittest.main()
