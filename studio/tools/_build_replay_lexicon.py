"""Crea lessico Morph minimo per replay autosufficiente (no DB completo)."""
from __future__ import annotations

import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "studio" / "data" / "replay" / "morphit_min.sqlite"

FORMS = [
    ("persona", "persona", "NOUN"),
    ("donne", "donna", "NOUN"),
    ("sapienti", "sapiente", "ADJ"),
    ("ascolta", "ascoltare", "VER:ind+pres+3+s"),
    ("oracolo", "oracolo", "NOUN"),
    ("resta", "restare", "VER:ind+pres+3+s"),
    ("offline", "offline", "ADV"),
]


def main() -> int:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    if OUT.is_file():
        OUT.unlink()
    con = sqlite3.connect(str(OUT))
    con.execute("CREATE TABLE morph (form TEXT, lemma TEXT, tag TEXT)")
    con.executemany("INSERT INTO morph(form, lemma, tag) VALUES (?,?,?)", FORMS)
    con.commit()
    con.close()
    print(OUT)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
