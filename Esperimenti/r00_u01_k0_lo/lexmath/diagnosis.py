"""Motore di diagnosi: risposte automatiche in linguaggio semplice."""
from __future__ import annotations

from lexmath.all_start_core import all_start_core
from lexmath.capacity import capacity_bounds, contexts_violating
from lexmath.math_profiles import profiles_for_catalog


def diagnose(sentences: list[tuple[str, ...]], P: int = 100, d: int = 60, r: int = 25, K: int = 1) -> dict:
    prof = profiles_for_catalog(sentences)
    core, hist = all_start_core(sentences)
    caps = capacity_bounds(P, d, r, K)
    viol = contexts_violating(prof["cont_sets"], caps["alternatives_per_open_context_min"])
    cards = prof["cards"]
    cannot_start = [w for w in prof["forms"] if not cards[w]["is_valid_start"]]
    few_starts = sorted(
        [c for c in cards.values() if c["is_valid_start"] and c["start_concepts"] <= 1],
        key=lambda x: x["start_concepts"],
    )[:30]
    few_exits = [
        {"prefix": s, "n": len(s)} for s in prof["cont_sets"] if len(s) <= 2
    ][:40]
    must_every_page = prof["singletons"]
    # densita minima esatta = hitting set size; qui riportiamo singleton lower + greedy note
    # calcolo esatto lasciato a exact_cover; diagnosi espone lower/upper
    M_lower = len(must_every_page)
    families_needed = []
    for w in cannot_start[:40]:
        families_needed.append({
            "blocked_word": w,
            "suggestion": (
                "IPOTESI LINGUISTICA: formulazione naturale che INIZIA con questa parola, "
                "oppure continuazione alternativa al prefisso che la rende unica"
            ),
            "evidence": "EVIDENZA VERIFICATA: parola usata ma assente dagli inizi del catalogo",
            "status": "IPOTESI_LINGUISTICA",
        })
    return {
        "parole_stampate_target": P * d,
        "parole_differenti_D": prof["D"],
        "formulazioni": prof["L"],
        "quali_parole_non_possono_iniziare": cannot_start,
        "quali_iniziano_troppi_pochi_pensieri": [
            {"parola": c["form"], "pensieri_iniziali": c["start_concepts"]} for c in few_starts
        ],
        "prefissi_con_poche_uscite": few_exits,
        "parole_su_tutte_le_pagine_se_singleton": must_every_page,
        "densita_minima": {
            "lower_bound_singleton": M_lower,
            "NOTE": "M_EXACT via CP-SAT hitting set; vedi exact_cover",
        },
        "preflight_all_start_core": {
            "formulazioni_superstiti": len(core),
            "history": hist,
            "nucleo_vuoto": len(core) == 0,
        },
        "capacita": caps,
        "contesti_che_violano_alternative": viol[:50],
        "famiglie_da_sviluppare": families_needed[:30],
        "candidati_ipotesi": [
            {
                "status": "IPOTESI_LINGUISTICA",
                "note": "non dichiarare nuova frase valida automaticamente",
                "target": "verbi/infinitivi/sostantivi multifunzione utilizzabili come inizi",
            }
        ],
        "ALL_START_REQUIREMENT": True,
        "P3C_WINDOW_NOT_ADOPTED": True,
    }
