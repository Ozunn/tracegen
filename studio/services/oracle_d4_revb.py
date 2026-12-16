"""D4 Rev.B: lettera e numero, tre simboli, famiglie visibili.

La regola locale non è adottata. Il modello D4 a tre numeri lunghi resta intatto.
"""
from __future__ import annotations

import json
import random
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

EDITION = "D4-REVB-PILOTA-20261215"
PACK = (
    Path(__file__).resolve().parents[2]
    / "Esperimenti"
    / "oracolo_d4_revb"
    / "pacco_supervisore"
)
LETTERS = "ABCDEFGHJKLMNPQRSTUVWXYZ"
ROLES = ("SQUARE", "TRIANGLE", "CIRCLE")
SYMBOL = {"SQUARE": "quadrato", "TRIANGLE": "triangolo", "CIRCLE": "cerchio"}
SEED = 20261215
_CACHE: dict[str, Any] = {}


def _tokens(text: str) -> list[str]:
    return [part.casefold().strip(".,:;!?") for part in str(text).split() if part.strip(".,:;!?")]


def load() -> dict[str, Any]:
    if _CACHE.get("book"):
        return _CACHE["book"]
    rows = []
    for line in (PACK / "fragments.jsonl").read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        if row.get("text") == "non presuppone":
            row = dict(row)
            row["text"] = "non obbliga a"
            row["status"] = "CORRECTED_GRAMMAR"
            row["was"] = "non presuppone"
        rows.append(row)
    by: dict[tuple[str, str, int], dict[str, Any]] = {}
    for row in rows:
        by[(row["family"], row["role"], int(row["number"]))] = row
    book = {"rows": rows, "by": by, "certified": False, "definitive": False, "adopted": False}
    _CACHE["book"] = book
    return book


def _group(family: str, role: str) -> list[dict[str, Any]]:
    book = load()
    found = [row for row in book["rows"] if row["family"] == family and row["role"] == role]
    return sorted(found, key=lambda row: int(row["number"]))


def shuffled(family: str, role: str) -> list[int]:
    group = _group(family, role)
    numbers = [int(row["number"]) for row in group]
    rng = random.Random(SEED + LETTERS.index(family) * 10 + ROLES.index(role))
    rng.shuffle(numbers)
    return numbers


def families_present() -> list[str]:
    return sorted({row["family"] for row in load()["rows"]})


def proof() -> dict[str, Any]:
    rows = load()["rows"]
    phrases: list[str] = []
    intents: Counter[str] = Counter()
    for family in families_present():
        banks = [_group(family, role) for role in ROLES]
        kind = banks[0][0]["intent"]
        for square in banks[0]:
            for triangle in banks[1]:
                for circle in banks[2]:
                    phrases.append(" ".join([square["text"], triangle["text"], circle["text"]]))
                    intents[kind] += 1
    words = [token for row in rows for token in _tokens(row["text"])]
    lengths = Counter(len(_tokens(row["text"])) for row in rows)
    shells = {
        family: _group(family, "TRIANGLE")[0]["text"]
        for family in families_present()
    }
    local = len(phrases)
    per_role = len(rows) // 3
    global_paths = per_role ** 3
    return {
        "ok": len(set(phrases)) == local == 625 and intents["RIFLESSIONE"] == 500 and intents["CONSIGLIO"] == 125,
        "fragments": len(rows),
        "words": len(words),
        "distinct_words": len(set(words)),
        "length_counts": dict(sorted(lengths.items())),
        "mean_length": round(len(words) / len(rows), 2),
        "local_choices": local,
        "distinct_texts": len(set(phrases)),
        "intents": dict(intents),
        "global_paths_same_budget": global_paths,
        "cross_family_paths": global_paths - local,
        "shells": shells,
        "shell_count": len(set(shells.values())),
        "target_2000_forms": False,
        "target_180_per_page": False,
        "family_rule_adopted": False,
        "semantic_status": "NON_CERTIFICATO",
        "grammar_local": "DA_COLLAUDO",
        "certified": False,
    }


def mattr(tokens: list[str], window: int = 50) -> float | None:
    """Media mobile del rapporto tipi/parole. Covington e McFall, 2010. Dipende dall'ordine."""
    if len(tokens) < window:
        return None
    total = 0.0
    span = len(tokens) - window + 1
    for start in range(span):
        total += len(set(tokens[start : start + window])) / window
    return total / span


def diversity_against_d4() -> dict[str, Any]:
    from studio.services.oracle_d4 import load as load_d4

    pilot_words = [token for row in load()["rows"] for token in _tokens(row["text"])]
    dense_words = [token for row in load_d4()["rows"] for token in str(row["text"]).split()]
    dense_norm = [token.casefold().strip(".,:;!?") for token in dense_words]
    return {
        "pilot_forms": len(set(pilot_words)),
        "pilot_words": len(pilot_words),
        "pilot_mattr50": mattr(pilot_words),
        "d4_forms": len(set(dense_norm)),
        "d4_words": len(dense_norm),
        "d4_mattr50": mattr(dense_norm),
        "goal_forms": 2000,
        "goal_reached": False,
        "note": "MATTR50 dipende dall'ordine e dalla finestra. Non è un giudizio sul senso.",
    }


def page_plan() -> dict[str, Any]:
    return {
        "pages": 100,
        "service": 4,
        "choice": 24,
        "text": 72,
        "letters": list(LETTERS),
        "authored": families_present(),
        "unwritten": [letter for letter in LETTERS if letter not in families_present()],
        "sum_ok": 4 + 24 + 72 == 100,
        "words_target_per_text_page": 300,
        "authored_words_are_300": False,
    }


def consultation() -> dict[str, Any]:
    """Costi di struttura, non una finta prova con lettori."""
    return {
        "preventive": {
            "plain": "Sulla pagina della lettera scegli i tre numeri, poi leggi le tre pagine del testo.",
            "page_turns": 4,
            "numbers_to_hold": 3,
            "address": "lettera e numero, da 1 a 5 in questo pilota",
        },
        "sequential": {
            "plain": "Guardi un numero, vai alla sua pagina, torni indietro, e ripeti per gli altri due simboli.",
            "page_turns": 6,
            "numbers_to_hold": 1,
        },
        "d4_global": {
            "plain": "Tre numeri di quattro cifre, poi la ricerca nel dizionario di 82 pagine.",
            "page_turns": "molte, il numero può stare lontano",
            "numbers_to_hold": 3,
            "address": "quattro cifre per simbolo",
        },
        "annotation_required": False,
        "calculation_required": False,
    }


def choice_page(letter: str) -> dict[str, Any]:
    letter = str(letter or "").strip().upper()
    if letter not in LETTERS:
        return {"ok": False, "reason": "lettera", "plain": "La lettera non è tra le 24 famiglie."}
    authored = letter in families_present()
    zones = []
    for role in ROLES:
        numbers = shuffled(letter, role) if authored else []
        zones.append({
            "role": role,
            "symbol": SYMBOL[role],
            "ids": [str(number) for number in numbers],
            "order": "mescolato",
        })
    return {
        "ok": True,
        "letter": letter,
        "authored": authored,
        "zones": zones,
        "adopted": False,
        "plain": (
            "Numeri mescolati. Le parole stanno sulle pagine del testo, in ordine crescente."
            if authored
            else "Questa famiglia non è scritta. Non ci sono numeri da cercare."
        ),
    }


def read_local(letter: str, square: int, triangle: int, circle: int) -> dict[str, Any]:
    letter = str(letter or "").strip().upper()
    if letter not in families_present():
        return {
            "ok": False,
            "reason": "non_scritta",
            "adopted": False,
            "plain": "Questa famiglia non è scritta.",
        }
    picks = {"SQUARE": square, "TRIANGLE": triangle, "CIRCLE": circle}
    parts = []
    try:
        keys = {role: int(picks[role]) for role in ROLES}
    except (TypeError, ValueError):
        return {"ok": False, "reason": "malformato", "plain": "Servono tre numeri della stessa lettera."}
    book = load()
    for role in ROLES:
        row = book["by"].get((letter, role, keys[role]))
        if row is None:
            return {"ok": False, "reason": "irraggiungibile", "plain": "Quel numero non è in questa famiglia."}
        parts.append(str(row["text"]))
    return {
        "ok": True,
        "legal": True,
        "letter": letter,
        "address": [f"{letter}{keys[role]}" for role in ROLES],
        "parts": parts,
        "text": " ".join(parts),
        "intent": book["by"][(letter, "SQUARE", keys["SQUARE"])]["intent"],
        "grammar": "NON_GIUDICATA_QUI",
        "philosophy": "NON_CERTIFICATA",
        "adopted": False,
        "certified": False,
        "plain": " ".join(parts),
    }


def cross_examples() -> dict[str, Any]:
    """Incroci fra famiglie. Alcuni si leggono, altri no. Non sono tutti invalidi."""
    return {
        "still_readable": [
            "Un incontro non significa una resa.",
            "La pazienza non è sempre una chiusura.",
        ],
        "broken": [
            "Nel dubbio, rende visibili bisogni inespressi.",
            "L’ascolto non significa con calma.",
        ],
        "excluded_only_by": "regola locale visibile, non da un filtro nascosto",
        "all_cross_declared_invalid": False,
    }


def critic() -> dict[str, Any]:
    done = proof()
    return {
        "local_unique": done["ok"],
        "shells": done["shell_count"],
        "distinct_words": done["distinct_words"],
        "within_family_grammar": "le 625 unioni seguono cinque gusci. Le 25 con «non presuppone» erano storte e sono state corrette in «non obbliga a».",
        "philosophy": "NON_CERTIFICATA",
        "diversity_gap": "cinque gusci e 129 parole diverse non sono la diversità chiesta",
        "correction": "non ho riempito con sinonimi. Il lotto successivo deve cambiare struttura, non aggettivo.",
        "cross": cross_examples(),
        "adopted": False,
    }


def limits() -> dict[str, Any]:
    done = proof()
    plan = page_plan()
    found = diversity_against_d4()
    return {
        "ok": True,
        "proof": done,
        "plan": plan,
        "diversity": found,
        "consultation": consultation(),
        "critic": critic(),
        "candidate_scale": {
            "reflection_families": 19,
            "advice_families": 5,
            "paths_if_100": 19 * 100 * 100 * 100 + 5 * 95 * 100 * 100,
            "authored": False,
            "reason": "quelle voci non sono scritte. Il conto non è un corpus.",
        },
        "adopted": False,
        "certified": False,
        "plain": (
            f"Pilota: {done['fragments']} frammenti, {done['distinct_texts']} frasi locali, "
            f"{done['distinct_words']} parole diverse, {done['shell_count']} gusci. "
            f"D4 ne ha {found['d4_forms']} in tutto il libro. "
            "L'obiettivo di 2000 forme non è raggiunto. "
            "La famiglia è una proposta, non la regola."
        ),
    }


def brief() -> dict[str, Any]:
    return {
        "ok": True,
        "edition": EDITION,
        "letters": list(LETTERS),
        "authored": families_present(),
        "plan": page_plan(),
        "consultation": consultation(),
        "adopted": False,
        "certified": False,
        "plain": (
            "Apri una lettera. In ogni simbolo scegli un numero. "
            "Poi leggi quel numero nella pagina del simbolo, in ordine crescente. "
            "Non sommare e non appuntare. Non è la regola del libro."
        ),
    }
