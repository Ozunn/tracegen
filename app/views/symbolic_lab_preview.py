"""Preview e tabelle corpus del laboratorio simbolico."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from PySide6.QtWidgets import QPlainTextEdit, QSpinBox, QTableWidget, QTableWidgetItem

from app.services import s02_actions as S02


def fill_trace_table(
    table: QTableWidget,
    rows: list[dict],
) -> None:
    table.setRowCount(len(rows))
    for i, r in enumerate(rows):
        lv = f"F={r.get('PASS_FORMAL')} S={r.get('PASS_SCHEMA')} V={r.get('valence')}"
        vals = [
            r.get("trace_id", ""),
            r.get("surface", ""),
            r.get("overall_machine", ""),
            lv,
            r.get("notes", ""),
        ]
        for j, val in enumerate(vals):
            table.setItem(i, j, QTableWidgetItem(str(val)))


def filter_rows(rows: list[dict], filt: str) -> list[dict]:
    if filt == "FAIL":
        return [r for r in rows if r.get("overall_machine") == "FAIL"]
    if filt == "valence_unknown":
        return [r for r in rows if r.get("valence") == "UNKNOWN"]
    return rows


def load_pages(corpus: str, out: Path) -> list[dict]:
    if corpus == "S02":
        mp = out / "S02_MIXED_BOOK.json"
        if mp.exists():
            return json.loads(mp.read_text(encoding="utf-8")).get("pages") or []
        return []
    p = out / "S01_EXPERIMENTAL_PAGES.json"
    if p.exists():
        return json.loads(p.read_text(encoding="utf-8")).get("pages") or []
    return []


def sync_page_spin(spin: QSpinBox, total_lab, n: int) -> None:
    spin.blockSignals(True)
    spin.setMaximum(max(1, n))
    spin.setValue(1)
    spin.blockSignals(False)
    total_lab.setText(f"/ {n}")


def show_page_text(preview: QPlainTextEdit, pages: list[dict], idx: int) -> None:
    if not pages:
        preview.setPlainText("Nessuna preview. Micro-gate o Libro misto.")
        return
    i = max(0, min(idx - 1, len(pages) - 1))
    page = pages[i]
    if page.get("family_id"):
        preview.setPlainText(S02.page_preview_text(page))
    else:
        preview.setPlainText(
            f"{page.get('page_id')} · {page.get('symbol')}\n"
            f"{', '.join(page.get('form_set') or [])}"
        )


def mixed_rows_from_book(out: Path) -> list[dict[str, Any]]:
    mp = out / "S02_MIXED_BOOK.json"
    if not mp.exists():
        return []
    book = json.loads(mp.read_text(encoding="utf-8"))
    return [
        {
            "trace_id": p.get("page_id"),
            "surface": p.get("form"),
            "words": [p.get("form")],
            "overall_machine": p.get("family_id"),
            "PASS_FORMAL": True,
            "PASS_SCHEMA": None,
            "valence": p.get("path_label"),
            "notes": p.get("miniature"),
        }
        for p in (book.get("pages") or [])
    ]
