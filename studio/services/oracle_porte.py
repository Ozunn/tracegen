"""REV.C: una frase sola, temi nascosti, tre porte scritte.

Il programma unisce i pezzi con uno spazio. Non corregge dopo.
Le altre lettere restano non scritte. Non e la regola del libro.
"""
from __future__ import annotations

import json
import random
from collections import Counter
from pathlib import Path
from typing import Any

from studio.services import oracle_porte_check as C

EDITION = "PORTE-REVC-20261215"
ROOT = Path(__file__).resolve().parents[2] / "Esperimenti" / "oracolo_porte"
DATA = ROOT / "frammenti.jsonl"
LETTERS = "ABCDEFGHJKLMNPQRSTUVWXYZ"
ROLES = ("SQUARE", "TRIANGLE", "CIRCLE")
SYMBOL = {"SQUARE": "quadrato", "TRIANGLE": "triangolo", "CIRCLE": "cerchio"}
BEAT = {"SQUARE": "Prima", "TRIANGLE": "Seconda", "CIRCLE": "Ultima"}
SEED = 20261215
_CACHE: dict[str, Any] = {}


def _tokens(text: str) -> list[str]:
    found = []
    for raw in str(text).casefold().replace("’", "'").split():
        tok = raw.strip(".,:;!?")
        if tok:
            found.append(tok)
    return found


def load() -> dict[str, Any]:
    if _CACHE.get("book"):
        return _CACHE["book"]
    rows = [json.loads(line) for line in DATA.read_text(encoding="utf-8").splitlines() if line.strip()]
    by = {(row["letter"], row["role"], int(row["number"])): row for row in rows}
    book = {"rows": rows, "by": by, "certified": False, "definitive": False, "adopted": False}
    _CACHE["book"] = book
    return book


def _group(letter: str, role: str) -> list[dict[str, Any]]:
    found = [row for row in load()["rows"] if row["letter"] == letter and row["role"] == role]
    return sorted(found, key=lambda row: int(row["number"]))


def authored_letters() -> list[str]:
    return sorted({row["letter"] for row in load()["rows"]}, key=LETTERS.index)


def shuffled(letter: str, role: str) -> list[int]:
    numbers = [int(row["number"]) for row in _group(letter, role)]
    rng = random.Random(SEED + LETTERS.index(letter) * 10 + ROLES.index(role))
    rng.shuffle(numbers)
    return numbers


def join(parts: list[str]) -> str:
    return " ".join(parts)


def sentences() -> list[dict[str, Any]]:
    found = []
    for letter in authored_letters():
        banks = [_group(letter, role) for role in ROLES]
        structure = banks[0][0]["door"]
        intent = banks[0][0]["intent"]
        for square in banks[0]:
            for triangle in banks[1]:
                for circle in banks[2]:
                    parts = [square["text"], triangle["text"], circle["text"]]
                    verdict = C.judge(*parts, structure)
                    found.append({
                        "letter": letter,
                        "door": structure,
                        "intent": intent,
                        "ids": (square["id"], triangle["id"], circle["id"]),
                        "text": join(parts),
                        "ok": verdict["ok"],
                        "reasons": verdict["reasons"],
                        "semantic_status": verdict["semantic_status"],
                    })
    return found


def _tpas_rows() -> list[dict[str, str]]:
    lemmas = {
        "rivela": "rivelare",
        "mostra": "mostrare",
        "chiarisce": "chiarire",
        "richiede": "richiedere",
        "ritrova": "ritrovare",
        "chiede": "chiedere",
        "tiene": "tenere",
        "torna": "tornare",
        "ascolta": "ascoltare",
        "considera": "considerare",
        "accogli": "accogliere",
        "cerca": "cercare",
    }
    rows = []
    for form, lemma in lemmas.items():
        needs = form not in ("torna",)
        rows.append({"form": form, "lemma": lemma, "government": C.tpas_government(lemma, needs)})
    return rows


def diversity() -> dict[str, Any]:
    pages = []
    all_forms: list[str] = []
    for letter in authored_letters():
        for role in ROLES:
            forms = [tok for row in _group(letter, role) for tok in _tokens(row["text"])]
            all_forms.extend(forms)
            pages.append({
                "letter": letter,
                "role": role,
                "words": len(forms),
                "distinct_forms": len(set(forms)),
            })
    counts = Counter(all_forms)
    return {
        "pages": pages,
        "words": len(all_forms),
        "distinct_forms": len(counts),
        "repeated_forms": sum(1 for value in counts.values() if value > 1),
        "max_words_on_text_page": max(item["words"] for item in pages),
        "max_distinct_on_text_page": max(item["distinct_forms"] for item in pages),
        "target_300_words": False,
        "target_300_forms": False,
        "conceptual": "UNKNOWN",
    }


def proof() -> dict[str, Any]:
    rows = sentences()
    intents = Counter(row["intent"] for row in rows)
    broken = [row["text"] for row in rows if not row["ok"]]
    fixtures = C.fixture_report()
    tpas = _tpas_rows()
    advice = intents["CONSIGLIO"]
    total = len(rows)
    return {
        "ok": broken == [] and fixtures["ok"] and total == 160 and advice == 32,
        "edition": EDITION,
        "fragments": len(load()["rows"]),
        "readings": total,
        "broken": broken[:12],
        "intents": dict(intents),
        "advice_share": round(advice / total, 4) if total else 0,
        "advice_if_random_written_door": round(1 / len(authored_letters()), 4),
        "fixtures": fixtures,
        "tpas": tpas,
        "tpas_unknown": sum(1 for row in tpas if row["government"] == "UNKNOWN"),
        "semantic_auto": False,
        "philosophy_certified": False,
        "family_rule_adopted": False,
        "diversity": diversity(),
        "worst": _worst(rows),
        "certified": False,
        "definitive": False,
    }


def _worst(rows: list[dict[str, Any]]) -> list[str]:
    """Le più secche, da mostrare al revisore. Non sono un fallimento formale."""
    picked = [row["text"] for row in rows if "richiede una distanza" in row["text"] or "cerca il silenzio" in row["text"]]
    return picked[:8]


def choice_page(letter: str) -> dict[str, Any]:
    if letter not in LETTERS:
        return {"ok": False, "authored": False, "plain": "Questa lettera non si usa: I e O si confondono con 1 e 0."}
    index = LETTERS.index(letter)
    if letter not in authored_letters():
        return {
            "ok": True,
            "authored": False,
            "letter": letter,
            "zones": [],
            "choice_page": 5 + index,
            "plain": "Questa porta non è scritta.",
        }
    zones = []
    for role_index, role in enumerate(ROLES):
        zones.append({
            "role": role,
            "symbol": SYMBOL[role],
            "name": BEAT[role],
            "page": 29 + index * 3 + role_index,
            "ids": [str(number) for number in shuffled(letter, role)],
        })
    return {
        "ok": True,
        "authored": True,
        "letter": letter,
        "zones": zones,
        "choice_page": 5 + index,
        "plain": f"Porta {letter}. Un numero per simbolo. Non sommarli.",
    }


def read_local(letter: str, square: Any, triangle: Any, circle: Any) -> dict[str, Any]:
    if letter not in LETTERS:
        return {"legal": False, "plain": "Porta non prevista."}
    if letter not in authored_letters():
        return {"legal": False, "plain": "Questa porta non è scritta."}
    parts = []
    for role, number in zip(ROLES, (square, triangle, circle)):
        try:
            key = int(number)
        except (TypeError, ValueError):
            return {"legal": False, "plain": "Manca un numero."}
        row = load()["by"].get((letter, role, key))
        if row is None:
            return {"legal": False, "plain": "Quel numero non è in questa lista."}
        parts.append(row["text"])
    return {
        "legal": True,
        "parts": parts,
        "text": join(parts),
        "plain": "Una frase. Non è un verdetto sulla tua vita.",
    }


def limits() -> dict[str, Any]:
    done = proof()
    div = done["diversity"]
    return {
        "ok": done["ok"],
        "readings": done["readings"],
        "advice_share": done["advice_share"],
        "adopted": False,
        "plain": (
            f"Porte scritte: A, B, C. Letture {done['readings']}, "
            f"di cui consigli {done['advice_share']}. "
            "Il tema non compare nella scelta. "
            f"Sulla pagina di testo più piena ci sono {div['max_words_on_text_page']} parole "
            f"e {div['max_distinct_on_text_page']} forme diverse: non è il riferimento di 300. "
            "Il senso di ogni frase non è verificato in automatico. Non è la regola del libro."
        ),
    }


def brief() -> dict[str, Any]:
    return {
        "ok": proof()["ok"],
        "edition": EDITION,
        "letters": list(LETTERS),
        "plain": "Porte REV.C: una frase, temi nascosti. Prova, non regola.",
    }
