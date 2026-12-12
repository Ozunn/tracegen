"""Carica Flex It (MIT) + morph-it-ud Morph→UD (CC-BY-SA) nell'indice G2.

Solo it_morphit_ud.tsv (NO file ISDT NC). Aggiornamento incrementale: non ricostruisce
tutto il DB. Autore: AUTHOR_USE_MANDATE_20261212.
"""
from __future__ import annotations

import csv
import hashlib
import sqlite3
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
ACQ = ROOT / "Evergreen" / "LMP" / "acquired"
DB = ACQ / "lmp_sources.sqlite"


def _sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest().upper()


def _con() -> sqlite3.Connection:
    con = sqlite3.connect(str(DB))
    con.execute("PRAGMA journal_mode=WAL")
    con.execute("PRAGMA synchronous=NORMAL")
    return con


def load_flexit(con: sqlite3.Connection) -> int:
    nouns = ACQ / "flexit" / "Flex_it_nouns.csv"
    adjs = ACQ / "flexit" / "Flex_it_adj.csv"
    if not nouns.is_file() and not adjs.is_file():
        return 0
    con.executescript(
        """
        DROP TABLE IF EXISTS flexit_form;
        CREATE TABLE flexit_form(
          form TEXT NOT NULL,
          lemma TEXT NOT NULL,
          pos TEXT,
          gender TEXT,
          number TEXT,
          ending TEXT,
          inf_class TEXT NOT NULL,
          form_amb TEXT,
          PRIMARY KEY(form, lemma, inf_class)
        );
        CREATE INDEX idx_flex_form ON flexit_form(form);
        CREATE INDEX idx_flex_lemma ON flexit_form(lemma);
        """
    )
    n = 0
    batch: list[tuple[str, str, str, str, str, str, str, str]] = []

    def _flush() -> None:
        nonlocal batch
        if batch:
            con.executemany(
                "INSERT OR IGNORE INTO flexit_form"
                "(form,lemma,pos,gender,number,ending,inf_class,form_amb) "
                "VALUES(?,?,?,?,?,?,?,?)",
                batch,
            )
            batch = []

    for path, default_pos in ((nouns, "NOUN"), (adjs, "ADJ")):
        if not path.is_file():
            continue
        with path.open(encoding="utf-8", newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                form = str(row.get("Form") or "").strip().casefold()
                lemma = str(row.get("Lemma") or "").strip().casefold()
                ic = str(row.get("Inf_class") or "").strip()
                if not form or not lemma or not ic:
                    continue
                batch.append(
                    (
                        form,
                        lemma,
                        str(row.get("POS") or default_pos),
                        str(row.get("Gender") or ""),
                        str(row.get("Number") or ""),
                        str(row.get("Ending") or ""),
                        ic,
                        str(row.get("Form_amb") or ""),
                    )
                )
                n += 1
                if len(batch) >= 5000:
                    _flush()
    _flush()
    lic = ACQ / "flexit" / "LICENSE"
    con.execute(
        "INSERT OR REPLACE INTO source_meta VALUES(?,?,?,?,?,?)",
        (
            "flex_it",
            "MIT",
            str(nouns.parent),
            _sha(nouns) if nouns.is_file() else "",
            n,
            "Flex It v1 nouns+adj; classe flessiva reale (Pescuma et al. 2021)",
        ),
    )
    return n


def load_morphud(con: sqlite3.Connection) -> int:
    path = ACQ / "morphud" / "it_morphit_ud.tsv"
    if not path.is_file():
        return 0
    con.executescript(
        """
        DROP TABLE IF EXISTS morphud_form;
        CREATE TABLE morphud_form(
          form TEXT NOT NULL,
          lemma TEXT NOT NULL,
          upos TEXT NOT NULL,
          feats TEXT NOT NULL,
          PRIMARY KEY(form, lemma, upos, feats)
        );
        CREATE INDEX idx_mud_form ON morphud_form(form);
        CREATE INDEX idx_mud_lemma ON morphud_form(lemma);
        """
    )
    n = 0
    batch: list[tuple[str, str, str, str]] = []
    with path.open(encoding="utf-8") as f:
        for line in f:
            line = line.rstrip("\n")
            if not line or line.startswith("#"):
                continue
            parts = line.split("\t")
            if len(parts) < 4:
                continue
            form, lemma, upos, feats = parts[0], parts[1], parts[2], parts[3]
            form = form.strip().casefold()
            lemma = lemma.strip().casefold()
            if not form or not lemma:
                continue
            batch.append((form, lemma, upos.strip(), feats.strip() or "_"))
            n += 1
            if len(batch) >= 8000:
                con.executemany(
                    "INSERT OR IGNORE INTO morphud_form"
                    "(form,lemma,upos,feats) VALUES(?,?,?,?)",
                    batch,
                )
                batch.clear()
    if batch:
        con.executemany(
            "INSERT OR IGNORE INTO morphud_form(form,lemma,upos,feats) VALUES(?,?,?,?)",
            batch,
        )
    con.execute(
        "INSERT OR REPLACE INTO source_meta VALUES(?,?,?,?,?,?)",
        (
            "morph_it_ud",
            "CC-BY-SA-2.0",
            str(path),
            _sha(path),
            n,
            "ellepannitto/morph-it-ud it_morphit_ud.tsv ONLY (no ISDT NC)",
        ),
    )
    return n


def build_extra() -> dict[str, Any]:
    con = _con()
    try:
        stats = {
            "flex_it": load_flexit(con),
            "morph_it_ud": load_morphud(con),
        }
        con.commit()
    finally:
        con.close()
    return {
        "ok": True,
        "db": str(DB),
        "stats": stats,
        "mandate": "AUTHOR_USE_MANDATE_20261212",
        "note": "ISDT-derived files intentionally NOT loaded (NC)",
    }


if __name__ == "__main__":
    import json

    print(json.dumps(build_extra(), indent=2))
