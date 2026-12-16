"""Indice SQLite locale Morph-it! 048 (non redistribuire il dump grezzo nello ZIP)."""
from __future__ import annotations

import hashlib
import json
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parents[1]
MORPH = REPO / "Esperimenti" / "r00_lingua" / ".cache" / "current_version" / "morph-it_048.txt"
OUT_DIR = ROOT / "p3c" / "data"
DB = OUT_DIR / "morphit_048.sqlite"
MANIFEST = OUT_DIR / "MORPHIT_MANIFEST.json"
EXPECTED_SHA = "705da3220c8b7dafa0731f057303da0c474efe248abe6d7ae331d1e470fd55fa"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def build() -> dict:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    if not MORPH.exists():
        return {
            "status": "MISSING",
            "path": str(MORPH),
            "acquire": "Vedi Esperimenti/r00_d01_biblioteca/Tracegen_core/vendor/MORPHIT_INSTALL.md",
        }
    digest = sha256_file(MORPH)
    if DB.exists():
        DB.unlink()
    con = sqlite3.connect(str(DB))
    cur = con.cursor()
    cur.execute(
        "CREATE TABLE morph ("
        "id INTEGER PRIMARY KEY, form TEXT NOT NULL, lemma TEXT NOT NULL, tag TEXT NOT NULL)"
    )
    cur.execute("CREATE INDEX ix_form ON morph(form)")
    cur.execute("CREATE INDEX ix_lemma ON morph(lemma)")
    forms = set()
    lemmas = set()
    n = 0
    with MORPH.open(encoding="latin-1", errors="strict") as f:
        batch = []
        for line in f:
            parts = line.rstrip("\n").split("\t")
            if len(parts) < 3:
                continue
            form, lemma, tag = parts[0], parts[1], parts[2]
            batch.append((form, lemma, tag))
            forms.add(form)
            lemmas.add(lemma)
            n += 1
            if len(batch) >= 5000:
                cur.executemany("INSERT INTO morph(form, lemma, tag) VALUES (?,?,?)", batch)
                batch.clear()
        if batch:
            cur.executemany("INSERT INTO morph(form, lemma, tag) VALUES (?,?,?)", batch)
    con.commit()
    # stats POS
    pos_rows = cur.execute(
        "SELECT substr(tag,1,4) AS p, COUNT(*) FROM morph GROUP BY p ORDER BY COUNT(*) DESC LIMIT 20"
    ).fetchall()
    con.close()
    report = {
        "status": "FULL_DICTIONARY_INDEXED",
        "resource": "Morph-it!",
        "version": "048",
        "license": "Creative Commons Attribution-ShareAlike 2.0 / LGPL-compatible distribution notes",
        "source_refs": [
            "https://parli.di.unito.it/resources_en.html",
            "Esperimenti/r00_d01_biblioteca/Tracegen_core/vendor/MORPHIT_INSTALL.md",
        ],
        "path_original": str(MORPH),
        "path_sqlite": str(DB),
        "sha256_original": digest,
        "sha256_expected": EXPECTED_SHA,
        "sha_match": digest == EXPECTED_SHA,
        "bytes": MORPH.stat().st_size,
        "rows": n,
        "distinct_forms": len(forms),
        "distinct_lemmas": len(lemmas),
        "pos_top": [{"prefix": a, "n": b} for a, b in pos_rows],
        "note": "Risorsa morfologica, NON dizionario semantico completo dell'italiano.",
        "redistribute_in_zip": False,
    }
    MANIFEST.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return report


def main() -> int:
    r = build()
    print(json.dumps({
        "status": r.get("status"),
        "rows": r.get("rows"),
        "forms": r.get("distinct_forms"),
        "lemmas": r.get("distinct_lemmas"),
        "sha_ok": r.get("sha_match"),
    }, indent=2))
    return 0 if r.get("status") == "FULL_DICTIONARY_INDEXED" else 1


if __name__ == "__main__":
    raise SystemExit(main())
