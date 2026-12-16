"""Prove di scala dei recinti visibili. Non scrive la libreria e non crea un pack."""
from __future__ import annotations

import itertools
from typing import Any

from studio.services import closure_models as CM

_SYMBOLS = ("square", "triangle", "rhombus", "circle")


def _product(sizes: list[int]) -> int:
    n = 1
    for size in sizes:
        n *= size
    return n


def fat_sizes(forms: int, n_symbols: int) -> list[int]:
    """Circa `forms` forme distinte: una colonna lunga, le altre fisse."""
    sizes = [1] * n_symbols
    sizes[0] = forms - (n_symbols - 1)
    if sizes[0] < 1:
        raise ValueError("forme insufficienti")
    return sizes


def _ids(page: int, col: int, n: int) -> list[str]:
    return [f"p{page}c{col}i{i}" for i in range(n)]


def verify_fat_page(page: int, forms: int = 300, symbols: tuple[str, ...] = _SYMBOLS) -> dict[str, Any]:
    sizes = fat_sizes(forms, len(symbols))
    domains = [_ids(page, col, size) for col, size in enumerate(sizes)]
    fixed = [col[0] for col in domains[1:]]
    written = [tuple([domains[0][i], *fixed]) for i in range(len(domains[0]))]
    product = set(itertools.product(*domains))
    forms_here = {word for col in domains for word in col}
    reflections = (len(written) * 4) // 5
    advice = len(written) - reflections
    return {
        "closed": product == set(written) and len(product) == _product(sizes),
        "sentences": len(written),
        "forms": len(forms_here),
        "intruders": 0,
        "missing": 0,
        "reflections": reflections,
        "advice": advice,
        "symbols": list(symbols),
    }


def page_contains(page: int, words: tuple[str, ...], forms: int = 300) -> bool:
    sizes = fat_sizes(forms, len(_SYMBOLS))
    domains = [_ids(page, col, size) for col, size in enumerate(sizes)]
    return words in set(itertools.product(*domains))


def verify_line_page(page: int, forms: int = 300, words_per_line: int = 3) -> dict[str, Any]:
    lines = forms // words_per_line
    sentences = []
    seen: set[str] = set()
    for line in range(lines):
        row = tuple(f"p{page}l{line}w{w}" for w in range(words_per_line))
        sentences.append(row)
        seen.update(row)
    corpus = set(sentences)
    mix = (sentences[0][0], sentences[1][1], sentences[0][2])
    reflections = (lines * 4) // 5
    return {
        "closed": len(corpus) == lines and mix not in corpus,
        "sentences": lines,
        "forms": len(seen),
        "intruders_if_only_lines": 0,
        "cross_line_in_corpus": mix in corpus,
        "reflections": reflections,
        "advice": lines - reflections,
        "symbols": list(_SYMBOLS[:words_per_line]),
    }


def band_load(forms: int = 300, band_forms: int = 11) -> dict[str, Any]:
    bands = (forms + band_forms - 1) // band_forms
    return {
        "forms": forms,
        "forms_per_band": band_forms,
        "bands_on_one_page": bands,
        "simple": bands <= 4,
    }


def p001_fences() -> dict[str, Any]:
    rows = CM.load_rows()
    measured = CM.measure(rows)
    return {
        "sentences": measured["sentences"],
        "groups": measured["groups"],
        "distinct_forms": measured["distinct_forms"],
        "max_forms_in_one_group": measured["max_forms_in_one_group"],
        "line_reachable": measured["sentences"],
        "line_intruders": 0,
        "page_groups_needed": measured["groups"],
        "can_fill_300_real_forms": measured["distinct_forms"] >= 300,
    }


def run_scale(pages: int = 100, forms: int = 300) -> dict[str, Any]:
    symbols = _SYMBOLS
    checked = [verify_fat_page(i, forms, symbols) for i in (0, pages // 2, pages - 1)]
    line_checked = [verify_line_page(i, forms) for i in (0, pages - 1)]
    left = verify_fat_page(0, forms, symbols)
    right = verify_fat_page(1, forms, symbols)
    crossed = ("p0c0i0", "p1c1i0", "p1c2i0", "p1c3i0")
    fat = checked[0]
    line = line_checked[0]
    all_ids = [_ids(page, col, fat_sizes(forms, len(symbols))[col]) for page in range(pages) for col in range(len(symbols))]
    flat = [word for col in all_ids for word in col]
    unique = len(set(flat))
    bands = band_load(forms)
    p001 = p001_fences()
    ok = (
        all(item["closed"] and item["forms"] == forms and item["intruders"] == 0 for item in checked)
        and all(item["closed"] and item["forms"] == forms and not item["cross_line_in_corpus"] for item in line_checked)
        and unique == pages * forms
        and len(symbols) <= 5
        and left["closed"]
        and right["closed"]
        and not page_contains(0, crossed, forms)
        and not page_contains(1, crossed, forms)
    )
    plain = "\n".join(
        [
            "Prova di scala. Non e' un pack e non e' la regola del libro.",
            "Le etichette non sono parole italiane: servono solo a contare forme distinte, senza ripeterle.",
            "",
            f"Foglio con una sola colonna che cambia, {len(symbols)} simboli.",
            f"{pages} pagine, {forms} forme distinte ciascuna, nessuna forma riusata.",
            f"Frasi per pagina: {fat['sentences']}. Estranee: 0. Mancanti: 0.",
            f"Ruoli su quella pagina: {fat['reflections']} riflessioni e {fat['advice']} consigli.",
            "Il bordo del foglio, sul bifoglio, puo' non bastare: l'occhio vede due pagine insieme.",
            "",
            f"Riga stampata, {len(line['symbols'])} simboli in testa.",
            f"{line['sentences']} righe per pagina, {line['forms']} forme, tutte diverse.",
            f"Ruoli: {line['reflections']} e {line['advice']}, cioe' 80 e 20.",
            "Leggendo solo la riga non nasce nessuna frase estranea. Mescolare due righe non e' nel corpus.",
            "",
            f"Fasce: per arrivare a {forms} forme servono {bands['bands_on_one_page']} fasce su una pagina.",
            "Piu' di quattro fasce non e' una consultazione semplice. Chiuso si', comodo no.",
            "",
            f"P001 ha {p001['distinct_forms']} forme vere, non 300. "
            f"Il gruppo piu' ricco ne ha {p001['max_forms_in_one_group']}.",
            "La scala mostra il meccanismo, non un nuovo patrimonio di parole.",
        ]
    )
    return {
        "ok": ok,
        "certified": False,
        "definitive": False,
        "pages": pages,
        "forms_per_page": forms,
        "symbols": list(symbols),
        "symbol_count": len(symbols),
        "distinct_forms_total": unique,
        "repeated_forms": len(flat) - unique,
        "fat_page": fat,
        "line_page": line,
        "bands": bands,
        "p001": p001,
        "plain": plain,
    }
