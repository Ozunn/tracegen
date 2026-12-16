"""Vista frasi Libreria (active/hidden/all) con cache mtime — fuori da rastrello_cascade."""
from __future__ import annotations

from typing import Any

from studio.services.library_lock import passport_phrase_ids
from studio.services.project_store import load_project, project_path
from studio.services.rastrello_cascade import (
    _fold_token,
    _normalize_visibility,
    black_keys,
    text_hits,
    tokenize,
)

_view_cache: dict[str, Any] = {"key": None, "payload": None}


def invalidate_view_cache() -> None:
    _view_cache["key"] = None
    _view_cache["payload"] = None


def phrase_hide_parts(
    phrase: dict[str, Any],
    black: set[str] | frozenset[str],
    passports: set[str],
    phrase_bl: set[str],
) -> tuple[bool, bool, bool]:
    """(rastrello, scheda mancante o non ammessa, blacklist frasi)."""
    pid = str(phrase.get("id") or "")
    text = str(phrase.get("text") or "")
    scr = phrase.get("screen") if isinstance(phrase.get("screen"), dict) else {}
    screen_hide = (not scr) or (not bool(scr.get("ok_mechanical")))
    phrase_hide = pid in phrase_bl
    black_hide = _text_is_black(text, black) and pid not in passports
    return black_hide, screen_hide, phrase_hide


def _text_is_black(text: str, black: set[str] | frozenset[str]) -> bool:
    for tok in tokenize(text):
        if not any(c.isalpha() for c in tok):
            continue
        if _fold_token(tok) in black:
            return True
    return False


def list_phrases_view(
    query: str = "",
    *,
    show_hidden: bool = False,
    visibility: str | None = None,
) -> dict[str, Any]:
    from studio.services import phrase_blacklist as PBL
    from studio.services import phrase_library as PL

    mode = _normalize_visibility(visibility, show_hidden)
    pp = project_path()
    mtime = pp.stat().st_mtime_ns if pp.is_file() else 0
    cache_key = (mtime, (query or "").strip().casefold(), mode)
    if _view_cache["key"] == cache_key and isinstance(_view_cache["payload"], dict):
        return dict(_view_cache["payload"])

    proj = load_project()
    black = black_keys()
    passports = passport_phrase_ids(proj)
    phrase_bl = PBL.blocked_ids(proj)
    all_rows = PL.list_phrases(query)
    visible: list[dict[str, Any]] = []
    hidden: list[dict[str, Any]] = []
    staging_rows: list[dict[str, Any]] = []
    screen_hidden = 0
    phrase_bl_hidden = 0
    for p in all_rows:
        pid = str(p.get("id") or "")
        text = str(p.get("text") or "")
        row = dict(p)
        scr = p.get("screen") if isinstance(p.get("screen"), dict) else {}
        st = str(scr.get("status") or "")
        row["has_passport"] = pid in passports
        row["has_library_lock"] = pid in passports
        row["screen_status"] = st or "UNKNOWN"
        row["screen_ok"] = bool(scr.get("ok_mechanical")) if scr else False
        row["phrase_blacklisted"] = pid in phrase_bl
        if (
            p.get("staging_lot")
            and str(p.get("preview_state") or "") == "candidato"
            and not p.get("human_approved")
            and not p.get("productive")
        ):
            row["preview_state"] = "candidato"
            row["exclusion_plain"] = "in attesa, fuori dal libro"
            row["fragment_conflict"] = str(p.get("fragment_conflict") or "")
            row["staging_visible"] = True
            row["human_approved"] = False
            row["productive"] = False
            row["cascade_hidden"] = False
            row["is_active"] = False
            row["screen_status"] = "CANDIDATO"
            from studio.services.alias_b001_diagnostic import mark_library_row

            mark_library_row(row, p)
            staging_rows.append(row)
            continue
        black_hide, screen_hide, phrase_hide = phrase_hide_parts(
            p, black, passports, phrase_bl
        )
        if phrase_hide:
            phrase_bl_hidden += 1
        row["cascade_hidden"] = black_hide or screen_hide or phrase_hide
        row["is_active"] = not row["cascade_hidden"]
        if screen_hide and not black_hide and not phrase_hide:
            screen_hidden += 1
        if row["cascade_hidden"]:
            row["black_hits"] = []
            hidden.append(row)
        else:
            row["black_hits"] = text_hits(text, black) if _text_is_black(text, black) else []
            if mode in {"active", "all"}:
                visible.append(row)
    staging_rows.sort(key=lambda r: (0 if r.get("diagnostic_preview") else 1, int(r.get("n") or 0)))
    if mode == "hidden":
        visible = list(hidden)
    elif mode == "all":
        visible = [r for r in visible] + list(hidden) + staging_rows
    elif mode == "active":
        visible = visible + staging_rows
    from studio.services.alias_b001_diagnostic import library_banner

    banner = library_banner(staging_rows)
    out = {
        "ok": True,
        "rows": visible,
        "hidden_n": len(hidden),
        "active_n": len(all_rows) - len(hidden) - len(staging_rows),
        "staging_n": len(staging_rows),
        # In vista active non serializzare hidden_rows (~60KB inutili sul wire UI).
        "hidden_rows": [] if mode == "active" else hidden[:50],
        "show_hidden": mode != "active",
        "visibility": mode,
        "blacklist_n": len(black),
        "phrase_blacklist_n": len(phrase_bl),
        "phrase_blacklist_hidden_n": phrase_bl_hidden,
        "screen_hidden_n": screen_hidden,
        "diagnostic_note": banner,
        "admitted_in_pilot": 0 if banner else None,
        "message": (
            f"Vista {mode}: {len(visible)} in elenco; "
            f"{len(hidden)} non attive "
            f"(rastrello/screen={screen_hidden}; blacklist_frasi={phrase_bl_hidden})"
            if hidden
            else "Nessuna frase non attiva"
        ),
    }
    _view_cache["key"] = cache_key
    _view_cache["payload"] = out
    return dict(out)
