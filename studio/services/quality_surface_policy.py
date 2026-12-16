"""Alert policy/temi su superfici stampate (no LLM, no PASS artistico)."""
from __future__ import annotations

from typing import Any

from studio.services.mix_feasibility import FAMILIES


def _fam_by_id(fid: str) -> dict[str, Any] | None:
    for f in FAMILIES:
        if f["id"] == fid:
            return f
    return None


def audit_surface_policy(
    snap: dict[str, Any],
    *,
    max_sets: int = 12,
) -> dict[str, Any]:
    """Policy meccanica + temi regex: solo alert/ranking."""
    from studio.services.alias_pilot_reva import detect_themes
    from studio.services.phrase_screening import screen_text

    by_set: dict[tuple[str, int], dict[str, list[str]]] = {}
    page_ids: dict[tuple[str, int], str] = {}
    for p in snap.get("pages") or []:
        fid = str(p.get("family_id") or "")
        try:
            si = int(p.get("set_index"))
        except (TypeError, ValueError):
            continue
        sym = str(p.get("symbol") or "")
        forms = [str(x) for x in (p.get("forms") or []) if x]
        if not fid or not sym or not forms:
            continue
        by_set.setdefault((fid, si), {})[sym] = forms
        if (fid, si) not in page_ids:
            page_ids[(fid, si)] = str(p.get("page_id") or p.get("occurrence_id") or "")

    alerts: list[dict[str, Any]] = []
    checked = 0
    for (fid, si), sym_forms in list(by_set.items())[: max(1, int(max_sets))]:
        fam = _fam_by_id(fid)
        if not fam:
            continue
        parts: list[str] = []
        for sym in fam["path"]:
            fl = sym_forms.get(sym) or []
            if fl:
                parts.append(fl[0])
        if len(parts) < 2:
            continue
        surface = " ".join(parts)
        checked += 1
        scr = screen_text(surface)
        themes = [t for t in detect_themes(surface) if t != "generale"]
        if not scr.get("ok_mechanical"):
            alerts.append(
                {
                    "kind": "screen_alert",
                    "family_id": fid,
                    "set_index": si,
                    "page_id": page_ids.get((fid, si), ""),
                    "surface": surface,
                    "status": scr.get("status"),
                    "reasons": list(scr.get("reasons") or []),
                    "station": "Qualita'/Libreria-screening",
                    "note": "Alert meccanico; non certificazione artistica.",
                }
            )
        if themes:
            alerts.append(
                {
                    "kind": "theme_rank",
                    "family_id": fid,
                    "set_index": si,
                    "page_id": page_ids.get((fid, si), ""),
                    "surface": surface,
                    "themes": themes,
                    "station": "Qualita'",
                    "note": "Ranking temi pilota; non PASS.",
                }
            )
    return {
        "ok": True,
        "checked": checked,
        "alerts_n": len(alerts),
        "alerts": alerts[:24],
        "message": (
            f"{len(alerts)} alert policy/temi su {checked} superfici (no auto-PASS)."
            if checked
            else "Nessuna superficie da scandire."
        ),
    }
