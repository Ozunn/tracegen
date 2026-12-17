"""Misura i centri del lotto 015. Non pubblica da solo."""
from __future__ import annotations

import hashlib
import json
import sys
import zipfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "Esperimenti" / "tg_scale_17"))

from scale17_solve import _fit_cap, exact, greedy, repair
from scale17_walk import KIND, canon, walk, witnesses
from studio.services.oracle_porte_verify import judge
from studio.services.porte_contract import load_contracts
from studio.services.scale_measures import _tokens

SENSE = {
    "A": "rispettare_distanza", "C": "invitare_a_riconoscere", "D": "custodire_ricordo",
    "E": "custodire_ricordo", "F": "apprendere_dall_esperienza", "G": "favorire_legame",
    "H": "ponderare_scelta", "K": "dare_forma_idea", "M": "oltre_il_giudizio",
    "P": "custodire_confini", "Q": "ritrovare_ascolto",
}
ROLE = {"D": "predicate", "N": "predicate", "P": "predicate", "NP_V_A_INF": "predicate"}
EXPECTED = "cc0676991729d98d4ab0edba84a5f904f72d052d8229dfdaaccff25bff2d3b4e"


def _thoughts() -> set[str]:
    path = ROOT / "Evergreen" / "archive_must_review" / "ingresso_smistato" / "TRACEGEN_CORPUS_CUMULATIVO_P001_P006.zip"
    if not path.is_file():
        return set()
    found = set()
    with zipfile.ZipFile(path) as bundle:
        for name in bundle.namelist():
            if not (name.startswith("TRACEGEN_PACK_") and name.endswith(".json")):
                continue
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


def main() -> int:
    evidence = Path(__file__).resolve().parent / "evidence"
    evidence.mkdir(parents=True, exist_ok=True)
    families = json.loads((ROOT / "Esperimenti/tg_scale_17/job/families.json").read_text(encoding="utf-8"))
    version = load_contracts()["version"]
    digest, doors, _pages = walk(families, version)
    typed = sum(row["typed"] for row in doors)
    total = sum(row["total"] for row in doors)
    missed = witnesses(ROOT / "Esperimenti/tg_scale_06/TRACEGEN_D03_TESTIMONI_GPT.json")
    print("BASE", digest, typed, total, version, "witness", missed, flush=True)
    if digest != EXPECTED or typed != 255050 or missed:
        return 2
    known = set()
    by = {}
    for door in families:
        banks = door["banks"]
        by[door["letter"]] = banks
        for combo in __import__("itertools").product(*banks):
            known.add(canon(" ".join(combo)))
    thoughts = _thoughts()
    print("history", len(thoughts), "old", len(known), flush=True)
    eligible, excluded = [], []
    causes = Counter()
    incoming = Path(__file__).resolve().parent / "_incoming" / "CASSELLARI"
    for door, banks in by.items():
        if door not in SENSE:
            continue
        kind, sense = KIND[door], SENSE[door]
        pack = json.loads((incoming / f"{door}.json").read_text(encoding="utf-8"))
        rows = []
        for item in pack["banks"]["predicate"]:
            text = item["text"]
            bad = ""
            sample = ""
            for left in banks[0]:
                for right in banks[2]:
                    sentence = canon(" ".join((left, text, right)))
                    if sentence in known or sentence in thoughts:
                        bad, sample = "duplicato", sentence
                        break
                    hit = judge(left, text, right, kind)
                    if not _good(hit, sense, kind):
                        bad = "altro_senso" if hit.get("sense_id") and hit.get("sense_id") != sense else (hit.get("formal_reasons") or ["non_tipata"])[0]
                        sample = hit.get("sense_id") or hit.get("formal") or ""
                        break
                if bad:
                    break
            words = len(_tokens(text))
            record = {"id": item["id"], "door": door, "role": ROLE[kind], "text": text, "words": words, "cause": bad or "entra"}
            if bad:
                record["sample"] = sample
                excluded.append(record)
                causes[bad] += 1
            else:
                rows.append(record)
                causes["entra"] += 1
        cap = _fit_cap(banks[1], rows) if rows else 0
        gaps = {"predicate": max(0, 300 - len([tok for part in banks[1] for tok in _tokens(part)]))}
        chosen_g = greedy(rows, set(), set(), gaps, {"predicate": cap})
        chosen_r = repair(rows, list(chosen_g), set(), set(), gaps, {"predicate": cap})
        chosen_e, status = exact(rows, [], [], gaps, {"predicate": cap}) if rows else ([], "EMPTY")
        ids = [{name: [row["id"] for row in group] for name, group in (("greedy", chosen_g), ("repair", chosen_r), ("exact", chosen_e))}]
        print(door, "eligible", len(rows), "cap", cap, status, "same", ids[0]["greedy"] == ids[0]["repair"] == ids[0]["exact"], flush=True)
        eligible.extend(chosen_e)
    summary = {"baseline_fingerprint": digest, "typed": typed, "eligible": len(eligible), "excluded": len(excluded), "causes": dict(causes), "words": sum(row["words"] for row in eligible)}
    (evidence / "P015_ELIGIBLE.json").write_text(json.dumps(eligible, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (evidence / "P015_EXCLUSIONS.json").write_text(json.dumps(excluded, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (evidence / "SOLVER_NOTE.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
