"""Legge il risultato gia misurato. Non carica Stanza e non decide il libro."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REPORT = ROOT / "Esperimenti" / "stanza_probe" / "confronto.json"


def report() -> dict:
    if not REPORT.is_file():
        return {
            "ok": False,
            "reason": "manca_prova",
            "note": "La prova sulla frase intera non e' sul disco.",
            "patched": False,
            "approved": False,
        }
    data = json.loads(REPORT.read_text(encoding="utf-8"))
    prima = int(data["prima"]["errori_totali"])
    dopo = int(data["dopo"]["errori_totali"])
    patched = bool(data.get("patched"))
    return {
        "ok": True,
        "prima": prima,
        "dopo": dopo,
        "patched": patched,
        "approved": False,
        "note": (
            f"Prova sulla frase intera, fuori dal programma: "
            f"errori {prima} prima e {dopo} dopo. "
            "Non e' stata adottata. Non e' il libro."
        ),
    }
