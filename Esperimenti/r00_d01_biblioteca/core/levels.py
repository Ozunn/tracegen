"""Livello 1 documentale vs livello 2 linguistico.

Rimuove solo l'intestazione identificativa strutturale (prima unita = numero romano
del locator), non una regex globale su tutto il testo.
"""
from __future__ import annotations

import re

from core.normalize import normalize_text, word_count

_ROMAN = re.compile(r"^[IVXLCDM]+\.?$")


def split_documental_linguistic(original: str, locator_roman: str) -> dict:
    text = normalize_text(original)
    parts = re.split(r"\n\s*\n", text)
    parts = [p.strip() for p in parts if p.strip()]
    heading = None
    body_parts = parts
    if parts:
        first = parts[0].strip()
        token = first.rstrip(".")
        if _ROMAN.fullmatch(first) or (_ROMAN.fullmatch(token) and token == locator_roman):
            if token == locator_roman or first.rstrip(".") == locator_roman:
                heading = first
                body_parts = parts[1:]
    linguistic = "\n\n".join(body_parts).strip()
    return {
        "documental_text": text,
        "linguistic_text": linguistic,
        "heading_removed": heading,
        "documental_tokens": word_count(text),
        "linguistic_tokens": word_count(linguistic),
        "tokenizer": "whitespace_regex_S_plus",
    }
