"""Report lessicale patrimonio pilastri staging (non prova fattibilità libro)."""
from __future__ import annotations

import json
import re
import sqlite3
from collections import Counter
from pathlib import Path
from typing import Any

_LAB = Path(__file__).resolve().parents[2] / "Esperimenti" / "r00_u01_k0_lo"
_MORPH = _LAB / "p3c" / "data" / "morphit_048.sqlite"
_TOK = re.compile(r"[A-Za-zÀ-ÖØ-öø-ÿ']+")


def _forms_lemmas() -> tuple[set[str], dict[str, str]]:
    if not _MORPH.is_file():
        return set(), {}
    con = sqlite3.connect(str(_MORPH))
    try:
        rows = con.execute("SELECT form, lemma, tag FROM morph").fetchall()
    finally:
        con.close()
    forms = {str(r[0]).lower() for r in rows if r[0]}
    lemma = {}
    for f, lem, _tag in rows:
        fl = str(f).lower()
        if fl not in lemma:
            lemma[fl] = str(lem or f).lower()
    return forms, lemma


def report_jsonl(path: str | Path) -> dict[str, Any]:
    p = Path(path)
    if not p.is_file():
        return {"ok": False, "reason": "missing", "path": str(p)}
    rows = [
        json.loads(ln)
        for ln in p.read_text(encoding="utf-8").splitlines()
        if ln.strip()
    ]
    forms_m, lemmas_m = _forms_lemmas()
    roles = Counter()
    forms = Counter()
    lemmas = Counter()
    unknown = 0
    texts = []
    for r in rows:
        roles[str(r.get("role") or "UNKNOWN")] += 1
        t = str(r.get("text") or "")
        texts.append(t)
        for tok in _TOK.findall(t.lower()):
            forms[tok] += 1
            if tok in lemmas_m:
                lemmas[lemmas_m[tok]] += 1
            elif tok not in forms_m:
                unknown += 1
    # duplicati esatti
    hashes = Counter()
    for r in rows:
        h = r.get("text_sha256") or t
        hashes[str(h)] += 1
    dups = sum(1 for c in hashes.values() if c > 1)
    n = len(rows)
    rif = roles.get("RIFLESSIONE", 0)
    con = roles.get("CONSIGLIO_DIRETTO", 0)
    return {
        "ok": True,
        "path": str(p),
        "n_thoughts": n,
        "roles": dict(roles),
        "pct_riflessione": round(100.0 * rif / max(1, n), 2),
        "pct_consiglio": round(100.0 * con / max(1, n), 2),
        "duplicate_hash_groups": dups,
        "forms_distinct": len(forms),
        "lemmas_distinct": len(lemmas),
        "tokens_unknown_morph": unknown,
        "top_forms": forms.most_common(20),
        "top_lemmas": lemmas.most_common(20),
        "note": (
            "Report staging: non dimostra >=100x~300; "
            "80/20 libro composabile e' metrica distinta."
        ),
        "gaps_hint": [
            "aumentare consigli se pct_consiglio << 20 sul libro finale",
            "ridurre UNKNOWN morph con lotti mirati per ruoli Spezza",
            "controllare quasi-duplicati prima di scalare",
        ],
    }
