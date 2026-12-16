"""Densita' pagina per pagina. La media non e' il totale globale diviso 72."""
from __future__ import annotations

import re
from collections import Counter
from difflib import SequenceMatcher
from typing import Any

_WORD = re.compile(r"[0-9A-Za-zÀ-ÖØ-öø-ÿ']+")
_FUNCTION = {
    "il", "lo", "la", "i", "gli", "le", "l", "un", "una", "uno",
    "di", "a", "da", "in", "con", "su", "per", "tra", "fra", "e", "o", "ma", "che", "non",
    "si", "mi", "ti", "ci", "vi", "ne", "del", "dello", "della", "dei", "degli", "delle",
    "al", "allo", "alla", "ai", "agli", "alle", "dal", "dallo", "dalla", "dai", "dagli", "dalle",
    "nel", "nello", "nella", "nei", "negli", "nelle", "sul", "sullo", "sulla", "sui", "sugli", "sulle",
}
_TEXT_PAGES = 72


def _tokens(text: str) -> list[str]:
    return [token.casefold() for token in _WORD.findall(text)]


def _doors(value: list) -> list[dict[str, Any]]:
    if value and isinstance(value[0], list):
        return [{"letter": "A", "banks": value}]
    return list(value)


def _near(fragments: list[str]) -> list[list[str]]:
    keys = list(dict.fromkeys(fragments))
    found: list[list[str]] = []
    for left in range(len(keys)):
        for right in range(left + 1, len(keys)):
            a, b = keys[left], keys[right]
            if abs(len(a) - len(b)) > 8:
                continue
            if SequenceMatcher(None, a.casefold(), b.casefold()).ratio() >= 0.9:
                found.append([a, b])
            if len(found) >= 30:
                return found
    return found


def density(families: list) -> dict[str, Any]:
    doors = _doors(families)
    while len(doors) < 24:
        doors.append({"letter": "?", "banks": [[], [], []]})
    page_forms: list[int] = []
    position_words = [0, 0, 0]
    position_fragments = [0, 0, 0]
    all_words: list[str] = []
    fragments: list[str] = []
    for door in doors[:24]:
        banks = list(door.get("banks") or [[], [], []])
        while len(banks) < 3:
            banks.append([])
        for role, bank in enumerate(banks[:3]):
            words = [token for part in bank for token in _tokens(part)]
            page_forms.append(len(set(words)))
            position_words[role] += len(words)
            position_fragments[role] += len(bank)
            all_words.extend(words)
            fragments.extend(str(part) for part in bank)
    ordered = sorted(page_forms)
    middle = (ordered[35] + ordered[36]) / 2
    counts = Counter(fragment.casefold() for fragment in fragments)
    duplicates = sorted(text for text, count in counts.items() if count > 1)
    content = [token for token in all_words if token not in _FUNCTION]
    function = [token for token in all_words if token in _FUNCTION]
    distinct = set(all_words)
    return {
        "text_pages": _TEXT_PAGES,
        "forms_per_page": page_forms,
        "forms_min": ordered[0],
        "forms_mean": round(sum(page_forms) / _TEXT_PAGES, 2),
        "forms_median": middle,
        "forms_max": ordered[-1],
        "forms_global_over_pages": round(len(distinct) / _TEXT_PAGES, 2),
        "words_per_position": position_words,
        "fragments_per_position": position_fragments,
        "distinct_fragments": len(set(fragment.casefold() for fragment in fragments)),
        "words_printed": len(all_words),
        "words_content": len(content),
        "words_function": len(function),
        "words_per_text_page": round(len(all_words) / _TEXT_PAGES, 2),
        "distinct_forms": len(distinct),
        "forms_per_text_page": round(sum(page_forms) / _TEXT_PAGES, 2),
        "duplicate_fragments": duplicates[:30],
        "near_duplicates": _near(fragments),
        "service_pages_excluded": 4 + 24,
    }
