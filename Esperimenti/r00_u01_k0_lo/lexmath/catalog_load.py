"""Caricamento patrimoni distinti (non confondere i livelli)."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TH = ROOT / "p3c" / "thoughts"
POL = ROOT / "p3c" / "policy"
LEX = ROOT / "lexobj" / "data"


def load_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x.strip()]


def editorial_library() -> list[dict]:
    """G: catalogo pensieri (patrimonio editoriale completo)."""
    return load_jsonl(TH / "THOUGHTS_EDITORIAL_029.jsonl")


def candidate_formulations(no_internal_dup: bool = True) -> list[tuple[str, ...]]:
    """Formulazioni candidate; dominio iniziale: senza ripetizioni interne di forma."""
    rows = []
    for o in load_jsonl(TH / "FORMULATIONS_EDITORIAL_029.jsonl"):
        fr = tuple(o.get("forms") or [])
        if len(fr) < 3:
            continue
        if no_internal_dup and len(fr) != len(set(fr)):
            continue
        rows.append(fr)
    return rows


def preserved_with_internal_dup() -> list[tuple[str, ...]]:
    """Formulazioni con ripetizioni interne: restano in patrimonio, fuori dominio sintesi iniziale."""
    rows = []
    for o in load_jsonl(TH / "FORMULATIONS_EDITORIAL_029.jsonl"):
        fr = tuple(o.get("forms") or [])
        if len(fr) >= 3 and len(fr) != len(set(fr)):
            rows.append(fr)
    return rows


def blacklist() -> list[dict]:
    return load_jsonl(POL / "LEXICAL_BLACKLIST.jsonl")


def semantic_restrictions() -> list[dict]:
    return load_jsonl(POL / "SEMANTIC_RESTRICTIONS.jsonl")
