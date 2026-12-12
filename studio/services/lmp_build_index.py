"""Costruisce SQLite indici dalle fonti LMP acquisite (G2, uso autore interno)."""
from __future__ import annotations

import gzip
import hashlib
import json
import sqlite3
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
ACQ = ROOT / "Evergreen" / "LMP" / "acquired"
DB = ACQ / "lmp_sources.sqlite"
MANIFEST = ACQ / "manifests" / "BUILD_MANIFEST.json"


def _sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest().upper()


def _connect() -> sqlite3.Connection:
    ACQ.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(str(DB))
    con.execute("PRAGMA journal_mode=WAL")
    con.execute("PRAGMA synchronous=NORMAL")
    return con


def _schema(con: sqlite3.Connection) -> None:
    con.executescript(
        """
        DROP TABLE IF EXISTS omw_lemma;
        DROP TABLE IF EXISTS unimorph_form;
        DROP TABLE IF EXISTS wiki_lemma;
        DROP TABLE IF EXISTS tpas_verb;
        DROP TABLE IF EXISTS source_meta;
        CREATE TABLE source_meta(
          source TEXT PRIMARY KEY,
          license_status TEXT,
          path TEXT,
          sha256 TEXT,
          rows_n INTEGER,
          note TEXT
        );
        CREATE TABLE omw_lemma(
          lemma TEXT NOT NULL,
          synset TEXT NOT NULL,
          pack TEXT NOT NULL,
          PRIMARY KEY(pack, lemma, synset)
        );
        CREATE INDEX idx_omw_lemma ON omw_lemma(lemma);
        CREATE TABLE unimorph_form(
          form TEXT NOT NULL,
          lemma TEXT NOT NULL,
          feats TEXT NOT NULL,
          PRIMARY KEY(form, lemma, feats)
        );
        CREATE INDEX idx_um_form ON unimorph_form(form);
        CREATE INDEX idx_um_lemma ON unimorph_form(lemma);
        CREATE TABLE wiki_lemma(
          lemma TEXT NOT NULL,
          pos TEXT,
          gloss TEXT,
          PRIMARY KEY(lemma, pos, gloss)
        );
        CREATE INDEX idx_wiki_lemma ON wiki_lemma(lemma);
        CREATE TABLE tpas_verb(
          lemma TEXT PRIMARY KEY,
          patterns_json TEXT NOT NULL,
          pattern_n INTEGER NOT NULL
        );
        """
    )


def _load_omw(con: sqlite3.Connection, path: Path, pack: str, lic: str) -> int:
    if not path.is_file():
        return 0
    n = 0
    batch: list[tuple[str, str, str]] = []
    with path.open(encoding="utf-8") as f:
        for line in f:
            if not line or line.startswith("#"):
                continue
            parts = line.rstrip("\n").split("\t")
            if len(parts) < 3:
                continue
            syn, kind, lemma = parts[0], parts[1], parts[2]
            if ":lemma" not in kind:
                continue
            lemma = lemma.strip()
            if not lemma or len(lemma) > 80:
                continue
            batch.append((lemma.casefold(), syn, pack))
            if len(batch) >= 5000:
                con.executemany(
                    "INSERT OR IGNORE INTO omw_lemma(lemma,synset,pack) VALUES(?,?,?)",
                    batch,
                )
                n += len(batch)
                batch.clear()
    if batch:
        con.executemany(
            "INSERT OR IGNORE INTO omw_lemma(lemma,synset,pack) VALUES(?,?,?)",
            batch,
        )
        n += len(batch)
    con.execute(
        "INSERT OR REPLACE INTO source_meta VALUES(?,?,?,?,?,?)",
        (f"omw_{pack}", lic, str(path), _sha(path), n, "OMW tab lemmas"),
    )
    return n


def _load_unimorph(con: sqlite3.Connection, path: Path) -> int:
    if not path.is_file():
        return 0
    n = 0
    batch: list[tuple[str, str, str]] = []
    with path.open(encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            parts = line.split("\t")
            if len(parts) < 3:
                continue
            lemma, form, feats = parts[0], parts[1], parts[2]
            batch.append((form.casefold(), lemma.casefold(), feats))
            if len(batch) >= 8000:
                con.executemany(
                    "INSERT OR IGNORE INTO unimorph_form(form,lemma,feats) "
                    "VALUES(?,?,?)",
                    batch,
                )
                n += len(batch)
                batch.clear()
    if batch:
        con.executemany(
            "INSERT OR IGNORE INTO unimorph_form(form,lemma,feats) VALUES(?,?,?)",
            batch,
        )
        n += len(batch)
    con.execute(
        "INSERT OR REPLACE INTO source_meta VALUES(?,?,?,?,?,?)",
        (
            "unimorph_ita",
            "CC BY-SA 3.0",
            str(path),
            _sha(path),
            n,
            "UniMorph Italian paradigms",
        ),
    )
    return n


def _load_wiki(con: sqlite3.Connection, path: Path, max_rows: int = 400000) -> int:
    if not path.is_file():
        return 0
    n = 0
    batch: list[tuple[str, str, str]] = []
    with gzip.open(path, "rt", encoding="utf-8") as f:
        for line in f:
            if n >= max_rows:
                break
            try:
                obj = json.loads(line)
            except json.JSONDecodeError:
                continue
            if obj.get("lang_code") != "it":
                continue
            word = str(obj.get("word") or "").strip()
            if not word:
                continue
            pos = str(obj.get("pos") or "")
            gloss = ""
            for sense in obj.get("senses") or []:
                gl = sense.get("glosses") or []
                if gl:
                    gloss = str(gl[0])[:240]
                    break
            if not gloss:
                continue
            batch.append((word.casefold(), pos, gloss))
            n += 1
            if len(batch) >= 4000:
                con.executemany(
                    "INSERT OR IGNORE INTO wiki_lemma(lemma,pos,gloss) VALUES(?,?,?)",
                    batch,
                )
                batch.clear()
    if batch:
        con.executemany(
            "INSERT OR IGNORE INTO wiki_lemma(lemma,pos,gloss) VALUES(?,?,?)",
            batch,
        )
    con.execute(
        "INSERT OR REPLACE INTO source_meta VALUES(?,?,?,?,?,?)",
        (
            "wiktionary_it",
            "CC BY-SA 4.0",
            str(path),
            _sha(path),
            n,
            "Kaikki it-extract; solo lang_code=it",
        ),
    )
    return n


def _load_tpas(con: sqlite3.Connection, zip_path: Path) -> int:
    if not zip_path.is_file():
        return 0
    with zipfile.ZipFile(zip_path) as zf:
        raw = zf.read("datbase.json")
    db = json.loads(raw.decode("utf-8"))
    n = 0
    for h in db.get("data") or []:
        lemma = str(h.get("query") or "").strip().casefold()
        if not lemma:
            continue
        patterns: list[dict[str, Any]] = []
        for lab in h.get("labels") or []:
            d = lab.get("data") or {}
            patterns.append(
                {
                    "label": str(lab.get("label") or ""),
                    "pattern_string": str(d.get("pattern_string") or ""),
                    "no_object": bool(d.get("no_object")),
                    "subject_semtypes": list(d.get("subject_semtypes") or []),
                    "object_semtypes": list(d.get("object_semtypes") or []),
                    "idiom": bool(d.get("idiom")),
                }
            )
        con.execute(
            "INSERT OR REPLACE INTO tpas_verb(lemma,patterns_json,pattern_n) "
            "VALUES(?,?,?)",
            (lemma, json.dumps(patterns, ensure_ascii=False), len(patterns)),
        )
        n += 1
    con.execute(
        "INSERT OR REPLACE INTO source_meta VALUES(?,?,?,?,?,?)",
        (
            "tpas_sketch",
            "AUTHOR_CONFIRMED_PRIOR_ACQUISITION",
            str(zip_path),
            _sha(zip_path),
            n,
            "ZIP completo in uso (1165 verbi); permesso autore 2026-12-12",
        ),
    )
    return n


def build() -> dict[str, Any]:
    from studio.services import lmp_load_extra as EXT

    con = _connect()
    try:
        _schema(con)
        stats = {
            "omw_mwn": _load_omw(
                con, ACQ / "omw" / "wn-data-ita-mwn.tab", "mwn", "CC BY 3.0"
            ),
            "omw_iwn": _load_omw(
                con, ACQ / "omw" / "wn-data-ita-iwn.tab", "iwn", "ODC-BY"
            ),
            "unimorph": _load_unimorph(con, ACQ / "unimorph" / "ita"),
            "wiktionary": _load_wiki(
                con, ACQ / "wiktionary" / "it-extract.jsonl.gz"
            ),
            "tpas": _load_tpas(con, ACQ / "tpas" / "tpas_secure.zip"),
            "complit": EXT.load_complit(
                con, ACQ / "complit" / "CompL-it-2024.02.22.ttl.gz"
            ),
            "ud_lexit_proxy": EXT.load_ud_lexit_proxy(
                con, ACQ / "ud" / "it_isdt-ud-train.conllu"
            ),
        }
        con.commit()
    finally:
        con.close()
    out = {
        "built_utc": datetime.now(timezone.utc).isoformat(),
        "db": str(DB),
        "stats": stats,
        "mandate": "AUTHOR_USE_MANDATE_20261212",
        "tpas_note": (
            "Archivio completo gia in uso (1165 verbi). "
            "Autore: acquisizione precedente = permesso confermato."
        ),
    }
    MANIFEST.parent.mkdir(parents=True, exist_ok=True)
    MANIFEST.write_text(json.dumps(out, indent=2), encoding="utf-8")
    return out


if __name__ == "__main__":
    print(json.dumps(build(), indent=2))
