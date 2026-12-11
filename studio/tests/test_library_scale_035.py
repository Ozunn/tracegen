"""Pipeline libreria: >=100 frasi, due fonti, merge annotazioni non distruttivo."""
from __future__ import annotations

import hashlib
import json
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

from studio.services import alias_service as AS
from studio.services import phrase_library as PL
from studio.services import quality_service as QS
from studio.services.project_store import (
    empty_project,
    load_project,
    save_project,
    temporary_data_dir,
)


def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest().upper() if p.is_file() else ""


class TestLibraryScale035(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.real = ROOT / "studio" / "data" / "project.json"
        cls.h0 = _sha(cls.real)
        cls.tmp = tempfile.TemporaryDirectory(prefix="tg035lib_")
        cls.cm = temporary_data_dir(Path(cls.tmp.name))
        cls.cm.__enter__()
        save_project(empty_project())
        td = Path(cls.tmp.name)
        cls.lib_a = td / "lib_a.txt"
        cls.lib_b = td / "lib_b.txt"
        lines_a = [f"Frase campione alfa numero {i} per collaudo libreria." for i in range(1, 56)]
        lines_b = [f"Frase campione beta numero {i} per collaudo libreria." for i in range(1, 56)]
        cls.lib_a.write_text("\n".join(lines_a) + "\n", encoding="utf-8")
        cls.lib_b.write_text("\n".join(lines_b) + "\n", encoding="utf-8")

    @classmethod
    def tearDownClass(cls) -> None:
        cls.cm.__exit__(None, None, None)
        cls.tmp.cleanup()
        assert _sha(cls.real) == cls.h0

    def test_two_libraries_at_least_100(self) -> None:
        r1 = PL.import_paths([str(self.lib_a)])
        self.assertTrue(r1.get("ok"), msg=r1)
        r2 = PL.import_paths([str(self.lib_b)])
        self.assertTrue(r2.get("ok"), msg=r2)
        rows = PL.list_phrases("")
        self.assertGreaterEqual(len(rows), 100)
        ids = [r["id"] for r in rows]
        self.assertEqual(len(ids), len(set(ids)))
        sources = {r.get("source") for r in rows}
        self.assertGreaterEqual(len(sources), 2)

    def test_alias_status_and_annotation_merge(self) -> None:
        if len(PL.list_phrases("")) < 100:
            PL.import_paths([str(self.lib_a), str(self.lib_b)])
        pid = load_project()["phrases"][0]["id"]
        bad = AS.set_alias(pid, "alias_x", "BOGUS")
        self.assertFalse(bad.get("ok"))
        ok = AS.set_alias(pid, "alias_x", "BOZZA")
        self.assertTrue(ok.get("ok"), msg=ok)
        a1 = QS.add_annotation(pid, "S1", note="prima")
        self.assertTrue(a1.get("ok"), msg=a1)
        before_n = len((load_project().get("quality") or {}).get("annotations") or [])
        self.assertGreaterEqual(before_n, 1)
        # import merge: non deve cancellare annotazioni esistenti
        td = Path(self.tmp.name)
        batch = td / "ann.json"
        batch.write_text(
            json.dumps(
                {
                    "annotations": [
                        {"phrase_id": pid, "grade": "S2", "note": "seconda"}
                    ]
                }
            ),
            encoding="utf-8",
        )
        imp = QS.import_annotations(str(batch))
        self.assertTrue(imp.get("ok"), msg=imp)
        self.assertTrue(imp.get("merged"))
        after_n = len((load_project().get("quality") or {}).get("annotations") or [])
        self.assertGreaterEqual(after_n, before_n)
        orphan = QS.add_annotation("id_inesistente_xyz", "S3")
        self.assertFalse(orphan.get("ok"))

    def test_real_project_untouched(self) -> None:
        self.assertEqual(_sha(self.real), self.h0)


if __name__ == "__main__":
    unittest.main()
