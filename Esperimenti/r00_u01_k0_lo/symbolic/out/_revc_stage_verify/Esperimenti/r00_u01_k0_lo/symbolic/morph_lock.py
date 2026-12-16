"""Letture Morph-it e lucchetto di schema (non unico giudice semantico)."""
from __future__ import annotations

import os
import sqlite3
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
_FULL = ROOT / "p3c" / "data" / "morphit_048.sqlite"
_FIX = ROOT / "symbolic" / "fixtures" / "morphit_s00" / "morphit_s00_min.sqlite"


def resolve_db(db: Path | None = None) -> Path:
    if db is not None:
        return db
    env = os.environ.get("TRACEGEN_MORPH_DB")
    if env:
        return Path(env)
    if _FULL.is_file():
        return _FULL
    return _FIX


DEFAULT_DB = _FULL


def connect(db: Path | None = None) -> sqlite3.Connection:
    path = resolve_db(db)
    return sqlite3.connect(f"file:{path.as_posix()}?mode=ro", uri=True)


def readings(form: str, con: sqlite3.Connection | None = None) -> list[dict[str, Any]]:
    own = con is None
    if own:
        con = connect()
    try:
        rows = con.execute(
            "SELECT form, lemma, tag FROM morph WHERE form = ?", (form,)
        ).fetchall()
        out = [{"form": f, "lemma": lem, "tag": tag, "source": "morphit_048"} for f, lem, tag in rows]
        return out
    finally:
        if own:
            con.close()


def has_required_reading(form: str, require_substr: list[str], con: sqlite3.Connection | None = None) -> dict[str, Any]:
    """PASS se esiste almeno una lettura che contiene tutte le sottostringhe richieste.

    Polisemia aggiuntiva non invalida la forma (Prompt 032 §05).
    """
    rs = readings(form, con)
    matched = []
    for r in rs:
        tag = r["tag"] or ""
        if all(s in tag for s in require_substr):
            matched.append(r)
    return {
        "form": form,
        "readings_n": len(rs),
        "readings": rs,
        "require": require_substr,
        "matched": matched,
        "status": "PASS" if matched else "FAIL",
        "reason": None if matched else "required_morph_reading_absent",
    }


def lock_word(form: str, lock: dict[str, Any], con: sqlite3.Connection | None = None) -> dict[str, Any]:
    return has_required_reading(form, list(lock.get("require_tag_substr") or []), con)
