"""Chiusura del corpus senza espandere il prodotto cartesiano.

R e' il prodotto dei domini visibili. C e' l'insieme delle frasi.
Intruso = combinazione nel prodotto che non e' una frase.
Mancante = frase che non sta nel prodotto.
"""
from __future__ import annotations

from typing import Any


def _sig(row: dict[str, Any]) -> tuple[str, ...]:
    return tuple(row.get("symbols") or [])


def _tuple(row: dict[str, Any]) -> tuple[str, ...]:
    return tuple(row.get("tokens") or [])


def assess(rows: list[dict[str, Any]], domains: list[list[str]] | None = None) -> dict[str, Any]:
    if not rows:
        return {
            "n": 0,
            "rows_n": 0,
            "product": 0,
            "intruder_n": 0,
            "missing_n": 0,
            "closed": False,
            "reason": "empty",
            "witness": None,
            "missing_example": None,
            "domain_sizes": [],
            "signature": [],
        }
    sig = _sig(rows[0])
    k = len(sig)
    if any(_sig(r) != sig or len(_tuple(r)) != k for r in rows):
        return {
            "n": 0,
            "rows_n": len(rows),
            "product": 0,
            "intruder_n": 0,
            "missing_n": 0,
            "closed": False,
            "reason": "firme_diverse",
            "witness": None,
            "missing_example": None,
            "domain_sizes": [],
            "signature": list(sig),
        }
    if domains is None:
        domains = []
        for i in range(k):
            domains.append(sorted({_tuple(r)[i] for r in rows}))
    sets = [set(col) for col in domains]
    seen: set[tuple[str, ...]] = set()
    contained = 0
    missing_example = None
    trie: dict[str, Any] = {"c": {}}
    for row in rows:
        tup = _tuple(row)
        if tup in seen:
            continue
        seen.add(tup)
        node = trie
        for word in tup:
            node = node["c"].setdefault(word, {"c": {}})
        if all(tup[i] in sets[i] for i in range(k)):
            contained += 1
        elif missing_example is None:
            missing_example = list(tup)
    product = 1
    for col in domains:
        product *= len(col)
    intruder_n = product - contained
    missing_n = len(seen) - contained
    witness = None
    if intruder_n > 0:
        witness = _first_intruder(domains, trie)
    return {
        "n": len(seen),
        "rows_n": len(rows),
        "product": product,
        "intruder_n": intruder_n,
        "missing_n": missing_n,
        "closed": intruder_n == 0 and missing_n == 0 and product == len(seen) and product > 0,
        "reason": "chiuso" if intruder_n == 0 and missing_n == 0 else "aperto",
        "witness": witness,
        "missing_example": missing_example,
        "domain_sizes": [len(col) for col in domains],
        "signature": list(sig),
    }


def _first_intruder(domains: list[list[str]], trie: dict[str, Any]) -> list[str] | None:
    """Primo ramo del prodotto che il trie delle frasi non contiene. Non enumera il prodotto."""

    def walk(node: dict[str, Any], i: int, prefix: list[str]) -> list[str] | None:
        if i == len(domains):
            return None
        children = node.get("c") or {}
        for word in domains[i]:
            child = children.get(word)
            if child is None:
                tail = []
                for col in domains[i + 1 :]:
                    if not col:
                        return None
                    tail.append(col[0])
                return prefix + [word] + tail
            found = walk(child, i + 1, prefix + [word])
            if found:
                return found
        return None

    return walk(trie, 0, [])


def _by_block(rows: list[dict[str, Any]]) -> dict[str, list[dict[str, Any]]]:
    out: dict[str, list[dict[str, Any]]] = {}
    for row in rows:
        out.setdefault(str(row.get("block_id") or ""), []).append(row)
    return out


def block_report(rows: list[dict[str, Any]]) -> dict[str, Any]:
    blocks = _by_block(rows)
    details = []
    closed_n = 0
    for bid in sorted(blocks):
        stat = assess(blocks[bid])
        stat["block_id"] = bid
        if stat["closed"]:
            closed_n += 1
        details.append(
            {
                "block_id": bid,
                "n": stat["n"],
                "product": stat["product"],
                "intruder_n": stat["intruder_n"],
                "missing_n": stat["missing_n"],
                "closed": stat["closed"],
                "domain_sizes": stat["domain_sizes"],
                "signature": stat["signature"],
                "witness": stat["witness"],
            }
        )
    return {
        "blocks_n": len(blocks),
        "closed_n": closed_n,
        "open_n": len(blocks) - closed_n,
        "blocks": details,
    }


def signature_report(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    groups: dict[tuple[str, ...], list[dict[str, Any]]] = {}
    for row in rows:
        groups.setdefault(_sig(row), []).append(row)
    out = []
    for sig in sorted(groups):
        stat = assess(groups[sig])
        stat["sentences_n"] = len(groups[sig])
        out.append(stat)
    return out


def collisions(rows: list[dict[str, Any]]) -> dict[str, Any]:
    owners: dict[tuple[str, ...], set[str]] = {}
    shared_form: dict[tuple[str, str], set[str]] = {}
    for row in rows:
        owners.setdefault(_tuple(row), set()).add(str(row.get("block_id") or ""))
        for sym, tok in zip(_sig(row), _tuple(row)):
            shared_form.setdefault((sym, tok), set()).add(str(row.get("block_id") or ""))
    dup = [t for t, bs in owners.items() if len(bs) > 1]
    forms = [k for k, bs in shared_form.items() if len(bs) > 1]
    return {
        "duplicate_tuples": len(dup),
        "forms_shared_across_blocks": len(forms),
        "shared_form_examples": [f"{sym}:{tok}" for sym, tok in forms[:8]],
    }


def best_closed_cover(rows: list[dict[str, Any]]) -> dict[str, Any]:
    """Piu' frasi possibili senza intrusi, a parita' di firma."""
    by_sig: dict[tuple[str, ...], dict[str, list[dict[str, Any]]]] = {}
    for bid, brows in _by_block(rows).items():
        by_sig.setdefault(_sig(brows[0]), {})[bid] = brows
    best = {
        "sentences": 0,
        "blocks": [],
        "signature": [],
        "exhaustive": True,
        "product": 0,
        "proof": "",
    }
    notes = []
    for sig, blocks in by_sig.items():
        found = _best_subset(blocks)
        found["signature"] = list(sig)
        notes.append(
            {
                "signature": list(sig),
                "blocks_available": len(blocks),
                "sentences": found["sentences"],
                "blocks_used": len(found["blocks"]),
                "exhaustive": found["exhaustive"],
                "proof": found.get("proof") or "",
            }
        )
        if found["sentences"] > best["sentences"]:
            best = found
    best["per_signature"] = notes
    return best


def _pairs_unmergeable(blocks: dict[str, list[dict[str, Any]]]) -> bool:
    """Se ogni coppia ha un intruso assente anche dal gruppo intero, nessun insieme di 2+ blocchi e' chiuso."""
    ids = sorted(blocks)
    if len(ids) < 2:
        return True
    universe: set[tuple[str, ...]] = set()
    for brows in blocks.values():
        for row in brows:
            universe.add(_tuple(row))
    for i in range(len(ids)):
        for j in range(i + 1, len(ids)):
            stat = assess(blocks[ids[i]] + blocks[ids[j]])
            if stat["closed"]:
                return False
            witness = tuple(stat["witness"] or [])
            if not witness or witness in universe:
                return False
    return True


def _best_subset(blocks: dict[str, list[dict[str, Any]]]) -> dict[str, Any]:
    ids = sorted(blocks)
    if len(ids) > 12:
        if _pairs_unmergeable(blocks):
            bid = max(ids, key=lambda b: len({_tuple(r) for r in blocks[b]}))
            stat = assess(blocks[bid])
            return {
                "sentences": stat["n"],
                "blocks": [bid],
                "signature": [],
                "exhaustive": True,
                "product": stat["product"],
                "proof": "ogni_coppia_ha_un_intruso_che_nessun_altro_blocco_riempie",
            }
        return _greedy(blocks)
    best_n = 0
    best_ids: list[str] = []
    best_product = 0
    n = len(ids)
    for mask in range(1, 1 << n):
        chosen = [ids[i] for i in range(n) if mask & (1 << i)]
        grouped: list[dict[str, Any]] = []
        for bid in chosen:
            grouped.extend(blocks[bid])
        stat = assess(grouped)
        if stat["closed"] and stat["n"] > best_n:
            best_n = stat["n"]
            best_ids = chosen
            best_product = stat["product"]
    return {
        "sentences": best_n,
        "blocks": best_ids,
        "signature": [],
        "exhaustive": True,
        "product": best_product,
        "proof": "sottoinsiemi",
    }


def _greedy(blocks: dict[str, list[dict[str, Any]]]) -> dict[str, Any]:
    ordered = sorted(blocks, key=lambda b: len(blocks[b]), reverse=True)
    chosen: list[str] = []
    rows: list[dict[str, Any]] = []
    for bid in ordered:
        trial = rows + blocks[bid]
        if assess(trial)["closed"]:
            chosen.append(bid)
            rows = trial
    stat = assess(rows) if rows else {"n": 0, "product": 0}
    return {
        "sentences": stat["n"],
        "blocks": chosen,
        "signature": [],
        "exhaustive": False,
        "product": stat["product"],
    }


def length_counts(rows: list[dict[str, Any]]) -> dict[str, int]:
    out = {"3": 0, "4": 0, "5": 0, "other": 0}
    for row in rows:
        key = str(row.get("length") or 0)
        if key in out:
            out[key] += 1
        else:
            out["other"] += 1
    return out


def role_ratio(rows: list[dict[str, Any]]) -> dict[str, Any]:
    seen: dict[tuple[str, ...], str] = {}
    for row in rows:
        seen.setdefault(_tuple(row), str(row.get("role") or ""))
    rif = sum(1 for role in seen.values() if role == "RIFLESSIONE")
    con = sum(1 for role in seen.values() if role == "CONSIGLIO_DIRETTO")
    n = len(seen)
    return {
        "unique_sentences": n,
        "riflessioni": rif,
        "consigli": con,
        "riflessioni_pct": (100.0 * rif / n) if n else None,
        "consigli_pct": (100.0 * con / n) if n else None,
        "matches_80_20": rif == 800 and con == 200 and n == 1000,
    }


def mode_compare(rows: list[dict[str, Any]]) -> dict[str, Any]:
    """A: senza rettangolo (3 e 4 parole). B: tutte, rettangolo compreso, solo sandbox."""
    inside = [r for r in rows if not r.get("rectangle_experimental")]
    outside = [r for r in rows if r.get("rectangle_experimental")]
    return {
        "quattro_simboli": {
            "in_perimetro": len(inside),
            "fuori_perimetro_conservate": len(outside),
            "firme": signature_report(inside),
        },
        "cinque_simboli_sandbox": {
            "in_perimetro": len(rows),
            "firme": signature_report(rows),
        },
    }


def density_vs_target(rows: list[dict[str, Any]]) -> dict[str, Any]:
    """300^k solo se ogni pagina del percorso ha davvero 300 forme. Qui si misurano i d_i veri."""
    max_d = 0
    for stat in signature_report(rows):
        for d in stat["domain_sizes"]:
            max_d = max(max_d, int(d))
    return {
        "max_forme_su_un_simbolo": max_d,
        "target_forme_per_pagina": 300,
        "target_pagine": 100,
        "premessa_300_soddisfatta": max_d >= 300,
        "product_300_3": 300 ** 3,
        "product_300_4": 300 ** 4,
        "product_300_5": 300 ** 5,
        "note": (
            "Il prodotto 300^k non descrive P001: nessun simbolo ha 300 forme. "
            "Il target 100 pagine per circa 300 forme resta invariato e non e' dimostrato da questo pack."
        ),
    }


def full_oracle(rows: list[dict[str, Any]]) -> dict[str, Any]:
    return {
        "roles": role_ratio(rows),
        "lengths": length_counts(rows),
        "blocks": block_report(rows),
        "signatures": signature_report(rows),
        "collisions": collisions(rows),
        "best_closed": best_closed_cover(rows),
        "modes": mode_compare(rows),
        "density": density_vs_target(rows),
    }
