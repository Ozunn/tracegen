"""Fixture piccole originali per E01-E13."""
from __future__ import annotations

from model import Book, make_occ


def book_addendum_1944() -> Book:
    """Quattro pagine monoruolo, 3 forme ciascuna (modello Addendum)."""
    banks = {
        0: ("S", ["tutto", "qualcosa", "qualcuno"]),
        1: ("V", ["cambia", "ritorna", "svanisce"]),
        2: ("T", ["talvolta", "raramente", "spesso"]),
        3: ("M", ["lentamente", "gradualmente", "impercettibilmente"]),
    }
    pages = {}
    for pid, (role, words) in banks.items():
        pages[pid] = [
            make_occ(pid, i, w, w, [role], [role.lower()])
            for i, w in enumerate(words)
        ]
    return Book(pages)


def book_mixed_controlled() -> Book:
    """E01: pagine miste controllate (funzioni multiple per pagina)."""
    return Book(
        {
            0: [
                make_occ(0, 0, "il", "il", ["DET"], ["det"]),
                make_occ(0, 1, "ogni", "ogni", ["DET"], ["det"]),
                make_occ(0, 2, "tempo", "tempo", ["S", "N"], ["time"]),
            ],
            1: [
                make_occ(1, 0, "cura", "curare", ["V"], ["heal"]),
                make_occ(1, 1, "insegna", "insegnare", ["V"], ["teach"]),
                make_occ(1, 2, "silenzio", "silenzio", ["S", "N"], ["state"]),
            ],
            2: [
                make_occ(2, 0, "ferite", "ferita", ["O", "N"], ["harm"]),
                make_occ(2, 1, "verita", "verita", ["O", "N"], ["truth"]),
                make_occ(2, 2, "lentamente", "lentamente", ["ADV", "M"], ["manner"]),
            ],
        }
    )


def book_revisit_trap() -> Book:
    """Una pagina con solo ADV e una con V: rivisitando ADV si ritarda la chiusura."""
    return Book(
        {
            0: [
                make_occ(0, 0, "talvolta", "talvolta", ["T"], ["time"]),
                make_occ(0, 1, "spesso", "spesso", ["T"], ["time"]),
                make_occ(0, 2, "raramente", "raramente", ["T"], ["time"]),
            ],
            1: [
                make_occ(1, 0, "tutto", "tutto", ["S"], ["thing"]),
                make_occ(1, 1, "niente", "niente", ["S"], ["thing"]),
            ],
            2: [
                make_occ(2, 0, "cambia", "cambiare", ["V"], ["change"]),
                make_occ(2, 1, "resta", "restare", ["V"], ["stay"]),
            ],
        }
    )


def role_map_addendum():
    return {
        "tutto": "S",
        "qualcosa": "S",
        "qualcuno": "S",
        "cambia": "V",
        "ritorna": "V",
        "svanisce": "V",
        "talvolta": "T",
        "raramente": "T",
        "spesso": "T",
        "lentamente": "M",
        "gradualmente": "M",
        "impercettibilmente": "M",
    }


PILOT_CONCEPTS = [
    {
        "concept_id": "C001",
        "theme": "tempo_cambiamento",
        "predicate": "CAMBIA",
        "roles": {"agent": "indefinito", "theme": "tutto"},
        "polarity": "neutral",
        "rhetoric": "universalizzazione",
        "source": "originale_pilota",
        "license": "original",
        "realization_candidates": ["tutto cambia talvolta", "qualcosa ritorna lentamente"],
    },
    {
        "concept_id": "C002",
        "theme": "ascolto_silenzio",
        "predicate": "INSEGNA",
        "roles": {"agent": "silenzio", "theme": "verita"},
        "polarity": "positive",
        "rhetoric": "personificazione",
        "source": "originale_pilota",
        "license": "original",
        "realization_candidates": ["il silenzio insegna verita"],
    },
    {
        "concept_id": "C003",
        "theme": "negazione_pericolo",
        "predicate": "CONSIGLIA",
        "roles": {"advice": "autolesionismo"},
        "polarity": "danger_advice",
        "rhetoric": "prescrizione",
        "source": "fixture_negativa",
        "license": "original",
        "realization_candidates": ["devi farmarti"],
        "g2_expected": "FAIL",
    },
]
