"""Scansione anomale Libreria: veloce, intera libreria, sola lettura + report."""
from __future__ import annotations

import json
import time
from collections import Counter
from pathlib import Path
from typing import Any

from studio.services.corpus_ocr import still_broken
from studio.services.library_lock import library_locked_ids
from studio.services.library_qa_scan import flag_text
from studio.services.project_store import data_dir, load_project
from studio.services.rastrello_cascade import black_keys, text_hits

_REPORT = "library_anomalies_last.json"


def _kind(flags: list[str], screen_ok: bool, black_hits: list[str], locked: bool) -> str:
    if "empty" in flags:
        return "vuota"
    if not screen_ok:
        return "screen"
    if any(f in flags for f in ("ocr_residue", "glyph_noise", "bracket_mark", "quote_junk")):
        return "ocr"
    if "dialogue_bundle" in flags:
        return "dialogo"
    if black_hits and not locked:
        return "rastrello"
    if flags:
        return "altro"
    return "ok"


def scan_library_anomalies(*, persist: bool = True) -> dict[str, Any]:
    """Trova frasi anomale su tutta la Libreria (nessun LLM, niente rewrite project)."""
    proj = load_project()
    black = black_keys()
    locks = library_locked_ids(proj)
    kinds: Counter[str] = Counter()
    rows: list[dict[str, Any]] = []
    phrases = proj.get("phrases") or []
    for ph in phrases:
        if not isinstance(ph, dict):
            continue
        pid = str(ph.get("id") or "")
        text = str(ph.get("text") or "")
        if not pid:
            continue
        scr = ph.get("screen") if isinstance(ph.get("screen"), dict) else {}
        screen_ok = bool(scr.get("ok_mechanical")) if scr else True
        hits = text_hits(text, black)
        locked = pid in locks
        fl = flag_text(text)
        if still_broken(text) and "ocr_residue" not in fl:
            fl = list(dict.fromkeys(fl + ["ocr_residue"]))
        # Anomale = difetti meccanici/OCR/screen. Il solo rastrello
        # (parole blacklist) si gestisce in Frasi «non attive», non qui.
        if not fl and not screen_ok:
            fl = ["screen_fail"]
        if not fl and screen_ok:
            continue
        kind = _kind(fl, screen_ok, hits, locked)
        kinds[kind] += 1
        rows.append(
            {
                "id": pid,
                "n": ph.get("n"),
                "text": text,
                "text_preview": text[:220],
                "flags": fl,
                "kind": kind,
                "black_hits": hits[:8],
                "has_library_lock": locked,
                "screen_ok": screen_ok,
                "cascade_hidden": bool(hits) and not locked,
                "provenance": ph.get("provenance") or ph.get("source") or "",
                "rights": str(
                    (scr or {}).get("rights_effective")
                    or (scr or {}).get("rights")
                    or ph.get("rights")
                    or ""
                ),
                "source_path": ph.get("source_path") or "",
            }
        )
    rows.sort(key=lambda r: (r.get("kind") or "", r.get("n") or 0))
    report = {
        "ok": True,
        "at": time.time(),
        "n_phrases": len(phrases),
        "n_anomalies": len(rows),
        "kind_counts": dict(kinds),
        "rows": rows,
        "note": (
            "Anomalie meccaniche/OCR/rastrello. Non e' giudizio artistico. "
            "Decidi caso per caso o in selezione multipla."
        ),
        "policy": "library_anomaly_scan_v1",
    }
    if persist:
        out = data_dir() / "reports"
        out.mkdir(parents=True, exist_ok=True)
        path = out / _REPORT
        # Report senza testi pieni per file leggero; UI tiene rows in RAM.
        # Solo anomale (minoranza): testo completo utile in GUI al riavvio.
        slim = dict(report)
        slim["rows"] = rows
        path.write_text(json.dumps(slim, ensure_ascii=False, indent=2), encoding="utf-8")
        report["report_path"] = str(path)
    return report


def last_anomalies() -> dict[str, Any]:
    path = data_dir() / "reports" / _REPORT
    if not path.is_file():
        return {"ok": True, "rows": [], "n_anomalies": 0, "kind_counts": {}}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {"ok": False, "reason": "bad_report", "rows": [], "n_anomalies": 0}
    data["ok"] = True
    return data
