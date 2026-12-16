"""Mutatori sistematici da feature/alberi (non solo coppie manuali)."""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ["TRACEGEN_PROFILE"] = "REVIEW_FIXTURE"
os.environ["TRACEGEN_MORPHIT_PATH"] = str(ROOT / "fixtures" / "morph_it_mini.txt")

import portable.morph_bridge as mb

mb._INDEX = None
from verifier.g1_engine_c import verify

BASES = [
    {"text": "Il tempo cura le ferite", "num": "Sg", "gen": "Masc"},
    {"text": "La memoria custodisce ricordi", "num": "Sg", "gen": "Fem"},
    {"text": "I sogni aprono strade", "num": "Pl", "gen": "Masc"},
    {"text": "Il silenzio cambia", "num": "Sg", "gen": "Masc"},
]


def mutate(base: dict) -> list[dict]:
    t = base["text"]
    out = []
    # articolo scorretto sistematico
    if t.startswith("Il "):
        out.append({"base": t, "mutated": "Lo " + t[3:], "mutation": "ART_LO_FOR_IL", "expected": "REJECTED_IN_DOMAIN", "class": "VIOLATION"})
        out.append({"base": t, "mutated": "I " + t[3:], "mutation": "ART_NUM", "expected": "REJECTED_IN_DOMAIN", "class": "VIOLATION"})
    if t.startswith("La "):
        out.append({"base": t, "mutated": "Il " + t[3:], "mutation": "ART_GENDER", "expected": "REJECTED_IN_DOMAIN", "class": "VIOLATION"})
    if t.startswith("I "):
        out.append({"base": t, "mutated": "Gli " + t[2:], "mutation": "ART_GLI_FOR_I", "expected": "REJECTED_IN_DOMAIN", "class": "VIOLATION"})
    # persona
    if " cura " in t:
        out.append({"base": t, "mutated": t.replace(" cura ", " curiamo "), "mutation": "VERB_PERSON", "expected": "REJECTED_IN_DOMAIN", "class": "VIOLATION"})
    if " custodisce " in t:
        out.append({"base": t, "mutated": t.replace(" custodisce ", " custodiscono "), "mutation": "VERB_NUM_ONLY", "expected": "REJECTED_IN_DOMAIN", "class": "VIOLATION"})
    # drop object
    if "cura le ferite" in t:
        out.append({"base": t, "mutated": "Il tempo cura", "mutation": "DROP_OBJ", "expected": "REJECTED_IN_DOMAIN", "class": "VIOLATION"})
        out.append({"base": t, "mutated": t + " e", "mutation": "TRAILING_CONJ", "expected": "REJECTED_IN_DOMAIN", "class": "VIOLATION"})
        out.append({"base": t, "mutated": "Il tempo cura @ le ferite", "mutation": "SYMBOL", "expected": "REJECTED_IN_DOMAIN", "class": "VIOLATION"})
        out.append({"base": t, "mutated": "Il tempo cura xyz", "mutation": "OOV", "expected": "OUT_OF_DOMAIN", "class": "OUT_OF_DOMAIN"})
    # metamorphic coherent
    if t == "Il tempo cura le ferite":
        out.append({"base": t, "mutated": "I tempi curano le ferite", "mutation": "META_PL", "expected": "VERIFIED_IN_DOMAIN", "class": "VALID_TRANSFORM"})
        out.append({"base": t, "mutated": "Il tempo cambia", "mutation": "META_VALENCY_INTR", "expected": "VERIFIED_IN_DOMAIN", "class": "VALID_TRANSFORM"})
        out.append({"base": t, "mutated": "Il tempo cambia le strade", "mutation": "META_VALENCY_TR", "expected": "VERIFIED_IN_DOMAIN", "class": "VALID_TRANSFORM"})
    if t == "Il silenzio cambia":
        out.append({"base": t, "mutated": "Non tutto cambia", "mutation": "META_NEG", "expected": "VERIFIED_IN_DOMAIN", "class": "VALID_TRANSFORM"})
    return out


def main() -> int:
    cases = []
    for b in BASES:
        cases.extend(mutate(b))
    rows = []
    for c in cases:
        got = verify(c["mutated"])["status"]
        rows.append({**c, "got": got, "ok": got == c["expected"]})
    report = {
        "n": len(rows),
        "ok": sum(1 for r in rows if r["ok"]),
        "by_class": {},
        "rows": rows,
        "label_source": "precondizioni strutturali versionate",
    }
    for r in rows:
        report["by_class"].setdefault(r["class"], {"n": 0, "ok": 0})
        report["by_class"][r["class"]]["n"] += 1
        report["by_class"][r["class"]]["ok"] += int(r["ok"])
    out = ROOT / "results_c"
    out.mkdir(exist_ok=True)
    (out / "SYSTEMATIC_MUTATIONS.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"n": report["n"], "ok": report["ok"], "by_class": report["by_class"]}, indent=2))
    return 0 if report["ok"] == report["n"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
