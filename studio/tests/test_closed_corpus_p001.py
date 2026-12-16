"""P001: catalogo, chiusura senza espandere il prodotto, porte, GUI."""
from __future__ import annotations

import hashlib
import itertools
import json
import math
import os
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
os.environ["TRACEGEN_DATA_DIR"] = tempfile.mkdtemp(prefix="tg_p001_")
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault("QT_QUICK_CONTROLS_STYLE", "Basic")

from studio.services import closed_corpus_oracle as OR
from studio.services import closed_corpus_parse as PARSE
from studio.services import closed_corpus_service as SVC


def _sha(path: Path) -> str:
    if not path.is_file():
        return ""
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _mini(block: str, left: list[str], right: list[str]) -> list[dict]:
    rows = []
    n = 0
    for a in left:
        for b in right:
            n += 1
            rows.append(
                {
                    "id": f"{block}-{n}",
                    "tokens": [a, b],
                    "symbols": ["square", "circle"],
                    "block_id": block,
                    "length": 2,
                    "role": "RIFLESSIONE",
                }
            )
    return rows


class ClosedCorpusP001Tests(unittest.TestCase):
    def test_a_catalog_closure_doors_and_sandbox(self) -> None:
        live = ROOT / "studio" / "data" / "project.json"
        current = ROOT / "Esperimenti" / "r00_u01_k0_lo" / "book_studio" / "bundles" / "CURRENT_BOOK.json"
        live_before = _sha(live)
        current_before = _sha(current)
        rows = PARSE.load_csv()
        validation = PARSE.validate_rows(rows, PARSE.load_txt_lines())
        self.assertTrue(validation["ok"], validation)
        self.assertEqual(validation["n"], 1000)
        self.assertEqual(validation["roles"]["RIFLESSIONE"], 800)
        self.assertEqual(validation["roles"]["CONSIGLIO_DIRETTO"], 200)
        oracle = OR.full_oracle(rows)
        self.assertEqual(oracle["blocks"]["blocks_n"], 40)
        self.assertEqual(oracle["blocks"]["closed_n"], 40)
        self.assertEqual(oracle["best_closed"]["sentences"], 25)
        self.assertTrue(oracle["best_closed"]["exhaustive"])
        corpus = {tuple(r["tokens"]) for r in rows}
        for stat in oracle["signatures"]:
            self.assertGreater(stat["product"], stat["n"])
            witness = tuple(stat["witness"])
            self.assertEqual(len(witness), len(stat["signature"]))
            self.assertNotIn(witness, corpus)
            sizes = []
            grouped = [r for r in rows if tuple(r["symbols"]) == tuple(stat["signature"])]
            for i in range(len(stat["signature"])):
                sizes.append(len({r["tokens"][i] for r in grouped}))
            self.assertEqual(stat["product"], math.prod(sizes))
            self.assertLess(len(witness), 8)
        block = [r for r in rows if r["block_id"] == "P001-B01"]
        stat = OR.assess(block)
        grid = set(itertools.product(*[sorted({r["tokens"][i] for r in block}) for i in range(3)]))
        self.assertEqual(grid, {tuple(r["tokens"]) for r in block})
        self.assertTrue(stat["closed"])
        self.assertLessEqual(len(grid), 25)
        a = _mini("A", ["ascoltare", "attendere"], ["pazienza", "misura"])
        b = _mini("B", ["cambiare"], ["fatica"])
        self.assertTrue(OR.assess(a)["closed"])
        fused = OR.assess(a + b)
        self.assertFalse(fused["closed"])
        self.assertGreater(fused["intruder_n"], 0)
        self.assertNotIn(tuple(fused["witness"]), {tuple(r["tokens"]) for r in a + b})
        again = PARSE.merge_catalog(rows, rows)
        self.assertEqual(again["skipped_same"], 1000)
        self.assertEqual(len(again["rows"]), 1000)
        clash = dict(rows[0])
        clash["text_sha256"] = "diverso"
        bad = PARSE.merge_catalog(rows[:1], [clash])
        self.assertFalse(bad["ok"])
        self.assertEqual(bad["rows"][0]["text_sha256"], rows[0]["text_sha256"])
        extra = dict(rows[0])
        extra["id"] = "P001-X1"
        extra["pack_id"] = "P002_MINIMO"
        grown = PARSE.merge_catalog(rows, [extra])
        self.assertEqual(grown["added"], 1)
        self.assertEqual(len(grown["rows"]), 1001)
        summary = SVC.run()
        self.assertTrue(summary["ok"], summary)
        self.assertEqual(summary["n"], 1000)
        self.assertEqual(summary["best_closed_sentences"], 25)
        self.assertEqual(summary["without_rectangle"], 800)
        self.assertEqual(summary["with_rectangle"], 200)
        self.assertNotEqual(summary["five_word_roles"]["CONSIGLIO_DIRETTO"], 200)
        self.assertTrue(summary["door"]["alter_changes_result"])
        self.assertTrue(summary["door"]["inert_door_same_result"])
        self.assertFalse(summary["door"]["producer_flag_read"])
        self.assertEqual(_sha(live), live_before)
        self.assertEqual(_sha(current), current_before)
        self.assertFalse(summary["sandbox"]["ok"])
        self.assertEqual(summary["sandbox"]["reason"], "avvio_separato_rimosso")
        alien = tuple((summary["paths"].get("frase_estranea") or {}).get("text", "").split())
        if alien and alien[0]:
            self.assertNotIn(alien, corpus)

    def test_b_pack_panel_opens(self) -> None:
        from PySide6.QtCore import QObject, QUrl
        from PySide6.QtGui import QGuiApplication
        from PySide6.QtQml import QQmlApplicationEngine, QQmlExpression, qmlContext
        from PySide6.QtQuickControls2 import QQuickStyle
        from PySide6.QtTest import QTest

        from studio.bridge import StudioBridge
        from studio.theme_colors import ThemeColors

        QQuickStyle.setStyle("Basic")
        app = QGuiApplication.instance() or QGuiApplication([])
        warnings: list[str] = []
        bridge = StudioBridge()
        engine = QQmlApplicationEngine()
        engine.warnings.connect(lambda errs: warnings.extend(str(e.toString()) for e in errs))
        engine.addImportPath(str(ROOT / "studio" / "qml"))
        engine.rootContext().setContextProperty("bridge", bridge)
        engine.rootContext().setContextProperty("Theme", ThemeColors())
        engine.load(QUrl.fromLocalFile(str(ROOT / "studio" / "qml" / "main.qml")))
        self.assertTrue(engine.rootObjects(), warnings)
        win = engine.rootObjects()[0]

        def pump(times: int = 6) -> None:
            for _ in range(times):
                app.processEvents()
                QTest.qWait(40)

        expr = QQmlExpression(qmlContext(win), win, "packPopup.open()")
        expr.evaluate()
        self.assertFalse(expr.hasError(), expr.error().toString() if expr.hasError() else "")
        pump(8)
        body = win.findChild(QObject, "packBody")
        self.assertIsNotNone(body, warnings)
        text = str(body.property("text"))
        self.assertIn("libreria", text.casefold())
        shot = SVC.OUT / "evidence"
        shot.mkdir(parents=True, exist_ok=True)
        self.assertTrue(win.grabWindow().save(str(shot / "pack_pannello.png")))
