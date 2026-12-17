"""Rimisura il libro 19 dopo la reggenza di consentire. Non pubblica."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "Esperimenti" / "tg_scale_17"))

from scale17_walk import walk, witnesses
from studio.services.porte_contract import load_contracts

EXPECTED = "abe45fd90e2bbb3d349360dbe3514f9fa948ea3a2501e4981ff6fa933687a020"


def main() -> int:
    families = json.loads((ROOT / "Esperimenti/tg_scale_19/job/families.json").read_text(encoding="utf-8"))
    version = load_contracts()["version"]
    digest, doors, _pages = walk(families, version)
    typed = sum(row["typed"] for row in doors)
    total = sum(row["total"] for row in doors)
    senses = {row["door"]: list(row["senses"]) for row in doors}
    missed = witnesses(ROOT / "Esperimenti/tg_scale_06/TRACEGEN_D03_TESTIMONI_GPT.json")
    print(digest, typed, total, version, missed, flush=True)
    if digest != EXPECTED or typed != 546223 or total != 546223 or version != "tg-scale-16-1" or missed:
        return 2
    if any(len(items) != 1 for items in senses.values()):
        print(senses)
        return 3
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
