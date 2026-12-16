"""Schede linguistiche: Morph-it + LexDB; UNKNOWN non validato."""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "p3c" / "data" / "morphit_048.sqlite"
LEX = ROOT / "lexobj" / "data"


def morph_readings(form: str, con) -> list[dict]:
    if not con:
        return []
    cur = con.execute(
        "SELECT lemma, tag FROM morph WHERE form=? COLLATE NOCASE LIMIT 25", (form,)
    )
    return [{"lemma": a, "tag": b, "source": "morphit_048"} for a, b in cur.fetchall()]


def lex_hits(form: str) -> list[dict]:
    path = LEX / "FORMS.jsonl"
    if not path.exists():
        return []
    out = []
    t = form.casefold()
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        o = json.loads(line)
        if (o.get("form") or o.get("surface") or "").casefold() == t:
            out.append(o)
    return out


def build_linguistic_cards(forms: list[str]) -> dict:
    con = sqlite3.connect(str(DB)) if DB.exists() else None
    cards = {}
    for form in forms:
        morph = morph_readings(form, con)
        lf = lex_hits(form)
        lemma = morph[0]["lemma"] if morph else None
        cards[form] = {
            "form": form,
            "lemma": lemma,
            "letture_grammaticali": morph,
            "morfologia": [m["tag"] for m in morph],
            "accordi": "UNKNOWN",
            "frame_pertinenti": "UNKNOWN",
            "sensi_pertinenti": "UNKNOWN",
            "restrizioni": "UNKNOWN",
            "registro": "UNKNOWN",
            "lunghezza_tipografica": len(form),
            "familiarita": None,
            "evidenze": [{"source": "morphit"} ] if morph else [],
            "lexdb_forms": lf[:5],
            "policy": "NOT_RUN",
            "used_by_engine": ["form", "lemma", "morfologia", "is_valid_start"],
            "invented": False,
            "UNKNOWN_not_validated": True,
        }
        if lf:
            cards[form]["evidenze"].append({"source": "lexdb_FORMS"})
    if con:
        con.close()
    return {
        "patrimonio": "C_profili_linguistici",
        "n": len(cards),
        "cards": cards,
        "NOTE": "non inventare dati; UNKNOWN != validato",
    }
