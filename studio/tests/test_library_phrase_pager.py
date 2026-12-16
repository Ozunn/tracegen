"""Pagine Frasi + anteprima: selezione, numero pagina, lettera."""
from __future__ import annotations

import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

_TMP = tempfile.mkdtemp(prefix="tg_libpage_")
os.environ["TRACEGEN_DATA_DIR"] = _TMP
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault("QT_QUICK_CONTROLS_STYLE", "Basic")


def _phrases() -> list[dict]:
    texts = []
    texts.append("Alba quieta nel prato verde oggi")
    for i in range(1, 10):
        texts.append(f"Bella nota {i} sul mare calmo oggi")
    texts.append("È sera nel bosco quieto adesso")
    for i in range(11, 25):
        texts.append(f"Cala il vento {i} sul colle verde oggi")
    texts.append("Mare aperto chiama la barca lenta")
    for i in range(26, 40):
        texts.append(f"Nota dolce {i} sale dal bosco quieto")
    texts.append("Zefiro leggero muove le foglie ora")
    for i in range(41, 45):
        texts.append(f"Vela bianca {i} torna verso riva calma")
    rows = []
    for i, text in enumerate(texts):
        rows.append({
            "id": f"ph_t{i:02d}",
            "n": i + 1,
            "text": text,
            "source": "prova",
            "provenance": "Prova pagine",
            "source_path": "",
            "rights": "ADMISSIBLE",
            "screen": {
                "status": "AMMESSA_MECCANICA",
                "ok_mechanical": True,
                "reasons": [],
            },
        })
    return rows


def _write_fixture() -> None:
    from studio.services.project_store import empty_project

    data = Path(_TMP)
    data.mkdir(parents=True, exist_ok=True)
    proj = empty_project()
    proj["phrases"] = _phrases()
    vocab = proj.get("vocabulary") if isinstance(proj.get("vocabulary"), dict) else {}
    vocab["blacklist"] = []
    vocab["whitelist"] = []
    vocab["seed_noise_v1"] = True
    vocab["seed_noise_v2"] = True
    proj["vocabulary"] = vocab
    (data / "project.json").write_text(
        json.dumps(proj, ensure_ascii=False), encoding="utf-8"
    )
    (data / "ui_prefs.json").write_text(
        json.dumps({
            "station": 1,
            "library": {
                "search": "",
                "selected_id": "ph_t25",
                "visibility_mode": "active",
                "only_qa": False,
            },
        }, ensure_ascii=False),
        encoding="utf-8",
    )


class LibraryPhrasePagerTests(unittest.TestCase):
    def test_pages_preview_and_letters(self) -> None:
        _write_fixture()
        from PySide6.QtCore import QObject, Qt, QUrl
        from PySide6.QtGui import QGuiApplication
        from PySide6.QtQml import QQmlApplicationEngine, QQmlExpression, qmlContext
        from PySide6.QtQuick import QQuickWindow
        from PySide6.QtQuickControls2 import QQuickStyle
        from PySide6.QtTest import QTest

        from studio.bridge import StudioBridge
        from studio.theme_colors import ThemeColors

        QQuickStyle.setStyle("Basic")
        app = QGuiApplication.instance() or QGuiApplication([])
        warnings: list[str] = []
        bridge = StudioBridge()
        theme = ThemeColors()
        engine = QQmlApplicationEngine()
        engine.warnings.connect(
            lambda errs: warnings.extend(str(e.toString()) for e in errs)
        )
        qml_dir = ROOT / "studio" / "qml"
        engine.addImportPath(str(qml_dir))
        engine.rootContext().setContextProperty("bridge", bridge)
        engine.rootContext().setContextProperty("Theme", theme)
        harness = ROOT / "studio" / "tests" / "library_pager_harness.qml"
        engine.load(QUrl.fromLocalFile(str(harness)))
        self.assertTrue(engine.rootObjects(), warnings)
        win = engine.rootObjects()[0]

        def pump(times: int = 8) -> None:
            for _ in range(times):
                app.processEvents()
                QTest.qWait(30)

        pump(12)
        page = win.findChild(QObject, "libraryPage")
        browse = win.findChild(QObject, "libraryBrowse")
        body = win.findChild(QObject, "libraryPreviewBody")
        title = win.findChild(QObject, "libraryPreviewTitle")
        self.assertIsNotNone(page, warnings)
        self.assertIsNotNone(browse, warnings)
        self.assertIsNotNone(body, warnings)
        self.assertEqual(int(page.property("mainTab")), 1, warnings)
        info = {
            "station": bridge.station,
            "activeN": page.property("activeN"),
            "debug": page.property("debugInfo"),
            "rows_type": type(page.property("rows")).__name__,
            "matchN": browse.property("matchN"),
            "currentId": page.property("currentId"),
            "warnings": warnings,
        }
        self.assertEqual(int(browse.property("matchN")), 45, info)
        self.assertEqual(int(browse.property("pageCount")), 3)
        self.assertEqual(int(browse.property("currentPage")), 2)
        self.assertEqual(str(browse.property("shownId")), "ph_t25")
        self.assertIn("Mare aperto", str(body.property("text")))
        self.assertNotIn("Seleziona una frase", str(body.property("text")))
        self.assertIn("26", str(title.property("text")))

        def call(obj, src: str):
            expr = QQmlExpression(qmlContext(obj), obj, src)
            val = expr.evaluate()
            if isinstance(val, tuple):
                val = val[0]
            self.assertFalse(expr.hasError(), expr.error().toString() if expr.hasError() else src)
            pump(4)
            return val

        call(browse, "goToPage(3)")
        self.assertEqual(int(browse.property("currentPage")), 3)
        self.assertIn("Zefiro", str(body.property("text")))

        call(browse, "goToPage(99)")
        self.assertEqual(int(browse.property("currentPage")), 3)

        call(page, "clearSelection()")
        self.assertIn("Seleziona una frase", str(body.property("text")))

        call(browse, "goToPage(2)")
        self.assertEqual(int(browse.property("currentPage")), 2)
        self.assertIn("Cala il vento", str(body.property("text")))

        call(page, "onlyQa = true")
        call(page, "qaIdBlob = '|ph_t00|'")
        call(page, "qaFlaggedN = 1")
        call(page, "refreshPhrases()")
        note = str(win.findChild(QObject, "libraryViewNote").property("text"))
        self.assertEqual(int(browse.property("matchN")), 1)
        self.assertEqual(int(page.property("activeN")), 45)
        self.assertEqual(int(page.property("qaInView")), 1)
        self.assertIn("Alba quieta", str(body.property("text")))
        self.assertIn("In elenco: 1", note)
        self.assertIn("solo residui", note)
        self.assertNotIn("In elenco: 45", note)

        call(page, "qaIdBlob = '|ph_missing|'")
        call(page, "refreshPhrases()")
        note = str(win.findChild(QObject, "libraryViewNote").property("text"))
        self.assertEqual(int(browse.property("matchN")), 0)
        self.assertEqual(int(page.property("qaInView")), 0)
        self.assertEqual(int(page.property("activeN")), 45)
        self.assertIn("In elenco: 0", note)
        self.assertIn("Seleziona una frase", str(body.property("text")))

        out = ROOT / "studio" / "out" / "screens_library_pager"
        out.mkdir(parents=True, exist_ok=True)
        if isinstance(win, QQuickWindow):
            img = win.grabWindow()
            self.assertFalse(img.isNull())
            shot = out / "frasi_pagina_anteprima.png"
            self.assertTrue(img.save(str(shot)))
            self.assertGreater(shot.stat().st_size, 1000)

        bad = [
            w for w in warnings
            if any(k in w.lower() for k in ("error", "binding loop", "referenceerror", "typeerror"))
        ]
        self.assertEqual(bad, [], bad)


if __name__ == "__main__":
    unittest.main()
