"""Domini di porta. La provenienza si misura e non giudica la frase."""
from __future__ import annotations

import itertools
import re
from typing import Any

from studio.services.oracle_24_mixcheck import check_opened, pair_gap
from studio.services.oracle_porte_verify import judge

_WORD = re.compile(r"[0-9A-Za-zÀ-ÖØ-öø-ÿ']+")
LETTERS = "ABCDEFGHJKLMNPQRSTUVWXYZ"


def judge_triple(square: str, triangle: str, circle: str) -> dict[str, Any]:
    """Solo la forma nome-verbo-oggetto. Le porte D ed E non passano di qui."""
    row = judge(square, triangle, circle, "N")
    return {
        "formal": row["formal"],
        "formal_reasons": list(row["formal_reasons"]),
        "unknown_reasons": list(row["unknown_reasons"]),
        "semantic": row["semantic"],
        "printable": False,
        "production_allowed": False,
        "author": "ASSENTE",
        "gpt": "ASSENTE",
    }


def product(banks: list[list[str]]) -> list[tuple[str, str, str]]:
    return list(itertools.product(banks[0], banks[1], banks[2]))


def score_banks(banks: list[list[str]]) -> dict[str, Any]:
    rows = [judge_triple(*triple) for triple in product(banks)]
    formal = {"FORMAL_PASS": 0, "FORMAL_FAIL": 0, "FORMAL_UNKNOWN": 0}
    for row in rows:
        formal[row["formal"]] = formal.get(row["formal"], 0) + 1
    return {
        "paths": len(rows),
        "formal": formal,
        "admitted": 0,
        "author": "ASSENTE",
        "gpt": "ASSENTE",
        "rows": rows,
    }


def _cube(thoughts: list[dict[str, Any]]) -> list[list[str]] | None:
    banks: list[list[str]] = [[], [], []]
    for thought in thoughts:
        parts = thought["fragments"]
        if len(parts) != 3 or " ".join(parts) != thought["text"]:
            return None
        for index, part in enumerate(parts):
            if part not in banks[index]:
                banks[index].append(part)
    if any(len(bank) != 3 for bank in banks):
        return None
    return banks


def search_cube(thoughts: list[dict[str, Any]], budget: int = 36) -> dict[str, Any] | None:
    """Cerca 3 inizi, 3 centri, 3 finali, da almeno due famiglie. Si ferma al budget."""
    by_origin: dict[str, list[dict[str, Any]]] = {}
    for thought in thoughts:
        by_origin.setdefault(str(thought["origin"]), []).append(thought)
    best: dict[str, Any] | None = None
    seen = 0
    origins = sorted(by_origin)
    for left, right in itertools.combinations(origins, 2):
        pool = by_origin[left][:3] + by_origin[right][:3]
        for combo in itertools.combinations(pool, 3):
            if len({item["origin"] for item in combo}) < 2:
                continue
            banks = _cube(list(combo))
            if banks is None:
                continue
            scored = score_banks(banks)
            seen += 1
            candidate = {
                "thoughts": list(combo),
                "banks": banks,
                "formal_pass": scored["formal"]["FORMAL_PASS"],
                "formal": scored["formal"],
                "paths": scored["paths"],
                "rows": scored["rows"],
            }
            if best is None or candidate["formal_pass"] > best["formal_pass"]:
                best = candidate
            if candidate["formal_pass"] == 27 or seen >= budget:
                best["sets_judged"] = seen
                return best
    if best is not None:
        best["sets_judged"] = seen
    return best


def provenance_counter() -> dict[str, Any]:
    """Il contatore storico non ammette, nemmeno lo stesso pensiero. Non è un giudice."""
    thoughts = [
        {"id": "s1", "origin": "A", "intent": "RIFLESSIONE", "fragments": ["La memoria", "resta", "la soglia."]},
        {"id": "s2", "origin": "B", "intent": "RIFLESSIONE", "fragments": ["Il coraggio", "cerca", "la misura."]},
    ]
    opened = check_opened(thoughts, {"s1": "A", "s2": "A"}, set())
    return {"admitted": opened["admitted"], "refused_crosses": opened["refused_crosses"], "linguistic": False}


def witnesses() -> dict[str, Any]:
    """Casi che non devono diventare un via libera."""
    cases = {
        "reggenza": ("Il coraggio", "dipende", "la volontà."),
        "accordo": ("Le memorie", "resta", "la soglia."),
        "ambiguita": ("La cura", "cura", "la misura."),
    }
    judged = {name: judge_triple(*parts) for name, parts in cases.items()}
    gap = pair_gap()
    return {"cases": judged, "pairs_do_not_save_a_triple": gap["pairs_full"], "admitted": 0}


def sample_banks(thoughts: list[dict[str, Any]], width: int) -> list[list[str]] | None:
    """Prende frammenti reali, senza ripeterli, fino alla larghezza chiesta."""
    banks: list[list[str]] = [[], [], []]
    for thought in thoughts:
        parts = thought.get("fragments") or []
        if len(parts) != 3:
            continue
        for index, part in enumerate(parts):
            if len(banks[index]) < width and part not in banks[index]:
                banks[index].append(part)
        if all(len(bank) >= width for bank in banks):
            return banks
    return None


def printed_counts(banks: list[list[str]]) -> dict[str, Any]:
    fragments = [part for bank in banks for part in bank]
    words = [token for part in fragments for token in _WORD.findall(part)]
    distinct = {token.casefold() for token in words}
    text_pages = 72
    return {
        "fragments_printed": len(fragments),
        "words_printed": len(words),
        "distinct_forms": len(distinct),
        "text_pages": text_pages,
        "words_per_text_page": round(len(words) / text_pages, 2),
        "forms_per_text_page": round(len(distinct) / text_pages, 2),
        "service_pages_excluded": 4 + 24,
    }


def empty_families() -> list[dict[str, Any]]:
    return [{"letter": letter, "banks": [[], [], []]} for letter in LETTERS]


def place_door(families: list[dict[str, Any]], letter: str, banks: list[list[str]]) -> None:
    for family in families:
        if family["letter"] == letter:
            family["banks"] = banks
            return
    raise KeyError(letter)
