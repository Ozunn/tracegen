"""Vocabolario Morph-it + blacklist-only (niente whitelist attiva)."""
from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any

from studio.services import vocab_blacklist as VB
from studio.services import vocab_card as VC
from studio.services import vocab_pool as VP
from studio.services.project_store import load_project, save_project

# Compat test / bridge legacy
_card_from_rows = VC.card_from_rows

_LAB = Path(__file__).resolve().parents[2] / "Esperimenti" / "r00_u01_k0_lo"
_MORPH = _LAB / "p3c" / "data" / "morphit_048.sqlite"
_morph_stats_cache: dict[str, Any] | None = None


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


def _morph_totals(con: sqlite3.Connection) -> dict[str, int]:
    global _morph_stats_cache
    if _morph_stats_cache is not None:
        return _morph_stats_cache
    _morph_stats_cache = {
        "rows_morph": int(con.execute("SELECT COUNT(*) FROM morph").fetchone()[0]),
        "forms_distinct": int(
            con.execute("SELECT COUNT(DISTINCT form) FROM morph").fetchone()[0]
        ),
        "lemmas_distinct": int(
            con.execute("SELECT COUNT(DISTINCT lemma) FROM morph").fetchone()[0]
        ),
        "npr_forms": int(
            con.execute(
                "SELECT COUNT(DISTINCT form) FROM morph WHERE tag LIKE '%NPR%'"
            ).fetchone()[0]
        ),
    }
    return _morph_stats_cache


def stats() -> dict[str, Any]:
    con = _connect()
    if con is None:
        return {"ok": False, "reason": "morphit_missing", "path": str(_MORPH)}
    try:
        totals = _morph_totals(con)
        proj = load_project()
        lists = _lists(proj)
        ew = (proj.get("vocabulary") or {}).get("editorial_whitelist") or {}
        ew_forms = list(ew.get("forms") or []) if isinstance(ew, dict) else []
        ew_n = int(ew.get("n") or len(ew_forms)) if isinstance(ew, dict) else 0
        from studio.services import exclusion_registry as EX

        bl_keys = EX.active_form_keys(proj)
        # Niente sorted(165k) a ogni stats: pool_counts usa set casefold.
        bl_list = list(bl_keys)
        pool = VP.pool_counts(con, bl_list)
    finally:
        con.close()
    return {
        "ok": True,
        "rows_morph": totals["rows_morph"],
        "forms_distinct": totals["forms_distinct"],
        "lemmas_distinct": totals["lemmas_distinct"],
        "npr_forms": totals["npr_forms"],
        "blacklist_n": len(bl_list),
        "italian_pool_n": pool.get("italian_pool_n") or 0,
        "black_in_pool_n": pool.get("black_in_pool_n") or 0,
        "remaining_n": pool.get("remaining_n") or 0,
        "whitelist_n": ew_n,
        "whitelist_disabled": False,
        "editorial_whitelist_policy": (ew.get("policy") if isinstance(ew, dict) else None),
        "source": "Morph-it 048",
        "path": str(_MORPH),
        "italian_note": (
            "Morph-it e' morfologia italiana: include anche NPR, emoticon, "
            "cifre e prestiti. Non e' un dizionario solo-libro. "
            f"Dopo rastrello (solo italiane alphabetiche): restanti "
            f"{pool.get('remaining_n') or 0} "
            f"(escluse nel pool {pool.get('black_in_pool_n') or 0}; "
            f"esclusioni attive {len(bl_list)})."
        ),
        "categories": VB.CATEGORIES,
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
    # Non richiamare stats() qui: raddoppiava Morph COUNT + pool (avvio lentissimo)
    proj = load_project()
    lists = _lists(proj)
    # Fonte unica: registry ACTIVE ∪ blacklist (tronchi rastrello inclusi)
    from studio.services import exclusion_registry as EX

    bl = EX.active_form_keys(proj)
    bl_raw = sorted(bl)
    q = (query or "").strip().lower()
    role_u = (role or "").strip().upper()
    kind_u = (kind or "").strip().lower()
    blf = (bl_filter or "all").strip().lower()
    lim = max(20, min(200, int(limit)))
    off = max(0, int(offset))
    forms_n = 0
    lemmas_n = 0
    if con is not None:
        totals = _morph_totals(con)
        forms_n = totals["forms_distinct"]
        lemmas_n = totals["lemmas_distinct"]
    base = {
        "ok": True,
        "limit": lim,
        "offset": off,
        "bl_filter": blf,
        "kind": kind_u,
        "forms_distinct": forms_n,
        "lemmas_distinct": lemmas_n,
        "blacklist_n": len(bl),
        "whitelist_n": 0,
        "whitelist_disabled": True,
        "source": "Morph-it 048",
        "complete": True,
        "italian_note": "",
        "categories": VB.CATEGORIES,
        "note": "Setaccio: ESCLUSA in blacklist; italiane = DA_VALUTARE (no AMMESSA auto).",
    }
    if con is None:
        return {
            **base,
            "ok": False,
            "reason": "morphit_missing",
            "rows": [],
            "n": 0,
            "n_matched_est": 0,
            "filter_n": 0,
        }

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
            card = VC.card_from_rows(disp, morph_rows, bl=bl)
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
    pool_meta: dict[str, Any] = {}
    _alpha = VP.ALPHA_SQL
    # Default libro: solo restanti italiane — conteggio e pagina veri
    if (
        not q
        and kind_u == "italian_word"
        and blf in {"allowed", "ok", "white"}
        and (not role_u or role_u == "TUTTI")
    ):
        morph_rows, pool_meta = VP.fetch_remaining_italian(
            con, bl_raw, limit=lim, offset=off
        )
        agg_pre: dict[str, dict[str, Any]] = {}
        for form, lemma, tag in morph_rows:
            key = str(form).lower()
            card = agg_pre.get(key)
            if card is None:
                card = VC.card_from_rows(str(form), [(form, lemma, tag)], bl=bl)
                agg_pre[key] = card
            else:
                if lemma and lemma not in card["lemmas"]:
                    card["lemmas"].append(lemma)
                if tag and tag not in card["tags"] and len(card["tags"]) < 6:
                    card["tags"].append(tag)
                card["readings"].append({"lemma": lemma, "tag": tag})
                card["count"] += 1
        con.close()
        rows_out = list(agg_pre.values())
        rows_out.sort(key=lambda r: (r.get("form") or "").lower())
        page_out = rows_out[:lim]
        rem = int(pool_meta.get("remaining_n") or len(rows_out))
        return {
            **base,
            "rows": page_out,
            "n": len(page_out),
            "n_matched_est": rem,
            "filter_n": rem,
            "remaining_n": rem,
            "italian_pool_n": pool_meta.get("italian_pool_n") or 0,
            "black_in_pool_n": pool_meta.get("black_in_pool_n") or 0,
            "page_from": off + 1 if page_out else 0,
            "page_to": off + len(page_out),
        }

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
        r = VC.role_from_tag(str(tag or ""))
        if role_u and role_u != "TUTTI" and r != role_u:
            continue
        key = str(form).lower()
        card = agg.get(key)
        if card is None:
            card = VC.card_from_rows(str(form), [(form, lemma, tag)], bl=bl)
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
