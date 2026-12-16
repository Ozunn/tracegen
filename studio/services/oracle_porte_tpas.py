"""Schede T-PAS gia acquisite. Non scarica nulla.

Licenza del sito: CC BY-NC 4.0. Uso di ricerca, niente promozione commerciale.
Il file locale e quello autorizzato dall'autore il 2026-12-12.
Se il verbo non c'e nella scheda, il risultato e assente: non e un via libera.
Il tipo Anything e troppo largo per dire che il senso e verificato.
"""
from __future__ import annotations

import json
import re
import zipfile
from functools import lru_cache
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
ZIP = ROOT / "Evergreen" / "LMP" / "acquired" / "tpas" / "tpas_secure.zip"
LICENSE = "CC BY-NC 4.0, ricerca, file gia autorizzato 2026-12-12"
_COMPLEMENTS = {"object", "prep_compl", "clausals", "predic_compl"}
_DIGIT = re.compile(r"\d+$")


def clear_cache() -> None:
    _bundle.cache_clear()


def _base(name: str) -> str:
    return _DIGIT.sub("", str(name or "")).strip()


def _walk(node: dict[str, Any], ancestors: list[str], words: dict[str, set[str]]) -> None:
    name = _base(str(node.get("_st") or ""))
    chain = ancestors + ([name] if name else [])
    for example in node.get("_ex") or []:
        key = str(example).casefold().strip()
        if key:
            words.setdefault(key, set()).update(chain)
    for child in node.get("_sub") or []:
        if isinstance(child, dict):
            _walk(child, chain, words)


def _patterns(row: dict[str, Any]) -> list[dict[str, Any]]:
    found = []
    for label in row.get("labels") or []:
        data = label.get("data") or {}
        slots = []
        subject_types = []
        for slot in data.get("slots") or []:
            kind = str(slot.get("slot") or "")
            if kind == "subject":
                subject_types.extend(_base(item).strip() for item in (slot.get("semtype") or []) if _base(item).strip())
                continue
            if kind not in _COMPLEMENTS:
                continue
            preps = []
            for raw in slot.get("prep") or []:
                for part in str(raw).casefold().split("|"):
                    if part.strip():
                        preps.append(part.strip())
            types = [_base(t) for t in (slot.get("semtype") or []) if _base(t)]
            slots.append({
                "slot": kind,
                "preps": preps,
                "types": types,
                "optional": bool(slot.get("optional")),
            })
        found.append({
            "slots": slots,
            "text": str(data.get("pattern_string") or ""),
            "subject_types": subject_types,
        })
    return found


@lru_cache(maxsize=1)
def _bundle() -> dict[str, Any]:
    empty: dict[str, Any] = {"verbs": {}, "words": {}, "ready": False}
    if not ZIP.is_file():
        return empty
    with zipfile.ZipFile(ZIP) as archive:
        database = json.loads(archive.read("datbase.json"))
        tree = json.loads(archive.read("semantic_types.json"))
    verbs = {}
    for row in database.get("data") or []:
        lemma = str(row.get("query") or "").casefold()
        if lemma:
            verbs[lemma] = _patterns(row)
    words: dict[str, set[str]] = {}
    for node in tree.get("_sub") or []:
        if isinstance(node, dict):
            _walk(node, [], words)
    return {"verbs": verbs, "words": words, "ready": True}


def ready() -> bool:
    return bool(_bundle()["ready"])


def verb_card(lemma: str) -> dict[str, Any]:
    key = str(lemma or "").casefold().strip()
    patterns = list(_bundle()["verbs"].get(key) or [])
    return {"found": bool(patterns), "lemma": key, "patterns": patterns, "license": LICENSE}


def word_types(word: str) -> set[str] | None:
    key = str(word or "").casefold().strip(".,:;!?")
    if not key:
        return None
    found = _bundle()["words"].get(key)
    if not found:
        return None
    return set(found)
