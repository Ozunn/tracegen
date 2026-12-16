"""Compatibilità dei frammenti. Il prodotto matematico non basta.

Le eco tra apertura e chiusura sono contate su tutte le coppie.
Non sono un campione e non sono un giudizio filosofico.
"""
from __future__ import annotations

import unicodedata
from typing import Any

from studio.services.oracle_d4 import digest, load, norm, proof

_STOP = {
    "anche", "quando", "senza", "dover", "voler", "cercare", "finire",
    "con", "una", "uno", "del", "della", "che", "per",
}
_PREFIXES = (
    "anche quando ",
    "anche se ",
    "senza dover ",
    "senza voler ",
    "senza cercare di ",
    "senza finire per ",
    "senza ",
)

CURATED = {
    "reflection": [
        "La pazienza ha un ritmo lento:",
        "Il coraggio non chiede platea:",
        "La cura protegge i confini:",
        "La lucidità resta vicina al fatto:",
    ],
    "advice": ["Se la giornata stringe, concediti di"],
    "middle": [
        "ascoltare una voce bassa con calma",
        "rivedere un giudizio antico con rispetto",
        "nominare un bisogno concreto con chiarezza",
        "custodire un ricordo caro con misura",
    ],
    "end": [
        "anche quando l'esito tarda.",
        "senza pretendere un consenso pieno.",
        "anche se il cammino si fa stretto.",
        "senza inseguire una perfezione muta.",
    ],
}


def _core(text: str) -> str:
    raw = text[:-1] if text.endswith(".") else text
    for prefix in _PREFIXES:
        if raw.startswith(prefix):
            return norm(raw[len(prefix):])
    return ""


def _content(text: str) -> set[str]:
    found = set()
    for token in norm(text).replace(":", " ").replace(".", " ").replace(",", " ").split():
        if len(token) > 3 and token not in _STOP:
            found.add(token)
    return found


def echoes(book: dict[str, Any] | None = None) -> dict[str, Any]:
    book = book or load()
    rows = book["rows"]
    starts = [row for row in rows if row["bank"] == 1]
    ends = [row for row in rows if row["bank"] == 3]
    hits: list[dict[str, Any]] = []
    for end in ends:
        core = _core(str(end["text"]))
        if len(core) < 8:
            continue
        for start in starts:
            if core in norm(str(start["text"])):
                hits.append({"start": start["id"], "end": end["id"], "core": core})
    example = next((hit for hit in hits if hit["start"] == 415 and hit["end"] == 3538), None)
    return {
        "ok": True,
        "pairs_checked": len(starts) * len(ends),
        "echoes": len(hits),
        "example": example or (hits[0] if hits else None),
        "editorial_closure": False,
        "reason": "una frase raggiungibile che si ripete impedisce la chiusura editoriale",
        "universal_compatibility": "NON_DIMOSTRATA",
        "mathematical_recovery": "DIMOSTRATA",
        "certified": False,
    }


def curated() -> dict[str, Any]:
    reflections = list(CURATED["reflection"])
    advice = list(CURATED["advice"])
    middle = list(CURATED["middle"])
    end = list(CURATED["end"])
    first = reflections + advice
    banks = [first, middle, end]
    if any(not _prefix_ok(group) for group in banks):
        return {"ok": False, "reason": "prefisso"}
    seen: set[str] = set()
    counts = {"RIFLESSIONE": 0, "CONSIGLIO": 0}
    shared: list[str] = []
    bags = [_content(" ".join(group)) for group in banks]
    for left in range(3):
        for right in range(left + 1, 3):
            shared.extend(sorted(bags[left] & bags[right]))
    for opening in first:
        kind = "RIFLESSIONE" if opening.endswith(":") else "CONSIGLIO"
        for mid in middle:
            for close in end:
                text = f"{opening} {mid} {close}"
                key = norm(text)
                if key in seen:
                    return {"ok": False, "reason": "doppione", "text": text}
                seen.add(key)
                counts[kind] += 1
    total = len(seen)
    return {
        "ok": not shared and counts["RIFLESSIONE"] * 5 == total * 4,
        "fragments": len(first) + len(middle) + len(end),
        "formulations": total,
        "intents": counts,
        "shared_content_words": shared,
        "status": "CURATED_EXPERIMENT",
        "not_gold": True,
        "compared_with": "fixture densa da modelli, non frasi curate una a una",
        "certified": False,
    }


def _prefix_ok(texts: list[str]) -> bool:
    seqs = {tuple(norm(text).split()) for text in texts}
    if len(seqs) != len(texts):
        return False
    return all(seq[:size] not in seqs for seq in seqs for size in range(1, len(seq)))


def plain() -> str:
    found = echoes()
    small = curated()
    dense = proof()
    return (
        f"Il recupero matematico copre {dense['formulations']} formulazioni, "
        f"senza elencarle. Le coppie apertura-chiusura controllate sono {found['pairs_checked']}: "
        f"{found['echoes']} si ripetono, per esempio 0415 con 3538. "
        f"Questo basta a non dichiarare il libro chiuso sul piano del senso. "
        f"Un lotto curato a mano ha {small['formulations']} frasi, "
        f"{small['intents']['RIFLESSIONE']} riflessioni e {small['intents']['CONSIGLIO']} consigli, "
        "senza le stesse parole di contenuto fra le tre parti. "
        "Non è il corpus e non è una regola."
    )


def stamp_changes_when_text_changes() -> bool:
    rows = load()["rows"]
    before = digest(rows)
    changed = [dict(row) for row in rows]
    changed[0]["text"] = str(changed[0]["text"]) + " #"
    return digest(changed) != before and unicodedata.normalize("NFC", "’") == "’"
