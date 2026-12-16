"""Ricerca inversa candidati: ipotesi linguistiche, non frasi auto-valide."""
from __future__ import annotations

from collections import defaultdict

from lexmath.math_profiles import profiles_for_catalog


def propose_candidates(sentences: list[tuple[str, ...]], morph_index: dict | None = None) -> dict:
    """
    Seleziona candidati utili a chiudere all-start.
    Distingue IPOTESI LINGUISTICA vs EVIDENZA VERIFICATA.
    Non dichiara nuove formulazioni valide.
    """
    prof = profiles_for_catalog(sentences)
    cannot = [w for w in prof["forms"] if not prof["cards"][w]["is_valid_start"]]
    starts = set(prof["starts"])
    # famiglie: parole non-inizio che appaiono spesso come uniche continuazioni
    bottlenecks = []
    for w in cannot:
        card = prof["cards"][w]
        if card["required_dependencies"]:
            bottlenecks.append({
                "parola": w,
                "perche_selezionata": "unica continuazione di almeno un contesto (bottleneck)",
                "proprieta": {
                    "is_valid_start": False,
                    "required_dependencies_n": len(card["required_dependencies"]),
                    "predecessors_n": len(card["predecessors"]),
                },
                "costruzioni_permessi": "IPOTESI LINGUISTICA: una formulazione naturale che INIZIA con questa forma",
                "concetti": "non assegnati automaticamente",
                "incompatibilita_risolve": "rende la forma utilizzabile sotto all-start",
                "nuovi_vincoli": "serve evidenza editoriale documentata; non inventare frase",
                "status": "IPOTESI_LINGUISTICA",
                "evidenza_verificata": "EVIDENZA VERIFICATA: forma presente nel catalogo ma assente dagli inizi",
            })
    # multifunzione / categorie: solo se morph_index disponibile
    by_cat = defaultdict(list)
    if morph_index:
        for w in list(starts)[:80]:
            readings = morph_index.get(w) or []
            cats = sorted({(r.get("category") or r.get("pos") or "?") for r in readings})
            for c in cats:
                by_cat[c].append(w)
    return {
        "bottleneck_non_starts": bottlenecks[:40],
        "starts_by_category_sample": {k: v[:12] for k, v in sorted(by_cat.items())},
        "NOTE": (
            "qualita editoriale > combinatoria; "
            "non eliminare categorie; non riempire pagine con parole inutili"
        ),
        "ALL_START_REQUIREMENT": True,
    }
