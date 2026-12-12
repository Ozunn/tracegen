"""Caricatori extra G2: CompL-it (TTL) + proxy LexIt da UD."""
from __future__ import annotations

import gzip
import hashlib
import re
import sqlite3
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

_WRITTEN = re.compile(r'ontolex:writtenRep\s+"([^"]+)"@it')
# CompL-it: skos:definition "..." ;  oppure "..." .  (spesso senza @it)
_DEF = re.compile(r'skos:definition\s+"((?:\\.|[^"\\])*)"')
def _sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest().upper()


def load_complit(con: sqlite3.Connection, path: Path, max_defs: int = 200000) -> int:
    """Indice forme + glosse CompL-it (stream, senza RDF full)."""
    if not path.is_file():
        return 0
    con.executescript(
        """
        DROP TABLE IF EXISTS complit_lemma;
        DROP TABLE IF EXISTS complit_def;
        CREATE TABLE complit_lemma(
          lemma TEXT PRIMARY KEY
        );
        CREATE TABLE complit_def(
          lemma TEXT NOT NULL,
          gloss TEXT NOT NULL,
          PRIMARY KEY(lemma, gloss)
        );
        CREATE INDEX idx_complit_def ON complit_def(lemma);
        """
    )
    last_lemma = ""
    lemmas: set[str] = set()
    defs_n = 0
    batch_lem: list[tuple[str]] = []
    batch_def: list[tuple[str, str]] = []
    with gzip.open(path, "rt", encoding="utf-8", errors="replace") as f:
        for line in f:
            for m in _WRITTEN.finditer(line):
                lem = m.group(1).strip().casefold()
                if not lem or len(lem) > 80:
                    continue
                last_lemma = lem
                if lem not in lemmas:
                    lemmas.add(lem)
                    batch_lem.append((lem,))
            if last_lemma and defs_n < max_defs:
                for m in _DEF.finditer(line):
                    gloss = m.group(1).replace('\\"', '"').strip()[:300]
                    if not gloss:
                        continue
                    batch_def.append((last_lemma, gloss))
                    defs_n += 1
            if len(batch_lem) >= 5000:
                con.executemany(
                    "INSERT OR IGNORE INTO complit_lemma(lemma) VALUES(?)",
                    batch_lem,
                )
                batch_lem.clear()
            if len(batch_def) >= 2000:
                con.executemany(
                    "INSERT OR IGNORE INTO complit_def(lemma,gloss) VALUES(?,?)",
                    batch_def,
                )
                batch_def.clear()
    if batch_lem:
        con.executemany(
            "INSERT OR IGNORE INTO complit_lemma(lemma) VALUES(?)", batch_lem
        )
    if batch_def:
        con.executemany(
            "INSERT OR IGNORE INTO complit_def(lemma,gloss) VALUES(?,?)", batch_def
        )
    con.execute(
        "INSERT OR REPLACE INTO source_meta VALUES(?,?,?,?,?,?)",
        (
            "complit_v1",
            "CC BY-NC-SA 4.0+AUTHOR_MANDATE_INTERNAL",
            str(path),
            _sha(path),
            len(lemmas),
            "GitHub release v1.0 CompL-it-2024.02.22.ttl.gz",
        ),
    )
    return len(lemmas)


def load_ud_lexit_proxy(
    con: sqlite3.Connection, path: Path, min_count: int = 3
) -> int:
    """
    Proxy LexIt: da UD ISDT estrae frame grezzi verbo→dipendenze (nsubj/obj/obl…).
    Non e' LexIt ufficiale; e' il sostituto documentato in LMP_SOURCES.
    """
    if not path.is_file():
        return 0
    con.executescript(
        """
        DROP TABLE IF EXISTS ud_verb_frame;
        CREATE TABLE ud_verb_frame(
          lemma TEXT NOT NULL,
          frame TEXT NOT NULL,
          count INTEGER NOT NULL,
          PRIMARY KEY(lemma, frame)
        );
        CREATE INDEX idx_ud_verb ON ud_verb_frame(lemma);
        """
    )
    # sent buffer: id -> (form, lemma, upos, head, deprel)
    sent: dict[int, tuple[str, str, str, int, str]] = {}
    counts: dict[tuple[str, str], int] = defaultdict(int)

    def flush() -> None:
        if not sent:
            return
        for _tid, (_f, lemma, upos, head, _dr) in sent.items():
            if upos != "VERB" or not lemma:
                continue
            slots: list[str] = []
            for _oid, (_of, _ol, opos, ohead, odr) in sent.items():
                if ohead == _tid and odr in (
                    "nsubj",
                    "obj",
                    "iobj",
                    "ccomp",
                    "xcomp",
                    "obl",
                ):
                    slots.append(odr)
            if not slots:
                continue
            c = Counter(slots)
            frame = "+".join(f"{k}:{c[k]}" for k in sorted(c))
            counts[(lemma.casefold(), frame)] += 1
        sent.clear()

    with path.open(encoding="utf-8") as f:
        for line in f:
            line = line.rstrip("\n")
            if not line or line.startswith("#"):
                if not line:
                    flush()
                continue
            if "-" in line.split("\t", 1)[0] or "." in line.split("\t", 1)[0]:
                continue
            parts = line.split("\t")
            if len(parts) < 8:
                continue
            tid = int(parts[0])
            form, lemma, upos = parts[1], parts[2], parts[3]
            head = int(parts[6])
            deprel = parts[7].split(":")[0]
            sent[tid] = (form, lemma, upos, head, deprel)
        flush()

    rows = [
        (lem, fr, n)
        for (lem, fr), n in counts.items()
        if n >= min_count
    ]
    con.executemany(
        "INSERT OR REPLACE INTO ud_verb_frame(lemma,frame,count) VALUES(?,?,?)",
        rows,
    )
    con.execute(
        "INSERT OR REPLACE INTO source_meta VALUES(?,?,?,?,?,?)",
        (
            "ud_isdt_lexit_proxy",
            "CC BY-NC-SA 3.0+AUTHOR_MANDATE_INTERNAL",
            str(path),
            _sha(path),
            len(rows),
            "Proxy LexIt: frame da UD_Italian-ISDT train (non dump LexIt)",
        ),
    )
    return len(rows)
