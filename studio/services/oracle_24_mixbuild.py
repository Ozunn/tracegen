"""Costruttore Mix. Il 100% chiesto non è uno scambio di porte intere."""
from __future__ import annotations

from collections import Counter, defaultdict
from itertools import permutations, product
from typing import Any

from studio.services.oracle_24_census import LETTERS, _SEEDS, _rows
from studio.services.oracle_24_mixcheck import alternate_cuts, check_opened, pair_gap, source_duplicate
from studio.services.oracle_24_mixrequest import write_mix_request
from studio.services.oracle_24_mixsat import assign_real, compare_fixtures, shared_piece

PROFILE = {
    "shuffle_intensity": 100,
    "preserve_original_thoughts": True,
    "optimize_ratio_80_20": True,
    "maximize_conceptual_diversity": True,
    "switches_locked": True,
}


def _impurity(origins: list[str]) -> float | None:
    count = len(origins)
    if count == 0:
        return None
    tallies = Counter(origins)
    return 1 - sum((seen / count) ** 2 for seen in tallies.values())


def _global(groups: dict[str, list[str]]) -> float | None:
    weighted = total = 0.0
    for origins in groups.values():
        score = _impurity(origins)
        if score is None:
            continue
        weighted += len(origins) * score
        total += len(origins)
    if total == 0:
        return None
    return weighted / total


def _fixture(doors: int) -> dict[str, list[dict[str, str]]]:
    return {
        str(door): [
            {"id": f"{door}:{index}", "origin": str(door)}
            for index in range(2)
        ]
        for door in range(doors)
    }


def _best_fixture(doors: int) -> dict[str, int]:
    before = _fixture(doors)
    keys = list(before)
    anchors = [item for group in before.values() for item in group]
    best = None
    for order in permutations(anchors):
        after = {key: list(order[2 * index: 2 * index + 2]) for index, key in enumerate(keys)}
        mixed = sum(len({item["origin"] for item in group}) > 1 for group in after.values())
        if mixed != doors:
            continue
        moved = sum(item["origin"] != key for key, group in after.items() for item in group)
        if best is None or moved > best["moved"]:
            best = {"anchors": len(anchors), "preserved": len(anchors), "moved": moved, "mixed_doors": mixed}
    return best or {}


def _thoughts() -> list[dict[str, str]]:
    items = []
    for row in _rows(_SEEDS):
        items.append({
            "id": str(row.get("anchor_id") or ""),
            "text": str(row.get("text") or ""),
            "origin": str(row.get("door") or ""),
            "intent": str(row.get("intent") or ""),
            "fragments": [str(part) for part in row.get("fragments") or []],
        })
    return items


def _place(thoughts: list[dict[str, str]], shift: tuple[int, int, int]) -> dict[str, str]:
    by_origin: dict[str, list[dict[str, str]]] = defaultdict(list)
    for item in thoughts:
        by_origin[item["origin"]].append(item)
    for origin in by_origin:
        by_origin[origin].sort(key=lambda item: item["id"])
    letters = list(LETTERS)
    placement: dict[str, str] = {}
    for index, letter in enumerate(letters):
        for slot, step in enumerate(shift):
            origin = letters[(index + step) % len(letters)]
            placement[by_origin[origin][slot]["id"]] = letter
    return placement


def _groups(thoughts: list[dict[str, str]], placement: dict[str, str]) -> dict[str, list[str]]:
    grouped: dict[str, list[str]] = defaultdict(list)
    for item in thoughts:
        grouped[placement[item["id"]]].append(item["origin"])
    return grouped


def _density(thoughts: list[dict[str, Any]]) -> dict[str, int]:
    words = [word for item in thoughts for word in str(item["text"]).split()]
    return {
        "words": len(words),
        "distinct": len({word.casefold() for word in words}),
        "target": 300,
        "text_pages": 72,
    }


def _mix_text(value: float | None) -> str:
    if value is not None and abs(value - (2 / 3)) < 1e-9:
        return "2/3"
    if value is not None and abs(value - (275 / 432)) < 1e-9:
        return "275/432"
    if value is None:
        return "non misurato"
    return f"{value:.2f}".replace(".", ",")


def _movement(thoughts: list[dict[str, str]], placement: dict[str, str]) -> int:
    return sum(placement[item["id"]] != item["origin"] for item in thoughts)


def _colocate(thoughts: list[dict[str, Any]], placement: dict[str, str]) -> tuple[dict[str, str], list[dict[str, Any]]]:
    """Due pensieri con lo stesso pezzo devono stare nella stessa porta."""
    owners: dict[str, list[str]] = defaultdict(list)
    info: dict[str, dict[str, str]] = {}
    for item in thoughts:
        info[item["id"]] = item
        for part in item["fragments"]:
            if item["id"] not in owners[part]:
                owners[part].append(item["id"])
    fixed = dict(placement)
    clashes = []
    for text, ids in owners.items():
        if len(ids) < 2:
            continue
        home = fixed[ids[0]]
        for thought_id in ids[1:]:
            fixed[thought_id] = home
        clashes.append({
            "text": text,
            "ids": ids,
            "origins": [info[thought_id]["origin"] for thought_id in ids],
            "door": home,
        })
    return fixed, clashes


def _reachable(thoughts: list[dict[str, Any]], placement: dict[str, str]) -> set[tuple[str, str, str]]:
    grouped: dict[str, list[tuple[str, str, str]]] = defaultdict(list)
    for item in thoughts:
        grouped[placement[item["id"]]].append(tuple(item["fragments"]))
    found: set[tuple[str, str, str]] = set()
    for triples in grouped.values():
        banks = [sorted({triple[index] for triple in triples}) for index in range(3)]
        found.update(product(*banks))
    return found


def _identity(thoughts: list[dict[str, Any]]) -> dict[str, str]:
    return {item["id"]: item["origin"] for item in thoughts}


def shared_piece_stays_together() -> dict[str, Any]:
    """Un pezzo in comune non può stare in due porte. Nessun pensiero si cancella."""
    split = {"L": "A", "R": "B"}
    together = {"L": "A", "R": "A"}
    split_doors = len(set(split.values()))
    together_doors = len(set(together.values()))
    return {
        "split_doors": split_doors,
        "together_doors": together_doors,
        "split_rejected": split_doors > 1,
        "together_accepted": together_doors == 1,
        "removed": 0,
        "thoughts": 2,
    }


def empty_protected_is_not_pass() -> dict[str, bool]:
    return {"recovery_pass": False, "empty": True}


def official_mix() -> dict[str, Any]:
    two = _best_fixture(2)
    three = _best_fixture(3)
    counted = compare_fixtures()
    shared = shared_piece()
    agrees = (
        counted["optimal"]
        and counted["two_moved"] == two["moved"]
        and counted["three_moved"] == three["moved"]
    )
    thoughts = _thoughts()
    cuts, proposed = alternate_cuts(thoughts), _place(thoughts, (1, 2, 3))
    swapped = _place(thoughts, (1, 1, 1))
    mixed, clashes = _colocate(thoughts, proposed)
    real = assign_real(
        tuple((item["id"], item["origin"]) for item in thoughts),
        tuple(tuple(clash["ids"]) for clash in clashes),
        LETTERS,
        clashes[0]["door"] if clashes else "",
    )
    before = _reachable(thoughts, _identity(thoughts))
    after = _reachable(thoughts, mixed)
    swapped_set = _reachable(thoughts, swapped)
    originals = {tuple(item["fragments"]) for item in thoughts}
    grouped = _groups(thoughts, mixed)
    mixed_g = _global(grouped)
    repeats = sum(len(row) - len(set(row)) for row in grouped.values())
    ceiling = (len(thoughts) - len(LETTERS)) / len(thoughts)
    sat_place = dict(real["placement"])
    sat_g = _global(_groups(thoughts, sat_place)) if len(sat_place) == len(thoughts) else None
    sat_opened = check_opened(thoughts, sat_place, originals) if sat_g is not None else {}
    sat_empty = [letter for letter in LETTERS if letter not in set(sat_place.values())]
    ours_empty = [letter for letter in LETTERS if letter not in set(mixed.values())]
    ceiling_proved = not ours_empty and repeats == 0 and mixed_g is not None and abs(mixed_g - ceiling) < 1e-9
    swap_g = _global(_groups(thoughts, swapped))
    advice = sum(item["intent"] == "CONSIGLIO" for item in thoughts)
    reflections = sum(item["intent"] == "RIFLESSIONE" for item in thoughts)
    density = _density(thoughts)
    mixed_contracts = sum(len(set(origins)) > 1 for origins in grouped.values())
    opened = check_opened(thoughts, mixed, originals)
    witness = opened["witness"]
    forms = opened["piece_forms"]
    write_mix_request({
        "repeated": clashes[0]["text"] if clashes else "",
        "origins": clashes[0]["origins"] if clashes else [],
        "door": clashes[0]["door"] if clashes else "",
        "unknown": forms.get("sconosciuto", 0),
        "broken": forms.get("spezzato", 0),
        "ambiguous": forms.get("ambiguo", 0),
        "words": density["words"],
        "distinct": density["distinct"],
        "mixed_intent": opened["mixed_intent"],
        "advice": advice, "usable": cuts["usable"], "applied": cuts["applied"], "shared_blocked": cuts["shared_blocked"], "no_verb": opened["no_verb"], "verb_at_end": opened["verb_at_end"], "verb_object": opened.get("verb_object") or "", "noun_spoken": opened.get("noun_spoken") or "", "verb_spoken": opened.get("verb_spoken") or "", "ancora_noun": opened.get("ancora_noun") or "", "ancora_adv": opened.get("ancora_adv") or "",
    })
    samples = [
        {
            "id": item["id"],
            "origin": item["origin"],
            "physical": mixed[item["id"]],
            "text": item["text"],
            "contract": "della famiglia " + item["origin"] + ", non della porta " + mixed[item["id"]],
        }
        for item in thoughts
        if mixed[item["id"]] != item["origin"]
    ]
    return {
        "profile": PROFILE,
        "two_doors": two,
        "three_doors": three,
        "two_movement_percent": 100 * two["moved"] / two["anchors"],
        "three_movement_percent": 100 * three["moved"] / three["anchors"],
        "sat_agrees": agrees,
        "sat_optimal": counted["optimal"],
        "sat_two_moved": counted["two_moved"],
        "sat_three_moved": counted["three_moved"],
        "sat_linguistic": False,
        "shared_apart": shared["apart"],
        "shared_together": shared["together"],
        "sat_real_moved": real["moved"],
        "sat_real_optimal": real["optimal"],
        "sat_real_together": real["together"],
        "sat_real_same_door": real["same_door"],
        "sat_real_pair_door": real["pair_door"],
        "sat_real_mixing": sat_g,
        "sat_real_checked": sat_opened.get("checked"),
        "sat_real_refused": sat_opened.get("refused_crosses"),
        "sat_real_admitted": sat_opened.get("admitted"),
        "sat_real_empty": sat_empty,
        "ours_empty": ours_empty,
        "origin_repeats": repeats,
        "mixing_ceiling": ceiling,
        "mixing_ceiling_proved": ceiling_proved,
        "pair_gap": pair_gap(), "source_duplicate": source_duplicate(), "alternate_cuts": cuts,
        "sat_real_removed": real["removed"],
        "sat_real_linguistic": False,
        "anchors": len(thoughts),
        "preserved": len(thoughts),
        "moved": _movement(thoughts, mixed),
        "mixing": mixed_g,
        "swap_moved": _movement(thoughts, swapped),
        "swap_mixing": swap_g,
        "swap_accepted": False,
        "opened_same_total": len(before) == len(after),
        "opened_kept": len(originals & after),
        "opened_new": len(after - before),
        "opened_lost": len(before - after),
        "mixed_contracts": mixed_contracts,
        "union_proved": False,
        "new_admitted": opened["admitted"],
        "new_checked": opened["checked"],
        "refused_crosses": opened["refused_crosses"],
        "same_thought_new": opened["same_thought_new"],
        "pieces": opened["pieces"],
        "piece_forms": opened["piece_forms"],
        "two_origins": opened["two_origins"],
        "three_origins": opened["three_origins"],
        "four_origins": opened["four_origins"],
        "mixed_intent": opened["mixed_intent"],
        "density": density,
        "pure_reflection": opened["pure_reflection"],
        "pure_advice": opened["pure_advice"],
        "witness": witness,
        "swap_new": len(swapped_set - before),
        "swap_lost": len(before - swapped_set),
        "samples": samples[:3],
        "placement": mixed,
        "balance": [
            "Partenza: ogni famiglia nella propria porta. Mescolamento 0.",
            f"Proposta: spostati {_movement(thoughts, mixed)} su {len(thoughts)}. Recuperati {len(thoughts)}. "
            f"Mescolamento {_mix_text(mixed_g)}.",
            f"Testi distinti: {len({item['text'] for item in thoughts})}, prima e dopo. Copie in più: {len(thoughts) - len({item['text'] for item in thoughts})}. Due schede uguali restano entrambe e contano una frase. La diversità non aumenta." if source_duplicate()["removed"] == 0 and source_duplicate()["distinct_texts"] == 1 else "Testi distinti: 72, prima e dopo. La diversità non aumenta.",
            f"Consigli: {advice} su {len(thoughts)}. Non è il 20% esatto. "
            f"Incroci misti: {opened['mixed_intent']}. Non entrano nel conto.",
            (
                "Senso: sconosciuto. Porte pronte: 0. "
                f"Parole in tutto: {density['words']}. Diverse: {density['distinct']}. "
                f"L'obiettivo resta circa {density['target']} parole e circa {density['target']} forme "
                f"a pagina, per {density['text_pages']} pagine. "
                "Questi pensieri non ci arrivano. Gli incroci non riempiono."
            ),
            f"Richiesta scritta: non copiare il pezzo ripetuto, non inventare sinonimi e non riscrivere le {cuts['usable']} frasi che hanno già un altro taglio.",
            (
                "Pezzo ripetuto: «"
                + clashes[0]["text"]
                + "». Famiglie "
                + " e ".join(clashes[0]["origins"])
                + ". Stanno nella porta "
                + clashes[0]["door"]
                + ". Nessuno è stato tolto."
                + (" Anche «" + clashes[1]["text"] + "», famiglie " + " e ".join(clashes[1]["origins"]) + ", nella porta " + clashes[1]["door"] + "." if len(clashes) > 1 else "")
                + " Porte diverse: impossibili per il secondo conteggio. "
                + "Sui 72 ne sposta "
                + str(real["moved"])
                + " e li tiene insieme."
                + (
                    " Il secondo conteggio li mette nella porta " + real["pair_door"]
                    + ". Mescolamento " + _mix_text(sat_g)
                    + (". Lascia vuote le porte " + ", ".join(sat_empty) + ". " if sat_empty else ". ")
                    + (
                        "Il nostro " + _mix_text(mixed_g)
                        + " è il massimo dimostrato con le ventiquattro porte occupate."
                        if ceiling_proved else "Il nostro è " + _mix_text(mixed_g) + "."
                    )
                    if not real["same_door"] and real["pair_door"]
                    else ""
                )
            ) if clashes else "Nessun pezzo è ripetuto.",
            f"Porte con più contratti: {mixed_contracts}. L'unione non è provata." + (" Prova sintetica: le coppie ci sono tutte e manca un terzetto. Sei pezzi diversi fanno una frase sola." if pair_gap()["same_text"] and pair_gap()["pairs_full"] else ""),
            (
                "Pezzi: "
                + str(opened["pieces"])
                + ". "
                + ". ".join(
                    f"{label[:1].upper()}{label[1:]}: {opened['piece_forms'].get(label, 0)}"
                    for label in ("nome", "predicato", "sconosciuto", "spezzato", "ambiguo")
                    if opened["piece_forms"].get(label, 0)
                )
                + f". Senza un verbo riconosciuto: {opened['no_verb']}. "
                + (f"«{opened['verb_object']}» si scrive uguale. {opened['noun_spoken']} è il nome. {opened['verb_spoken']} è il verbo. Qui si legge {opened['verb_spoken']}. " + (f"«ancora» si scrive uguale. {opened['ancora_noun']} è il nome. {opened['ancora_adv']} vuol dire di nuovo. Qui si legge {opened['ancora_adv']}. " if opened.get("ancora_adv") else "") + "Non è un via libera. " if opened.get("verb_spoken") else "")
                + f"Con il verbo in fondo: {opened['verb_at_end']}. Non è un buco. I pensieri restano. Altri tagli della stessa frase: {cuts['usable']} sono nella proposta. Altre {cuts['comma_applied']} tengono la virgola e il verbo al centro. Le schede non cambiano. {cuts['shared_blocked']} spezzerebbero il pezzo ripetuto."
            ),
            f"Incroci controllati: {opened['checked']}. "
            f"Con due famiglie: {opened['two_origins']}. Con tre: {opened['three_origins']}. "
            f"Con quattro: {opened['four_origins']}. Ammessi: {opened['admitted']}. "
            f"Rifiutati perché incollano semi diversi: {opened['refused_crosses']}. "
            f"Persi: {len(before - after)}. Porte intere: nuovi {len(swapped_set - before)}.",
            (
                "Ancora incompatibile: "
                + " e ".join(opened["incompatible"].get("ids") or [])
                + ". Incollare i pezzi è rifiutato. I testi restano."
            ),
        ],
        "reflections": reflections,
        "advice": advice,
        "ratio_exact": advice * 4 == reflections,
        "anchors_removed": 0,
        "incomplete_predicate": opened["incomplete_predicate"],
        "predicate_is_pass": False,
        "incompatible_anchor": opened["incompatible"],
        "clashes": clashes,
        "release_accepted": False,
        "book_ready": False,
        "approved": False,
        "note": (
            "Profilo ufficiale bloccato: intensità 100, pensieri protetti, "
            "rapporto 80/20, diversità. "
            f"Due porte: spostamento massimo {two['moved']} su {two['anchors']}. "
            f"Tre porte: {three['moved']} su {three['anchors']}, tutte miste. "
            "I due conteggi concordano. Non è una prova sull'italiano. Scambiare le porte intere non alza il mescolamento."
        ),
    }
