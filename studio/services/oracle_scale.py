"""Confronto di spazio e consultazione. Non adotta una regola.

1000 pensieri sono il corpus reale P001. 5000, 10000 e 15000 sono
etichette strutturali, non frasi italiane. 10007 non si spezza in due
aree esatte: si dichiarano buchi oppure ripetizioni, senza sceglierli.
"""
from __future__ import annotations

import math
from typing import Any

from studio.services import oracle_edition as OD

# Densita' misurata sui PDF del supervisore: 50 voci per pagina di dizionario,
# 100 numeri sulla pagina della prima scelta, 40 schede sulla pagina cieca,
# 2 schede per pagina di decodifica.
PER_PAGE = 50
CHOICE_PER_PAGE = 100
CARDS_PER_BLIND = 40
CARDS_PER_SHEET = 2
ASKED = (1000, 5000, 10000, 15000)
EXACT = {1000: (100, 10), 5000: (100, 50), 10000: (100, 100), 15000: (150, 100)}


def roles(n: int) -> dict[str, Any]:
    reflections = (n * 4) // 5
    advice = n - reflections
    return {
        "reflections": reflections,
        "advice": advice,
        "exact_80_20": reflections * 5 == n * 4,
    }


def d1_pages(n: int, area_a: int, area_b: int) -> int:
    choice = math.ceil(area_a / CHOICE_PER_PAGE) + math.ceil(area_b / CHOICE_PER_PAGE)
    dictionary = 2 * math.ceil(n / PER_PAGE)
    return 1 + choice + dictionary


def d3_pages(n: int) -> dict[str, Any]:
    if n % 25 != 0:
        return {
            "ok": False,
            "reason": "non_multiplo_di_25",
            "pages": 0,
            "groups": 0,
        }
    groups = n // 25
    pages = 1 + math.ceil(groups / CARDS_PER_BLIND) + math.ceil(groups / CARDS_PER_SHEET)
    return {"ok": True, "pages": pages, "groups": groups, "closed_5x5": True}


def d2_pages(index_rows: int, dictionary_rows: int) -> int:
    return math.ceil(index_rows / PER_PAGE) + math.ceil(dictionary_rows / PER_PAGE)


def _row(n: int, real: bool) -> dict[str, Any]:
    area_a, area_b = EXACT[n]
    assert area_a * area_b == n
    role = roles(n)
    d3 = d3_pages(n)
    d2 = OD.d2_measures() if real else None
    forms = d2["forms"] if d2 else None
    chunks = d2["unique_chunks"] if d2 else 2 * n
    return {
        "n": n,
        "corpus": "reale_P001" if real else "fixture_strutturale",
        "bijective": True,
        "holes": 0,
        "aliases": 0,
        "areas": [area_a, area_b],
        "key_digits": len(str(area_a - 1)) + len(str(area_b - 1)),
        "d1_pages": d1_pages(n, area_a, area_b),
        "d1_numbered_entries": 2 * n,
        "d1_lookups": 2,
        "d2_pages_words": d2_pages(n, forms) if forms is not None else None,
        "d2_pages_chunks": d2_pages(n, chunks),
        "d2_chunks_basis": "misurato" if real else "tetto_senza_riuso",
        "d2_lookups_words": (1 + (d2["word_refs"] / n)) if d2 else None,
        "d2_lookups_chunks": 3,
        "d3": d3,
        "d3_lookups": 3,
        "d3_page_opens": 1,
        "roles": role,
        "distinct_forms": forms if real else None,
        "synthetic_unique_fragments": None if real else 2 * n,
        "historical_target_100x300": False,
        "certified": False,
    }


def procedure_errors() -> dict[str, Any]:
    """Errori di procedura, non una prova su lettori veri."""
    ed = OD.load()
    sum_silent = 0
    sum_same = 0
    zero_silent = 0
    zero_same = 0
    for a in range(100):
        for b in range(10):
            key = f"{a:02d}{b}"
            alt = f"{(a + b):03d}"
            if ed["by_code"][key]["text"] == ed["by_code"][alt]["text"]:
                sum_same += 1
            else:
                sum_silent += 1
            if key.startswith("0"):
                moved = key[1:] + "0"
                if ed["by_code"][key]["text"] == ed["by_code"][moved]["text"]:
                    zero_same += 1
                else:
                    zero_silent += 1
    swapped_in_corpus = 0
    for entry in ed["entries"]:
        swapped = entry["b"] + " " + entry["a"]
        if swapped in ed["corpus"]:
            swapped_in_corpus += 1
    neighbor = 0
    compared = 0
    for g in range(39):
        card = f"{g:02d}"
        nxt = f"{g + 1:02d}"
        for i in "12345":
            for j in "12345":
                left = OD.d3_picks(card, i, j)
                right = OD.d3_picks(nxt, i, j)
                compared += 1
                if left.get("text") == right.get("text"):
                    neighbor += 1
    example = OD.d1_picks("74", "2")
    summed = OD.d1_key("076")
    return {
        "human_study": False,
        "sum_instead_of_join": {"silent_other_thought": sum_silent, "same_thought": sum_same},
        "leading_zero_moved_to_end": {"silent_other_thought": zero_silent, "same_thought": zero_same},
        "banks_swapped_still_in_corpus": swapped_in_corpus,
        "next_card_same_digits_same_text": neighbor,
        "next_card_pairs_compared": compared,
        "example_74_and_2": example.get("text"),
        "example_if_summed_76": summed.get("text"),
        "example_texts_differ": example.get("text") != summed.get("text"),
    }


def real_page_density() -> dict[str, Any]:
    ed = OD.load()
    widest_forms = 0
    widest_occurrences = 0
    for bank in ("a", "b"):
        for start in range(0, 1000, PER_PAGE):
            tokens: list[str] = []
            for entry in ed["entries"][start : start + PER_PAGE]:
                raw = entry[bank].replace(".", "")
                tokens.extend(part for part in raw.split(" ") if part)
            forms = {token.casefold() for token in tokens}
            widest_forms = max(widest_forms, len(forms))
            widest_occurrences = max(widest_occurrences, len(tokens))
    card_forms = 0
    for block in ed["blocks"]:
        words = ed["dictionary"]
        seen = {words[code].casefold() for domain in block["domains"] for code in domain}
        card_forms = max(card_forms, len(seen))
    return {
        "d1_widest_page_distinct_forms": widest_forms,
        "d1_widest_page_occurrences": widest_occurrences,
        "d3_widest_card_distinct_forms": card_forms,
        "global_distinct_forms": len(ed["dictionary"]),
        "not_300_forms_per_page": True,
    }


def nonfactor(n: int = 10007) -> dict[str, Any]:
    exact = None
    for b in range(2, int(n**0.5) + 1):
        if n % b == 0:
            exact = (n // b, b)
            break
    tight_a = (n + 1) // 2
    readable_a, readable_b = 101, 100
    return {
        "n": n,
        "exact_two_areas": exact,
        "tight_cover": {"areas": [2, tight_a], "product": 2 * tight_a, "holes": 2 * tight_a - n},
        "readable_cover": {
            "areas": [readable_a, readable_b],
            "product": readable_a * readable_b,
            "holes": readable_a * readable_b - n,
        },
        "alias_if_extra_codes_repeat": {
            "product": readable_a * readable_b,
            "repeated_thoughts": readable_a * readable_b - n,
            "bijective": False,
        },
        "adopted": False,
    }


def run_scale() -> dict[str, Any]:
    rows = [_row(1000, True)]
    rows.extend(_row(n, False) for n in ASKED if n != 1000)
    density = real_page_density()
    errors = procedure_errors()
    prime = nonfactor()
    plain = (
        "Mille pensieri veri: il libro D1 sta in "
        f"{rows[0]['d1_pages']} pagine, D3 in {rows[0]['d3']['pages']}. "
        f"La pagina D1 piu' piena ha {density['d1_widest_page_distinct_forms']} forme diverse, "
        "non 300. Cinquemila, diecimila e quindicimila sono solo etichette di prova. "
        "10007 non si divide in due aree esatte. Nessuna regola e' stata scelta. "
        "Il rapporto 80 e 20, sui pensieri veri, e' 800 e 200."
    )
    return {
        "ok": True,
        "certified": False,
        "definitive": False,
        "historical_target_unchanged": True,
        "real_corpus_only": 1000,
        "rows": rows,
        "density": density,
        "errors": errors,
        "nonfactor_10007": prime,
        "plain": plain,
    }
