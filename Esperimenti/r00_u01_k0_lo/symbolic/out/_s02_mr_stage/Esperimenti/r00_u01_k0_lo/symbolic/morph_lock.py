"""Letture Morph-it e lucchetto di schema (strutturato; non giudice semantico)."""
from __future__ import annotations

import os
import sqlite3
from pathlib import Path
from typing import Any

from symbolic.morph_tags import ROLE_SPECS, parse_morph_tag, reading_matches_spec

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
        out = []
        for f, lem, tag in rows:
            out.append(
                {
                    "form": f,
                    "lemma": lem,
                    "tag": tag,
                    "parsed": parse_morph_tag(tag),
                    "source": "morphit_048",
                }
            )
        return out
    finally:
        if own:
            con.close()


def has_required_reading(
    form: str,
    require_substr: list[str] | None = None,
    con: sqlite3.Connection | None = None,
    *,
    role_spec: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """
    PASS se esiste almeno una lettura che soddisfa lo spec strutturato
    (preferito) oppure, in fallback legacy, tutte le sottostringhe.
    Polisemia aggiuntiva non invalida la forma.
    Forma assente dal DB = UNKNOWN (sconosciuta), non FAIL di incompatibilità.
    """
    rs = readings(form, con)
    if not rs:
        return {
            "form": form,
            "readings_n": 0,
            "readings": [],
            "require": require_substr or [],
            "role_spec": role_spec,
            "matched": [],
            "status": "UNKNOWN",
            "reason": "form_unknown_in_morphit",
            "failure_kind": "unknown_form",
        }
    matched = []
    if role_spec:
        for r in rs:
            if reading_matches_spec(r.get("tag"), role_spec):
                matched.append(r)
        mode = "structured"
    else:
        req = list(require_substr or [])
        for r in rs:
            tag = r["tag"] or ""
            if all(s in tag for s in req):
                matched.append(r)
        mode = "substring_legacy"
    if matched:
        status, reason, kind = "PASS", None, None
    else:
        # letture presenti ma nessuna compatibile = incompatibile (FAIL)
        status, reason, kind = "FAIL", "required_morph_reading_absent", "schema_role_mismatch"
    return {
        "form": form,
        "readings_n": len(rs),
        "readings": rs,
        "require": require_substr or [],
        "role_spec": role_spec,
        "match_mode": mode,
        "matched": matched,
        "status": status,
        "reason": reason,
        "failure_kind": kind,
    }


def lock_word(
    form: str,
    lock: dict[str, Any],
    con: sqlite3.Connection | None = None,
    *,
    symbol: str | None = None,
    role_spec: dict[str, Any] | None = None,
) -> dict[str, Any]:
    # Priorita': role_spec esplicito > lock.role_spec > ROLE_SPECS globali S00
    # (niente fallback silenzioso se famiglia fornisce lock senza spec).
    spec = None
    if role_spec:
        spec = dict(role_spec)
    elif lock.get("role_spec"):
        spec = dict(lock["role_spec"])
    elif symbol and symbol in ROLE_SPECS and not lock.get("disable_global_role_spec"):
        spec = ROLE_SPECS[symbol]
    return has_required_reading(
        form,
        list(lock.get("require_tag_substr") or []),
        con,
        role_spec=spec,
    )


def role_spec_for_symbol(symbol: str) -> dict[str, Any]:
    return dict(ROLE_SPECS.get(symbol) or {})
