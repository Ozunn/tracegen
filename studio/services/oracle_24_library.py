"""Mette i 72 semi in un elenco della Libreria. Non li dichiara validi."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from studio.services.oracle_24_census import _SEEDS, _canon, _rows
from studio.services.oracle_24_wave import judge_door_b
from studio.services.oracle_porte_context import analyze
from studio.services.oracle_porte_tpas import verb_card, word_types, ready as cards_ready

_BROAD_TYPES = {"Anything", "Entity", "Abstract Entity"}

_OUT = Path(__file__).resolve().parents[2] / "Esperimenti" / "oracolo_24" / "semi_libreria.jsonl"


def seed_cards(seeds: list[dict[str, Any]]) -> dict[str, Any]:
    """La scheda dice se il verbo è schedato. Non dice che la frase è vera."""
    present = 0
    absent = 0
    not_verb = 0
    missing: list[str] = []
    by_door: dict[str, str] = {}
    for row in seeds:
        parts = list(row.get("fragments") or [])
        middle = parts[1] if len(parts) == 3 else ""
        found = analyze(middle)
        if found.get("function") != "predicate":
            not_verb += 1
            continue
        card = verb_card(str(found.get("head") or ""))
        if card["found"]:
            present += 1
        else:
            absent += 1
            missing.append(middle)
            by_door[str(row.get("door") or "")] = middle
    return {
        "cards_ready": cards_ready(),
        "card_present": present,
        "card_absent": absent,
        "middle_not_predicate": not_verb,
        "semantic_pass": 0,
        "card_is_pass": False,
        "verbs_without_card": missing,
        "verbs_without_card_by_door": by_door,
    }


def argument_fit(seeds: list[dict[str, Any]]) -> dict[str, Any]:
    """Un tipo generico non verifica il complemento. Il nome in comune nemmeno."""
    shared = 0
    uncovered = 0
    untyped = 0
    examples: list[str] = []
    for row in seeds:
        parts = list(row.get("fragments") or [])
        if len(parts) != 3:
            continue
        pred = analyze(parts[1])
        if pred.get("function") != "predicate":
            continue
        card = verb_card(str(pred.get("head") or ""))
        if not card["found"]:
            continue
        obj = analyze(parts[2])
        head = str(obj.get("head") or "") if obj.get("function") == "nominal" else ""
        types = word_types(head) if head else None
        if not types:
            untyped += 1
            continue
        specific = set(types) - _BROAD_TYPES
        hit: set[str] = set()
        for pattern in card["patterns"]:
            for slot in pattern.get("slots") or []:
                hit |= (set(slot.get("types") or []) - _BROAD_TYPES) & specific
        if hit:
            shared += 1
            if len(examples) < 3:
                examples.append(str(row.get("text") or ""))
        else:
            uncovered += 1
    return {
        "type_name_shared": shared,
        "type_not_covering": uncovered,
        "object_untyped": untyped,
        "type_examples": examples,
        "semantic_pass": 0,
        "anything_is_pass": False,
        "approved": False,
    }


def stage_seeds() -> dict[str, Any]:
    seeds = _rows(_SEEDS)
    records = []
    reflections = 0
    advice = 0
    broken = 0
    for row in seeds:
        parts = list(row.get("fragments") or [])
        text = str(row.get("text") or "")
        joined = _canon(" ".join(parts)) == _canon(text) and len(parts) == 3
        if not joined:
            broken += 1
        intent = str(row.get("intent") or "")
        if intent == "RIFLESSIONE":
            reflections += 1
        elif intent == "CONSIGLIO":
            advice += 1
        records.append({
            "id": row.get("anchor_id"),
            "door": row.get("door"),
            "text": text,
            "parts": parts,
            "intent": intent,
            "record_kind": "SEED_WHOLE",
            "parent_ids": [],
            "source_sentence": None,
            "compatibility_scope": "ANCHOR_ONLY",
            "provenance": row.get("provenance"),
            "rights_state": row.get("rights_state") or "REVIEW_REQUIRED",
            "review_state": "CANDIDATO",
            "eligibility": "STAGING",
            "approved": False,
            "book_ready": False,
            "note": "Il testo è il seme intero. Non è ricavato da un'altra frase. Non è valido per il libro.",
        })
    _OUT.parent.mkdir(parents=True, exist_ok=True)
    _OUT.write_text(
        "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in records),
        encoding="utf-8",
    )
    return {
        "ok": len(records) == 72 and broken == 0 and reflections + advice == 72,
        "path": str(_OUT),
        "records": len(records),
        "broken_joins": broken,
        "reflections": reflections,
        "advice": advice,
        "approved": False,
        "book_ready": False,
        "into_project": False,
        "sample": records[0]["text"] if records else "",
        "wave_b_note": judge_door_b()["note"],
        **seed_cards(seeds),
        **argument_fit(seeds),
    }
