"""Chiede al supervisore i pezzi che mancano. Non riempie i buchi da solo."""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Any

from studio.services.oracle_24_census import LETTERS, _rows, census
from studio.services.oracle_24_frames import relation_swaps
from studio.services.oracle_24_library import seed_cards
from studio.services.oracle_24_render import PACKAGE

_CONTRACTS = PACKAGE / "editoriale" / "24_CONTRATTI_E_SEMI.md"
_OUT = Path(__file__).resolve().parents[2] / "Esperimenti" / "oracolo_24" / "deficit.jsonl"
_WAVE = 12


def _contracts() -> dict[str, dict[str, Any]]:
    found: dict[str, dict[str, Any]] = {}
    for block in _CONTRACTS.read_text(encoding="utf-8").split("\n## "):
        match = re.match(r"([A-Z]) — (.+)", block)
        if not match:
            continue
        lines = block.splitlines()
        clause = lines[1] if len(lines) > 1 else ""
        roles = [part.strip() for part in clause.split("|")]
        if roles:
            roles[0] = roles[0].split(";")[-1].strip()
        roles = (roles + ["ruolo da precisare"] * 3)[:3]
        seeds = [line[2:].strip() for line in lines if line.startswith("- ")]
        found[match.group(1)] = {"title": match.group(2).strip(), "roles": roles, "seeds": seeds}
    return found


def write_deficit() -> dict[str, Any]:
    measured = census()
    swaps = relation_swaps()
    gaps = seed_cards(_rows(PACKAGE / "editoriale" / "seed_anchors.jsonl"))
    missing_verb = gaps["verbs_without_card_by_door"]
    doors = {door["letter"]: door for door in measured["doors"]}
    snapshot = hashlib.sha256(
        json.dumps(
            {
                "distinct": measured.get("reservoir_distinct"),
                "relation_swap_pairs": swaps["relation_swap_pairs"],
            },
            sort_keys=True,
        ).encode("utf-8")
    ).hexdigest()
    rows = []
    for letter in LETTERS:
        contract = _contracts().get(letter, {})
        door = doors[letter]
        for index, role in enumerate(contract.get("roles") or ["ruolo da precisare"] * 3):
            rows.append({
                "porta": letter,
                "contract_id": f"{letter}-PROPOSED_1",
                "contract_version": "PROPOSED_1",
                "ruolo": role,
                "role_index": index,
                "requested_quota": _WAVE,
                "quota_meaning": "idee diverse in questa ondata, non un riempimento fino a 100",
                "current_admitted": 0,
                "reservoir_pieces": door["pieces"],
                "formal_states": door["states"],
                "word_range": "1-5",
                "semantic_frame": "UNKNOWN",
                "obligatory_args": "da fissare sul contratto, non dedotti dal simbolo",
                "boundaries": contract.get("title") or "",
                "concepts_already_covered": contract.get("seeds") or [],
                "saturated_lemmas": ["a volte", "anche", "soprattutto"],
                "forbidden_nuclei": "non ripetere i testi già presenti nel serbatoio",
                "positive_examples": contract.get("seeds") or [],
                "negative_examples": ["una variante dello stesso nucleo con un avverbio in più"],
                "negative_reason": "il senso è sconosciuto e le ripetizioni esatte sono già misurate",
                "word_deficit": "non si abbassa l'obiettivo di densità per riempire la pagina",
                "form_deficit": "servono concetti nuovi, non sinonimi",
                "snapshot_hash": snapshot,
                "alternative_readings": [
                    "Tenere i tre semi come ancore e chiedere pezzi nuovi per questo ruolo.",
                    "Non usare il serbatoio vecchio come lista intercambiabile.",
                ],
                "semantic_rule": "UNKNOWN",
                "unknown_is_pass": False,
                "approved": False,
            })
            if letter == "A" and index == 1:
                rows[-1]["negative_examples"] = swaps["samples"]
                rows[-1]["negative_reason"] = (
                    f"{swaps['relation_swap_pairs']} coppie tengono lo stesso soggetto "
                    "e la stessa vita e cambiano solo il verbo."
                )
                rows[-1]["forbidden_nuclei"] = (
                    "non inviare un verbo che possa sostituire "
                    + ", ".join(swaps["relations"])
                    + " nella stessa frase"
                )
                rows[-1]["form_deficit"] = "serve un rapporto che cambi il pensiero, non il verbo"
                rows[-1]["semantic_rule"] = "A-FRAME-1"
                rows[-1]["measured_relation_swap_pairs"] = swaps["relation_swap_pairs"]
                rows[-1]["current_admitted"] = 0
            if letter in missing_verb and index == 1:
                rows[-1]["verb_without_card"] = missing_verb[letter]
                rows[-1]["property_needed"] = "scheda di struttura del verbo, senza inventare il senso"
                rows[-1]["form_deficit"] = (
                    "manca la scheda di «" + missing_verb[letter] + "»; il senso resta sconosciuto"
                )
                rows[-1]["card_is_pass"] = False
                rows[-1]["current_admitted"] = 0
    _OUT.parent.mkdir(parents=True, exist_ok=True)
    _OUT.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows), encoding="utf-8")
    return {
        "ok": len(rows) == 72,
        "path": str(_OUT),
        "rows": len(rows),
        "wave": _WAVE,
        "admitted": 0,
        "approved": False,
        "semantic_rule": "UNKNOWN",
    }
