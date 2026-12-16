"""Registro dei tagli. Una stringa resta un solo frammento, anche con più ruoli."""
from __future__ import annotations

from collections import Counter
from typing import Any

from studio.services.flex_split import exact_cuts, fragment_id, split_id
from studio.services.page_fit import text_fit


def register(thoughts: list[dict[str, Any]]) -> dict[str, Any]:
    fragments: dict[str, dict[str, Any]] = {}
    cuts = []
    dropped: Counter[str] = Counter()
    wide_cache: dict[str, bool] = {}
    theoretical = 0
    for thought in thoughts:
        text = str(thought.get("text") or "")
        found = exact_cuts(text)
        theoretical += len(found)
        if not found:
            dropped["senza_taglio_canonico"] += 1
            continue
        version = str(thought.get("version") or "1")
        for cut in found:
            parts = cut["parts"]
            wide = []
            for part in parts:
                if part not in wide_cache:
                    wide_cache[part] = not text_fit([part]).get("ok")
                if wide_cache[part]:
                    wide.append(part)
            if wide:
                dropped["frammento_piu_largo_della_riga"] += 1
            ident = split_id(str(thought.get("id") or ""), version, cut["offsets"])
            record = {
                "split_id": ident,
                "thought_id": thought.get("id"),
                "version": version,
                "offsets": cut["offsets"],
                "parts": parts,
                "state": "CANDIDATE",
                "too_wide": bool(wide),
                "lot_id": thought.get("lot_id"),
            }
            cuts.append(record)
            for role, part in enumerate(parts):
                slot = fragments.setdefault(part, {
                    "fragment_id": fragment_id(part),
                    "text": part,
                    "provenances": [],
                    "roles": [],
                })
                if role not in slot["roles"]:
                    slot["roles"].append(role)
                slot["provenances"].append({
                    "thought_id": thought.get("id"),
                    "split_id": ident,
                    "role": role,
                    "lot_id": thought.get("lot_id"),
                })
    return {
        "theoretical": theoretical,
        "enumerated": len(cuts),
        "dropped": dict(dropped),
        "cuts": cuts,
        "fragments": len(fragments),
        "fragment_rows": fragments,
    }


def as_thoughts(cuts: list[dict[str, Any]], source: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    """Ogni taglio diventa un candidato interrogabile. Il testo del pensiero non cambia."""
    rows = []
    for cut in cuts:
        if cut.get("too_wide"):
            continue
        origin = source.get(str(cut.get("thought_id"))) or {}
        rows.append({
            "id": cut["split_id"],
            "thought_id": cut.get("thought_id"),
            "origin": origin.get("origin") or origin.get("origin_family_id") or "",
            "intent": origin.get("intent") or "",
            "text": origin.get("text") or " ".join(cut["parts"]),
            "fragments": list(cut["parts"]),
            "parts": list(cut["parts"]),
        })
    return rows
