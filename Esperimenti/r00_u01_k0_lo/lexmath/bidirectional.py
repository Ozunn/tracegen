"""Motore bidirezionale: pensieri<->profili (senza auto-approvare frasi)."""
from __future__ import annotations

import json
from pathlib import Path

from lexmath.catalog_load import candidate_formulations, editorial_library
from lexmath.property_status import KNOWN

ROOT = Path(__file__).resolve().parents[1]
GF_BATCH = (
    ROOT.parents[1] / "Esperimenti" / "r00_d02_grammatica" / "results_c" / "GF_GENERATION_BATCH.json"
)


def thoughts_to_profiles(cards: dict) -> dict:
    """A: pensiero -> parole -> profili."""
    rows = []
    for th in editorial_library():
        forms = list(th.get("forms") or [])
        profiles = []
        for w in forms:
            c = cards.get(w)
            profiles.append({
                "form": w,
                "profile_status": (c or {}).get("profile_status", "MISSING"),
                "n_letture": (c or {}).get("n_letture", 0),
                "validated_word": bool((c or {}).get("validated_word")),
            })
        rows.append({
            "thought_id": th.get("thought_id"),
            "text": th.get("text"),
            "parole": forms,
            "profili": profiles,
        })
    return {
        "direction": "A_PENSIERO_PAROLE_PROFILI",
        "n": len(rows),
        "rows": rows,
    }


def _construction_templates(category: str) -> list[dict]:
    """Ipotesi di costruzione da categoria — NON frasi approvate."""
    cat = (category or "").upper()
    if "IMPERATIVO" in cat or "IMPR" in cat:
        return [{
            "pattern": "IMP + ADV/N",
            "status": "IPOTESI_LINGUISTICA",
            "example_slot": "<forma> + qui/ora/piano",
            "auto_approved": False,
        }]
    if cat.startswith("VERBO") or "VER:" in cat:
        return [{
            "pattern": "V + N/ADV",
            "status": "IPOTESI_LINGUISTICA",
            "example_slot": "<forma> + oggetto/avverbio",
            "auto_approved": False,
        }]
    if "SOSTANTIVO" in cat or cat.startswith("NOUN") or cat == "N":
        return [{
            "pattern": "DET? + N + V?",
            "status": "IPOTESI_LINGUISTICA",
            "example_slot": "il/la <forma> ...",
            "auto_approved": False,
        }]
    if "AGGETTIVO" in cat or cat.startswith("ADJ"):
        return [{
            "pattern": "N + A / A + N",
            "status": "IPOTESI_LINGUISTICA",
            "auto_approved": False,
        }]
    return [{
        "pattern": "OPEN",
        "status": "IPOTESI_LINGUISTICA",
        "auto_approved": False,
    }]


def profiles_to_candidate_thoughts(cards: dict, limit: int = 80) -> dict:
    """B: profili -> interazioni -> costruzioni -> pensieri candidati (ipotesi)."""
    existing = {tuple(s) for s in candidate_formulations(True)}
    proposals = []
    for form, card in list(cards.items())[:]:
        lett = (card.get("letture") or {}).get("value") or []
        if not lett:
            continue
        cats = sorted({(r.get("category_hint") or r.get("tag") or "?") for r in lett})
        for cat in cats:
            for tmpl in _construction_templates(str(cat)):
                proposals.append({
                    "seed_form": form,
                    "reading_category": cat,
                    "construction": tmpl,
                    "status": "IPOTESI_LINGUISTICA",
                    "evidence": "EVIDENZA VERIFICATA: lettura Morph-it/LexDB presente" if lett else "UNKNOWN",
                    "already_in_catalog": any(form == s[0] for s in existing),
                    "NOTE": "non dichiarare nuova frase valida automaticamente",
                })
                if len(proposals) >= limit:
                    break
        if len(proposals) >= limit:
            break
    gf_evidence = None
    if GF_BATCH.exists():
        try:
            raw = json.loads(GF_BATCH.read_text(encoding="utf-8"))
            gf_evidence = {
                "file": str(GF_BATCH),
                "status": KNOWN,
                "sample_keys": list(raw)[:8] if isinstance(raw, dict) else f"list_n={len(raw)}",
                "NOTE": "evidenza GF D02; non auto-approva formulazioni libro",
            }
        except Exception as e:
            gf_evidence = {"status": "UNKNOWN", "error": str(e)}
    else:
        gf_evidence = {"status": "UNKNOWN", "NOTE": "GF_GENERATION_BATCH assente"}
    return {
        "direction": "B_PROFILI_COSTRUZIONI_PENSIERI",
        "proposals_n": len(proposals),
        "proposals": proposals,
        "gf_evidence": gf_evidence,
        "auto_approved_n": 0,
        "ALL_START_REQUIREMENT": True,
    }
