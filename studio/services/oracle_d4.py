"""Oracolo D4: tre numeri indipendenti, lettura diretta.

Non somma, non concatena, non filtra. Il prodotto 1500×1500×1200
non viene enumerato. La chiusura matematica non è un giudizio sul senso.
"""
from __future__ import annotations

import hashlib
import json
import math
import unicodedata
from collections import Counter
from pathlib import Path
from typing import Any

EDITION = "D4-100p-20261214"
PACK = (
    Path(__file__).resolve().parents[2]
    / "Esperimenti"
    / "oracolo_d4"
    / "pacco_supervisore"
)
_CACHE: dict[str, Any] = {}


def norm(text: str) -> str:
    folded = unicodedata.normalize("NFC", text).casefold().replace("’", "'")
    return " ".join(folded.split())


def load() -> dict[str, Any]:
    if _CACHE.get("book"):
        return _CACHE["book"]
    raw = json.loads((PACK / "dictionary.json").read_text(encoding="utf-8"))
    rows = list(raw["rows"])
    choices = [list(group) for group in raw["choices"]]
    lookup = {int(row["id"]): row for row in rows}
    book = {
        "edition": EDITION,
        "schema": raw.get("schema"),
        "rows": rows,
        "choices": choices,
        "lookup": lookup,
        "certified": False,
        "definitive": False,
    }
    _CACHE["book"] = book
    return book


def digest(rows: list[dict[str, Any]]) -> str:
    blob = hashlib.sha256()
    for row in rows:
        blob.update(str(row["id"]).encode("ascii"))
        blob.update(b"\0")
        blob.update(str(row["text"]).encode("utf-8"))
        blob.update(b"\0")
    return blob.hexdigest()


def integrity(rows: list[dict[str, Any]]) -> dict[str, Any]:
    ids = [int(row["id"]) for row in rows]
    dupes = sorted(item for item, count in Counter(ids).items() if count > 1)
    return {
        "ok": ids == list(range(1, len(ids) + 1)) and not dupes,
        "duplicate_ids": dupes,
        "n": len(ids),
    }


def _prefix_free(texts: list[str]) -> bool:
    seqs = {tuple(norm(text).split()) for text in texts}
    if len(seqs) != len(texts):
        return False
    return all(seq[:size] not in seqs for seq in seqs for size in range(1, len(seq)))


def proof(book: dict[str, Any] | None = None) -> dict[str, Any]:
    book = book or load()
    rows = book["rows"]
    choices = book["choices"]
    lookup = book["lookup"]
    check = integrity(rows)
    if not check["ok"]:
        return {"ok": False, "reason": "id", "integrity": check}
    if len(choices) != 3:
        return {"ok": False, "reason": "sezioni"}
    for index, group in enumerate(choices, start=1):
        expected = {row["id"] for row in rows if row["bank"] == index}
        if len(group) != len(set(group)) or set(group) != expected:
            return {"ok": False, "reason": "sezione_incompleta", "bank": index}
        texts = [lookup[item]["text"] for item in group]
        if index < 3 and not _prefix_free(texts):
            return {"ok": False, "reason": "prefisso", "bank": index}
    first = [lookup[item] for item in choices[0]]
    if any((row["type"] == "RIFLESSIONE") != str(row["text"]).endswith(":") for row in first):
        return {"ok": False, "reason": "due_punti"}
    if any(not str(lookup[item]["text"]).endswith(".") for item in choices[2]):
        return {"ok": False, "reason": "punto_finale"}
    sizes = [len(group) for group in choices]
    total = math.prod(sizes)
    counts = Counter(row["type"] for row in first)
    intents = {kind: count * sizes[1] * sizes[2] for kind, count in counts.items()}
    if intents.get("RIFLESSIONE", 0) * 5 != total * 4:
        return {"ok": False, "reason": "quota", "intents": intents}
    words = [word for row in rows for word in str(row["text"]).split()]
    distinct = len({norm(word).strip(".,:;!?") for word in words})
    return {
        "ok": True,
        "banks": sizes,
        "fragments": len(rows),
        "text_words": len(words),
        "distinct_tokens": distinct,
        "formulations": total,
        "intents": intents,
        "exact_80_20": True,
        "proof": "prefisso libero sulle prime due sezioni; terza univoca; prodotto diretto",
        "semantic_status": "NOT_CERTIFIED",
        "enumerated": False,
        "certified": False,
        "definitive": False,
    }


def read_choice(ids: list[int]) -> dict[str, Any]:
    book = load()
    if len(ids) != 3:
        return _no("malformato", "Servono tre numeri, uno per sezione. Non si sommano.")
    parts: list[str] = []
    kinds: list[str] = []
    for index, number in enumerate(ids):
        try:
            key = int(number)
        except (TypeError, ValueError):
            return _no("malformato", "Ogni scelta è un numero di quattro cifre, zeri compresi.")
        row = book["lookup"].get(key)
        if row is None:
            return _no("irraggiungibile", f"Il numero {key} non è in questa edizione.")
        if int(row["bank"]) != index + 1:
            return _no(
                "sezione_sbagliata",
                "Ogni numero va preso dalla sua sezione, nell'ordine. Non dalla stessa.",
            )
        parts.append(str(row["text"]))
        kinds.append(str(row["type"] or ""))
    text = " ".join(parts)
    return {
        "ok": True,
        "legal": True,
        "edition": EDITION,
        "ids": [int(item) for item in ids],
        "parts": parts,
        "text": text,
        "first_type": kinds[0],
        "in_domain": True,
        "philosophical_quality": "NON_GIUDICATA",
        "certified": False,
        "definitive": False,
        "plain": text,
    }


def choice_page(bank: int, screen: int, per: int) -> dict[str, Any]:
    book = load()
    if bank not in (1, 2, 3) or per not in (60, 300):
        return _no("malformato", "Sezione 1, 2 o 3. Schermata da 60 oppure foglio da 300.")
    group = book["choices"][bank - 1]
    pages = math.ceil(len(group) / per)
    screen = max(0, min(int(screen), pages - 1))
    chunk = group[screen * per : (screen + 1) * per]
    return {
        "ok": True,
        "bank": bank,
        "screen": screen,
        "pages": pages,
        "per": per,
        "ids": [f"{item:04d}" for item in chunk],
        "certified": False,
        "definitive": False,
    }


def layout_study() -> dict[str, Any]:
    """300 numeri a pagina stanno nelle 100 pagine. Numeri più grandi no."""
    words = proof()["text_words"]
    dense_choice = 5 + 5 + 4
    wide_choice = math.ceil(1500 / 150) * 2 + math.ceil(1200 / 150)
    wide_dict = 100 - 4 - wide_choice
    return {
        "pages_total": 100,
        "service_pages": 4,
        "dense": {
            "numbers_per_page": 300,
            "choice_pages": dense_choice,
            "dictionary_pages": 82,
            "words_per_dictionary_page": round(words / 82, 2),
        },
        "larger_numbers": {
            "numbers_per_page": 150,
            "choice_pages": wide_choice,
            "dictionary_pages_left": wide_dict,
            "words_per_dictionary_page": round(words / wide_dict, 2),
            "keeps_measured_word_band": False,
        },
        "adopted_print": 300,
        "screen_alternative": 60,
        "note": (
            "In 100 pagine i numeri grandi non lasciano al dizionario la fascia già misurata. "
            "Sul video i numeri si sfogliano a 60 per volta, grandi. Sul foglio restano 300."
        ),
    }


def brief() -> dict[str, Any]:
    book = load()
    done = proof(book)
    heads = [f"{group[0]:04d}" for group in book["choices"]]
    return {
        "ok": True,
        "edition": EDITION,
        "heads": heads,
        "proof": done,
        "layout": layout_study(),
        "certified": False,
        "definitive": False,
        "plain": (
            "Tre numeri, uno per sezione, senza sommarli. "
            "Poi cercali nel dizionario, che è in ordine crescente. "
            "I numeri in apertura sono mescolati. Non è la regola del libro."
        ),
    }


def _no(reason: str, plain: str) -> dict[str, Any]:
    return {
        "ok": False,
        "legal": False,
        "reason": reason,
        "edition": EDITION,
        "certified": False,
        "definitive": False,
        "plain": plain,
    }
