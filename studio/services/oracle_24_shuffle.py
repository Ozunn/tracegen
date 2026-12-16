"""Mescola pensieri interi. Non permuta i numeri delle porte."""
from __future__ import annotations

import hashlib
import json
import random
from collections import defaultdict
from itertools import product
from pathlib import Path
from typing import Any

from studio.services.oracle_24_census import LETTERS, _SEEDS, _rows
from studio.services.oracle_24_mixbuild import official_mix
from studio.services.oracle_24_mixpub import publication

_STATE = Path(__file__).resolve().parents[2] / "Esperimenti" / "oracolo_24" / "mescolamento.json"
_RIGHTS_BLOCK = frozenset({"RIGHTS_UNKNOWN", "RIGHTS_BLOCK"})
_LOCK_BLOCK = frozenset({"LOCK", "BLOCCATO"})


def _thoughts() -> list[dict[str, Any]]:
    items = []
    for row in _rows(_SEEDS):
        parts = [str(part) for part in row.get("fragments") or []]
        items.append({
            "id": str(row.get("anchor_id") or ""),
            "text": str(row.get("text") or ""),
            "editorial": str(row.get("door") or ""),
            "fragments": parts,
            "sha256": str(row.get("sha256") or ""),
            "rights": str(row.get("rights_state") or row.get("rights") or "REVIEW_REQUIRED"),
            "lock": str(row.get("lock_state") or ""),
        })
    return items


def exchange_proof() -> dict[str, Any]:
    """Due porte 2×2×2. Si scambia un terzetto. Il totale non basta."""
    before = set(product(["a1", "a2"], ["b1", "b2"], ["c1", "c2"]))
    before |= set(product(["a3", "a4"], ["b3", "b4"], ["c3", "c4"]))
    after = set(product(["a2", "a3"], ["b2", "b3"], ["c2", "c3"]))
    after |= set(product(["a1", "a4"], ["b1", "b4"], ["c1", "c4"]))
    preserved = before & after
    introduced = after - before
    lost = before - after
    return {
        "initial": len(before),
        "final": len(after),
        "preserved": len(preserved),
        "introduced": len(introduced),
        "unreachable": len(lost),
        "same_total": len(before) == len(after),
        "heritage_kept": not introduced and not lost,
        "path_count_adopted": False,
        "measure": "tabella dei pensieri ammessi",
        "book_ready": False,
        "approved": False,
    }


def _identity(thoughts: list[dict[str, Any]]) -> dict[str, str]:
    return {item["id"]: item["editorial"] for item in thoughts}


def _move(thoughts: list[dict[str, Any]], intensity: int, seed: int) -> dict[str, str]:
    placement = _identity(thoughts)
    rng = random.Random(seed)
    order = [item["id"] for item in thoughts]
    rng.shuffle(order)
    doors = list(LETTERS)
    for thought_id in order[: max(0, intensity)]:
        origin = placement[thought_id]
        placement[thought_id] = rng.choice([door for door in doors if door != origin])
    return placement


def _release(thoughts: list[dict[str, Any]], placement: dict[str, str]) -> dict[str, int]:
    grouped: dict[str, list[tuple[str, str, str]]] = defaultdict(list)
    originals = set()
    for item in thoughts:
        triple = tuple(item["fragments"])
        originals.add(triple)
        grouped[placement.get(item["id"], item["editorial"])].append(triple)
    reachable: set[tuple[str, str, str]] = set()
    for triples in grouped.values():
        banks = [sorted({triple[index] for triple in triples}) for index in range(3)]
        reachable.update(product(*banks))
    return {
        "reachable": len(reachable),
        "preserved": len(originals & reachable),
        "introduced": len(reachable - originals),
        "unreachable": len(originals - reachable),
    }


def apply_allowed(thoughts: list[dict[str, Any]]) -> bool:
    """Diritti e lucchetto si rileggono al momento di applicare. Il pensiero non si toglie."""
    for item in thoughts:
        if item.get("rights") in _RIGHTS_BLOCK or item.get("lock") in _LOCK_BLOCK:
            return False
    return True


def _door_rows(thoughts: list[dict[str, Any]], placement: dict[str, str]) -> list[dict[str, Any]]:
    now: dict[str, list[dict[str, str]]] = defaultdict(list)
    started: dict[str, list[str]] = defaultdict(list)
    for item in thoughts:
        now[placement.get(item["id"], item["editorial"])].append(item)
        started[item["editorial"]].append(item["id"])
    rows = []
    for letter in LETTERS:
        present = now.get(letter, [])
        rows.append({
            "letter": letter,
            "origins": [item["editorial"] for item in present],
            "ids": [item["id"] for item in present],
            "before_ids": started.get(letter, []),
            "count": len(present),
            "state": "vuota" if not present else "diagnostica",
            "ready": False,
        })
    return rows


def _size_note(rows: list[dict[str, Any]]) -> str:
    short = [row["letter"] for row in rows if row["count"] < 3]
    wide = [row["letter"] for row in rows if row["count"] > 3]
    if not short and not wide:
        return "Ogni porta ha gli stessi pensieri di prima."
    return (
        "Porte con meno pensieri: " + (", ".join(short) if short else "nessuna")
        + ". Con più pensieri: " + (", ".join(wide) if wide else "nessuna") + "."
    )


def _fingerprint(thoughts: list[dict[str, Any]]) -> str:
    payload = [[item["id"], item["text"], item.get("rights", ""), item.get("lock", "")] for item in thoughts]
    raw = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:16]


def shuffle_report(action: str = "show", intensity: int = 0, seed: int = 1, path: Path | None = None) -> dict[str, Any]:
    store = path or _STATE
    thoughts = _thoughts()
    proof = exchange_proof()
    official = official_mix()
    fingerprint = _fingerprint(thoughts)
    state = json.loads(store.read_text(encoding="utf-8")) if store.is_file() else {
        "stack": [], "seed": 1, "intensity": 0, "placement": {},
    }
    stale = bool(state.get("fingerprint")) and state.get("fingerprint") != fingerprint
    placement = {} if stale else (state.get("placement") or _identity(thoughts))
    if not placement:
        placement = _identity(thoughts)
    stack = [] if stale else list(state.get("stack") or [])
    rights_blocked = action in {"mix", "official"} and apply_allowed(thoughts) is False
    if rights_blocked:
        state = {
            "stack": stack, "seed": state.get("seed", 1), "intensity": 0,
            "placement": placement,
        }
    elif action == "mix":
        stack.append(placement)
        placement = _move(thoughts, int(intensity), int(seed))
        state = {"stack": stack[-8:], "seed": int(seed), "intensity": int(intensity), "placement": placement}
    elif action == "official":
        stack.append(placement)
        placement = dict(official["placement"])
        state = {"stack": stack[-8:], "seed": int(seed), "intensity": 100, "placement": placement}
    elif action == "undo" and stack:
        placement = stack.pop()
        state = {"stack": stack, "seed": state.get("seed", 1), "intensity": 0, "placement": placement}
    elif action == "restore":
        placement = _identity(thoughts)
        state = {"stack": [], "seed": int(seed), "intensity": 0, "placement": placement}
    state["fingerprint"] = fingerprint
    state["placement"] = placement
    state["stack"] = stack[-8:]
    if action in {"mix", "official", "undo", "restore"} or stale or store.is_file() is False:
        store.parent.mkdir(parents=True, exist_ok=True)
        store.write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    elif not json.loads(store.read_text(encoding="utf-8")).get("fingerprint"):
        store.write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    release = _release(thoughts, placement)
    ordered = _release(thoughts, _identity(thoughts))
    moved = []
    for item in thoughts:
        physical = placement.get(item["id"], item["editorial"])
        if physical == item["editorial"]:
            continue
        parts = list((official.get("alternate_cuts") or {}).get("overrides", {}).get(item["id"], item["fragments"]))
        moved.append({
            "id": item["id"],
            "text": item["text"],
            "editorial": item["editorial"],
            "physical": physical,
            "fragments": parts,
            "coordinates": [
                {"role": index + 1, "door": physical, "text": part}
                for index, part in enumerate(parts)
            ],
            "compatibility": "SCONOSCIUTO",
            "approved": False,
        })
    completed = action == "official" and rights_blocked is False and stale is False
    pub = publication(action, completed)
    door_rows = _door_rows(thoughts, placement)
    return {
        "ok": len(thoughts) == 72,
        "thoughts": len(thoughts),
        "moved": len(moved),
        "samples": moved[:6],
        "intensity": int(state.get("intensity") or 0),
        "seed": int(state.get("seed") or 1),
        "can_undo": bool(state.get("stack")),
        "release_accepted": False,
        "before": ordered,
        "after": release,
        "distinct_texts": len({item["text"] for item in thoughts}),
        "release": release,
        "proof": proof,
        "official_note": official["note"],
        "official_samples": official["samples"],
        "doors": door_rows,
        "size_note": _size_note(door_rows),
        "balance": official["balance"],
        "stale": stale,
        "rights_blocked": rights_blocked,
        "thoughts_removed": 0,
        "pdf_replaced": pub["pdf_replaced"],
        "pdf_note": pub["note"],
        "stamp_note": (
            "Il testo o i diritti di un pensiero sono cambiati. La proposta precedente non vale."
            if stale else
            "Un pensiero ha i diritti bloccati. La proposta non si applica. Il pensiero resta."
            if rights_blocked else
            "Proposta legata al testo e ai diritti attuali. Se cambiano, si annulla."
        ),
        "official_movement_two": official["two_movement_percent"],
        "book_ready": False,
        "approved": False,
        "note": (
            f"Prova piccola: {proof['initial']} restano {proof['final']}. "
            f"Originali ancora raggiungibili: {proof['preserved']}. "
            f"Nuovi: {proof['introduced']}. Persi: {proof['unreachable']}. "
            "Il totale non conserva il patrimonio. "
            f"Pensieri spostati: {len(moved)}. Testi distinti: {len({item['text'] for item in thoughts})}. "
            f"Se si aprissero i pezzi, frasi nuove prima {ordered['introduced']}, dopo {release['introduced']}. "
            "Non si aprono."
        ),
    }
