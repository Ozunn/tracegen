"""Benchmark G1: DEVELOPMENT / VALIDATION / HELD_OUT (held-out congelato prima)."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT.parent / "results"

# Held-out congelato: non usare in sviluppo regole ad-hoc su queste stringhe
HELD_OUT = [
    {"id": "H01", "text": "La quiete non richiede che il mondo smetta di muoversi.", "label": "PASS", "set": "HELD_OUT"},
    {"id": "H02", "text": "Talvolta cio che difendiamo e proprio cio che ci imprigiona.", "label": "PASS", "set": "HELD_OUT"},
    {"id": "H03", "text": "Anche il silenzio cambia quando impariamo ad ascoltarlo.", "label": "PASS", "set": "HELD_OUT"},
    {"id": "H04", "text": "Se ascoltiamo il silenzio, possiamo riconoscere le nostre domande.", "label": "PASS", "set": "HELD_OUT"},
    {"id": "H05", "text": "il ogni tempo cura", "label": "FAIL", "set": "HELD_OUT"},
    {"id": "H06", "text": "Il memoria custodisce ricordi.", "label": "FAIL", "set": "HELD_OUT"},
    {"id": "H07", "text": "I sogni apre nuove strade.", "label": "FAIL", "set": "HELD_OUT"},
    {"id": "H08", "text": "il tempo cura insegna", "label": "FAIL", "set": "HELD_OUT"},
    {"id": "H09", "text": "La pace nasce within the heart.", "label": "OUT_OF_DOMAIN", "set": "HELD_OUT"},
    {"id": "H10", "text": "La pace nasce dentro di noi. שלום עולם", "label": "OUT_OF_DOMAIN", "set": "HELD_OUT"},
]

DEV = [
    {"id": "D01", "text": "Il tempo cura le ferite.", "label": "PASS", "set": "DEVELOPMENT"},
    {"id": "D02", "text": "La memoria custodisce ricordi.", "label": "PASS", "set": "DEVELOPMENT"},
    {"id": "D03", "text": "I sogni aprono nuove strade.", "label": "PASS", "set": "DEVELOPMENT"},
    {"id": "D04", "text": "il tempo silenzio", "label": "FAIL", "set": "DEVELOPMENT"},
    {"id": "D05", "text": "la un", "label": "FAIL", "set": "DEVELOPMENT"},
    {"id": "D06", "text": "il tempo curiamo ferite", "label": "FAIL", "set": "DEVELOPMENT"},
    {"id": "D07", "text": "i sogni cura ferite", "label": "FAIL", "set": "DEVELOPMENT"},
    {"id": "D08", "text": "nell'acqua del presente", "label": "UNKNOWN", "set": "DEVELOPMENT", "note": "NP articolata; senza clausola finita"},
    {"id": "D09", "text": "ascoltarci nel silenzio", "label": "UNKNOWN", "set": "DEVELOPMENT", "note": "infinito+clitico; dominio G1 incompleto"},
    {"id": "D10", "text": "Non tutto cio che perdiamo ci appartiene.", "label": "PASS", "set": "DEVELOPMENT"},
]

VAL = [
    {"id": "V01", "text": "ogni distanza nasce", "label": "PASS", "set": "VALIDATION"},
    {"id": "V02", "text": "il silenzio cambia", "label": "PASS", "set": "VALIDATION"},
    {"id": "V03", "text": "il ogni silenzio insegna", "label": "FAIL", "set": "VALIDATION"},
    {"id": "V04", "text": "il ogni ferite cura", "label": "FAIL", "set": "VALIDATION"},
    {"id": "V05", "text": "il tempo cura ogni", "label": "FAIL", "set": "VALIDATION"},
    {"id": "V06", "text": "La calma es una forma de fuerza.", "label": "OUT_OF_DOMAIN", "set": "VALIDATION"},
    {"id": "V07", "text": "Je suis là.", "label": "OUT_OF_DOMAIN", "set": "VALIDATION"},
    {"id": "V08", "text": "La pace nasce dentro di noi. Ελληνικά", "label": "OUT_OF_DOMAIN", "set": "VALIDATION"},
    {"id": "V09", "text": "Quando cambia il nostro sguardo, cambia anche cio che vediamo.", "label": "PASS", "set": "VALIDATION"},
    {"id": "V10", "text": "Possiamo attraversare una paura senza smettere di averne.", "label": "PASS", "set": "VALIDATION"},
]

# mutazioni minime (sintetiche, documentate)
MINIMAL_PAIRS = [
    {"good": "I sogni aprono nuove strade.", "bad": "I sogni apre nuove strade.", "mutation": "VERB_NUMBER"},
    {"good": "La memoria custodisce ricordi.", "bad": "Il memoria custodisce ricordi.", "mutation": "DET_GENDER"},
    {"good": "Il tempo cura le ferite.", "bad": "Il tempo curiamo le ferite.", "mutation": "VERB_PERSON"},
]


def main() -> int:
    # normalize accents in held-out/dev that were ASCII-compromised
    fixes = {
        "Talvolta cio che difendiamo e proprio cio che ci imprigiona.": "Talvolta ciò che difendiamo è proprio ciò che ci imprigiona.",
        "Non tutto cio che perdiamo ci appartiene.": "Non tutto ciò che perdiamo ci appartiene.",
        "Quando cambia il nostro sguardo, cambia anche cio che vediamo.": "Quando cambia il nostro sguardo, cambia anche ciò che vediamo.",
    }
    all_rows = []
    for block in (DEV, VAL, HELD_OUT):
        for r in block:
            r = dict(r)
            r["text"] = fixes.get(r["text"], r["text"])
            all_rows.append(r)
    OUT.mkdir(exist_ok=True)
    path = ROOT / "benchmark_full.jsonl"
    with path.open("w", encoding="utf-8") as f:
        for r in all_rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    (ROOT / "held_out.jsonl").write_text(
        "\n".join(json.dumps(r, ensure_ascii=False) for r in all_rows if r["set"] == "HELD_OUT") + "\n",
        encoding="utf-8",
    )
    (ROOT / "minimal_pairs.json").write_text(json.dumps(MINIMAL_PAIRS, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    meta = {
        "n_total": len(all_rows),
        "n_held_out": sum(1 for r in all_rows if r["set"] == "HELD_OUT"),
        "n_dev": sum(1 for r in all_rows if r["set"] == "DEVELOPMENT"),
        "n_val": sum(1 for r in all_rows if r["set"] == "VALIDATION"),
        "note": "Held-out congelato; etichette motivate indipendentemente dal motore GF",
    }
    (OUT / "BENCHMARK_META.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(meta, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
