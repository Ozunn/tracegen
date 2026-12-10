"""Generazione controllata Level A: variazioni sistematiche di feature."""
from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from verifier.g1_engine import verify

DETS_SG = [("il", "Masc"), ("la", "Fem"), ("ogni", "Fem"), ("ogni", "Masc")]
DETS_PL = [("i", "Masc"), ("le", "Fem")]
NOUNS = {
    ("Masc", "Sg"): ["tempo", "silenzio", "dubbio", "mondo", "sogno"],
    ("Fem", "Sg"): ["memoria", "ferita", "strada", "distanza", "parola", "forma"],
    ("Masc", "Pl"): ["tempi", "sogni", "ricordi", "dubbi"],
    ("Fem", "Pl"): ["ferite", "strade", "parole", "memorie"],
}
V2 = {
    ("Sg", "3"): ["cura", "custodisce", "apre"],
    ("Pl", "3"): ["curano", "custodiscono", "aprono"],
}
V1 = {
    ("Sg", "3"): ["cambia", "nasce"],
    ("Pl", "3"): ["cambiano", "nascono"],
}
OBJS = {
    ("Masc", "Sg"): ["il tempo", "il silenzio", "ogni dubbio"],
    ("Fem", "Sg"): ["la ferita", "ogni ferita", "la memoria"],
    ("Masc", "Pl"): ["i ricordi", "i sogni"],
    ("Fem", "Pl"): ["le ferite", "le strade"],
}


def main() -> int:
    out_dir = ROOT / "results_b"
    out_dir.mkdir(exist_ok=True)
    generated = []
    # transitive
    for (det, g), nkey in [((d, g), (g, "Sg")) for d, g in DETS_SG] + [
        ((d, g), (g, "Pl")) for d, g in DETS_PL
    ]:
        num = nkey[1]
        for noun in NOUNS.get(nkey, []):
            for verb in V2[(num, "3")]:
                for ok, ov in OBJS.items():
                    for obj in ov:
                        sent = f"{det} {noun} {verb} {obj}"
                        generated.append({"text": sent, "kind": "V2", "num": num, "gen": g})
    # intransitive
    for (det, g), nkey in [((d, g), (g, "Sg")) for d, g in DETS_SG] + [
        ((d, g), (g, "Pl")) for d, g in DETS_PL
    ]:
        num = nkey[1]
        for noun in NOUNS.get(nkey, []):
            for verb in V1[(num, "3")]:
                sent = f"{det} {noun} {verb}"
                generated.append({"text": sent, "kind": "V1", "num": num, "gen": g})

    # dedupe
    seen = set()
    uniq = []
    for g in generated:
        t = g["text"]
        if t not in seen:
            seen.add(t)
            uniq.append(g)

    rows = []
    for g in uniq:
        r = verify(g["text"])
        rows.append({**g, "g1": r["status"], "trees": (r.get("proof") or {}).get("n_analyses")})

    stats = {
        "n_generated": len(rows),
        "pass": sum(1 for r in rows if r["g1"] == "PASS"),
        "fail": sum(1 for r in rows if r["g1"] == "FAIL"),
        "ood": sum(1 for r in rows if r["g1"] == "OUT_OF_DOMAIN"),
        "unknown": sum(1 for r in rows if r["g1"] == "UNKNOWN"),
        "note": "Frasi generate da template feature; NON gold letterario",
    }
    path = out_dir / "GENERATION_BATCH.jsonl"
    with path.open("w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    (out_dir / "GENERATION_STATS.json").write_text(json.dumps(stats, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(stats, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
