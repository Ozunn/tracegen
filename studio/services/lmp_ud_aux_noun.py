"""Indici UD: auxiliary_selection (essere/avere) + frame modificatori NOUN.

Fonte: UD Italian-ISDT train gia in acquired/ud (CC BY-NC-SA 3.0 + mandato autore).
MarkIT CC BY 4.0 e troppo piccolo (~1k frasi) per copertura lessicale nomi.
"""
from __future__ import annotations

import hashlib
import sqlite3
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

_AUX_LEMMAS = frozenset({"essere", "avere"})
_NOUN_DEPS = frozenset(
    {"amod", "nmod", "det", "acl", "appos", "nummod", "case", "compound"}
)


def _sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest().upper()


def _iter_sents(path: Path):
    sent: dict[int, tuple[str, str, str, int, str]] = {}
    with path.open(encoding="utf-8") as f:
        for line in f:
            line = line.rstrip("\n")
            if not line or line.startswith("#"):
                if not line and sent:
                    yield sent
                    sent = {}
                continue
            tid_s = line.split("\t", 1)[0]
            if "-" in tid_s or "." in tid_s:
                continue
            parts = line.split("\t")
            if len(parts) < 8:
                continue
            tid = int(parts[0])
            sent[tid] = (
                parts[1],
                parts[2],
                parts[3],
                int(parts[6]),
                parts[7].split(":")[0],
            )
        if sent:
            yield sent


def load_ud_aux(con: sqlite3.Connection, path: Path, min_count: int = 3) -> int:
    if not path.is_file():
        return 0
    con.executescript(
        """
        DROP TABLE IF EXISTS ud_verb_aux;
        CREATE TABLE ud_verb_aux(
          lemma TEXT NOT NULL,
          aux TEXT NOT NULL,
          count INTEGER NOT NULL,
          PRIMARY KEY(lemma, aux)
        );
        CREATE INDEX idx_ud_aux ON ud_verb_aux(lemma);
        """
    )
    counts: dict[tuple[str, str], int] = defaultdict(int)
    for sent in _iter_sents(path):
        by_id = sent
        for tid, (_f, lemma, upos, _h, _dr) in by_id.items():
            if upos != "VERB" or not lemma:
                continue
            for _oid, (_of, olemma, oupos, ohead, odr) in by_id.items():
                if ohead != tid:
                    continue
                if odr == "aux" and oupos == "AUX":
                    al = olemma.casefold()
                    if al in _AUX_LEMMAS:
                        counts[(lemma.casefold(), al)] += 1
    rows = [(lem, aux, n) for (lem, aux), n in counts.items() if n >= min_count]
    con.executemany(
        "INSERT OR REPLACE INTO ud_verb_aux(lemma,aux,count) VALUES(?,?,?)",
        rows,
    )
    con.execute(
        "INSERT OR REPLACE INTO source_meta VALUES(?,?,?,?,?,?)",
        (
            "ud_isdt_aux",
            "CC BY-NC-SA 3.0+AUTHOR_MANDATE_INTERNAL",
            str(path),
            _sha(path),
            len(rows),
            "essere/avere da deprel aux su VERB (ISDT train)",
        ),
    )
    return len(rows)


def load_ud_noun_frame(
    con: sqlite3.Connection, path: Path, min_count: int = 3
) -> int:
    if not path.is_file():
        return 0
    con.executescript(
        """
        DROP TABLE IF EXISTS ud_noun_frame;
        CREATE TABLE ud_noun_frame(
          lemma TEXT NOT NULL,
          frame TEXT NOT NULL,
          count INTEGER NOT NULL,
          PRIMARY KEY(lemma, frame)
        );
        CREATE INDEX idx_ud_noun ON ud_noun_frame(lemma);
        """
    )
    counts: dict[tuple[str, str], int] = defaultdict(int)
    for sent in _iter_sents(path):
        for tid, (_f, lemma, upos, _h, _dr) in sent.items():
            if upos not in ("NOUN", "PROPN") or not lemma:
                continue
            slots: list[str] = []
            for _oid, (_of, _ol, _op, ohead, odr) in sent.items():
                if ohead == tid and odr in _NOUN_DEPS:
                    slots.append(odr)
            if not slots:
                continue
            c = Counter(slots)
            frame = "+".join(f"{k}:{c[k]}" for k in sorted(c))
            counts[(lemma.casefold(), frame)] += 1
    rows = [(lem, fr, n) for (lem, fr), n in counts.items() if n >= min_count]
    con.executemany(
        "INSERT OR REPLACE INTO ud_noun_frame(lemma,frame,count) VALUES(?,?,?)",
        rows,
    )
    con.execute(
        "INSERT OR REPLACE INTO source_meta VALUES(?,?,?,?,?,?)",
        (
            "ud_isdt_noun_mods",
            "CC BY-NC-SA 3.0+AUTHOR_MANDATE_INTERNAL",
            str(path),
            _sha(path),
            len(rows),
            "modifier slots nomi da ISDT (amod/nmod/det/acl…)",
        ),
    )
    return len(rows)


def build(path: Path | None = None) -> dict[str, Any]:
    from studio.services.lmp_load_flex_ud import DB

    ud = path or (
        Path(__file__).resolve().parents[2]
        / "Evergreen"
        / "LMP"
        / "acquired"
        / "ud"
        / "it_isdt-ud-train.conllu"
    )
    con = sqlite3.connect(str(DB))
    con.execute("PRAGMA journal_mode=WAL")
    try:
        stats = {
            "ud_aux": load_ud_aux(con, ud),
            "ud_noun_frame": load_ud_noun_frame(con, ud),
        }
        con.commit()
    finally:
        con.close()
    return {"ok": True, "stats": stats, "path": str(ud)}


if __name__ == "__main__":
    import json

    print(json.dumps(build(), indent=2))
