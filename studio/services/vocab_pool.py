"""Conteggi pool libro: italiane / escluse / restanti (dopo blacklist)."""
from __future__ import annotations

import sqlite3
import time
from typing import Any

# Forme alphabetiche IT senza NPR (allineato a list_cards bookish)
ALPHA_SQL = (
    "form GLOB '[A-Za-zÀÈÉÌÍÎÒÓÙÚàèéìíîòóùú]*' AND tag NOT LIKE '%NPR%'"
)
_CHUNK = 400
_cache: dict[str, Any] = {"key": "", "at": 0.0, "val": None, "hit": None}
_italian_n_cache: int | None = None


def clear_cache() -> None:
    global _italian_n_cache
    _cache["key"] = ""
    _cache["val"] = None
    _cache["hit"] = None
    _italian_n_cache = None


def peek_pool_counts() -> dict[str, Any] | None:
    """Restituisce cache pool se calda; altrimenti None (niente Morph a freddo)."""
    val = _cache.get("val")
    return dict(val) if isinstance(val, dict) else None


def _chunks(items: list[str], n: int = _CHUNK) -> list[list[str]]:
    return [items[i : i + n] for i in range(0, len(items), n)]


def _italian_pool_n(con: sqlite3.Connection) -> int:
    global _italian_n_cache
    if _italian_n_cache is not None:
        return _italian_n_cache
    _italian_n_cache = int(
        con.execute(
            f"SELECT COUNT(DISTINCT form) FROM morph WHERE {ALPHA_SQL}"
        ).fetchone()[0]
        or 0
    )
    return _italian_n_cache


def _black_in_italian(con: sqlite3.Connection, bl_lower: list[str]) -> set[str]:
    """Intersezione blacklist ∩ italiane via TEMP TABLE (niente IN a pezzi lenti)."""
    if not bl_lower:
        return set()
    con.execute("DROP TABLE IF EXISTS temp._tg_bl")
    con.execute("CREATE TEMP TABLE _tg_bl(f TEXT PRIMARY KEY)")
    con.executemany(
        "INSERT OR IGNORE INTO _tg_bl(f) VALUES (?)",
        [(x,) for x in bl_lower],
    )
    rows = con.execute(
        f"SELECT DISTINCT lower(m.form) FROM morph m "
        f"INNER JOIN _tg_bl b ON lower(m.form)=b.f "
        f"WHERE {ALPHA_SQL}"
    ).fetchall()
    hit = {str(f) for (f,) in rows if f}
    con.execute("DROP TABLE IF EXISTS temp._tg_bl")
    return hit


def _project_mtime_ns() -> int:
    try:
        from studio.services.project_store import project_path

        pp = project_path()
        return int(pp.stat().st_mtime_ns) if pp.is_file() else 0
    except Exception:  # noqa: BLE001
        return 0


def _bl_key(bl_n: int, project_mtime_ns: int) -> str:
    # Chiave stabile senza sorted(165k): mtime progetto + numerosita'.
    return f"{project_mtime_ns}:{bl_n}"


def pool_counts(con: sqlite3.Connection, blacklist: list[str]) -> dict[str, Any]:
    """italiane_pool, black_in_pool, restanti (non in blacklist)."""
    bl_set = {str(x).casefold() for x in (blacklist or []) if str(x).strip()}
    bl_lower = list(bl_set)
    p_mt = _project_mtime_ns()
    key = _bl_key(len(bl_lower), p_mt)
    now = time.time()
    # Cache lunga: invalida con clear_cache() dopo rastrello / blacklist.
    if _cache["key"] == key and _cache["val"] and (now - float(_cache["at"])) < 600:
        return dict(_cache["val"])
    italian_n = _italian_pool_n(con)
    if not bl_lower:
        hit: set[str] = set()
        out = {
            "italian_pool_n": italian_n,
            "black_in_pool_n": 0,
            "remaining_n": italian_n,
            "blacklist_n": 0,
        }
    else:
        hit = _black_in_italian(con, bl_lower)
        out = {
            "italian_pool_n": italian_n,
            "black_in_pool_n": len(hit),
            "remaining_n": max(0, italian_n - len(hit)),
            "blacklist_n": len(bl_lower),
        }
    _cache["key"] = key
    _cache["at"] = now
    _cache["val"] = dict(out)
    _cache["hit"] = hit
    return out


def fetch_remaining_italian(
    con: sqlite3.Connection,
    blacklist: list[str],
    *,
    limit: int,
    offset: int,
) -> tuple[list[tuple[Any, ...]], dict[str, Any]]:
    """Righe morph del pool restanti; pagina per forme distinte + conteggi."""
    bl_lower = [str(x).casefold() for x in (blacklist or []) if str(x).strip()]
    lim = max(1, int(limit))
    off = max(0, int(offset))
    counts = pool_counts(con, blacklist)
    hit = _cache.get("hit") if isinstance(_cache.get("hit"), set) else set()
    if bl_lower and not hit:
        hit = _black_in_italian(con, bl_lower)
        _cache["hit"] = hit

    # Scorri forme italiane ordinate saltando le black (pagina su forme distinte)
    # Finestra ampia per compensare densita' blacklist
    need = off + lim
    batch = max(need * 3, lim * 20, 500)
    collected: list[str] = []
    sql_off = 0
    guard = 0
    while len(collected) < need and guard < 40:
        guard += 1
        rows = con.execute(
            f"SELECT DISTINCT form FROM morph WHERE {ALPHA_SQL} "
            "ORDER BY lower(form) LIMIT ? OFFSET ?",
            (batch, sql_off),
        ).fetchall()
        if not rows:
            break
        for (form,) in rows:
            fk = str(form).casefold()
            if fk in hit:
                continue
            collected.append(str(form))
            if len(collected) >= need:
                break
        sql_off += len(rows)
        if len(rows) < batch:
            break

    page_forms = collected[off : off + lim]
    if not page_forms:
        return [], counts
    ph = ",".join("?" * len(page_forms))
    morph_rows = list(
        con.execute(
            f"SELECT form, lemma, tag FROM morph WHERE form IN ({ph}) "
            "ORDER BY lower(form)",
            page_forms,
        ).fetchall()
    )
    return morph_rows, counts
