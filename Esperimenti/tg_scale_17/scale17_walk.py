"""Impronta delle 24 porte gia' stampate. Non promuove nulla."""
from __future__ import annotations

import hashlib
import itertools
import json
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from studio.services.oracle_porte_verify import judge
from studio.services.page_fit import choice_fit, text_fit
from studio.services.porte_contract import load_contracts
from studio.services.porte_traits import property_result
from studio.services.scale_measures import _tokens

KIND = {
    "A": "D", "B": "T", "C": "NP_V_A_INF", "D": "N", "E": "N", "F": "NP_V_A_INF", "G": "N",
    "H": "D", "J": "T", "K": "N", "L": "T", "M": "P", "N": "T", "P": "D", "Q": "NP_V_A_INF",
    "R": "T", "S": "NP_VP_ADJ", "T": "T", "U": "NP_VP_ADJ", "V": "CIRC_IMP_ADJ",
    "W": "CIRC_IMP_ADJ", "X": "T", "Y": "NP_VP_ADJ", "Z": "T",
}


def canon(text: str) -> str:
    """Superficie confrontabile: NFC, apostrofo unico, spazi chiusi, senza punteggiatura finale."""
    value = unicodedata.normalize("NFC", str(text)).replace("\u2019", "'").replace("\u2018", "'").replace("`", "'")
    return " ".join(value.split()).casefold().rstrip(" .,;:!?")


def walk(families: list, version: str) -> tuple[str, list[dict], list[dict]]:
    lines = []
    doors = []
    pages = []
    for door in families:
        letter = door["letter"]
        kind = KIND[letter]
        banks = [[text for text in bank if text] for bank in door.get("banks") or []]
        senses: dict[str, int] = {}
        typed = total = 0
        if len(banks) == 3 and all(banks):
            for combo in itertools.product(*banks):
                row = judge(*combo, kind)
                bit = row["formal"] == "FORMAL_PASS" and row["semantic"] == "SEMANTIC_TYPED_PASS"
                typed += int(bit)
                total += 1
                sense = row.get("sense_id") or ""
                senses[sense] = senses.get(sense, 0) + 1
                surfaces = [canon(part) for part in combo]
                lines.append("\t".join([
                    letter, kind, "UNKNOWN", "UNKNOWN", "UNKNOWN", *surfaces,
                    canon(" ".join(combo)), sense, row["formal"], row["semantic"], version,
                ]))
        for role, bank in enumerate(banks):
            words = [token for part in bank for token in _tokens(part)]
            fit = text_fit(bank) if bank else {"ok": False, "reason": "vuota"}
            pages.append({
                "door": letter, "role": role, "fragments": len(bank), "words": len(words),
                "forms": len(set(words)), "gap_to_300": 300 - len(words),
                "text_fit": bool(fit.get("ok")), "fit_reason": fit.get("reason", ""),
                "choice_fit": bool(choice_fit(len(bank)).get("ok")),
            })
        doors.append({"door": letter, "structure": kind, "sizes": [len(bank) for bank in banks], "typed": typed, "total": total, "senses": senses})
        print(letter, typed, total, flush=True)
    digest = hashlib.sha256("\n".join(lines).encode("utf-8")).hexdigest()
    return digest, doors, pages


def witnesses(path: Path) -> list[str]:
    rows = json.loads(path.read_text(encoding="utf-8"))["witnesses"]
    return [row["id"] for row in rows if property_result(judge(row["parts"][0], row["parts"][1], row["parts"][2], row["structure"]), row) != row["expected"]]


def main() -> int:
    root = Path(__file__).resolve().parents[2]
    incoming = root / "Esperimenti" / "tg_scale_17" / "_incoming"
    evidence = root / "Esperimenti" / "tg_scale_17" / "evidence"
    evidence.mkdir(parents=True, exist_ok=True)
    families_path = root / "Esperimenti" / "tg_scale_16" / "job" / "families.json"
    families = json.loads(families_path.read_text(encoding="utf-8"))
    version = load_contracts()["version"]
    bad = member_hashes(incoming)
    digest, doors, pages = walk(families, version)
    words = [row["words"] for row in pages]
    ordered = sorted(words)
    report = {
        "schema": "tracegen_tg_scale_17_baseline_v1",
        "contract": version,
        "families_sha256": hashlib.sha256(families_path.read_bytes()).hexdigest(),
        "paths": sum(row["total"] for row in doors),
        "typed": sum(row["typed"] for row in doors),
        "fingerprint_sha256": digest,
        "member_mismatches": bad,
        "witnesses_missed": witnesses(root / "Esperimenti" / "tg_scale_06" / "TRACEGEN_D03_TESTIMONI_GPT.json"),
        "doors": doors,
        "words_min": ordered[0], "words_median": (ordered[35] + ordered[36]) / 2,
        "words_mean": round(sum(words) / 72, 2), "words_max": ordered[-1],
        "words_printed": sum(words),
    }
    (evidence / "BASELINE_24.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (evidence / "PAGE_DENSITY.json").write_text(json.dumps(pages, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: report[key] for key in ("paths", "typed", "fingerprint_sha256", "words_printed", "words_min", "words_mean", "words_max", "member_mismatches", "witnesses_missed")}, ensure_ascii=False))
    return 0 if report["typed"] == report["paths"] == 161677 and not bad and not report["witnesses_missed"] else 1


def member_hashes(root: Path) -> list[str]:
    manifest = json.loads((root / "MANIFEST.json").read_text(encoding="utf-8"))
    bad = []
    for item in manifest["files"]:
        found = hashlib.sha256((root / item["path"]).read_bytes()).hexdigest()
        if found != item["sha256"]:
            bad.append(item["path"])
    return bad


if __name__ == "__main__":
    raise SystemExit(main())
