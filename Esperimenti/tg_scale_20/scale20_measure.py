"""Misura il lotto 017 contro il libro gia' stampato. Non pubblica."""
from __future__ import annotations

import itertools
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
from studio.services.scale_measures import _tokens

HERE = Path(__file__).resolve().parent
INCOMING = HERE / "_incoming"


def _thoughts() -> set[str]:
    path = ROOT / "Evergreen/archive_must_review/ingresso_smistato/TRACEGEN_CORPUS_CUMULATIVO_P001_P006.zip"
    found = set()
    with zipfile.ZipFile(path) as bundle:
        for name in bundle.namelist():
            if name.startswith("TRACEGEN_PACK_") and name.endswith(".json"):
                for row in json.loads(bundle.read(name))["candidates"]:
                    found.add(canon(row.get("text") or ""))
    return found


def _good(row, sense, kind) -> bool:
    editorial = row.get("editorial") or []
    agree = kind not in {"T", "NP_VP_ADJ"} or row.get("agreement") == "PASS"
    return (
        row["formal"] == "FORMAL_PASS" and row["semantic"] == "SEMANTIC_TYPED_PASS"
        and row.get("sense_id") == sense and row.get("printable") is False and agree
        and "EDITORIAL_REVIEW" in editorial and "EDITORIAL_CLEAR" not in editorial
    )


def _cause(hit, sense) -> str:
    if hit.get("sense_id") and hit.get("sense_id") != sense:
        return "altro_senso"
    reasons = hit.get("formal_reasons") or []
    if reasons:
        return reasons[0]
    if hit.get("unknown_reasons"):
        return "sconosciuto"
    return "non_tipata"


def _near(rows: list[dict]) -> list[dict]:
    found = []
    groups: dict[tuple, list] = {}
    for row in rows:
        groups.setdefault((row["door"], row["role"]), []).append(row)
    for key, items in groups.items():
        for left, right in itertools.combinations(items, 2):
            a, b = canon(left["text"]).split(), canon(right["text"]).split()
            diff = set(a) ^ set(b)
            if a and b and len(diff) <= 2 and len(set(a) & set(b)) >= max(1, min(len(a), len(b)) - 1):
                found.append({"door": key[0], "role": key[1], "left": left["id"], "right": right["id"], "a": left["text"], "b": right["text"]})
    return found


def main() -> int:
    evidence = HERE / "evidence"
    evidence.mkdir(parents=True, exist_ok=True)
    families = json.loads((ROOT / "Esperimenti/tg_scale_19/job/families.json").read_text(encoding="utf-8"))
    banks_of = {door["letter"]: [[text for text in bank if text] for bank in door["banks"]] for door in families}
    surfaces = {canon(text) for door in families for bank in door["banks"] for text in bank}
    known = {canon(" ".join(combo)) for banks in banks_of.values() for combo in itertools.product(*banks)}
    thoughts = _thoughts()
    print("history", len(thoughts), "old", len(known), flush=True)
    eligible, excluded = [], []
    causes = Counter()
    index = json.loads((INCOMING / "INDEX.json").read_text(encoding="utf-8"))
    for item in index["doors"]:
        door = item["door"]
        kind = KIND[door]
        order = ROLES[kind]
        banks = banks_of[door]
        sense = judge(banks[0][0], banks[1][0], banks[2][0], kind).get("sense_id")
        pack = json.loads((INCOMING / "CASSELLARI" / f"{door}.json").read_text(encoding="utf-8"))
        if pack.get("sense_id") != sense:
            print("senso", door, pack.get("sense_id"), sense)
            return 2
        for role_index, role in enumerate(order):
            for piece in pack["banks"].get(role) or []:
                text = piece["text"]
                record = {"id": piece["id"], "door": door, "role": role, "text": text, "words": len(_tokens(text)), "hint": piece.get("gate_hint") or ""}
                if canon(text) in surfaces:
                    record["cause"] = "duplicato"
                    excluded.append(record)
                    causes["duplicato"] += 1
                    continue
                others = [banks[i] for i in range(3) if i != role_index]
                problem = sample = ""
                for combo in itertools.product(*others):
                    parts = ["", "", ""]
                    parts[role_index] = text
                    cursor = 0
                    for index_role in range(3):
                        if index_role == role_index:
                            continue
                        parts[index_role] = combo[cursor]
                        cursor += 1
                    sentence = canon(" ".join(parts))
                    if sentence in known or sentence in thoughts:
                        problem, sample = "duplicato_frase", sentence[:80]
                        break
                    hit = judge(*parts, kind)
                    if not _good(hit, sense, kind):
                        problem, sample = _cause(hit, sense), hit.get("sense_id") or hit.get("formal") or ""
                        break
                if problem:
                    record["cause"] = problem
                    record["sample"] = sample
                    excluded.append(record)
                    causes[problem] += 1
                else:
                    record["cause"] = "entra"
                    eligible.append(record)
                    causes["entra"] += 1
        print(door, "tenuti", sum(1 for row in eligible if row["door"] == door), flush=True)
    near = _near(eligible)
    summary = {"eligible": len(eligible), "excluded": len(excluded), "causes": dict(causes), "near_pairs": len(near), "words": sum(row["words"] for row in eligible)}
    (evidence / "P017_ELIGIBLE.json").write_text(json.dumps(eligible, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (evidence / "P017_EXCLUSIONS.json").write_text(json.dumps(excluded, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (evidence / "NEAR.json").write_text(json.dumps(near, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
