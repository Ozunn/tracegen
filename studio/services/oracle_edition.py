"""Edizione congelata P001-D-20261214.

Il mapping non si ricalcola. Una chiave diversa, uno zero tolto o una
banca scambiata non diventano in silenzio un altro pensiero.
"""
from __future__ import annotations

import csv
import json
import random
from collections import Counter
from pathlib import Path
from typing import Any

EDITION = "P001-D-20261214"
SEED_CARDS = 14122026
_ROOT = Path(__file__).resolve().parents[2]
PACK = _ROOT / "Esperimenti" / "oracolo_numerico_d" / "pacco_supervisore"
_CACHE: dict[str, Any] = {}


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


def integrity(entries: list[dict[str, Any]]) -> dict[str, Any]:
    ids = [str(e.get("id") or "") for e in entries]
    codes = [str(e.get("code") or "") for e in entries]
    addr_a = [str(e.get("a_code") or "") for e in entries]
    addr_b = [str(e.get("b_code") or "") for e in entries]
    dup_ids = sorted(k for k, n in Counter(ids).items() if n > 1)
    dup_codes = sorted(k for k, n in Counter(codes).items() if n > 1)
    dup_a = sorted(k for k, n in Counter(addr_a).items() if n > 1)
    dup_b = sorted(k for k, n in Counter(addr_b).items() if n > 1)
    return {
        "ok": not (dup_ids or dup_codes or dup_a or dup_b),
        "duplicate_ids": dup_ids,
        "duplicate_codes": dup_codes,
        "duplicate_addr_a": dup_a,
        "duplicate_addr_b": dup_b,
        "n": len(entries),
    }


def load() -> dict[str, Any]:
    if _CACHE.get("ed"):
        return _CACHE["ed"]
    decoder = json.loads((PACK / "decoder.json").read_text(encoding="utf-8"))
    rows = list(
        csv.DictReader(
            (PACK / "P001_symboli.csv").read_bytes().decode("utf-8-sig").splitlines(),
            delimiter=";",
        )
    )
    entries = list(decoder["entries"])
    check = integrity(entries)
    if not check["ok"]:
        raise ValueError("edizione_non_integra")
    corpus = {r["testo"]: r["tipo"] for r in rows}
    by_code = {e["code"]: e for e in entries}
    ed = {
        "edition": EDITION,
        "entries": entries,
        "by_code": by_code,
        "by_a": {e["a_code"]: e for e in entries},
        "by_b": {e["b_code"]: e for e in entries},
        "by_block": {b["code"]: b for b in decoder["blocks"]},
        "blocks": list(decoder["blocks"]),
        "selection_a": list(decoder["selection_a"]),
        "selection_b": list(decoder["selection_b"]),
        "dictionary": dict(decoder["dictionary"]),
        "corpus": corpus,
        "rows": rows,
        "certified": False,
        "definitive": False,
    }
    _CACHE["ed"] = ed
    return ed


def blind_d3() -> tuple[list[str], list[str], list[str]]:
    """Stesso mescolamento del prototipo PDF del supervisore (seme 14122026)."""
    rng = random.Random(SEED_CARDS)
    cards = [f"{i:02d}" for i in range(40)]
    rng.shuffle(cards)
    digits_a = list("12345")
    rng.shuffle(digits_a)
    digits_b = list("12345")
    rng.shuffle(digits_b)
    return cards, digits_a, digits_b


def d1_key(key: str) -> dict[str, Any]:
    key = str(key)
    if len(key) != 3 or not key.isdigit():
        return _no(
            "malformato",
            "La chiave ha tre cifre. Non sommare i numeri e non togliere gli zeri.",
        )
    ed = load()
    entry = ed["by_code"].get(key)
    if entry is None:
        return _no("irraggiungibile", "Questa chiave non e' in questa edizione.")
    addr_a = "0" + key
    addr_b = "1" + key
    if ed["by_a"].get(addr_a) is not entry or ed["by_b"].get(addr_b) is not entry:
        return _no("banche", "Le due banche non puntano allo stesso pensiero.")
    text = entry["a"] + " " + entry["b"]
    if text != entry["text"] or text not in ed["corpus"]:
        return _no("incoerente", "I due frammenti non ricostruiscono un pensiero del corpus.")
    return _yes_d1(entry, key, addr_a, addr_b, text)


def d1_picks(first: str, second: str) -> dict[str, Any]:
    first = str(first)
    second = str(second)
    if len(first) != 2 or not first.isdigit():
        return _no("malformato", "Il primo numero ha due cifre, zero iniziale compreso.")
    if len(second) != 1 or not second.isdigit():
        return _no("malformato", "Il secondo numero e' una sola cifra.")
    return d1_key(first + second)


def d1_addresses(addr_a: str, addr_b: str) -> dict[str, Any]:
    addr_a = str(addr_a)
    addr_b = str(addr_b)
    if len(addr_a) != 4 or not addr_a.isdigit() or not addr_a.startswith("0"):
        return _no("malformato", "Il primo indirizzo inizia per 0 e ha quattro cifre.")
    if len(addr_b) != 4 or not addr_b.isdigit() or not addr_b.startswith("1"):
        return _no(
            "banca_sbagliata",
            "Il secondo indirizzo inizia per 1. Le due banche non si mescolano.",
        )
    ed = load()
    left = ed["by_a"].get(addr_a)
    right = ed["by_b"].get(addr_b)
    if left is None or right is None:
        return _no("irraggiungibile", "Uno dei due indirizzi non e' in questa edizione.")
    if left["code"] != right["code"]:
        joined = left["a"] + " " + right["b"]
        return {
            "ok": True,
            "legal": False,
            "reason": "chiavi_diverse",
            "edition": EDITION,
            "in_corpus": joined in ed["corpus"],
            "text": joined,
            "certified": False,
            "definitive": False,
            "plain": "Questi indirizzi appartengono a chiavi diverse. Non sono un pensiero autorizzato.",
        }
    return d1_key(left["code"])


def _yes_d1(entry: dict[str, Any], key: str, addr_a: str, addr_b: str, text: str) -> dict[str, Any]:
    return {
        "ok": True,
        "legal": True,
        "edition": EDITION,
        "key": key,
        "addr_a": addr_a,
        "addr_b": addr_b,
        "fragment_a": entry["a"],
        "fragment_b": entry["b"],
        "text": text,
        "tipo": entry["tipo"],
        "id": entry["id"],
        "in_corpus": True,
        "certified": False,
        "definitive": False,
        "plain": (
            f"Chiave {key}. Cerca {addr_a}, poi {addr_b}. "
            f"{entry['a']} {entry['b']}"
        ),
    }


def d3_picks(card: str, digit_a: str, digit_b: str) -> dict[str, Any]:
    card = str(card)
    digit_a = str(digit_a)
    digit_b = str(digit_b)
    if len(card) != 2 or not card.isdigit():
        return _no("malformato", "La scheda ha due cifre, zero iniziale compreso.")
    if digit_a not in list("12345") or digit_b not in list("12345"):
        return _no("malformato", "A e B sono cifre da 1 a 5, scelte prima di aprire la scheda.")
    ed = load()
    block = ed["by_block"].get(card)
    if block is None:
        return _no("irraggiungibile", "Questa scheda non e' in questa edizione.")
    words = ed["dictionary"]
    domains = block["domains"]
    picks = [int(digit_a) - 1, int(digit_b) - 1]
    seq: list[str] = []
    chosen: list[str] = []
    labels = iter(("[A]", "[B]"))
    template_parts: list[str] = []
    used = 0
    for domain in domains:
        if len(domain) == 1:
            token = words[domain[0]]
            seq.append(token)
            template_parts.append(token)
            continue
        idx = picks[used]
        used += 1
        if idx >= len(domain):
            return _no("irraggiungibile", "Questa cifra non e' sulla scheda.")
        token = words[domain[idx]]
        seq.append(token)
        chosen.append(token)
        template_parts.append(next(labels))
    if used != 2:
        return _no("struttura", "La scheda non e' un prodotto chiuso a due elenchi. Non la fondo con un'altra.")
    text = " ".join(seq).capitalize() + "."
    raw = " ".join(template_parts)
    template = raw[0].upper() + raw[1:] + "."
    inside = text in ed["corpus"]
    return {
        "ok": True,
        "legal": inside,
        "edition": EDITION,
        "card": card,
        "a": digit_a,
        "b": digit_b,
        "template": template,
        "chosen": chosen,
        "text": text,
        "tipo": ed["corpus"].get(text, ""),
        "in_corpus": inside,
        "certified": False,
        "definitive": False,
        "plain": (
            f"Scheda {card}, A {digit_a}, B {digit_b}. {text}"
            if inside
            else "La composizione non e' nel corpus. La scheda non va fusa con un'altra."
        ),
    }


def d2_measures() -> dict[str, Any]:
    ed = load()
    entries = ed["entries"]
    forms = ed["dictionary"]
    word_refs = sum(len(str(r["parole"]).split(" | ")) for r in ed["rows"])
    unique_a = len({e["a"] for e in entries})
    unique_b = len({e["b"] for e in entries})
    mean_words = word_refs / len(entries)
    return {
        "ok": True,
        "edition": EDITION,
        "index_rows": len(entries),
        "forms": len(forms),
        "word_refs": word_refs,
        "unique_chunks_a": unique_a,
        "unique_chunks_b": unique_b,
        "unique_chunks": unique_a + unique_b,
        "lookups_d1": 2,
        "lookups_d2_words": 1 + mean_words,
        "lookups_d2_chunks": 3,
        "lookups_d3": 3,
        "page_opens_d1": 2,
        "page_opens_d3": 1,
        "certified": False,
        "definitive": False,
        "note": (
            "D2 non e' un libro impaginato. L'indice punta a parole gia' scritte, "
            "oppure a due pezzi gia' scritti. Non e' una regola adottata."
        ),
    }


def brief() -> dict[str, Any]:
    ed = load()
    cards, digits_a, digits_b = blind_d3()
    d2 = d2_measures()
    return {
        "ok": True,
        "edition": EDITION,
        "certified": False,
        "definitive": False,
        "keeps_abc": True,
        "selection_a": ed["selection_a"],
        "selection_b": ed["selection_b"],
        "cards": cards,
        "digits_a": digits_a,
        "digits_b": digits_b,
        "d2": d2,
        "plain": (
            "Edizione congelata "
            + EDITION
            + ". Scegli i numeri prima di vedere le parole. "
            "A, B e C restano esperimenti. Questa non è la regola del libro."
        ),
    }
