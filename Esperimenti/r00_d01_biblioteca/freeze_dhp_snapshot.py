"""Congela Dhammapada EN (CC0) in SOURCE_LIBRARY per riproducibilita senza cache Bilara."""
from __future__ import annotations

import json
from pathlib import Path

from adapters.bilara_extract import load_dhp_dir

ROOT = Path(__file__).resolve().parent
SRC = ROOT / ".cache" / "candidates" / "bilara_dhp_en_sujato"
OUT = ROOT / "Biblioteca" / "SOURCE_LIBRARY" / "snapshots" / "dhp_en_sujato_units.jsonl"


def main() -> None:
    if not SRC.exists():
        raise SystemExit("bilara_cache_missing")
    units = load_dhp_dir(SRC)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", encoding="utf-8") as f:
        for u in units:
            f.write(json.dumps(u, ensure_ascii=False) + "\n")
    print(json.dumps({"n": len(units), "path": str(OUT)}))


if __name__ == "__main__":
    main()
