"""Rimisura il libro 22 prima della copia di revisione. Non pubblica e non sposta il puntatore."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "Esperimenti" / "tg_scale_17"))

from scale17_walk import walk, witnesses
from studio.services.porte_contract import load_contracts

EXPECTED = "4a76a0a83be9784cdb07f6d22ab48dc0144abb256f693f9b434ed9c3f24ea5a9"


def main() -> int:
    families = json.loads((ROOT / "Esperimenti/tg_scale_22/job/families.json").read_text(encoding="utf-8"))
    version = load_contracts()["version"]
    digest, doors, _pages = walk(families, version)
    typed = sum(row["typed"] for row in doors)
    total = sum(row["total"] for row in doors)
    by = {row["door"]: row for row in doors}
    missed = witnesses(ROOT / "Esperimenti/tg_scale_06/TRACEGEN_D03_TESTIMONI_GPT.json")
    frozen = by["T"]["total"] == 24960 and by["Z"]["total"] == 19600
    print(digest, typed, total, version, missed, "TZ", frozen, flush=True)
    if digest != EXPECTED or typed != 3190407 or total != 3190407 or version != "tg-scale-16-1" or missed or not frozen:
        return 2
    if any(len(row["senses"]) != 1 for row in doors):
        return 3
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
