"""Vocabolario Morph-it + blacklist-only (niente whitelist attiva)."""
from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any

from studio.services import vocab_blacklist as VB
from studio.services.project_store import load_project, save_project

_LAB = Path(__file__).resolve().parents[2] / "Esperimenti" / "r00_u01_k0_lo"
_MORPH = _LAB / "p3c" / "data" / "morphit_048.sqlite"


def _role_from_tag(tag: str) -> str:
    t = tag or ""
    if "VER:" in t:
        return "VERB"
    if t.startswith("ADV") or " ADV" in f" {t}":
        return "ADV"
    if "ADJ:" in t:
        return "ADJ"
    if "NOUN" in t:
        return "NOUN"
    if "PRO:" in t or "DET:" in t or "PRE" in t or "CON" in t:
        return "FUNC"
    return "UNKNOWN"


def _lists(proj: dict[str, Any]) -> dict[str, Any]:
    v = proj.get("vocabulary")
    if not isinstance(v, dict):
        v = {"blacklist": [], "whitelist": []}
        proj["vocabulary"] = v
    v.setdefault("blacklist", [])
    # whitelist conservata vuota per compat; non usata dal motore
    v["whitelist"] = []
    return v


def _connect() -> sqlite3.Connection | None:
    if not _MORPH.is_file():
        return None
    con = sqlite3.connect(f"file:{_MORPH.as_posix()}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    return con


def stats() -> dict[str, Any]:
    con = _connect()
    if con is None:
        return {"ok": False, "reason": "morphit_missing", "path": str(_MORPH)}
    try:
        n = con.execute("SELECT COUNT(*) FROM morph").fetchone()[0]
        nf = con.execute("SELECT COUNT(DISTINCT form) FROM morph").fetchone()[0]
        nl = con.execute("SELECT COUNT(DISTINCT lemma) FROM morph").fetchone()[0]
        npr = con.execute(
            "SELECT COUNT(DISTINCT form) FROM morph WHERE tag LIKE '%NPR%'"
        ).fetchone()[0]
    finally:
        con.close()
    proj = load_project()
    lists = _lists(proj)
    return {
        "ok": True,
        "rows_morph": n,
        "forms_distinct": nf,
        "lemmas_distinct": nl,
        "npr_forms": npr,
        "blacklist_n": len(lists.get("blacklist") or []),
        "whitelist_n": 0,
        "whitelist_disabled": True,
        "source": "Morph-it 048",
        "path": str(_MORPH),
        "italian_note": (
            "Morph-it e' morfologia italiana: include anche NPR, emoticon, "
            "cifre e prestiti. Non e' un dizionario solo-libro."
        ),
        "categories": VB.CATEGORIES,
    }


def _card_from_rows(
    form: str,
    morph_rows: list[tuple[Any, ...]],
    *,
    bl: set[str],
) -> dict[str, Any]:
    key = str(form).lower()
    tags = [str(t or "") for _, _, t in morph_rows]
    lemmas = []
    for _, lem, _ in morph_rows:
        if lem and lem not in lemmas:
            lemmas.append(lem)
    hint = VB.italian_hint(str(form), tags or [""])
    role = _role_from_tag(tags[0] if tags else "")
    return {
        "form": form,
        "form_key": key,
        "role": role,
        "lemmas": lemmas,
        "tags": tags[:6],
        "readings": [{"lemma": lem, "tag": tag} for _, lem, tag in morph_rows[:8]],
        "count": max(1, len(morph_rows)),
        "blacklisted": key in bl,
        "whitelisted": False,
        "kinds": hint["kinds"],
        "likely_italian": hint["likely_italian"],
        "ambiguous": len(morph_rows) > 1,
        "unknown_morph": len(morph_rows) == 0,
        "examples": [],
        "phrase_ids": [],
    }


def list_cards(
    role: str = "",
    query: str = "",
    *,
    limit: int = 80,
    offset: int = 0,
    bl_filter: str = "all",
    kind: str = "",
) -> dict[str, Any]:
    """Elenco paginato Morph-it. bl_filter: all|blacklisted|allowed."""
    con = _connect()
    st = stats()
    proj = load_project()
    lists = _lists(proj)
    bl_raw = [str(x) for x in lists.get("blacklist") or []]
    bl = {x.lower() for x in bl_raw}
    q = (query or "").strip().lower()
    role_u = (role or "").strip().upper()
    kind_u = (kind or "").strip().lower()
    blf = (bl_filter or "all").strip().lower()
    lim = max(20, min(200, int(limit)))
    off = max(0, int(offset))
    base = {
        "ok": True,
        "limit": lim,
        "offset": off,
        "bl_filter": blf,
        "kind": kind_u,
        "forms_distinct": st.get("forms_distinct"),
        "lemmas_distinct": st.get("lemmas_distinct"),
        "blacklist_n": len(bl),
        "whitelist_n": 0,
        "whitelist_disabled": True,
        "source": "Morph-it 048",
        "complete": True,
        "italian_note": st.get("italian_note"),
        "categories": VB.CATEGORIES,
        "note": "Blacklist-only: tutto il resto e' ammesso.",
    }
    if con is None:
        return {**st, **base, "rows": [], "n": 0, "n_matched_est": 0, "filter_n": 0}

    # RADICE: filtro Blacklist legge dalla lista, non da un campione "Solo italiane"
    if blf == "blacklisted":
        rows: list[dict[str, Any]] = []
        for form in sorted(bl_raw, key=lambda s: s.lower()):
            if q and q not in form.lower():
                continue
            cur = con.execute(
                "SELECT form, lemma, tag FROM morph WHERE lower(form)=? LIMIT 12",
                (form.lower(),),
            )
            morph_rows = list(cur.fetchall())
            disp = morph_rows[0][0] if morph_rows else form
            card = _card_from_rows(disp, morph_rows, bl=bl)
            card["blacklisted"] = True
            if role_u and role_u != "TUTTI" and card["role"] != role_u:
                continue
            if kind_u and kind_u not in {"", "all"}:
                if kind_u == "italian_word":
                    if not card.get("likely_italian"):
                        continue
                elif kind_u not in (card.get("kinds") or []):
                    continue
            rows.append(card)
        con.close()
        page = rows[off : off + lim]
        return {
            **base,
            "rows": page,
            "n": len(page),
            "n_matched_est": len(rows),
            "filter_n": len(rows),
        }

    bookish = kind_u in {"", "all", "italian_word"} and not q
    fetch_n = lim * 12 + off + 120
    use_py_slice_off = True
    sql_filter_n: int | None = None
    _alpha = (
        "form GLOB '[A-Za-zÀÈÉÌÍÎÒÓÙÚàèéìíîòóùú]*' AND tag NOT LIKE '%NPR%'"
    )
    if q:
        cur = con.execute(
            "SELECT form, lemma, tag FROM morph "
            "WHERE lower(form) LIKE ? OR lower(lemma) LIKE ? LIMIT ?",
            (f"{q}%", f"{q}%", fetch_n),
        )
    elif bookish and kind_u == "italian_word" and blf == "all":
        sql_filter_n = con.execute(
            f"SELECT COUNT(DISTINCT form) FROM morph WHERE {_alpha}"
        ).fetchone()[0]
        cur = con.execute(
            f"SELECT form, lemma, tag FROM morph WHERE {_alpha} "
            "ORDER BY lower(form) LIMIT ? OFFSET ?",
            (lim, off),
        )
        use_py_slice_off = False
    elif bookish and kind_u == "italian_word":
        cur = con.execute(
            f"SELECT form, lemma, tag FROM morph WHERE {_alpha} "
            "ORDER BY lower(form) LIMIT ? OFFSET ?",
            (fetch_n, 0),
        )
    elif bookish and kind_u in {"", "all"} and blf == "all":
        sql_filter_n = con.execute(
            f"SELECT COUNT(DISTINCT form) FROM morph WHERE {_alpha}"
        ).fetchone()[0]
        cur = con.execute(
            f"SELECT form, lemma, tag FROM morph WHERE {_alpha} "
            "ORDER BY lower(form) LIMIT ? OFFSET ?",
            (lim, off),
        )
        use_py_slice_off = False
    else:
        cur = con.execute(
            "SELECT form, lemma, tag FROM morph ORDER BY lower(form) LIMIT ? OFFSET ?",
            (fetch_n, 0),
        )
    agg: dict[str, dict[str, Any]] = {}
    for form, lemma, tag in cur:
        r = _role_from_tag(str(tag or ""))
        if role_u and role_u != "TUTTI" and r != role_u:
            continue
        key = str(form).lower()
        card = agg.get(key)
        if card is None:
            card = _card_from_rows(str(form), [(form, lemma, tag)], bl=bl)
            agg[key] = card
        else:
            if lemma and lemma not in card["lemmas"]:
                card["lemmas"].append(lemma)
            if tag and tag not in card["tags"] and len(card["tags"]) < 6:
                card["tags"].append(tag)
            card["readings"].append({"lemma": lemma, "tag": tag})
            card["count"] += 1
            if len(card["readings"]) > 1:
                card["ambiguous"] = True
            if "NPR" in str(tag or "") and "proper_names" not in card["kinds"]:
                card["kinds"] = VB.classify_form(str(form), card["tags"])
    con.close()
    rows = list(agg.values())
    if kind_u and kind_u not in {"", "all", "italian_word"}:
        rows = [c for c in rows if kind_u in (c.get("kinds") or [])]
    elif kind_u == "italian_word":
        rows = [c for c in rows if c.get("likely_italian")]
    if blf in {"allowed", "ok", "white"}:
        rows = [c for c in rows if not c.get("blacklisted")]
    rows.sort(key=lambda r: (r.get("form") or "").lower())
    page = rows[off : off + lim] if use_py_slice_off else rows[:lim]
    if sql_filter_n is not None:
        matched = int(sql_filter_n)
    elif use_py_slice_off:
        matched = len(rows)
    else:
        matched = int(st.get("forms_distinct") or len(rows))
    return {
        **base,
        "rows": page,
        "n": len(page),
        "n_matched_est": matched,
        "filter_n": matched,
    }


def set_list_membership(
    form: str, *, black: bool | None = None, white: bool | None = None
) -> dict[str, Any]:
    form_s = (form or "").strip()
    if not form_s:
        return {"ok": False, "reason": "empty_form"}
    key = form_s.lower()
    proj = load_project()
    lists = _lists(proj)
    bl = [str(x) for x in lists.get("blacklist") or []]

    def _add(lst: list[str]) -> None:
        if key not in {x.lower() for x in lst}:
            lst.append(form_s)

    def _remove(lst: list[str]) -> list[str]:
        return [x for x in lst if x.lower() != key]

    # whitelist ignorata (solo blacklist)
    _ = white
    if black is True:
        _add(bl)
    elif black is False:
        bl = _remove(bl)
    lists["blacklist"] = bl
    lists["whitelist"] = []
    proj["vocabulary"] = lists
    save_project(proj)
    return {"ok": True, "form": form_s, "blacklist": bl, "whitelist": []}


def clear_lists() -> dict[str, Any]:
    proj = load_project()
    # mantiene il flag seed cosi' non ripeti seed automatico a ogni clear manuale
    flag = False
    cur = proj.get("vocabulary") if isinstance(proj.get("vocabulary"), dict) else {}
    flag = bool(cur.get("seed_noise_v1"))
    proj["vocabulary"] = {"blacklist": [], "whitelist": [], "seed_noise_v1": flag}
    save_project(proj)
    return {"ok": True, "cleared": True}


def ensure_seeded_blacklist() -> dict[str, Any]:
    proj = load_project()
    lists = _lists(proj)
    # v2 aggiunge nomi propri (NPR) al seed rumore
    if lists.get("seed_noise_v2"):
        return {
            "ok": True,
            "seeded": False,
            "blacklist_n": len(lists.get("blacklist") or []),
        }
    if lists.get("seed_noise_v1") and not lists.get("seed_noise_v2"):
        r = VB.apply_category("proper_names", enable=True)
        proj2 = load_project()
        v = proj2.get("vocabulary") if isinstance(proj2.get("vocabulary"), dict) else {}
        v["seed_noise_v2"] = True
        v["whitelist"] = []
        proj2["vocabulary"] = v
        save_project(proj2)
        return {
            "ok": True,
            "seeded": True,
            "added": r.get("changed"),
            "upgrade": "v2_proper_names",
            "details": [r],
        }
    r = VB.seed_book_noise()
    proj2 = load_project()
    v = proj2.get("vocabulary") if isinstance(proj2.get("vocabulary"), dict) else {}
    v["seed_noise_v1"] = True
    v["seed_noise_v2"] = True
    v["whitelist"] = []
    proj2["vocabulary"] = v
    save_project(proj2)
    return {**r, "seeded": True}
