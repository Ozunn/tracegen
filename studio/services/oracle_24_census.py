"""Conta i candidati. Un seme non è una porta, e lo sconosciuto non è un via libera."""
from __future__ import annotations

import hashlib
import json
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

from studio.services.oracle_24_reference import reference_measure
from studio.services.oracle_24_render import PACKAGE
from studio.services.oracle_porte_context import analyze

LETTERS = "ABCDEFGHJKLMNPQRSTUVWXYZ"
_ROLE = {"square": "nominal", "triangle": "predicate", "circle": "nominal"}
_SEEDS = PACKAGE / "editoriale" / "seed_anchors.jsonl"
_BANK = PACKAGE / "reference" / "frammenti.jsonl"
_CACHE = Path(__file__).resolve().parents[2] / "Esperimenti" / "oracolo_24" / "census.json"


def _canon(text: str) -> str:
    folded = unicodedata.normalize("NFC", text).casefold().replace("’", "'")
    return " ".join(folded.split())


def _digest(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _rows(path: Path) -> list[dict[str, Any]]:
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            rows.append(json.loads(line))
    return rows


def _piece_state(text: str, expect: str | None) -> str:
    reading = analyze(text).get("function") or "unknown"
    if reading in {"unknown", "ambiguous", "broken"}:
        return "FORMAL_UNKNOWN"
    if expect and reading != expect:
        return "FORMAL_FAIL"
    if expect and reading == expect:
        return "FORMAL_PASS"
    return "FORMAL_UNKNOWN"


def census() -> dict[str, Any]:
    seeds = _rows(_SEEDS)
    bank = _rows(_BANK)
    seed_hash = seed_join = 0
    by_door: dict[str, list[dict[str, Any]]] = defaultdict(list)
    seed_texts: set[str] = set()
    for row in seeds:
        parts = [str(part) for part in row.get("fragments") or []]
        text = str(row.get("text") or "")
        if _digest(text) == row.get("sha256"):
            seed_hash += 1
        if _canon(" ".join(parts)) == _canon(text):
            seed_join += 1
        by_door[str(row.get("door") or "")].append(row)
        for part in parts:
            seed_texts.add(_canon(part))
    addresses: Counter[str] = Counter()
    role_state: Counter[tuple[str, str]] = Counter()
    hash_ok = 0
    for row in bank:
        text = str(row.get("text") or "")
        if _digest(text) == row.get("sha256"):
            hash_ok += 1
        key = _canon(text)
        addresses[key] += 1
        letter = str(row.get("family") or "")
        expect = _ROLE.get(str(row.get("symbol") or ""))
        role_state[(letter, _piece_state(text, expect))] += 1
    def _door(letter: str) -> dict[str, Any]:
        states = {name: role_state[(letter, name)] for name in (
            "FORMAL_PASS", "FORMAL_FAIL", "FORMAL_UNKNOWN",
        )}
        return {
            "letter": letter,
            "seeds": len(by_door.get(letter, [])),
            "pieces": sum(states.values()),
            "states": states,
            "semantic_rule": "UNKNOWN",
            "editorial": "REVIEW_PENDING",
            "ready": False,
        }

    sheet = reference_measure()
    doors = [_door(letter) for letter in LETTERS]
    legacy = [_door(letter) for letter in "IO"]
    distinct = len(addresses)
    report = {
        "ok": seed_hash == len(seeds) and seed_join == len(seeds) and len(seeds) == 72,
        "approved": False,
        "certified": False,
        "current": False,
        "unknown_is_pass": False,
        "anchors_only": True,
        "semantic_rule": "UNKNOWN",
        "seeds": len(seeds),
        "seed_hash_ok": seed_hash,
        "seed_join_ok": seed_join,
        "reservoir_addresses": len(bank),
        "reservoir_hash_ok": hash_ok,
        "reservoir_distinct": distinct,
        "reservoir_duplicate_occurrences": len(bank) - distinct,
        "seed_pieces_already_in_reservoir": sum(1 for text in seed_texts if addresses[text]),
        "ready_doors": 0,
        "reference_note": sheet["note"],
        "reference_adopted": sheet["adopted"],
        "doors": doors,
        "legacy_io": legacy,
        "note": (
            "72 semi, tre per porta: sono ancore, non un incrocio libero. "
            "5242 pezzi diversi su 6700 posti. "
            "La forma del simbolo non è il senso: il senso resta sconosciuto. "
            "Il serbatoio vecchio ha anche I e O; le porte ufficiali al loro posto sono Y e Z, ancora vuote. "
            "Non si inventano sinonimi per arrivare a cento."
        ),
    }
    _CACHE.parent.mkdir(parents=True, exist_ok=True)
    _CACHE.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return report
