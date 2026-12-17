"""Misure del lotto 16. Non e' un secondo giudice: usa quello gia' in studio."""
from __future__ import annotations

import hashlib
import itertools

from studio.services.oracle_porte_verify import _flex, _morph, _tokens, judge
from studio.services.page_fit import choice_fit, text_fit
from studio.services.porte_argument_shape import ARTICLES
from studio.services.porte_constituent import closed_circumstance, closed_predication, closed_subject
from studio.services.porte_contract import _verb_number, head_lemma, lexical_lemma
from studio.services.porte_scale16 import closed_adjunct, closed_command
from studio.services.porte_traits import agreement_state

KIND = {
    "A": "D", "B": "T", "C": "NP_V_A_INF", "D": "N", "E": "N", "F": "NP_V_A_INF", "G": "N",
    "H": "D", "J": "T", "K": "N", "L": "T", "M": "P", "N": "T", "P": "D", "Q": "NP_V_A_INF",
}
ADVICE = {"A", "H", "P", "V", "W"}
NEGATIVES = {
    "NP_VP_ADJ": [
        ("Una piazza", "possono raccontare una storia", "dopo molti anni."),
        ("Una piazza", "può custodire", "anche dopo molti anni."),
        ("Una piazza", "può mostrare i segni del passato", "una seconda storia."),
        ("Un temporale", "può cambiare il programma di un incontro", "prima di."),
    ],
    "CIRC_IMP_ADJ": [
        ("Dopo una giornata di lavoro,", "concede una pausa", "dopo un breve intervallo."),
        ("Dopo una giornata di lavoro,", "rimanda", "dopo un breve intervallo."),
        ("Dopo una giornata di lavoro,", "concediti una pausa", "poi."),
    ],
}


def _known(found: str, proposed: set[str]) -> bool:
    return bool(found) and (found in proposed or f"{found}si" in proposed)


def _good(row: dict, sense: str, structure: str) -> bool:
    editorial = row.get("editorial") or []
    agree = structure not in {"T", "NP_VP_ADJ"} or row.get("agreement") == "PASS"
    return (
        row["formal"] == "FORMAL_PASS" and row["semantic"] == "SEMANTIC_TYPED_PASS"
        and row.get("sense_id") == sense and row.get("printable") is False and agree
        and "EDITORIAL_REVIEW" in editorial and "EDITORIAL_CLEAR" not in editorial
    )


def fingerprint(families: list) -> tuple[str, int, set[str]]:
    lines = []
    sentences: set[str] = set()
    typed = 0
    for door in families:
        kind = KIND.get(door["letter"])
        banks = [[text for text in bank if text] for bank in door.get("banks") or []]
        if not kind or len(banks) != 3 or not all(banks):
            continue
        for combo in itertools.product(*banks):
            row = judge(*combo, kind)
            bit = row["formal"] == "FORMAL_PASS" and row["semantic"] == "SEMANTIC_TYPED_PASS"
            typed += int(bit)
            lines.append(f"{door['letter']}\t{row.get('sense_id') or ''}\t{int(bit)}")
            sentences.add(" ".join(combo))
    digest = hashlib.sha256("\n".join(lines).encode("utf-8")).hexdigest()
    return digest, typed, sentences


def lemma_of(item: dict, role: str) -> str:
    tokens = _tokens(item["text"])
    if role == "command":
        return closed_command(tokens, _morph, _flex)[1]
    if role in {"predicate", "predication"}:
        return lexical_lemma(tokens, _morph)
    if role == "subject":
        return head_lemma(tokens, _morph)
    return ""


def cause_of(item: dict, role: str, structure: str, proposed: dict) -> str:
    tokens = _tokens(item["text"])
    if item.get("human_approved") or item.get("production_allowed"):
        return "diritti"
    if role == "circumstance":
        return "" if closed_circumstance(tokens, _morph) else "struttura"
    if role == "adjunct":
        if tokens and tokens[0] in ARTICLES:
            return "argomento"
        return "" if closed_adjunct(tokens, _morph, _flex) else "struttura"
    if role == "command":
        ok, found = closed_command(tokens, _morph, _flex)
        if not ok:
            return "morfologia" if not found else "valenza"
        return "" if _known(found, proposed["predicate"]) else ("senso" if found else "sconosciuto")
    if role in {"predicate", "predication"}:
        if not closed_predication(tokens, _morph, articulated=True):
            return "valenza"
        found = lexical_lemma(tokens, _morph)
        if not _known(found, proposed["predicate"]):
            return "senso" if found else "sconosciuto"
        if structure == "T" and _verb_number(tokens, _morph) not in {"", "sg"}:
            return "morfologia"
        return ""
    if role == "subject":
        if not closed_subject(tokens, _morph, _flex):
            return "struttura"
        state = agreement_state(tokens, _morph)
        if state == "FAIL":
            return "morfologia"
        if state != "PASS":
            return "sconosciuto"
        head = head_lemma(tokens, _morph)
        return "" if _known(head, proposed["subject"]) else ("senso" if head else "sconosciuto")
    return "struttura"


def shrink(banks: list[list[dict]], structure: str, sense: str, old: set[str]) -> tuple[list, list, list]:
    fails = []
    for combo in itertools.product(*banks):
        texts = [item["text"] for item in combo]
        row = judge(*texts, structure)
        if _good(row, sense, structure) and " ".join(texts) not in old:
            continue
        fails.append({
            "ids": [item["id"] for item in combo], "formal": row["formal"], "semantic": row["semantic"],
            "sense": row.get("sense_id") or "", "reasons": row.get("formal_reasons") or [],
        })
    removed: list[str] = []
    active = [list(bank) for bank in banks]
    while fails:
        counts: dict[str, int] = {}
        for fail in fails:
            for pid in set(fail["ids"]):
                counts[pid] = counts.get(pid, 0) + 1
        worst = max(counts, key=counts.get)
        sizes = [len(bank) - (any(row["id"] == worst for row in bank)) for bank in active]
        if min(sizes) < 10:
            break
        for bank in active:
            bank[:] = [row for row in bank if row["id"] != worst]
        removed.append(worst)
        fails = [fail for fail in fails if worst not in fail["ids"]]
    return active, removed, fails


def fit_banks(banks: list[list[dict]], removed: list[str], holes: list, door: str) -> bool:
    for bank in banks:
        while not (text_fit([row["text"] for row in bank]).get("ok") and choice_fit(len(bank)).get("ok")):
            if len(bank) <= 10:
                return False
            worst = max(bank, key=lambda row: len(row["text"]))
            bank.remove(worst)
            removed.append(worst["id"])
            holes.append({"door": door, "id": worst["id"], "role": worst.get("role", ""), "cause": "impaginazione", "lemma": worst.get("lemma_misurato", "")})
    return True


def sample_cube(banks: list[list[dict]], structure: str, sense: str) -> dict:
    if any(len(bank) < 3 for bank in banks):
        return {"ok": 0, "total": 0}
    ok = sum(int(_good(judge(*[item["text"] for item in combo], structure), sense, structure)) for combo in itertools.product(*[bank[:3] for bank in banks]))
    return {"ok": ok, "total": 27}
