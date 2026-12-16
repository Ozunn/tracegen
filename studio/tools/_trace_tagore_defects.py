"""Traccia difetti Tagore alla sorgente jsonl."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CUR = ROOT / "studio" / "data" / "sources" / "curated" / "tagore_uccelli_migranti.jsonl"
LIB = (
    ROOT
    / "Esperimenti"
    / "r00_d01_biblioteca"
    / "Biblioteca"
    / "ITALIAN_LIBRARY"
    / "ITALIAN_LIBRARY.jsonl"
)
NEEDLES = ("scure", "ri spose", "1' albero", "1' amante", "stra scico")


def main() -> None:
    print("=== curated ===")
    for i, ln in enumerate(CUR.read_text(encoding="utf-8").splitlines()):
        o = json.loads(ln)
        t = o.get("text") or ""
        if any(n in t for n in NEEDLES):
            print(i, repr(t))
    print("=== ITALIAN_LIBRARY Tagore ===")
    for ln in LIB.read_text(encoding="utf-8").splitlines():
        o = json.loads(ln)
        if o.get("author") != "Rabindranath Tagore":
            continue
        t = o.get("text_it") or ""
        if any(n in t for n in NEEDLES):
            print(repr(t[:220]))


if __name__ == "__main__":
    main()
