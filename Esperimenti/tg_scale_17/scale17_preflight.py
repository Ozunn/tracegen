"""Un pezzo nuovo entra solo se regge con tutte le tessere gia' stampate."""
from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "Esperimenti" / "tg_scale_16"))

from scale16_measure import _good
from scale17_walk import KIND, canon
from studio.services.oracle_porte_verify import judge
from studio.services.scale_measures import _tokens

ROLES = {
    "D": ("circumstance", "predicate", "object"),
    "T": ("circumstance", "subject", "predicate"),
    "N": ("subject", "predicate", "object"),
    "P": ("subject", "predicate", "object"),
    "NP_V_A_INF": ("subject", "predicate", "object"),
    "NP_VP_ADJ": ("subject", "predication", "adjunct"),
    "CIRC_IMP_ADJ": ("circumstance", "command", "adjunct"),
}


def _slot(order: tuple[str, ...], role: str, text: str, banks: list[list[str]]) -> list[list[str]]:
    slots = []
    for index, name in enumerate(order):
        slots.append([text] if name == role else banks[index])
    return slots


def main() -> int:
    incoming = ROOT / "Esperimenti" / "tg_scale_17" / "_incoming"
    evidence = ROOT / "Esperimenti" / "tg_scale_17" / "evidence"
    families = json.loads((ROOT / "Esperimenti" / "tg_scale_16" / "job" / "families.json").read_text(encoding="utf-8"))
    baseline = json.loads((evidence / "BASELINE_24.json").read_text(encoding="utf-8"))
    sense_of = {row["door"]: next(iter(row["senses"])) for row in baseline["doors"]}
    book = {door["letter"]: [[text for text in bank if text] for bank in door["banks"]] for door in families}
    seen = {canon(text) for banks in book.values() for bank in banks for text in bank}
    eligible, excluded = [], []
    for door in json.loads((incoming / "INDEX.json").read_text(encoding="utf-8"))["doors"]:
        letter, kind = door["door"], KIND[door["door"]]
        order = ROLES[kind]
        data = json.loads((incoming / door["path"]).read_text(encoding="utf-8"))
        if list(data["role_order"]) != list(order):
            raise SystemExit(f"ruoli diversi {letter}")
        banks = book[letter]
        sense = sense_of[letter]
        for role in order:
            for item in data["banks"].get(role) or []:
                surface = canon(item["text"])
                if surface in seen:
                    excluded.append({"door": letter, "id": item["id"], "role": role, "cause": "duplicato"})
                    continue
                bad = None
                for combo in itertools.product(*_slot(order, role, item["text"], banks)):
                    row = judge(*combo, kind)
                    if not _good(row, sense, kind):
                        bad = {"formal": row["formal"], "sense": row.get("sense_id") or "", "reasons": row.get("formal_reasons") or []}
                        break
                if bad:
                    cause = "altro_senso" if bad["formal"] == "FORMAL_PASS" else (bad["reasons"][0] if bad["reasons"] else "struttura")
                    excluded.append({"door": letter, "id": item["id"], "role": role, "cause": cause, "sense": bad["sense"]})
                    continue
                seen.add(surface)
                eligible.append({"door": letter, "id": item["id"], "role": role, "text": item["text"], "words": len(_tokens(item["text"]))})
        print(letter, "ok", sum(1 for row in eligible if row["door"] == letter), flush=True)
    payload = {"eligible": eligible, "excluded": excluded, "eligible_n": len(eligible), "excluded_n": len(excluded), "eligible_words": sum(row["words"] for row in eligible)}
    (evidence / "P014_ELIGIBLE.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: payload[key] for key in ("eligible_n", "excluded_n", "eligible_words")}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
