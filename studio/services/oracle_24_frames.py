"""Regola esplicita della porta A. Non è un via libera per ogni incrocio.

I nomi astratti di questa porta non sono coperti dalle schede T-PAS come tipi
specifici. La regola è un elenco interno, versione A-FRAME-1. Un pezzo fuori
elenco resta sconosciuto. Una promessa di guarigione è respinta.
"""
from __future__ import annotations

import importlib.util
from functools import lru_cache
from itertools import product
from typing import Any

from studio.services.oracle_24_census import _canon
from studio.services.oracle_24_render import PACKAGE
from studio.services.oracle_24_select import anchor_book
from studio.services.oracle_porte_context import analyze

VERSION = "A-FRAME-1"
_REPRESENTATION = {
    "la reputazione", "un ritratto", "il ruolo che occupiamo",
    "il soprannome", "la voce pubblica", "una fotografia ufficiale",
    "il titolo professionale", "la maschera cortese", "il curriculum",
    "lo sguardo altrui", "il nome stampato", "la parte assegnata",
    "un profilo sociale", "la facciata composta", "l'epitaffio breve",
}
_PERSONAL = {
    "la nostra storia.", "il peso delle contraddizioni.", "ciò che desideriamo.",
    "le fedeltà private.", "un lutto non detto.", "la paura concreta.",
    "il lavoro di cura.", "una scelta già pagata.", "il corpo che invecchia.",
    "la lingua di casa.", "un debito affettivo.", "la stanchezza vera.",
    "un talento non speso.", "la memoria di un luogo.", "il rifiuto detto.",
}
_PARTIAL = {
    "non coincide con", "lascia fuori", "racconta solo in parte",
    "non esaurisce", "non dice", "non regge", "confonde", "non vede",
    "ritaglia", "sopravvaluta", "tradisce", "semplifica", "congela",
    "riduce", "ignora",
}
_PROMISE = {"guarisce", "salva", "risolve", "merita", "garantisce"}


def _kind(text: str) -> str:
    key = _canon(text)
    if key in _PROMISE:
        return "promise"
    if key in _PARTIAL:
        return "partial"
    if key in _REPRESENTATION:
        return "representation"
    if key in _PERSONAL:
        return "personal"
    return ""


def judge_triple(subject: str, relation: str, obj: str) -> dict[str, Any]:
    kinds = (_kind(subject), _kind(relation), _kind(obj))
    if "promise" in kinds:
        state = "SEMANTIC_RULE_FAIL"
        why = "promessa non ammessa dal contratto"
    elif "" in kinds:
        state = "SEMANTIC_RULE_UNKNOWN"
        why = "pezzo fuori dalla regola esplicita"
    elif kinds == ("representation", "partial", "personal"):
        state = "SEMANTIC_RULE_PASS"
        why = "rappresentazione, parzialità, dimensione personale"
    elif kinds[0] == "personal" and kinds[2] == "representation":
        state = "SEMANTIC_RULE_FAIL"
        why = "soggetto e oggetto sono invertiti"
    else:
        state = "SEMANTIC_RULE_FAIL"
        why = "le classi non seguono il contratto"
    return {
        "state": state,
        "why": why,
        "kinds": kinds,
        "version": VERSION,
        "book_ready": False,
        "approved": False,
        "editorial": "REVIEW_PENDING",
    }


@lru_cache(maxsize=1)
def _exact_count():
    path = PACKAGE / "tools" / "verify_book.py"
    spec = importlib.util.spec_from_file_location("tracegen_verify_book", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.exact_language_count


def _closed_groups() -> list[list[str]]:
    groups: list[list[str]] = []
    for bucket, expect in (
        (_REPRESENTATION, "nominal"),
        (_PARTIAL, "predicate"),
        (_PERSONAL, "nominal"),
    ):
        groups.append([
            text for text in sorted(bucket)
            if analyze(text).get("function") == expect
        ])
    return groups


def formal_domain() -> dict[str, Any]:
    """Solo i pezzi la cui forma è chiusa. Poi tutti i terzetti, non un campione."""
    groups = _closed_groups()
    failures = 0
    for parts in product(*groups):
        if judge_triple(*parts)["state"] != "SEMANTIC_RULE_PASS":
            failures += 1
    counted = _exact_count()([{
        "letter": "A",
        "type": "RIFLESSIONE",
        "banks": groups,
    }])
    product_n = 1
    for group in groups:
        product_n *= len(group)
    kept = [{_canon(text) for text in group} for group in groups]
    inside = 0
    for item in anchor_book():
        if item["door"] != "A" or len(item["parts"]) != 3:
            continue
        if all(_canon(part) in kept[index] for index, part in enumerate(item["parts"])):
            inside += 1
    return {
        "sizes": [len(group) for group in groups],
        "product": product_n,
        "semantic_fail_inside": failures,
        "distinct": counted["distinct_union"],
        "anchors_inside": inside,
        "book_ready": False,
        "approved": False,
        "editorial": "REVIEW_PENDING",
    }


def relation_swaps() -> dict[str, Any]:
    """Coppie che tengono soggetto e vita e cambiano solo il verbo."""
    subjects, relations, objects = _closed_groups()
    rel_n = len(relations)
    pairs = len(subjects) * len(objects) * rel_n * (rel_n - 1) // 2
    samples = [
        f"{subjects[0]} {relation} {objects[0]}"
        for relation in relations[:3]
    ]
    from studio.services.oracle_24_repair import repair_door_a

    repair = repair_door_a()
    return {
        "clusters": len(subjects) * len(objects),
        "sentences_in_cluster": rel_n,
        "relation_swap_pairs": pairs,
        "subject": subjects[0],
        "object": objects[0],
        "relations": relations[:3],
        "samples": samples,
        "repair_note": repair["note"],
        "equivalent_verbs": repair["relations"],
        "product_if_one_relation": repair["product_if_one_relation"],
        "frozen": repair["frozen"],
        "book_ready": False,
        "approved": False,
        "label": "NEAR_BY_RELATION",
    }


def anchor_rule() -> dict[str, Any]:
    rows = []
    for item in anchor_book():
        if item["door"] != "A" or len(item["parts"]) != 3:
            continue
        judged = judge_triple(*item["parts"])
        rows.append({"text": item["text"], **judged})
    passed = sum(row["state"] == "SEMANTIC_RULE_PASS" for row in rows)
    return {
        "version": VERSION,
        "anchors": len(rows),
        "rule_pass": passed,
        "book_ready": False,
        "approved": False,
        "rows": rows,
        "note": (
            f"Regola {VERSION}: {passed} ancore della porta A seguono il contratto. "
            "L'incrocio libero non è provato. Non è il libro."
        ),
    }
