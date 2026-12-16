"""Controlla ogni incrocio che nascerebbe aprendo i pezzi. Non lo stampa."""
from __future__ import annotations

from collections import Counter, defaultdict
from itertools import product
from typing import Any

from studio.services.oracle_porte_context import _finite, _pieces, _upos, analyze
from studio.services.oracle_porte_phrase import spoken

_LABEL = {
    "nominal": "nome",
    "predicate": "predicato",
    "unknown": "sconosciuto",
    "broken": "spezzato",
    "ambiguous": "ambiguo",
}


def _verb_with_object(parts: list[str], roles: list[str]) -> str:
    """Una parola sola, nome e verbo, seguita da un nome: nella frase è il verbo."""
    if len(roles) != 3 or roles[1] != "ambiguous" or roles[2] != "nominal":
        return ""
    words = [tok for tok in _pieces(parts[1]) if tok["kind"] == "word"]
    if len(words) != 1 or _finite(words[0]) is None:
        return ""
    return str(words[0]["form"])


def _form(text: str, cache: dict[str, str]) -> str:
    if text not in cache:
        cache[text] = str(analyze(text).get("function") or "unknown")
    return cache[text]


def check_opened(
    thoughts: list[dict[str, Any]],
    placement: dict[str, str],
    originals: set[tuple[str, str, str]],
) -> dict[str, Any]:
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    cache: dict[str, str] = {}
    for item in thoughts:
        grouped[placement[item["id"]]].append(item)
        for part in item["fragments"]:
            _form(part, cache)
    checked = two_origins = three_origins = four_origins = 0
    mixed_intent = pure_reflection = pure_advice = 0
    refused = same_thought = 0
    witness = None
    incompatible = None
    for door, group in grouped.items():
        banks = []
        origin_sets = []
        intent_sets = []
        owners = []
        for index in range(3):
            seen: dict[str, set[str]] = {}
            seen_intent: dict[str, set[str]] = {}
            owner: dict[str, str] = {}
            for item in group:
                seen.setdefault(item["fragments"][index], set()).add(item["origin"])
                seen_intent.setdefault(item["fragments"][index], set()).add(item["intent"])
                owner.setdefault(item["fragments"][index], item["id"])
            banks.append(list(seen))
            origin_sets.append([sorted(seen[text]) for text in banks[-1]])
            intent_sets.append([sorted(seen_intent[text]) for text in banks[-1]])
            owners.append(owner)
        origins_ok = origin_sets
        for choice in product(*(range(len(bank)) for bank in banks)):
            triple = tuple(banks[role][choice[role]] for role in range(3))
            if triple in originals:
                continue
            checked += 1
            family = []
            for role in range(3):
                family.extend(origins_ok[role][choice[role]])
            distinct = len(set(family))
            if distinct == 2:
                two_origins += 1
            elif distinct == 3:
                three_origins += 1
            elif distinct >= 4:
                four_origins += 1
            kinds = set()
            for role in range(3):
                kinds.update(intent_sets[role][choice[role]])
            if kinds == {"RIFLESSIONE"}:
                pure_reflection += 1
            elif kinds == {"CONSIGLIO"}:
                pure_advice += 1
            else:
                mixed_intent += 1
            forms = [_form(triple[role], cache) for role in range(3)]
            ids = [owners[role][triple[role]] for role in range(3)]
            if len(set(ids)) > 1:
                refused += 1
            else:
                same_thought += 1
            if witness is None:
                witness = {
                    "door": door,
                    "origins": family,
                    "forms": [_LABEL.get(name, name) for name in forms],
                    "admitted": False,
                }
            if incompatible is None and len(set(ids)) > 1:
                incompatible = {
                    "ids": list(dict.fromkeys(ids)),
                    "door": door,
                    "parts": list(triple),
                    "admitted": False,
                    "reason": "incrocio di semi diversi",
                }
    incomplete = verb_at_end = no_verb = 0
    verb_object = noun_spoken = verb_spoken = ""
    ancora_noun = ancora_adv = ""
    for item in thoughts:
        parts = list(item["fragments"])
        if len(parts) != 3:
            incomplete += 1
            no_verb += 1
            continue
        roles = [_form(part, cache) for part in parts]
        for part in parts:
            if any(tok["kind"] == "word" and tok["form"] == "ancora" for tok in _pieces(part)):
                ancora_noun = spoken("ancora", "NOUN")
                ancora_adv = spoken("ancora", "ADV")
        if roles[1] == "predicate":
            continue
        incomplete += 1
        held = _verb_with_object(parts, roles)
        if "predicate" in roles:
            verb_at_end += 1
        elif held:
            verb_object = held
            noun_spoken = spoken(held, "NOUN")
            verb_spoken = spoken(held, "VERB")
        else:
            no_verb += 1
    tallies = Counter(_LABEL.get(name, name) for name in cache.values())
    return {
        "checked": checked,
        "pieces": len(cache),
        "piece_forms": dict(tallies),
        "two_origins": two_origins,
        "three_origins": three_origins,
        "four_origins": four_origins,
        "mixed_intent": mixed_intent,
        "pure_reflection": pure_reflection,
        "pure_advice": pure_advice,
        "admitted": 0,
        "refused_crosses": refused,
        "same_thought_new": same_thought,
        "incomplete_predicate": incomplete,
        "verb_at_end": verb_at_end,
        "no_verb": no_verb,
        "verb_object": verb_object,
        "noun_spoken": noun_spoken,
        "verb_spoken": verb_spoken,
        "ancora_noun": ancora_noun,
        "ancora_adv": ancora_adv,
        "predicate_is_pass": False,
        "witness": witness or {},
        "incompatible": incompatible or {},
        "book_ready": False,
    }


def pair_gap() -> dict[str, Any]:
    """Le coppie presenti non salvano un terzetto. Sei pezzi possono fare una frase sola."""
    cube = set(product(range(2), repeat=3))
    kept = cube - {(1, 1, 1)}
    pairs_full = all(
        len({(triple[left], triple[right]) for triple in kept}) == 4
        for left, right in ((0, 1), (0, 2), (1, 2))
    )
    cuts = (("La", "cura cambia", "ogni cosa."), ("La cura", "cambia ogni", "cosa."))
    pieces = {part.casefold() for triple in cuts for part in triple}
    texts = {" ".join(triple).casefold() for triple in cuts}
    return {
        "paths": len(cube),
        "forbidden": len(cube - kept),
        "pairs_full": pairs_full,
        "unique_fragments": len(pieces),
        "boundary_paths": len(cuts),
        "boundary_texts": len(texts),
        "same_text": len(texts) == 1 and len(pieces) == 6,
        "linguistic": False,
    }


def source_duplicate() -> dict[str, Any]:
    """Due schede con lo stesso testo restano entrambe. Contano una frase sola."""
    text = "stessa frase"
    rows = (
        {"id": "D1", "origin": "A", "text": text},
        {"id": "D2", "origin": "B", "text": text},
    )
    kept = list(rows)
    return {
        "cards": len(kept),
        "removed": len(rows) - len(kept),
        "distinct_texts": len({row["text"] for row in kept}),
        "origins": [row["origin"] for row in kept],
        "ids": [row["id"] for row in kept],
        "linguistic": False,
    }


def alternate_cuts(thoughts: list[dict[str, Any]]) -> dict[str, Any]:
    """Altri tagli della stessa frase. Non cambiano il testo e non si applicano."""
    owners: dict[str, list[str]] = defaultdict(list)
    for item in thoughts:
        for part in item["fragments"]:
            if item["id"] not in owners[part]:
                owners[part].append(item["id"])
    shared = {part for part, ids in owners.items() if len(ids) > 1}
    usable = blocked = 0
    example_id = ""
    example_middle = ""
    overrides: dict[str, list[str]] = {}

    def cuts(text: str):
        words = text.split()
        if " ".join(words) != text:
            return
        total = len(words)
        for left in range(1, total - 1):
            for right in range(left + 1, total):
                parts = (
                    " ".join(words[:left]),
                    " ".join(words[left:right]),
                    " ".join(words[right:]),
                )
                if " ".join(parts) == text:
                    yield parts

    for item in thoughts:
        current = item["fragments"]
        if len(current) == 3 and analyze(current[1]).get("function") == "predicate":
            continue
        found = blocked_one = False
        for parts in cuts(item["text"]):
            roles = [analyze(part).get("function") for part in parts]
            if roles[1] != "predicate" or "broken" in roles:
                continue
            keeps = all(
                piece not in shared or any(piece in part for part in parts)
                for piece in current
            )
            if keeps:
                found = True
                item["fragments"] = list(parts)
                overrides[item["id"]] = list(parts)
                if not example_id:
                    example_id = item["id"]
                    example_middle = parts[1]
                break
            blocked_one = True
        if found:
            usable += 1
        elif blocked_one:
            blocked += 1
    comma_applied = 0

    def nounish(text: str) -> bool:
        governor = str(analyze(text).get("governor") or "")
        for tok in _pieces(text):
            if tok.get("kind") != "word":
                continue
            finite = _finite(tok)
            if finite and str(finite.get("lemma") or "") == governor and (_upos(tok, "NOUN") or _upos(tok, "ADJ")):
                return True
        return False

    for item in thoughts:
        current = item["fragments"]
        if len(current) == 3 and analyze(current[1]).get("function") == "predicate":
            continue
        for parts in cuts(item["text"]):
            roles = [analyze(part).get("function") for part in parts]
            if roles[1] != "predicate" or nounish(parts[1]):
                continue
            if any(role == "broken" and "," not in part for role, part in zip(roles, parts)):
                continue
            if not any(role == "broken" for role in roles):
                continue
            if not all(piece not in shared or any(piece in part for part in parts) for piece in current):
                continue
            item["fragments"] = list(parts)
            overrides[item["id"]] = list(parts)
            comma_applied += 1
            break
    return {
        "usable": usable,
        "shared_blocked": blocked,
        "comma_applied": comma_applied,
        "applied": usable + comma_applied,
        "predicate_is_pass": False,
        "example_id": example_id,
        "example_middle": example_middle,
        "overrides": overrides,
    }
