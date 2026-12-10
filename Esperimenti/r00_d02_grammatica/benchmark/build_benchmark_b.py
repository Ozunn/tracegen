"""Benchmark D02-B: HISTORICAL_REGRESSION + set separati hash-congelati."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT.parent / "results_b"

HISTORICAL_REGRESSION = [
    {"id": "HR01", "text": "il ogni tempo cura", "label": "FAIL", "set": "HISTORICAL_REGRESSION"},
    {"id": "HR02", "text": "I sogni apre nuove strade.", "label": "FAIL", "set": "HISTORICAL_REGRESSION"},
    {"id": "HR03", "text": "Il memoria custodisce ricordi.", "label": "FAIL", "set": "HISTORICAL_REGRESSION"},
    {"id": "HR04", "text": "Il tempo cura le ferite.", "label": "PASS", "set": "HISTORICAL_REGRESSION"},
    {"id": "HR05", "text": "La memoria curiamo ricordi", "label": "FAIL", "set": "HISTORICAL_REGRESSION"},
    {"id": "HR06", "text": "Le strade nasce", "label": "FAIL", "set": "HISTORICAL_REGRESSION"},
    {"id": "HR07", "text": "Il silenzio cura cura ferite", "label": "FAIL", "set": "HISTORICAL_REGRESSION"},
    {"id": "HR08", "text": "Il tempo cura xyz", "label": "OUT_OF_DOMAIN", "set": "HISTORICAL_REGRESSION"},
    {"id": "HR09", "text": "Il tempo cura le ferite le", "label": "FAIL", "set": "HISTORICAL_REGRESSION"},
    {"id": "HR10", "text": "Il tempo cura le ferite e", "label": "FAIL", "set": "HISTORICAL_REGRESSION"},
    {"id": "HR11", "text": "Il tempo cambia cambia", "label": "FAIL", "set": "HISTORICAL_REGRESSION"},
    {"id": "HR12", "text": "Il tempo cura ogni ferita", "label": "PASS", "set": "HISTORICAL_REGRESSION"},
]

DEVELOPMENT = [
    {"id": "D01", "text": "Il silenzio cambia", "label": "PASS", "set": "DEVELOPMENT"},
    {"id": "D02", "text": "ogni distanza nasce", "label": "PASS", "set": "DEVELOPMENT"},
    {"id": "D03", "text": "la un", "label": "FAIL", "set": "DEVELOPMENT"},
    {"id": "D04", "text": "Il tempo cura", "label": "FAIL", "set": "DEVELOPMENT"},
]

VALIDATION = [
    {"id": "V01", "text": "Le memorie custodiscono ricordi", "label": "PASS", "set": "VALIDATION"},
    {"id": "V02", "text": "I sogni aprono nuove strade", "label": "PASS", "set": "VALIDATION"},
    {"id": "V03", "text": "Il dubbio cura le ferite", "label": "PASS", "set": "VALIDATION"},
    {"id": "V04", "text": "Le parole nasce", "label": "FAIL", "set": "VALIDATION"},
]

# lessico non usato nello sviluppo delle regole (stessi paradigmi, lemmi diversi nel dominio)
LEXICAL_HOLDOUT = [
    {"id": "L01", "text": "Il mondo apre le strade", "label": "PASS", "set": "LEXICAL_HOLDOUT"},
    {"id": "L02", "text": "La forma custodisce ricordi", "label": "PASS", "set": "LEXICAL_HOLDOUT"},
    {"id": "L03", "text": "I dubbi cambiano", "label": "PASS", "set": "LEXICAL_HOLDOUT"},
    {"id": "L04", "text": "Il mondo aprono le strade", "label": "FAIL", "set": "LEXICAL_HOLDOUT"},
]

STRUCTURAL_HOLDOUT = [
    {"id": "S01", "text": "nuove strade aprono i sogni", "label": "PASS", "set": "STRUCTURAL_HOLDOUT"},
    {"id": "S02", "text": "Il tempo cura le ferite le strade", "label": "FAIL", "set": "STRUCTURAL_HOLDOUT"},
]

EXTERNAL_GOLD = [
    {"id": "E01", "text": "Il tempo cambia", "label": "PASS", "set": "EXTERNAL_GOLD", "source": "author_fixture"},
    {"id": "E02", "text": "La quiete nasce", "label": "PASS", "set": "EXTERNAL_GOLD", "source": "author_fixture"},
]

GPT_SUPERVISOR_HOLDOUT = [
    {
        "id": "GSH00",
        "text": None,
        "label": None,
        "set": "GPT_SUPERVISOR_HOLDOUT",
        "note": "Riservato al supervisore dopo freeze sorgenti; agente non anticipa risultati",
    }
]


def freeze(rows: list[dict]) -> str:
    blob = json.dumps(rows, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()


def main() -> int:
    all_rows = (
        HISTORICAL_REGRESSION
        + DEVELOPMENT
        + VALIDATION
        + LEXICAL_HOLDOUT
        + STRUCTURAL_HOLDOUT
        + EXTERNAL_GOLD
        + GPT_SUPERVISOR_HOLDOUT
    )
    OUT.mkdir(exist_ok=True)
    path = ROOT / "benchmark_b.jsonl"
    with path.open("w", encoding="utf-8") as f:
        for r in all_rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    sets = {}
    for name, block in [
        ("HISTORICAL_REGRESSION", HISTORICAL_REGRESSION),
        ("DEVELOPMENT", DEVELOPMENT),
        ("VALIDATION", VALIDATION),
        ("LEXICAL_HOLDOUT", LEXICAL_HOLDOUT),
        ("STRUCTURAL_HOLDOUT", STRUCTURAL_HOLDOUT),
        ("EXTERNAL_GOLD", EXTERNAL_GOLD),
        ("GPT_SUPERVISOR_HOLDOUT", GPT_SUPERVISOR_HOLDOUT),
    ]:
        sets[name] = {"n": len(block), "sha256": freeze(block)}
    meta = {
        "sets": sets,
        "independence_limits": (
            "LEXICAL/STRUCTURAL_HOLDOUT creati nello stesso ciclo dell'agente: "
            "non sono held-out ciechi verso l'autore del codice. "
            "GPT_SUPERVISOR_HOLDOUT e' l'unico insieme davvero post-freeze."
        ),
        "previous_held_out_reclassified": "HISTORICAL_REGRESSION",
    }
    (OUT / "BENCHMARK_B_META.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(meta, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
