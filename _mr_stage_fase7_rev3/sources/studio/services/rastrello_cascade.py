"""Cascata rastrello: black nasconde e blocca; lock Libreria; alias DERIVATA."""
from __future__ import annotations

import re
import time
import uuid
from typing import Any

from studio.services import exclusion_registry as EX
from studio.services.library_lock import (
    grant_passport,
    passport_phrase_ids,
    revoke_passport,
)
from studio.services.project_store import load_project, save_project

_TOKEN = re.compile(r"[A-Za-zÀ-ÖØ-öø-ÿ']+")
_SUSPEND_STATUS = "SOSPESO_BLACK"
_SUSPEND_REASON = "black_form_in_alias"


def _canon_apos(s: str) -> str:
    """Unifica apostrofi tipografici: L'anima e L'anima → stesso token."""
    return (s or "").replace("\u2019", "'").replace("\u2018", "'").replace("\u02bc", "'")


def _fold_token(tok: str) -> str:
    return _canon_apos(tok).casefold()

# Re-export per test/bridge storici.
__all__ = [
    "tokenize",
    "black_keys",
    "text_hits",
    "passport_phrase_ids",
    "grant_passport",
    "revoke_passport",
]


def tokenize(text: str) -> list[str]:
    return _TOKEN.findall(_canon_apos(text or ""))


# Cache: blacklist ~165k forme; ricostruire a ogni frase congelava la GUI.
_black_cache: tuple[str, int, frozenset[str]] | None = None


def invalidate_black_cache() -> None:
    global _black_cache
    _black_cache = None


def black_keys() -> set[str]:
    """Chiavi gia' folded; cache per mtime project.json."""
    global _black_cache
    from studio.services.project_store import project_path

    pp = project_path()
    key = str(pp.resolve()) if pp.is_file() else ""
    mtime = pp.stat().st_mtime_ns if pp.is_file() else 0
    if (
        _black_cache is not None
        and _black_cache[0] == key
        and _black_cache[1] == mtime
    ):
        return set(_black_cache[2])
    folded = frozenset(_fold_token(k) for k in EX.active_form_keys() if k)
    _black_cache = (key, mtime, folded)
    return set(folded)


def text_hits(text: str, black: set[str] | None = None) -> list[str]:
    """Hit blacklist. Non ricostruire il set folded a ogni chiamata."""
    bl = black if black is not None else black_keys()
    hits: list[str] = []
    seen: set[str] = set()
    for tok in tokenize(text):
        if not any(c.isalpha() for c in tok):
            continue
        ck = _fold_token(tok)
        if ck in bl and ck not in seen:
            seen.add(ck)
            hits.append(tok)
    return hits


def estimate_impact(extra_black: set[str] | None = None) -> dict[str, Any]:
    """Conta frasi/alias colpiti da black attuale (+ forme proposte)."""
    proj = load_project()
    black = black_keys() | {str(x).casefold() for x in (extra_black or set()) if x}
    passports = passport_phrase_ids(proj)
    phrases_hit = 0
    phrases_hidden = 0
    aliases_hit = 0
    sample_phrases: list[dict[str, Any]] = []
    for p in proj.get("phrases") or []:
        hits = text_hits(str(p.get("text") or ""), black)
        if not hits:
            continue
        phrases_hit += 1
        pid = str(p.get("id") or "")
        if pid not in passports:
            phrases_hidden += 1
            if len(sample_phrases) < 12:
                sample_phrases.append(
                    {
                        "id": pid,
                        "n": p.get("n"),
                        "text": (p.get("text") or "")[:120],
                        "hits": hits[:8],
                    }
                )
        a = (proj.get("aliases") or {}).get(pid) or {}
        alias_txt = str(a.get("alias") or "")
        if alias_txt and text_hits(alias_txt, black):
            aliases_hit += 1
        elif hits and alias_txt:
            # originale black: alias dipende dalla frase
            aliases_hit += 1
    return {
        "ok": True,
        "blacklist_n": len(black),
        "phrases_hit": phrases_hit,
        "phrases_hidden": phrases_hidden,
        "aliases_hit": aliases_hit,
        "sample_phrases": sample_phrases,
    }


def _normalize_visibility(visibility: str | None, show_hidden: bool) -> str:
    """active = solo attive (default); hidden = solo non attive; all = entrambe."""
    mode = (visibility or "").strip().lower()
    if mode in {"active", "hidden", "all"}:
        return mode
    return "all" if show_hidden else "active"


def list_phrases_view(
    query: str = "",
    *,
    show_hidden: bool = False,
    visibility: str | None = None,
) -> dict[str, Any]:
    from studio.services import phrase_library as PL

    mode = _normalize_visibility(visibility, show_hidden)
    proj = load_project()
    black = black_keys()
    passports = passport_phrase_ids(proj)
    all_rows = PL.list_phrases(query)
    visible: list[dict[str, Any]] = []
    hidden: list[dict[str, Any]] = []
    screen_hidden = 0
    for p in all_rows:
        hits = text_hits(str(p.get("text") or ""), black)
        pid = str(p.get("id") or "")
        row = dict(p)
        scr = p.get("screen") if isinstance(p.get("screen"), dict) else {}
        st = str(scr.get("status") or "")
        row["black_hits"] = hits
        row["has_passport"] = pid in passports
        row["has_library_lock"] = pid in passports
        row["screen_status"] = st or "UNKNOWN"
        row["screen_ok"] = bool(scr.get("ok_mechanical")) if scr else False
        black_hide = bool(hits) and pid not in passports
        # Non ammesse meccaniche: nascoste di default
        screen_hide = (not scr) or (not bool(scr.get("ok_mechanical")))
        row["cascade_hidden"] = black_hide or screen_hide
        row["is_active"] = not row["cascade_hidden"]
        if screen_hide and not black_hide:
            screen_hidden += 1
        if row["cascade_hidden"]:
            hidden.append(row)
        else:
            # attive
            if mode in {"active", "all"}:
                visible.append(row)
    if mode == "hidden":
        visible = list(hidden)
    elif mode == "all":
        # attive gia' in visible; aggiungi non attive
        visible = [r for r in visible] + list(hidden)
    return {
        "ok": True,
        "rows": visible,
        "hidden_n": len(hidden),
        "active_n": len(all_rows) - len(hidden),
        "hidden_rows": hidden[:50],
        "show_hidden": mode != "active",
        "visibility": mode,
        "blacklist_n": len(black),
        "screen_hidden_n": screen_hidden,
        "message": (
            f"Vista {mode}: {len(visible)} in elenco; "
            f"{len(hidden)} non attive (blacklist o non ammesse; "
            f"screen={screen_hidden})"
            if hidden
            else "Nessuna frase non attiva"
        ),
    }


def suspend_aliases_for_black(
    *,
    forms: list[str] | None = None,
    persist: bool = True,
) -> dict[str, Any]:
    """B1: sospende alias che usano forme black (DERIVATA, non distrugge)."""
    proj = load_project()
    black = (
        {str(x).casefold() for x in forms if x}
        if forms is not None
        else black_keys()
    )
    if not black:
        black = black_keys()
    aliases = dict(proj.get("aliases") or {})
    reg = EX._ensure(proj)
    suspended = 0
    for p in proj.get("phrases") or []:
        pid = str(p.get("id") or "")
        a = dict(aliases.get(pid) or {})
        alias_txt = str(a.get("alias") or "")
        if not alias_txt:
            continue
        if a.get("locked"):
            # Lock Alias: resta cosi' com'e' verso Mix/libro.
            continue
        hits = text_hits(alias_txt, black)
        if not hits and not text_hits(str(p.get("text") or ""), black):
            continue
        if not hits:
            hits = text_hits(str(p.get("text") or ""), black)
        if a.get("status") == _SUSPEND_STATUS:
            continue
        if not a.get("pre_suspend_status"):
            a["pre_suspend_status"] = a.get("status") or "BOZZA"
        a["status"] = _SUSPEND_STATUS
        a["reason"] = _SUSPEND_REASON
        a["suspended_hits"] = hits[:12]
        a["suspended_at"] = time.time()
        aliases[pid] = a
        suspended += 1
        cause = hits[0].casefold() if hits else ""
        already = any(
            r.get("status") == "ACTIVE"
            and r.get("object_type") == "alias"
            and str(r.get("key") or "") == pid
            for r in reg
        )
        if not already:
            reg.append(
                {
                    "id": "ex_" + uuid.uuid4().hex[:10],
                    "object_type": "alias",
                    "key": pid,
                    "version": 1,
                    "scope": "progetto",
                    "reason_code": "derived_black_form",
                    "reason_text": f"Alias sospeso: forme {', '.join(hits[:6])}",
                    "origin": "DERIVATA",
                    "rule": "rastrello_cascade.B1",
                    "created": time.time(),
                    "status": "ACTIVE",
                    "evidence": cause,
                    "cause_of": [cause] if cause else [],
                }
            )
    proj["aliases"] = aliases
    proj["exclusion_registry"] = reg
    if persist:
        save_project(proj)
    return {"ok": True, "suspended": suspended, "blacklist_n": len(black_keys())}


def list_pairs_view(
    query: str = "",
    *,
    show_hidden: bool = False,
) -> dict[str, Any]:
    from studio.services import alias_service as AS

    black = black_keys()
    passports = passport_phrase_ids()
    rows_all = AS.pairs(query)
    visible: list[dict[str, Any]] = []
    hidden_n = 0
    for row in rows_all:
        pid = str(row.get("id") or "")
        hits_o = text_hits(str(row.get("original") or ""), black)
        hits_a = text_hits(str(row.get("alias") or ""), black)
        suspended = (row.get("status") or "") == _SUSPEND_STATUS
        locked = bool(row.get("locked"))
        # Lock Libreria o Lock Alias: l'autore ha salvato il pezzo.
        hide = (not locked) and (
            suspended
            or ((hits_o or hits_a) and pid not in passports)
        )
        row = dict(row)
        row["black_hits"] = list(dict.fromkeys(hits_o + hits_a))
        row["cascade_hidden"] = hide
        row["suspended_black"] = suspended
        row["has_library_lock"] = pid in passports
        if hide:
            hidden_n += 1
            if show_hidden:
                visible.append(row)
        else:
            visible.append(row)
    return {
        "ok": True,
        "rows": visible,
        "hidden_n": hidden_n,
        "show_hidden": show_hidden,
        "message": (
            f"{hidden_n} alias nascosti/sospesi (blacklist)"
            if hidden_n
            else "Nessun alias nascosto dal rastrello"
        ),
    }


def resume_aliases_not_hit_by_black(*, persist: bool = True) -> dict[str, Any]:
    """Dopo ripristino forma: riattiva alias sospesi se non restano hit black."""
    proj = load_project()
    black = black_keys()
    aliases = dict(proj.get("aliases") or {})
    reg = EX._ensure(proj)
    resumed = 0
    for p in proj.get("phrases") or []:
        pid = str(p.get("id") or "")
        a = dict(aliases.get(pid) or {})
        if (a.get("status") or "") != _SUSPEND_STATUS:
            continue
        alias_txt = str(a.get("alias") or "")
        hits = text_hits(alias_txt, black) or text_hits(str(p.get("text") or ""), black)
        if hits:
            a["suspended_hits"] = hits[:12]
            aliases[pid] = a
            continue
        prev = a.get("pre_suspend_status") or "BOZZA"
        a["status"] = prev
        a["reason"] = "restored_after_black_clear"
        a.pop("suspended_hits", None)
        a.pop("suspended_at", None)
        a.pop("pre_suspend_status", None)
        aliases[pid] = a
        resumed += 1
        for r in reg:
            if (
                r.get("status") == "ACTIVE"
                and r.get("object_type") == "alias"
                and str(r.get("key") or "") == pid
                and (r.get("reason_code") or "") == "derived_black_form"
            ):
                r["status"] = "RESTORED"
                r["restored_at"] = time.time()
    proj["aliases"] = aliases
    proj["exclusion_registry"] = reg
    if persist:
        save_project(proj)
    return {"ok": True, "resumed": resumed, "blacklist_n": len(black)}


def apply_after_blacklist() -> dict[str, Any]:
    """Dopo run rastrello: sospendi alias + snapshot conteggi."""
    sus = suspend_aliases_for_black()
    impact = estimate_impact()
    proj = load_project()
    vocab = dict(proj.get("vocabulary") or {})
    vocab["cascade_last"] = {
        "phrases_hidden": impact.get("phrases_hidden"),
        "aliases_suspended": sus.get("suspended"),
        "aliases_hit": impact.get("aliases_hit"),
        "blacklist_n": impact.get("blacklist_n"),
        "at": time.time(),
    }
    proj["vocabulary"] = vocab
    save_project(proj)
    return {
        "ok": True,
        "suspended_aliases": sus.get("suspended") or 0,
        "phrases_hidden": impact.get("phrases_hidden") or 0,
        "phrases_hit": impact.get("phrases_hit") or 0,
        "blacklist_n": impact.get("blacklist_n") or 0,
    }


def cascade_counters() -> dict[str, Any]:
    impact = estimate_impact()
    proj = load_project()
    sus_n = sum(
        1
        for a in (proj.get("aliases") or {}).values()
        if (a or {}).get("status") == _SUSPEND_STATUS
    )
    # Mai VS.stats() qui: apre Morph + TEMP su ~165k blacklist e congela la GUI
    # (listRastrelloFilters a boot). Usa solo cache pool se gia' calda.
    morph_n = 0
    remaining_n = 0
    try:
        from studio.services import vocab_pool as VP

        peek = VP.peek_pool_counts()
        if peek:
            morph_n = int(peek.get("italian_pool_n") or 0)
            remaining_n = int(peek.get("remaining_n") or 0)
    except Exception:  # noqa: BLE001
        morph_n = 0
        remaining_n = 0
    return {
        "ok": True,
        "blacklist_n": impact.get("blacklist_n") or 0,
        "forms_distinct": morph_n,
        "remaining_n": remaining_n,
        "phrases_hidden": impact.get("phrases_hidden") or 0,
        "aliases_suspended": sus_n,
        "operative_whitelist_note": "non-black = da usare a valle",
    }
