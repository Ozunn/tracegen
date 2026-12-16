"""Scansione residui in Libreria: OCR/garbage tra frasi gia' ammesse."""
from __future__ import annotations

import json
import re
import time
from collections import Counter
from pathlib import Path
from typing import Any

from studio.services.corpus_ocr import still_broken
from studio.services.library_lock import library_locked_ids
from studio.services.library_phrase_view import phrase_hide_parts
from studio.services.project_store import data_dir, load_project, save_project
from studio.services.rastrello_cascade import black_keys, text_hits

_WORD = re.compile(r"[A-Za-zÀ-ÖØ-öø-ÿ']+")
_BRACKET = re.compile(r"\[[^\]]{1,16}\]")
_CTRL = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f]")
_DIGIT_LETTER = re.compile(r"[A-Za-zÀ-ÖØ-öø-ÿ]\d|\d[A-Za-zÀ-ÖØ-öø-ÿ]")
_KNOWN_RESIDUE = re.compile(
    r"(?i)(\besu\s+ber)|(\bcuruzz)|(\bri\s+spose)|(\bso\s+spiro)|"
    r"(\bstra\s+scico)|(\bs[uù]\s+bito)|(\b1['’])"
)
_TRAIL_JUNK = re.compile(r"[''\"\u201c\u201d]{2,}\s*$")


def flag_text(text: str) -> list[str]:
    """Flag ad alta precisione (preferisce falsi negativi a falsi positivi)."""
    raw = (text or "").strip()
    out: list[str] = []
    if not raw:
        return ["empty"]
    if still_broken(raw) or _KNOWN_RESIDUE.search(raw):
        out.append("ocr_residue")
    if _BRACKET.search(raw):
        out.append("bracket_mark")
    if _CTRL.search(raw) or _DIGIT_LETTER.search(raw):
        out.append("glyph_noise")
    if _TRAIL_JUNK.search(raw):
        out.append("quote_junk")
    words = _WORD.findall(raw)
    # dialogo doppio con citazioni annidate (spesso unita' spezzata male)
    qn = raw.count('"') + raw.count("\u201c") + raw.count("\u201d")
    if qn >= 4 and ("?" in raw) and len(words) >= 10:
        out.append("dialogue_bundle")
    return list(dict.fromkeys(out))


def scan_library_residuals(*, persist: bool = True) -> dict[str, Any]:
    """Scansiona tutte le frasi; evidenzia residui anche tra le visibili."""
    from studio.services import phrase_blacklist as PBL

    proj = load_project()
    black = black_keys()
    locks = library_locked_ids(proj)
    phrase_bl = PBL.blocked_ids(proj)
    counts: Counter[str] = Counter()
    bucket_counts: Counter[str] = Counter()
    flagged: list[dict[str, Any]] = []
    for ph in proj.get("phrases") or []:
        t = str(ph.get("text") or "")
        pid = str(ph.get("id") or "")
        hits = text_hits(t, black)
        scr = ph.get("screen") if isinstance(ph.get("screen"), dict) else {}
        ok_mech = bool(scr.get("ok_mechanical")) if scr else False
        black_hide, screen_hide, phrase_hide = phrase_hide_parts(
            ph, black, locks, phrase_bl
        )
        hidden = black_hide or screen_hide or phrase_hide
        fl = flag_text(t)
        if not fl:
            continue
        for f in fl:
            counts[f] += 1
        bucket = "hidden" if hidden else "visible"
        bucket_counts[bucket] += 1
        flagged.append(
            {
                "id": pid,
                "n": ph.get("n"),
                "text": t[:200],
                "flags": fl,
                "black_hits": hits[:8],
                "has_library_lock": pid in locks,
                "cascade_hidden": hidden,
                "screen_ok": ok_mech,
                "provenance": ph.get("provenance") or ph.get("source") or "",
            }
        )
    flagged.sort(
        key=lambda r: (0 if not r["cascade_hidden"] else 1, r.get("n") or 0)
    )
    report = {
        "ok": True,
        "at": time.time(),
        "n_phrases": len(proj.get("phrases") or []),
        "n_flagged": len(flagged),
        "visible_flagged": int(bucket_counts.get("visible") or 0),
        "hidden_flagged": int(bucket_counts.get("hidden") or 0),
        "flag_counts": dict(counts),
        "rows": flagged,
        "note": (
            "Residui meccanici (OCR/garbage). Non e' giudizio artistico. "
            "Usa Lock Libreria sulle buone nascoste; rimuovi le sporche."
        ),
        "policy": "library_qa_scan_v1",
    }
    if persist:
        # Solo report esterno: NON riscrivere project.json (~52MB / ~1s UI).
        out_dir = data_dir() / "reports"
        out_dir.mkdir(parents=True, exist_ok=True)
        path = out_dir / "library_qa_residuals.json"
        path.write_text(
            json.dumps(report, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        summary = {
            "at": report["at"],
            "n_flagged": report["n_flagged"],
            "visible_flagged": report["visible_flagged"],
            "hidden_flagged": report["hidden_flagged"],
            "flag_counts": report["flag_counts"],
        }
        (out_dir / "library_qa_last.json").write_text(
            json.dumps(summary, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        report["report_path"] = str(path)
        report["persisted_project"] = False
    return report


def last_scan_summary() -> dict[str, Any]:
    path = data_dir() / "reports" / "library_qa_residuals.json"
    summary_path = data_dir() / "reports" / "library_qa_last.json"
    last: dict[str, Any] = {}
    if summary_path.is_file():
        try:
            last = json.loads(summary_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            last = {}
    if not last:
        # Retrocompat: eventuale summary ancora nel project.
        proj = load_project()
        last = (proj.get("vocabulary") or {}).get("library_qa_last") or {}
    rows: list[dict[str, Any]] = []
    if path.is_file():
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            rows = list(data.get("rows") or [])
            if not last:
                last = {
                    "at": data.get("at"),
                    "n_flagged": data.get("n_flagged"),
                    "visible_flagged": data.get("visible_flagged"),
                    "hidden_flagged": data.get("hidden_flagged"),
                    "flag_counts": data.get("flag_counts") or {},
                }
        except (OSError, json.JSONDecodeError):
            rows = []
    return {
        "ok": True,
        "summary": last,
        "rows": rows,
        "report_path": str(path) if path.is_file() else "",
    }
