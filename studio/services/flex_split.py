"""Scomposizioni esatte in tre pezzi. Non è un parser e non modifica il testo."""
from __future__ import annotations

import hashlib
from itertools import combinations


def canonical(text: str) -> bool:
    return isinstance(text, str) and bool(text) and " ".join(text.split()) == text


def boundaries(text: str) -> list[int]:
    """Spazi fra due pezzi che contengono almeno una lettera o una cifra.

    Un apostrofo, un clitico o un segno attaccato alla parola non è un confine.
    """
    if not canonical(text):
        return []
    found = []
    start = 0
    while True:
        index = text.find(" ", start)
        if index < 0:
            break
        left = text[:index].rsplit(" ", 1)[-1]
        right = text[index + 1:].split(" ", 1)[0]
        if any(char.isalnum() for char in left) and any(char.isalnum() for char in right):
            found.append(index)
        start = index + 1
    return found


def exact_cuts(text: str) -> list[dict]:
    """Tutti i tagli C(n-1, 2). La ricomposizione deve essere il testo originale."""
    if not canonical(text):
        return []
    cuts = []
    for left, right in combinations(boundaries(text), 2):
        parts = [text[:left], text[left + 1:right], text[right + 1:]]
        if not all(parts) or " ".join(parts) != text:
            continue
        cuts.append({"offsets": [left, right], "parts": parts, "state": "CANDIDATE"})
    return cuts


def split_id(thought_id: str, version: str, offsets: list[int]) -> str:
    return f"{thought_id}:{version}:{offsets[0]}:{offsets[1]}"


def fragment_id(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]
