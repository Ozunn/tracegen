"""Setaccio vocabolario libro-oracolo: bottone con regole meccaniche reversibili."""
from __future__ import annotations

import re
import sqlite3
from pathlib import Path
from typing import Any

SIEVE_POLICY_ID = "rastrello_oracolo_v1"

_LAB = Path(__file__).resolve().parents[2] / "Esperimenti" / "r00_u01_k0_lo"
_MORPH = _LAB / "p3c" / "data" / "morphit_048.sqlite"

# Forma alfabetica IT con almeno un trattino interno (niente emoticon)
_HYPHEN_ALPHA = re.compile(
    r"^[A-Za-zÀàÈèÉéÌìÍíÎîÒòÓóÙùÚú']+[A-Za-zÀàÈèÉéÌìÍíÎîÒòÓóÙùÚú'\-]*"
    r"-[A-Za-zÀàÈèÉéÌìÍíÎîÒòÓóÙùÚú'\-]+$"
)


def _connect() -> sqlite3.Connection | None:
    if not _MORPH.is_file():
        return None
    return sqlite3.connect(f"file:{_MORPH.as_posix()}?mode=ro", uri=True)


def is_hyphen_compound(form: str) -> bool:
    f = (form or "").strip()
    if "-" not in f:
        return False
    return bool(_HYPHEN_ALPHA.match(f))


def is_interjection_tags(tags: list[str] | None) -> bool:
    for t in tags or []:
        u = (t or "").strip().upper()
        if u == "INT" or u.startswith("INT:") or u.startswith("INT+"):
            return True
        # Morph-it usa spesso il solo token INT
        if u.split("+")[0].split(":")[0] == "INT":
            return True
    return False


def collect_int_forms(*, limit: int = 5000) -> list[str]:
    con = _connect()
    if con is None:
        return []
    try:
        rows = con.execute(
            "SELECT DISTINCT form FROM morph "
            "WHERE upper(tag) = 'INT' OR upper(tag) LIKE 'INT:%' "
            "OR upper(tag) LIKE 'INT+%' "
            "ORDER BY form LIMIT ?",
            (int(limit),),
        ).fetchall()
    finally:
        con.close()
    return [str(r[0]) for r in rows if r and r[0]]


def collect_hyphen_forms(*, limit: int = 20000) -> list[str]:
    con = _connect()
    if con is None:
        return []
    out: list[str] = []
    seen: set[str] = set()
    try:
        rows = con.execute(
            "SELECT DISTINCT form FROM morph WHERE form LIKE '%-%' "
            "ORDER BY form LIMIT ?",
            (max(int(limit) * 3, int(limit)),),
        ).fetchall()
    finally:
        con.close()
    for (form,) in rows:
        f = str(form or "")
        if not is_hyphen_compound(f):
            continue
        ck = f.casefold()
        if ck in seen:
            continue
        seen.add(ck)
        out.append(f)
        if len(out) >= int(limit):
            break
    return out


def run_sieve_pack(enabled_ids: list[str] | None = None) -> dict[str, Any]:
    """Compat: delega al Rastrello (filtri manifesto / checkbox)."""
    from studio.services import rastrello_service as RST

    return RST.run_rastrello(enabled_ids)
