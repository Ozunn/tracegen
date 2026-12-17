"""Rimisura il libro 21 prima di aggiungere. Non pubblica."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "Esperimenti" / "tg_scale_17"))

from scale17_walk import walk, witnesses
from studio.services.porte_contract import load_contracts

EXPECTED = "e808ef18ec21269b9ede74b6767223682dd7cc393f9f8bead6be120c32cba8d1"


def main() -> int:
    families = json.loads((ROOT / "Esperimenti/tg_scale_21/job/families.json").read_text(encoding="utf-8"))
    version = load_contracts()["version"]
    digest, doors, _pages = walk(families, version)
    typed = sum(row["typed"] for row in doors)
    total = sum(row["total"] for row in doors)
    by = {row["door"]: row for row in doors}
    missed = witnesses(ROOT / "Esperimenti/tg_scale_06/TRACEGEN_D03_TESTIMONI_GPT.json")
    frozen = by["T"]["total"] == 24960 and by["Z"]["total"] == 19600
    print(digest, typed, total, version, missed, "TZ", frozen, flush=True)
    if digest != EXPECTED or typed != 809909 or total != 809909 or version != "tg-scale-16-1" or missed or not frozen:
        return 2
    if any(len(row["senses"]) != 1 for row in doors):
        return 3
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
