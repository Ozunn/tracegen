"""Tre modelli di chiusura di P001. Non scrive la libreria e non cambia il libro."""
from __future__ import annotations

import itertools
import json
import re
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

from studio.services.closed_corpus_parse import INPUT_DIR, load_csv

_BOOK = ("square", "triangle", "rhombus", "circle")
_WORD = re.compile(r"[0-9A-Za-zÀ-ÖØ-öø-ÿ']{4,}")


def load_rows(path: Path | None = None) -> list[dict[str, Any]]:
    return load_csv(path or (INPUT_DIR / "P001_symboli.csv"))


def _domains(rows: list[dict[str, Any]]) -> list[list[str]]:
    if not rows:
        return []
    cols = list(zip(*(tuple(r["tokens"]) for r in rows)))
    return [sorted(set(col)) for col in cols]


def _product(domains: list[list[str]]) -> int:
    n = 1
    for col in domains:
        n *= len(col)
    return n


def _by_sig(rows: list[dict[str, Any]]) -> dict[tuple, list[dict[str, Any]]]:
    out: dict[tuple, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        out[tuple(row["symbols"])].append(row)
    return out


def _by_block(rows: list[dict[str, Any]]) -> dict[tuple, list[dict[str, Any]]]:
    out: dict[tuple, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        out[(tuple(row["symbols"]), str(row.get("block_id") or ""))].append(row)
    return out


def _symbol_pool(rows: list[dict[str, Any]]) -> dict[str, set[str]]:
    pool: dict[str, set[str]] = defaultdict(set)
    for row in rows:
        for sym, tok in zip(row["symbols"], row["tokens"]):
            pool[sym].add(tok)
    return pool


def _signature_stats(rows: list[dict[str, Any]], pool: dict[str, set[str]]) -> list[dict[str, Any]]:
    stats = []
    for sig, group in sorted(_by_sig(rows).items(), key=lambda item: (len(item[0]), item[0])):
        local = _domains(group)
        local_n = _product(local)
        global_n = _product([sorted(pool[s]) for s in sig])
        stats.append(
            {
                "signature": list(sig),
                "sentences": len(group),
                "domain_sizes": [len(col) for col in local],
                "model_b_product": local_n,
                "model_b_intruders": local_n - len(group),
                "model_a_product": global_n,
                "model_a_intruders": global_n - len(group),
                "rectangle": "rectangle" in sig,
            }
        )
    return stats


def _blocks(rows: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], int, int]:
    blocks = []
    missing = 0
    for (sig, bid), group in sorted(_by_block(rows).items()):
        domains = _domains(group)
        got = {tuple(r["tokens"]) for r in group}
        full = set(itertools.product(*domains)) if domains else set()
        if full != got:
            missing += len(full - got) + len(got - full)
        mark = bid.split("-")[-1] if bid else "?"
        blocks.append(
            {
                "block_id": bid,
                "mark": mark,
                "signature": list(sig),
                "n": len(group),
                "domains": domains,
                "closed": full == got,
                "roles": dict(Counter(r["role"] for r in group)),
            }
        )
    return blocks, missing, sum(1 for b in blocks if b["closed"])


def measure(rows: list[dict[str, Any]]) -> dict[str, Any]:
    pool = _symbol_pool(rows)
    blocks, holes, closed_n = _blocks(rows)
    roles = dict(Counter(r["role"] for r in rows))
    forms = {tok for row in rows for tok in row["tokens"]}
    group_forms = [
        len({tok for row in group for tok in row["tokens"]})
        for group in _by_block(rows).values()
    ]
    return {
        "ok": holes == 0 and closed_n == len(blocks) and bool(rows),
        "sentences": len(rows),
        "roles": roles,
        "distinct_forms": len(forms),
        "groups": len(blocks),
        "groups_closed": closed_n,
        "model_c_missing": holes,
        "model_c_intruders": 0 if holes == 0 else holes,
        "max_group_sentences": max((b["n"] for b in blocks), default=0),
        "max_forms_in_one_group": max(group_forms, default=0),
        "signatures": _signature_stats(rows, pool),
        "blocks": blocks,
        "exact_rectangle_maximum": 25,
        "rectangle_note": (
            "25 e' un massimo dimostrato: un blocco vero di 25 frasi "
            "e il tetto della colorazione del grafo coincidono. "
            "Non e' il migliore tentativo trovato, e non e' un limite dell'italiano."
        ),
    }


def without_rectangle(rows: list[dict[str, Any]]) -> dict[str, Any]:
    kept = [r for r in rows if "rectangle" not in r["symbols"]]
    dropped = [r for r in rows if "rectangle" in r["symbols"]]
    body = measure(kept)
    body["dropped_sentences"] = len(dropped)
    body["dropped_roles"] = dict(Counter(r["role"] for r in dropped))
    body["uses_only"] = list(_BOOK)
    return body


def diagnostic_forms(rows: list[dict[str, Any]], target: int = 300) -> dict[str, Any]:
    forms = sorted({tok for row in rows for tok in row["tokens"]})
    have = set(forms)
    extras: list[str] = []
    root = Path(__file__).resolve().parents[2]
    curated = root / "studio" / "data" / "sources" / "curated"
    for path in sorted(curated.glob("*.jsonl")) if curated.is_dir() else []:
        if len(forms) + len(extras) >= target:
            break
        for line in path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            try:
                blob = str(json.loads(line).get("text") or "")
            except json.JSONDecodeError:
                blob = ""
            for match in _WORD.finditer(blob):
                word = match.group(0).casefold()
                if word in have or word in extras:
                    continue
                extras.append(word)
                if len(forms) + len(extras) >= target:
                    break
            if len(forms) + len(extras) >= target:
                break
    page = forms + extras
    return {
        "ok": len(page) >= target,
        "n": len(page[:target]),
        "from_pack": len(forms),
        "from_curated": len(extras),
        "words": page[:target],
        "closed_page": False,
        "note": (
            "Pagina di prova tipografica. Non e' un gruppo chiuso e non e' una pagina del libro. "
            "Le forme in piu' sono parole gia' presenti nelle fonti curate, non inventate."
        ),
    }


def views(rows: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    pool = _symbol_pool(rows)
    model_a = []
    model_b = []
    for sig, group in sorted(_by_sig(rows).items(), key=lambda item: (len(item[0]), item[0])):
        model_b.append({"signature": list(sig), "domains": _domains(group)})
        model_a.append({"signature": list(sig), "domains": [sorted(pool[s]) for s in sig]})
    return model_a, model_b


def allows(model: str, block: dict[str, Any], words: list[str], rows: list[dict[str, Any]]) -> bool:
    chosen = [w.casefold() for w in words]
    if model == "C":
        domains = block.get("domains") or []
        return len(chosen) == len(domains) and all(chosen[i] in domains[i] for i in range(len(domains)))
    sig = tuple(block.get("signature") or [])
    if model == "B":
        group = [r for r in rows if tuple(r["symbols"]) == sig]
        domains = _domains(group)
    else:
        pool = _symbol_pool(rows)
        domains = [sorted(pool[s]) for s in sig]
    return len(chosen) == len(domains) and all(chosen[i] in domains[i] for i in range(len(domains)))


def in_corpus(rows: list[dict[str, Any]], words: list[str]) -> bool:
    key = tuple(w.casefold() for w in words)
    return any(tuple(r["tokens"]) == key for r in rows)
