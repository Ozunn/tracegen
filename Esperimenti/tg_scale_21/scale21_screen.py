"""Schermo di un solo incrocio sui tagli che dichiarano gia' una struttura. Non pubblica."""
from __future__ import annotations

import json
import sys
import zipfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "Esperimenti" / "tg_scale_17"))

from scale17_solve import ROLES
from scale17_walk import KIND, canon
from studio.services.oracle_porte_verify import judge

FROZEN = {"T", "Z"}
HINT = {"N": "N", "T": "T", "D": "D", "NP_V_A_INF": "NP_V_A_INF"}


def main() -> int:
    families = json.loads((ROOT / "Esperimenti/tg_scale_20/job/families.json").read_text(encoding="utf-8"))
    banks = {door["letter"]: door["banks"] for door in families}
    doors = {}
    for letter, kind in KIND.items():
        if letter in FROZEN or kind not in HINT.values():
            continue
        doors.setdefault(kind, []).append(letter)
    sense = {letter: judge(banks[letter][0][0], banks[letter][1][0], banks[letter][2][0], KIND[letter]).get("sense_id") for letter in KIND if letter not in FROZEN}
    surfaces = {canon(text) for door in families for bank in door["banks"] for text in bank}
    hits = Counter()
    seen = skipped = already = 0
    path = ROOT / "Evergreen/archive_must_review/ingresso_smistato/TRACEGEN_CORPUS_CUMULATIVO_P001_P006.zip"
    with zipfile.ZipFile(path) as bundle:
        for name in bundle.namelist():
            if not (name.startswith("TRACEGEN_PACK_") and name.endswith(".json")):
                continue
            for row in json.loads(bundle.read(name))["candidates"]:
                kind = HINT.get(str(row.get("structure_hint") or ""))
                parts = row.get("parts") or []
                if not kind or not isinstance(parts, list) or len(parts) != 3:
                    skipped += 1
                    continue
                seen += 1
                matched = []
                for piece in parts:
                    if canon(piece) in surfaces:
                        already += 1
                        continue
                    for letter in doors[kind]:
                        order = ROLES[kind]
                        for index in range(3):
                            trial = [banks[letter][0][0], banks[letter][1][0], banks[letter][2][0]]
                            trial[index] = piece
                            hit = judge(*trial, kind)
                            if hit.get("formal") == "FORMAL_PASS" and hit.get("semantic") == "SEMANTIC_TYPED_PASS" and hit.get("sense_id") == sense[letter]:
                                matched.append(letter + ":" + order[index])
                if len(matched) == 1:
                    hits["una_porta"] += 1
                elif matched:
                    hits["piu_porte"] += 1
                else:
                    hits["nessuna"] += 1
    out = {"screened": seen, "not_screened": skipped, "one_door": hits["una_porta"], "many_doors": hits["piu_porte"], "none": hits["nessuna"], "piece_already_printed": already}
    print(json.dumps(out, ensure_ascii=False))
    (Path(__file__).resolve().parent / "evidence" / "STORICO_SCHERMO.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
